import copy
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent


def import_script(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


install = import_script("skills", ROOT / "scripts/skills.py")
evals = import_script("evals", ROOT / "evals/run.py")


class DistributionTests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/skills.py"), *map(str, args)],
                              capture_output=True, encoding="utf-8", timeout=30)

    def test_install_and_remove_preserve_other_skills(self):
        with tempfile.TemporaryDirectory(prefix="mqdk test é ") as folder:
            project = Path(folder)
            target = project / ".agents/skills"
            personal = target / "minecraft-modding"
            personal.mkdir(parents=True)
            (personal / "SKILL.md").write_text("personal copy")
            self.assertEqual(self.cli("install", "--project", project, "--dry-run").returncode, 0)
            self.assertFalse((target / install.MANIFEST).exists())
            result = self.cli("install", "--project", project)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(set(install.read_manifest(target)), set(install.NAMES))
            self.assertEqual(self.cli("update", "--project", project).returncode, 0)
            self.assertEqual(self.cli("remove", "--project", project).returncode, 0)
            self.assertEqual([p.name for p in target.iterdir()], ["minecraft-modding"])
            self.assertEqual((personal / "SKILL.md").read_text(), "personal copy")

    def test_modified_or_homonymous_skills_are_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            self.assertEqual(self.cli("install", "--project", project).returncode, 0)
            target = project / ".agents/skills"
            path = target / install.NAMES[0] / "SKILL.md"
            path.write_text("my edits")
            removed = self.cli("remove", "--project", project)
            self.assertEqual(removed.returncode, 1)
            self.assertEqual(path.read_text(), "my edits")
            self.assertIn("locally modified", removed.stderr)
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            own = project / ".agents/skills" / install.NAMES[0]
            own.mkdir(parents=True)
            (own / "SKILL.md").write_text("independent skill")
            result = self.cli("install", "--project", project)
            self.assertEqual(result.returncode, 1)
            self.assertEqual((own / "SKILL.md").read_text(), "independent skill")

    def test_user_scope_update_rolls_back_if_manifest_commit_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            sandbox = Path(folder)
            consumer = sandbox / "consumer"
            consumer.mkdir()
            user_skills = sandbox / "user/.agents/skills"
            previous = Path.cwd()
            try:
                os.chdir(consumer)
                with patch.object(install, "USER_SKILLS", user_skills), patch.object(
                    sys, "argv", ["skills.py", "install", "--user"]
                ):
                    self.assertEqual(install.main(), 0)
            finally:
                os.chdir(previous)

            managed = install.read_manifest(user_skills)
            replacement = sandbox / "candidate"
            for name, files in managed.items():
                for path in files:
                    target = replacement / name / path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes((install.SOURCE / name / path).read_bytes())
            first = next(iter(managed))
            (replacement / first / "SKILL.md").write_text("candidate", encoding="utf-8")
            with patch.object(install, "SOURCE", replacement):
                old, desired = install.build_plan(user_skills, "update")
                with patch.object(install.os, "replace", side_effect=OSError("manifest commit failed")):
                    with self.assertRaisesRegex(OSError, "manifest commit failed"):
                        install.apply(user_skills, old, desired)
            self.assertEqual(install.read_manifest(user_skills), managed)
            self.assertEqual(install.fingerprint(user_skills / first), managed[first])

    def test_every_skill_frontmatter_and_relative_resource_links(self):
        for name in install.NAMES:
            path = install.SOURCE / name / "SKILL.md"
            body = path.read_text(encoding="utf-8")
            self.assertTrue(body.startswith(f"---\nname: {name}\ndescription: "))
            self.assertNotIn("[TODO", body)
            for raw in re.findall(r"\]\(([^)]+)\)", body):
                if "://" not in raw:
                    self.assertTrue((path.parent / raw.split("#")[0]).exists(), f"{path}: {raw}")

    def test_eval_comparison_detects_regression_even_if_token_cost_improves(self):
        case = evals.CASES[0]
        expected = {criterion: True for criterion in case["criteria"]}
        record = {"model": "fixture", "environment": "fixture", "revision": "fixture", "budget": 3000,
                  "runs": [{"id": case["id"], "trial": 1, "criteria": expected, "evidence": ["sample.log"],
                            "tokens": 500, "skills": case["required"]}]}
        candidate = copy.deepcopy(record)
        criterion = case["criteria"][0]
        candidate["runs"][0]["criteria"][criterion] = False
        candidate["runs"][0]["tokens"] = 400
        result, = evals.grade(record, candidate)
        self.assertEqual(result["regressions"], [criterion])
        self.assertEqual(result["delta"], {"tokens": -100})
