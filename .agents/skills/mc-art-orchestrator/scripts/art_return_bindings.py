"""Validate how returned textures will be consumed in NeoForge 1.21.1."""

import re
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from art_manifest import check_schema, contained, read_json, require, resource_path
from art_return_pixels import alpha_shape, difference

SCHEMA = Path(__file__).resolve().parents[1] / "references/return-bindings.schema.json"
RESOURCE = re.compile(r"(?:^|/)assets/[a-z0-9_.-]+/[a-z0-9_./-]+$")


def resource(name):
    match = RESOURCE.search(name)
    require(match, f"Expected a Minecraft asset path: {name}")
    return match.start() + (1 if match[0].startswith("/") else 0)


def overlaps(a, b):
    return max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])


def bindings(path, assets):
    data = read_json(path) if path else {}
    check_schema(data, SCHEMA)
    for field, kind in (("uv", "uv"), ("ui", "ui"), ("animation", None)):
        for key in data.get(field, {}):
            require(key in assets and (assets[key]["kind"] == kind if kind else "raster" in assets[key]),
                    f"{field}: invalid or incompatible asset {key}")
    return data


def resolved_texture(textures, name):
    seen = set()
    while isinstance(name, str) and name.startswith("#"):
        require(name not in seen, f"Cyclic model texture reference: {name}")
        seen.add(name)
        name = textures.get(name[1:])
    return resource_path(name, "textures", ".png") if isinstance(name, str) else None


def java_atlas(key, model, target, native, faces, options):
    require(isinstance(model.get("elements"), list) and model["elements"],
            f"{key}: provide the resolved Java model elements")
    if "texture_size" in model:
        require(model["texture_size"] == native, f"{key}: model texture_size differs from the native atlas")
    rebound = {}
    for index, element in enumerate(model["elements"]):
        for direction, face in element.get("faces", {}).items():
            if resolved_texture(model.get("textures", {}), face.get("texture")) == target:
                rebound[index, direction] = face
    actual = set()
    face_options = options.get("faces", {})
    require(face_options.keys() <= faces.keys(), f"{key}: unknown UV face in binding policy")
    for name, rect in faces.items():
        spec = face_options.get(name, {})
        face_key = (spec.get("element", 0), spec.get("direction", name))
        require(face_key in rebound and face_key not in actual, f"{key}: missing or duplicated bound face {face_key}")
        actual.add(face_key)
        face = rebound[face_key]
        uv = face.get("uv")
        require(isinstance(uv, list) and len(uv) == 4 and all(type(v) in (int, float) and 0 <= v <= 16 for v in uv),
                f"{key}/{name}: expected four explicit Java UV endpoints in [0, 16]")
        x, y, right, bottom = [Fraction(str(v)) * dim / 16 for v, dim in zip(uv, native * 2)]
        require(list(map(int, (min(x, right), min(y, bottom), max(x, right), max(y, bottom)))) == rect
                and all(value.denominator == 1 for value in (x, y, right, bottom)),
                f"{key}/{name}: actual face UV differs from native island")
        require((x > right) == spec.get("flip_x", False) and (y > bottom) == spec.get("flip_y", False)
                and face.get("rotation", 0) == spec.get("rotation", 0), f"{key}/{name}: UV orientation differs")
    require(actual == rebound.keys(), f"{key}: bound faces and manifest islands differ")


def inspect_uv(asset, model, options, image):
    key, native = asset["id"], asset["raster"]["native"]
    faces = {face["name"]: face["rect"] for face in asset["uv"]["faces"]}
    target = asset["destination"]["path"]
    java_atlas(key, model, target[resource(target):], native, faces, options)
    padding = options.get("padding", 0)
    levels = options.get("mipmap_levels", 0)
    if levels:
        spacing = 1 << levels
        require(padding >= spacing and all(dim % spacing == 0 for dim in native),
                f"{key}: mipmap size and island padding are incompatible")
    boxes = []
    for name, (x, y, right, bottom) in faces.items():
        box = [x - padding, y - padding, right + padding, bottom + padding]
        require(contained(box, [0, 0, *native]), f"{key}/{name}: UV padding clips at atlas edge")
        if asset["raster"]["alpha"] == "opaque" or levels:
            require(image.crop(box).getchannel("A").getextrema() == (255, 255),
                    f"{key}/{name}: sampled face or mipmap padding is transparent")
        require(image.crop((x, y, right, bottom)).getchannel("A").getbbox(), f"{key}/{name}: empty UV island")
        boxes.append(box)
    if not options.get("overlays"):
        require(not any(overlaps(a, b) for a, b in combinations(boxes, 2)), f"{key}: overlapping UV islands or padding")


def ui_geometry(asset, settings):
    key, ui, raster = asset["id"], asset["ui"], asset["raster"]
    density = Fraction(str(raster["density"]["value"]))
    native = raster["native"]
    logical = [Fraction(dim, 1) / density for dim in native]
    require(all(v.denominator == 1 for v in logical), f"{key}: irregular logical GUI dimensions")
    natural = list(map(int, logical))
    width, height = settings.get("target_size", natural)
    x, y = ui["position"]
    if ui["scaling"] == "fixed":
        require([width, height] == natural, f"{key}: fixed GUI element resizes")
    margins = ui.get("margins_ltrb")
    if ui["scaling"] == "nine-slice":
        border = [Fraction(v, 1) / density for v in margins]
        require(all(v.denominator == 1 for v in border) and border[0] + border[2] < width
                and border[1] + border[3] < height, f"{key}: nine-slice cannot fit the logical target")
    if settings.get("screen_size"):
        require(contained([x, y, x + width, y + height], [0, 0, *settings["screen_size"]]),
                f"{key}: GUI element clips the declared screen")
    if settings.get("hitbox"):
        require(contained(settings["hitbox"], [x, y, x + width, y + height]),
                f"{key}: hitbox exceeds the logical GUI element")
    return (ui["position"], native, density, (width, height), ui["scaling"], margins, ui["game_text"])


def gui_metadata(asset, metadata):
    if not metadata and "/textures/gui/sprites/" not in asset["destination"]["path"]:
        return  # Code-driven sprites can carry geometry directly in the screen.
    ui = asset["ui"]
    scaling = (metadata or {}).get("gui", {}).get("scaling", {})
    kind = {"nine-slice": "nine_slice", "tile": "tile"}.get(ui["scaling"])
    if kind:
        name = asset["id"]
        require(scaling.get("type") == kind and [scaling.get("width"), scaling.get("height")] == asset["raster"]["native"],
                f"{name}: sprite .mcmeta scaling or dimensions differ")
        if kind == "nine_slice":
            border = scaling.get("border")
            if isinstance(border, dict):
                border = [border.get(k) for k in ("left", "top", "right", "bottom")]
            elif type(border) is int:
                border = [border] * 4
            require(border == ui["margins_ltrb"], f"{name}: sprite .mcmeta margins differ")


def animation(asset, image, metadata, options):
    key = asset["id"]
    if not options and not metadata.get("animation"):
        return
    anim = metadata.get("animation")
    require(isinstance(anim, dict), f"{key}: expected .png.mcmeta animation")
    width, height = image.size
    default = min(width, height)
    frame_w = anim.get("width", width if "height" in anim else default)
    frame_h = anim.get("height", height if "width" in anim else default)
    require(all(type(v) is int and v > 0 for v in (frame_w, frame_h))
            and not width % frame_w and not height % frame_h, f"{key}: irregular animation frame size")
    columns, rows = width // frame_w, height // frame_h
    frames = anim.get("frames", list(range(columns * rows)))
    require(isinstance(frames, list) and frames, f"{key}: expected animation frames")
    order, ticks = [], []
    for frame in frames:
        index = frame.get("index") if isinstance(frame, dict) else frame
        time = frame.get("time", anim.get("frametime", 1)) if isinstance(frame, dict) else anim.get("frametime", 1)
        require(type(index) is int and 0 <= index < columns * rows and type(time) is int and time > 0,
                f"{key}: invalid animation frame or duration")
        order.append(index)
        ticks.append(time)
    if options:
        require(options["frame_size"] == [frame_w, frame_h] and options["order"] == order,
                f"{key}: animation order or dimensions differ from recorded contract")
    if "vfx" in asset:
        rects = []
        for index in order:
            x, y = index % columns * frame_w, index // columns * frame_h
            rects.append([x, y, x + frame_w, y + frame_h])
        require(list(zip(rects, ticks)) == [(f["rect"], f["ticks"]) for f in asset["vfx"]["frames"]],
                f"{key}: .mcmeta frame geometry, order or timings differ from the manifest")


def inspect_bindings(assets, edges, images, options, read_document):
    sources = defaultdict(list)
    for edge in edges:
        source, target = assets[edge["from"]], assets[edge["to"]]
        if edge["role"] == "texture" and source["kind"] == "model":
            sources[target["id"]].append(source)
        if edge["role"] == "state" and source["kind"] == "ui":
            require(target["kind"] == "ui" and all(source["ui"][k] == target["ui"][k] for k in ("screen", "element")),
                    f"{source['id']}: state relation points to a different control")
    groups = defaultdict(list)
    for key, asset in assets.items():
        if key not in images:
            continue
        image = images[key]
        metadata = read_document(asset["destination"]["path"] + ".mcmeta", optional=True)
        animation(asset, image, metadata or {}, options.get("animation", {}).get(key))
        if asset["kind"] == "ui":
            ui = asset["ui"]
            settings = options.get("ui", {}).get(key, {})
            groups[asset["family_id"], ui["screen"], ui["element"]].append(
                (key, ui_geometry(asset, settings), alpha_shape(image), settings))
            gui_metadata(asset, metadata)
        if asset["kind"] == "uv":
            require(sources[key], f"{key}: no model -> texture binding")
            for model in sources[key]:
                require("java" in model["model"]["format"].lower(),
                        f"{key}: explicit Java JSON UV validation is required; review other exporters separately")
                inspect_uv(asset, read_document(model["destination"]["path"]), options.get("uv", {}).get(key, {}), image)
    for group in groups.values():
        first, *rest = group
        for key, geometry, silhouette, settings in rest:
            require(geometry == first[1] and all(settings.get(k) == first[3].get(k) for k in ("hitbox", "screen_size")),
                    f"{key}: GUI states differ in geometry, alignment or hitbox")
            if not (settings.get("variable_footprint") or first[3].get("variable_footprint")):
                require(not difference(silhouette, first[2]), f"{key}: GUI state footprint differs")
