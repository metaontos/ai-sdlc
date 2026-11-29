"""Regressions round 17: single-call сборка контекста (context-pack.py, P7).

Инструмент read-only; источники живут во временной фикстуре. Проверяются контракт
ADR-012: фиксированный порядок плоскостей, маркеры, строка фиксации `context:`,
лимит размера и «отказ целиком, без частичного вывода».
"""

import json
import sys

from test_regressions import KIT, TemporaryRepoTest

CONTEXT = KIT / "template/tools/context-pack.py"
BEGIN = "<!-- ai-sdlc-context:begin -->"
END = "<!-- ai-sdlc-context:end -->"


class ContextTestBase(TemporaryRepoTest):
    def context(self, *args):
        return self.run_command([sys.executable, str(CONTEXT),
                                 "--repo", str(self.repo), *args])

    def write(self, relative, text):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def report(self, *args):
        result = self.context("--json", *args)
        return result, json.loads(result.stdout)

    def seed(self):
        """По одному источнику на плоскость; возвращает готовые аргументы CLI."""
        self.write("knowledge/spec.md", "# SPEC\nТребование R-001.\n")
        self.write("execution/src/api.py", "def handler():\n    return 1\n")
        self.write("verification/tests/test_api.py", "def test_handler():\n    assert True\n")
        return ("--knowledge", "knowledge/spec.md",
                "--execution", "execution/src/api.py",
                "--verification", "verification/tests/test_api.py")


class ContextAssemblyTests(ContextTestBase):
    def test_scope_standard_assembles_with_markers(self):
        result = self.context("--scope", "standard", *self.seed())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith(BEGIN), result.stdout)
        self.assertIn(END, result.stdout)
        self.assertIn("source plane=knowledge path=knowledge/spec.md", result.stdout)
        self.assertIn("source plane=execution path=execution/src/api.py", result.stdout)
        self.assertIn("source plane=verification path=verification/tests/test_api.py",
                      result.stdout)

    def test_source_content_is_included(self):
        result = self.context("--scope", "standard", *self.seed())
        self.assertIn("Требование R-001.", result.stdout)

    def test_fixation_line_is_canonical(self):
        result = self.context("--scope", "standard", *self.seed())
        self.assertIn(
            "context: scope=standard, sources=[knowledge/spec.md, execution/src/api.py, "
            "verification/tests/test_api.py], graph=off", result.stdout)

    def test_json_envelope(self):
        _, data = self.report("--scope", "standard", *self.seed())
        self.assertEqual(data["schema"], "ai-sdlc.context-pack.v1")
        self.assertEqual(data["scope"], "standard")
        self.assertEqual(data["graph"], "off")
        self.assertEqual(data["summary"]["sources"], 3)
        self.assertEqual(data["summary"]["planes"],
                         ["knowledge", "execution", "verification"])
        self.assertEqual([item["path"] for item in data["sources"]],
                         ["knowledge/spec.md", "execution/src/api.py",
                          "verification/tests/test_api.py"])
        self.assertTrue(data["text"].startswith(BEGIN))

    def test_section_order_is_fixed_regardless_of_flag_order(self):
        args = self.seed()
        # Флаги переданы в обратном порядке — секции всё равно идут по PLANES.
        shuffled = ("--verification", "verification/tests/test_api.py",
                    "--execution", "execution/src/api.py",
                    "--knowledge", "knowledge/spec.md")
        self.assertEqual(sorted(args), sorted(shuffled))  # те же источники
        result = self.context("--scope", "standard", *shuffled)
        knowledge = result.stdout.index("## knowledge")
        execution = result.stdout.index("## execution")
        verification = result.stdout.index("## verification")
        self.assertLess(knowledge, execution)
        self.assertLess(execution, verification)

    def test_within_plane_sorted_by_path(self):
        self.write("README.md", "# repo\n")
        self.write("execution/b.py", "b\n")
        self.write("execution/a.py", "a\n")
        result = self.context("--scope", "onboard",
                              "--knowledge", "README.md",
                              "--execution", "execution/b.py",
                              "--execution", "execution/a.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertLess(result.stdout.index("execution/a.py"),
                        result.stdout.index("execution/b.py"))

    def test_graph_flag_sets_fixation(self):
        result = self.context("--scope", "standard", "--graph", *self.seed())
        self.assertIn("graph=on", result.stdout)

    def test_trivial_scope_needs_execution_and_verification(self):
        self.write("src/main.py", "print(1)\n")
        self.write("verify/lint.txt", "ok\n")
        result = self.context("--scope", "trivial",
                              "--execution", "src/main.py",
                              "--verification", "verify/lint.txt")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("## knowledge", result.stdout)

    def test_onboard_excludes_verification(self):
        self.write("README.md", "# repo\n")
        self.write("src/entry.py", "pass\n")
        result = self.context("--scope", "onboard",
                              "--knowledge", "README.md",
                              "--execution", "src/entry.py",
                              "--verification", "src/entry.py")
        self.assertEqual(result.returncode, 2)
        self.assertIn("PLANE_NOT_IN_SCOPE", result.stderr)


class ContextRefusalTests(ContextTestBase):
    def test_unknown_scope(self):
        result = self.context("--scope", "bogus", *self.seed())
        self.assertEqual(result.returncode, 2)
        self.assertIn("UNKNOWN_SCOPE", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_plane_not_in_scope(self):
        self.write("spec.md", "# SPEC\n")
        self.write("src/main.py", "pass\n")
        self.write("verify/lint.txt", "ok\n")
        result = self.context("--scope", "trivial",
                              "--knowledge", "spec.md",
                              "--execution", "src/main.py",
                              "--verification", "verify/lint.txt")
        self.assertEqual(result.returncode, 2)
        self.assertIn("PLANE_NOT_IN_SCOPE", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_incomplete_scope(self):
        self.write("execution/src/api.py", "pass\n")
        result = self.context("--scope", "standard",
                              "--execution", "execution/src/api.py")
        self.assertEqual(result.returncode, 4)
        self.assertIn("CONTEXT_INCOMPLETE", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_empty_scope_is_incomplete(self):
        result = self.context("--scope", "standard")
        self.assertEqual(result.returncode, 4)
        self.assertIn("CONTEXT_INCOMPLETE", result.stderr)

    def test_missing_source(self):
        self.write("execution/src/api.py", "pass\n")
        self.write("verification/tests/test_api.py", "pass\n")
        result = self.context("--scope", "standard",
                              "--knowledge", "knowledge/missing.md",
                              "--execution", "execution/src/api.py",
                              "--verification", "verification/tests/test_api.py")
        self.assertEqual(result.returncode, 3)
        self.assertIn("SOURCE_NOT_RESOLVED", result.stderr)

    def test_path_outside_repo(self):
        (self.base / "outside.md").write_text("секрет\n", encoding="utf-8")
        self.write("execution/src/api.py", "pass\n")
        self.write("verification/tests/test_api.py", "pass\n")
        result = self.context("--scope", "standard",
                              "--knowledge", "../outside.md",
                              "--execution", "execution/src/api.py",
                              "--verification", "verification/tests/test_api.py")
        self.assertEqual(result.returncode, 2)
        self.assertIn("PATH_ESCAPE", result.stderr)

    def test_duplicate_source(self):
        self.write("knowledge/spec.md", "# SPEC\n")
        result = self.context("--scope", "onboard",
                              "--knowledge", "knowledge/spec.md",
                              "--knowledge", "knowledge/spec.md",
                              "--execution", "knowledge/spec.md")
        self.assertEqual(result.returncode, 2)
        self.assertIn("DUPLICATE_SOURCE", result.stderr)

    def test_unreadable_source(self):
        path = self.repo / "knowledge/binary.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"\xff\xfe\x00\x01")
        self.write("execution/src/api.py", "pass\n")
        self.write("verification/tests/test_api.py", "pass\n")
        result = self.context("--scope", "standard",
                              "--knowledge", "knowledge/binary.md",
                              "--execution", "execution/src/api.py",
                              "--verification", "verification/tests/test_api.py")
        self.assertEqual(result.returncode, 3)
        self.assertIn("SOURCE_UNREADABLE", result.stderr)

    def test_context_too_large_is_not_truncated(self):
        result = self.context("--scope", "standard", "--limit", "40", *self.seed())
        self.assertEqual(result.returncode, 2)
        self.assertIn("CONTEXT_TOO_LARGE", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_non_positive_limit_is_refused(self):
        result = self.context("--scope", "standard", "--limit", "0", *self.seed())
        self.assertEqual(result.returncode, 2)
        self.assertIn("INVALID_ARGUMENT", result.stderr)


class ContextInstallTests(ContextTestBase):
    def test_installed_by_bootstrap(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        tool = self.repo / ".trae/ai-sdlc/tools/context-pack.py"
        self.assertTrue(tool.is_file())
