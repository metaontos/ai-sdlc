"""Regressions B01-B05 use disposable files and the real installer/auditor."""

import json
import os
import sys

from test_regressions import AUDIT, KIT, TemporaryRepoTest


class InstallationBoundaryTests(TemporaryRepoTest):
    def assert_no_writes(self, *args):
        before = self.snapshot()
        result = self.bootstrap(*args)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.repo / ".sdlc-backup-A").exists())
        return result

    def test_hardlinked_managed_files_are_refused(self):
        outside = self.base / "outside"
        names = ("AGENTS.md", ".trae/mcp.json", ".trae/rules/sdlc-core.md", ".gitignore")
        for index, name in enumerate(names):
            with self.subTest(name=name):
                self.repo = self.base / f"case-{index}"
                self.repo.mkdir()
                self.run_command(["git", "init", "-q", str(self.repo)])
                outside.write_text("external original\n")
                target = self.repo / name
                target.parent.mkdir(parents=True, exist_ok=True)
                os.link(outside, target)
                try:
                    result = self.assert_no_writes()
                    self.assertIn("hardlink", result.stderr)
                    self.assertEqual(outside.read_text(), "external original\n")
                finally:
                    target.unlink()

    def test_hardlink_is_refused_in_dry_run(self):
        outside = self.base / "outside"
        outside.write_text("external original\n")
        os.link(outside, self.repo / "AGENTS.md")
        result = self.assert_no_writes("--dry-run")
        self.assertIn("hardlink", result.stderr)

    def invalid_markers(self, body):
        (self.repo / "AGENTS.md").write_text(body)
        result = self.assert_no_writes()
        self.assertIn("AGENTS", result.stderr)

    def test_reversed_markers_are_refused(self):
        self.invalid_markers("intro\n<!-- ai-sdlc-toolkit:end -->\nuser middle\n"
                             "<!-- ai-sdlc-toolkit:start -->\nuser tail\n")

    def test_missing_end_marker_is_refused(self):
        self.invalid_markers("intro\n<!-- ai-sdlc-toolkit:start -->\nuser tail\n")

    def test_missing_start_marker_is_refused(self):
        self.invalid_markers("intro\n<!-- ai-sdlc-toolkit:end -->\nuser tail\n")

    def test_duplicate_marker_pairs_are_refused(self):
        pair = "<!-- ai-sdlc-toolkit:start -->\nold block\n<!-- ai-sdlc-toolkit:end -->\n"
        self.invalid_markers("intro\n" + pair + "user middle\n" + pair + "user tail\n")

    def test_valid_block_preserves_user_text_and_is_idempotent(self):
        (self.repo / "AGENTS.md").write_text("user prefix\n<!-- ai-sdlc-toolkit:start -->\n"
                                          "old block\n<!-- ai-sdlc-toolkit:end -->\nuser suffix\n")
        first = self.bootstrap()
        self.assertEqual(first.returncode, 0, first.stderr)
        text = (self.repo / "AGENTS.md").read_text()
        self.assertTrue(text.startswith("user prefix\n"))
        self.assertTrue(text.rstrip().endswith("user suffix"))
        before = self.snapshot()
        self.assertEqual(self.bootstrap().returncode, 0)
        self.assertEqual(self.snapshot(), before)


class AuditTraversalTests(TemporaryRepoTest):
    def cli(self, *args):
        return self.run_command([sys.executable, str(KIT / "template/tools/sdd_audit.py"),
                                 "--repo", str(self.repo), "--json", *args])

    def assert_input_error(self, result, path):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn(path, result.stderr)

    def covered_spec(self):
        docs = self.repo / "docs"
        docs.mkdir()
        (docs / "SPEC.md").write_text("---\nid: SPEC-1\n---\n## R-001\n# Trace links\n"
                                    "module.x implements R-001\ntest_y verifies R-001\n")
        return docs

    def test_unreadable_subdirectory_does_not_report_complete_coverage(self):
        if os.geteuid() == 0:
            self.skipTest("chmod does not deny root; run this fixture as an unprivileged user")
        docs = self.covered_spec()
        blocked = docs / "blocked"
        blocked.mkdir()
        (blocked / "SPEC.md").write_text("---\nid: SPEC-2\n---\n## R-002\n")
        blocked.chmod(0)
        try:
            self.assert_input_error(self.cli(), "blocked")
        finally:
            blocked.chmod(0o700)

    def test_internal_symlink_directory_is_refused(self):
        docs = self.covered_spec()
        target = self.repo / "actual-specs"
        target.mkdir()
        (target / "SPEC.md").write_text("## R-002\n")
        (docs / "linked").symlink_to(target, target_is_directory=True)
        self.assert_input_error(self.cli(), "linked")

    def test_external_symlink_directory_is_refused(self):
        docs = self.covered_spec()
        target = self.base / "external-specs"
        target.mkdir()
        (target / "SPEC.md").write_text("## R-002\n")
        (docs / "linked").symlink_to(target, target_is_directory=True)
        self.assert_input_error(self.cli(), "linked")

    def test_symlink_directory_cycle_is_refused(self):
        docs = self.covered_spec()
        (docs / "cycle").symlink_to(docs, target_is_directory=True)
        self.assert_input_error(self.cli(), "cycle")

    def test_regular_subtrees_and_overlapping_roots_are_counted_once(self):
        docs = self.covered_spec()
        nested = docs / "nested"
        nested.mkdir()
        (nested / "SPEC.md").write_text("---\nid: SPEC-2\n---\n## R-002\n")
        result = self.cli("--docs-root", "docs", "--docs-root", "docs/nested")
        self.assertEqual(result.returncode, 0, result.stderr)
        trace = json.loads(result.stdout)["trace"]
        self.assertEqual(trace["documents"], 2)
        self.assertEqual(trace["trace_completeness"], 0.5)
        self.assertEqual(trace["orphan_requirements"], ["SPEC-2/R-002"])

    def test_application_only_history_is_not_documentation_history(self):
        (self.repo / "app.txt").write_text("application only\n")
        self.run_command(["git", "-C", str(self.repo), "add", "app.txt"])
        committed = self.run_command(["git", "-C", str(self.repo), "-c", "user.name=fixture",
                                      "-c", "user.email=fixture@local", "commit", "-qm", "app"])
        self.assertEqual(committed.returncode, 0, committed.stderr)
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["roots"], [])
        self.assertEqual(report["metrics"]["documentation_commits"], 0)

    def test_empty_roots_metric_is_zero(self):
        self.assertEqual(AUDIT.metrics_report(self.repo, [], [])["documentation_commits"], 0)


class CourseBoundaryTests(TemporaryRepoTest):
    def test_lab01_states_managed_skill_exception_in_both_acceptance_sections(self):
        for name, expected, criteria in (
            ("lab.md", "Expected result", "Completion criteria"),
            ("lab.ru.md", "Ожидаемый результат", "Критерии готовности"),
        ):
            with self.subTest(name=name):
                lab = (KIT / "docs/course/01-install" / name).read_text()
                result, readiness = lab.split(f"## {expected}", 1)[1].split(f"## {criteria}", 1)
                for section in (result, readiness):
                    self.assertIn("toolkit-managed", section)
                    self.assertIn("egm-review/SKILL.md", section)
