"""Inspect, install, update or remove the MQDK skills without touching other skills."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / ".agents" / "skills"
NAMES = ("mc-art-direction", "mc-art-orchestrator", "mc-asset-craft", "mc-game-design",
         "mc-game-feel", "mc-knowledge-evolution", "mc-quality-assurance", "mc-quality-orchestrator")
USER_SKILLS = Path.home() / ".agents" / "skills"
MANIFEST = ".mqdk-installed.json"


def is_link(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def fingerprint(directory):
    if is_link(directory) or not directory.is_dir():
        raise ValueError(f"expected a plain skill directory: {directory}")
    files = {}
    for path in sorted(directory.rglob("*")):
        if is_link(path):
            raise ValueError(f"linked path inside managed skill: {path}")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            files[path.relative_to(directory).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def read_manifest(root):
    path = root / MANIFEST
    if is_link(path):
        raise ValueError(f"linked manifest: {path}")
    if not path.exists():
        return {}
    saved = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(saved, dict) or saved.get("owner") != "mqdk" or saved.get("format") != 1:
        raise ValueError(f"unrecognized manifest: {path}")
    skills = saved.get("skills")
    if not isinstance(skills, dict) or set(skills) - set(NAMES) or any(
        not isinstance(entry, dict) for entry in skills.values()
    ):
        raise ValueError("manifest references unrecognized skills")
    return skills


def build_plan(root, mode):
    managed = read_manifest(root)
    desired = {}
    for name in NAMES:
        directory = root / name
        previous = managed.get(name)
        exists = directory.exists() or is_link(directory)
        if mode == "remove" and previous is None:
            continue
        if exists:
            if previous is None:
                raise ValueError(f"destination already owns the name {name}: {directory}")
            if fingerprint(directory) != previous:
                raise ValueError(f"locally modified skill: {directory}")
        if mode in ("install", "update"):
            desired[name] = fingerprint(SOURCE / name)
            if "SKILL.md" not in desired[name]:
                raise ValueError(f"missing SKILL.md in {name}")
    return managed, desired


def git_boundary(pwd):
    try:
        found = subprocess.run(["git", "-C", str(pwd), "rev-parse", "--show-toplevel"],
                               capture_output=True, encoding="utf-8", check=False)
    except FileNotFoundError:
        return pwd
    return Path(found.stdout.strip()).resolve() if found.returncode == 0 else pwd


def duplicate_check(root, workspace, global_mode):
    project = workspace.resolve()
    boundary = git_boundary(project)
    scan = [project / ".agents/skills"]
    for parent in project.parents:
        if not parent.is_relative_to(boundary):
            break
        scan.append(parent / ".agents/skills")
    if not global_mode:
        scan.append(USER_SKILLS)
    for skills in scan:
        if skills.resolve() == root.resolve() or (global_mode and skills.resolve() == SOURCE.resolve()):
            continue
        collisions = [name for name in NAMES if (skills / name / "SKILL.md").is_file()]
        if collisions:
            raise ValueError(f"duplicate visible skill(s) in {skills}: {', '.join(collisions)}")


@contextmanager
def locked(root):
    root.mkdir(parents=True, exist_ok=True)
    lock = root / ".mqdk-lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as exc:
        raise ValueError(f"another install or interrupted operation holds {lock}") from exc
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(f"{os.getpid()}\n")
        yield
    finally:
        lock.unlink(missing_ok=True)


def apply(root, managed, desired):
    changed = [name for name in sorted(managed.keys() | desired.keys())
               if managed.get(name) != desired.get(name) or
               (name in desired and not (root / name).is_dir())]
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip() if desired else None
    if not changed:
        if not desired or json.loads((root / MANIFEST).read_text(encoding="utf-8")).get("version") == version:
            return 0
    # Stage and back up on the same volume. The old manifest remains valid until commit.
    staging = Path(tempfile.mkdtemp(prefix=".mqdk-stage-", dir=root.parent))
    moved = []
    placed = []
    try:
        for name in changed:
            if name in desired:
                staged = staging / f"new-{name}"
                shutil.copytree(SOURCE / name, staged, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                if fingerprint(staged) != desired[name]:
                    raise ValueError(f"source changed during install: {name}")
        manifest = staging / MANIFEST
        if desired:
            manifest.write_text(json.dumps({
                "owner": "mqdk", "format": 1, "version": version,
                "skills": desired,
            }, indent=2) + "\n", encoding="utf-8")
        for name in changed:
            target = root / name
            if target.exists():
                (root / name).rename(staging / f"old-{name}")
                moved.append(name)
            if name in desired:
                (staging / f"new-{name}").rename(target)
                placed.append(name)
        if desired:
            os.replace(manifest, root / MANIFEST)
        else:
            (root / MANIFEST).unlink(missing_ok=True)
    except BaseException:
        try:
            for name in reversed(placed):
                (root / name).rename(staging / f"new-{name}")
            for name in reversed(moved):
                (staging / f"old-{name}").rename(root / name)
        except OSError as exc:
            print(f"Rollback incomplete. Recover backups in {staging}", file=sys.stderr)
            raise exc
        shutil.rmtree(staging)
        raise
    shutil.rmtree(staging)
    return len(changed)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("status", "install", "update", "remove"))
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--project", type=Path)
    scope.add_argument("--user", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        workspace = args.project or Path.cwd()
        workspace = workspace.resolve(strict=True)
        if not workspace.is_dir():
            raise ValueError("workspace must be a directory")
        target = (USER_SKILLS if args.user else workspace / ".agents/skills").absolute()
        if args.mode == "status":
            owned = read_manifest(target)
            for name in NAMES:
                path = target / name
                if name in owned:
                    state = "missing" if not path.exists() else (
                        "managed" if fingerprint(path) == owned[name] else "modified"
                    )
                else:
                    state = "unmanaged" if path.exists() or is_link(path) else "absent"
                print(f"{name}: {state}")
            return 0
        if target.resolve() == SOURCE.resolve():
            raise ValueError("repository already discovers the canonical MQDK skills")
        if is_link(target) or is_link(target.parent):
            raise ValueError("installation path is linked")
        if args.mode != "remove":
            duplicate_check(target, workspace, args.user)
        if args.dry_run:
            owned, desired = verified_plan(target, args.mode)
            print(f"{target}: {len(owned)} currently managed, {len(desired)} planned")
            return 0
        if args.mode == "remove" and not target.is_dir():
            print(f"0 skill folders changed in {target}")
            return 0
        with locked(target):
            owned, desired = verified_plan(target, args.mode)
            changed = apply(target, owned, desired)
        print(f"{changed} skill folders changed in {target}")
        return 0
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


def verified_plan(target, mode):
    owned, desired = build_plan(target, mode)
    if mode == "update" and not owned:
        raise ValueError("run install before update")
    if mode == "install" and owned and owned != desired:
        raise ValueError("run update for a previously installed version")
    if desired and not (ROOT / "VERSION").read_text(encoding="utf-8").strip():
        raise ValueError("the MQDK distribution has an empty VERSION")
    return owned, desired


if __name__ == "__main__":
    sys.exit(main())
