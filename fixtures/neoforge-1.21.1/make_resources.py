"""Regenerate the original texture and an empty structure for the GameTests."""

import gzip
from pathlib import Path
from struct import pack

from PIL import Image

ROOT = Path(__file__).parent / "src"
PIXELS = [
    "................",
    "................",
    "......dddd......",
    "....ddoooo dd....".replace(" ", ""),
    "...dookkkkoo d...".replace(" ", ""),
    "...dokhhkkkod...",
    "..dokhhbkkkod...",
    "..dokhbbkkkod...",
    "..dokhbbkskod...",
    "...dokkkksod....",
    "...dookksod.....",
    "....ddoodd......",
    "......dd........",
    "................",
    "................",
    "................",
]
COLORS = {".": "#00000000", "d": "#51302aff", "o": "#9c5442ff", "k": "#bd6a51ff",
          "h": "#efaf7aff", "b": "#f6c18fff", "s": "#a65947ff"}


def tag(kind, name, data):
    key = name.encode("utf-8")
    return pack(">BH", kind, len(key)) + key + data


def list_of(kind, entries):
    return pack(">Bi", kind, len(entries)) + b"".join(entries)


def main():
    texture = ROOT / "main/resources/assets/mqdkfixture/textures/item/copper_token.png"
    texture.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGBA", (16, 16))
    for y, line in enumerate(PIXELS):
        if len(line) != 16:
            raise ValueError(f"sprite row {y} has {len(line)} pixels")
        for x, pixel in enumerate(line):
            image.paste(COLORS[pixel], (x, y, x+1, y+1))
    image.save(texture)

    data = tag(3, "DataVersion", pack(">i", 3955))
    data += tag(9, "size", list_of(3, [pack(">i", 1)] * 3))
    air = b"minecraft:air"
    palette_entry = tag(8, "Name", pack(">H", len(air)) + air) + b"\0"
    data += tag(9, "palette", list_of(10, [palette_entry]))
    data += tag(9, "blocks", list_of(10, []))
    data += tag(9, "entities", list_of(10, []))
    structure = ROOT / "gameTest/resources/data/mqdkgametests/structure/empty.nbt"
    structure.parent.mkdir(parents=True, exist_ok=True)
    structure.write_bytes(gzip.compress(tag(10, "", data + b"\0"), mtime=0))


if __name__ == "__main__":
    main()
