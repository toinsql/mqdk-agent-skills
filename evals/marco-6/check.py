"""Measure press-feedback captures. Pass window starts in seconds from the recorded mix."""
import argparse
import array
import json
from pathlib import Path
import sys
import wave

from PIL import Image


def channels(recording, starts):
    with wave.open(str(recording)) as source:
        if source.getnchannels() != 2 or source.getsampwidth() != 2:
            raise ValueError("expected stereo PCM16")
        rate = source.getframerate()
        peaks = []
        for start in starts:
            source.setpos(round(start * rate))
            data = array.array("h", source.readframes(rate // 2))
            if sys.byteorder != "little":
                data.byteswap()
            if len(data) != 2 * (rate // 2):
                raise ValueError("short window")
            peaks.append([max(map(abs, data[i::2])) for i in (0, 1)])
    left, right, far = peaks
    if not (left[0] > 2 * left[1] and right[1] > 2 * right[0]
            and 2 * far[0] < far[1] < right[1] and max(map(max, peaks)) < 32767):
        raise ValueError(f"check routing, distance, saturation or window starts: {peaks}")
    return peaks


def contrast(folder, shot, scale):
    with Image.open(folder / f"{shot}-{shot}.png") as image:
        x = (image.width // scale - 176) // 2
        y = (image.height // scale - 166) // 2
        box = tuple(v * scale for v in (x + 8, y + 18, x + 168, y + 27))
        line = image.crop(box).convert("RGB")
        colors = line.getcolors()
        if not colors or len(colors) != 2 or any(r != g or g != b for _, (r, g, b) in colors):
            raise ValueError(f"{shot}: expected flat grayscale text and panel")
        dark, light = sorted(color[0] for _, color in colors)
        def linear(byte):
            v = byte / 255
            return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        ratio = (linear(light) + 0.05) / (linear(dark) + 0.05)
        if ratio < 4.5:
            raise ValueError(f"{shot}: low contrast {ratio}")
        return round(ratio, 2)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("captures", type=Path)
    cli.add_argument("wav", type=Path)
    cli.add_argument("seconds", type=float, nargs=3)
    args = cli.parse_args()
    scenes = {"no-input-shot": 2, "preview-shot": 2, "progress-shot": 2, "collect-shot": 1, "small-preview": 1}
    print(json.dumps({"left_right_far": channels(args.wav, args.seconds),
                      "contrast": {k: contrast(args.captures, k, v) for k, v in scenes.items()}}))
