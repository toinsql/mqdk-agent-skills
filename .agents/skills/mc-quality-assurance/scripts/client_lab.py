"""Own an isolated MQDK development client and collect real probe or MCTest evidence."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from production import free_port
from qa import HERE, LISTED_TASK, available, gradle, gradle_launch, read_log, stop


def run_lab(args, project, output, mods):
    output.mkdir(parents=True, exist_ok=False)
    loaded = json.loads((mods / "mqdk-artifacts.json").read_text(encoding="utf-8"))["artifacts"]
    if args.scenario and "mctest" not in loaded:
        raise ValueError("Stage the pinned MCTest development JAR for an interactive scenario")
    game = output / "game"
    proof = game / "mqdk-external"
    game.mkdir()
    if args.effect:
        proof.mkdir(parents=True)
        shutil.copy2(args.effect, proof / "effekseer-import.efkefc")
    port = args.port or free_port()
    env = {"MQDK_FIXTURE_EXTERNAL_JARS": str(mods), "MQDK_FIXTURE_GAME_DIR": str(game),
           "MQDK_FIXTURE_AUTO_QUIT": "false" if args.scenario else "true",
           "MQDK_FIXTURE_MCTEST_PORT": str(port)}
    if args.compile_jars:
        env["MQDK_FIXTURE_PROBE_CLASSPATH"] = str(args.compile_jars.resolve(strict=True))
    inventory = output / "tasks.log"
    result, _ = gradle(project, ["tasks", "--all"], inventory, args.timeout, extra_env=env)
    if result:
        raise ValueError(f"Gradle task discovery failed. See {inventory}")
    if not available("runExternalClient", set(LISTED_TASK.findall(read_log(inventory)))):
        raise ValueError("Expected the MQDK fixture task runExternalClient")
    command, launch_env = gradle_launch(project, [":runExternalClient"], env)
    flags = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
             else {"start_new_session": True})
    log = output / "client.log"
    with log.open("wb") as stream, subprocess.Popen(
        command, cwd=project, env=launch_env, stdin=subprocess.DEVNULL,
        stdout=stream, stderr=subprocess.STDOUT, **flags
    ) as client:
        try:
            if args.scenario:
                node = shutil.which("node")
                if not node:
                    raise ValueError("Node 22+ is required to run the scenario")
                node_args = [node, str(HERE / "mctest_scenario.mjs"), "--game-dir", str(game),
                             "--scenario", str(args.scenario.resolve(strict=True)),
                             "--out", str(output / "scenario"), "--port", str(port),
                             "--wait", str(args.timeout), "--quit"]
                scenario = subprocess.run(node_args, check=False, timeout=args.timeout + 240)
                if scenario.returncode:
                    raise ValueError(f"MCTest scenario failed. See {output / 'scenario'} and {log}")
            if client.wait(timeout=args.timeout):
                raise ValueError(f"Minecraft exited with a failure. See {log}")
        finally:
            stop(client)
    report = proof / "report.json"
    if not report.is_file():
        raise ValueError(f"Minecraft did not write the tool probe report. See {log}")
    rows = json.loads(report.read_text(encoding="utf-8"))
    expected = {item["id"] for row in loaded.values() for item in row["mods"]
                if item["id"] != "mctest"}
    if args.effect:
        expected.add("effekseer-import")
    failed = sorted(name for name in expected if rows.get(name, {}).get("status") not in {"loaded", "pass"})
    outcome = {"report": str(report), "loaderLog": str(log),
               "requested": sorted(expected), "failed": failed,
               "scenario": str(output / "scenario/report.json") if args.scenario else None}
    print(json.dumps(outcome))
    return int(bool(failed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="disposable copy of the MQDK fixture")
    parser.add_argument("--mods", type=Path, required=True, help="staged dev artifacts")
    parser.add_argument("--compile-jars", type=Path, help="complete probe classpath if runtime profiles are split")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scenario", type=Path)
    parser.add_argument("--effect", type=Path)
    parser.add_argument("--port", type=int)
    parser.add_argument("--timeout", type=int, default=240)
    args = parser.parse_args()
    try:
        if args.timeout < 1 or args.port is not None and not 1 <= args.port <= 65535:
            raise ValueError("provide a positive timeout and a valid optional loopback port")
        return run_lab(args, args.project.resolve(strict=True),
                       args.out.resolve(), args.mods.resolve(strict=True))
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
