"""Project the original sample model into an orthographic guide for the artist."""

import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / ".mqdk-work/art-director-edition/evidence/e02"
MODEL = HERE / "assets/mqdkdemo/models/item/survey_gauge.json"


def main():
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    sheet = Image.new("RGB", (440, 440), "#16232b")
    draw = ImageDraw.Draw(sheet)
    draw.text((16, 12), "R006 / M001  |  Survey gauge, untextured orthographic views", fill="#d4e9f2")
    for index, (label, horizontal, vertical, flip_x, flip_y) in enumerate((
        ("Front / north", 0, 1, False, True), ("Right / east", 2, 1, False, True),
        ("Back / south", 0, 1, True, True), ("Top / up", 0, 2, False, False),
    )):
        x, y = 16 + 210 * (index % 2), 40 + 192 * (index // 2)
        draw.text((x, y + 166), label, fill="#d4e9f2")
        for tick in range(17):
            line = "#37505c" if tick % 4 == 0 else "#283c47"
            draw.line((x + 10 * tick, y, x + 10 * tick, y + 160), fill=line)
            draw.line((x, y + 10 * tick, x + 160, y + 10 * tick), fill=line)
        for box in model["elements"]:
            left, right = box["from"][horizontal], box["to"][horizontal]
            top, bottom = box["from"][vertical], box["to"][vertical]
            if flip_x:
                left, right = 16 - right, 16 - left
            if flip_y:
                top, bottom = 16 - bottom, 16 - top
            draw.rectangle((x + 10 * left, y + 10 * top, x + 10 * right, y + 10 * bottom),
                           outline="#f3c795", width=2)
    target = WORK / "source/orthographic.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(target)
    print(target)


if __name__ == "__main__":
    main()
