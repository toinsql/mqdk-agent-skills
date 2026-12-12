import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents/skills/mc-quality-assurance/scripts"
sys.path.insert(0, str(SCRIPTS))

import compat_dependencies
import local_api
import qa


def jar(path, entries):
    with ZipFile(path, "w") as archive:
        for entry, content in entries.items():
            archive.writestr(entry, content)


class CompatGuardTests(unittest.TestCase):
    def test_cache_invalidates_on_jar_replacement_and_preserves_classpath_order(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first, second, cache = (root / name for name in ("first.jar", "second.jar", "index.db"))
            jar(first, {"net/example/Thing.class": b"first"})
            jar(second, {"net/example/Thing.class": b"second"})
            with local_api.catalog([first, second], cache) as index:
                self.assertEqual(("net.example.Thing", first), index.class_exact("net.example.Thing"))
            jar(first, {"net/example/Other.class": b"new"})
            with local_api.catalog([first, second], cache) as index:
                self.assertEqual(("net.example.Thing", second), index.class_exact("net.example.Thing"))
                self.assertEqual(("net.example.Other", first), index.class_exact("net.example.Other"))

    def test_resource_preview_uses_actual_namespaced_file(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "resources.jar"
            name = "data/minecraft/recipe/stick.json"
            jar(source, {name: '{"type":"minecraft:crafting_shaped"}'})
            result = self.cli("resource", name, "--show", "--jar", str(source))
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn('"type": "minecraft:crafting_shaped"', result.stdout)
            fuzzy = self.cli("resource", "stick", "--show", "--jar", str(source))
            self.assertEqual(1, fuzzy.returncode)

    def test_mod_loader_and_bytecode_validate_multi_release_selection(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            mod = root / "fabric.jar"
            java23 = b"\xca\xfe\xba\xbe\x00\x00\x00\x43"
            java21 = b"\xca\xfe\xba\xbe\x00\x00\x00\x41"
            jar(mod, {
                "fabric.mod.json": "{}",
                "X.class": java23,
                "META-INF/MANIFEST.MF": "Manifest-Version: 1.0\nMulti-Release: true\n\n",
                "META-INF/versions/21/X.class": java21,
                "META-INF/versions/25/X.class": java23,
                "Y.class": java23,
            })
            findings = compat_dependencies.findings({}, [mod], "both", None, 10)
            self.assertEqual({"foreign-mod-metadata", "java-bytecode"}, {f["code"] for f in findings})
            self.assertIn("Y.class", next(f["message"] for f in findings if f["code"] == "java-bytecode"))

    def test_source_import_check_understands_static_and_nested_types(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "src/main/java"
            source.mkdir(parents=True)
            source.joinpath("Sample.java").write_text(
                "import static net.minecraft.Example.field;\n"
                "import net.minecraft.Example.Nested;\n"
                "import net.minecraft.Foreign;\n"
                "// import net.minecraft.Commented;\n",
                encoding="utf-8",
            )
            support = root / "fixture.jar"
            jar(support, {"net/minecraft/Example.class": b"x", "net/minecraft/Example$Nested.class": b"x"})
            issues = qa.source_risks(root, local_api.Catalog([support]))
            self.assertEqual([(3, "missing-api-import")], [(issue["line"], issue["code"]) for issue in issues])

    @unittest.skipUnless(shutil.which("javac") and shutil.which("javap"), "JDK unavailable")
    def test_exact_api_rejects_wrong_overload_and_resembles_event_buses(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            sources = {
                "net/neoforged/bus/api/Event.java":
                    "package net.neoforged.bus.api; public class Event {}",
                "net/neoforged/fml/event/IModBusEvent.java":
                    "package net.neoforged.fml.event; public interface IModBusEvent {}",
                "demo/Parent.java":
                    "package demo; public class Parent extends net.neoforged.bus.api.Event"
                    " implements net.neoforged.fml.event.IModBusEvent {}",
                "demo/ProbeEvent.java":
                    "package demo; public class ProbeEvent extends Parent {"
                    " public int sample(String a) {return 0;} public int sample(int a) {return a;} }",
            }
            for name, value in sources.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(value, encoding="utf-8")
            classes = root / "classes"
            subprocess.run([qa.jdk_tool("javac"), "--release", "21", "-d", str(classes),
                            *(str(root / name) for name in sources)], check=True, capture_output=True)
            archive = root / "fixture.jar"
            jar(archive, {path.relative_to(classes).as_posix(): path.read_bytes()
                          for path in classes.rglob("*.class")})
            common = ("--jar", str(archive), "--event", "--method", "sample", "--descriptor")
            valid = self.cli("api", "ProbeEvent", *common, "(I)I")
            self.assertEqual(0, valid.returncode, valid.stderr)
            self.assertIn("fixture.jar] mod", valid.stdout)
            self.assertIn("sample(int)", valid.stdout)
            wrong = self.cli("api", "ProbeEvent", *common, "(J)I")
            self.assertEqual(1, wrong.returncode)
            self.assertIn("no matching declared method", wrong.stderr)
            missing = self.cli("api", "Probe", "--jar", str(archive), "--exact")
            self.assertEqual(1, missing.returncode)
            constructor = self.cli("api", "ProbeEvent", "--jar", str(archive),
                                   "--method", "<init>", "--descriptor", "()V")
            self.assertEqual(0, constructor.returncode, constructor.stderr)
            not_a_method = self.cli("api", "ProbeEvent", "--jar", str(archive), "--method", "ProbeEvent")
            self.assertEqual(1, not_a_method.returncode)
            no_method = self.cli("api", "ProbeEvent", "--jar", str(archive), "--members", "doesNotExist")
            self.assertEqual(1, no_method.returncode)

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / "qa.py"), *args], encoding="utf-8",
                              capture_output=True, timeout=45)
