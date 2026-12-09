"""Prepare Minecraft sound assets and sample footage with local FFmpeg tools."""

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path


def executable(name, value):
    result = shutil.which(value) if value else shutil.which(name)
    if not result:
        raise ValueError(f"Set --{name} to an executable or add {name} to PATH")
    return result


def run(program, arguments, timeout):
    result = subprocess.run([program, *arguments], check=False,
                            capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=timeout)
    if result.returncode:
        raise ValueError(f"{Path(program).name} exit {result.returncode}\n" +
                         "\n".join(result.stderr.splitlines()[-12:]))
    return result.stdout


def probe(binary, path, timeout):
    view = run(binary, ["-v", "error", "-show_entries",
                         "stream=codec_name,codec_type,sample_rate,channels,width,height:format=duration",
                         "-of", "json", str(path)], timeout)
    return json.loads(view)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ffmpeg")
    cli.add_argument("--ffprobe")
    cli.add_argument("--timeout", type=int, default=90)
    actions = cli.add_subparsers(dest="action", required=True)
    for action in ("probe", "sound", "frames"):
        parser = actions.add_parser(action)
        parser.add_argument("source", type=Path)
        if action != "probe":
            parser.add_argument("output", type=Path)
        if action == "sound":
            parser.add_argument("--stereo", action="store_true")
        if action == "frames":
            parser.add_argument("--fps", type=int, default=8)
            parser.add_argument("--seconds", type=float, default=2)
            parser.add_argument("--at", type=float, default=0)
    args = cli.parse_args()
    try:
        source = args.source.resolve(strict=True)
        if args.timeout < 1 or not source.is_file():
            raise ValueError("provide a local input file and positive timeout")
        if args.action == "probe":
            result = probe(executable("ffprobe", args.ffprobe), source, args.timeout)
        else:
            ffmpeg = executable("ffmpeg", args.ffmpeg)
            output = args.output.resolve()
            base = ["-hide_banner", "-loglevel", "error", "-nostdin", "-n"]
            if args.action == "sound":
                if output.suffix.lower() != ".ogg" or output.exists():
                    raise ValueError("output must be a new .ogg file")
                ffprobe = executable("ffprobe", args.ffprobe)
                output.parent.mkdir(parents=True, exist_ok=True)
                channels = 2 if args.stereo else 1
                run(ffmpeg, [*base, "-i", str(source), "-map", "0:a:0", "-vn",
                             "-ac", str(channels), "-ar", "48000", "-c:a", "libvorbis",
                             "-q:a", "5", "-map_metadata", "-1", str(output)], args.timeout)
                result = probe(ffprobe, output, args.timeout)
                audio = result.get("streams", [{}])[0]
                if audio.get("codec_name") != "vorbis" or audio.get("channels") != channels:
                    raise ValueError(f"unexpected audio output: {audio}")
                result["output"] = str(output)
            else:
                if not math.isfinite(args.seconds):
                    raise ValueError("the sample duration must be finite")
                count = round(args.fps * args.seconds)
                if not 1 <= args.fps <= 60 or not 1 <= count <= 180 or not 0 <= args.at < float("inf"):
                    raise ValueError("frames requires 1-180 samples, 1-60 fps and a nonnegative offset")
                output.mkdir(parents=True, exist_ok=False)
                run(ffmpeg, [*base, "-ss", str(args.at), "-i", str(source), "-map", "0:v:0",
                             "-vf", f"fps={args.fps}", "-frames:v", str(count),
                             str(output / "frame-%04d.png")], args.timeout)
                result = {"output": str(output), "frames": len(list(output.glob("frame-*.png"))),
                          "offsetSeconds": args.at, "fps": args.fps}
                if not result["frames"]:
                    raise ValueError("No video frames at the requested offset")
        print(json.dumps(result, ensure_ascii=True))
        return 0
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
