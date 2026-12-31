import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import struct
import tempfile
import wave

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("mix", ROOT / ".agents/skills/mc-game-feel/scripts/mix.py")
mix = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mix)
probe_spec = importlib.util.spec_from_file_location("probe", ROOT / "evals/marco-6/check.py")
probe = importlib.util.module_from_spec(probe_spec)
probe_spec.loader.exec_module(probe)


class PressMixTest(unittest.TestCase):
    def test_channels_require_correct_direction_and_attenuation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mix.wav"
            with wave.open(str(path), "wb") as out:
                out.setparams((2, 2, 100, 0, "NONE", ""))
                for pair in [(40, 1), (1, 40), (1, 10)]:
                    out.writeframes(struct.pack("<hh", *pair) * 50)
            self.assertEqual(probe.channels(path, [0, .5, 1])[-1], [1, 10])
            for times in ([.5, 0, 1], [0, 1, .5]):
                with self.assertRaises(ValueError):
                    probe.channels(path, times)

    def test_panel_at_two_scales(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            for scale in (1, 2):
                panel = Image.new("RGB", (320 * scale, 240 * scale), "white")
                for color in ("black", "#eeeeee"):
                    panel.paste(color, (80 * scale, 55 * scale, 90 * scale, 59 * scale))
                    panel.save(folder / "state-state.png")
                    if color == "black":
                        self.assertEqual(probe.contrast(folder, "state", scale), 21)
                    else:
                        with self.assertRaises(ValueError):
                            probe.contrast(folder, "state", scale)

    def test_simultaneous_voices(self):
        self.assertAlmostEqual(mix.bound([(0.4, 0.8), (0.4, 0.68)]), 0.592)
        self.assertGreaterEqual(mix.bound([(0.5, 1)] * 2), 1)
        for gain in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                mix.bound([(0.5, gain)])

    def test_post_encode_checks(self):
        stream = dict(codec_name="vorbis", channels=1, sample_rate="48000")
        for channels, sample in [(2, 0.3), (1, 0), (1, -1.01), (1, float("nan")), (1, -0.5)]:
            info = json.dumps(dict(streams=[dict(stream, channels=channels)]))
            with patch.object(mix.subprocess, "check_output", side_effect=[info, struct.pack("<f", sample)]):
                if sample == -0.5:
                    self.assertEqual(mix.peak("test.ogg"), 0.5)
                else:
                    with self.assertRaises(ValueError):
                        mix.peak("test.ogg")
