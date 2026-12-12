import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
from benchmark import copy_gate_inputs, fingerprint, measure, prepare_mdk, round_arms
from grade_benchmark import verify_pins


class BenchmarkTelemetryTest(unittest.TestCase):
    def test_comparative_round_freezes_independent_gates_and_preserves_legacy_arms(self):
        cases_path = ROOT / "evals/benchmark-cases.json"
        case = json.loads(cases_path.read_text(encoding="utf-8"))["holdout"][0]
        with tempfile.TemporaryDirectory() as folder:
            snapshot = Path(folder)
            copy_gate_inputs(cases_path, snapshot, [case])
            files = snapshot / "gates"
            source = cases_path.parent / case["gate"]["source"]
            frozen = files / case["id"] / source.name
            self.assertEqual(frozen.read_bytes(), source.read_bytes())
            before = fingerprint(files)
            frozen.write_text("replacement", encoding="utf-8")
            self.assertNotEqual(fingerprint(files), before)
            jahrome, current, candidate = [snapshot / name for name in ("jahrome", "mqdk", "candidate")]
            self.assertEqual(round_arms(jahrome, current), {"A": [], "B": [jahrome], "C": [jahrome, current]})
            self.assertEqual(round_arms(jahrome, current, candidate),
                             {"B": [jahrome], "C": [jahrome, current], "D": [jahrome, candidate]})

    def test_equivalent_datagen_exclusions_preserve_platform_pins(self):
        with tempfile.TemporaryDirectory() as folder:
            reference = Path(folder) / "reference"
            candidate = Path(folder) / "candidate"
            prepare_mdk(reference)
            prepare_mdk(candidate)
            gradle = candidate / "build.gradle"
            text = gradle.read_text(encoding="utf-8")
            text = text.replace("sourceSets.main.resources.exclude('.cache/**')\n", "")
            text += "\ntasks.named('processResources') { exclude '.cache/**' }\n"
            gradle.write_text(text, encoding="utf-8")
            self.assertEqual(verify_pins(candidate, reference)["pins"], "pass")
            gradle.write_text(text.replace("21.1.268", "21.1.269"), encoding="utf-8")
            self.assertEqual(verify_pins(candidate, reference)["changed_pins"], ["build.gradle"])

    def test_benchmark_scenes_fit_the_runner(self):
        evaluation = ROOT / "evals"
        scenes = sorted((evaluation / "pilot-1.21.1").glob("*.json"))
        scenes.extend((evaluation / "gates-1.21.1/holdout").glob("*-scene.json"))
        scenes.extend((ROOT / "fixtures/neoforge-1.21.1").glob("*-review.json"))
        for scene in scenes:
            with self.subTest(scene=scene.name):
                steps = json.loads(scene.read_text(encoding="utf-8"))["steps"]
                self.assertTrue(1 <= len(steps) <= 60)
                self.assertEqual(len(steps), len({step["id"] for step in steps}))

    def test_aborted_turn_has_no_invented_token_total(self):
        events = [
            {"type": "thread.started", "thread_id": "one"},
            {"type": "item.completed", "item": {"type": "command_execution", "command": "gradlew.bat build", "exit_code": 1}},
            {"type": "item.started", "item": {"type": "command_execution", "command": "gradlew.bat test"}},
            {"type": "turn.failed", "error": {"message": "You’ve hit your usage limit"}},
        ]
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "events.jsonl"
            log.write_text("\n".join(map(json.dumps, events)), encoding="utf-8")
            observed = measure(log)
        self.assertFalse(observed["turn_completed"])
        self.assertNotIn("usage", observed)
        self.assertEqual(observed["turn_failure"], "usage_limit")
        self.assertEqual(observed["shell_failures"], 1)
        self.assertEqual(observed["gradle_calls"], 1)
