"""Regression checks for art retrieval and the 1.21.1 resource formats exercised by the lab."""

import hashlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
import zipfile
from argparse import Namespace
from contextlib import ExitStack
from pathlib import Path

from PIL import Image

SKILLS = Path(__file__).resolve().parents[1] / ".agents/skills"
ASSET_SCRIPTS = SKILLS / "mc-asset-craft/scripts"
sys.path.insert(0, str(ASSET_SCRIPTS))

import validate_assets
import vanilla
import vanilla_review


def load_reference_tool():
    path = SKILLS / "mc-art-direction/scripts/references.py"
    spec = importlib.util.spec_from_file_location("mqdk_references", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


references = load_reference_tool()


class ArtLibraryTest(unittest.TestCase):
    def test_art_query_retrieves_other_loaders_and_technical_query_filters(self):
        rows = references.load_catalog()
        self.assertEqual(len(rows), len({row["id"] for row in rows}))
        self.assertTrue(all(row["autoria"] and row["distribuicao"]["formatos"] for row in rows))
        for guide in references.TOPICS:
            self.assertTrue((references.LIBRARY / guide).is_file())
        by_id = {row["id"]: row for row in rows}
        self.assertEqual(by_id["particular"]["grupos"], ["efeitos", "adicionais"])
        self.assertEqual(by_id["stay-true"]["distribuicao"]["formatos"], ["resourcepack"])
        args = Namespace(view="arte", limit=3, group=None, target=False, reviewed=True, include_archive=False)
        visual = references.query(rows, ["Copperative"], args)["referencias"]
        self.assertEqual([row["id"] for row in visual], ["copperative"])
        self.assertTrue(visual[0]["arte"]["fonte"].startswith("https://"))
        args.target = True
        self.assertFalse(references.query(rows, ["Copperative"], args)["referencias"])
        args.view, args.reviewed = "tecnica", False
        results = references.query(rows, ["metais", "progressao"], args)["referencias"]
        self.assertTrue(results)
        self.assertTrue(all(row["tecnica"] and row["alvo"]["situacao"] == "publicado" for row in results))

    def test_local_vanilla_and_builtin_reference_keep_paths_separate(self):
        with tempfile.TemporaryDirectory() as folder, ExitStack() as stack:
            root = Path(folder)
            jar = root / "client.jar"
            pack = io.BytesIO()
            reference_path = "assets/minecraft/textures/item/test.png"
            with zipfile.ZipFile(pack, "w") as archive:
                archive.writestr(reference_path, b"historical")
            with zipfile.ZipFile(jar, "w") as archive:
                archive.writestr("version.json", '{"id": "1.21.1"}')
                archive.writestr(reference_path, b"default")
                archive.writestr("assets/minecraft/resourcepacks/programmer_art.zip", pack.getvalue())
            args = Namespace(version="1.21.1", jar=jar, extra=[], builtin=["programmer_art"],
                             sources=None, asset_index=None, objects=None)
            assets = vanilla.inputs(args, stack)
            self.assertEqual(assets[reference_path](), b"default")
            self.assertEqual(assets[f"programmer_art/{reference_path}"](), b"historical")

    def test_common_art_requests_retrieve_the_specialty_guides(self):
        args = Namespace(view="arte", limit=3, group=None, target=False, reviewed=True, include_archive=False)
        catalog = references.load_catalog()
        for brief, guide in ((["lebre"], "organicos.md"), (["planta", "cultivo"], "organicos.md"),
                             (["gui"], "interacao.md"), (["lingote"], "materiais.md")):
            with self.subTest(brief=brief):
                match = references.query(catalog, brief, args)
                self.assertIn(guide, [Path(path).name for path in match["guias"]])
                self.assertTrue(match["referencias"])

    def test_sound_and_legacy_pack_formats(self):
        doc = {"chime": {"sounds": ["lab:chime"]},
               "echo": {"sounds": [{"name": "lab:missing", "type": "event"}]}}
        data = {"assets/lab/sounds.json": lambda: json.dumps(doc).encode(),
                "assets/lab/sounds/chime.ogg": lambda: b"not Vorbis",
                "data/lab/recipe/legacy.json": lambda: b'{"type":"minecraft:crafting_shapeless","result":{"item":"minecraft:stick"}}'}
        self.assertCountEqual([x["code"] for x in validate_assets.Validator(data, {}).validate()],
                              ["sound-format", "sound-alias", "recipe-result"])
        with tempfile.TemporaryDirectory() as folder, ExitStack() as stack:
            pack = Path(folder)
            (pack / "pack.mcmeta").write_text('{"pack":{"pack_format":48,"description":"sample"}}')
            validate_assets.check_pack(pack, "data", stack)
            with self.assertRaisesRegex(ValueError, "pack_format 34"):
                validate_assets.check_pack(pack, "resource", stack)

    def test_palette_ignores_transparent_rgb(self):
        image = Image.new("RGBA", (2, 1), (255, 255, 255, 0))
        image.putpixel((1, 0), (16, 32, 48, 255))
        self.assertEqual(vanilla.palette(image, 12)["palette"], [{"hex": "#102030", "pixels": 1}])

    def test_palette_reports_value_groups_and_partial_alpha(self):
        image = Image.new("RGBA", (5, 1))
        image.putdata([(10, 10, 10, 255), (80, 80, 80, 128), (160, 160, 160, 255),
                       (220, 220, 220, 255), (255, 255, 255, 0)])
        report = vanilla.palette(image, 12)
        self.assertEqual(report["gray_10_50_90"], [10, 160, 220])
        self.assertEqual(report["partially_transparent"], 1)
        self.assertEqual(report["visible"], 4)

    def test_layout_comparison_preserves_native_rectangular_texels(self):
        sprite = Image.new("RGBA", (64, 32))
        sprite.putpixel((14, 6), (120, 140, 160, 255))
        sheet = vanilla.layout_sheet([sprite], [{"path": "animal.png"}])
        self.assertEqual(sheet.getpixel((22, 23)), (120, 140, 160))
        self.assertEqual(sheet.getpixel((21, 23)), (133, 133, 134))

    def test_visual_review_requires_current_texture_anchors_and_runtime_views(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            manifest = root / "art.json"
            reference = "assets/minecraft/textures/item/"
            namespace = "assets/example/textures"
            texture = namespace + "/item/tool.png"
            second = namespace + "/item/other.png"
            image = root / "evidence.png"
            Image.new("RGB", (16, 16), "#ad9063").save(image)
            resources = {texture: image.read_bytes}
            digest = hashlib.sha256(image.read_bytes()).hexdigest()
            anchors = {reference + key + ".png": image.read_bytes for key in ("iron_hoe", "stone_hoe")}
            group = {"name": "hoe", "kind": "item", "textures": {texture: digest},
                     "vanilla": {path: "similar handle thickness" for path in anchors},
                     "library": {"materiais.md": "edge highlight on top side"},
                     "comparison": "evidence.png",
                     "in_game": dict.fromkeys(vanilla_review.VIEWS["item"], "evidence.png"),
                     "criteria": {key: {"decision": "pass", "observation": "verified beside iron"}
                                  for key in vanilla_review.CRITERIA}}

            def check(version="1.21.1", **options):
                manifest.write_text(json.dumps({"minecraft": version, "reviews": [group], **options}))
                return vanilla_review.review(manifest, resources, anchors, [namespace])

            self.assertFalse(check()["errors"])
            self.assertEqual(check()["direction"], "Vanilla+")
            self.assertEqual(check(direction="Woodcut")["direction"], "Woodcut")
            with self.assertRaisesRegex(ValueError, "direction must describe"):
                check(direction=" ")
            with self.assertRaisesRegex(ValueError, "Expected minecraft 1.21.1"):
                check("1.21.4")
            group["vanilla"].pop(reference + "stone_hoe.png")
            group["in_game"].pop("drop")
            group["criteria"]["light"]["decision"] = "pending"
            resources[texture] = lambda: b"replacement"
            resources[second] = image.read_bytes
            errors = "\n".join(check(direction="Woodcut")["errors"])
            for message in ("two distinct", "missing in-game PNG for drop", "light requires",
                            "changed texture", "unreviewed texture: " + second):
                self.assertIn(message, errors)

    def test_native_review_keeps_texels_and_repeats_tiles_without_gaps(self):
        mark = (224, 113, 56)
        sprite = Image.new("RGBA", (16, 16))
        sprite.putpixel((0, 0), (*mark, 255))
        report = [{"path": "mark.png"}]
        item = vanilla.review_sheet([sprite], report, "item")
        self.assertEqual(item.getpixel((25, 32)), mark)
        self.assertEqual(item.getpixel((26, 32)), (198, 198, 198))
        self.assertEqual(item.getpixel((11, 77)), mark)
        self.assertEqual(item.getpixel((12, 77)), (133, 133, 134))

        mosaic = vanilla.review_sheet([sprite], report, "tile")
        for x in (8, 24, 40):
            for y in (32, 48, 64):
                self.assertEqual(mosaic.getpixel((x, y)), mark)
        for x in (78, 110, 142):
            self.assertEqual(mosaic.getpixel((x + 1, 33)), mark)

    def test_shape_review_distinguishes_masks_with_same_area_and_bounds(self):
        anchor = Image.new("RGBA", (16, 16), (52, 86, 111, 0))
        anchor.putpixel((0, 0), (35, 74, 60, 255))
        anchor.putpixel((4, 3), (35, 74, 60, 255))
        sample = anchor.copy()
        anchor.putpixel((2, 1), (35, 74, 60, 255))
        sample.putpixel((3, 1), (214, 155, 101, 1))

        def encode(image):
            output = io.BytesIO()
            image.save(output, "PNG")
            return output.getvalue()

        readers = [("anchor.png", lambda: encode(anchor)), ("sample.png", lambda: encode(sample))]
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "shapes.png"
            reference, candidate = vanilla.compare(readers, target, "shape")
            self.assertEqual(reference["bounds"], candidate["bounds"])
            self.assertEqual(reference["visible"], candidate["visible"])
            self.assertEqual((candidate["shared"], candidate["anchor_only"], candidate["sprite_only"]), (2, 1, 1))
            with Image.open(target) as sheet:
                self.assertEqual(sheet.getpixel((176 + 2, 33)), (66, 66, 70))
                self.assertEqual(sheet.getpixel((176 + 3, 33)), (230, 230, 232))
                self.assertEqual(sheet.getpixel((252 + 2 * 4, 36)), (120, 195, 238))
                self.assertEqual(sheet.getpixel((252 + 3 * 4, 36)), (255, 190, 110))

    def test_atlas_and_external_animation_shape(self):
        resources = {
            "assets/lab/atlases/bad.json": lambda: b'{"sources":"single"}',
            "assets/lab/animations/orbit.animation.json": lambda: (
                b'{"animations":{"animation.lab.orbit":{"animation_length":-0.5,"bones":[]}}}'),
        }
        self.assertCountEqual([x["code"] for x in validate_assets.Validator(resources, {}).validate()],
                              ["format", "animation-length", "animation-bones"])


if __name__ == "__main__":
    unittest.main()

