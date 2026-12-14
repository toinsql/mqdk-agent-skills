"""Prepare and run paired Codex trials in fresh Windows MDKs."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from run import ROOT, SKILLS, discovered, load


HERE = Path(__file__).resolve().parent
MDK = HERE / "mdk-1.21.1"
WRAPPER = ROOT / "fixtures/neoforge-1.21.1"
JAHROME = "22fce5ac4bb0fd5b4bbe653848350558f7e6349a"
FEATURES = ("plugins", "apps", "hooks", "memories", "multi_agent", "multi_agent_v2",
            "skill_mcp_dependency_install")
COMPILE_TASK = re.compile(r"^> Task :[\w:.-]*compileJava(?: (\S+))?\s*$", re.MULTILINE)


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def fingerprint(directory):
    digest = hashlib.sha256()
    for path in sorted(p for p in directory.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        digest.update(path.relative_to(directory).as_posix().encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def prepare_mdk(destination, template=MDK):
    shutil.copytree(template, destination)
    for path in ("gradlew", "gradlew.bat", "gradle/wrapper/gradle-wrapper.properties", "gradle/wrapper/gradle-wrapper.jar"):
        target = destination / path
        if not target.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(WRAPPER / path, target)


def copy_gate_inputs(source, snapshot, cases):
    gate_root = HERE / "gates-1.21.1"
    target = snapshot / "gates"
    shutil.copytree(gate_root / "src", target / "src")
    shutil.copy2(WRAPPER / "src/gameTest/resources/data/mqdkgametests/structure/empty.nbt", target)
    for case in cases:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", case["id"]):
            raise ValueError(f"invalid case id: {case['id']}")
        gate = case["gate"]
        path = source.parent / gate["source"]
        if (Path(gate["source"]).is_absolute() or not path.resolve().is_relative_to(source.parent.resolve())
                or path.suffix != ".java" or type(gate["tests"]) is not int or gate["tests"] < 1):
            raise ValueError(f"invalid Java gate for {case['id']}")
        folder = target / case["id"]
        folder.mkdir()
        shutil.copy2(path, folder)


def round_arms(jahrome, current, candidate=None):
    if candidate is None:
        return {"A": [], "B": [jahrome], "C": [jahrome, current]}
    return {"B": [jahrome], "C": [jahrome, current], "D": [jahrome, candidate]}


def skill_config(paths):
    return "skills.config=[" + ",".join(
        '{path=' + json.dumps(p.as_posix(), ensure_ascii=False) + ',enabled=false}' for p in sorted(paths)
    ) + "]"


def options():
    return [flag for feature in FEATURES for flag in ("--disable", feature)]


def enabled(cwd, codex, config):
    skills = discovered(cwd, codex, 45, [*options(), "-c", config])
    return [s for s in skills if s.get("enabled", True)]


def ensure_skills(worktree, codex, directories):
    root = worktree / ".agents" / "skills"
    for source in directories:
        for skill in sorted(source.iterdir()):
            if (skill / "SKILL.md").is_file():
                shutil.copytree(skill, root / skill.name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    expected = {p.resolve() for p in root.glob("*/SKILL.md")}
    found = enabled(worktree, codex, "skills.config=[]")
    excluded = {Path(s["path"]).resolve() for s in found
                if s["scope"] != "system"} - expected
    config = skill_config(excluded)
    observed = enabled(worktree, codex, config)
    if {Path(s["path"]).resolve() for s in observed if s["scope"] != "system"} != expected:
        raise ValueError("Codex discovery did not confirm the requested skill isolation")
    return config, [{"name": s["name"], "scope": s["scope"]} for s in observed]


def process(command, cwd, output, errors, timeout, prompt=None):
    start = time.monotonic()
    with output.open("wb") as log, errors.open("wb") as error_log, subprocess.Popen(
        command, cwd=cwd, stdin=subprocess.PIPE if prompt else subprocess.DEVNULL,
        stdout=log, stderr=error_log
    ) as child:
        try:
            child.communicate(input=prompt.encode("utf-8") if prompt else None, timeout=timeout)
            return {"exit": child.returncode, "seconds": round(time.monotonic() - start, 3), "timeout": False}
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(["taskkill.exe", "/PID", str(child.pid), "/T", "/F"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            if child.poll() is None:
                child.kill()
            child.wait()
            return {"exit": child.returncode, "seconds": round(time.monotonic() - start, 3), "timeout": True}


def measure(path):
    result = {"tool_calls": 0, "shell_calls": 0, "shell_failures": 0, "gradle_calls": 0,
              "mcp_calls": 0, "turn_completed": False, "patch_calls": 0, "observed_compiles": 0}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind = event.get("type")
        if kind == "thread.started":
            result["thread"] = event["thread_id"]
        if kind == "turn.completed":
            result.update(turn_completed=True, usage=event.get("usage"))
        if kind == "turn.failed":
            message = event.get("error", {}).get("message", "")
            result["turn_failure"] = "usage_limit" if "hit your usage limit" in message else "provider_or_agent_error"
        if kind != "item.completed":
            continue
        item = event["item"]
        item_kind = item["type"]
        if item_kind not in {"command_execution", "mcp_tool_call", "web_search", "file_change"}:
            continue
        result["tool_calls"] += 1
        if item_kind == "command_execution":
            result["shell_calls"] += 1
            result["shell_failures"] += item.get("exit_code") not in (0, None)
            result["gradle_calls"] += "gradlew" in item.get("command", "").lower()
            result["observed_compiles"] += sum(
                marker in {"", "FAILED"} for marker in COMPILE_TASK.findall(item.get("aggregated_output", ""))
            )
        result["mcp_calls"] += item_kind == "mcp_tool_call"
        result["patch_calls"] += item_kind == "file_change"
    return result


def launch(args):
    args.out.mkdir(parents=True, exist_ok=False)
    mdk_home = args.out / "workspaces"
    mdk_home.mkdir()
    case_file = (args.cases or HERE / "benchmark-cases.json").resolve(strict=True)
    cases = load(case_file)["holdout"]
    if not cases or len({case["id"] for case in cases}) != len(cases):
        raise ValueError("expected nonempty holdout with distinct case ids")
    requested = set(args.case or [case["id"] for case in cases])
    cases = [case for case in cases if case["id"] in requested]
    if requested != {case["id"] for case in cases}:
        raise ValueError("unknown held-out case")
    jahrome = args.jahrome.resolve(strict=True)
    revision = subprocess.check_output(["git", "-C", str(jahrome), "rev-parse", "HEAD"], text=True).strip()
    if revision != JAHROME or subprocess.check_output(
        ["git", "-C", str(jahrome), "status", "--porcelain", "--", ".agents/skills"], text=True
    ).strip():
        raise ValueError("Jahrome checkout must match the pinned clean skills revision")
    snapshot = args.out / "inputs"
    snapshot.mkdir()
    base_skills = snapshot / "jahrome"
    mqdk_skills = snapshot / "mqdk"
    candidate = snapshot / "mqdk-candidate" if args.baseline else None
    mdk = snapshot / "mdk"
    ignored = shutil.ignore_patterns("__pycache__", "*.pyc")
    shutil.copytree(jahrome / ".agents/skills", base_skills, ignore=ignored)
    baseline = args.baseline.resolve(strict=True) / ".agents/skills" if args.baseline else SKILLS
    shutil.copytree(baseline, mqdk_skills, ignore=ignored)
    if candidate:
        shutil.copytree(SKILLS, candidate, ignore=ignored)
    copy_gate_inputs(case_file, snapshot, cases)
    prepare_mdk(mdk)
    arms = round_arms(base_skills, mqdk_skills, candidate)
    config = {"model": args.model, "effort": args.effort, "wall_seconds_per_trial": args.seconds,
              "codex": subprocess.check_output([args.codex, "--version"], text=True).strip(),
              "java": subprocess.check_output(["java", "-version"], stderr=subprocess.STDOUT, text=True).splitlines()[0],
              "windows": sys.getwindowsversion().build, "mc": "1.21.1", "neoforge": "21.1.268",
              "gradle": "9.2.1", "moddevgradle": "2.0.149", "junit": "5.11.4",
              "jahrome_sha": JAHROME, "mqdk_tree_sha256": fingerprint(mqdk_skills),
              "skill_trees": {path.name: fingerprint(path) for directories in arms.values() for path in directories},
              "arms": {arm: [path.name for path in directories] for arm, directories in arms.items()},
              "gates_sha256": fingerprint(snapshot / "gates"),
              "mdk_sha256": fingerprint(mdk), "cases": cases, "trials": args.trials}
    save(args.out / "experiment.json", config)
    if args.prepare_only:
        return
    # Rotate the order across tasks and repetitions while keeping one active trial.
    for trial in range(1, args.trials + 1):
        for index, case in enumerate(cases):
            order = tuple(arms)
            offset = (index + trial - 1) % len(order)
            order = order[offset:] + order[:offset]
            for arm in order:
                key = f"{case['id']}-{trial}-{arm}"
                project = mdk_home / key
                result = args.out / key
                result.mkdir()
                prepare_mdk(project, mdk)
                # A separate Git root prevents parent repository instructions and assets from leaking.
                subprocess.run(["git", "init", "-q", str(project)], check=True)
                skill_flags, inventory = ensure_skills(project, args.codex, arms[arm])
                save(result / "discovery.json", inventory)
                common = ["--ignore-user-config", "--ignore-rules", "--ephemeral", "--json", "--strict-config",
                          "--sandbox", "workspace-write", "-c", 'windows.sandbox="unelevated"',
                          "-c", 'approval_policy="never"', "-c", 'web_search="disabled"', "-c", skill_flags,
                          "-c", f'model_reasoning_effort="{args.effort}"', *options()]
                if args.gradle_cache:
                    common.extend(["--add-dir", str(args.gradle_cache.resolve(strict=True))])
                cli = [args.codex, "exec", "--model", args.model, "-C", str(project), *common, "-"]
                print(f"{key} started", flush=True)
                log = result / "codex.jsonl"
                observed = process(cli, project, log, result / "stderr.log", args.seconds, case["prompt"])
                save(result / "agent.json", {**observed, **measure(log), "user_followups": 0})
                print(f"{key} exited {observed['exit']} after {observed['seconds']} s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prepare = sub.add_parser("prepare")
    prepare.add_argument("destination", type=Path)
    run = sub.add_parser("run")
    run.add_argument("--out", type=Path, required=True)
    run.add_argument("--jahrome", type=Path, required=True)
    run.add_argument("--baseline", type=Path, help="frozen MQDK checkout for B/C/D comparison")
    run.add_argument("--cases", type=Path, help="holdout JSON with independent Java gates next to it")
    run.add_argument("--prepare-only", action="store_true", help="freeze and fingerprint inputs without running model sessions")
    run.add_argument("--codex", default=shutil.which("codex.exe"), required=not shutil.which("codex.exe"))
    run.add_argument("--gradle-cache", type=Path)
    run.add_argument("--model", default="gpt-6.2-sol")
    run.add_argument("--effort", choices=("low", "medium", "high"), default="medium")
    run.add_argument("--seconds", type=int, default=360)
    run.add_argument("--trials", type=int, default=1)
    run.add_argument("--case", action="append")
    args = parser.parse_args()
    if args.command == "prepare":
        prepare_mdk(args.destination.resolve())
    else:
        if min(args.trials, args.seconds) < 1:
            parser.error("provide positive trial and time limits")
        args.out = args.out.resolve()
        if args.out.is_relative_to(ROOT):
            parser.error("use a fresh directory outside MQDK so trials see no parent skills")
        launch(args)


if __name__ == "__main__":
    sys.exit(main())
