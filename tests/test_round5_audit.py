"""D01-D03 regressions: CI-template guard, token validation, line endings."""

import json
import shutil

from test_regressions import KIT, TemporaryRepoTest
from test_round4_audit import BoundedRepoTest


class TokenValidationTests(BoundedRepoTest):
    def assert_refused_without_writes(self, *args):
        before = self.snapshot()
        result = self.bounded([str(KIT / "bootstrap.sh"), "--repo", str(self.repo), *args])
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.repo / ".sdlc-backup-A").exists())
        return result

    def test_project_name_with_control_characters_is_refused(self):
        result = self.assert_refused_without_writes("--project-name", "X\nY")
        self.assertIn("--project-name", result.stderr)

    def test_project_name_with_managed_marker_is_refused(self):
        self.assert_refused_without_writes(
            "--project-name", "X`\n<!-- ai-sdlc-toolkit:start -->\nY")

    def test_project_name_with_backtick_is_refused(self):
        self.assert_refused_without_writes("--project-name", "a`b")

    def test_doc_root_with_template_syntax_is_refused(self):
        result = self.assert_refused_without_writes("--doc-root", "{{HOST}}")
        self.assertIn("--doc-root", result.stderr)

    def test_doc_root_with_newline_is_refused(self):
        self.assert_refused_without_writes("--doc-root", "docs\nspec")

    def test_c0_control_characters_are_refused(self):
        for value in ("p\x01x", "p\x0bx", "p\x0cx", "p\x1bx", "p\x7fx"):
            with self.subTest(value=repr(value)):
                self.assert_refused_without_writes("--project-name", value)

    def test_plain_project_name_is_still_accepted(self):
        result = self.bounded([str(KIT / "bootstrap.sh"), "--repo", str(self.repo),
                               "--project-name", "my-project"])
        self.assertEqual(result.returncode, 0, result.stderr)


class TokenRenderTests(BoundedRepoTest):
    def test_repo_path_is_not_rendered_as_template(self):
        nested = self.base / "src{{DOC_ROOT}}nest"
        nested.mkdir()
        repo = nested / "repo"
        repo.mkdir()
        self.run_command(["git", "init", "-q", str(repo)])
        self.repo = repo
        result = self.bootstrap()
        self.assertEqual(result.returncode, 0, result.stderr)
        config = json.loads((repo / ".trae/mcp.json").read_text(encoding="utf-8"))
        arg = config["mcpServers"]["archcore"]["args"][-1]
        self.assertEqual(arg, str(repo.resolve()))
        self.assertIn("{{DOC_ROOT}}", arg)


class MissingCiTemplateTests(BoundedRepoTest):
    def kit_copy(self):
        kit = self.base / "kit"
        kit.mkdir()
        shutil.copy2(KIT / "bootstrap.sh", kit / "bootstrap.sh")
        shutil.copytree(KIT / "template", kit / "template")
        return kit

    def test_missing_ci_template_is_refused_without_traceback(self):
        kit = self.kit_copy()
        (kit / "template/ci/sdlc-gates.yml.tmpl").unlink()
        before = self.snapshot()
        result = self.bounded([str(kit / "bootstrap.sh"), "--repo", str(self.repo), "--with-ci"])
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("CI-workflow", result.stderr)
        self.assertNotIn("Готово.", result.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.repo / ".sdlc-backup-A").exists())


class LineEndingTests(TemporaryRepoTest):
    def test_existing_crlf_is_preserved_and_idempotent(self):
        (self.repo / "AGENTS.md").write_bytes(b"Header line\r\nSecond line\r\n")
        (self.repo / ".gitignore").write_bytes(b"*.log\r\n")
        self.assertEqual(self.bootstrap().returncode, 0)
        agents = (self.repo / "AGENTS.md").read_bytes()
        self.assertIn(b"Header line\r\n", agents)
        self.assertNotIn(b"Header line\n", agents)
        self.assertIn(b"\r\n", agents)
        self.assertIn(b"\r\n", (self.repo / ".gitignore").read_bytes())
        before = self.snapshot()
        self.assertEqual(self.bootstrap().returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_new_files_use_lf_only(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.assertNotIn(b"\r\n", (self.repo / "AGENTS.md").read_bytes())
        self.assertNotIn(b"\r\n", (self.repo / ".gitignore").read_bytes())


if __name__ == "__main__":
    import unittest

    unittest.main()
