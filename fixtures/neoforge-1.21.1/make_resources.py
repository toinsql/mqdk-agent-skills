"""Regenerate the original fixture assets from native-resolution texels."""

import argparse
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

# Box UVs for base (0,0), rotor (0,8) and the bright index peg (0,13).
ORBIT_UV = [
    "....hMMdbBBd....",
    "....MCmdbBcd....",
    "....MmcdBcbd....",
    "....dccccddd....",
    "cBCCCCBBcBCCsCCB",
    "ccBdddBcccBdddBc",
    "................",
    "................",
    "...hDhcBB.......",
    "...DEdBbc.......",
    "...DMbccc.......",
    "hdMdDCcMMDCb....",
    "dCBbBBdcBCBd....",
    "..Eh............",
    "..DM............",
    "hDEMBc..........",
]
ORBIT_COLORS = {
    ".": "#00000000", "h": "#eba57bff", "E": "#f3bd8eff", "D": "#df916aff",
    "M": "#cc825fff", "m": "#b97050ff", "C": "#be6f52ff", "B": "#ad6448ff",
    "b": "#9c573eff", "c": "#91513cff", "d": "#794331ff", "s": "#687557ff",
}


def tag(kind, name, data):
    key = name.encode("utf-8")
    return pack(">BH", kind, len(key)) + key + data


def list_of(kind, entries):
    return pack(">Bi", kind, len(entries)) + b"".join(entries)


def write_texels(texture, rows, colors):
    texture.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGBA", (16, 16))
    if len(rows) != image.height:
        raise ValueError(f"expected {image.height} sprite rows")
    for y, line in enumerate(rows):
        if len(line) != 16:
            raise ValueError(f"sprite row {y} has {len(line)} pixels")
        for x, pixel in enumerate(line):
            image.paste(colors[pixel], (x, y, x+1, y+1))
    image.save(texture)


def main():
    texture = ROOT / "main/resources/assets/mqdkfixture/textures/item/copper_token.png"
    write_texels(texture, PIXELS, COLORS)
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--orbit", action="store_true", help="export the optional orbit gauge texture")
    if parser.parse_args().orbit:
        texture = ROOT / "externalTools/resources/assets/mqdkexternal/textures/item/orbit_gauge.png"
        write_texels(texture, ORBIT_UV, ORBIT_COLORS)
    else:
        main()
