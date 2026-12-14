"""Synthetic bit patterns exercise the importer, independent of provider output."""

import base64
import copy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents/skills/mc-art-orchestrator/scripts"
sys.path.insert(0, str(SCRIPTS))

from art_manifest import digest, read_json, write_json
from art_pack import build
from art_return import Session, correct, ingest, review, sha, start
from art_return_api import prepare, submit
from art_return_bindings import animation, gui_metadata, java_atlas
from art_return_install import apply_plan, finalize, make_plan, rollback, verify
from art_return_pixels import file_image, png_bytes
from art_sheets import scaled

DEMO = ROOT / "fixtures/art-pack"
FIRST = (163, 96, 32, 255)
SECOND = (166, 95, 45, 255)


class ImportTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.plan = read_json(DEMO / "plan.json")
        self.assets = {asset["id"]: asset for asset in self.plan["assets"]}
        for ref in self.plan["references"]:
            for name in ("path", "native", "sha256", "catalogue_id", "display_scale"):
                ref.pop(name, None)
            ref.update(origin="url", kind="link", rights={"redistribute": False, "upload": False, "basis": "Test only"})
        self.assets["I001"]["source"]["path"] = self.assets["I001"]["destination"]["path"]
        original = self.root / self.assets["I001"]["source"]["path"]
        original.parent.mkdir(parents=True)
        seed = Image.new("RGBA", (16, 16))
        ImageDraw.Draw(seed).rectangle((3, 3, 9, 9), fill=FIRST)
        seed.save(original)

    def setup_session(self, keys=("I001", "I002"), policy=None, edit=None):
        if "M001" in keys:
            model = self.assets["M001"]["destination"]["path"]
            (self.root / model).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / model, self.root / model)
        plan = copy.deepcopy(self.plan)
        plan["assets"] = [asset for asset in plan["assets"] if asset["id"] in keys]
        plan["relations"] = [row for row in plan["relations"] if {row["from"], row["to"]} <= set(keys)]
        plan["layouts"]["icons"]["canvas"] = [512, 256]
        plan["layouts"]["uv"]["canvas"] = [1024, 384]
        if edit:
            edit(plan)
        spec = self.root / "plan.json"
        write_json(spec, plan)
        configured = None
        if policy:
            configured = self.root / "policy.json"
            write_json(configured, policy)
        number = len(list(self.root.glob("packages-*")))
        package = build(spec, self.root, self.root / f"packages-{number}")
        work = self.root / f"session-{number}"
        start(package, work, configured)
        return Session(work)

    def image(self, session, batch):
        page, base, _, masks, _ = session.page_inputs(batch)
        for key, mask in masks.items():
            if not mask.getbbox():
                continue
            asset = session.assets[key]
            sprite = Image.new("RGBA", mask.size)
            draw = ImageDraw.Draw(sprite)
            if asset["action"] == "EDIT" or asset["kind"] == "uv":
                sprite.paste(FIRST, (0, 0, *sprite.size), mask)
            else:
                draw.rectangle((2, 2, sprite.width - 3, sprite.height - 3), fill=FIRST)
                draw.rectangle((3, 3, sprite.width // 2, sprite.height // 2), fill=SECOND)
            base.paste(scaled(sprite, page["scale"]), page["slots"][key]["production"][:2])
        return base

    def receive(self, session, batch, image, *, name=None, source="synthetic"):
        page = session.pages[batch]
        path = session.work / (name or page["return"])
        image.save(path)
        return ingest(session, batch, path, source)

    def review_form(self, session, batch):
        folder = session.work / f"review-{batch}"
        review(session, batch, folder)
        form = folder / "decisions.json"
        data = read_json(form)
        for key, row in data["assets"].items():
            row["decision"] = "approve-for-integration"
            row["evidence"] = [f"{key}-1x.png"]
            row["checks"] = dict.fromkeys(row["checks"], "Synthetic pattern used exclusively for automated testing.")
            row["flags"] = dict.fromkeys(row["flags"], "Synthetic non-palette sample accounted for.")
        write_json(form, data)
        return form

    def test_cli_accepts_exact_grid_and_preserves_bytes(self):
        session = self.setup_session()
        batch = "icons-001"
        path = session.work / session.pages[batch]["return"]
        self.image(session, batch).save(path)
        command = [sys.executable, str(SCRIPTS / "art_return.py"), "ingest", str(session.work), batch,
                   str(path), "--source", "synthetic"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        folder, receipt = session.latest(batch)
        self.assertEqual((folder / "raw.png").read_bytes(), path.read_bytes())
        self.assertEqual(receipt["manifest_sha256"], session.hash)
        for key in ("I001", "I002"):
            self.assertTrue(receipt["slots"][key]["grid"]["round_trip_exact"])
            self.assertEqual(file_image((folder / f"candidate/{key}.png").read_bytes())[0].size, (16, 16))

    def test_cloud_preview_consent_call_budget_and_inline_bytes(self):
        def edit(plan):
            plan["layouts"]["icons"]["canvas"] = [512, 512]

        session = self.setup_session(edit=edit)
        batch = "icons-001"
        preview, body = prepare(session, batch, None, "mqdk-example", "gemini-nano-banana-3", 2, "0.50", "1.00")
        self.assertEqual(preview["image_config"]["background"], "TRANSPARENT")
        self.assertEqual(preview["image_config"]["imageSize"], "512x512")
        self.assertEqual([entry["path"] for entry in preview["images"]], ["TARGET.png", "MASK.png"])
        self.assertFalse((session.work / "cloud").exists())
        sent = []

        def failing(url, request):
            sent.append(url)
            raise ValueError("Ambiguous simulated timeout")

        with self.assertRaisesRegex(ValueError, "Explicit consent"):
            submit(session, preview, body, "invalid", transport=failing)
        self.assertFalse(sent)
        with self.assertRaisesRegex(ValueError, "simulated timeout"):
            submit(session, preview, body, preview["consent_sha256"], transport=failing)
        with self.assertRaisesRegex(ValueError, "Previous call reserved"):
            submit(session, preview, body, preview["consent_sha256"], transport=failing)
        image = png_bytes(self.image(session, batch))
        payload = {"candidates": [{"finishReason": "STOP", "content": {"parts": [
            {"thought": True, "inlineData": {"mimeType": "image/png", "data": "ignored"}},
            {"text": "This text does not inform any crop"},
            {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(image).decode()}},
        ]}}], "responseId": "mock-request-123"}
        result = submit(session, preview, body, preview["consent_sha256"], "Simulated charge reconciled",
                        transport=lambda *_: payload)
        self.assertTrue(result["technical_pass"])
        self.assertEqual(result["raw_sha256"], digest(image))
        self.assertEqual(result["cloud_receipt"]["response_id"], "mock-request-123")
        calls = read_json(session.work / "cloud/ledger.json")["calls"]
        self.assertEqual([call["status"] for call in calls], ["needs-reconciliation", "received"])
        self.assertEqual(len(sent), 1)

    def test_rejects_wrong_size_name_and_corrupt_png_and_retains_raw(self):
        batch = "icons-001"
        session = self.setup_session()
        report = self.receive(session, batch, Image.new("RGBA", (511, 256)))
        self.assertEqual(report["png"]["size"], [511, 256])
        self.assertIn("Canvas differs", report["errors"][0])
        session = self.setup_session()
        report = self.receive(session, batch, self.image(session, batch), name="wrong-r02-RETURN.png")
        self.assertTrue(report["errors"][0].startswith("return-name"))
        session = self.setup_session()
        path = session.work / session.pages[batch]["return"]
        path.write_bytes(b"corrupt")
        report = ingest(session, batch, path, "synthetic")
        folder, _ = session.latest(batch)
        self.assertFalse(report["technical_pass"])
        self.assertEqual((folder / "raw.png").read_bytes(), b"corrupt")

    def test_rejects_offset_mixed_scale_bleed_and_background(self):
        batch = "icons-001"
        for mode in ("offset", "wrong-S", "bleed", "opaque"):
            with self.subTest(mode=mode):
                session = self.setup_session()
                image = self.image(session, batch)
                x, y, x2, y2 = session.pages[batch]["slots"]["I002"]["production"]
                crop = image.crop((x, y, x2, y2))
                if mode == "offset":
                    image.paste((0, 0, 0, 0), (x, y, x2, y2))
                    image.paste(crop, (x + 1, y))
                if mode == "wrong-S":
                    ImageDraw.Draw(image).rectangle((x + 16, y + 16, x + 18, y + 18), fill=SECOND)
                if mode == "bleed":
                    image.putpixel((x - 1, y), FIRST)
                if mode == "opaque":
                    image = image.convert("RGB")
                report = self.receive(session, batch, image)
                self.assertFalse(report["technical_pass"])
                if mode in ("offset", "wrong-S"):
                    self.assertIn("nonuniform-grid", report["slots"]["I002"]["errors"])
                if mode == "bleed":
                    self.assertIn("bleed-or-page-background", report["errors"])
                if mode == "opaque":
                    self.assertIn("no real alpha", report["errors"][0])

    def test_per_asset_alpha_and_checkerboard(self):
        for policy in ("binary", "graded", "checker"):
            with self.subTest(policy=policy):
                def edit(plan):
                    plan["assets"][0]["raster"]["alpha"] = policy if policy != "checker" else "binary"

                session = self.setup_session(("I002",), edit=edit)
                batch = "icons-001"
                page = session.pages[batch]
                image = self.image(session, batch)
                x, y = page["slots"]["I002"]["production"][:2]
                if policy == "checker":
                    checker = Image.new("RGBA", (16, 16))
                    checker.putdata([FIRST if (i // 16 + i % 16) % 2 else SECOND for i in range(256)])
                    image.paste(scaled(checker, 8), (x, y))
                else:
                    image.paste((160, 90, 31, 100), (x + 24, y + 24, x + 32, y + 32))
                report = self.receive(session, batch, image)
                self.assertEqual(report["technical_pass"], policy == "graded")
                if policy == "checker":
                    self.assertIn("opaque-checkerboard-corners", report["slots"]["I002"]["errors"])

    def test_bounded_normalization_records_each_change_and_never_repairs_alpha(self):
        policy = {"raster": {"I001": {"normalization": {"max_channel_delta": 2, "max_blocks": 1, "reason": "Test drift"}}}}
        batch = "icons-001"
        for pixel, passes in [((164, 96, 33, 255), True), ((163, 96, 32, 254), False)]:
            session = self.setup_session(policy=policy)
            page = session.pages[batch]
            image = self.image(session, batch)
            x, y = page["slots"]["I001"]["production"][:2]
            image.putpixel((x + 24, y + 24), pixel)
            report = self.receive(session, batch, image)
            self.assertEqual(report["technical_pass"], passes)
            if passes:
                grid = report["slots"]["I001"]["grid"]
                self.assertEqual(grid["physical_pixels_changed"], 1)
                self.assertEqual(grid["repaired"][0]["xy"], [3, 3])
                self.assertFalse(grid["round_trip_exact"])

    def test_manifest_geometry_masks_and_keep_are_checked(self):
        def keep(plan):
            item = plan["assets"][0]
            item.update(action="KEEP", status="approved")
            del item["raster"]["lock_source_silhouette"]

        session = self.setup_session(edit=keep)
        batch = "icons-001"
        image = self.image(session, batch)
        x, y = session.pages[batch]["slots"]["I001"]["production"][:2]
        image.putpixel((x + 24, y + 24), SECOND)
        report = self.receive(session, batch, image)
        self.assertIn("protected-slot-changed", report["slots"]["I001"]["errors"])
        path = session.package / "manifest.json"
        record = read_json(path)
        record["pages"][0]["slots"]["I999"] = record["pages"][0]["slots"].pop("I001")
        write_json(path, record)
        with self.assertRaisesRegex(ValueError, "manifest differs"):
            Session(session.work)
        settings = read_json(session.work / "session.json")
        settings["manifest_sha256"] = sha(path)
        write_json(session.work / "session.json", settings)
        with self.assertRaisesRegex(ValueError, "inconsistent production rectangles"):
            Session(session.work)
        session = self.setup_session()
        (session.package / "batches/icons-001/MASK.png").write_bytes(b"corrupt mask")
        with self.assertRaisesRegex(ValueError, "modified package file"):
            session.page_inputs(batch)

    def test_correction_intersects_mask_and_hash_protects_other_ids(self):
        settings = {"review_budget": {"critical": ["I001"]}}
        for corruption in (False, True):
            session = self.setup_session(policy=settings)
            batch = "icons-001"
            before = self.receive(session, batch, self.image(session, batch))
            defects = session.work / "defects.json"
            write_json(defects, {"I001": {"defect": "Synthetic fault in the upper cluster.", "native_rect": [2, 2, 5, 5]}})
            packet = correct(session, batch, defects)
            contract = read_json(packet / "correction.json")
            mask = file_image((packet / "REVIEW-MASK.png").read_bytes(), mask=True)
            self.assertEqual(mask.histogram()[255], 4 * 8**2)
            base = file_image((packet / "RETURN-BASE.png").read_bytes())[0]
            base.paste(SECOND, mask.getbbox())
            if corruption:
                base.putpixel((0, 0), SECOND)
            path = packet.parent / contract["return"]
            base.save(path)
            after = ingest(session, batch, path, "api-export", 1)
            self.assertEqual(after["source_chain"], ["synthetic", "api-export"])
            if corruption:
                self.assertIn("correction-changed-protected-pixels", after["errors"])
            else:
                self.assertTrue(after["technical_pass"])
                self.assertEqual(after["slots"]["I002"]["native_rgba_sha256"], before["slots"]["I002"]["native_rgba_sha256"])
                self.assertNotEqual(after["slots"]["I001"]["native_rgba_sha256"], before["slots"]["I001"]["native_rgba_sha256"])
            with self.assertRaisesRegex(ValueError, "focal revision budget"):
                correct(session, batch, defects)

    def test_uv_and_ui_cross_page_and_resource_validation(self):
        session = self.setup_session(tuple(self.assets))
        for page in session.pages.values():
            self.assertTrue(self.receive(session, page["id"], self.image(session, page["id"]))["technical_pass"])
        out = session.work / "verification.json"
        self.assertFalse(verify(session, self.root, [], [], None, out), read_json(out))
        model = self.root / self.assets["M001"]["destination"]["path"]
        data = read_json(model)
        data["elements"][0]["faces"]["north"]["rotation"] = 90
        write_json(model, data)
        out = out.with_name("bad-uv.json")
        self.assertTrue(verify(session, self.root, [], [], None, out))
        self.assertIn("UV orientation differs", read_json(out)["errors"][0])
        shutil.copyfile(ROOT / self.assets["M001"]["destination"]["path"], model)
        config = session.work / "bindings.json"
        write_json(config, {"ui": {"U002": {"hitbox": [0, 0, 1, 1]}}})
        out = out.with_name("bad-ui.json")
        self.assertTrue(verify(session, self.root, [], [], config, out))
        self.assertIn("hitbox exceeds", read_json(out)["errors"][0])

    def test_resource_plan_checks_preimage_and_restores_replaced_and_new_files(self):
        session = self.setup_session()
        batch = "icons-001"
        image = self.image(session, batch)
        x, y = session.pages[batch]["slots"]["I001"]["production"][:2]
        image.paste(SECOND, (x + 24, y + 24, x + 32, y + 32))
        self.assertTrue(self.receive(session, batch, image)["technical_pass"])
        review_path = self.review_form(session, batch)
        folder = session.work / "dry-run"
        plan_sha = make_plan(session, self.root, [], [], None, [review_path], folder)
        plan = read_json(folder / "plan.json")
        edited = self.root / self.assets["I001"]["destination"]["path"]
        created = self.root / self.assets["I002"]["destination"]["path"]
        original = edited.read_bytes()
        self.assertFalse(created.exists())
        edited.write_bytes(b"changed by consumer")
        with self.assertRaisesRegex(ValueError, "changed since plan"):
            apply_plan(session, self.root, folder, plan_sha)
        edited.write_bytes(original)
        apply_plan(session, self.root, folder, plan_sha)
        self.assertEqual(sha(edited), plan["changes"][edited.relative_to(self.root).as_posix()]["after"])
        self.assertTrue(created.exists())
        with self.assertRaisesRegex(ValueError, "Synthetic"):
            finalize(session, self.root, session.work / "no-proof.json")
        created.write_bytes(b"stale")
        with self.assertRaisesRegex(ValueError, "Rollback found changed"):
            rollback(session, self.root)
        created.write_bytes((folder / "approved-for-integration/I002.png").read_bytes())
        rollback(session, self.root)
        self.assertFalse(created.exists())
        self.assertEqual(digest(edited.read_bytes()), digest(original))

    def test_traversal_and_existing_create_are_refused(self):
        def escape(plan):
            plan["assets"][0]["destination"]["path"] = "test/../assets/mqdkdemo/textures/item/a.png"

        with self.assertRaisesRegex(ValueError, "Unsafe relative path"):
            self.setup_session(("I002",), edit=escape)
        session = self.setup_session(("I002",))
        self.receive(session, "icons-001", self.image(session, "icons-001"))
        destination = self.root / self.assets["I002"]["destination"]["path"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(b"already approved outside this package")
        out = session.work / "verification.json"
        self.assertTrue(verify(session, self.root, [], [], None, out))
        self.assertIn("no matching EDIT", read_json(out)["errors"][0])

    def test_animation_order_and_gui_metadata(self):
        image = Image.new("RGBA", (16, 32))
        asset = {"id": "V001", "vfx": {"frames": [{"rect": [0, 16, 16, 32], "ticks": 3},
                                                   {"rect": [0, 0, 16, 16], "ticks": 3}]}}
        settings = {"frame_size": [16, 16], "order": [1, 0]}
        animation(asset, image, {"animation": {"frametime": 3, "frames": [1, 0]}}, settings)
        with self.assertRaisesRegex(ValueError, "order"):
            animation(asset, image, {"animation": {"frametime": 3, "frames": [0, 1]}}, settings)
        sprite = copy.deepcopy(self.assets["U002"])
        sprite["destination"]["path"] = "assets/mqdkdemo/textures/gui/sprites/widget/copper.png"
        with self.assertRaisesRegex(ValueError, "scaling"):
            gui_metadata(sprite, None)
        gui_metadata(sprite, {"gui": {"scaling": {"type": "nine_slice", "width": 64, "height": 20, "border": 3}}})
        with self.assertRaisesRegex(ValueError, "UV endpoints"):
            java_atlas("T001", {"textures": {"case": "mqdkdemo:item/x"}, "elements": [
                {"faces": {"north": {"texture": "#case", "uv": [0, 0, 17, 8]}}}]},
                "assets/mqdkdemo/textures/item/x.png", [64, 32], {"north": [0, 0, 16, 16]}, {})


if __name__ == "__main__":
    unittest.main()
