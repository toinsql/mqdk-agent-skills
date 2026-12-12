import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / ".agents/skills/mc-asset-craft/scripts"
sys.path.insert(0, str(ASSETS))
from validate_assets import Validator, resource_index


def encoded(obj):
    return lambda: json.dumps(obj).encode("utf-8")


def png(size=(16, 16), color=(113, 66, 122, 255)):
    handle = io.BytesIO()
    Image.new("RGBA", size, color).save(handle, format="PNG")
    return handle.getvalue()


class AssetTests(unittest.TestCase):
    def test_asset_fixture_has_no_error_with_explicit_vanilla_dependency(self):
        paths = ROOT / "fixtures/neoforge-1.21.1/src/main/resources"
        with ExitStack() as stack:
            resources = resource_index([paths], stack)
            dependencies = {"assets/minecraft/models/item/generated.json": encoded({"parent": "builtin/generated"})}
            result = Validator(resources, dependencies).validate()
        self.assertEqual([], result)

    def test_detects_wrong_version_broken_texture_uv_corrupt_png_and_bad_animation(self):
        sources = {
            "assets/demo/items/token.json": encoded({"model": {}}),
            "data/demo/recipes/token.json": encoded({}),
            "assets/demo/models/item/token.json": encoded({
                "textures": {"base": "demo:item/missing"},
                "elements": [{"faces": {"up": {"texture": "#base", "uv": [0, "oops", 8, 8]}}}]
            }),
            "assets/demo/textures/item/wrong.png": lambda: b"not a png",
            "assets/demo/textures/item/frame.png": lambda: png((16, 32)),
            "assets/demo/textures/item/frame.png.mcmeta": encoded({"animation": {"frames": [8]}}),
            "assets/demo/textures/item/invisible.png": lambda: png(color=(0, 0, 0, 0)),
            "assets/demo/lang/fr_fr.json": lambda: b'{"test":"once", "test":"twice"}',
        }
        actual = Validator(sources, {}).validate()
        codes = {item["code"] for item in actual if item["level"] == "error"}
        self.assertEqual({"version-path", "missing-resource", "uv", "format",
                          "animation-frame", "image-empty"}, codes)

    def test_model_cycle_is_detected_without_recursion(self):
        sources = {"assets/demo/models/block/a.json": encoded({"parent": "demo:block/b"}),
                   "assets/demo/models/block/b.json": encoded({"parent": "demo:block/a"})}
        self.assertEqual(["model-cycle"] * 2, [issue["code"] for issue in Validator(sources, {}).validate()])

    def test_image_policy_checks_dimensions_and_preserves_alpha(self):
        texture = "assets/demo/textures/item/token.png"
        sources = {texture: lambda: png((3, 4), (33, 44, 55, 128))}
        rules = {texture: {"size": [4, 4], "alpha": "cutout"}}
        self.assertEqual({"image-size", "image-alpha"},
                         {issue["code"] for issue in Validator(sources, {}, rules).validate()})

    def test_geometry_checks_box_uv_and_missing_parent(self):
        geometry = {"description": {"texture_width": 16, "texture_height": 16}, "bones": [
            {"name": "root", "cubes": [{"size": [4, 4, 4], "uv": [0, 0]}]},
            {"name": "arm", "parent": "absent", "cubes": [{"size": [8, 8, 8], "uv": [0, 0]}]},
        ]}
        resources = {"assets/demo/geo/mob.geo.json": encoded({"minecraft:geometry": [geometry]})}
        self.assertEqual({"bone-parent", "geometry-uv"},
                         {issue["code"] for issue in Validator(resources, {}).validate()})

    def test_cli_asset_operations_create_readable_files_in_paths_with_spaces(self):
        with tempfile.TemporaryDirectory(prefix="asset test é & ") as temporary:
            folder = Path(temporary)
            src = folder / "entrada.png"
            src.write_bytes(png((4, 6), (113, 66, 122, 128)))
            tool = [sys.executable, str(ASSETS / "asset_tool.py")]
            tinted, frame, sheet, atlas = [folder / f"{name}.png" for name in ("tint", "frame", "sheet", "atlas")]
            map_path = folder / "atlas.json"

            def run(args):
                subprocess.run(tool + list(map(str, args)), check=True, capture_output=True, timeout=20)

            run(["palette", src, "--replace", "#71427a=#123456", "--output", tinted])
            with Image.open(tinted) as image:
                self.assertEqual(image.getpixel((0, 0)), (18, 52, 86, 128))
            run(["animation", src, tinted, "--output", frame])
            with Image.open(frame) as image:
                self.assertEqual(image.size, (4, 12))
            run(["sheet", src, tinted, "--output", sheet])
            with Image.open(sheet) as image:
                self.assertGreater(image.width, 20)
            run(["atlas", src, tinted, "--output", atlas, "--map", map_path])
            regions = json.loads(map_path.read_text())["regions"]
            with Image.open(atlas) as image:
                self.assertEqual(image.getpixel((regions["tint"]["x"], 1)), (18, 52, 86, 128))
                self.assertEqual(image.getpixel((0, 0)), (0, 0, 0, 0))
            refusal = subprocess.run(tool + ["sheet", str(src), "--output", str(sheet)],
                                     capture_output=True, timeout=20)
            self.assertNotEqual(refusal.returncode, 0)
