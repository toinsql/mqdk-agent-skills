"""Check the client traces and assemble 1:1 crops. Visual judgement stays manual."""
import argparse
import csv
import json
from pathlib import Path

from PIL import Image, ImageDraw


def audit(rows, playbacks):
    def ticks(kind, value):
        return [int(row[0]) for row in rows if row[1:3] == [kind, value]]

    def markers(name):
        return ticks("marker", "Block{minecraft:" + name + "}")

    emitted = ticks("prism", "emitted")
    destroyed = ticks("destroy", "true")
    if len(emitted) != 4 or emitted != markers("amethyst_block") or len(destroyed) != 4:
        raise ValueError("Missing, late or duplicated Photon trigger or teardown")
    for start, stop, following in zip(emitted, destroyed, emitted[1:]+[float("inf")], strict=True):
        if not start < stop < following:
            raise ValueError("Orphan Prism")
    if not 0 < destroyed[1]-emitted[1] < 33:
        raise ValueError("Cancellation outside the active envelope")
    if len(markers("barrier")) != 1 or markers("barrier") != ticks("rejected", "no-emission"):
        raise ValueError("Missing rejection")
    for name, block in (("press_short", "gold_block"), ("press_long", "iron_block")):
        if len(markers(block)) != 1 or playbacks[name].splitlines() != [
                f"{name} started at client tick {markers(block)[0]}"]:
            raise ValueError("Unsynchronized AAA playback " + name)
    data = [row for row in rows if row[1] == "frames"]
    if len(data) != 2:
        raise ValueError("Missing load comparison")
    stats = {}
    for name, row in zip(("black_concrete", "white_concrete"), data, strict=True):
        end, _, block, count, median, p95 = row
        if block != "Block{minecraft:" + name + "}" or not 30 <= int(count) < 8192:
            raise ValueError("Invalid frame window")
        duration = int(end)-markers(name)[0]
        if not 90 <= duration <= 120:
            raise ValueError("Load window outside emission budget")
        stats[name] = dict(samples=int(count), ticks=duration, median_ms=int(median)/1e6, p95_ms=int(p95)/1e6)
    return stats


def review(folder):
    root = folder / "scenario"
    report = json.loads((root / "report.json").read_text(encoding="utf8"))
    if report["status"] != "pass":
        raise ValueError("Incomplete MCTest run")
    rows = list(csv.reader((root / "stage.csv").read_text().splitlines()))
    stats = audit(rows, {p.stem: p.read_text() for p in root.glob("*.playback")})
    names = [step["id"] for step in report["steps"] if step["method"] == "screenshot"]
    sheet = Image.new("RGB", (1080, 262*((len(names)+2)//3)), "#171c24")
    for i, name in enumerate(names):
        x, y = i%3*360, i//3*262
        with Image.open(next(root.glob(name + "-*.png"))) as shot:
            if shot.size != (960, 540):
                raise ValueError("Unexpected capture resolution")
            sheet.paste(shot.crop((300, 90, 660, 330)), (x, y+20))
        ImageDraw.Draw(sheet).text((x+5, y+2), name)
    sheet.save(folder / "sequence.png")
    (folder / "frames.json").write_text(json.dumps(stats, indent=2))
    print(stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    review(parser.parse_args().review)
