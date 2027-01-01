"""Regressions внешнего аудита раунда 6 (0 BLOCK / 13 FIX / 8 NIT).

Покрывает находки A01 (авто-корень DOC_ROOT из manifest.json), A11 (процессные
точки привязки HOST_TRIAGE_SKILL/HOST_REVIEW_SKILL и токены) и A12 (ID клауз
нормативной спеки kit, трассировка к тестам, отсутствие висячего узла). Временные
репозитории и только stdlib.
"""

import json
import unittest

from test_regressions import AUDIT, KIT, TemporaryRepoTest, all_hosts, host_conf


class ManifestAutoRootTests(TemporaryRepoTest):
    """A01: документированная команда orphan-детекта видит нестандартный DOC_ROOT."""

    def requirements(self):
        roots = AUDIT.resolve_roots(self.repo, [])
        documents, edges, requirements = AUDIT.collect(self.repo, roots)
        return AUDIT.trace_report(documents, edges, requirements)["requirements"]

    def test_trae_specs_is_found_via_manifest_auto_root(self):
        specs = self.repo / ".trae/specs"
        specs.mkdir(parents=True)
        (specs / "SPEC.md").write_text(
            "---\nid: SPEC-9\n---\n## R-001\nMUST work.\n", encoding="utf-8")
        result = self.bootstrap("--host", "trae")
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads(
            (self.repo / ".trae/ai-sdlc/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["doc_root"], ".trae/specs")
        self.assertEqual(self.requirements(), 1)

    def test_custom_doc_root_is_found_via_manifest_auto_root(self):
        docs = self.repo / "documentation"
        docs.mkdir()
        (docs / "SPEC.md").write_text(
            "---\nid: SPEC-7\n---\n## R-001\nMUST work.\n", encoding="utf-8")
        result = self.bootstrap("--host", "generic", "--doc-root", "documentation")
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads(
            (self.repo / ".ai-sdlc/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["doc_root"], "documentation")
        self.assertEqual(self.requirements(), 1)

    def test_explicit_docs_root_overrides_manifest_auto_root(self):
        # Явный --docs-root отменяет авто-детект (обратная совместимость).
        docs = self.repo / "documentation"
        docs.mkdir()
        (docs / "SPEC.md").write_text(
            "---\nid: SPEC-7\n---\n## R-001\nMUST work.\n", encoding="utf-8")
        other = self.repo / "other"
        other.mkdir()
        (other / "SPEC.md").write_text(
            "---\nid: SPEC-8\n---\n## R-001\nMUST work.\n", encoding="utf-8")
        result = self.bootstrap("--host", "generic", "--doc-root", "documentation")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([r.name for r in AUDIT.resolve_roots(self.repo, ["other"])],
                         ["other"])


class ProcessSkillBindingTests(TemporaryRepoTest):
    """A11: triage/review — параметр адаптера; токены не остаются в правилах."""

    def test_rendered_rules_have_no_tokens_and_bind_process_skills(self):
        for host in all_hosts():
            conf = host_conf(host)
            with self.subTest(host=host):
                self.assertEqual(conf["HOST_TRIAGE_SKILL"], "none")
                self.assertEqual(conf["HOST_REVIEW_SKILL"], "none")
                result = self.bootstrap("--host", host)
                self.assertEqual(result.returncode, 0, result.stderr)
                rules = self.repo / conf["HOST_RULES_DIR"]
                core = (rules / "sdlc-core.md").read_text(encoding="utf-8")
                gates = (rules / "sdlc-gates.md").read_text(encoding="utf-8")
                for text in (core, gates):
                    self.assertNotRegex(text, r"\{\{[A-Z_]+\}\}")
                self.assertIn("(`none`", core)
                self.assertIn("(`none`", gates)

    def test_host_conf_declares_process_skill_keys(self):
        for host in all_hosts():
            with self.subTest(host=host):
                conf = host_conf(host)
                self.assertIn("HOST_TRIAGE_SKILL", conf)
                self.assertIn("HOST_REVIEW_SKILL", conf)


class KitOwnAuditTests(unittest.TestCase):
    """A12: нормативная спека kit трассируется по собственному orphan-детекту."""

    SPEC = KIT / ".archcore/web/web-modern-web-guidance-integration.spec.md"

    def report(self, spec):
        """Отчёт по одной спеке: другие спеки kit не влияют на её число требований."""
        relative = spec.relative_to(KIT).as_posix()
        roots = AUDIT.resolve_roots(KIT, [])
        documents, edges, requirements = AUDIT.collect(KIT, roots)
        return AUDIT.trace_report(
            [doc for doc in documents if doc["path"] == relative], edges,
            {req: path for req, path in requirements.items() if path == relative})

    def test_spec_clauses_are_traceable(self):
        report = self.report(self.SPEC)
        self.assertEqual(report["requirements"], 14)
        self.assertEqual(report["orphan_requirements"], [])
        self.assertEqual(report["orphan_documents"], [])
        self.assertEqual(report["trace_completeness"], 1.0)

    def test_lite_spec_clauses_are_traceable(self):
        report = self.report(KIT / ".archcore/lite/lite-mode.spec.md")
        self.assertEqual(report["requirements"], 35)
        self.assertEqual(report["orphan_requirements"], [])
        self.assertEqual(report["orphan_documents"], [])

    def test_spec_declares_expected_clause_ids(self):
        text = self.SPEC.read_text(encoding="utf-8")
        for req in ("R-001", "R-002", "R-003", "R-004", "R-005", "R-006", "R-007",
                    "R-008", "R-009", "R-010"):
            self.assertIn(f"## {req}\n", text)
        for quality in ("Q-001", "Q-002", "Q-003", "Q-004"):
            self.assertIn(f"- {quality}:", text)

    def test_no_dangling_adr_node_in_trace(self):
        # Решения kit живут в DECISIONS.md вне .archcore/ — узлом файлового графа
        # быть не могут (A12).
        self.assertNotIn("ADR-D-k31 refines", self.SPEC.read_text(encoding="utf-8"))
        self.assertIn("@DECISIONS.md", self.SPEC.read_text(encoding="utf-8"))


class WebGuidanceClauseTests(TemporaryRepoTest):
    """A12: клаузы MWG-спеки, проверяемые установленным контуром (source/optional)."""

    def installed_web(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        neutral = host_conf("trae")["HOST_NEUTRAL_ROOT"]
        playbook = (self.repo / neutral / "playbooks/web.md").read_text(encoding="utf-8")
        rules = self.repo / host_conf("trae")["HOST_RULES_DIR"]
        return playbook, rules

    def test_r002_canonical_source_is_published(self):
        playbook, _ = self.installed_web()
        self.assertIn("https://developer.chrome.com/docs/modern-web-guidance", playbook)

    def test_q001_mwg_catalog_is_not_vendored(self):
        playbook, _ = self.installed_web()
        self.assertIn("duplicate the MWG catalog", playbook)

    def test_r008_source_error_is_documented(self):
        playbook, _ = self.installed_web()
        self.assertIn("the source is unavailable", playbook)

    def test_q004_single_baseline_invariant_is_documented(self):
        playbook, _ = self.installed_web()
        self.assertIn("exactly one allowed Baseline", playbook)

    def test_r007_platform_rule_is_optional(self):
        # R-007: правило web-платформы опционально — базовый контур его не добавляет.
        _, rules = self.installed_web()
        self.assertEqual({p.name for p in rules.iterdir()},
                         {"sdlc-core.md", "sdlc-gates.md"})


if __name__ == "__main__":
    import unittest
    unittest.main()
