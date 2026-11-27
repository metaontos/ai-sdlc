"""Round 9 regressions: token-marker/YAML-separator injection, CLI guards,
profile log dedup, host adapters and tool portability/accounting."""

import json
import shutil
import sys

from test_regressions import AUDIT, KIT, TemporaryRepoTest
from test_round4_audit import BoundedRepoTest

SCAN = KIT / "template/tools/web-legacy-scan.py"


class TokenMarkerInjectionTests(BoundedRepoTest):
    def assert_refused_without_writes(self, *args):
        before = self.snapshot()
        result = self.bounded([str(KIT / "bootstrap.sh"), "--repo", str(self.repo), *args])
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.repo / ".sdlc-backup-A").exists())
        return result

    def test_managed_marker_is_refused_for_baseline_and_doc_root(self):
        for flag in ("--baseline-target", "--doc-root"):
            with self.subTest(flag=flag):
                result = self.assert_refused_without_writes(
                    flag, "<!-- ai-sdlc-toolkit:end -->")
                self.assertIn(flag, result.stderr)

    def test_unicode_line_separators_are_refused(self):
        for value in ("docs\u2028spec", "docs\u2029spec", "docs\u0085spec"):
            with self.subTest(value=repr(value)):
                self.assert_refused_without_writes("--doc-root", value)


class FrontmatterSplittingTests(TemporaryRepoTest):
    def test_separator_in_value_is_not_a_line_break(self):
        text = "---\nid: SPEC-1\ndesc: a\u2028b\n---\n## R-001\nMUST work.\n"
        fm = AUDIT.parse_frontmatter(text)
        self.assertEqual(fm["desc"], "a\u2028b")
        self.assertIn("## R-001", list(AUDIT.content_lines(text)))

    def test_parse_and_content_agree_on_frontmatter_boundary(self):
        (self.repo / "SPEC.md").write_text(
            "---\nid: SPEC-1\ndesc: a\u2028b\n---\n## R-001\nMUST work.\n",
            encoding="utf-8")
        docs, _edges, requirements = AUDIT.collect(self.repo, [self.repo])
        self.assertEqual(docs[0]["id"], "SPEC-1")
        self.assertEqual(list(requirements), ["SPEC-1/R-001"])


class ProfileLogTests(TemporaryRepoTest):
    def test_profile_rule_is_logged_once(self):
        self.executable(self.bin / "graphify", "#!/bin/sh\nexit 0\n")
        first = self.bootstrap("--profile", "algoinsight", "--doc-root", "docs")
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self.bootstrap("--profile", "algoinsight", "--doc-root", "docs", "--dry-run")
        self.assertEqual(second.returncode, 0, second.stderr)
        lines = [line for line in second.stdout.splitlines() if "sdlc-core.md" in line]
        self.assertEqual(len(lines), 1, second.stdout)


class CliGuardTests(BoundedRepoTest):
    def test_missing_flag_value_is_refused_clean(self):
        result = self.bounded([str(KIT / "bootstrap.sh"), "--repo", str(self.repo), "--host"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--host", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_regex_and_option_host_names_are_refused(self):
        for value in ("..", ".", "-v", ".*", "trae codex"):
            with self.subTest(value=value):
                before = self.snapshot()
                result = self.bootstrap("--host", value)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertNotIn("Usage: grep", result.stderr)
                self.assertEqual(self.snapshot(), before)


class BaselineValueTests(BoundedRepoTest):
    def test_unknown_baseline_value_is_refused_without_writes(self):
        before = self.snapshot()
        result = self.bootstrap("--baseline-target", "banana-unknown")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("--baseline-target", result.stderr)
        self.assertEqual(self.snapshot(), before)


class MergeJsonUnionTests(BoundedRepoTest):
    def test_non_list_union_key_is_refused_without_writes(self):
        (self.repo / "opencode.json").write_text(
            '{"instructions": "custom-rules.md", "mcp": {}}', encoding="utf-8")
        before = self.snapshot()
        result = self.bootstrap("--host", "opencode")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("instructions", result.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_jsonc_is_refused_with_strict_json_message(self):
        (self.repo / "opencode.json").write_text(
            '{\n  // user comment\n  "mcp": {}\n}\n', encoding="utf-8")
        before = self.snapshot()
        result = self.bootstrap("--host", "opencode")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("JSON", result.stderr)
        self.assertEqual(self.snapshot(), before)


class ArchcoreContractTests(TemporaryRepoTest):
    def test_meta_section_supplies_id_and_lifecycle(self):
        (self.repo / "SPEC.md").write_text(
            "---\ntitle: t\nstatus: draft\n---\n"
            "# Meta\n\nid: SPEC-42\nlifecycle: review\n\n"
            "# Requirements\n\n## R-001\n\nMUST work.\n\n"
            "# Trace links\n\nmod implements R-001\ntest verifies R-001\n",
            encoding="utf-8")
        docs, _edges, requirements = AUDIT.collect(self.repo, [self.repo])
        self.assertEqual(docs[0]["id"], "SPEC-42")
        self.assertEqual(docs[0]["lifecycle"], "review")
        self.assertEqual(list(requirements), ["SPEC-42/R-001"])

    def test_depends_on_alias_and_rel_prefix_are_recognized(self):
        (self.repo / "SPEC.md").write_text(
            "---\nid: SPEC-1\n---\n"
            "# Requirements\n\n## R-001\n\nMUST.\n\n## R-004\n\nMUST.\n\n"
            "# Trace links\n\nR-004 depends_on R-001\nR-004 rel:derives-from R-001\n",
            encoding="utf-8")
        _docs, edges, _reqs = AUDIT.collect(self.repo, [self.repo])
        self.assertEqual(sorted(rel for _, rel, _, _ in edges),
                         ["depends-on", "derives-from"])


if __name__ == "__main__":
    import unittest

    unittest.main()
