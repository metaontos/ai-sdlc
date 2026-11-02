"""C01-C03 regressions run only against disposable repositories and kit copies."""

import os
import shutil
import signal
import subprocess
import sys

from test_regressions import AUDIT, KIT, TemporaryRepoTest


class BoundedRepoTest(TemporaryRepoTest):
    def bounded(self, args):
        process = subprocess.Popen(args, env=self.env, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True, start_new_session=True)
        try:
            stdout, stderr = process.communicate(timeout=4)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
            self.fail("Command blocked on an input file")
        return subprocess.CompletedProcess(args, process.returncode, stdout, stderr)


class SpecialFileTests(BoundedRepoTest):
    def bootstrap_fifo(self, *args):
        os.mkfifo(self.repo / "AGENTS.md")
        result = self.bounded([str(KIT / "bootstrap.sh"), "--repo", str(self.repo), *args])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("AGENTS.md", result.stderr)
        self.assertEqual(sorted(p.name for p in self.repo.iterdir()), [".git", "AGENTS.md"])

    def test_fifo_agents_is_refused_before_apply(self):
        self.bootstrap_fifo()

    def test_fifo_agents_is_refused_in_dry_run(self):
        self.bootstrap_fifo("--dry-run")

    def audit_fifo(self, linked=False):
        docs = self.repo / "docs"
        docs.mkdir()
        if linked:
            os.mkfifo(self.repo / "channel")
            (docs / "SPEC.md").symlink_to(self.repo / "channel")
        else:
            os.mkfifo(docs / "SPEC.md")
        result = self.bounded([sys.executable, str(KIT / "template/tools/sdd_audit.py"),
                               "--repo", str(self.repo), "--json"])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("SPEC.md", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_fifo_document_returns_input_error(self):
        self.audit_fifo()

    def test_internal_file_alias_to_fifo_is_refused(self):
        self.audit_fifo(linked=True)


class FenceParsingTests(TemporaryRepoTest):
    def coverage(self, example):
        (self.repo / "SPEC.md").write_text("---\nid: SPEC-1\n---\n## R-001\n"
                                          "# Trace links\n" + example)
        documents, edges, requirements = AUDIT.collect(self.repo, [self.repo])
        return AUDIT.trace_report(documents, edges, requirements)

    relations = "fake_module implements R-001\nfake_test verifies R-001\n"

    def test_delimiter_with_text_does_not_close_example(self):
        for delimiter in ("```", "~~~"):
            with self.subTest(delimiter=delimiter):
                report = self.coverage(delimiter + "markdown\n" + delimiter + "not-a-close\n"
                                       + self.relations + delimiter + "\n")
                self.assertEqual(report["edges"], 0)
                self.assertEqual(report["trace_completeness"], 0.0)

    def test_non_markdown_line_separators_do_not_close_example(self):
        for suffix in ("\v", "\f", "\x85", "\u2028", "\u2029", "\x1c", "\x1d", "\x1e"):
            with self.subTest(suffix=repr(suffix)):
                report = self.coverage("```markdown\n```" + suffix + "\n"
                                       + self.relations + "```\n")
                self.assertEqual(report["edges"], 0)

    def test_four_space_indented_delimiter_does_not_close_example(self):
        report = self.coverage("```markdown\n    ```\n" + self.relations + "```\n")
        self.assertEqual(report["edges"], 0)

    def test_backtick_in_info_string_does_not_open_fence(self):
        report = self.coverage("```invalid`info\n" + self.relations)
        self.assertEqual(report["edges"], 2)

    def test_valid_closer_with_spaces_and_tabs_exposes_only_real_relations(self):
        report = self.coverage("```markdown\nignored\n  ``` \t\n" + self.relations)
        self.assertEqual(report["trace_completeness"], 1.0)

    def test_shorter_delimiter_remains_inside_example(self):
        report = self.coverage("````markdown\n```\n" + self.relations + "````\n")
        self.assertEqual(report["edges"], 0)


class RequiredTemplateTests(BoundedRepoTest):
    def kit_copy(self):
        kit = self.base / "kit"
        kit.mkdir()
        shutil.copy2(KIT / "bootstrap.sh", kit / "bootstrap.sh")
        shutil.copytree(KIT / "template", kit / "template")
        return kit

    def assert_incomplete_kit_is_refused(self, kit, path):
        before = self.snapshot()
        result = self.bounded([str(kit / "bootstrap.sh"), "--repo", str(self.repo)])
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(path, result.stderr)
        self.assertNotIn("Готово.", result.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.repo / ".sdlc-backup-A").exists())

    def test_missing_package_is_refused_before_writes(self):
        kit = self.kit_copy()
        shutil.rmtree(kit / "template/spec-package")
        self.assert_incomplete_kit_is_refused(kit, "spec-package")

    def test_missing_package_member_is_refused(self):
        kit = self.kit_copy()
        (kit / "template/spec-package/traceability.md").unlink()
        self.assert_incomplete_kit_is_refused(kit, "traceability.md")

    def test_missing_skill_is_refused(self):
        kit = self.kit_copy()
        (kit / "template/skill/egm-review/SKILL.md").unlink()
        self.assert_incomplete_kit_is_refused(kit, "egm-review")

    def test_missing_auditor_is_refused(self):
        kit = self.kit_copy()
        (kit / "template/tools/sdd_audit.py").unlink()
        self.assert_incomplete_kit_is_refused(kit, "sdd_audit.py")

    def test_empty_persona_directory_is_refused(self):
        kit = self.kit_copy()
        for file in (kit / "template/agents").glob("*.md"):
            file.unlink()
        self.assert_incomplete_kit_is_refused(kit, "agents")

    def test_fifo_required_source_is_refused_without_blocking(self):
        kit = self.kit_copy()
        source = kit / "template/spec-package/traceability.md"
        source.unlink()
        os.mkfifo(source)
        self.assert_incomplete_kit_is_refused(kit, "traceability.md")
