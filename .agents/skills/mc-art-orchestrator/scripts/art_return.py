"""Receive, review and safely import PNGs from a portable MQDK art package."""

import argparse
import io
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageChops

from art_brief import review_prompt
from art_manifest import contained, digest, indexed, inside, read_json, require, write_json
from art_pack import file_records, load_package, package_file, staged, write_text
from art_return_pixels import (changed_pixels, contact, difference, exact_native, file_image, png_bytes,
                               raster_report, recover)
from art_sheets import scaled


ART_CHECKS = ("silhouette", "light", "material", "contrast", "perspective", "family", "style", "text",
              "edges_and_grid", "projection_or_ui")
MAX_RETURN_BYTES = 80_000_000


def sha(path):
    return digest(path.read_bytes())


def notes(value):
    return isinstance(value, str) and bool(value.strip())


def policy_for(path, assets):
    data = read_json(path) if path else {}
    require(isinstance(data, dict) and data.keys() <= {"review_budget", "raster"}, "Unknown return policy")
    budget = {"per_batch": 2, "per_critical_asset": 1, "critical": [], **data.get("review_budget", {})}
    require(budget.keys() <= {"per_batch", "per_critical_asset", "critical", "reason"} and
            all(type(budget[k]) is int and 0 <= budget[k] <= 20 for k in ("per_batch", "per_critical_asset"))
            and isinstance(budget["critical"], list) and set(budget["critical"]) <= assets.keys(),
            "Invalid revision budget or critical IDs")
    if path and (budget["per_batch"], budget["per_critical_asset"]) != (2, 1):
        require(notes(budget.get("reason")), "Describe the explicit review budget change")
    overrides = data.get("raster", {})
    require(isinstance(overrides, dict) and overrides.keys() <= assets.keys(), "Unknown raster policy ID")
    for key, spec in overrides.items():
        require("raster" in assets[key] and isinstance(spec, dict) and spec.keys() <= {
            "clear_border", "min_occupied", "strict_palette", "normalization", "expected_bounds"
        }, f"{key}: invalid raster policy")
        for field in ("clear_border", "min_occupied"):
            require(type(spec.get(field, 0)) is int and spec.get(field, 0) >= 0, f"{key}: invalid {field}")
        require(type(spec.get("strict_palette", False)) is bool, f"{key}: invalid strict_palette")
        if "expected_bounds" in spec:
            rect = spec["expected_bounds"]
            require(isinstance(rect, list) and len(rect) == 4 and all(type(v) is int for v in rect)
                    and contained(rect, [0, 0, *assets[key]["raster"]["native"]]), f"{key}: invalid expected_bounds")
        if "normalization" in spec:
            norm = spec["normalization"]
            require(isinstance(norm, dict) and norm.keys() == {"max_channel_delta", "max_blocks", "reason"}
                    and type(norm["max_channel_delta"]) is int and 1 <= norm["max_channel_delta"] <= 2
                    and type(norm["max_blocks"]) is int and 1 <= norm["max_blocks"] <= 16
                    and notes(norm["reason"]), f"{key}: invalid normalization policy")
    return {"review_budget": budget, "raster": overrides}


def start(package, work, policy):
    record, _ = load_package(package)
    settings = policy_for(policy, indexed(record["plan"]["assets"]))
    raw = (package / "manifest.json").read_bytes()
    with staged(work) as stage:
        for name in sorted(record["files"]):
            target = inside(stage / "sent", name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(package_file(package, record, name))
        (stage / "sent/manifest.json").write_bytes(raw)
        write_json(stage / "session.json", {"version": 1, "manifest_sha256": digest(raw), "policy": settings})


def tracked(folder, index):
    record = read_json(folder / index)
    require(isinstance(record.get("files"), dict), f"{folder}: missing file index")
    for name in record["files"]:
        package_file(folder, record, name)
    return record


class Session:
    def __init__(self, work):
        self.work = work
        self.package = work / "sent"
        self.settings = read_json(work / "session.json")
        self.hash = sha(self.package / "manifest.json")
        require(self.settings["version"] == 1 and self.hash == self.settings["manifest_sha256"],
                "Sent manifest differs from the session")
        self.policy = self.settings["policy"]
        self.record, self.pages = load_package(self.package)
        self.plan = self.record["plan"]
        self.assets = indexed(self.plan["assets"])

    def layout(self, batch):
        require(batch in self.pages, f"Unknown batch: {batch}")
        page = self.pages[batch]
        name = f"{self.plan['project']}-{self.plan['revision']}-{batch}-RETURN.png"
        require(page["return"] == name, "Return filename differs from project, revision and batch")
        return page

    def file(self, name):
        return package_file(self.package, self.record, name)

    def page_inputs(self, batch):
        page = self.layout(batch)
        prefix, size, scale = page["path"], page["canvas"], page["scale"]
        base, details = file_image(self.file(f"{prefix}/TARGET.png"), size)
        require(details["mode"] == "RGBA", "Sent TARGET must be RGBA")
        mask = file_image(self.file(f"{prefix}/MASK.png"), size, mask=True)
        assembled = Image.new("L", tuple(size))
        coverage = Image.new("L", tuple(size))
        masks = {}
        for key, slot in page["slots"].items():
            require(slot["native_mask"] == f"masks/{key}.png", f"{key}: wrong mask path")
            native = file_image(self.file(f"{prefix}/{slot['native_mask']}"), slot["native"], mask=True)
            masks[key] = native
            active = self.assets[key]["action"] in ("EDIT", "CREATE")
            require(bool(native.getbbox()) == active, f"{key}: mask disagrees with asset action")
            require(("source_sha256" in slot) == ("source" in self.assets[key]), f"{key}: inconsistent source hash")
            production = slot["production"]
            w, h = slot["native"]
            coverage.paste(255, production)
            assembled.paste(scaled(native, scale), production[:2])
            before, bad = exact_native(base.crop(production), scale)
            require(before.size == (w, h) and not bad.getbbox(), f"{key}: target is off-grid")
            if "source_sha256" not in slot:
                require(not before.getbbox(alpha_only=False), f"{key}: target has pixels without a source")
        require(bool(mask.getbbox()) == page["actionable"] and not difference(assembled, mask),
                "Sent page mask disagrees with native slot masks")
        require(not ImageChops.multiply(changed_pixels(base, Image.new("RGBA", base.size)),
                                       ImageChops.invert(coverage)).getbbox(),
                "Sent TARGET has pixels in gutters")
        return page, base, mask, masks, coverage

    def attempts(self, batch):
        folder = self.work / "batches" / self.layout(batch)["id"]
        count = sum(1 for p in folder.glob("attempt-*") if p.is_dir())
        attempts = [folder / "initial", *(folder / f"attempt-{i:02d}" / "return" for i in range(1, count + 1))]
        require(all(path.parent.is_dir() for path in attempts[1:]), "Revision history has missing attempts")
        return attempts

    def receipt(self, folder, batch):
        record = tracked(folder, "receipt.json")
        require(record["manifest_sha256"] == self.hash and record["batch"] == batch
                and sha(folder / "raw.png") == record["raw_sha256"], f"{batch}: return provenance differs")
        if record["attempt"]:
            require(record["correction_sha256"] == sha(folder.parent / "send/correction.json"),
                    f"{batch}: correction package differs from receipt")
        return record

    def latest(self, batch):
        folder = self.attempts(batch)[-1]
        require(folder.is_dir(), f"{batch}: awaiting return")
        return folder, self.receipt(folder, batch)

    def reference_images(self, asset):
        family = indexed(self.plan["families"])[asset["family_id"]]
        refs = indexed(self.plan["references"])
        keys = sorted(set(asset["reference_ids"]) | set(family["reference_ids"]))
        for key in keys:
            evidence = self.record["reference_evidence"][key]
            ref = refs[key]
            if evidence["status"] == "portable" and ref["kind"] != "link" and all(
                ref["rights"][field] for field in ("upload", "redistribute")
            ):
                name = evidence["original"]
                require(name.rsplit(".", 1)[0] == f"references/originals/{key}", "Unexpected reference attachment")
                data = self.file(name)
                require(evidence.get("sha256") == digest(data), f"{key}: reference hash differs")
                yield key, name, data


def scan_sheet(session, stage, page, base, mask, masks, coverage, image):
    change = changed_pixels(base, image)
    blocked = ImageChops.multiply(change, ImageChops.invert(mask))
    bleed = ImageChops.multiply(change, ImageChops.invert(coverage))
    errors = []
    page_metrics = {"protected_pixels_changed": blocked.histogram()[255],
                    "gutter_pixels_changed": bleed.histogram()[255], "protected_bounds": blocked.getbbox()}
    if blocked.getbbox():
        errors.append("protected-pixels-changed")
        (stage / "PROTECTED-DIFF.png").write_bytes(png_bytes(blocked))
    if bleed.getbbox():
        errors.append("bleed-or-page-background")
    (stage / "crops").mkdir()
    (stage / "candidate").mkdir()
    slots = {}
    for key, slot in sorted(page["slots"].items()):
        asset = session.assets[key]
        rect = slot["production"]
        crop = image.crop(rect)
        native_mask = masks[key]
        rules = session.policy["raster"].get(key, {})
        before, _ = exact_native(base.crop(rect), page["scale"])
        native, grid = recover(crop, page["scale"], native_mask, rules.get("normalization", {}))
        flags = []
        slot_errors = ["nonuniform-grid"] if grid["unresolved"] else []
        if blocked.crop(rect).getbbox():
            slot_errors.append("protected-slot-changed")
        if grid["repaired"]:
            flags.append("normalized-opaque-rgb-review-required")
        metrics = {}
        if native_mask.getbbox() and not grid["unresolved"]:
            metrics, raster_errors, raster_flags = raster_report(
                native, before, asset, session.plan["art_bible"]["palettes"], rules)
            flags.extend(raster_flags)
            slot_errors.extend(raster_errors)
        if native_mask.getbbox():
            (stage / "crops" / f"{key}.png").write_bytes(png_bytes(crop))
        candidate = None
        if native_mask.getbbox() and not slot_errors and not errors:
            candidate = f"candidate/{key}.png"
            (stage / candidate).write_bytes(png_bytes(native))
        slots[key] = {"grid": grid, "metrics": metrics, "errors": slot_errors, "flags": flags, "candidate": candidate,
                      "native_rgba_sha256": digest(native.tobytes()) if not slot_errors else None}
    return errors, page_metrics, slots


def correction_inputs(session, batch, attempt):
    spec = tracked(attempt / "send", "correction.json")
    require(spec["manifest_sha256"] == session.hash and spec["batch"] == batch
            and attempt.name == f"attempt-{spec['attempt']:02d}", "Wrong correction package")
    parent = inside(session.work, spec["parent"])
    parents = [folder.resolve() for folder in session.attempts(batch)[:spec["attempt"]]]
    require(parent in parents, "Correction parent is outside this batch history")
    require(sha(parent / "receipt.json") == spec["parent_receipt_sha256"], "Parent receipt has changed")
    record = session.receipt(parent, batch)
    composite = parent / record["composite"]
    image, _ = file_image(composite.read_bytes(), session.pages[batch]["canvas"])
    region = spec["viewport"]
    require(contained(region, [0, 0, *image.size]), "Correction viewport outside page")
    packet = attempt / "send"
    base, _ = file_image((packet / "RETURN-BASE.png").read_bytes())
    mask = file_image((packet / "REVIEW-MASK.png").read_bytes(), base.size, mask=True)
    approved = file_image((packet / "APPROVED-MASK.png").read_bytes(), base.size, mask=True)
    require(not difference(image.crop(region), base), "Correction base differs from parent")
    page, _, sent_mask, _, _ = session.page_inputs(batch)
    expected = Image.new("L", base.size)
    expected_return = page["return"].removesuffix("-RETURN.png") + f"-REVIEW-{spec['attempt']:02d}-RETURN.png"
    require(spec["return"] == expected_return, "Correction filename differs from this attempt")
    for key, edit in spec["edits"].items():
        slot = page["slots"][key]
        native = edit["native_rect"]
        require(contained(native, [0, 0, *slot["native"]]), f"{key}: correction native rectangle differs")
        physical = [origin + value * page["scale"] for origin, value in zip(slot["production"][:2] * 2, native)]
        local = [value - offset for value, offset in zip(physical, region[:2] * 2)]
        require(physical == edit["page_rect"] and local == edit["physical_rect"]
                and contained(local, [0, 0, *base.size]), f"{key}: correction rectangles differ")
        expected.paste(sent_mask.crop(physical), local[:2])
    require(all(pos % page["scale"] == 0 for pos in region) and mask.getbbox()
            and not difference(mask, expected)
            and not ImageChops.multiply(mask, approved).getbbox(), "Correction mask crosses protected pixels")
    require(outside_hash(base, mask) == spec["protected_rgba_sha256"], "Correction protection hash differs")
    return spec, image, base, mask, record["source_chain"]


def outside_hash(image, mask):
    return digest(Image.composite(Image.new("RGBA", image.size), image, mask).tobytes())


def ingest(session, batch, returned, source, attempt_number=None, *, transport_receipt=None):
    page, base, mask, masks, coverage = session.page_inputs(batch)
    require(page["actionable"], f"{batch}: batch is protected")
    attempts = session.attempts(batch)
    correction = None
    if attempt_number is None:
        output, expected = attempts[0], page["return"]
        require(len(attempts) == 1, "A revision already exists for this batch")
    else:
        require(0 < attempt_number == len(attempts) - 1, "Return must match the newest correction attempt")
        output = attempts[attempt_number]
        correction = correction_inputs(session, batch, output.parent)
        expected = correction[0]["return"]
    require(returned.stat().st_size <= MAX_RETURN_BYTES, "Return exceeds the local file limit")
    raw = returned.read_bytes()
    require(len(raw) <= MAX_RETURN_BYTES, "Return exceeds the local file limit")
    details, errors, slots, metrics, composite = {}, [], {}, {}, None
    source_chain = [*(correction[4] if correction else []), source]
    with staged(output) as stage:
        (stage / "raw.png").write_bytes(raw)
        if returned.name != expected:
            errors.append(f"return-name: expected {expected}, got {returned.name}")
        try:
            image, details = file_image(raw)
            dimensions = correction[2].size if correction else tuple(page["canvas"])
            require(image.size == dimensions, f"Canvas differs: expected {dimensions}, got {image.size}")
            require(details["has_alpha"] or base.getchannel("A").getextrema() == (255, 255),
                    "Return has no real alpha channel or PNG transparency")
            if correction:
                spec, parent, viewport, selection, _ = correction
                require(outside_hash(image, selection) == spec["protected_rgba_sha256"],
                        "correction-changed-protected-pixels")
                parent.paste(Image.composite(image, viewport, selection), spec["viewport"][:2])
                image = parent
            if not errors:
                composite = "composite.png"
                (stage / composite).write_bytes(png_bytes(image))
                errors, metrics, slots = scan_sheet(session, stage, page, base, mask, masks, coverage, image)
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
            errors.append(str(exc))
        flags = ["embedded-color-profile-review-required"] if any(
            key in details for key in ("icc_profile_sha256", "gamma")) else []
        result = {
            "version": 1, "manifest_sha256": session.hash, "batch": batch, "source": source, "source_chain": source_chain,
            "cloud_receipt": transport_receipt,
            "source_name": returned.name, "expected_name": expected, "raw_sha256": digest(raw),
            "attempt": attempt_number, "sent_base_sha256": session.record["files"][f"{page['path']}/TARGET.png"]["sha256"],
            "sent_mask_sha256": session.record["files"][f"{page['path']}/MASK.png"]["sha256"],
            "correction_sha256": sha(output.parent / "send/correction.json") if correction else None,
            "png": details, "errors": errors, "flags": flags, "metrics": metrics, "slots": slots,
            "composite": composite, "technical_pass": not errors and not any(row["errors"] for row in slots.values()),
            "files": file_records(stage),
        }
        write_json(stage / "receipt.json", result)
    return result


def proportions(session, batch, folder, result):
    page, before, _, _, _ = session.page_inputs(batch)
    after, _ = file_image((folder / result["composite"]).read_bytes(), page["canvas"])
    for key, slot in sorted(page["slots"].items()):
        if not result["slots"][key]["candidate"] and not (folder / "crops" / f"{key}.png").is_file():
            continue
        rect = slot["production"]
        initial, _ = exact_native(before.crop(rect), page["scale"])
        returned, bad = exact_native(after.crop(rect), page["scale"])
        # A nonuniform return is shown at physical resolution as well. The 1x
        # sample on the sheet is diagnostic only; it does not become a candidate.
        rows = [("Antes", initial), ("Amostra 1x do retorno" if bad.getbbox() else "Retorno", returned)]
        candidate = result["slots"][key]["candidate"]
        if candidate:
            rows.append(("Candidato", file_image((folder / candidate).read_bytes())[0]))
        yield key, rows


def review(session, batch, out):
    folder, result = session.latest(batch)
    require(result["composite"], "This return has no valid review canvas; see receipt.json")
    with staged(out) as stage:
        decisions = {}
        report = ["# Revisão visual", "",
                  "Abra o crop físico para conferir a grade. Compare a 1× e em ampliação inteira.",
                  "Em checks, descreva observações específicas. Em flags, responda a cada alerta por escrito.",
                  "Para cada decisão, registre evidência em um arquivo local relativo a este formulário.", ""]
        for key, rows in proportions(session, batch, folder, result):
            asset = session.assets[key]
            native = asset["raster"]["native"]
            factor = min(8, max(1, 1024 // max(native)))
            (stage / f"{key}-retorno-fisico.png").write_bytes((folder / "crops" / f"{key}.png").read_bytes())
            for ref_id, name, raw in session.reference_images(asset):
                ref = stage / "references" / Path(name).name
                ref.parent.mkdir(exist_ok=True)
                ref.write_bytes(raw)
                with Image.open(io.BytesIO(raw)) as image:
                    if max(image.size) <= 128:
                        rows.append((f"Referência {ref_id}", image.convert("RGBA")))
            contact(stage / f"{key}-1x.png", rows, 1)
            contact(stage / f"{key}-{factor}x-comparativo.png", rows, factor)
            slots = result["slots"][key]
            report.extend([f"## {key} · {asset['name']}", "", asset["brief"]["acceptance"], "",
                           f"Erros e alertas — {', '.join(slots['errors'] + slots['flags'] + result['flags']) or 'nenhum'}",
                           "Referências", ""])
            family = indexed(session.plan["families"])[asset["family_id"]]
            references = indexed(session.plan["references"])
            for ref_id in sorted(set(asset["reference_ids"]) | set(family["reference_ids"])):
                ref = references[ref_id]
                report.append(f"- {ref_id} · {ref['title']} · {ref['observation']} · {ref['source']}")
            report.append("")
            candidate = slots["candidate"]
            decisions[key] = {"decision": "pending", "candidate_sha256": sha(folder / candidate) if candidate else None,
                              "checks": dict.fromkeys(ART_CHECKS, ""), "evidence": [],
                              "flags": dict.fromkeys(slots["flags"] + result["flags"], "")}
        write_text(stage / "REVIEW.md", "\n".join(report))
        write_json(stage / "decisions.json", {"receipt_sha256": sha(folder / "receipt.json"), "assets": decisions})


def correct(session, batch, defects_path, full_page=False):
    require(not (session.work / "integration").exists(), "This import already has a journal; start a new session")
    page, _, original_mask, _, _ = session.page_inputs(batch)
    attempts = session.attempts(batch)
    number = len(attempts)
    budget = session.policy["review_budget"]
    require(number <= budget["per_batch"], f"{batch}: BLOCKED — revision budget exhausted")
    require(attempts[-1].exists(), "Await the pending correction before generating another")
    defects = read_json(defects_path)
    require(isinstance(defects, dict) and defects.keys() <= page["slots"].keys() and defects,
            "Supply observed defects keyed by editable ID")
    previous = Counter()
    parent, last = None, None
    for receipt in attempts:
        if receipt != attempts[0]:
            previous.update(tracked(receipt.parent / "send", "correction.json")["edits"].keys())
        trial = session.receipt(receipt, batch)
        if trial["composite"]:
            parent, last = receipt, trial
    require(parent and not last["errors"], "Return must match the canvas and protected regions before local revision")
    image, _ = file_image((parent / last["composite"]).read_bytes(), page["canvas"])
    allowed = Image.new("L", image.size)
    approval = Image.new("L", image.size)
    edits = {}
    scale = page["scale"]
    for key, edit in sorted(defects.items()):
        require(key not in budget["critical"] or previous[key] < budget["per_critical_asset"],
                f"{key}: BLOCKED — focal revision budget exhausted")
        require(isinstance(edit, dict) and edit.keys() <= {"defect", "native_rect"} and notes(edit.get("defect")),
                f"{key}: describe the observed defect")
        slot = page["slots"][key]
        bounds = [0, 0, *slot["native"]]
        rect = edit.get("native_rect", bounds)
        require(isinstance(rect, list) and len(rect) == 4 and all(type(i) is int for i in rect)
                and contained(rect, bounds), f"{key}: invalid native defect rectangle")
        px = [value * scale + origin for value, origin in zip(rect, slot["production"][:2] * 2)]
        local = original_mask.crop(px)
        require(local.getbbox(), f"{key}: defect intersects no editable pixels")
        allowed.paste(local, px[:2])
        edits[key] = {**edit, "native_rect": rect, "page_rect": px}
    for key, slot in page["slots"].items():
        if key not in edits and last["slots"][key]["native_rgba_sha256"]:
            approval.paste(255, slot["production"])
    rects = [edit["page_rect"] for edit in edits.values()]
    x, y = (min(rect[axis] for rect in rects) for axis in (0, 1))
    right, bottom = (max(rect[axis] for rect in rects) for axis in (2, 3))
    margin = scale * 2
    viewport = ([0, 0, *image.size] if full_page else
                [max(0, x - margin), max(0, y - margin), min(image.width, right + margin),
                 min(image.height, bottom + margin)])
    local_base, local_mask = image.crop(viewport), allowed.crop(viewport)
    expected = page["return"].removesuffix("-RETURN.png") + f"-REVIEW-{number:02d}-RETURN.png"
    destination = attempts[0].parent / f"attempt-{number:02d}"
    with staged(destination) as stage:
        packet = stage / "send"
        (packet / "crops").mkdir(parents=True)
        for key, edit in edits.items():
            edit["physical_rect"] = [v - origin for v, origin in zip(edit["page_rect"], viewport[:2] * 2)]
            (packet / "crops" / f"{key}.png").write_bytes(png_bytes(image.crop(page["slots"][key]["production"])))
        for name, pixels in {"RETURN-BASE": local_base, "REVIEW-MASK": local_mask,
                             "APPROVED-MASK": approval.crop(viewport)}.items():
            (packet / f"{name}.png").write_bytes(png_bytes(pixels))
        refs = {}
        for key in edits:
            relevant = session.assets[key]["reference_ids"]
            for ref_id, name, raw in session.reference_images(session.assets[key]):
                if ref_id in relevant:
                    refs[f"references/{Path(name).name}"] = raw
        for name, raw in refs.items():
            (packet / name).parent.mkdir(exist_ok=True)
            (packet / name).write_bytes(raw)
        write_text(packet / "prompt.txt", review_prompt(session.plan, {**page, "canvas": local_base.size}, edits))
        upload = ["RETURN-BASE.png", "REVIEW-MASK.png", *sorted(refs)]
        write_text(packet / "HANDOFF.md",
                   "# Correção localizada\n\nCole `prompt.txt` no Nano Banana 3 e anexe os arquivos listados abaixo. "
                   "Os crops servem para inspeção. Baixe o PNG RGBA original com fundo transparente. Dê ao arquivo "
                   f"o nome `{expected}` e faça upload no ChatGPT. Preserve o canvas "
                   f"{local_base.width}×{local_base.height}.\n\n"
                   + "\n".join(f"- {item}" for item in upload))
        write_json(packet / "correction.json", {
            "version": 1, "batch": batch, "attempt": number, "manifest_sha256": session.hash,
            "parent": parent.relative_to(session.work).as_posix(), "parent_receipt_sha256": sha(parent / "receipt.json"),
            "return": expected, "viewport": viewport, "edits": edits, "upload": upload,
            "protected_rgba_sha256": outside_hash(local_base, local_mask), "files": file_records(packet),
        })
    return destination / "send"


def main():
    from art_return_api import command as api_command
    from art_return_install import apply_plan, finalize, make_plan, rollback, verify

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    cmd = commands.add_parser("start")
    cmd.add_argument("package", type=Path)
    cmd.add_argument("work", type=Path)
    cmd.add_argument("--policy", type=Path)
    for name in ("ingest", "review", "correct", "verify", "plan", "apply", "rollback", "approve", "cloud"):
        commands.add_parser(name).add_argument("work", type=Path)
    for name in ("ingest", "review", "correct", "cloud"):
        commands.choices[name].add_argument("batch")
    cmd = commands.choices["ingest"]
    cmd.add_argument("png", type=Path)
    cmd.add_argument("--source", choices=("manual", "api-export", "synthetic"), default="manual")
    cmd.add_argument("--attempt", type=int)
    commands.choices["review"].add_argument("out", type=Path)
    commands.choices["correct"].add_argument("defects", type=Path)
    commands.choices["correct"].add_argument("--full-page", action="store_true")
    for name in ("verify", "plan", "apply", "rollback", "approve"):
        commands.choices[name].add_argument("--root", type=Path, required=True)
    for name in ("verify", "plan"):
        cmd = commands.choices[name]
        cmd.add_argument("--resources", type=Path, action="append", default=[])
        cmd.add_argument("--external", type=Path, action="append", default=[])
        cmd.add_argument("--bindings", type=Path)
        cmd.add_argument("--out", type=Path, required=True)
    cmd = commands.choices["plan"]
    cmd.add_argument("--decisions", type=Path, action="append", required=True)
    cmd = commands.choices["apply"]
    cmd.add_argument("plan", type=Path)
    cmd.add_argument("--sha256", required=True)
    commands.choices["approve"].add_argument("evidence", type=Path)
    cmd = commands.choices["cloud"]
    cmd.add_argument("--cloud-project", required=True)
    cmd.add_argument("--model", required=True)
    cmd.add_argument("--max-calls", type=int, required=True)
    cmd.add_argument("--estimate-usd", required=True)
    cmd.add_argument("--budget-usd", required=True)
    cmd.add_argument("--out", type=Path)
    cmd.add_argument("--authorize")
    cmd.add_argument("--retry-reason")
    cmd.add_argument("--attempt", type=int)
    args = parser.parse_args()
    try:
        if args.command == "start":
            start(args.package, args.work, args.policy)
            print(args.work)
            return 0
        if args.command == "apply":
            apply_plan(Session(args.work), args.root, args.plan, args.sha256)
        elif args.command == "rollback":
            rollback(Session(args.work), args.root)
        elif args.command == "approve":
            finalize(Session(args.work), args.root, args.evidence)
        else:
            session = Session(args.work)
            if args.command == "cloud":
                return api_command(session, args)
            if args.command == "ingest":
                result = ingest(session, args.batch, args.png, args.source, args.attempt)
                print("TECHNICAL_PASS" if result["technical_pass"] else "REJECTED")
                return 0 if result["technical_pass"] else 1
            if args.command == "verify":
                return verify(session, args.root, args.resources, args.external, args.bindings, args.out)
            if args.command == "plan":
                print(make_plan(session, args.root, args.resources, args.external, args.bindings, args.decisions, args.out))
            if args.command == "review":
                review(session, args.batch, args.out)
                print(args.out)
            if args.command == "correct":
                print(correct(session, args.batch, args.defects, args.full_page))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, Image.DecompressionBombError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
