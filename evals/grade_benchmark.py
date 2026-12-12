"""Grade trial artifacts with the same MDK and independent runtime tests."""

import argparse
import re
import shutil
import sys
import tomllib
import zipfile
from pathlib import Path

from benchmark import HERE, MDK, ROOT, WRAPPER, fingerprint, load, prepare_mdk, save

QA = ROOT / ".agents/skills/mc-quality-assurance/scripts"
sys.path.insert(0, str(QA))
from qa import GAME_TEST_PASS, gradle, jar_issues, read_log

GATES = HERE / "gates-1.21.1"
RUNTIME = {"waymark": ("WaymarkGate.java", 3), "camp-ration": ("CampRationGate.java", 2)}
PINNED = ("build.gradle", "settings.gradle", "gradle.properties", "gradle/wrapper/gradle-wrapper.properties",
          "gradle/wrapper/gradle-wrapper.jar")
PACKAGING_FILTER = b"sourceSets.main.resources.exclude('.cache/**')"
PACKAGING_FILTERS = {PACKAGING_FILTER, b"tasks.named('processResources') { exclude '.cache/**' }"}


def stage_gate(project, java, frozen=None):
    shutil.copytree((frozen or GATES) / "src", project / "src", dirs_exist_ok=True)
    target = project / "src/gameTest/java/dev/mqdk/benchmark/gates"
    target.mkdir(parents=True, exist_ok=False)
    shutil.copy2(java, target)
    data = project / "src/gameTest/resources/data/mqdkbench_tests/structure"
    data.mkdir(parents=True, exist_ok=False)
    empty = frozen / "empty.nbt" if frozen else WRAPPER / "src/gameTest/resources/data/mqdkgametests/structure/empty.nbt"
    shutil.copy2(empty, data)


def verify_pins(source, project, metadata_template=MDK):
    differences = []
    packaging_changes = []
    for name in PINNED:
        candidate = source / name
        expected = (project / name).read_bytes()
        actual = candidate.read_bytes() if candidate.is_file() else None
        if actual == expected:
            continue
        if name == "build.gradle" and actual:
            supplied_lines = actual.splitlines()
            supplied = b"\n".join(line for line in supplied_lines if line.strip() not in PACKAGING_FILTERS).rstrip()
            original = b"\n".join(line for line in expected.splitlines() if line.strip() not in PACKAGING_FILTERS).rstrip()
            if supplied == original:
                if any(line.strip() in PACKAGING_FILTERS for line in supplied_lines):
                    packaging_changes.append("excluded datagen .cache")
                continue
        differences.append(name)
    metadata = Path("src/main/resources/META-INF/neoforge.mods.toml")
    try:
        supplied = tomllib.loads((source / metadata).read_text(encoding="utf-8"))
        original = tomllib.loads((metadata_template / metadata).read_text(encoding="utf-8"))
        if supplied.get("dependencies") != original["dependencies"]:
            differences.append(metadata.as_posix())
    except (OSError, ValueError):
        differences.append(metadata.as_posix())

    return {"pins": "fail" if differences else "pass", "changed_pins": differences,
            "packaging_changes": packaging_changes}


def grade_case(trials, key, case, out, timeout):
    agent = load(trials / key / "agent.json")
    source = trials / "workspaces" / key
    out.mkdir(parents=True, exist_ok=False)
    project = out / "project"
    snapshot = trials / "inputs/mdk"
    expected_mdk = snapshot if snapshot.is_dir() else MDK
    prepare_mdk(project, expected_mdk)
    proof = {"key": key, "agent": agent, **verify_pins(source, project, expected_mdk)}
    gate = case.get("gate")
    frozen_gates = trials / "inputs/gates" if gate else None
    delivered = source / "build/libs/mqdk-benchmark-1.0.0.jar"
    if delivered.is_file():
        try:
            with zipfile.ZipFile(delivered) as jar:
                prefix = "data/mqdkbench/recipe/"
                proof["delivered_jar_recipe_count"] = sum(n.startswith(prefix) and n.endswith(".json")
                                                         for n in jar.namelist())
                proof["delivered_jar_datagen_cache"] = any(n.startswith(".cache/") for n in jar.namelist())
                proof["delivered_jar_missing"] = sorted(set(case["resources"]) - set(jar.namelist()))
                proof["delivered_jar_issues"] = jar_issues(delivered, ["META-INF/neoforge.mods.toml"],
                                                           [r"^assets/minecraft/", r"mctest.*\.class$", r"^\.cache/"])
        except zipfile.BadZipFile:
            proof["delivered_jar_corrupt"] = True
    else:
        proof["delivered_jar_absent"] = True
    for folder in ("main", "generated", "test"):
        origin = source / "src" / folder
        if origin.is_dir():
            shutil.copytree(origin, project / "src" / folder, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns(".cache", "__pycache__"))
    recipe_resources = list((project / "src/generated/resources/data").rglob("recipe/*.json"))
    needs_datagen = gate.get("datagen", False) if gate else case["id"] == "camp-ration"
    if needs_datagen:
        proof["delivered_generated_recipes"] = len(recipe_resources)
        # Run datagen separately because processResources may have run before the provider.
        code, expired = gradle(project, ["--offline", "runData"], out / "datagen.log", timeout)
        data_log = read_log(out / "datagen.log")
        proof["datagen"] = {"exit": code, "timed_out": expired,
                            "provider_ran": not code and "Starting provider:" in data_log}
        # The independent gate never packages provider bookkeeping.
        build_file = project / "build.gradle"
        text = build_file.read_text(encoding="utf-8")
        if PACKAGING_FILTER.decode() not in text:
            build_file.write_text(text + "\n" + PACKAGING_FILTER.decode() + "\n", encoding="utf-8")
    code, expired = gradle(project, ["--offline", "build"], out / "build.log", timeout)
    proof["build"] = {"exit": code, "timed_out": expired}
    archive = project / "build/libs/mqdk-benchmark-1.0.0.jar"
    if not code and archive.is_file():
        proof["jar_issues"] = jar_issues(archive, ["META-INF/neoforge.mods.toml"], [r"^assets/minecraft/", r"mctest.*\.class$"])
        with zipfile.ZipFile(archive) as jar:
            names = set(jar.namelist())
            expected = [name for name in case["resources"] if "/recipe/" not in name]
            proof["resources_missing"] = sorted(set(expected) - names)
            proof["later_item_definitions"] = sorted(n for n in names if re.match(r"^assets/[^/]+/items/.+\.json$", n))
            proof["png_dimensions"] = {}
            for name in sorted(set(expected) & names):
                if name.endswith(".png"):
                    data = jar.read(name)
                    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
                        proof["png_dimensions"][name] = [int.from_bytes(data[i:i + 4], "big") for i in (16, 20)]
        if gate:
            filename = Path(gate["source"]).name
            java = frozen_gates / case["id"] / filename
            count = gate["tests"]
        else:
            filename, count = RUNTIME[case["id"]]
            java = GATES / "holdout" / filename
        stage_gate(project, java, frozen_gates)
        code, expired = gradle(project, ["--offline", "runGameTestServer"], out / "gametest.log", timeout)
        log = read_log(out / "gametest.log")
        summary = re.search(r"(\d+) GAME TESTS COMPLETE", log)
        expected_count = summary and int(summary.group(1)) == count
        proof["gametest"] = {"exit": code, "timed_out": expired, "expected": count,
                             "ran": int(summary.group(1)) if summary else None,
                             "pass": bool(not code and expected_count and GAME_TEST_PASS.search(log))}
    else:
        proof["gametest"] = {"skip": "No compiled artifact"}
    save(out / "grade.json", proof)
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trials", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--key", action="append", help="Grade only these completed trial IDs")
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()
    trials = args.trials.resolve(strict=True)
    experiment = load(trials / "experiment.json")
    cases = experiment["cases"]
    if experiment.get("gates_sha256") and fingerprint(trials / "inputs/gates") != experiment["gates_sha256"]:
        parser.error("frozen gate files are missing or modified")
    if experiment.get("gates_sha256") and fingerprint(trials / "inputs/mdk") != experiment["mdk_sha256"]:
        parser.error("frozen MDK files are missing or modified")
    args.out.mkdir(parents=True, exist_ok=True)
    for case in cases:
        pattern = case["id"] + "-*-*"
        for result in sorted(trials.glob(pattern)):
            if args.key and result.name not in args.key or not (result / "agent.json").is_file():
                continue
            output = (args.out / result.name).resolve()
            if (output / "grade.json").is_file():
                print(f"{result.name}: already graded", flush=True)
                continue
            proof = grade_case(trials, result.name, case, output, args.timeout)
            print(f"{result.name}: build={proof['build']['exit']} gameTests={proof['gametest']}", flush=True)


if __name__ == "__main__":
    main()
