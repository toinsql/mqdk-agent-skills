import argparse
import io
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from zipfile import ZipFile

from jsonschema import Draft202012Validator
from websockets.sync.server import serve

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".agents/skills/mc-quality-assurance"
sys.path.insert(0, str(SKILL / "scripts"))
import production
import qa


class QaTests(unittest.TestCase):
    def test_reports_validate_against_schema(self):
        path = SKILL / "references"
        report = json.loads((path / "evidence.schema.json").read_text())
        schema = Draft202012Validator(report)
        entry = {"id": "click", "status": "pass", "evidence": [], "observed": "ok"}
        self.assertFalse(schema.is_valid({"schemaVersion": 1, "results": [entry]}))
        entry["evidence"].append("captura.png")
        schema.validate({"schemaVersion": 1, "results": [entry]})
        scenarios = Draft202012Validator(json.loads((path / "scenarios.schema.json").read_text()))
        scenarios.validate(json.loads((SKILL / "templates/cenarios.json").read_text(encoding="utf-8")))

    def test_source_risks_skip_comments_and_report_compatibility_problems(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "gradle.properties").write_text("minecraft_version=1.21.4\nneo_version=21.4.1")
            src = root / "src/main/java"
            src.mkdir(parents=True)
            (src / "Good.java").write_text('class Good { /* EntityRenderState */ String marker = "new Thread("; }')
            (src / "Wrong.java").write_text("""import net.minecraft.client.Minecraft;
@Mod("demo")
class Wrong {
    static final Object X = HOLDER.get();
    void unsafe(RegisterPayloadHandlersEvent x) {
        NeoForge.EVENT_BUS.register(this);
        RenderSystem.disableCull();
        new Thread(() -> {});
        EntityRenderState state = null;
    }
}""")
            results = qa.source_risks(root)
        self.assertEqual({"profile-version", "client-entrypoint", "version-api", "event-bus",
                          "raw-render-state", "async-state", "early-registry-read"},
                         {issue["code"] for issue in results})
        self.assertFalse(any(issue["file"].endswith("Good.java") for issue in results))

    def test_jar_reports_missing_entries_and_disallowed_nested_tools(self):
        with tempfile.TemporaryDirectory() as folder:
            outer = Path(folder) / "example.jar"
            buffer = io.BytesIO()
            with ZipFile(buffer, "w") as nested:
                nested.writestr("com/example/mctest/Example.class", b"header")
            with ZipFile(outer, "w") as archive:
                archive.writestr("META-INF/neoforge.mods.toml", "modLoader = 'javafml'")
                archive.writestr("META-INF/jarjar/testing.jar", buffer.getvalue())
                archive.writestr("dev/mqdk/fixture/Foo.class", b"header")
                archive.writestr(".cache/recipes", b"generated hash cache")
            issues = qa.jar_issues(outer, ["META-INF/neoforge.mods.toml", "not-there"], [])
        self.assertEqual(len(issues), 3)
        self.assertIn("missing entry: not-there", issues)
        self.assertTrue(any("testing.jar!" in issue and "mctest" in issue for issue in issues))
        self.assertTrue(any(".cache/recipes" in issue for issue in issues))

    def test_task_discovery_does_not_accept_options_or_subproject_alias(self):
        tasks = set(qa.LISTED_TASK.findall("build - build\nsub:runGameTestServer - run\n---\n"))
        self.assertTrue(qa.available(":sub:runGameTestServer", tasks))
        self.assertFalse(qa.available(":runGameTestServer", tasks))
        with self.assertRaises(argparse.ArgumentTypeError):
            qa.known_task("build & clean")

    def test_prod_fixture_reports_eula_as_skip_even_if_launcher_exited_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            state, _ = production.boot([sys.executable, "-c", f"print({production.EULA_GATE!r})"],
                                       root, root / "server.out", 3, True)
            self.assertEqual(state, "skip")

    def test_prod_fixture_gracefully_stops_after_ready(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fake = root / "fake-server.py"
            fake.write_text('print("Done (1.1s)! For help, type", flush=True)\n'
                            'assert input() == "stop"\n', encoding="utf-8")
            state, _ = production.boot([sys.executable, str(fake)], root, root / "server.out", 3, False)
            self.assertEqual(state, "pass")

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_mcdev_adapter_performs_mcp_discovery_and_pins_lookup(self):
        fixture = ROOT / "tests/fixtures/mcdev.mjs"
        adapter = SKILL / "scripts/adapters.mjs"
        with tempfile.TemporaryDirectory() as folder:
            evidence = Path(folder) / "result.json"
            subprocess.run(["node", str(adapter), "mcdev", "mc_get_class", '{"name":"Test"}',
                            str(evidence), shutil.which("node"), str(fixture)],
                           check=True, capture_output=True, timeout=20)
            body = json.loads(evidence.read_text(encoding="utf-8"))
            self.assertEqual({"name": "Test", "version": "1.21.1"}, json.loads(body["content"][0]["text"]))

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_mctest_adapter_reads_json_rpc_from_loopback(self):
        adapter = SKILL / "scripts/adapters.mjs"

        def status(connection):
            message = json.loads(connection.recv(timeout=5))
            connection.send(json.dumps({
                "id": message["id"], "result": {"method": message["method"], "ready": True}
            }))

        with serve(status, "127.0.0.1", 0) as server, tempfile.TemporaryDirectory() as folder:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                port = str(server.socket.getsockname()[1])
                evidence = Path(folder) / "state.json"
                subprocess.run(["node", str(adapter), "mctest", "client", port, "status", "{}", str(evidence)],
                               check=True, capture_output=True, timeout=18)
                self.assertEqual({"method": "status", "ready": True}, json.loads(evidence.read_text()))
            finally:
                server.shutdown()
                worker.join(timeout=5)
