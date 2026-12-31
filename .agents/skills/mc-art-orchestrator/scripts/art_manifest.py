"""Validate editorial manifests and collect evidence from a Minecraft project."""

import hashlib
import io
import json
import re
from pathlib import Path, PureWindowsPath

from jsonschema import Draft202012Validator
from PIL import Image

SCHEMA = Path(__file__).resolve().parents[1] / "references/manifest.schema.json"
SECTIONS = {"item": "items-blocks", "block": "items-blocks", "model": "models-uv",
            "uv": "models-uv", "ui": "ui", "vfx": "vfx"}
PREFIX = {"item": "I", "block": "B", "model": "M", "uv": "T", "ui": "U", "vfx": "V"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=object_pairs)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def overlaps(a, b):
    return max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])


def relative(name):
    path = PureWindowsPath(name)
    pieces = name.split("/")
    require(not path.drive and not path.root and not any(
        part in ("", ".", "..") or part.endswith((" ", ".")) or PureWindowsPath(part).is_reserved()
        for part in pieces
    ) and not re.search(r'[\\:*?"<>|\x00-\x1f]', name), f"Unsafe relative path: {name}")
    return name


def inside(root, name):
    candidate = (root / relative(name)).resolve()
    require(candidate.is_relative_to(root.resolve()), f"Path escapes input root: {name}")
    return candidate


def indexed(rows):
    result = {}
    for row in rows:
        identifier = row["id"]
        require(identifier not in result, f"Duplicate ID: {identifier}")
        result[identifier] = row
    return result


def rect_inside(rect, size):
    x, y, right, bottom = rect
    return 0 <= x < right <= size[0] and 0 <= y < bottom <= size[1]


def contained(rect, bounds):
    x, y, right, bottom = rect
    left, top, bound_right, bound_bottom = bounds
    return left <= x < right <= bound_right and top <= y < bottom <= bound_bottom


def load_png(data, label, size=None):
    with Image.open(io.BytesIO(data)) as source:
        require(source.format == "PNG" and not getattr(source, "is_animated", False),
                f"{label}: expected a static PNG")
        require(not size or list(source.size) == list(size),
                f"{label}: expected {size}, got {source.size}")
        return source.convert("RGBA")


def check_schema(data, schema):
    validator = Draft202012Validator(read_json(schema))
    error = next(validator.iter_errors(data), None)
    if error:
        raise ValueError(f"{error.json_path}: {error.message}")


def validate_manifest(data):
    check_schema(data, SCHEMA)
    families = indexed(data["families"])
    refs = indexed(data["references"])
    assets = indexed(data["assets"])
    layouts = data["layouts"]
    palette = data["art_bible"]["palettes"]
    for name in (data["project"], data["revision"], *layouts):
        relative(name)
    for ref_id, ref in refs.items():
        file_backed = ref["origin"] in ("file", "vanilla")
        require(("path" in ref) == file_backed and (ref["kind"] != "link") == file_backed,
                f"{ref_id}: image references need a file; links carry metadata only")
        require(("catalogue_id" in ref) == (ref["origin"] == "catalogue"),
                f"{ref_id}: catalogue references need a catalogue_id")
        if file_backed:
            relative(ref["path"])
        if ref["kind"] == "native":
            require("native" in ref, f"{ref_id}: declare native dimensions for verification")
        if ref["origin"] == "vanilla":
            require(ref["kind"] == "native" and ref["path"].startswith("assets/minecraft/"),
                    f"{ref_id}: vanilla references must be native Minecraft assets")
    for family_id, family in families.items():
        require(set(family["reference_ids"]) <= refs.keys(), f"{family_id}: unknown reference")
    ui_densities = {}
    ui_states = set()
    outputs = {}
    for asset_id, asset in sorted(assets.items()):
        family_id = asset["family_id"]
        kind = asset["kind"]
        action = asset["action"]
        require(asset_id.startswith(PREFIX[kind]), f"{asset_id}: ID prefix must match {kind}")
        require(family_id in families, f"{asset_id}: unknown family {family_id}")
        destination = relative(asset["destination"]["path"])
        if kind != "model" and action in ("CREATE", "EDIT"):
            source = asset.get("source", {})
            crop = source.get("rect") if action == "EDIT" and source.get("path") == destination else None
            group = outputs.setdefault(destination.casefold(), [])
            for previous, path, rect in group:
                require(path == destination and rect and crop and not overlaps(rect, crop),
                        f"{asset_id}: duplicate raster destination with {previous}")
            group.append((asset_id, destination, crop))
        sources = set(asset["reference_ids"]) | set(families[family_id]["reference_ids"])
        require(sources <= refs.keys(), f"{asset_id}: unknown reference")
        uses = set(asset["brief"]["reference_use"])
        require(set(asset["reference_ids"]) <= uses <= sources, f"{asset_id}: explain each asset reference by ID")
        require(asset["status"] != "approved" or action == "KEEP", f"{asset_id}: approved assets must be kept; reclassify explicitly to change")
        if "source" in asset:
            relative(asset["source"]["path"])
        if kind == "model":
            require(set(asset["model"]["views"].values()) <= sources, f"{asset_id}: unknown model view")
            for view_id in asset["model"]["views"].values():
                require(refs[view_id]["kind"] in ("appearance", "link"),
                        f"{asset_id}: {view_id} must be an appearance reference or link")
            continue
        raster = asset["raster"]
        require(raster["layout"] in layouts and layouts[raster["layout"]]["section"] == SECTIONS[kind],
                f"{asset_id}: unknown or incompatible layout")
        require(set(raster["materials"]) <= palette.keys(), f"{asset_id}: unknown material ramp")
        require(action != "EDIT" or "source" in asset, f"{asset_id}: EDIT requires an existing PNG source")
        require(action != "CREATE" or "source" not in asset, f"{asset_id}: CREATE starts from a blank slot")
        require(not raster.get("lock_source_silhouette") or action == "EDIT",
                f"{asset_id}: a silhouette lock needs an EDIT source")
        if "mask" in raster:
            relative(raster["mask"]["path"])
        size = raster["native"]
        if kind == "uv":
            faces = asset["uv"]["faces"]
            require(len({face["name"] for face in faces}) == len(faces), f"{asset_id}: duplicate UV face")
            require(all(rect_inside(face["rect"], size) for face in faces), f"{asset_id}: UV face outside native atlas")
        if kind == "vfx":
            for frame in asset["vfx"]["frames"]:
                require(rect_inside(frame["rect"], size) and contained(
                    [*frame["center"], frame["center"][0] + 1, frame["center"][1] + 1], frame["rect"]),
                    f"{asset_id}: frame or center outside VFX region")
        if kind == "ui":
            ui = asset["ui"]
            density = raster["density"]
            require(density["unit"] == "texels/gui-pixel", f"{asset_id}: expected GUI density")
            if "exception" not in density and action != "REMOVE":
                standard = ui_densities.setdefault(family_id, density["value"])
                require(density["value"] == standard, f"{asset_id}: GUI density differs without an exception")
            key = (family_id, ui["screen"], ui["element"], ui["state"])
            require(key not in ui_states, f"{asset_id}: duplicate UI element state")
            ui_states.add(key)
            if ui["scaling"] == "nine-slice":
                require("margins_ltrb" in ui, f"{asset_id}: nine-slice margins required")
                left, top, right, bottom = ui["margins_ltrb"]
                require(left + right < size[0] and top + bottom < size[1], f"{asset_id}: invalid nine-slice margins")
    roles = {"model": {"model"}, "texture": {"uv"}, "icon": {"item", "block", "ui"},
             "state": {"block", "ui"}, "ui": {"ui"}, "effect": {"vfx"}}
    for edge in data["relations"]:
        src, dst, role = (edge[field] for field in ("from", "to", "role"))
        require(src in assets and dst in assets and src != dst, f"Invalid relation {src} -> {dst}")
        require(role not in roles or assets[dst]["kind"] in roles[role],
                f"Incompatible {role} relation {src} -> {dst}")
        if role == "state" and assets[src]["kind"] == "ui":
            require(assets[dst]["kind"] == "ui" and
                    assets[src]["family_id"] == assets[dst]["family_id"] and
                    all(assets[src]["ui"][k] == assets[dst]["ui"][k] for k in ("screen", "element")),
                    f"{src}: state relation points to a different control")
    return data


def resource_path(value, folder, suffix):
    if value.startswith("#"):
        return None
    namespace, separator, resource = value.partition(":")
    if not separator:
        # Unqualified Minecraft resource locations resolve to the vanilla namespace.
        resource, namespace = namespace, "minecraft"
    return f"assets/{namespace}/{folder}/{resource}{suffix}"


def model_refs(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "model" and isinstance(child, str):
                yield child
            yield from model_refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from model_refs(child)


def scan(project, roots):
    """Capture file-backed candidates and JSON edges; leave runtime binding to the director."""
    files = {}
    edges = []
    for directory in sorted({inside(project, root) for root in roots}):
        require(directory.is_dir(), f"Missing inventory root: {directory}")
        for path in sorted(directory.rglob("*")):
            if not path.is_file():
                continue
            name = path.relative_to(project).as_posix()
            if name in files:
                continue
            if path.suffix.lower() not in (".png", ".json", ".mcmeta", ".java", ".kt", ".md", ".toml", ".bbmodel", ".glsl", ".vsh", ".fsh"):
                continue
            data = inside(project, name).read_bytes()
            row = {"path": name, "sha256": digest(data), "bytes": len(data)}
            if path.suffix.lower() == ".png":
                image = load_png(data, name)
                row.update(native=list(image.size), alpha_extrema=list(image.getchannel("A").getextrema()))
            files[name] = row
            location = re.search(r"(?:^|/)assets/([^/]+)/(models|blockstates|particles)/.*\.json$", name)
            if not location:
                continue
            _, category = location.groups()
            data = read_json(path)
            candidates = []
            if category == "models":
                if isinstance(data.get("parent"), str):
                    candidates.append(("parent", data["parent"], "models", ".json"))
                candidates.extend(("texture:" + layer, value, "textures", ".png")
                                  for layer, value in data.get("textures", {}).items()
                                  if isinstance(value, str))
            elif category == "blockstates":
                for state, variants in sorted(data.get("variants", {}).items()):
                    candidates.extend((f"variant:{state}", value, "models", ".json") for value in model_refs(variants))
                for index, part in enumerate(data.get("multipart", [])):
                    candidates.extend((f"multipart:{index}", value, "models", ".json")
                                      for value in model_refs(part.get("apply")))
            else:
                candidates.extend(("particle-texture", value, "textures", ".png") for value in data.get("textures", [])
                                  if isinstance(value, str))
            for role, value, folder, suffix in candidates:
                target = resource_path(value, folder, suffix)
                if target:
                    edges.append({"from": name, "to_resource": target, "role": role})
    return {"schema_version": 1, "files": [files[name] for name in sorted(files)],
            "resource_edges": sorted(edges, key=lambda edge: tuple(edge.values())),
            "manual_bindings": ["registry and renderers", "code-driven UI, atlases and states", "rigs, UV islands and gameplay"],
            "review_status": "untriaged"}
