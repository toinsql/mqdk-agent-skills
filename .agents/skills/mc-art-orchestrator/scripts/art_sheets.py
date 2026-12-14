"""Lay out and render technical sheets. Pillow only moves existing pixels."""

import io
import math
import sys
import unicodedata
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageChops, ImageDraw, ImageFont

from art_manifest import digest, inside, load_png, rect_inside, require

SKILLS = Path(__file__).resolve().parents[2]
SECTION_LABELS = {"items-blocks": "Itens e blocos", "models-uv": "Modelos e texturas UV",
                  "ui": "Interface", "vfx": "Efeitos visuais"}
REFERENCE_ORDER = {"native": 0, "appearance": 1, "link": 2}
APPEARANCE_FORMATS = {"PNG": "png", "JPEG": "jpg", "WEBP": "webp"}


def png(image, path):
    image.save(path, format="PNG", compress_level=9)


def plot_rect(draw, rect, **options):
    x, y, right, bottom = rect
    draw.rectangle((x, y, right - 1, bottom - 1), **options)


def scaled(image, scale):
    return image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)


def plan_pages(plan):
    groups = defaultdict(list)
    for asset in plan["assets"]:
        if "raster" in asset and asset["action"] != "REMOVE":
            groups[asset["raster"]["layout"]].append(asset)
    pages = []
    for name, layout in sorted(plan["layouts"].items()):
        scale = layout["scale"]
        width, height = layout["canvas"]
        cell_w, cell_h = layout["cell"]
        origin_x, origin_y = layout["origin"]
        pad = layout["padding"]
        require(all(value % scale == 0 for value in (*layout["canvas"], *layout["cell"], *layout["origin"], pad)),
                f"{name}: canvas, cell, origin and padding must align to scale {scale}")
        columns, rows = (width - origin_x) // cell_w, (height - origin_y) // cell_h
        require(columns > 0 and rows > 0, f"{name}: no grid cells fit")
        grids = []
        # Place larger footprints first, stable by ID, leaving small slots to fill gaps.
        footprints = []
        for asset in groups[name]:
            native_w, native_h = asset["raster"]["native"]
            w, h = native_w * scale, native_h * scale
            span_x, span_y = math.ceil((w + 2 * pad) / cell_w), math.ceil((h + 2 * pad) / cell_h)
            require(span_x <= columns and span_y <= rows, f"{asset['id']}: asset cannot fit layout {name}")
            footprints.append((span_x, span_y, w, h, asset["id"]))
        for dx, dy, w, h, asset_id in sorted(footprints, key=lambda item: (-item[0] * item[1], item[4])):
            position = None
            for index in range(len(grids) + 1):
                if index == len(grids):
                    grids.append([])
                    pages.append({**layout, "id": f"{name}-{index + 1:03}", "layout": name, "slots": {}})
                reserved = grids[index]
                for y in range(rows - dy + 1):
                    for x in range(columns - dx + 1):
                        if all(x + dx <= l or y + dy <= t or x >= r or y >= b for l, t, r, b in reserved):
                            position = (x, y)
                            break
                    if position:
                        break
                if position:
                    break
            x, y = position
            left, top = origin_x + x * cell_w, origin_y + y * cell_h
            slot = [left, top, left + dx * cell_w, top + dy * cell_h]
            px = left + ((dx * cell_w - w) // (2 * scale)) * scale
            py = top + ((dy * cell_h - h) // (2 * scale)) * scale
            production = [px, py, px + w, py + h]
            entry = {"slot": slot, "production": production, "native": [w // scale, h // scale]}
            grids[index].append((x, y, x + dx, y + dy))
            pages[-len(grids) + index]["slots"][asset_id] = entry
    return pages


def native_mask(asset, root, source):
    raster = asset["raster"]
    size = tuple(raster["native"])
    editable = asset["action"] in ("CREATE", "EDIT")
    regions = []
    if asset["kind"] == "uv" and asset["uv"]["lock_islands"]:
        regions = [face["rect"] for face in asset["uv"]["faces"]]
    if asset["kind"] == "vfx":
        regions = [frame["rect"] for frame in asset["vfx"]["frames"]]
    mask = Image.new("L", size, 255 if editable and not regions else 0)
    if editable:
        draw = ImageDraw.Draw(mask)
        for region in regions:
            plot_rect(draw, region, fill=255)
    if editable and "mask" in raster:
        spec = raster["mask"]
        require(spec["authorized_for_handoff"], f"{asset['id']}: mask has no handoff authorization")
        raw = inside(root, spec["path"]).read_bytes()
        supplied = load_png(raw, f"{asset['id']} mask", size)
        binary = supplied.getchannel("R")
        require(supplied.getchannel("A").getextrema() == (255, 255)
                and all(ImageChops.difference(binary, supplied.getchannel(channel)).getbbox() is None for channel in "GB")
                and not any(binary.histogram()[1:255]), f"{asset['id']}: mask must be opaque black and white")
        mask = ImageChops.multiply(mask, binary)
    if raster.get("lock_source_silhouette"):
        silhouette = source.getchannel("A").point([0] + [255] * 255)
        mask = ImageChops.multiply(mask, silhouette)
    require(not editable or mask.getbbox(), f"{asset['id']}: editable region is empty")
    return mask


def draw_page(page, assets, root, folder):
    size = tuple(page["canvas"])
    scale = page["scale"]
    target = Image.new("RGBA", size)
    full_mask = Image.new("L", size)
    preview = Image.new("RGB", size, "#182027")
    draws = ImageDraw.Draw(preview)
    (folder / "masks").mkdir()
    for asset_id, entry in sorted(page["slots"].items()):
        asset = assets[asset_id]
        xy = tuple(entry["production"][:2])
        image = None
        if "source" in asset:
            source = asset["source"]
            require(source["authorized_for_handoff"], f"{asset_id}: source has no handoff authorization")
            raw = inside(root, source["path"]).read_bytes()
            image = load_png(raw, asset_id)
            entry["source_sha256"] = digest(raw)
            if "rect" in source:
                require(rect_inside(source["rect"], image.size), f"{asset_id}: source crop outside PNG")
                image = image.crop(source["rect"])
            require(list(image.size) == entry["native"], f"{asset_id}: source dimensions differ from native slot")
            target.paste(scaled(image, scale), xy)
        mask = native_mask(asset, root, image)
        mask_name = f"masks/{asset_id}.png"
        png(mask, folder / mask_name)
        entry["native_mask"] = mask_name
        full_mask.paste(scaled(mask, scale), xy)
        plot_rect(draws, entry["slot"], outline="#495662")
        plot_rect(draws, entry["production"], fill="#536371")
        width, height = entry["native"]
        region = entry["production"]
        for y in range(region[1], region[3], max(8, scale)):
            for x in range(region[0], region[2], max(8, scale)):
                if ((x - region[0]) // max(8, scale) + (y - region[1]) // max(8, scale)) % 2:
                    plot_rect(draws, (x, y, min(x + max(8, scale), region[2]), min(y + max(8, scale), region[3])), fill="#728390")
        art = target.crop(region)
        preview.paste(art, xy, art)
        label = f"{asset_id} {asset['action']} {width}x{height}"
        slot_x, slot_y, slot_right, _ = entry["slot"]
        if region[1] - slot_y >= 14 and slot_right - slot_x >= draws.textlength(label) + 6:
            draws.text((slot_x + 4, slot_y + 2), label, fill="white")
    png(target, folder / "TARGET.png")
    png(full_mask, folder / "MASK.png")
    png(preview, folder / "PREVIEW.png")
    page["actionable"] = full_mask.getbbox() is not None


def reference_inputs(plan, root, jar):
    images = {}
    info = {}
    catalogue = None
    with ExitStack() as stack:
        vanilla_files = None
        for ref in sorted(plan["references"], key=lambda row: row["id"]):
            identifier = ref["id"]
            record = {"status": "link", "sha256": ref.get("sha256")}
            info[identifier] = record
            if ref["origin"] == "catalogue":
                if catalogue is None:
                    sys.path.insert(0, str(SKILLS / "mc-art-direction/scripts"))
                    from references import load_catalog
                    catalogue = {item["id"]: item for item in load_catalog()}
                require(ref["catalogue_id"] in catalogue, f"{identifier}: unknown bibliography ID")
                row = catalogue[ref["catalogue_id"]]
                record["catalogue_source"] = row["fontes"]["pagina"]
                record["catalogue_principle"] = row["transferir"]
            if ref["kind"] == "link":
                continue
            if ref["origin"] == "vanilla":
                if vanilla_files is None:
                    sys.path.insert(0, str(SKILLS / "mc-asset-craft/scripts"))
                    import vanilla
                    vanilla_files = vanilla.inputs(SimpleNamespace(
                        version=vanilla.VERSION, jar=jar, extra=[], asset_index=None,
                        objects=None, sources=None, builtin=[]), stack)
                require(ref["version"] == vanilla.VERSION and ref["path"] in vanilla_files,
                        f"{identifier}: asset missing from verified vanilla version")
                raw = vanilla_files[ref["path"]]()
            else:
                raw = inside(root, ref["path"]).read_bytes()
            extension = "png"
            if ref["kind"] == "native":
                image = load_png(raw, identifier, ref["native"])
            else:
                with Image.open(io.BytesIO(raw)) as source:
                    require(source.format in APPEARANCE_FORMATS and not getattr(source, "is_animated", False),
                            f"{identifier}: expected a static PNG, JPEG or WebP reference")
                    extension = APPEARANCE_FORMATS[source.format]
                    image = source.convert("RGBA")
            sha = digest(raw)
            require("sha256" not in ref or ref["sha256"] == sha, f"{identifier}: reference hash mismatch")
            portable = ref["rights"]["redistribute"] and ref["rights"]["upload"]
            images[identifier] = (image, raw)
            record.update(status="portable" if portable else "local-only", sha256=sha,
                          image_pixels=list(image.size), file_extension=extension)
    return images, info


def contact_sheets(refs, images, folder):
    """Pack unscaled-or-integer native pixels separately from appearance previews."""
    if not refs:
        return [], {}
    folder.mkdir(parents=True, exist_ok=True)
    width, height, gap = 1536, 1536, 20
    contacts = [Image.new("RGB", (width, height), "#182027")]
    extents = [(0, 0)]
    index = {}
    x, y, row_h = gap, gap, 0
    previous = None
    try:
        font = ImageFont.load_default(size=15)
    except TypeError:  # Pillow 10.0
        font = ImageFont.load_default()
    for ref in sorted(refs, key=lambda item: (list(SECTION_LABELS).index(item["section"]),
                                             REFERENCE_ORDER[item["kind"] if item["id"] in images else "link"],
                                             item["id"])):
        identifier = ref["id"]
        image = images.get(identifier, (None,))[0]
        label_kind = "link / analise"
        if image is not None and ref["kind"] == "native":
            factor = ref.get("display_scale", 1)
            label_kind = f"nativo {image.width}x{image.height} ({factor}x)"
            require(max(image.size) * factor <= width - 2 * gap - 80,
                    f"{identifier}: reference too large; choose a smaller integer display scale or use a link")
            image = scaled(image, factor)
        elif image is not None:
            image = image.copy()
            image.thumbnail((460, 330), Image.Resampling.LANCZOS)
            label_kind = "aparencia / pre-visualizacao"
        card_w = max(320, image.width if image is not None else 0) + 16
        card_h = 80 + (image.height if image is not None else 0)
        group = ref["section"]
        if group != previous or x + card_w + gap > width:
            x, y, row_h = gap, y + row_h, 0
        if y + card_h + 32 >= height:
            contacts.append(Image.new("RGB", (width, height), "#182027"))
            extents.append((0, 0))
            x, y, row_h, previous = gap, gap, 0, None
        if group != previous:
            ImageDraw.Draw(contacts[-1]).text((gap, y), SECTION_LABELS[group], font=font, fill="#9ec5d8")
            previous = group
            y += 24
        draw = ImageDraw.Draw(contacts[-1])
        card_color = "#343b51" if image is not None and ref["kind"] == "appearance" else "#2d3944"
        plot_rect(draw, [x, y, x + card_w, y + card_h - 4], fill=card_color)
        for line, offset, color in ((f"{identifier}  {ref['title']}", 8, "white"),
                                    (label_kind, 29, "#bfd6e3"),
                                    (f"{ref['author']} · {ref['version']}", 50, "#bfd6e3")):
            # The Pillow bundled font covers only a limited repertoire across versions.
            display = unicodedata.normalize("NFKD", line).encode("ascii", "ignore").decode("ascii")
            while draw.textlength(display, font=font) > card_w - 16:
                display = display[:-4] + "..."
            draw.text((x + 8, y + offset), display, font=font, fill=color)
        if image is not None:
            contacts[-1].paste(image, (x + 8, y + 70), image)
        index[identifier] = f"REF-{len(contacts):03}.png"
        extent_w, extent_h = extents[-1]
        extents[-1] = (max(extent_w, x + card_w + gap), max(extent_h, y + card_h + gap))
        x, row_h = x + card_w + gap, max(row_h, card_h)
    names = []
    for number, (image, (extent_w, extent_h)) in enumerate(zip(contacts, extents), 1):
        name = f"REF-{number:03}.png"
        png(image.crop((0, 0, max(256, extent_w), max(256, extent_h))), folder / name)
        names.append(name)
    return names, index
