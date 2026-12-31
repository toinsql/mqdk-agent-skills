import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

from fixtures.vfx import frames, review, stage


class VfxTest(unittest.TestCase):
    def test_wave_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wave.efkproj"
            with self.assertRaises(ValueError):
                stage.wave(path, 24, float("nan"))
            stage.wave(path, 48, .55)
            root = ET.parse(path)
            self.assertEqual(root.findtext("ToolVersion"), "1.70e")
            self.assertEqual([n.text for n in root.findall(".//VertexCount")], ["6", "12"])
            self.assertEqual([n.text for n in root.findall(".//Life/Center")], ["24", "48"])
            self.assertEqual(len(root.findall(".//SinglePVA/Velocity/Center")), 2)

    def test_plan_and_pixels(self):
        asset = json.loads((stage.HERE / "plan.json").read_text(encoding="utf8"))["assets"][0]
        # Synthetic alpha probes only. Never shipped as a texture.
        strip = Image.new("RGBA", (16, 64))
        for index, alpha in enumerate([100, 255, 155, 40]):
            strip.putpixel((8, index*16+8), (255, 255, 255, alpha))
        self.assertEqual(len(frames.check(asset, strip)), 4)
        strip.putpixel((0, 0), (255, 255, 255, 1))
        with self.assertRaisesRegex(ValueError, "clipped"):
            frames.check(asset, strip)
        asset["vfx"]["frames"].reverse()
        with self.assertRaisesRegex(ValueError, "pivot"):
            frames.check(asset)

    def test_scenario(self):
        steps = stage.scenario()["steps"]
        self.assertEqual(len(steps), len({s["id"] for s in steps}))
        self.assertEqual(sum("amethyst_block" in str(s) for s in steps), 4)
        with self.assertRaisesRegex(ValueError, "Photon"):
            review.audit([], {})
