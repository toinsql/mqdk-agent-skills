"""Find and inspect local vanilla assets and data without extracting a Minecraft JAR."""

import argparse
import fnmatch
import gzip
import hashlib
import io
import json
import os
import re
import sys
import zipfile
from bisect import bisect_right
from collections import Counter
from contextlib import ExitStack
from itertools import accumulate
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageOps

from validate_assets import resource_index

VERSION = "1.21.1"
AREAS = {
    "texture": ("assets/minecraft/textures/*",),
    "material": ("assets/minecraft/textures/block/*.png", "assets/minecraft/textures/item/*.png"),
    "model": ("assets/minecraft/models/*",),
    "blockstate": ("assets/minecraft/blockstates/*",),
    "entity": ("assets/minecraft/textures/entity/*", "source/net/minecraft/client/model/*",
               "source/net/minecraft/client/renderer/entity/*"),
    "interface": ("assets/minecraft/textures/gui/*",),
    "sound": ("assets/minecraft/sounds.json", "assets/minecraft/sounds/*"),
    "particle": ("assets/minecraft/particles/*", "assets/minecraft/textures/particle/*"),
    "animation": ("assets/minecraft/textures/*.png.mcmeta", "source/net/minecraft/client/animation/*"),
    "recipe": ("data/minecraft/recipe/*",),
    "loot": ("data/minecraft/loot_table/*",),
    "tag": ("data/minecraft/tags/*",),
    "structure": ("data/minecraft/structure/*", "data/minecraft/worldgen/structure/*",
                  "data/minecraft/worldgen/structure_set/*", "data/minecraft/worldgen/template_pool/*"),
    "biome": ("data/minecraft/worldgen/biome/*",),
    "atlas": ("assets/minecraft/atlases/*",),
}
BUILTIN_PACKS = ("programmer_art", "high_contrast")
SOURCES = ("net/minecraft/client/model/", "net/minecraft/client/renderer/entity/",
           "net/minecraft/client/animation/")
OBJECT_HASH = re.compile(r"[0-9a-f]{40}")


def locations(version):
    gradle = Path(os.environ.get("GRADLE_USER_HOME", Path.home() / ".gradle")) / "caches/neoformruntime"
    launcher = Path(os.environ.get("APPDATA", Path.home())) / ".minecraft"
    linux_launcher = Path.home() / ".minecraft"
    return [launcher / "versions" / version / (version + ".jar"),
            linux_launcher / "versions" / version / (version + ".jar"),
            gradle / "artifacts" / f"minecraft_{version}_client.jar"], [
        launcher / "assets", linux_launcher / "assets", gradle / "assets"
    ]


def read_object(file, sha, size):
    data = file.read_bytes()
    if len(data) != size or hashlib.sha1(data).hexdigest() != sha:
        raise ValueError(f"local asset object hash/size mismatch for {file.name}")
    return data


def archive_version(archive):
    if "version.json" not in archive.namelist():
        return None
    info = json.loads(archive.read("version.json"))
    return info.get("id")


def inputs(args, stack):
    candidates, assets = locations(args.version)
    jar = args.jar or next((path for path in candidates if path.is_file()), None)
    if jar is None:
        raise ValueError(f"Minecraft {args.version} client JAR not found; supply --jar")
    archive = stack.enter_context(zipfile.ZipFile(jar))
    version = archive_version(archive)
    if version != args.version:
        raise ValueError(f"{jar} identifies as {version!r}; expected {args.version}")
    files = resource_index([*args.extra, jar], stack)
    # Supplemental vanilla data may come from the resolver. Version-bearing supplements
    # must agree, and exact-path resources from the official client take precedence.
    for extra in args.extra:
        if extra.is_file():
            with zipfile.ZipFile(extra) as supplemental:
                extended = archive_version(supplemental)
                if extended and extended != args.version:
                    raise ValueError(f"{extra} identifies as {extended}; expected {args.version}")
    index_id = "17" if args.version == VERSION else None
    if args.asset_index or (index_id and any((p / "indexes" / f"{index_id}.json").is_file() for p in assets)):
        index = args.asset_index or next(p / "indexes" / f"{index_id}.json" for p in assets
                                        if (p / "indexes" / f"{index_id}.json").is_file())
        objects = args.objects or index.parent.parent / "objects"
        for name, item in json.loads(index.read_bytes())["objects"].items():
            sha = item["hash"]
            if not OBJECT_HASH.fullmatch(sha) or not name.startswith("minecraft/"):
                continue
            file = objects / sha[:2] / sha
            if file.is_file():
                files.setdefault("assets/" + name, lambda p=file, h=sha, n=item["size"]: read_object(p, h, n))
    if args.sources:
        sources = stack.enter_context(zipfile.ZipFile(args.sources))
        for name in sources.namelist():
            if name.startswith(SOURCES) and name.endswith(".java"):
                files["source/" + name] = lambda n=name: sources.read(n)
    for name in args.builtin:
        key = f"assets/minecraft/resourcepacks/{name}.zip"
        if key not in files:
            raise ValueError(f"the installed Mojang asset index does not contain {name}")
        pack = stack.enter_context(zipfile.ZipFile(io.BytesIO(files[key]())))
        for entry in pack.namelist():
            if entry.startswith("assets/minecraft/") and not entry.endswith("/"):
                files[f"{name}/{entry}"] = lambda a=pack, p=entry: a.read(p)
    return files


def palette(image, limit):
    rgba = image.convert("RGBA")
    data = getattr(rgba, "get_flattened_data", rgba.getdata)()
    pixels = Counter((r, g, b) for r, g, b, alpha in data if alpha)
    mask = rgba.getchannel("A")
    alpha = mask.histogram()
    cumulative = list(accumulate(ImageOps.grayscale(rgba).histogram(mask=mask)))
    visible = cumulative[-1]
    return {
        "size": list(rgba.size),
        "visible": visible,
        "unique_rgb": len(pixels),
        "partially_transparent": sum(alpha[1:255]),
        "gray_10_50_90": [bisect_right(cumulative, round((visible - 1) * q))
                          for q in (0.1, 0.5, 0.9)] if visible else [],
        "palette": [{"hex": "#{:02x}{:02x}{:02x}".format(*rgb), "pixels": count}
                    for rgb, count in pixels.most_common(limit)],
    }


def inspect(path, read):
    data = read()
    info = {"path": path, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    if path.endswith(".png"):
        with Image.open(io.BytesIO(data)) as image:
            info.update(palette(image, 12))
    elif path.endswith((".json", ".mcmeta")):
        obj = json.loads(data)
        if isinstance(obj, dict):
            info["keys"] = list(obj)[:24]
            for key in ("parent", "type", "animation"):
                if key in obj:
                    info[key] = obj[key]
    elif path.endswith(".ogg"):
        info["ogg_container"] = data.startswith(b"OggS")
        if info["ogg_container"] and len(data) > 27:
            header = data[27 + data[26]:]
            if header.startswith(b"\x01vorbis") and len(header) >= 16:
                info["channels"] = header[11]
                info["sample_rate_hz"] = int.from_bytes(header[12:16], "little")
    elif path.endswith(".nbt"):
        info["gzip"] = data.startswith(b"\x1f\x8b")
        try:
            import nbtlib
        except ImportError:
            info["structure"] = "for dimensions and palette, run with nbtlib"
        else:
            obj = nbtlib.File.parse(io.BytesIO(gzip.decompress(data) if info["gzip"] else data))
            if "size" in obj:
                info["size"] = list(map(int, obj["size"]))
            info["blocks"] = len(obj.get("blocks", []))
            info["entities"] = len(obj.get("entities", []))
            palettes = obj.get("palettes", [obj.get("palette", [])])
            info["palettes"] = [[str(block["Name"]) for block in p[:32]] for p in palettes[:4]]
    elif path.endswith(".java"):
        source = data.decode("utf-8")
        info["model_parts"] = list(dict.fromkeys(re.findall(r'(?:addOrReplaceChild|getChild)\("([^"]+)"', source)))
        info["animation_lengths_s"] = re.findall(r"AnimationDefinition\.Builder\.withLength\(([0-9.]+)[fF]?\)", source)
    return info


def review_sheet(tiles, report, mode):
    """Review exact texel density alongside details normally hidden at 1×."""
    if any(tile.size != (16, 16) for tile in tiles):
        raise ValueError("the item/tile review sheets require 16 × 16 PNGs; use compare for other sizes")
    width, height = 184, 150
    columns = min(3, len(tiles))
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * width, rows * height), "#242428")
    draw = ImageDraw.Draw(sheet)
    for i, tile in enumerate(tiles):
        left, top = (i % columns) * width, (i // columns) * height
        draw.text((left + 8, top + 5), f"{i + 1}  {Path(report[i]['path']).stem[:23]}", fill="white")
        gray = ImageOps.grayscale(tile).convert("RGBA")
        gray.putalpha(tile.getchannel("A"))
        if mode == "tile":
            area = Image.new("RGBA", (48, 48))
            gray_area = Image.new("RGBA", (48, 48))
            for y in (0, 16, 32):
                for x in (0, 16, 32):
                    area.paste(tile, (x, y))
                    gray_area.paste(gray, (x, y))
            panels = [
                (8, 19, "1x cor", "#858586", area, 1),
                (8, 81, "1x cinza", "#858586", gray_area, 1),
                (78, 19, "2x cor", "#858586", area, 2),
            ]
        else:
            panels = [
                (8, 19, "1x claro", "#c6c6c6", tile, 1),
                (66, 19, "1x escuro", "#373737", tile, 1),
                (124, 19, "1x cinza", "#858586", gray, 1),
                (8, 61, "4x cor", "#858586", tile, 4),
                (96, 61, "4x cinza", "#858586", gray, 4),
            ]
        for x, y, label, background, source, scale in panels:
            w = source.width * scale
            panel_width = 50 if mode == "item" and scale == 1 else w
            draw.text((left + x, top + y), label, fill="#d4d4d7")
            pos = (left + x, top + y + 13)
            draw.rectangle((pos[0], pos[1], pos[0] + panel_width - 1, pos[1] + w - 1), fill=background)
            preview = source.resize((w, w), Image.Resampling.NEAREST)
            sheet.paste(preview, (pos[0] + (panel_width - w) // 2, pos[1]), preview)
    return sheet


def shape_sheet(tiles, report):
    """Compare occupied texels at their original coordinates against the first sprite."""
    width, height = 168, 106
    columns = min(3, len(tiles))
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * width, rows * height + 17), "#242428")
    draw = ImageDraw.Draw(sheet)
    masks = [tile.getchannel("A").point([0] + [255] * 255) for tile in tiles]
    anchor = masks[0]
    for i, (mask, entry) in enumerate(zip(masks, report)):
        left, top = (i % columns) * width, (i // columns) * height
        shared = ImageChops.darker(mask, anchor)
        missing = ImageChops.subtract(anchor, mask)
        extra = ImageChops.subtract(mask, anchor)
        shared_count = shared.histogram()[255]
        extra_count = extra.histogram()[255]
        entry.update(bounds=mask.getbbox(), visible=shared_count + extra_count, shared=shared_count,
                     anchor_only=missing.histogram()[255], sprite_only=extra_count)
        name = Path(entry["path"]).stem[:21]
        draw.text((left + 8, top + 4), f"{i + 1}  {name}", fill="white")
        for x, label in ((8, "Silhueta 1x"), (84, "Sobreposicao 4x")):
            draw.text((left + x, top + 18), label, fill="#d4d4d7")
        silhouette = Image.new("RGB", (16, 16), "#424246")
        silhouette.paste("#e6e6e8", mask=mask)
        sheet.paste(silhouette, (left + 8, top + 32))
        overlay = Image.new("RGB", (16, 16), "#424246")
        overlay.paste("#e6e6e8", mask=shared)
        overlay.paste("#78c3ee", mask=missing)
        overlay.paste("#ffbe6e", mask=extra)
        sheet.paste(overlay.resize((64, 64), Image.Resampling.NEAREST), (left + 84, top + 32))
    y = rows * height
    draw.text((8, y), "Comum", fill="#e6e6e8")
    draw.text((62, y), "So na ancora (1)", fill="#78c3ee")
    draw.text((167, y), "So nesta amostra", fill="#ffbe6e")
    return sheet


def compare(readers, output, review=None):
    if not 2 <= len(readers) <= 12 or any(not name.endswith(".png") for name, _ in readers):
        raise ValueError("compare requires 2 to 12 exact PNG paths or local .png files")
    tiles = []
    report = []
    for i, (name, read) in enumerate(readers):
        with Image.open(io.BytesIO(read())) as image:
            if review in ("item", "tile", "shape") and image.size != (16, 16):
                raise ValueError("item, tile and shape review require 16 × 16 PNGs; use --review layout for other sizes")
            if review == "layout" and max(image.size) > 512:
                raise ValueError("layout review accepts dimensions up to 512 texels; compare the relevant UV region")
            tile = image.convert("RGBA")
            entry = {"cell": i + 1, "path": name}
            if review == "shape":
                entry["size"] = tile.size
            else:
                entry.update(palette(tile, 12))
            report.append(entry)
            if not review:
                scale = min(96 / tile.width, 96 / tile.height)
                tile = tile.resize((max(1, round(tile.width * scale)), max(1, round(tile.height * scale))),
                                   Image.Resampling.NEAREST)
            tiles.append(tile)
    if review == "shape":
        sheet = shape_sheet(tiles, report)
    elif review == "layout":
        sheet = layout_sheet(tiles, report)
    elif review:
        sheet = review_sheet(tiles, report, review)
    else:
        sheet = palette_sheet(tiles, report)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as target:
        sheet.save(target, "PNG")
    return report


def layout_sheet(tiles, report):
    """Keep each native UV or UI atlas aligned to the same texel grid."""
    max_width = max(tile.width for tile in tiles)
    max_height = max(tile.height for tile in tiles)
    zoom = 3 if max(max_width, max_height) <= 96 else 1
    width = max(144, 16 + zoom * max_width)
    height = 36 + (1 + zoom) * max_height
    columns = min(3, len(tiles))
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * width, rows * height), "#242428")
    draw = ImageDraw.Draw(sheet)
    for i, tile in enumerate(tiles):
        x, y = (i % columns) * width + 8, (i // columns) * height
        draw.text((x, y + 3), f"{i + 1}  {Path(report[i]['path']).stem[:22]}", fill="white")
        gray = ImageOps.grayscale(tile).convert("RGBA")
        gray.putalpha(tile.getchannel("A"))
        for panel, top, label in ((tile, y + 17, "1x cor"), (gray, y + 31 + max_height, f"{zoom}x cinza")):
            factor = 1 if panel is tile else zoom
            panel = panel.resize((panel.width * factor, panel.height * factor), Image.Resampling.NEAREST)
            draw.text((x, top - 1), label, fill="#d4d4d7", anchor="lb")
            draw.rectangle((x, top, x + panel.width - 1, top + panel.height - 1), fill="#858586")
            sheet.paste(panel, (x, top), panel)
    return sheet


def palette_sheet(tiles, report):
    width, height = 160, 155
    columns = min(4, len(tiles))
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new("RGB", (width * columns, height * rows), "#29292b")
    draw = ImageDraw.Draw(sheet)
    for i, preview in enumerate(tiles):
        left, top = (i % columns) * width, (i // columns) * height
        original_width, original_height = report[i]["size"]
        draw.rectangle((left + 26, top + 8, left + 133, top + 115), fill="#77777a")
        sheet.paste(preview, (left + (width - preview.width) // 2, top + 62 - preview.height // 2), preview)
        draw.text((left + 7, top + 120), f"{i+1}  {Path(report[i]['path']).stem[:20]}", fill="white")
        draw.text((left + 7, top + 135), f"{original_width} × {original_height} px", fill="#cccccc")
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default=VERSION)
    parser.add_argument("--jar", type=Path)
    parser.add_argument("--extra", type=Path, action="append", default=[])
    parser.add_argument("--asset-index", type=Path)
    parser.add_argument("--objects", type=Path)
    parser.add_argument("--sources", type=Path, help="Mapped source JAR for the requested Minecraft version")
    parser.add_argument("--builtin", choices=BUILTIN_PACKS, action="append", default=[])
    sub = parser.add_subparsers(dest="command", required=True)
    find = sub.add_parser("find")
    find.add_argument("area", choices=AREAS)
    find.add_argument("term", nargs="?", default="")
    find.add_argument("--limit", type=int, default=12, choices=range(1, 101), metavar="1..100")
    info = sub.add_parser("inspect")
    info.add_argument("paths", nargs="+")
    view = sub.add_parser("compare")
    view.add_argument("--out", required=True, type=Path)
    view.add_argument("--review", choices=("item", "tile", "shape", "layout"),
                      help="native review sheet; shape compares 16 × 16 alpha, layout keeps rectangular UV and UI")
    view.add_argument("paths", nargs="+")
    args = parser.parse_args()
    try:
        with ExitStack() as stack:
            files = inputs(args, stack)
            if args.command == "find":
                term = args.term.casefold()
                prefix = tuple(name + "/" for name in args.builtin)
                hits = []
                for path in files:
                    resource_path = path.partition("/")[2] if path.startswith(prefix) else path
                    if term in path.casefold() and any(fnmatch.fnmatchcase(resource_path, pattern)
                                                       for pattern in AREAS[args.area]):
                        hits.append(path)
                hits.sort()
                result = {"version": args.version, "count": len(hits), "paths": hits[:args.limit]}
            else:
                readers = []
                for path in args.paths:
                    reader = files.get(path)
                    if reader is None and args.command == "compare" and Path(path).is_file():
                        reader = Path(path).read_bytes
                    if reader is None:
                        raise ValueError(f"resource unavailable locally: {path}")
                    readers.append((path, reader))
                result = ([inspect(path, read) for path, read in readers] if args.command == "inspect"
                          else compare(readers, args.out, args.review))
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    main()

