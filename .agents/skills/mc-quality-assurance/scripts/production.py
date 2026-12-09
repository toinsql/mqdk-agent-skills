"""Verify a packaged NeoForge 1.21.1 mod in a new, loopback-only server directory."""

import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

from qa import GAME_TEST_PASS, read_log, stop, timestamp, write_json

READY = re.compile(r"Done \([0-9.]+s\)! For help, type")
EULA_GATE = "You need to agree to the EULA"


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def boot(command, root, log, timeout, test_mode):
    options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
               else {"start_new_session": True})
    with log.open("wb") as output, subprocess.Popen(
        command, cwd=root, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.STDOUT, **options
    ) as process:
        deadline = time.monotonic() + timeout
        try:
            while process.poll() is None and time.monotonic() < deadline:
                if not test_mode and READY.search(read_log(log)):
                    process.stdin.write(b"stop\n")
                    process.stdin.flush()
                    process.wait(timeout=30)
                    break
                time.sleep(0.5)
            if process.poll() is None:
                stop(process)
                return "fail", "Server timed out before completing the check"
        except (BrokenPipeError, subprocess.TimeoutExpired):
            stop(process)
            return "fail", "Server did not shut down cleanly"
        except KeyboardInterrupt:
            stop(process)
            raise
    contents = read_log(log)
    if EULA_GATE in contents:
        return "skip", "Loader reached the EULA gate"
    if process.returncode:
        return "fail", f"Server exited with code {process.returncode}"
    if not (GAME_TEST_PASS if test_mode else READY).search(contents):
        return "fail", "Expected server log marker absent"
    return "pass", "Required GameTests passed" if test_mode else "Dedicated server became ready and stopped cleanly"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path, help="source prepared by the official --installServer")
    parser.add_argument("instance", type=Path, help="new output directory, storage proportional to the server install")
    parser.add_argument("--neo", required=True)
    parser.add_argument("--mod", type=Path, action="append", required=True)
    parser.add_argument("--game-tests", type=Path)
    parser.add_argument("--namespace")
    parser.add_argument("--accept-eula", action="store_true")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--java", default="java")
    args = parser.parse_args()
    try:
        if not re.fullmatch(r"21\.1\.\d+", args.neo) or args.timeout < 1:
            raise ValueError("expected a NeoForge 21.1.x release and positive timeout")
        if bool(args.game_tests) != bool(args.namespace) or (
            args.namespace and not re.fullmatch(r"[a-z][a-z0-9_]{1,63}", args.namespace)
        ):
            raise ValueError("provide both --game-tests and its mod namespace")
        server = args.server.resolve(strict=True)
        root = args.instance.resolve()
        if root.is_relative_to(server):
            raise ValueError("place the new instance outside the source server install")
        platform = "win" if os.name == "nt" else "unix"
        launch_args = Path(f"libraries/net/neoforged/neoforge/{args.neo}/{platform}_args.txt")
        if not (server / launch_args).is_file():
            raise ValueError(f"source server lacks {launch_args}")
        mods = [path.resolve(strict=True) for path in args.mod + ([args.game_tests] if args.game_tests else [])]
        if len({path.name.casefold() for path in mods}) != len(mods) or any(
            not path.is_file() or path.suffix.lower() != ".jar" for path in mods
        ):
            raise ValueError("provide existing JARs with unique filenames")
        root.mkdir(parents=True, exist_ok=False)
        shutil.copytree(server / "libraries", root / "libraries")
        (root / "mods").mkdir()
        for archive in mods:
            shutil.copy2(archive, root / "mods")
        port = free_port()
        settings = f"server-ip=127.0.0.1\nserver-port={port}\nenable-rcon=false\nenable-query=false\nlevel-seed=12493\n"
        (root / "server.properties").write_text(settings, encoding="ascii")
        if args.accept_eula:
            (root / "eula.txt").write_text("eula=true\n", encoding="ascii")
        command = [args.java, "-Xmx2G"]
        if args.game_tests:
            command.extend(["-Dneoforge.enableGameTest=true", "-Dneoforge.gameTestServer=true",
                            f"-Dneoforge.enabledGameTestNamespaces={args.namespace}"])
        command.extend([f"@{launch_args.as_posix()}", "nogui"])
        log = root / "server.out"
        started = timestamp()
        status, evidence = boot(command, root, log, args.timeout, args.game_tests is not None)
        write_json(root / "report.json", {"schemaVersion": 1, "results": [{
            "id": "production-server", "status": status, "evidence": [str(log)], "observed": evidence,
            "command": command, "startedAt": started,
        }]})
        print(f"{status}: {evidence}. Log: {log}")
        return {"pass": 0, "fail": 1, "skip": 2}[status]
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
