"""Arrange equivalent 960 × 540 Waymark captures for a blinded editorial pass."""

import argparse
import random
from pathlib import Path

from PIL import Image, ImageDraw

from benchmark import load, save

PANELS = (
    ("slots", "Inventario", (314, 382, 430, 427), (232, 90)),
    ("held", "Na mao", (640, 252, 960, 540), (240, 216)),
    ("dropped", "No mundo", (304, 230, 656, 454), (240, 153)),
)


def plate(runs, out, seed):
    if len(runs) != 3 or len(set(run.resolve() for run in runs)) != 3:
        raise ValueError("Provide the three distinct Waymark run directories")
    for run in runs:
        report = load(run / "captures/report.json")
        if report["status"] != "pass" or report["world"]["seed"] != "617":
            raise ValueError("Expected a successful reference scene with seed 617")
    runs = random.Random(seed).sample(runs, k=3)
    out.mkdir(parents=True, exist_ok=False)
    width = 258
    canvas = Image.new("RGB", (3 * width, 541), "#252422")
    text = ImageDraw.Draw(canvas)
    key = {}
    for column, run in enumerate(runs):
        code = str(column + 1)
        key[code] = str(run.resolve())
        x = column * width + 9
        y = 24
        text.text((x, 6), "Amostra " + code, fill="#ffffff")
        for step, label, box, size in PANELS:
            with Image.open(run / "captures" / f"{step}-{step}.png") as frame:
                if frame.size != (960, 540):
                    raise ValueError(f"Unexpected capture size in {run.name}/{step}")
                canvas.paste(frame.crop(box).convert("RGB").resize(size, Image.Resampling.NEAREST), (x, y + 14))
            text.text((x, y), label, fill="#ddd1b9")
            y += size[1] + 19
    canvas.save(out / "plate.png")
    save(out / "review-key.json", {"seed": seed, "columns": key})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("runs", nargs=3, type=Path)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--seed", type=int, required=True)
    args = cli.parse_args()
    plate(args.runs, args.out, args.seed)
