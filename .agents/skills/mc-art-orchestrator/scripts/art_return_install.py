"""Plan, validate and journal a NeoForge art import."""

import json
import os
import re
import sys
import tempfile
from collections import defaultdict
from contextlib import ExitStack, contextmanager
from pathlib import Path
from zipfile import ZipFile

from art_manifest import contained, digest, inside, read_json, relative, require, write_json
from art_pack import file_records, package_file, staged
from art_return import ART_CHECKS, notes, sha, tracked
from art_return_bindings import bindings, inspect_bindings, overlaps, resource
from art_return_pixels import file_image, png_bytes

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "mc-asset-craft/scripts"))
from validate_assets import Validator, parse_json, resource_index


def target(root, name):
    path = root
    for component in relative(name).split("/"):
        path = path / component
        require(not path.is_symlink() and not getattr(path, "is_junction", lambda: False)()
                and path.resolve() == path.absolute(), f"Linked or aliased path: {name}")
    return path


def current(path):
    if path.exists():
        require(path.is_file(), f"Expected regular file: {path}")
        return path.read_bytes()
    return None


def hash_or_none(raw):
    return None if raw is None else digest(raw)


def candidate_set(session):
    images, chosen, batches, issues = {}, {}, {}, []
    for batch, page in session.pages.items():
        if not page["actionable"]:
            continue
        try:
            session.page_inputs(batch)
            folder, record = session.latest(batch)
        except (OSError, ValueError) as exc:
            issues.append(str(exc))
            continue
        batches[batch] = {"receipt_sha256": sha(folder / "receipt.json"), "source": record["source"],
                          "source_chain": record["source_chain"],
                          "attempt": record["attempt"], "raw_sha256": record["raw_sha256"]}
        if not record["technical_pass"]:
            issues.extend(f"{batch}: {error}" for error in record["errors"])
            issues.extend(f"{batch}/{key}: {error}" for key, row in record["slots"].items() for error in row["errors"])
            if not record["errors"] and not any(row["errors"] for row in record["slots"].values()):
                issues.append(f"{batch}: technical rejection")
        for key, row in record["slots"].items():
            if row["candidate"]:
                raw = package_file(folder, record, row["candidate"])
                images[key] = file_image(raw, session.assets[key]["raster"]["native"])[0]
                chosen[key] = {"raw": raw, "batch": batch, "candidate_sha256": digest(raw),
                               "flags": sorted(set(record["flags"] + row["flags"]))}
    require(any(page["actionable"] for page in session.pages.values()), "No editable assets in the sent package")
    return images, chosen, batches, issues


def resource_path_for(root, user_path):
    name = user_path if user_path.is_absolute() else root / user_path
    return name.resolve()


def validation(root, resources, external, outputs):
    roots = {root / name[:resource(name)].rstrip("/") for name in outputs}
    extra = [resource_path_for(root, name) for name in resources]
    for path in extra:
        require(path.is_dir(), f"Resource root does not exist: {path}")
    roots.update(extra)
    overlay = {}
    for name, raw in outputs.items():
        location = name[resource(name):]
        require(location not in overlay, f"Ambiguous destination in resource roots: {location}")
        overlay[location] = lambda data=raw: data
    # Accept the established validator's additive roots, with the proposed
    # import overlaid in memory. No files under the consumer root are changed.
    with ExitStack() as stack:
        own = resource_index(sorted(path for path in roots if path.is_dir()), stack)
        dependency = resource_index([path.resolve() for path in external], stack)
        return Validator({**own, **overlay}, dependency).validate()


def prospective(session, root, chosen, images, options):
    originals, changes, guards, groups = {}, {}, {}, defaultdict(list)
    protected = {asset["destination"]["path"].casefold() for asset in session.assets.values()
                 if asset["action"] == "KEEP"}
    for page in session.pages.values():
        for key, slot in page["slots"].items():
            asset = session.assets[key]
            if "source" not in asset:
                continue
            source = asset["source"]
            path = source["path"]
            raw = current(target(root, path))
            require(hash_or_none(raw) == slot["source_sha256"], f"{key}: source differs from the sent base")
            guards[path] = slot["source_sha256"]
            if asset["action"] == "KEEP":
                image = file_image(raw)[0]
                images[key] = image.crop(source["rect"]) if "rect" in source else image
    for key in chosen:
        asset = session.assets[key]
        name = asset["destination"]["path"]
        require(name.casefold() not in protected and name.endswith(".png"), f"{key}: protected or invalid destination")
        require("/textures/" in name[resource(name):], f"{key}: destination must be under textures")
        groups[name].append(key)
    for name, keys in groups.items():
        existing = current(target(root, name))
        originals[name] = hash_or_none(existing)
        if existing is None:
            require(len(keys) == 1, f"Multiple IDs for a new path: {name}")
            changes[name] = chosen[keys[0]]["raw"]
            continue
        require(all(session.assets[key]["action"] == "EDIT" and
                    session.assets[key]["source"]["path"] == name for key in keys),
                f"Existing path has no matching EDIT source authorization: {name}")
        rects = [session.assets[key]["source"].get("rect") for key in keys]
        if rects == [None]:
            changes[name] = chosen[keys[0]]["raw"]
            continue
        atlas = file_image(existing)[0]
        placed = []
        for key, rect in zip(keys, rects):
            require(rect and contained(rect, [0, 0, *atlas.size]) and not any(overlaps(rect, r) for r in placed),
                    f"{key}: overlapping or out-of-bounds shared atlas crop")
            atlas.paste(images[key], rect[:2])
            placed.append(rect)
        changes[name] = png_bytes(atlas)
    metadata_owners = defaultdict(list)
    for row in options.get("metadata", []):
        key, name = row["asset"], row["path"]
        require(key in chosen and name not in originals and name.casefold() not in protected,
                f"Metadata targets a protected or duplicate destination: {name}")
        raster = session.assets[key]["destination"]["path"]
        at, dest = resource(name), resource(raster)
        namespace = raster[dest:].split("/")[1]
        require(name == raster + ".mcmeta" or (name[:at] == raster[:dest] and
                re.fullmatch(rf"assets/{re.escape(namespace)}/(?:models|atlases|blockstates|particles)/.+\.json", name[at:])),
                f"{key}: unsupported metadata path {name}")
        originals[name] = hash_or_none(current(target(root, name)))
        require(originals[name] == row["expected_sha256"], f"Metadata preimage differs: {name}")
        changes[name] = (json.dumps(row["json"], indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False)
                         + "\n").encode("utf-8")
        metadata_owners[key].append({"path": name, "reason": row["reason"]})

    def read_document(name, optional=False):
        if name in changes:
            return parse_json(changes[name])
        raw = current(target(root, name))
        require(raw is not None or optional, f"Required resource missing: {name}")
        guards[name] = hash_or_none(raw)
        return parse_json(raw) if raw is not None else None

    # Resource models with an explicit KEEP action are bound to the approval
    # even when they are loaded indirectly by a screen or renderer.
    for asset in session.assets.values():
        if asset["kind"] == "model" and asset["action"] == "KEEP":
            read_document(asset["destination"]["path"])
    inspect_bindings(session.assets, session.plan["relations"], images, options, read_document)
    require(len({path.casefold() for path in originals.keys() | guards.keys()}) == len(originals.keys() | guards.keys()),
            "Case-insensitive destination or dependency collision")
    return changes, originals, guards, groups, metadata_owners


def inspect(session, root, resources, external, binding_path):
    images, chosen, batches, issues = candidate_set(session)
    result = {"version": 1, "manifest_sha256": session.hash, "batches": batches, "errors": issues,
              "resources": [], "art_review": "pending"}
    if issues:
        return result, None
    options = bindings(binding_path, session.assets)
    try:
        proposal = prospective(session, root, chosen, images, options)
        result["resources"] = validation(root, resources, external, proposal[0])
        issues.extend(f"{item['path']} [{item['code']}] {item['detail']}" for item in result["resources"]
                      if item["level"] == "error")
    except (ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
        issues.append(str(exc))
        return result, None
    return result, (chosen, *proposal) if not issues else None


def verify(session, root, resources, external, binding_path, out):
    root = root.resolve(strict=True)
    require(not out.exists(), f"Output already exists: {out}")
    report, _ = inspect(session, root, resources, external, binding_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_json(out, report)
    print("TECHNICAL_PASS" if not report["errors"] else "PENDING_OR_REJECTED")
    return bool(report["errors"])


def evidence_file(folder, name):
    path = inside(folder, name)
    require(path.is_file() and path.stat().st_size, f"Missing or empty evidence: {name}")
    raw = path.read_bytes()
    return digest(raw), raw


def review_decisions(paths, chosen, batches):
    decisions, evidence, used_batches = {}, {}, set()
    by_hash = {value["receipt_sha256"]: batch for batch, value in batches.items()}
    for path in paths:
        form = read_json(path)
        batch = by_hash.get(form["receipt_sha256"])
        require(batch and batch not in used_batches, f"{path}: stale or duplicate batch review")
        used_batches.add(batch)
        related = {key for key, row in chosen.items() if row["batch"] == batch}
        require(form["assets"].keys() == related, f"{batch}: review must cover all editable IDs from the receipt")
        for key, row in form["assets"].items():
            card = chosen[key]
            require(row["decision"] == "approve-for-integration" and row["candidate_sha256"] == card["candidate_sha256"],
                    f"{key}: current candidate awaits a visual decision")
            require(row["checks"].keys() == set(ART_CHECKS) and all(map(notes, row["checks"].values())),
                    f"{key}: record specific visual observations for the complete checklist")
            require(row["flags"].keys() == set(card["flags"]) and all(map(notes, row["flags"].values())),
                    f"{key}: address technical review flags")
            require(isinstance(row["evidence"], list) and row["evidence"], f"{key}: visual evidence required")
            decisions[key] = {**row, "evidence": {}}
            for name in row["evidence"]:
                key_hash, raw = evidence_file(path.parent, name)
                decisions[key]["evidence"][name] = key_hash
                evidence[key_hash] = raw
    require(decisions.keys() == chosen.keys(), "Some IDs are missing a visual decision")
    return decisions, evidence


def make_plan(session, root, resources, external, binding_path, decision_paths, out):
    root = root.resolve(strict=True)
    report, proposal = inspect(session, root, resources, external, binding_path)
    require(proposal is not None, "\n".join(report["errors"]))
    chosen, changes, originals, guards, groups, metadata = proposal
    decisions, evidence = review_decisions(decision_paths, chosen, report["batches"])
    with staged(out) as stage:
        (stage / "approved-for-integration").mkdir()
        (stage / "evidence").mkdir()
        (stage / "payload").mkdir()
        for key, card in chosen.items():
            (stage / "approved-for-integration" / f"{key}.png").write_bytes(card["raw"])
        for key, raw in evidence.items():
            (stage / "evidence" / key).write_bytes(raw)
        mutations = {}
        for index, (name, raw) in enumerate(sorted(changes.items())):
            payload = f"payload/{index:04d}"
            (stage / payload).write_bytes(raw)
            before, after = originals[name], digest(raw)
            mutations[name] = {"before": before, "after": after, "payload": payload,
                               "action": "create" if before is None else "unchanged" if before == after else "replace"}
        asset_paths = {key: [name, *(row["path"] for row in metadata.get(key, []))]
                       for name, keys in groups.items() for key in keys}
        write_json(stage / "plan.json", {
            **report, "consumer": str(root), "art_review": "approved-for-integration",
            "decisions": decisions, "asset_paths": asset_paths, "metadata": metadata,
            "changes": mutations, "guards": guards, "files": file_records(stage),
        })
    return sha(out / "plan.json")


def replace(path, raw):
    if raw is None:
        path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".mqdk-import-", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
            handle.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


@contextmanager
def consumer_lock(root):
    path = root / ".mqdk-art-import.lock"
    with path.open("xb") as lock:
        lock.write(f"MQDK art import process {os.getpid()}\n".encode())
    try:
        yield
    finally:
        path.unlink()


def journal_status(journal, state):
    replace(journal / "status", (state + "\n").encode())


def check_guards(root, plan, *, installed):
    changes = plan["changes"]
    expected = dict(plan["guards"])
    expected.update({name: row["after" if installed else "before"] for name, row in changes.items()})
    for name, value in expected.items():
        require(hash_or_none(current(target(root, name))) == value, f"Resource changed since plan: {name}")


def apply_plan(session, root, folder, plan_sha):
    root = root.resolve(strict=True)
    plan_path = folder / "plan.json"
    require(sha(plan_path) == plan_sha, "Dry-run plan hash differs")
    plan = tracked(folder, "plan.json")
    require(plan["manifest_sha256"] == session.hash and plan["consumer"] == str(root), "Plan targets another session/root")
    _, _, batches, errors = candidate_set(session)
    require(batches == plan["batches"] and not errors, "A batch changed after the dry-run plan")
    journal = session.work / "integration"
    with consumer_lock(root):
        check_guards(root, plan, installed=False)
        with staged(journal) as stage:
            (stage / "backup").mkdir()
            (stage / "integrated").mkdir()
            for index, (name, row) in enumerate(sorted(plan["changes"].items())):
                backup = current(target(root, name))
                if backup is not None:
                    (stage / "backup" / f"{index:04d}").write_bytes(backup)
                raw = package_file(folder, plan, row["payload"])
                require(digest(raw) == row["after"], f"Payload hash differs: {name}")
                (stage / "integrated" / f"{index:04d}").write_bytes(raw)
            (stage / "plan.json").write_bytes(plan_path.read_bytes())
            write_json(stage / "journal.json", {"plan_sha256": plan_sha, "files": file_records(stage)})
            journal_status(stage, "PREPARED")
        try:
            for name, row in sorted(plan["changes"].items()):
                path = target(root, name)
                require(hash_or_none(current(path)) == row["before"], f"Resource changed during import: {name}")
                if row["action"] != "unchanged":
                    replace(path, package_file(folder, plan, row["payload"]))
            check_guards(root, plan, installed=True)
        except (OSError, ValueError):
            restore(root, journal, plan)
            raise
        journal_status(journal, "INTEGRATED_PENDING_QA")
    print("INTEGRATED_PENDING_QA")


def read_journal(session, root):
    journal = session.work / "integration"
    record = tracked(journal, "journal.json")
    require(sha(journal / "plan.json") == record["plan_sha256"], "Journal plan differs")
    plan = read_json(journal / "plan.json")
    require(plan["manifest_sha256"] == session.hash and plan["consumer"] == str(root), "Journal targets another root")
    return journal, plan


def restore(root, journal, plan):
    # Validate the entire backup and all destinations before the first mutation.
    actions = []
    for index, (name, row) in enumerate(sorted(plan["changes"].items())):
        path = target(root, name)
        active = hash_or_none(current(path))
        saved = current(journal / "backup" / f"{index:04d}")
        require(active in (row["before"], row["after"]) and hash_or_none(saved) == row["before"],
                f"Rollback found changed resources or backup: {name}")
        if active != row["before"]:
            actions.append((path, saved))
    for path, raw in actions:
        replace(path, raw)
    journal_status(journal, "ROLLED_BACK")


def rollback(session, root):
    root = root.resolve(strict=True)
    with consumer_lock(root):
        journal, plan = read_journal(session, root)
        restore(root, journal, plan)
    print("ROLLED_BACK")


def matching_jar(path, root, plan):
    watched = plan["changes"] | {name: {"after": value} for name, value in plan["guards"].items()
                                if value is not None and name not in plan["changes"]
                                and re.search(r"(?:^|/)assets/", name)}
    with ZipFile(path) as jar:
        for name, item in watched.items():
            entry = name[resource(name):]
            require(jar.namelist().count(entry) == 1 and digest(jar.read(entry)) == item["after"],
                    f"Built JAR does not match integrated asset: {root / name}")


def finalize(session, root, evidence):
    root = root.resolve(strict=True)
    with consumer_lock(root):
        journal, plan = read_journal(session, root)
        require((journal / "status").read_text().strip() == "INTEGRATED_PENDING_QA", "Import must be pending QA")
        check_guards(root, plan, installed=True)
        require(all("synthetic" not in row["source_chain"] for row in plan["batches"].values()),
                "Synthetic material cannot receive final art approval")
        proof = read_json(evidence)
        require(proof["plan_sha256"] == sha(journal / "plan.json")
                and proof["profile"] == {"minecraft": "1.21.1", "loader": "neoforge"},
                "Evidence refers to a different import or profile")
        required_checks = {"resources", "gradle-build", "mctest"}
        require(required_checks <= proof["checks"].keys(), "Resource, Gradle and MCTest results are required")
        saved, source_hashes = {}, {}
        for name, row in proof["checks"].items():
            require(row["result"] == "pass" and notes(row["command"]) and notes(row["observed"]),
                    f"{name}: missing QA result, command or observation")
            checksum, raw = evidence_file(evidence.parent, row["log"])
            saved[checksum] = raw
            source_hashes[row["log"]] = checksum
        jar = inside(evidence.parent, proof["jar"])
        matching_jar(jar, root, plan)
        jar_sha = sha(jar)
        require(proof["assets"].keys() == plan["asset_paths"].keys(), "Runtime evidence must cover all integrated IDs")
        for key, row in proof["assets"].items():
            kind = session.assets[key]["kind"]
            required = {"item": {"inventory", "hand", "ground"}, "block": {"world"}, "uv": {"model"},
                        "ui": {"ui"}, "vfx": {"vfx"}}[kind]
            paths = {name: plan["changes"][name]["after"] for name in plan["asset_paths"][key]}
            captures = row["captures"]
            require(row["integrated_sha256"] == paths and notes(row["observed"])
                    and required <= captures.keys(), f"{key}: missing matching runtime evidence")
            if kind == "ui":
                require(len(row["gui_scales"]) >= 2 and all(type(v) is int and v > 0 for v in row["gui_scales"])
                        and len(set(row["gui_scales"])) == len(row["gui_scales"])
                        and len(set(captures["ui"])) >= len(row["gui_scales"]),
                        f"{key}: capture at multiple GUI scales")
            for names in captures.values():
                require(isinstance(names, list) and names, f"{key}: missing capture")
                for name in names:
                    checksum, raw = evidence_file(evidence.parent, name)
                    file_image(raw)
                    saved[checksum] = raw
                    source_hashes[name] = checksum
        with staged(journal / "approval") as stage:
            (stage / "evidence").mkdir()
            for key, raw in saved.items():
                (stage / "evidence" / key).write_bytes(raw)
            write_json(stage / "approved.json", {"evidence": proof, "jar_sha256": jar_sha,
                                                   "source_hashes": source_hashes, "files": file_records(stage)})
        journal_status(journal, "APPROVED")
    print("APPROVED")
