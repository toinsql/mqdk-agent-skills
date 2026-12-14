"""Bound the sample peak of short positional cues after Vorbis decoding."""
import argparse
import array
import json
import math
import subprocess
import sys


def peak(path):
    info = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=codec_name,channels,sample_rate",
        "-of", "json", str(path)], timeout=15)
    if json.loads(info)["streams"] != [{"codec_name": "vorbis", "channels": 1, "sample_rate": "48000"}]:
        raise ValueError(f"{path}: expected one mono Vorbis stream at 48 kHz")
    pcm = array.array("f")
    pcm.frombytes(subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-t", "11",
        "-f", "f32le", "-"], timeout=20))
    if sys.byteorder != "little":
        pcm.byteswap()
    if not pcm or len(pcm) > 480000 or not all(map(math.isfinite, pcm)):
        raise ValueError(f"{path}: expected a finite cue up to ten seconds")
    value = max(map(abs, pcm))
    if not 0 < value < 1:
        raise ValueError(f"{path}: silent or overloaded cue")
    return value


def bound(layers):
    total = 0
    for value, gain in layers:
        if not math.isfinite(gain) or gain < 0:
            raise ValueError("expected finite nonnegative gain")
        total += value * gain
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voice", nargs=2, action="append", required=True, metavar=("OGG", "GAIN"))
    args = parser.parse_args()
    voices = [(peak(path), float(gain)) for path, gain in args.voice]
    limit = bound(voices)
    print(json.dumps(dict(peak_gain=voices, upper_bound=limit)))
    sys.exit(int(limit >= 1))
