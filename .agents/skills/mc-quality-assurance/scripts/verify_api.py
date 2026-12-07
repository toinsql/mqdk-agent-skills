"""Check the MQDK profile's documented Java API anchors against resolved artifacts."""

import argparse
import json
import subprocess
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

from qa import HERE, jdk_tool

ANCHORS = HERE.parent / "references" / "neoforge-1.21.1" / "api-anchors.json"


def verify(jars, groups):
    expected = {name: terms for group in groups.values() for name, terms in group.items()}
    missing = expected.copy()
    batch = defaultdict(dict)
    for jar in jars:
        if not zipfile.is_zipfile(jar):
            continue
        with zipfile.ZipFile(jar) as archive:
            members = set(archive.namelist())
        for name in tuple(missing):
            if name.replace(".", "/") + ".class" in members:
                batch[jar][name] = missing.pop(name)
    failures = [f"missing class {name}" for name in missing]
    javap = jdk_tool("javap")
    for jar, names in batch.items():
        output = subprocess.run([javap, "-classpath", str(jar), "-public", *names],
                                capture_output=True, text=True, encoding="utf-8",
                                errors="replace", timeout=40, check=True)
        sections = output.stdout.split("\n}")
        for name, terms in names.items():
            markers = (f"class {name}", f"interface {name}")
            match = next((section for section in sections
                          if any(marker in section for marker in markers)), "")
            failures.extend(f"missing member {name} :: {term}" for term in terms if term not in match)
            if not match:
                failures.append(f"missing javap declaration {name}")
    return len(expected), failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", action="append", type=Path, default=[])
    parser.add_argument("--classpath", type=Path)
    parser.add_argument("--group", action="append")
    args = parser.parse_args()
    try:
        paths = args.jar.copy()
        if args.classpath:
            manifest = json.loads(args.classpath.read_text(encoding="utf-8"))
            paths.extend(Path(path) for path in manifest["files"])
        if not paths:
            raise ValueError("supply --classpath or --jar")
        groups = json.loads(ANCHORS.read_text(encoding="utf-8"))
        if args.group:
            groups = {group: groups[group] for group in args.group}
        count, failures = verify(paths, groups)
        for failure in failures:
            print(failure)
        print(f"{count} documented classes checked, {len(failures)} failure(s)")
        return int(bool(failures))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print(f"API probe failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
