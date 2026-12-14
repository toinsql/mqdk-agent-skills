"""Stage the self-contained public MQDK source bundle from a Git checkout."""

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from skills import NAMES, ROOT, SOURCE, is_link


ROOT_FILES = {
    ".gitattributes", ".gitignore", "AGENTS.md", "CHANGELOG.md", "README.md",
    "VERSION", "requirements-test.txt",
}
ROOT_DIRS = {
    ".github/workflows", "docs", "evals", "fixtures/neoforge-1.21.1",
    "fixtures/visual-lab-1.21.1", "fixtures/art-pack", "fixtures/rigs", "fixtures/vfx", "scripts", "tests",
}
LOCAL_DIRS = {".git", ".gradle", ".mqdk", ".mqdk-work", ".venv", "__pycache__", "build", "run"}


def bundle_files():
    result = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached"], cwd=ROOT,
    )
    directories = ROOT_DIRS | {f".agents/skills/{name}" for name in NAMES}
    files = []
    for name in sorted(set(result.decode("utf-8").split("\0")) - {""}):
        path = Path(name)
        if LOCAL_DIRS.intersection(path.parts) or path.suffix in {".pyc", ".log", ".sparkprofile"}:
            continue
        if name not in ROOT_FILES and not any(path.is_relative_to(directory) for directory in directories):
            continue
        if path.suffix == ".jar" and not name.endswith("/gradle/wrapper/gradle-wrapper.jar"):
            continue
        source = ROOT / path
        if not source.is_file() or source.resolve() != source or any(
            is_link(parent) for parent in (source, *source.parents) if parent.is_relative_to(ROOT)
        ):
            raise ValueError(f"Missing or linked bundle input: {name}")
        files.append(path)
    required = {Path(name) for name in ROOT_FILES} | {
        Path("scripts/skills.py"), Path("scripts/public_bundle.py"), Path("fixtures/art-pack/plan.json"),
        Path(".agents/skills/mc-art-orchestrator/scripts/art_pack.py"),
        Path("fixtures/rigs/README.md"), Path("fixtures/vfx/README.md"),
        *(SOURCE.relative_to(ROOT) / name / "SKILL.md" for name in NAMES),
        *(Path(f"fixtures/{name}/gradle/wrapper/gradle-wrapper.jar")
          for name in ("neoforge-1.21.1", "visual-lab-1.21.1")),
    }
    missing = required.difference(files)
    if missing:
        raise ValueError(f"Missing release inputs: {sorted(map(str, missing))}")
    return files


def stage(destination):
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("VERSION must be a numbered MQDK release")
    if destination.exists() or is_link(destination):
        raise ValueError(f"Expected a new staging directory: {destination}")
    files = bundle_files()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".mqdk-public-", dir=destination.parent) as temporary:
        candidate = Path(temporary) / "bundle"
        for path in files:
            target = candidate / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / path, target)
        if (candidate / "VERSION").read_text(encoding="utf-8").strip() != version:
            raise ValueError("VERSION changed during staging")
        candidate.rename(destination)
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new staging directory")
    args = parser.parse_args()
    try:
        count = stage(args.destination.resolve())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Staged {count} MQDK files at {args.destination}")


if __name__ == "__main__":
    main()
