"""Inspect skill discovery or grade paired skill evaluations."""

import argparse
import json
import queue
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".agents" / "skills"
CASES = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))["cases"]
METRICS = ("tokens", "seconds", "retries")


def names():
    return {path.parent.name for path in SKILLS.glob("*/SKILL.md")}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_cases():
    ids = set()
    for case in CASES:
        if case["id"] in ids or not case["prompt"] or not case["criteria"]:
            raise ValueError("invalid case: " + case["id"])
        if set(case["required"]) & set(case["optional"]):
            raise ValueError("skill cannot be required and optional")
        if set(case["required"] + case["optional"]) - names():
            raise ValueError("unknown skill in rubric")
        ids.add(case["id"])
    coverage = set().union(*(set(case["required"]) for case in CASES))
    if coverage != names():
        raise ValueError("missing case coverage: " + ", ".join(sorted(names() - coverage)))
    return len(ids)


def discovered(cwd, binary, timeout, options=()):
    command = [binary, "app-server", "--listen", "stdio://", *options]
    with subprocess.Popen(command, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace") as child:
        lines = queue.Queue()

        def read():
            for line in child.stdout:
                try:
                    lines.put(json.loads(line))
                except json.JSONDecodeError:
                    continue
            lines.put(None)

        threading.Thread(target=read, daemon=True).start()

        def request(method, params, message_id=None):
            envelope = {"method": method, "params": params}
            if message_id is not None:
                envelope["id"] = message_id
            child.stdin.write(json.dumps(envelope) + "\n")
            child.stdin.flush()
            if message_id is None:
                return None
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                try:
                    reply = lines.get(timeout=max(0, deadline - time.monotonic()))
                except queue.Empty:
                    break
                if reply is None:
                    raise ValueError("Codex app-server exited")
                if reply.get("id") == message_id:
                    if "error" in reply:
                        raise ValueError(reply["error"])
                    return reply["result"]
            raise ValueError(f"Codex app-server timed out on {method}")

        try:
            request("initialize", {"clientInfo": {"name": "mqdk-eval", "version": "0.1.0"}}, 1)
            request("initialized", {})
            data = request("skills/list", {"cwds": [str(cwd)], "forceReload": True}, 2)
            return [skill for folder in data["data"] for skill in folder["skills"]]
        finally:
            child.stdin.close()
            # EOF asks an app-server launched through a Windows shim to exit too.
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)


def matching(case, selected):
    expected = set(case["required"])
    allowed = expected | set(case["optional"])
    result = set(selected) & names()
    return sorted(expected - result), sorted(result - allowed)


def index_observations(data):
    results = {}
    for item in data["runs"]:
        key = item["id"], str(item["trial"])
        if key in results:
            raise ValueError(f"duplicate run {key}")
        results[key] = item
    return results


def grade(baseline, candidate):
    keys = ("model", "environment", "revision", "budget")
    if any(key not in baseline or baseline[key] != candidate.get(key) for key in keys):
        raise ValueError("paired runs must use the same model, environment, project revision and budget")
    cases = {case["id"]: case for case in CASES}
    old = index_observations(baseline)
    new = index_observations(candidate)
    if not old or old.keys() != new.keys():
        raise ValueError("use the same case/trial pairs on both sides")
    results = []
    for key in sorted(old):
        case = cases[key[0]]
        previous, current = old[key], new[key]
        expected = set(case["criteria"])
        for run in (previous, current):
            if set(run["criteria"]) != expected or not run["evidence"]:
                raise ValueError(f"incomplete evidence or rubric for {key}")
            if any(type(value) is not bool for value in run["criteria"].values()):
                raise ValueError(f"criteria must be booleans for {key}")
        regressions = sorted(criterion for criterion in expected
                             if previous["criteria"][criterion] and not current["criteria"][criterion])
        improvements = sorted(criterion for criterion in expected
                              if current["criteria"][criterion] and not previous["criteria"][criterion])
        missing, extra = matching(case, current["skills"])
        metrics = {}
        for metric in METRICS:
            if metric in previous and metric in current:
                if any(type(run[metric]) not in (int, float) or run[metric] < 0 for run in (previous, current)):
                    raise ValueError(f"{metric} must be nonnegative for {key}")
                metrics[metric] = current[metric] - previous[metric]
        results.append({"id": key[0], "trial": key[1], "regressions": regressions,
                        "improvements": improvements, "missingSkills": missing,
                        "extraSkills": extra, "delta": metrics})
    return results


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    discover = commands.add_parser("discover")
    discover.add_argument("--cwd", type=Path, default=ROOT)
    discover.add_argument("--codex", default=shutil.which("codex") or "codex")
    discover.add_argument("--timeout", type=int, default=20)
    compare = commands.add_parser("compare")
    compare.add_argument("baseline", type=Path)
    compare.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "discover":
            found = discovered(args.cwd.resolve(), args.codex, args.timeout)
            counts = {name: 0 for name in names()}
            for skill in found:
                name = skill.get("name")
                if name in counts and skill.get("enabled", True):
                    counts[name] += 1
                    print(f"{name}: {skill.get('path', '')}")
            if any(count != 1 for count in counts.values()):
                print(f"Expected one enabled copy of each MQDK skill, got {counts}", file=sys.stderr)
                return 1
            return 0
        if args.command == "compare":
            report = grade(load(args.baseline), load(args.candidate))
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return int(any(r["regressions"] or r["missingSkills"] or r["extraSkills"] for r in report))
        print(f"{check_cases()} cases, {len(names())} skill entrypoints covered")
        return 0
    except (OSError, KeyError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
