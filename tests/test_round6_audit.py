"""E01-E03 regressions: profile validation, doc-root scope, token contract."""

import re
import shutil

from test_regressions import KIT, TemporaryRepoTest
from test_round4_audit import BoundedRepoTest


class RefusalTest(BoundedRepoTest):
    def assert_refused_without_writes(self, *args):
        before = self.snapshot()
        result = self.bounded([str(KIT / "bootstrap.sh"), "--repo", str(self.repo), *args])
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.repo / ".sdlc-backup-A").exists())
        return result


class ProfileValidationTests(RefusalTest):
    def test_parent_directory_profile_is_refused(self):
        result = self.assert_refused_without_writes("--profile", "..")
        self.assertIn("профил", result.stderr)

    def test_profile_with_path_separator_is_refused(self):
        for value in ("../rules", "algoinsight/..", "a/b", "./algoinsight"):
            with self.subTest(value=value):
                self.assert_refused_without_writes("--profile", value)

    def test_profile_without_conf_is_refused(self):
        kit = self.base / "kit"
        kit.mkdir()
        shutil.copy2(KIT / "bootstrap.sh", kit / "bootstrap.sh")
        shutil.copytree(KIT / "template", kit / "template")
        bare = kit / "template/profiles/bare/rules"
        bare.mkdir(parents=True)
        (bare / "sdlc-core.md").write_text("# bare\n")
        before = self.snapshot()
        result = self.bounded([str(kit / "bootstrap.sh"), "--repo", str(self.repo),
                               "--profile", "bare"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("profile.conf", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_valid_profile_applies_base_rules_once(self):
        self.executable(self.bin / "graphify", "#!/bin/sh\nexit 0\n")
        result = self.bootstrap("--profile", "algoinsight")
        self.assertEqual(result.returncode, 0, result.stderr)
        core = (self.repo / ".trae/rules/sdlc-core.md").read_text(encoding="utf-8")
        self.assertEqual(core.count("# Project Rules (AI-SDLC)"), 1)
        self.assertIn("docs/glossary.md", core)


class DocRootValidationTests(RefusalTest):
    def test_absolute_doc_root_is_refused(self):
        result = self.assert_refused_without_writes("--doc-root", "/etc")
        self.assertIn("--doc-root", result.stderr)

    def test_parent_doc_root_is_refused(self):
        self.assert_refused_without_writes("--doc-root", "../shared")

    def test_relative_doc_root_is_accepted(self):
        result = self.bootstrap("--doc-root", "docs/spec")
        self.assertEqual(result.returncode, 0, result.stderr)
        core = (self.repo / ".trae/rules/sdlc-core.md").read_text(encoding="utf-8")
        self.assertIn("`docs/spec`", core)


class TokenContractTests(TemporaryRepoTest):
    declared = frozenset({
        "PROJECT_NAME", "REPO_PATH", "ARCHCORE_BIN", "DOC_ROOT", "BASELINE_TARGET",
        "HOST", "HOST_STATUS", "NEUTRAL_ROOT", "RULES_DIR", "SKILLS_DIR",
        "TRIAGE_SKILL", "REVIEW_SKILL", "AGENTS_FILE", "MAIN_RULE",
    })

    def test_templates_use_only_declared_tokens(self):
        # `${{ ... }}` — синтаксис GitHub Actions, его рендер kit не трогает.
        pattern = re.compile(r"(?<!\$)\{\{([A-Z_]+)\}\}")
        unknown = {}
        for path in sorted((KIT / "template").rglob("*")):
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for token in pattern.findall(text):
                if token not in self.declared:
                    unknown.setdefault(token, []).append(str(path.relative_to(KIT)))
        self.assertEqual(unknown, {})
