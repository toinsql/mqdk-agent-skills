"""Prepare a versioned, local tool checkout for the optional MQDK adapters."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

SOURCES = {
    "mctest": ("https://github.com/CoolerProYT/MC-Test.git",
               "8f15a59bd236270778938bea3d918f48390f0f15"),
    "blockbench": ("https://github.com/JannisX11/blockbench.git",
                   "a9603c8f144de07ef2fad03102fe0ef648ff014e"),
    "mcdev": ("https://github.com/use-ai-for-mc/mcdev-mcp.git",
              "7b98bdb4a1d885d588cd141d8eb21e3c5c18b2b6"),
}


def run(command, cwd, timeout):
    print(f"{Path(command[0]).name} in {cwd}", flush=True)
    subprocess.run(command, cwd=cwd, check=True, timeout=timeout)


def git(root, *args):
    return subprocess.check_output(
        ["git", "-C", str(root), *args], encoding="utf-8", errors="replace", timeout=30
    ).strip()


def checkout(root, tool, timeout):
    url, revision = SOURCES[tool]
    if not root.exists():
        root.mkdir(parents=True, exist_ok=False)
        run(["git", "init"], root, timeout)
        run(["git", "remote", "add", "origin", url], root, timeout)
        run(["git", "fetch", "--depth", "1", "origin", revision], root, timeout)
        run(["git", "checkout", "--detach", "FETCH_HEAD"], root, timeout)
    if git(root, "rev-parse", "HEAD") != revision:
        raise ValueError(f"{root} does not match the pinned {tool} revision")
    if git(root, "status", "--porcelain", "--untracked-files=no"):
        raise ValueError(f"Modified tracked files in {root}. Use a fresh checkout")
    return revision


def npm_command():
    node = shutil.which("node")
    if node:
        cli = Path(node).parent / "node_modules/npm/bin/npm-cli.js"
        if cli.is_file():
            return [node, str(cli)]
    npm = shutil.which("npm")
    if not npm:
        raise ValueError("Node and npm are required")
    if os.name == "nt" and npm.lower().endswith(".cmd"):
        # Only the fixed argument lists below follow this command.
        return ["cmd.exe", "/d", "/c", npm]
    return [npm]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=SOURCES)
    parser.add_argument("--checkout", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=1200, help="per command")
    parser.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    try:
        if args.timeout < 1:
            raise ValueError("timeout must be positive")
        root = args.checkout.resolve()
        revision = checkout(root, args.tool, args.timeout)
        if args.source_only:
            print(revision)
            return 0
        if args.tool == "mctest":
            from qa import gradle
            log = root / "build" / "mqdk-neoforge-jar.log"
            log.parent.mkdir(exist_ok=True)
            code, _ = gradle(root, [":neoforge:jar"], log, args.timeout)
            if code:
                raise ValueError(f"MCTest Gradle build failed. See {log}")
            jars = sorted(path for path in (root / "neoforge/build/libs").glob("*.jar")
                          if not path.stem.endswith(("-sources", "-javadoc", "-dev")))
            if len(jars) != 1:
                raise ValueError(f"Expected one MCTest runtime JAR, got {len(jars)}")
            print(jars[0])
        else:
            npm = npm_command()
            run([*npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund"], root, args.timeout)
            run([*npm, "run", "build-web" if args.tool == "blockbench" else "build"], root, args.timeout)
            output = root / ("dist/bundle.js" if args.tool == "blockbench" else "dist/cli.js")
            if not output.is_file():
                raise ValueError(f"Missing build output {output}")
            print(output)
        return 0
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
