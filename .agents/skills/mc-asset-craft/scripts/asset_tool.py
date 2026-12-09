"""Compose Minecraft texture assets and visual review sheets with Pillow."""

import argparse
import json
import math
import re
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont


def rgba(path):
    with Image.open(path) as image:
        return image.convert("RGBA")


def write_file(path, write, force):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb" if force else "xb") as handle:
        write(handle)


def save_png(path, image, force):
    write_file(path, lambda handle: image.save(handle, format="PNG"), force)


def write_json(path, data, force):
    payload = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    write_file(path, lambda handle: handle.write(payload), force)


def color(value):
    return ImageColor.getcolor(value, "RGBA")


def positive(value):
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return parsed


def texture_ref(value):
    if not re.fullmatch(r"[a-z0-9_.-]+:[a-z0-9_./-]+", value) or any(
        part in ("", ".", "..") for part in value.split(":")[1].split("/")
    ):
        raise argparse.ArgumentTypeError("use a namespaced texture without extension")
    if value.endswith(".png"):
        raise argparse.ArgumentTypeError("omit the .png suffix")
    return value


def crop(args):
    image = rgba(args.image)
    x, y, w, h = args.rect
    if min(x, y) < 0 or min(w, h) <= 0 or x + w > image.width or y + h > image.height:
        raise ValueError("crop rectangle extends outside the image")
    save_png(args.output, image.crop((x, y, x + w, y + h)), args.force)


def palette(args):
    image = rgba(args.image)
    mapping = {}
    for spec in args.replace:
        source, target = spec.split("=", 1)
        mapping[color(source)[:3]] = color(target)[:3]
    pixels = [(*mapping.get(pixel[:3], pixel[:3]), pixel[3]) for pixel in image.getdata()]
    image.putdata(pixels)
    save_png(args.output, image, args.force)


def layout(images, columns, width, height):
    grid_width = min(len(images), columns)
    grid_height = math.ceil(len(images) / grid_width)
    canvas = Image.new("RGBA", (width * grid_width, height * grid_height))
    for i, image in enumerate(images):
        yield canvas, image, i % grid_width * width, i // grid_width * height


def sheet(args):
    images = [rgba(path) for path in args.images]
    max_width = max(image.width for image in images) * args.scale
    max_height = max(image.height for image in images) * args.scale
    cell_width = max(176, max_width + 16)
    cell_height = max_height + 34
    font = ImageFont.load_default()
    for i, (canvas, image, x, y) in enumerate(layout(images, args.columns, cell_width, cell_height)):
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((x, y, x + cell_width - 1, y + cell_height - 1), fill="#212831")
        x0, y0 = x + 8, y + 8
        w, h = image.width * args.scale, image.height * args.scale
        for yy in range(0, h, 8):
            for xx in range(0, w, 8):
                fill = "#71808d" if (xx // 8 + yy // 8) % 2 else "#474e58"
                draw.rectangle((x0 + xx, y0 + yy, x0 + min(xx + 7, w-1), y0 + min(yy + 7, h-1)), fill=fill)
        canvas.alpha_composite(image.resize((w, h), Image.Resampling.NEAREST), (x0, y0))
        label = f"{i+1}. {args.images[i].stem}  {image.width}x{image.height}"
        while len(label) > 4 and draw.textlength(label, font=font) > cell_width - 16:
            label = label[:-4] + "..."
        draw.text((x + 8, y + max_height + 14), label, font=font, fill="#ffffff")
    save_png(args.output, canvas, args.force)


def atlas(args):
    images = [rgba(path) for path in args.images]
    names = [path.stem for path in args.images]
    if len(names) != len(set(names)):
        raise ValueError("atlas inputs need unique basenames")
    if args.output.resolve() == args.map.resolve():
        raise ValueError("atlas PNG and atlas map must be different files")
    if not args.force and (args.output.exists() or args.map.exists()):
        raise ValueError("output already exists")
    width = max(image.width for image in images) + 2 * args.padding
    height = max(image.height for image in images) + 2 * args.padding
    regions = {}
    for i, (canvas, image, x, y) in enumerate(layout(images, args.columns, width, height)):
        x, y = x + args.padding, y + args.padding
        canvas.alpha_composite(image, (x, y))
        regions[names[i]] = {"x": x, "y": y, "width": image.width, "height": image.height}
    save_png(args.output, canvas, args.force)
    write_json(args.map, {"width": canvas.width, "height": canvas.height, "regions": regions}, args.force)


def animation(args):
    images = [rgba(path) for path in args.images]
    width, height = images[0].size
    if any(image.size != (width, height) for image in images):
        raise ValueError("all animation frames need the same dimensions")
    metadata = args.output.with_suffix(args.output.suffix + ".mcmeta")
    if not args.force and (args.output.exists() or metadata.exists()):
        raise ValueError("output already exists")
    canvas = Image.new("RGBA", (width, height * len(images)))
    for index, image in enumerate(images):
        canvas.alpha_composite(image, (0, index * height))
    save_png(args.output, canvas, args.force)
    write_json(metadata, {"animation": {
        "width": width, "height": height, "frametime": args.ticks, "interpolate": args.interpolate
    }}, args.force)


def model(args):
    if args.kind == "item":
        data = {"parent": "minecraft:item/generated", "textures": {"layer0": args.texture}}
    else:
        data = {"parent": "minecraft:block/cube_all", "textures": {"all": args.texture}}
    write_json(args.output, data, args.force)


def gecko_geometry(args):
    width, height = args.texture_size
    x, y, z = args.cube_size
    if 2 * (x + z) > width or y + z > height:
        raise ValueError("box UV does not fit the texture")
    identifier = args.identifier.replace(":", ".")
    geometry = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": f"geometry.{identifier}",
                "texture_width": width, "texture_height": height,
                "visible_bounds_width": max(x, z) / 16 + 1,
                "visible_bounds_height": y / 16 + 1,
                "visible_bounds_offset": [0, y / 32, 0],
            },
            "bones": [{
                "name": "root", "pivot": [0, 0, 0], "cubes": [{
                    "origin": [-x / 2, 0, -z / 2], "size": [x, y, z], "uv": [0, 0]
                }]
            }]
        }]
    }
    write_json(args.output, geometry, args.force)


def nonnegative(value):
    parsed = int(value)
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be non-negative")
    return parsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tools = parser.add_subparsers(dest="command", required=True)
    for name, handler in (
        ("crop", crop), ("palette", palette), ("sheet", sheet), ("atlas", atlas),
        ("animation", animation), ("model", model), ("gecko-geometry", gecko_geometry)
    ):
        tool = tools.add_parser(name)
        tool.set_defaults(handler=handler)
        tool.add_argument("--output", type=Path, required=True)
        tool.add_argument("--force", action="store_true")
        if handler in (sheet, atlas, animation):
            tool.add_argument("images", type=Path, nargs="+")
        if handler in (crop, palette):
            tool.add_argument("image", type=Path)
        if handler in (atlas, sheet):
            tool.add_argument("--columns", type=positive, default=4)
        if handler in (crop,):
            tool.add_argument("--rect", type=int, nargs=4, required=True, metavar=("X", "Y", "W", "H"))
        if handler is palette:
            tool.add_argument("--replace", action="append", required=True, metavar="SOURCE=TARGET")
        if handler is sheet:
            tool.add_argument("--scale", type=positive, default=4)
        if handler is atlas:
            tool.add_argument("--padding", type=nonnegative, default=1)
            tool.add_argument("--map", type=Path, required=True)
        if handler is animation:
            tool.add_argument("--ticks", type=positive, default=2)
            tool.add_argument("--interpolate", action="store_true")
        if handler is model:
            tool.add_argument("kind", choices=("item", "block"))
            tool.add_argument("texture", type=texture_ref)
        if handler is gecko_geometry:
            tool.add_argument("identifier", type=texture_ref)
            tool.add_argument("--texture-size", type=positive, nargs=2, default=(32, 32))
            tool.add_argument("--cube-size", type=positive, nargs=3, default=(8, 8, 8))
    args = parser.parse_args()
    try:
        args.handler(args)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
