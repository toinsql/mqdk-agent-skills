import copy
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/mc-art-orchestrator/scripts"))

from art_manifest import read_json, scan, validate_manifest, write_json
from art_pack import archive, build, dry_run, revision
from art_sheets import contact_sheets, plan_pages

PLAN = ROOT / "fixtures/art-pack/plan.json"


class ArtPackTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)
        self.plan = read_json(PLAN)
        self.spec = self.work / "plan.json"

    def test_duplicate_ids_and_bad_edges(self):
        self.plan["assets"].append(self.plan["assets"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate ID: I001"):
            validate_manifest(self.plan)
        self.plan["assets"].pop()
        self.plan["relations"][0]["to"] = "I999"
        with self.assertRaisesRegex(ValueError, "Invalid relation"):
            validate_manifest(self.plan)
        self.plan["relations"][0]["to"] = "I002"
        self.plan["relations"][0]["role"] = "texture"
        with self.assertRaisesRegex(ValueError, "Incompatible texture relation"):
            validate_manifest(self.plan)

    def test_preflight_conflicting_files_and_unrelated_control(self):
        assets = {asset["id"]: asset for asset in self.plan["assets"]}
        edge = next(e for e in self.plan["relations"] if e["role"] == "state")
        edge["to"] = "U001"
        with self.assertRaisesRegex(ValueError, "different control"):
            validate_manifest(self.plan)
        edge["to"] = "U002"
        assets["U005"]["destination"]["path"] = assets["U003"]["destination"]["path"].upper()
        with self.assertRaisesRegex(ValueError, "duplicate raster destination"):
            validate_manifest(self.plan)

    def test_mixed_family_with_adjacent_button_crops(self):
        assets = {asset["id"]: asset for asset in self.plan["assets"]}
        atlas = "assets/pendulum/textures/gui/fold.png"
        for i, key in enumerate(("U002", "U003", "U004", "U005")):
            button = assets[key]
            button["destination"]["path"] = atlas
            button["raster"]["native"] = [20, 12]
            button.update(action="EDIT", source={"path": atlas, "authorized_for_handoff": True,
                                                 "rect": [20*i, 0, 20*i+20, 12]})
        validate_manifest(self.plan)
        assets["U005"]["source"]["rect"] = [59, 0, 79, 12]
        with self.assertRaisesRegex(ValueError, "duplicate raster destination"):
            validate_manifest(self.plan)

    def test_density_exception_and_uv_bounds(self):
        ui = next(row for row in self.plan["assets"] if row["id"] == "U004")
        ui["raster"]["density"]["value"] = 2
        with self.assertRaisesRegex(ValueError, "GUI density differs"):
            validate_manifest(self.plan)
        ui["raster"]["density"]["exception"] = "Intentional higher density"
        validate_manifest(self.plan)
        uv = next(row for row in self.plan["assets"] if row["id"] == "T001")
        uv["uv"]["faces"][0]["rect"] = [0, 0, 65, 16]
        with self.assertRaisesRegex(ValueError, "UV face outside"):
            validate_manifest(self.plan)

    def test_grids_and_multicell(self):
        pages = {page["id"]: page for page in plan_pages(validate_manifest(self.plan))}
        self.assertEqual(len(pages), 3)
        self.assertEqual(pages["icons-001"]["slots"]["I001"]["production"], [64, 64, 192, 192])
        panel = pages["gui-001"]["slots"]["U001"]["production"]
        self.assertEqual([panel[2] - panel[0], panel[3] - panel[1]], [704, 664])
        for page in pages.values():
            for slot in page["slots"].values():
                self.assertTrue(all(coordinate % page["scale"] == 0 for coordinate in slot["production"]))
        self.plan["layouts"]["icons"]["origin"] = [1, 0]
        with self.assertRaisesRegex(ValueError, "align to scale"):
            plan_pages(self.plan)

    def test_grid_overflow_stable_ids_and_32_texels_at_scale_8(self):
        create = next(row for row in self.plan["assets"] if row["id"] == "I002")
        self.plan["assets"] = []
        self.plan["relations"] = []
        for index in range(1, 66):
            item = copy.deepcopy(create)
            item["id"] = f"I{index:03}"
            item["destination"]["path"] = f"textures/item/page_{index}.png"
            self.plan["assets"].append(item)
        pages = plan_pages(validate_manifest(self.plan))
        self.assertEqual([len(page["slots"]) for page in pages], [64, 1])
        self.assertEqual(set(pages[1]["slots"]), {"I065"})
        self.plan["assets"].reverse()
        self.assertEqual(plan_pages(self.plan), pages)
        self.plan["assets"][-1]["raster"]["native"] = [32, 32]
        rect = plan_pages(self.plan)[0]["slots"]["I001"]["production"]
        self.assertEqual([rect[2] - rect[0], rect[3] - rect[1]], [256, 256])
        self.plan["assets"][-1]["raster"]["native"] = [256, 256]
        with self.assertRaisesRegex(ValueError, "cannot fit layout"):
            plan_pages(self.plan)

    def test_inventory_uses_real_model_references(self):
        result = scan(ROOT, ["fixtures/art-pack/assets", "fixtures/neoforge-1.21.1/src/main/resources"])
        keys = {(row["role"], row["to_resource"]) for row in result["resource_edges"]}
        self.assertIn(("texture:case", "assets/mqdkdemo/textures/item/survey_gauge_uv.png"), keys)
        self.assertIn(("texture:layer0", "assets/mqdkfixture/textures/item/copper_token.png"), keys)
        token, = [row for row in result["files"] if row["path"].endswith("copper_token.png")]
        self.assertEqual(token["native"], [16, 16])
        self.assertEqual(result["review_status"], "untriaged")
        model = read_json(ROOT / self.plan["assets"][2]["destination"]["path"])
        atlas = self.plan["assets"][3]
        width, height = atlas["raster"]["native"]
        declared = {face["name"]: face["rect"] for face in atlas["uv"]["faces"]}
        for name, face in model["elements"][0]["faces"].items():
            actual = [uv * size // 16 for uv, size in zip(face["uv"], (width, height, width, height))]
            self.assertEqual(actual, declared[name])

    def test_reference_overflow_preserves_native_pixels(self):
        example = self.plan["references"][0]
        refs = [{**example, "id": f"R{index:03}", "display_scale": 1} for index in range(20)]
        pixels = Image.new("RGBA", (600, 500), "#d64533")
        images = {ref["id"]: (pixels, b"") for ref in refs}
        names, cards = contact_sheets(refs, images, self.work / "refs")
        self.assertGreater(len(names), 1)
        self.assertEqual(set(cards), set(images))
        with Image.open(self.work / "refs" / names[0]) as sheet:
            self.assertEqual(sheet.crop((28, 114, 628, 614)).getcolors(), [(300000, (214, 69, 51))])

    def prepare(self):
        for ref in self.plan["references"]:
            if ref["kind"] == "link":
                ref["origin"] = "url"
                del ref["catalogue_id"]
                continue
            ref["origin"] = "file"
            ref["path"] = ref["id"] + ".png"
            ref.pop("sha256", None)
            Image.new("RGBA", ref.get("native", (50, 50)), "#ad17de").save(self.work / ref["path"])
        original = Image.new("RGBA", (16, 16))
        original.putpixel((2, 2), (163, 96, 32, 255))
        original.save(self.work / "seed.png")
        self.plan["assets"][0]["source"]["path"] = "seed.png"
        write_json(self.spec, self.plan)

    def test_determinism_transparency_permissions_and_protected_regions(self):
        self.prepare()
        first = build(self.spec, self.work, self.work / "a")
        second = build(self.spec, self.work, self.work / "b")
        record = read_json(first / "manifest.json")
        self.assertEqual((first / "manifest.json").read_bytes(), (second / "manifest.json").read_bytes())
        self.assertEqual(sorted(p.name for p in (first / "references/originals").glob("*.png")), ["R006.png"])
        self.assertEqual(record["reference_evidence"]["R004"]["status"], "local-only")
        self.assertEqual((first / "references/originals/R006.png").read_bytes(), (self.work / "R006.png").read_bytes())
        folder = first / "batches/icons-001"
        with Image.open(folder / "TARGET.png") as target, Image.open(folder / "MASK.png") as mask:
            self.assertEqual(target.mode, "RGBA")
            self.assertEqual(target.getbbox(), (80, 80, 88, 88))
            self.assertEqual(target.getpixel((80, 80)), (163, 96, 32, 255))
            self.assertEqual(mask.getpixel((0, 0)), 0)
            self.assertEqual(mask.getpixel((64, 64)), 0)
            self.assertEqual(mask.getpixel((80, 80)), 255)
        with Image.open(first / "batches/uv-001/masks/T001.png") as mask:
            self.assertEqual(mask.getpixel((0, 0)), 255)
            self.assertEqual(mask.getpixel((63, 31)), 0)
        a, b = self.work / "a.zip", self.work / "b.zip"
        archive(first, a)
        archive(second, b)
        self.assertEqual(a.read_bytes(), b.read_bytes())
        with zipfile.ZipFile(a) as compressed:
            self.assertIsNone(compressed.testzip())
            self.assertFalse(any("/R004.png" in name for name in compressed.namelist()))

    def test_dry_run_does_not_embed_images_and_keeps_modes_distinct(self):
        self.prepare()
        package = build(self.spec, self.work, self.work / "a")
        preview = dry_run(package, "icons-001", "mqdk-example")
        self.assertEqual(preview["cost"]["authorized_calls"], 0)
        self.assertEqual([attachment["path"] for attachment in preview["attachments"]],
                         ["batches/icons-001/TARGET.png", "batches/icons-001/MASK.png",
                          "batches/icons-001/refs/REF-001.png"])
        self.assertEqual(preview["request_template"]["generationConfig"]["imageConfig"]["imageSize"], "2048x2048")
        masked = dry_run(package, "uv-001", "mqdk-example", "#364452")
        parts = masked["request_template"]["contents"][0]["parts"]
        self.assertEqual(parts[0]["imageMetadata"]["referenceType"], "BASE_IMAGE")
        self.assertEqual(parts[1]["imageMetadata"]["referenceType"], "MASK")
        self.assertNotIn("imageSize", masked["request_template"]["generationConfig"]["imageConfig"])
        self.assertTrue(all(part["inlineData"]["data"].startswith("<base64 ") for part in parts[:-1]))
        self.assertNotIn("R004.png", json.dumps(masked))
        (package / "batches/uv-001/refs/REF-001.png").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "modified package file"):
            dry_run(package, "uv-001", "mqdk-example", "#364452")

    def test_manual_guide_lists_every_upload_and_requests_transparency_in_both_languages(self):
        self.prepare()
        for language, transparency in (("pt", "fundo do PNG deve ser transparente"),
                                       ("en", "PNG background must be genuinely transparent")):
            with self.subTest(language=language):
                self.plan["prompt_language"] = language
                write_json(self.spec, self.plan)
                package = build(self.spec, self.work, self.work / language)
                guide = (package / "ENVIO-MANUAL.md").read_text(encoding="utf-8")
                chat = (package / "CHATGPT.md").read_text(encoding="utf-8")
                self.assertIn("Você faz os uploads", guide)
                self.assertIn("Você faz os uploads", chat)
                self.assertNotIn("references/originals/R004.png", guide)
                for page in read_json(package / "manifest.json")["pages"]:
                    prefix = page["path"]
                    self.assertIn(page["return"], guide)
                    for name in page["upload"]:
                        self.assertIn(f"]({prefix}/{name})", guide)
                    prompt = (package / prefix / "prompt.txt").read_text(encoding="utf-8")
                    self.assertIn(transparency, prompt)
                    self.assertIn("alpha 0", prompt)
                batch = package / "batches/icons-001"
                defects = self.work / "defects.json"
                write_json(defects, {"I001": {"defect": "Separate two values in the small upper edge."}})
                response = self.work / f"review-{language}"
                revision(package, "icons-001", batch / "TARGET.png", defects, response)
                self.assertIn(transparency, (response / "prompt.txt").read_text(encoding="utf-8"))

    def test_local_revision_keeps_original_and_intersects_mask(self):
        self.prepare()
        package = build(self.spec, self.work, self.work / "a")
        target = package / "batches/icons-001/TARGET.png"
        defects = self.work / "defects.json"
        write_json(defects, {"I001": {"defect": "The upper lip is a flat value.", "native_rect": [1, 1, 3, 3]}})
        output = self.work / "review"
        revision(package, "icons-001", target, defects, output)
        self.assertEqual(target.read_bytes(), (output / "RETURN-BASE.png").read_bytes())
        with Image.open(output / "REVIEW-MASK.png") as mask:
            self.assertEqual(mask.getbbox(), (80, 80, 88, 88))
        self.assertNotIn("\n- I002 ", (output / "prompt.txt").read_text(encoding="utf-8"))
        write_json(defects, {"I001": {"defect": "Outside silhouette.", "native_rect": [0, 0, 1, 1]}})
        with self.assertRaisesRegex(ValueError, "protected"):
            revision(package, "icons-001", target, defects, self.work / "invalid")
        self.assertFalse((self.work / "invalid").exists())

    def test_rejects_dimension_mismatch_without_publishing_partial_package(self):
        self.prepare()
        Image.new("RGBA", (15, 16), "white").save(self.work / "seed.png")
        with self.assertRaisesRegex(ValueError, "source dimensions differ"):
            build(self.spec, self.work, self.work / "a")
        self.assertFalse((self.work / "a/survey-gauge/r01").exists())

    def test_keep_source_is_visible_but_cannot_be_targeted(self):
        self.prepare()
        kept = self.plan["assets"][0]
        kept.update(status="approved", action="KEEP")
        del kept["raster"]["lock_source_silhouette"]
        write_json(self.spec, self.plan)
        package = build(self.spec, self.work, self.work / "a")
        target = package / "batches/icons-001/TARGET.png"
        with Image.open(target) as image:
            self.assertEqual(image.getbbox(), (80, 80, 88, 88))
        with Image.open(target.with_name("MASK.png")) as mask:
            self.assertEqual(mask.getpixel((80, 80)), 0)
            self.assertEqual(mask.getpixel((320, 64)), 255)
        defects = self.work / "defects.json"
        write_json(defects, {"I001": {"defect": "Try editing a protected item."}})
        with self.assertRaisesRegex(ValueError, "protected"):
            revision(package, "icons-001", target, defects, self.work / "review")


if __name__ == "__main__":
    unittest.main()
