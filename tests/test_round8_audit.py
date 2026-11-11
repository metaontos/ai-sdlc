"""MWG integration regressions: Baseline token, web playbook and advisory legacy scan."""

import json
import sys

from test_regressions import KIT, TemporaryRepoTest

SCAN = KIT / "template/tools/web-legacy-scan.py"


class BaselineTokenTests(TemporaryRepoTest):
    def rendered(self, *args):
        result = self.bootstrap(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        core = (self.repo / ".trae/rules/sdlc-core.md").read_text(encoding="utf-8")
        agents = (self.repo / "AGENTS.md").read_text(encoding="utf-8")
        return core, agents

    def test_default_baseline_is_rendered(self):
        core, agents = self.rendered()
        self.assertIn("`Widely available`", core)
        self.assertIn("`Widely available`", agents)
        self.assertNotIn("{{BASELINE_TARGET}}", core + agents)

    def test_explicit_baseline_is_rendered(self):
        core, agents = self.rendered("--baseline-target", "Newly available")
        self.assertIn("`Newly available`", core)
        self.assertIn("`Newly available`", agents)
        self.assertNotIn("`Widely available`", core + agents)

    def test_invalid_baseline_is_refused_clean(self):
        for value in ("{{X}}", "a`b", "line\nbreak"):
            with self.subTest(value=value):
                before = self.snapshot()
                result = self.bootstrap("--baseline-target", value)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn("--baseline-target", result.stderr)
                self.assertEqual(self.snapshot(), before)
                self.assertFalse((self.repo / ".sdlc-backup-A").exists())


class WebSurfaceTests(TemporaryRepoTest):
    def test_web_playbook_is_installed_and_rendered(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        playbook = self.repo / ".trae/ai-sdlc/playbooks/web.md"
        text = playbook.read_text(encoding="utf-8")
        self.assertIn("Widely available", text)
        self.assertNotIn("{{", text)

    def test_agents_block_binds_baseline_to_playbook(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        agents = (self.repo / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Web-профиль (Baseline)", agents)
        self.assertIn("playbooks/web.md", agents)


class LegacyScanTests(TemporaryRepoTest):
    def scan(self, *args):
        return self.run_command([sys.executable, str(SCAN), "--repo", str(self.repo), *args])

    def seed(self, relative, text):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_scan_reports_legacy_practices_and_exits_zero(self):
        self.seed("src/app.js", "var x = 1;\ndocument.write('hi');\n")
        self.seed("index.html", '<font color="red">x</font>\n')
        result = self.scan("--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertIn("legacy-var", report["summary"]["rules_matched"])
        self.assertIn("legacy-dom-write", report["summary"]["rules_matched"])
        self.assertIn("legacy-presentational", report["summary"]["rules_matched"])
        self.assertGreaterEqual(report["summary"]["findings"], 3)

    def test_skip_dirs_and_dot_dirs_are_not_scanned(self):
        self.seed("node_modules/lib.js", "document.write(1);\n")
        self.seed(".cache/x.js", "document.write(1);\n")
        self.seed("src/ok.js", "const x = 1;\n")
        report = json.loads(self.scan("--json").stdout)
        self.assertEqual(report["summary"]["findings"], 0)
        self.assertEqual(report["scanned"]["files"], 1)

    def test_non_utf8_artifact_is_inconclusive_and_scan_continues(self):
        self.seed("src/good.js", "document.write('a');\n")
        (self.repo / "src/bad.js").write_bytes(b"const s = '\xff\xfe';\n")
        report = json.loads(self.scan("--json").stdout)
        self.assertEqual(report["summary"]["findings"], 1)
        self.assertEqual(len(report["inconclusive"]), 1)
        self.assertIn("bad.js", report["inconclusive"][0])

    def test_path_outside_repo_is_refused(self):
        outside = self.base / "outside"
        outside.mkdir()
        result = self.scan("--path", str(outside))
        self.assertEqual(result.returncode, 2)
        self.assertIn("Ошибка", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_scan_is_read_only(self):
        self.seed("src/app.js", "var x = 1;\n")
        before = self.snapshot()
        self.assertEqual(self.scan().returncode, 0)
        self.assertEqual(self.snapshot(), before)
