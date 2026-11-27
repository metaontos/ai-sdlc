"""Regression tests use only temporary repositories and the Python stdlib."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

KIT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("sdd_audit", KIT / "template/tools/sdd_audit.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


def all_hosts():
    """Хосты из реестра template/hosts/hosts.conf.

    Список читается динамически: новый адаптер автоматически попадает во все
    регрессии раскладок и не выпадает из покрытия.
    """
    for line in (KIT / "template/hosts/hosts.conf").read_text(encoding="utf-8").splitlines():
        if line.startswith("HOSTS="):
            return line.split("=", 1)[1].strip().strip('"').split()
    raise AssertionError("В template/hosts/hosts.conf нет строки HOSTS=")


def host_conf(host):
    """Разбирает template/hosts/<host>/host.conf так же, как bootstrap.sh (KEY=VALUE)."""
    conf = {}
    path = KIT / f"template/hosts/{host}/host.conf"
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        conf[key.strip()] = val.strip()
    return conf


class TemporaryRepoTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="sdlc-test-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.bin = self.base / "bin"
        self.bin.mkdir()
        # Bootstrap only resolves this external dependency; no MCP server is run.
        self.executable(self.bin / "archcore", "#!/bin/sh\nexit 0\n")
        self.env = dict(os.environ, PATH=str(self.bin) + os.pathsep + os.environ["PATH"])
        self.run_command(["git", "init", "-q", str(self.repo)])

    def executable(self, path, text):
        path.write_text(text, encoding="utf-8")
        path.chmod(0o755)

    def run_command(self, args, cwd=None, env=None):
        return subprocess.run(args, cwd=cwd, env=env or self.env,
                              capture_output=True, text=True, timeout=30)

    def bootstrap(self, *args, script=None):
        return self.run_command([str(script or KIT / "bootstrap.sh"),
                                 "--repo", str(self.repo), *args])

    def snapshot(self):
        return {str(p.relative_to(self.repo)): p.read_bytes()
                for p in self.repo.rglob("*") if p.is_file() and ".git" not in p.parts}


class BootstrapTests(TemporaryRepoTest):
    def test_initial_backup_survives_repeated_apply(self):
        (self.repo / "AGENTS.md").write_text("Original user instructions\n")
        self.assertEqual(self.bootstrap().returncode, 0)
        before = self.snapshot()
        self.assertEqual(self.bootstrap().returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_configured_ci_is_preserved(self):
        self.assertEqual(self.bootstrap("--with-ci").returncode, 0)
        ci = self.repo / ".github/workflows/ai-sdlc-gates.yml"
        content = "name: configured\njobs:\n  gates:\n    steps:\n      - run: pytest\n"
        ci.write_text(content)
        self.assertEqual(self.bootstrap("--with-ci").returncode, 0)
        self.assertEqual(ci.read_text(), content)

    def test_invalid_mcp_json_does_not_write_any_files(self):
        (self.repo / ".trae").mkdir()
        (self.repo / ".trae/mcp.json").write_text("{broken")
        before = self.snapshot()
        self.assertNotEqual(self.bootstrap().returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_invalid_mcp_shape_does_not_write_any_files(self):
        (self.repo / ".trae").mkdir()
        (self.repo / ".trae/mcp.json").write_text('{"mcpServers": []}')
        before = self.snapshot()
        self.assertNotEqual(self.bootstrap().returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_missing_ci_template_does_not_write_any_files(self):
        kit = self.base / "kit"
        kit.mkdir()
        shutil.copy2(KIT / "bootstrap.sh", kit / "bootstrap.sh")
        shutil.copytree(KIT / "template", kit / "template")
        (kit / "template/ci/sdlc-gates.yml.tmpl").unlink()
        before = self.snapshot()
        self.assertNotEqual(self.bootstrap("--with-ci", script=kit / "bootstrap.sh").returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_json_hosts_escape_quoted_paths(self):
        quoted = self.base / 'quote"and\\slash'
        self.repo.rename(quoted)
        self.repo = quoted
        for host in all_hosts():
            conf = host_conf(host)
            if conf.get("HOST_MCP_MODE") != "merge-json":
                continue
            with self.subTest(host=host):
                result = self.bootstrap("--host", host)
                self.assertEqual(result.returncode, 0, result.stderr)
                config = json.loads((self.repo / conf["HOST_MCP_PATH"]).read_text())
                server = config[conf.get("HOST_MCP_JSON_KEY", "mcpServers")]["archcore"]
                args = server.get("args", server.get("command"))
                self.assertEqual(args[-1], str(self.repo.resolve()))

    def test_all_hosts_are_idempotent(self):
        for host in all_hosts():
            with self.subTest(host=host):
                self.assertEqual(self.bootstrap("--host", host).returncode, 0)
                before = self.snapshot()
                self.assertEqual(self.bootstrap("--host", host).returncode, 0)
                self.assertEqual(self.snapshot(), before)

    def test_json_merge_keeps_unrelated_servers(self):
        (self.repo / ".trae").mkdir()
        (self.repo / ".trae/mcp.json").write_text(
            '{"mcpServers":{"existing":{"command":"tool"}},"custom":true}')
        self.assertEqual(self.bootstrap().returncode, 0)
        config = json.loads((self.repo / ".trae/mcp.json").read_text())
        self.assertEqual(config["mcpServers"]["existing"], {"command": "tool"})
        self.assertTrue(config["custom"])


class MakeTests(TemporaryRepoTest):
    def test_verify_propagates_bootstrap_failure(self):
        kit = self.base / "kit"
        kit.mkdir()
        shutil.copy2(KIT / "Makefile", kit / "Makefile")
        self.executable(kit / "bootstrap.sh", "#!/bin/sh\nexit 23\n")
        result = self.run_command(["make", "verify"], cwd=kit)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("OK:", result.stdout)

    def test_lint_propagates_shellcheck_failure(self):
        self.executable(self.bin / "shellcheck", "#!/bin/sh\necho 'lint failure' >&2\nexit 1\n")
        result = self.run_command(["make", "lint"], cwd=KIT)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("пропуск", result.stdout)


class TraceTests(TemporaryRepoTest):
    def document(self, name, body):
        (self.repo / name).write_text(body, encoding="utf-8")

    def report(self):
        docs, edges, reqs = AUDIT.collect(self.repo, [self.repo])
        return AUDIT.trace_report(docs, edges, reqs)

    def test_bare_test_and_plan_ids_are_recognized(self):
        self.document("SPEC.md", "---\nid: SPEC-1\n---\n## R-001\nMUST work.\n"
                      "# Trace links\nmodule.x implements R-001\n"
                      "test_y verifies R-001\nPLAN derives-from SPEC-1\n")
        report = self.report()
        self.assertEqual(report["trace_completeness"], 1.0)
        self.assertEqual(report["by_relation"].get("derives-from"), 1)

    def test_requirement_ids_are_scoped_to_documents(self):
        self.document("a.md", "---\nid: SPEC-1\n---\n## R-001\nMUST work.\n"
                      "# Trace links\nmodule.x implements R-001\ntest_y verifies R-001\n")
        self.document("b.md", "---\nid: SPEC-2\n---\n## R-001\nMUST do something else.\n")
        report = self.report()
        self.assertEqual(report["requirements"], 2)
        self.assertEqual(report["trace_completeness"], 0.5)
        self.assertEqual(report["orphan_requirements"], ["SPEC-2/R-001"])

    def test_cross_document_links_use_explicit_scope(self):
        self.document("a.md", "---\nid: SPEC-1\n---\n## R-001\nMUST work.\n")
        self.document("b.md", "---\nid: SPEC-2\n---\n## R-001\nMUST work differently.\n")
        self.document("TRACE.md", "# Trace links\nmodule.x implements SPEC-1/R-001\n"
                      "test_y verifies SPEC-1/R-001\n")
        self.assertEqual(self.report()["trace_completeness"], 0.5)

    def test_examples_and_mentions_are_not_requirements_or_edges(self):
        self.document("guide.md", "Example R-001 and Q-001.\n"
                      "```markdown\n## R-001\n# Trace links\n"
                      "module.x implements R-001\ntest_y verifies R-001\n```\n"
                      "For example module.x implements R-002.\n")
        report = self.report()
        self.assertEqual(report["requirements"], 0)
        self.assertEqual(report["edges"], 0)

    def test_quoted_document_scope_supports_spaces(self):
        self.document("feature spec.md", "## R-001\nMUST work.\n")
        self.document("other.md", "## R-001\nMUST do something else.\n")
        self.document("TRACE.md", "# Trace links\n"
                      "module.x implements `feature spec.md/R-001`\n"
                      "test_y verifies `feature spec.md/R-001`\n")
        report = self.report()
        self.assertEqual(report["edges"], 2)
        self.assertEqual(report["trace_completeness"], 0.5)

    def test_markdown_closing_hashes_preserve_requirement(self):
        self.document("SPEC.md", "---\nid: SPEC-1\n---\n## R-001 ##\nMUST work.\n"
                      "# Trace links #\nmodule.x implements R-001\ntest_y verifies R-001\n")
        report = self.report()
        self.assertEqual(report["requirements"], 1)
        self.assertEqual(report["trace_completeness"], 1.0)

    def test_duplicate_edges_are_counted_once(self):
        self.document("SPEC.md", "---\nid: SPEC-1\n---\n## R-001\nMUST work.\n"
                      "# Trace links\nmodule.x implements R-001\n"
                      "module.x implements R-001\ntest_y verifies R-001\n")
        self.assertEqual(self.report()["edges"], 2)

    def test_no_requirements_does_not_report_full_coverage(self):
        self.assertIsNone(self.report()["trace_completeness"])

    def test_metrics_use_document_commit_count_name(self):
        metrics = AUDIT.metrics_report(self.repo, [], [self.repo])
        self.assertIn("documentation_commits", metrics)
        self.assertNotIn("spec_churn_commits", metrics)


if __name__ == "__main__":
    unittest.main()
