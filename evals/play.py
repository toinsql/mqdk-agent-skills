"""Run a deterministic benchmark scene in one owned NeoForge client."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from benchmark import HERE, ROOT

QA = ROOT / ".agents/skills/mc-quality-assurance/scripts"
sys.path.insert(0, str(QA))
from production import free_port
from qa import stop


def play(project, mctest, spark, scenario, out, mcp=None, seed=None, mute=False):
    config = json.loads(scenario.read_text(encoding="utf-8"))
    if not config.get("steps"):
        raise ValueError("Expected a benchmark scenario with steps")
    if seed is not None:
        config["seed"] = str(seed)
    out.mkdir(parents=True, exist_ok=False)
    effective = out / "scenario.json"
    effective.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    game = out / "game"
    mods = game / "mods"
    mods.mkdir(parents=True)
    pins = {}
    for path in (mctest, spark):
        if path:
            shutil.copy2(path, mods)
            pins[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (out / "dev-mods.json").write_text(json.dumps(pins, indent=2) + "\n", encoding="utf-8")
    options = (
        "guiScale:0\nbobView:false\npauseOnLostFocus:false\nrenderDistance:8\nsimulationDistance:5\n"
        "enableVsync:false\nmaxFps:60\nfov:0.0\nlang:en_us\nchatOpacity:0.0\nchatHeightUnfocused:0.0\n"
        "showSubtitles:true\n"
    )
    (game / "options.txt").write_text(options + ("soundCategory_master:0.0\n" if mute else ""), encoding="utf-8")
    port = free_port()
    wrapper = project / "gradle/wrapper/gradle-wrapper.jar"
    flags = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    with (out / "client.log").open("wb") as log, subprocess.Popen(
        ["java", "-classpath", str(wrapper), "org.gradle.wrapper.GradleWrapperMain",
         "--no-daemon", "--offline", "--console=plain", "runClient", f"-PgameDir={game}", f"-PmctestPort={port}"],
        cwd=project, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, **flags
    ) as client:
        try:
            with (out / "scenario.log").open("wb") as report:
                runner = HERE / "mctest_cost.mjs" if mcp else QA / "mctest_scenario.mjs"
                extra = ["--mcp", str(mcp.resolve(strict=True))] if mcp else []
                run = subprocess.run(["node", str(runner), "--game-dir", str(game), "--scenario", str(effective),
                                      "--out", str(out / "captures"), "--port", str(port), "--wait", "240", "--quit",
                                      *extra],
                                     stdout=report, stderr=subprocess.STDOUT, timeout=780, check=False)
            if run.returncode:
                return run.returncode
            return client.wait(timeout=90)
        finally:
            if client.poll() is None:
                stop(client)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("scenario", type=Path)
    parser.add_argument("--mctest", type=Path, required=True)
    parser.add_argument("--spark", type=Path)
    parser.add_argument("--mcp", type=Path, help="Real bridge dist/index.js, measured at the fire-shot step")
    parser.add_argument("--seed", type=int, help="Override the scenario seed without modifying its source")
    parser.add_argument("--mute", action="store_true", help="Run with the master sound category muted")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    sys.exit(play(args.project.resolve(strict=True), args.mctest.resolve(strict=True), args.spark,
                  args.scenario.resolve(strict=True), args.out.resolve(), args.mcp, args.seed, args.mute))
