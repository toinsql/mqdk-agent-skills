"""Validate resource and data paths and common NeoForge 1.21.1 asset formats."""

import argparse
import io
import json
import math
import re
import sys
import zipfile
from contextlib import ExitStack
from pathlib import Path

from PIL import Image

IDENTIFIER = re.compile(r"([a-z0-9_.-]+):([a-z0-9_./-]+)")
RESOURCE_PATH = re.compile(r"[a-z0-9_./-]+")
JSON_HANDLERS = {"models", "blockstates", "atlases", "particles", "lang", "geo", "animations"}
OLD_DATA_DIRS = {
    "advancements", "functions", "item_modifiers", "loot_tables",
    "predicates", "recipes", "structures",
}
BUILTIN_MODELS = {"builtin/generated", "builtin/entity", "builtin/missing"}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key}")
        result[key] = value
    return result


def parse_json(data):
    return json.loads(data, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def invalid_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def resource_index(paths, stack):
    files = {}
    for path in paths:
        if path.is_dir():
            for folder in ("assets", "data"):
                for file in sorted((path / folder).rglob("*")):
                    if file.is_file():
                        files[file.relative_to(path).as_posix()] = file.read_bytes
        elif path.is_file():
            archive = stack.enter_context(zipfile.ZipFile(path))
            for name in archive.namelist():
                if name.startswith(("assets/", "data/")) and not name.endswith("/"):
                    files[name] = lambda a=archive, n=name: a.read(n)
        else:
            raise ValueError(f"path does not exist: {path}")
    return files


class Validator:
    def __init__(self, own, external, rules=None):
        self.own = own
        self.files = {**external, **own}
        self.namespaces = {
            path.split("/")[1] for path in self.files if path.count("/") >= 2
        }
        self.json = {}
        self.png = {}
        self.issues = []
        self.rules = rules or {}
        self.unknown_refs = set()

    def issue(self, code, path, detail, level="error"):
        self.issues.append({"level": level, "code": code, "path": path, "detail": detail})

    def reference(self, path, ref, area, ext, what, *, default="minecraft", external_builtin=()):
        if not isinstance(ref, str):
            self.issue("identifier", path, f"{what} must be a string")
            return None
        key = ref if ":" in ref else f"{default}:{ref}"
        ident = IDENTIFIER.fullmatch(key)
        if not ident or any(p in ("", ".", "..") for p in key.split(":", 1)[1].split("/")):
            self.issue("identifier", path, f"invalid {what}: {ref}")
            return None
        namespace, filename = ident.groups()
        if namespace == "minecraft" and filename in external_builtin:
            return None
        target = f"assets/{namespace}/{area}/{filename}{ext}"
        if target in self.files:
            return target
        if namespace in self.namespaces:
            self.issue("missing-resource", path, target)
        else:
            self.unknown_refs.add(namespace)
        return None

    def load_json(self, path):
        if path not in self.json:
            self.json[path] = parse_json(self.files[path]())
        return self.json[path]

    def load_png(self, path):
        if path not in self.png:
            with Image.open(io.BytesIO(self.files[path]())) as image:
                if image.format != "PNG":
                    raise ValueError("file extension is .png but content is not PNG")
                image.load()
                self.png[path] = (image.size, image.convert("RGBA").getchannel("A").getextrema())
        return self.png[path]

    def validate(self):
        for path in self.rules:
            if path not in self.own:
                self.issue("policy-target", path, "texture declared in policy is absent from validated resources")
        for path in sorted(self.own):
            try:
                self.validate_file(path)
            except (OSError, ValueError, TypeError, OverflowError, Image.DecompressionBombError) as exc:
                self.issue("format", path, str(exc))
        for namespace in sorted(self.unknown_refs):
            self.issue("external-namespace", namespace, "supply the matching dependency resources with --external", "warning")
        return self.issues

    def validate_file(self, path):
        parts = path.split("/")
        sound_definition = len(parts) == 3 and parts[0] == "assets" and parts[2] == "sounds.json"
        if (not RESOURCE_PATH.fullmatch(path) or any(p in ("", ".", "..") for p in parts)
                or (len(parts) < 4 and not sound_definition) or not re.fullmatch(r"[a-z0-9_.-]+", parts[1])):
            self.issue("resource-path", path, "invalid resource location")
            return
        domain, _, category, *tail = parts
        if domain == "assets" and category == "items" and path.endswith(".json"):
            self.issue("version-path", path, "assets/<namespace>/items definitions are from a later version")
        if domain == "data" and (category in OLD_DATA_DIRS or category == "tags"
                                 and tail[0] in {"blocks", "entity_types", "fluids", "functions", "items", "game_events"}):
            self.issue("version-path", path, "Minecraft 1.21.1 uses singular vanilla data directories")
        if path.endswith(".png"):
            size, alpha = self.load_png(path)
            if alpha == (0, 0):
                self.issue("image-empty", path, "image is fully transparent")
            rule = self.rules.get(path, {})
            if "size" in rule and size != tuple(rule["size"]):
                self.issue("image-size", path, f"expected {rule['size']}, got {size}")
            if rule.get("alpha") == "opaque" and alpha != (255, 255):
                self.issue("image-alpha", path, "expected fully opaque pixels")
            if rule.get("alpha") == "cutout":
                with Image.open(io.BytesIO(self.files[path]())) as image:
                    if any(image.convert("RGBA").getchannel("A").histogram()[1:255]):
                        self.issue("image-alpha", path, "expected binary alpha")
        if domain == "assets" and category == "sounds" and path.endswith(".ogg"):
            data = self.files[path]()
            if not (len(data) > 27 and data.startswith(b"OggS")
                    and data[27 + data[26]:].startswith(b"\x01vorbis")):
                self.issue("sound-format", path, "expected Ogg Vorbis")
        if path.endswith((".json", ".mcmeta")):
            obj = self.load_json(path)
            if not isinstance(obj, dict):
                raise ValueError("expected a JSON object")
            if path.endswith(".png.mcmeta") and "animation" in obj:
                self.animation(path, obj["animation"])
            if domain == "assets" and category in JSON_HANDLERS and path.endswith(".json"):
                getattr(self, category)(path, obj)
            if sound_definition:
                self.sounds(path, parts[1], obj)
            if domain == "data" and path.endswith(".json"):
                self.data(path, category, obj)

    def animation(self, path, obj):
        png = path.removesuffix(".mcmeta")
        if png not in self.files:
            self.issue("animation-image", path, f"missing {png}")
            return
        if not isinstance(obj, dict):
            raise ValueError("animation needs an object")
        if "interpolate" in obj and type(obj["interpolate"]) is not bool:
            raise ValueError("texture animation interpolate needs a boolean")
        (w, h), _ = self.load_png(png)
        width, height = obj.get("width"), obj.get("height")
        if width is None and height is None:
            width = height = min(w, h)
        else:
            width = w if width is None else width
            height = h if height is None else height
        if any(type(n) is not int or n <= 0 for n in (width, height)) or w % width or h % height:
            raise ValueError(f"frame dimensions {width} × {height} do not divide {w} × {h}")
        frames = obj.get("frames", [])
        if not isinstance(frames, list):
            raise ValueError("frames needs an array")
        count = (w // width) * (h // height)
        for frame in [{"index": 0, "time": obj.get("frametime", 1)}, *frames]:
            index = frame.get("index") if isinstance(frame, dict) else frame
            duration = frame.get("time", 1) if isinstance(frame, dict) else 1
            if type(index) is not int or not 0 <= index < count or type(duration) is not int or duration <= 0:
                self.issue("animation-frame", path, f"invalid frame {frame!r} for {count} tiles")

    def model_chain(self, origin, obj):
        path = origin
        seen = {path}
        chain = [obj]
        while "parent" in obj:
            target = self.reference(path, obj["parent"], "models", ".json", "parent", external_builtin=BUILTIN_MODELS)
            if target is None:
                return chain, False
            if target in seen:
                self.issue("model-cycle", origin, target)
                return chain, False
            seen.add(target)
            path = target
            obj = self.load_json(target)
            if not isinstance(obj, dict):
                raise ValueError(f"expected model object in {target}")
            chain.append(obj)
        return chain, True

    def models(self, path, obj):
        chain, complete = self.model_chain(path, obj)
        textures = {}
        for parent in reversed(chain):
            aliases = parent.get("textures", {})
            if not isinstance(aliases, dict):
                raise ValueError("textures needs an object")
            textures.update(aliases)
        for alias, ref in obj.get("textures", {}).items():
            if not isinstance(ref, str):
                raise ValueError(f"texture {alias} must be a string")
            if not ref.startswith("#"):
                self.reference(path, ref, "textures", ".png", "texture")
        own_elements = obj.get("elements", [])
        if not isinstance(own_elements, list):
            raise ValueError("elements needs an array")
        used = set()
        for element in own_elements:
            if not isinstance(element, dict) or not isinstance(element.get("faces"), dict):
                raise ValueError("model element needs a faces object")
            for face in element["faces"].values():
                if not isinstance(face, dict) or not isinstance(face.get("texture"), str):
                    raise ValueError("model face needs a texture string")
                ref = face["texture"]
                if ref.startswith("#"):
                    used.add(ref[1:])
                else:
                    self.reference(path, ref, "textures", ".png", "face texture")
                if "uv" in face:
                    uv = face["uv"]
                    if not isinstance(uv, list) or len(uv) != 4 or any(not number(v) for v in uv):
                        self.issue("uv", path, "UV needs four finite coordinates")
                    elif not all(0 <= v <= 16 for v in uv):
                        self.issue("uv-range", path, f"UV outside 0..16: {uv}", "warning")
        for alias in sorted(set(obj.get("textures", {})) | used):
            visited = set()
            ref = f"#{alias}"
            while isinstance(ref, str) and ref.startswith("#"):
                key = ref[1:]
                if key in visited:
                    self.issue("texture-cycle", path, ref)
                    break
                visited.add(key)
                ref = textures.get(key)
            if complete and ref is None:
                # A reusable abstract model can receive texture parameters from its child.
                self.issue("texture-parameter", path, f"unresolved texture #{alias}", "warning")
        for override in obj.get("overrides", []):
            if not isinstance(override, dict):
                raise ValueError("model override needs an object")
            self.reference(path, override.get("model"), "models", ".json", "override")

    def blockstates(self, path, obj):
        variants, multipart = obj.get("variants"), obj.get("multipart")
        if variants is not None and not isinstance(variants, dict):
            raise ValueError("blockstate variants needs an object")
        if multipart is not None and not isinstance(multipart, list):
            raise ValueError("blockstate multipart needs an array")
        entries = list((variants or {}).values())
        for rule in multipart or []:
            if not isinstance(rule, dict):
                raise ValueError("multipart entry needs an object")
            entries.append(rule.get("apply"))
        if not entries:
            self.issue("blockstate-empty", path, "no model variants")
        for candidate in entries:
            for model in candidate if isinstance(candidate, list) else [candidate]:
                ref = model.get("model") if isinstance(model, dict) else None
                self.reference(path, ref, "models", ".json", "blockstate model")

    def atlases(self, path, obj):
        sources = obj.get("sources")
        if not isinstance(sources, list):
            raise ValueError("atlas sources needs an array")
        for source in sources:
            if not isinstance(source, dict):
                raise ValueError("atlas source needs an object")
            kind = source.get("type")
            if not isinstance(kind, str) or not kind:
                raise ValueError("atlas source needs a type")
            if kind in ("single", "minecraft:single", "unstitch", "minecraft:unstitch"):
                self.reference(path, source.get("resource"), "textures", ".png", "atlas source")
            if kind in ("paletted_permutations", "minecraft:paletted_permutations"):
                permutations = source.get("permutations", {})
                if not isinstance(permutations, dict):
                    raise ValueError("permutations needs an object")
                for ref in [source.get("palette_key"), *source.get("textures", []), *permutations.values()]:
                    self.reference(path, ref, "textures", ".png", "atlas palette")

    def particles(self, path, obj):
        refs = obj.get("textures")
        if not isinstance(refs, list):
            raise ValueError("particle textures needs an array")
        for ref in refs:
            self.reference(path, ref, "textures/particle", ".png", "particle texture")

    def lang(self, path, obj):
        for key, value in obj.items():
            if not key or not isinstance(value, str):
                self.issue("lang-entry", path, f"invalid translation for {key!r}")

    def animations(self, path, obj):
        if not path.endswith(".animation.json"):
            return
        clips = obj.get("animations")
        if not isinstance(clips, dict) or not clips:
            raise ValueError("animation file needs a named clips object")
        for name, clip in clips.items():
            if not name or not isinstance(clip, dict):
                raise ValueError("animation clip must be a named object")
            duration = clip.get("animation_length", 0)
            if not number(duration) or duration < 0:
                self.issue("animation-length", path, f"{name} needs a finite nonnegative length")
            if not isinstance(clip.get("bones", {}), dict):
                self.issue("animation-bones", path, f"{name} bones needs an object")

    def sounds(self, path, namespace, obj):
        aliases = {}
        for name, event in obj.items():
            if (not RESOURCE_PATH.fullmatch(name) or not isinstance(event, dict)
                    or not isinstance(event.get("sounds"), list)):
                self.issue("sound-event", path, f"invalid definition for {name!r}")
                continue
            aliases[name] = []
            for sound in event["sounds"]:
                if isinstance(sound, str):
                    sound = {"name": sound}
                if not isinstance(sound, dict) or sound.get("type", "file") not in ("file", "event"):
                    self.issue("sound-entry", path, f"invalid entry in {name!r}")
                    continue
                ref = sound.get("name")
                if sound.get("type") != "event":
                    self.reference(path, ref, "sounds", ".ogg", "sound file")
                    continue
                ident = IDENTIFIER.fullmatch(ref if isinstance(ref, str) and ":" in ref else f"minecraft:{ref}")
                if not isinstance(ref, str) or not ident:
                    self.issue("sound-alias", path, f"invalid event reference {ref!r}")
                    continue
                target_ns, target_name = ident.groups()
                target = f"assets/{target_ns}/sounds.json"
                if target_ns == namespace:
                    aliases[name].append(target_name)
                if target in self.files and target_name not in self.load_json(target):
                    self.issue("sound-alias", path, f"unknown sound event {ref}")
                elif target not in self.files:
                    self.unknown_refs.add(target_ns)
        reported = set()
        for event in aliases:
            pending = [(event, frozenset())]
            checked = set()
            while pending:
                current, chain = pending.pop()
                if current in chain and current not in reported:
                    self.issue("sound-cycle", path, f"event alias cycle at {current}")
                    reported.add(current)
                if current not in checked:
                    checked.add(current)
                    pending.extend((target, chain | {current}) for target in aliases.get(current, []))

    def geo(self, path, obj):
        if not path.endswith(".geo.json") or "minecraft:geometry" not in obj:
            return
        for geometry in obj["minecraft:geometry"]:
            if not isinstance(geometry, dict):
                raise ValueError("expected a geometry object")
            description = geometry.get("description", {})
            if not isinstance(description, dict):
                raise ValueError("expected a geometry description object")
            width = description.get("texture_width")
            height = description.get("texture_height")
            if any(type(axis) is not int or axis <= 0 for axis in (width, height)):
                self.issue("geometry-size", path, "geometry must declare positive texture dimensions")
                continue
            bones = {}
            for bone in geometry.get("bones", []):
                if not isinstance(bone, dict):
                    raise ValueError("expected a bone object")
                name = bone.get("name")
                if not isinstance(name, str) or not name or name in bones:
                    self.issue("bone-name", path, f"invalid or duplicate bone {name!r}")
                    continue
                bones[name] = bone.get("parent")
                for cube in bone.get("cubes", []):
                    if not isinstance(cube, dict):
                        raise ValueError("expected a cube object")
                    uv = cube.get("uv")
                    size = cube.get("size")
                    if isinstance(uv, dict):
                        for direction, face in uv.items():
                            if not isinstance(face, dict):
                                raise ValueError("expected a cube face object")
                            origin, extent = face.get("uv"), face.get("uv_size")
                            if extent is not None and not fits_texture(origin, extent, width, height):
                                self.issue("geometry-uv", path, f"{name}/{direction} outside {width} × {height}")
                    elif isinstance(size, list) and len(size) == 3 and all(number(v) and v >= 0 for v in size):
                        x, y, z = size
                        if not fits_texture(uv, (2 * (x + z), y + z), width, height):
                            self.issue("geometry-uv", path, f"{name} box UV outside {width} × {height}")
            for name, parent in bones.items():
                seen = {name}
                while isinstance(parent, str) and parent in bones and parent not in seen:
                    seen.add(parent)
                    parent = bones[parent]
                if parent is not None:
                    self.issue("bone-parent", path, f"{name} has a cycle or missing parent {parent!r}")

    def data(self, path, category, obj):
        if category == "tags" and not isinstance(obj.get("values"), list):
            self.issue("tag-values", path, "tag values needs an array")
        if category == "recipe" and not isinstance(obj.get("type"), str):
            self.issue("recipe-type", path, "recipe type needs a resource identifier")
        if category == "recipe" and obj.get("type") in ("minecraft:crafting_shaped", "minecraft:crafting_shapeless"):
            result = obj.get("result")
            if not isinstance(result, dict) or not isinstance(result.get("id"), str):
                self.issue("recipe-result", path, "Minecraft 1.21.1 crafting result needs an object with id")
        if category == "loot_table" and "pools" in obj and not isinstance(obj["pools"], list):
            self.issue("loot-pools", path, "loot pools needs an array")
        if category == "advancement" and not isinstance(obj.get("criteria"), dict):
            self.issue("advancement-criteria", path, "advancement criteria needs an object")


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def fits_texture(origin, extent, width, height):
    if not isinstance(origin, (list, tuple)) or not isinstance(extent, (list, tuple)):
        return False
    if len(origin) != 2 or len(extent) != 2 or not all(number(v) for v in (*origin, *extent)):
        return False
    return all(0 <= start <= limit and 0 <= start + delta <= limit
               for start, delta, limit in zip(origin, extent, (width, height)))


def load_rules(path):
    rules = parse_json(path.read_bytes())
    if not isinstance(rules, dict):
        raise ValueError("texture rules need an object")
    for texture, rule in rules.items():
        if not texture.startswith("assets/") or not texture.endswith(".png") or not isinstance(rule, dict):
            raise ValueError(f"invalid texture rule: {texture}")
        if rule.keys() - {"size", "alpha"} or not rule:
            raise ValueError(f"unknown or empty texture rule: {texture}")
        if "size" in rule and (not isinstance(rule["size"], list) or len(rule["size"]) != 2
                               or any(type(value) is not int or value < 1 for value in rule["size"])):
            raise ValueError(f"texture size needs two positive integers: {texture}")
        if "alpha" in rule and rule["alpha"] not in ("cutout", "opaque"):
            raise ValueError(f"texture alpha must be cutout or opaque: {texture}")
    return rules


def check_pack(root, kind, stack):
    if root.is_dir():
        data = (root / "pack.mcmeta").read_bytes()
    else:
        data = stack.enter_context(zipfile.ZipFile(root)).read("pack.mcmeta")
    obj = parse_json(data)
    pack = obj.get("pack") if isinstance(obj, dict) else None
    expected = {"resource": 34, "data": 48}[kind]
    if (not isinstance(pack, dict) or type(pack.get("pack_format")) is not int
            or pack["pack_format"] != expected or "description" not in pack
            or {"min_format", "max_format"} & pack.keys()):
        raise ValueError(f"{root}: expected Minecraft 1.21.1 {kind} pack_format {expected} and description")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", nargs="+", type=Path, help="resource roots or built JAR")
    parser.add_argument("--external", action="append", type=Path, default=[])
    parser.add_argument("--rules", type=Path, help="JSON rules for dimensions and alpha by resource path")
    parser.add_argument("--pack", choices=("resource", "data"), help="also validate standalone pack.mcmeta")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        with ExitStack() as stack:
            if args.pack:
                for root in args.roots:
                    check_pack(root, args.pack, stack)
            own = resource_index(args.roots, stack)
            if not own:
                raise ValueError("no assets/ or data/ entries in the supplied roots")
            rules = load_rules(args.rules) if args.rules else {}
            validator = Validator(own, resource_index(args.external, stack), rules)
            issues = validator.validate()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        issues = [{"level": "error", "code": "input", "path": "", "detail": str(exc)}]
    errors = sum(issue["level"] == "error" for issue in issues)
    if args.json:
        print(json.dumps({"errors": errors, "issues": issues}, ensure_ascii=False))
    else:
        for issue in issues[:30]:
            print("{level} [{code}] {path} {detail}".format(**issue))
        print(f"{errors} error(s), {len(issues)-errors} warning(s), {max(0, len(issues)-30)} omitted")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
