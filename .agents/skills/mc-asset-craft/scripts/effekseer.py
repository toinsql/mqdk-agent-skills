"""Export an Effekseer project with the editor's documented non-GUI mode."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


def inspect(effect):
    with effect.open("rb") as stream:
        header = stream.read(8)
        stream.seek(0)
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if len(header) != 8 or header[:4] not in {b"EFKE", b"SKFE"}:
        raise ValueError(f"unexpected Effekseer signature: {header[:4]!r}")
    result = {"output": str(effect), "format": header[:4].decode("ascii"),
              "bytes": effect.stat().st_size, "sha256": digest}
    if header[:4] == b"SKFE":
        result["binaryVersion"] = int.from_bytes(header[4:], "little")
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("--editor", type=Path, help="portable Effekseer executable")
    cli.add_argument("--output", type=Path, help="new .efkefc file")
    cli.add_argument("--container", action="store_true", help="write the editor container instead of the raw runtime export")
    cli.add_argument("--timeout", type=int, default=60)
    args = cli.parse_args()
    try:
        source = args.file.resolve(strict=True)
        if bool(args.editor) != bool(args.output) or args.timeout < 1:
            raise ValueError("use --editor and --output together with a positive timeout")
        if args.editor:
            editor = args.editor.resolve(strict=True)
            output = args.output.resolve()
            if source.suffix.lower() not in {".efkproj", ".efk"} or not source.is_file():
                raise ValueError("export requires a saved local .efkproj or .efk project")
            if output.suffix.lower() != ".efkefc" or output.exists():
                raise ValueError("export requires a new .efkefc path")
            output.parent.mkdir(parents=True, exist_ok=True)
            command = [str(editor), "-cui", "-in", str(source), "-o" if args.container else "-e", str(output)]
            result = subprocess.run(command, cwd=editor.parent, capture_output=True,
                                    encoding="utf-8", errors="replace", timeout=args.timeout,
                                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            if result.returncode or not output.is_file():
                raise ValueError(f"Effekseer export failed ({result.returncode})\n" + result.stderr.strip())
            print(json.dumps(inspect(output)))
        else:
            print(json.dumps(inspect(source)))
        return 0
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
