"""F01-F03 regressions: UTF-8 refusals, deferred write log, clean YAML locus."""

import os

from test_regressions import TemporaryRepoTest


class NonUtf8RefusalTests(TemporaryRepoTest):
    def seed_invalid(self, relative):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"user \xff\xfe content\n")

    def assert_refused_clean(self, relative):
        before = self.snapshot()
        result = self.bootstrap()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn(relative, result.stderr)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.repo / ".sdlc-backup-A").exists())
        return result

    def test_non_utf8_agents_is_refused(self):
        self.seed_invalid("AGENTS.md")
        self.assert_refused_clean("AGENTS.md")

    def test_non_utf8_gitignore_is_refused(self):
        self.seed_invalid(".gitignore")
        self.assert_refused_clean(".gitignore")

    def test_non_utf8_managed_rule_is_refused(self):
        self.seed_invalid(".trae/rules/sdlc-core.md")
        self.assert_refused_clean("sdlc-core.md")

    def test_non_utf8_mcp_config_is_refused(self):
        self.seed_invalid(".trae/mcp.json")
        self.assert_refused_clean("mcp.json")


class DeferredWriteLogTests(TemporaryRepoTest):
    def test_refusal_does_not_log_premature_writes(self):
        # .gitignore обрабатывается последним: к моменту отказа план уже полон записей.
        outside = self.repo / "outside"
        outside.write_text("external original\n")
        os.link(outside, self.repo / ".gitignore")
        result = self.bootstrap()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("hardlink", result.stderr)
        self.assertNotIn("created", result.stdout)
        self.assertNotIn("updated", result.stdout)

    def test_successful_apply_logs_the_plan(self):
        result = self.bootstrap()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("created", result.stdout)

    def test_dry_run_logs_plan_without_writing(self):
        result = self.bootstrap("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[dry-run] created", result.stdout)
        self.assertFalse((self.repo / ".trae/rules/sdlc-core.md").exists())


class SpecLocusTests(TemporaryRepoTest):
    def locus(self):
        spec = self.repo / ".trae/ai-sdlc/spec-package/SPEC.tmpl.md"
        return spec.read_text(encoding="utf-8")

    def test_locus_is_plain_path_while_prose_keeps_backticks(self):
        result = self.bootstrap("--doc-root", "docs/spec")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("locus: docs/spec", self.locus())
        self.assertNotIn("locus: `", self.locus())
        core = (self.repo / ".trae/rules/sdlc-core.md").read_text(encoding="utf-8")
        self.assertIn("`docs/spec`", core)
        agents = (self.repo / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("`docs/spec`", agents)

    def test_locus_without_doc_root_has_no_backticks(self):
        result = self.bootstrap()
        self.assertEqual(result.returncode, 0, result.stderr)
        # Пустой DOC_ROOT рендерится как явная заглушка `<не задан>` (A17), а не как
        # проза «Документация проекта», которую нельзя трактовать как locus.
        self.assertIn("locus: <не задан>", self.locus())
        self.assertNotIn("locus: `", self.locus())
        self.assertNotIn("Документация проекта", self.locus())
