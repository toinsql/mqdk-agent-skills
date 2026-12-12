import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from shutil import which
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / ".agents/skills/mc-quality-assurance/scripts"
ASSETS = ROOT / ".agents/skills/mc-asset-craft/scripts"
sys.path.insert(0, str(QA))
sys.path.insert(0, str(ASSETS))

import effekseer
import external_mods


def sample_jar(path, major=65):
    with ZipFile(path, "w") as jar:
        jar.writestr("META-INF/neoforge.mods.toml", '''
modLoader = "javafml"
[[mods]]
modId = "samplemod"
version = "1.0.0"
[[dependencies.samplemod]]
modId = "minecraft"
type = "required"
versionRange = "[1.21.1]"
''')
        jar.writestr("sample/Example.class", b"\xca\xfe\xba\xbe\x00\x00" + major.to_bytes(2, "big"))
    return {"modId": "samplemod", "version": "1.0.0", "role": "runtime",
            "url": "https://cdn.modrinth.com/data/example/sample.jar",
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


class ExternalToolTests(unittest.TestCase):
    def test_effekseer_authoring_changes_geometry_and_lifetime(self):
        script = ROOT / "fixtures/neoforge-1.21.1/author_effekseer.py"
        with tempfile.TemporaryDirectory() as folder:
            for radius, frames in ((0.45, 36), (0.7, 72)):
                output = Path(folder) / f"cue-{frames}.efkproj"
                subprocess.run([sys.executable, str(script), str(output), "--radius", str(radius),
                                "--frames", str(frames)], check=True, timeout=10)
                nodes = ElementTree.parse(output).findall("./Root/Children/Node")
                self.assertEqual([int(node.findtext("CommonValues/Life/Center")) for node in nodes], [frames // 2, frames])
                self.assertAlmostEqual(float(nodes[0].findtext("DrawingValues/Ring/Outer_Fixed/Location/X")), radius)
                self.assertAlmostEqual(float(nodes[1].findtext("DrawingValues/Ring/Outer_Fixed/Location/X")), radius * 1.3)

    def test_stage_reads_pinned_local_artifact_and_refuses_tampering(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cache = root / "download"
            cache.mkdir()
            jar = cache / "sample.jar"
            record = sample_jar(jar)
            manifest = {"profiles": {"sample": ["sample"]}, "artifacts": {"sample": record}}
            with patch.object(external_mods, "PROFILE", manifest):
                external_mods.stage(root / "instance", cache, ["sample"], None)
                summary = json.loads((root / "instance/mqdk-artifacts.json").read_text())
                self.assertEqual(summary["artifacts"]["sample"]["requires"]["samplemod"][0]["versionRange"],
                                 "[1.21.1]")
                self.assertEqual(record["sha256"], external_mods.sha256(root / "instance/sample.jar"))
                with jar.open("ab") as stream:
                    stream.write(b"altered")
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    external_mods.stage(root / "bad-instance", cache, ["sample"], None)
                self.assertFalse((root / "bad-instance").exists())

    def test_java_22_artifact_rejected_even_with_matching_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            jar = Path(folder) / "sample.jar"
            artifact = sample_jar(jar, major=66)
            with self.assertRaisesRegex(ValueError, "Java bytecode"):
                external_mods.candidate(jar, artifact)

    def test_effekseer_validation_distinguishes_alien_binary(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.efkefc"
            path.write_bytes(b"SKFE\x01\x00\x00\x00")
            self.assertEqual("SKFE", effekseer.inspect(path)["format"])
            path.write_bytes(b"\x89PNG0000")
            with self.assertRaisesRegex(ValueError, "signature"):
                effekseer.inspect(path)

    @unittest.skipUnless(which("ffmpeg") and which("ffprobe"), "FFmpeg suite not on PATH")
    def test_actual_vorbis_export(self):
        with tempfile.TemporaryDirectory(prefix="mqdk-audio ") as folder:
            wav = Path(folder) / "source.wav"
            with wave.open(str(wav), "wb") as output:
                output.setnchannels(2)
                output.setsampwidth(2)
                output.setframerate(48000)
                output.writeframes(b"\x00" * 48000)
            result = subprocess.run([sys.executable, str(ASSETS / "media.py"), "sound",
                                     str(wav), str(wav.with_suffix(".ogg"))],
                                    check=True, capture_output=True, timeout=20)
            final = json.loads(result.stdout)
            self.assertEqual(final["streams"][0]["codec_name"], "vorbis")
            self.assertEqual(final["streams"][0]["channels"], 1)
