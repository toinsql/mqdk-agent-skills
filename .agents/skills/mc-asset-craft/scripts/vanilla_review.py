"""Check that a visual review covers the actual shipped textures and has evidence."""

import argparse
import hashlib
import json
import sys
from contextlib import ExitStack
from pathlib import Path

from PIL import Image

from validate_assets import resource_index
from vanilla import VERSION, inputs


VIEWS = {
    "item": ("inventory", "hand", "drop"),
    "block": ("near", "typical"),
    "crop": ("early", "middle", "ripe"),
    "entity": ("front", "profile", "action"),
    "gui": ("scale-1", "scale-2", "states"),
    "particle": ("effect",),
}
CRITERIA = ("form", "light", "material", "fit")


def explanation(value):
    return isinstance(value, str) and bool(value.strip())


def review(manifest, resources, anchors, cover=()):
    payload = json.loads(manifest.read_bytes())
    groups = payload.get("reviews")
    if payload.get("minecraft") != VERSION or not isinstance(groups, list) or not groups:
        raise ValueError(f"Expected minecraft {VERSION} and a nonempty reviews array")
    direction = payload.get("direction", "Vanilla+")
    if not explanation(direction):
        raise ValueError("direction must describe the requested visual style")
    errors = []
    covered = set()
    screenshots = {}

    def check_image(value):
        if not explanation(value):
            return False
        path = manifest.parent / value
        if path not in screenshots:
            try:
                with Image.open(path) as image:
                    image.verify()
                    screenshots[path] = image.format == "PNG"
            except (OSError, ValueError, SyntaxError):
                screenshots[path] = False
        return screenshots[path]

    for index, group in enumerate(groups, 1):
        name = group.get("name") or f"review {index}"
        kind = group.get("kind")
        if kind not in VIEWS:
            errors.append(f"{name}: unknown kind {kind!r}")
            continue
        paths = group.get("textures", {})
        if not isinstance(paths, dict) or not paths:
            errors.append(f"{name}: expected final PNG paths and SHA-256 digests")
            paths = {}
        for path, digest in paths.items():
            if not path.startswith("assets/") or "/textures/" not in path or not path.endswith(".png"):
                errors.append(f"{name}: invalid texture path {path}")
            elif path not in resources:
                errors.append(f"{name}: missing texture {path}")
            elif hashlib.sha256(resources[path]()).hexdigest() != digest:
                errors.append(f"{name}: changed texture {path}")
            else:
                covered.add(path)
        references = group.get("vanilla", {})
        if not isinstance(references, dict) or len(references) < 2:
            errors.append(f"{name}: provide two distinct local vanilla PNGs and their observations")
            references = {}
        for path, note in references.items():
            if not path.startswith("assets/minecraft/textures/") or path not in anchors or not path.endswith(".png"):
                errors.append(f"{name}: invalid vanilla anchor {path}")
            if not explanation(note):
                errors.append(f"{name}: missing observation for {path}")
        library = group.get("library", {})
        if not isinstance(library, dict) or not library or not all(
            explanation(key) and explanation(note) for key, note in library.items()
        ):
            errors.append(f"{name}: record a library reference and the decision it informed")
        if not check_image(group.get("comparison")):
            errors.append(f"{name}: missing PNG comparison with vanilla")
        for view in VIEWS[kind]:
            if not check_image(group.get("in_game", {}).get(view)):
                errors.append(f"{name}: missing in-game PNG for {view}")
        for criterion in CRITERIA:
            result = group.get("criteria", {}).get(criterion, {})
            if result.get("decision") != "pass" or not explanation(result.get("observation")):
                errors.append(f"{name}: {criterion} requires a passing visual observation")

    expected = set()
    for prefix in cover:
        matches = {name for name in resources if name.startswith(prefix.rstrip("/") + "/") and name.endswith(".png")}
        if not matches:
            errors.append(f"coverage prefix resolved no PNGs: {prefix}")
        expected |= matches
    errors.extend(f"unreviewed texture: {path}" for path in sorted(expected - covered))
    return {"direction": direction, "groups": len(groups), "textures": len(covered), "evidence_files": sum(screenshots.values()),
            "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--resources", type=Path, action="append", required=True)
    parser.add_argument("--jar", type=Path, help="exact vanilla client JAR if it cannot be found locally")
    parser.add_argument("--cover", action="append", default=[], metavar="RESOURCE_PREFIX")
    options = parser.parse_args()
    options.version, options.extra, options.builtin = VERSION, [], []
    options.sources = options.asset_index = options.objects = None
    try:
        with ExitStack() as stack:
            resources = resource_index(options.resources, stack)
            result = review(options.manifest, resources, inputs(options, stack), options.cover)
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    sys.exit(main())
