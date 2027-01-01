"""Regressions A01-A13; all installs and external files live in a temporary fixture."""

import json
from pathlib import Path
import re
import sys
import textwrap
from unittest import mock

from test_regressions import AUDIT, KIT, TemporaryRepoTest, all_hosts, host_conf


class InstallationAuditTests(TemporaryRepoTest):
    def assert_refused_without_writes(self):
        before = self.snapshot()
        result = self.bootstrap()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.repo / ".sdlc-backup-A").exists())

    def test_external_agents_symlink_is_refused(self):
        outside = self.base / "outside.md"
        outside.write_text("External user content\n")
        (self.repo / "AGENTS.md").symlink_to(outside)
        self.assert_refused_without_writes()
        self.assertEqual(outside.read_text(), "External user content\n")

    def test_external_parent_symlink_is_refused(self):
        outside = self.base / "outside"
        outside.mkdir()
        (self.repo / ".trae").symlink_to(outside, target_is_directory=True)
        self.assert_refused_without_writes()
        self.assertEqual(list(outside.iterdir()), [])

    def test_dangling_output_symlink_is_refused(self):
        outside = self.base / "not-created.md"
        (self.repo / "AGENTS.md").symlink_to(outside)
        self.assert_refused_without_writes()
        self.assertFalse(outside.exists())

    def test_backup_symlink_is_refused(self):
        outside = self.base / "backup"
        outside.mkdir()
        (self.repo / ".sdlc-backup-A").symlink_to(outside, target_is_directory=True)
        before = self.snapshot()
        result = self.bootstrap()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(list(outside.iterdir()), [])

    def test_installed_host_registry_exists_for_every_host(self):
        for host in all_hosts():
            with self.subTest(host=host):
                self.assertEqual(self.bootstrap("--host", host).returncode, 0)
                neutral = host_conf(host)["HOST_NEUTRAL_ROOT"]
                registry = self.repo / neutral / "hosts/hosts.conf"
                self.assertTrue(registry.is_file())
                self.assertEqual(registry.read_text(), (KIT / "template/hosts/hosts.conf").read_text())

    def graphify_recorder(self):
        log = self.base / "graphify-args"
        self.env["GRAPHIFY_TEST_LOG"] = str(log)
        # Only record invocation of the external installer; it never touches a host.
        self.executable(self.bin / "graphify",
                        '#!/bin/sh\nprintf "%s\\n" "$@" > "$GRAPHIFY_TEST_LOG"\n')
        return log

    def test_profile_retains_base_rules_and_is_idempotent(self):
        self.graphify_recorder()
        self.assertEqual(self.bootstrap("--profile", "algoinsight").returncode, 0)
        core = (self.repo / ".trae/rules/sdlc-core.md").read_text()
        base = (KIT / "template/rules/sdlc-core.md").read_text()
        for invariant in ("spec-package/", "context: scope=", "evidence-bundle", "convergence"):
            self.assertIn(invariant, base)
            self.assertIn(invariant, core)
        self.assertIn("docs/glossary.md", core)
        before = self.snapshot()
        self.assertEqual(self.bootstrap("--profile", "algoinsight").returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_graphify_uses_the_selected_host(self):
        log = self.graphify_recorder()
        graphify_hosts = [h for h in all_hosts() if host_conf(h).get("HOST_GRAPHIFY_PLATFORM")]
        self.assertEqual(sorted(graphify_hosts), ["claude", "codex", "gemini", "opencode", "pi", "trae"])
        for host in graphify_hosts:
            with self.subTest(host=host):
                result = self.bootstrap("--host", host, "--profile", "algoinsight")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(log.read_text().splitlines(),
                                 ["install", "--platform", host, "--project"])

    def test_graphify_installs_for_second_host_in_shared_repo(self):
        # D02: footprint одного хоста не должен глушить установку для другого хоста.
        log = self.base / "graphify-args"
        self.env["GRAPHIFY_TEST_LOG"] = str(log)
        self.executable(self.bin / "graphify", textwrap.dedent("""\
            #!/bin/sh
            printf "%s\\n" "$@" > "$GRAPHIFY_TEST_LOG"
            platform=""
            prev=""
            for arg in "$@"; do
                [ "$prev" = "--platform" ] && platform="$arg"
                prev="$arg"
            done
            case "$platform" in
                codex) mkdir -p .codex/skills/graphify ;;
                trae) mkdir -p .trae/skills/graphify ;;
            esac
            """))
        self.assertEqual(self.bootstrap("--host", "codex", "--profile", "algoinsight").returncode, 0)
        self.assertTrue((self.repo / ".codex/skills/graphify").is_dir())
        # Второй хост в тот же репозиторий: guard не должен видеть чужой `.codex`-footprint.
        result = self.bootstrap("--host", "trae", "--profile", "algoinsight")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(log.read_text().splitlines(), ["install", "--platform", "trae", "--project"])
        self.assertTrue((self.repo / ".trae/skills/graphify").is_dir())


class AuditorInputTests(TemporaryRepoTest):
    def cli(self, *args):
        return self.run_command([sys.executable, str(KIT / "template/tools/sdd_audit.py"),
                                 "--repo", str(self.repo), "--trace", "--json", *args])

    def assert_input_error(self, result, *details):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)
        for detail in details:
            self.assertIn(detail, result.stderr)

    def test_duplicate_document_ids_fail_instead_of_reporting_full_coverage(self):
        for name in ("a.md", "b.md"):
            (self.repo / name).write_text("---\nid: SPEC-1\n---\n## R-001\nMUST work.\n"
                                          "# Trace links\nmodule.x implements R-001\n"
                                          "test_y verifies R-001\n")
        self.assert_input_error(self.cli("--docs-root", "."), "SPEC-1", "a.md", "b.md")

    def test_invalid_utf8_is_not_silently_skipped(self):
        (self.repo / "bad.md").write_bytes(b"## R-001\n\xff")
        self.assert_input_error(self.cli("--docs-root", "."), "bad.md")

    def test_read_failure_is_not_silently_skipped(self):
        doc = self.repo / "broken.md"
        doc.write_text("## R-001\nMUST work.\n")
        original = Path.read_text

        def fail_one(path, *args, **kwargs):
            if path.name == "broken.md":
                raise PermissionError("fixture read denied")
            return original(path, *args, **kwargs)

        with mock.patch.object(Path, "read_text", fail_one):
            with self.assertRaisesRegex(ValueError, "broken.md"):
                AUDIT.collect(self.repo, [self.repo])

    def test_equivalent_symlink_root_is_normalized(self):
        (self.repo / "SPEC.md").write_text("## R-001\nMUST work.\n")
        alias = self.base / "repo-alias"
        alias.symlink_to(self.repo, target_is_directory=True)
        result = self.cli("--docs-root", str(alias))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["trace"]["requirements"], 1)

    def test_external_root_returns_argument_error(self):
        outside = self.base / "outside-docs"
        outside.mkdir()
        (outside / "SPEC.md").write_text("## R-001\nMUST work.\n")
        self.assert_input_error(self.cli("--docs-root", str(outside)), str(outside))

    def test_missing_explicit_root_returns_argument_error(self):
        self.assert_input_error(self.cli("--docs-root", "missing"), "missing")

    def test_file_instead_of_explicit_root_returns_argument_error(self):
        (self.repo / "not-a-directory").write_text("data")
        self.assert_input_error(self.cli("--docs-root", "not-a-directory"), "not-a-directory")

    def test_absent_optional_default_roots_are_allowed(self):
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["trace"]["documents"], 0)

    def test_document_symlink_outside_repo_is_refused(self):
        outside = self.base / "outside.md"
        outside.write_text("## R-001\nMUST work.\n")
        (self.repo / "linked.md").symlink_to(outside)
        self.assert_input_error(self.cli("--docs-root", "."), "linked.md")

    def test_frontmatter_comments_and_quoted_hashes(self):
        fm = AUDIT.parse_frontmatter('---\nid: "SPEC#1" # comment\n'
                                    "status: draft # comment\n"
                                    "lifecycle: 'review # inside' # comment\n---\n")
        self.assertEqual(fm["id"], "SPEC#1")
        self.assertEqual(fm["status"], "draft")
        self.assertEqual(fm["lifecycle"], "review # inside")

    def test_frontmatter_single_quote_escape_and_double_quote_escape(self):
        fm = AUDIT.parse_frontmatter('---\nid: "SPEC\\"1" # comment\n'
                                    "title: 'it''s # valid' # comment\n---\n")
        self.assertEqual(fm["id"], 'SPEC"1')
        self.assertEqual(fm["title"], "it's # valid")

    def test_template_frontmatter_has_scalar_status_and_lifecycle(self):
        text = (KIT / "template/spec-package/SPEC.tmpl.md").read_text()
        self.assertEqual(AUDIT.parse_frontmatter(text)["status"], "draft")
        # `id`/`lifecycle` живут в секции `# Meta` тела: Archcore MCP не сохраняет
        # произвольные поля YAML-шапки в create_document/update_document.
        meta = AUDIT.parse_meta(text)
        self.assertEqual(meta["lifecycle"], "draft")
        self.assertEqual(meta["id"], "SPEC-<NNN>")

    def test_malformed_frontmatter_returns_input_error(self):
        (self.repo / "bad.md").write_text('---\nid: "unterminated\n---\n## R-001\n')
        self.assert_input_error(self.cli("--docs-root", "."), "bad.md")


class DocumentationAuditTests(TemporaryRepoTest):
    def test_documentation_language_switchers_are_reciprocal(self):
        pages = {*KIT.glob("*.md"), *(KIT / "docs").rglob("*.md")}
        defaults = {page for page in pages if not page.name.endswith(".ru.md")}
        russian_pages = {page.with_suffix(".ru.md") for page in defaults}
        self.assertEqual(pages - defaults, russian_pages)
        self.assertIn(KIT / "README.md", defaults)
        for default in sorted(defaults):
            russian = default.with_suffix(".ru.md")
            with self.subTest(page=default.relative_to(KIT)):
                header = default.read_text().splitlines()[0]
                russian_header = russian.read_text().splitlines()[0]
                self.assertEqual(
                    russian_header,
                    f"[English]({default.name}) | **Русский**",
                )
                self.assertEqual(
                    header,
                    f"**English** | [Русский]({russian.name})",
                )

    def test_changelog_release_headings_match_between_languages(self):
        def release_headings(name):
            return re.findall(r"(?m)^## \[[^]]+\].*$", (KIT / name).read_text())

        english = release_headings("CHANGELOG.md")
        self.assertTrue(english)
        self.assertEqual(english, release_headings("CHANGELOG.ru.md"))

    def lab_blocks(self, name):
        lab = (KIT / "docs/course/03-spec-trace" / name).read_text()
        return [textwrap.dedent(block) for block in
                re.findall(r"(?ms)^   ```markdown\n(.*?)^   ```", lab)]

    def test_lab_finishes_with_no_orphans(self):
        spec = self.repo / "SPEC.md"
        for name in ("lab.md", "lab.ru.md"):
            with self.subTest(name=name):
                first, second = self.lab_blocks(name)
                spec.write_text(first + "\n" + second)
                docs, edges, reqs = AUDIT.collect(self.repo, [self.repo])
                self.assertEqual(AUDIT.trace_report(docs, edges, reqs)["orphan_requirements"], [])

    def test_lab_metadata_matches_documented_review_lifecycle(self):
        for name in ("lab.md", "lab.ru.md"):
            with self.subTest(name=name):
                self.assertEqual(
                    AUDIT.parse_frontmatter(self.lab_blocks(name)[0])["lifecycle"], "review"
                )

    def test_branch_protection_example_is_typed_and_matches_ci_job(self):
        guide = (KIT / "template/ci/branch-protection.md").read_text()
        match = re.search(r"<<'JSON'\n(.*?)\nJSON", guide, re.S)
        self.assertIsNotNone(match, "Expected a typed JSON stdin example")
        payload = json.loads(match.group(1))
        workflow = (KIT / "template/ci/sdlc-gates.yml.tmpl").read_text()
        job = re.search(r"\n  ([a-z-]+):\n    runs-on:", workflow).group(1)
        self.assertEqual(payload["required_status_checks"]["contexts"], [job])
        self.assertIs(payload["required_status_checks"]["strict"], True)
        self.assertIs(payload["enforce_admins"], True)
        self.assertIs(type(payload["required_pull_request_reviews"]
                           ["required_approving_review_count"]), int)
        self.assertIs(payload["required_linear_history"], True)
        self.assertIs(payload["allow_force_pushes"], False)
        self.assertIs(payload["allow_deletions"], False)
        self.assertIsNone(payload["restrictions"])

    def test_ci_configuration_instructions_remove_fail_closed_step(self):
        workflow = (KIT / "template/ci/sdlc-gates.yml.tmpl").read_text()
        self.assertIn("id: configuration-required", workflow)
        self.assertRegex(workflow, r"(?m)^#.*[Уу]дали.*configuration-required")
        self.assertIn("macos-latest", workflow)

    def test_verify_dependency_is_not_denied_in_course(self):
        course = (KIT / "docs/course/05-contribute/README.ru.md").read_text()
        self.assertNotIn("`make verify` не требует `archcore`", course)

    def test_repeat_apply_does_not_promise_to_preserve_all_edits(self):
        course = (KIT / "docs/course/01-install/README.ru.md").read_text()
        self.assertNotIn("он не перезаписывает пользовательские правки", " ".join(course.split()))

    def test_mcp_activation_is_host_specific_in_runbook(self):
        for suffix, service in (("", "background service"), (".ru", "фоновый сервис")):
            with self.subTest(suffix=suffix):
                onboarding = (KIT / f"ONBOARDING{suffix}.md").read_text()
                self.assertIn("enableAllProjectMcpServers", onboarding)
                self.assertIn("opencode", onboarding)
                self.assertIn("service stop", onboarding)
                checklist = (KIT / f"CHECKLIST{suffix}.md").read_text()
                self.assertIn("enableAllProjectMcpServers", checklist)
                self.assertIn(service, checklist)

    def test_external_memory_layer_is_documented_as_out_of_scope(self):
        for suffix, section in (("", "External optional layers"),
                                (".ru", "Внешние опциональные слои")):
            with self.subTest(readme=suffix):
                hosts = (KIT / f"template/hosts/README{suffix}.md").read_text()
                self.assertIn(section, hosts)
                self.assertIn("Hindsight", hosts)
                self.assertIn("hindsight.ai/oss", hosts)
        for suffix, prohibition in (("", "do not embed"), (".ru", "не встраивай")):
            with self.subTest(suffix=suffix):
                onboarding = (KIT / f"ONBOARDING{suffix}.md").read_text()
                self.assertIn("Hindsight", onboarding)
                self.assertIn(prohibition, onboarding)

    def test_external_design_skill_is_documented_as_out_of_scope(self):
        hosts = (KIT / "template/hosts/README.md").read_text()
        self.assertIn("UI UX Pro Max", hosts)
        self.assertIn("uupm.cc", hosts)
        self.assertIn("ui-ux-pro-max-cli", hosts)
        onboarding = (KIT / "ONBOARDING.md").read_text()
        self.assertIn("UI UX Pro Max", onboarding)

    def test_managed_skill_exception_is_explicit_at_every_entrypoint(self):
        for name in ("README.md", "ONBOARDING.md", "CHECKLIST.md", "PROMPT.md",
                     "template/skill/ai-sdlc-bootstrap/SKILL.md",
                     "docs/course/01-install/README.md"):
            with self.subTest(name=name):
                self.assertIn("toolkit-managed", (KIT / name).read_text())

    def test_lead_time_uses_approved_not_draft(self):
        method = (KIT / "METHODOLOGY.md").read_text()
        self.assertIn("lead time (approved → verified)", method)
