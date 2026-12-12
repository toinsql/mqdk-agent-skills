"""Combine raw Codex and grader records without filling absent metrics."""

import argparse
from pathlib import Path

from benchmark import fingerprint, load, measure, save
from grade_benchmark import verify_pins
from run import names


def collect(experiment, grades):
    header = load(experiment / "experiment.json")
    rows = []
    for agent in sorted(experiment.glob("*/agent.json")):
        key = agent.parent.name
        work = experiment / "workspaces" / key
        row = {"id": key, **load(agent), **measure(agent.parent / "codex.jsonl")}
        discovered = load(agent.parent / "discovery.json")
        row["custom_skills"] = len([skill for skill in discovered if skill["scope"] != "system"])
        if key.endswith(("-C", "-D")):
            row["mqdk_skills"] = {name: fingerprint(work / ".agents/skills" / name) for name in sorted(names())}
        grade = grades / key / "grade.json"
        if grade.is_file():
            result = load(grade)
            row["grading"] = {**{k: v for k, v in result.items() if k not in {"key", "agent"}},
                              **verify_pins(work, grade.parent / "project",
                                            experiment / "inputs/mdk" if (experiment / "inputs/mdk").is_dir()
                                            else grade.parent / "project")}
        rows.append(row)
    return {"experiment": header, "observations": rows}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pair", nargs=2, metavar=("EXPERIMENT", "GRADES"), action="append", required=True)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    if args.out.exists():
        cli.error("use a new result path")
    save(args.out, [collect(Path(experiment), Path(grades)) for experiment, grades in args.pair])
