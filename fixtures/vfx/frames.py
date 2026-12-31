"""Preflight the V001 native strip after art_return ingest, before integration."""
import argparse
import json
from pathlib import Path

from PIL import Image


def check(asset, image=None):
    if asset["id"] != "V001" or asset["raster"]["native"] != [16, 64]:
        raise ValueError("Expected V001 at 16x64")
    if image is not None and (image.mode != "RGBA" or image.size != (16, 64)):
        raise ValueError("Expected the native RGBA crop")
    frames = asset["vfx"]["frames"]
    if len(frames) != 4:
        raise ValueError("Four frames required")
    peaks = []
    for i, frame in enumerate(frames):
        y = i * 16
        if frame != dict(rect=[0, y, 16, y+16], center=[8, y+8], ticks=2):
            raise ValueError(f"Order, interval or pivot changed at frame {i+1}")
        if image is None:
            continue
        tile = image.crop(frame["rect"])
        alpha = tile.getchannel("A")
        bounds = alpha.getbbox()
        if not bounds or min(bounds[:2]) < 2 or max(bounds[2:]) > 14:
            raise ValueError(f"Empty or clipped frame {i+1}")
        if i < 3 and not alpha.getpixel((8, 8)):
            raise ValueError(f"Detached core at frame {i+1}")
        light = tile.convert("L")
        peaks.append(sum(light.getpixel((x, y)) * alpha.getpixel((x, y))
                         for x in range(16) for y in range(16)))
    if peaks and (peaks[1] <= max(peaks[0], peaks[2]) or peaks[2] <= peaks[3]):
        raise ValueError("Review order or brightness: require a peak at 2 and a fading tail")
    return peaks


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("crop", nargs="?", type=Path)
    args = parser.parse_args()
    plan = json.loads(Path(__file__).with_name("plan.json").read_text(encoding="utf8"))
    print(check(plan["assets"][0], Image.open(args.crop) if args.crop else None))
