"""Regressions round 13: линтер канонической документации (docs-lint.py).

Инструмент read-only; все установки и правки живут во временной фикстуре.
"""

import json
import os
import sys

from test_regressions import KIT, TemporaryRepoTest, all_hosts, host_conf

LINT = KIT / "template/tools/docs-lint.py"


class DocsLintTestBase(TemporaryRepoTest):
    def lint(self, *args):
        return self.run_command([sys.executable, str(LINT), "--repo", str(self.repo), *args])

    def lint_in(self, repo, *args):
        return self.run_command([sys.executable, str(LINT), "--repo", str(repo), *args])

    def neutral(self, host="trae"):
        return self.repo / host_conf(host)["HOST_NEUTRAL_ROOT"]

    def write_doc(self, name, body, host="trae"):
        """Пишет Markdown внутрь нейтрального корня (создавая подкаталоги)."""
        path = self.neutral(host) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        return path

    def report(self, *args):
        result = self.lint("--json", *args)
        return result, json.loads(result.stdout)

    def rules(self, data):
        return [finding["rule"] for finding in data["findings"]]


class DocsLintCleanTests(DocsLintTestBase):
    def test_clean_install_has_no_findings(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        result = self.lint("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("находок нет", result.stdout)

    def test_json_shape_on_clean_install(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(data["summary"]["findings"], 0)
        self.assertGreater(data["scanned"], 0)
        self.assertEqual(data["inconclusive"], [])
        self.assertEqual(data["summary"]["counts"],
                         {"broken-link": 0, "unrendered-token": 0,
                          "unknown-token": 0, "malformed-token": 0})
        self.assertEqual(len(data["roots"]), 1)
        self.assertTrue(data["roots"][0].endswith(".trae/ai-sdlc"))


class DocsLintLinkTests(DocsLintTestBase):
    def test_broken_link_is_reported(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("bad.md", "см. [нет](missing.md)\n")
        result, data = self.report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("broken-link", self.rules(data))
        self.assertEqual(data["findings"][0]["detail"], "missing.md")
        self.assertEqual(data["findings"][0]["line"], 1)

    def test_valid_relative_link_is_accepted(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("target.md", "цель\n")
        self.write_doc("source.md", "см. [цель](target.md)\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("broken-link", self.rules(data))

    def test_parent_directory_link_resolves(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("top.md", "верх\n")
        self.write_doc("sub/deep.md", "см. [верх](../top.md)\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("broken-link", self.rules(data))

    def test_external_anchor_and_mailto_are_skipped(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("links.md",
                       "[web](https://example.com/x)\n"
                       "[anchor](#section)\n"
                       "[mail](mailto:a@b.c)\n"
                       "[tel](tel:+123)\n"
                       "[data](data:text/plain,hi)\n"
                       "[other](//host/path)\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("broken-link", self.rules(data))

    def test_link_inside_code_fence_is_skipped(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("fenced.md", "```\n[нет](missing.md)\n```\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("broken-link", self.rules(data))

    def test_percent_encoded_link_is_resolved(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("a b.md", "цель\n")
        self.write_doc("enc.md", "см. [пробел](a%20b.md)\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("broken-link", self.rules(data))

    def test_link_escaping_repository_is_reported(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("escape.md", "см. [внешне](../../../../etc/hosts)\n")
        result, data = self.report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("broken-link", self.rules(data))

    def test_protocol_relative_link_is_skipped(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("proto.md", "см. [хост](//example.com/path)\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("broken-link", self.rules(data))

    def test_inline_code_link_is_ignored(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("code.md", "синтаксис ссылки: `[…](target)`\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.rules(data), [])


class DocsLintReferenceTests(DocsLintTestBase):
    """A14: reference-style ссылки, цели в ``<…>`` с пробелами, строгие ограждения."""

    def test_angle_bracket_target_with_space_is_checked(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("angle.md", "см. [док](<my file.md>)\n")
        result, data = self.report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.rules(data), ["broken-link"])
        self.assertEqual(data["findings"][0]["detail"], "my file.md")

    def test_angle_bracket_target_with_space_resolves(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("my file.md", "цель\n")
        self.write_doc("angle.md", "см. [док](<my file.md>)\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("broken-link", self.rules(data))

    def test_reference_definition_target_is_checked(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("ref.md", "[b][ref]\n\n[ref]: missing.md\n")
        result, data = self.report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("broken-link", self.rules(data))
        self.assertEqual(data["findings"][0]["detail"], "missing.md")

    def test_reference_definition_resolves(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("target.md", "цель\n")
        self.write_doc("ref.md", "[b][ref]\n\n[ref]: target.md\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("broken-link", self.rules(data))

    def test_reference_definition_with_title_is_checked(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("ref.md", "[ref]: <missing file.md> \"подпись\"\n")
        _, data = self.report()
        self.assertIn("broken-link", self.rules(data))
        self.assertEqual(data["findings"][0]["detail"], "missing file.md")

    def test_external_reference_definition_is_skipped(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("ref.md", "[ref]: https://example.com/x \"сайт\"\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.rules(data), [])

    def test_longer_fence_is_not_closed_by_shorter_one(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("nested.md", "````\n```\n[нет](missing.md)\n```\n````\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("broken-link", self.rules(data))

    def test_fence_is_not_closed_by_other_character(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("mixed.md", "```\n~~~\n[нет](missing.md)\n```\n[тут](missing.md)\n")
        _, data = self.report()
        self.assertEqual(len(data["findings"]), 1)
        self.assertEqual(data["findings"][0]["line"], 5)


class DocsLintTokenTests(DocsLintTestBase):
    def test_unrendered_token_is_reported(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("token.md", "проект {{PROJECT_NAME}}\n")
        result, data = self.report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.rules(data), ["unrendered-token"])
        self.assertEqual(data["findings"][0]["detail"], "{{PROJECT_NAME}}")

    def test_unknown_token_is_reported(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("token.md", "значение {{NOT_A_TOKEN}}\n")
        _, data = self.report()
        self.assertEqual(self.rules(data), ["unknown-token"])

    def test_malformed_token_is_reported(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("token.md", "сломано {{ незакрыто\n")
        _, data = self.report()
        self.assertEqual(self.rules(data), ["malformed-token"])

    def test_inline_code_token_is_ignored(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("code.md", "токен `{{NAME}}` и одиночный `{{` — примеры\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.rules(data), [])

    def test_token_inside_code_fence_is_still_scanned(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("fenced.md", "```\n{{NEUTRAL_ROOT}}\n```\n")
        result = self.lint("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_complete_token_count_matches_rules(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("mixed.md",
                       "{{PROJECT_NAME}} {{NOPE}} {{ broken\n[нет](missing.md)\n")
        _, data = self.report()
        self.assertEqual(data["summary"]["counts"],
                         {"broken-link": 1, "unrendered-token": 1,
                          "unknown-token": 1, "malformed-token": 1})


class DocsLintGateTests(DocsLintTestBase):
    def test_advisory_returns_zero_on_findings(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("bad.md", "[нет](missing.md)\n")
        result = self.lint()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Advisory", result.stdout)

    def test_strict_returns_one_on_findings(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("bad.md", "[нет](missing.md)\n")
        result = self.lint("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("код 1", result.stdout)

    def test_strict_json_returns_one_on_findings(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.write_doc("bad.md", "[нет](missing.md)\n")
        result = self.lint("--strict", "--json")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(len(json.loads(result.stdout)["findings"]), 1)


class DocsLintResolutionTests(DocsLintTestBase):
    def test_explicit_path_overrides_default_roots(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        # Дефект вне явного корня не учитывается.
        self.write_doc("outside.md", "[нет](missing.md)\n")
        (self.repo / "docs").mkdir()
        (self.repo / "docs/clean.md").write_text("ок\n", encoding="utf-8")
        result, data = self.report("--path", "docs", "--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(data["findings"], [])
        self.assertEqual(data["scanned"], 1)

    def test_missing_explicit_path_is_input_error(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        result = self.lint("--path", ".trae/ai-sdlc/nope")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn("не существует", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_path_outside_repo_is_input_error(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "x.md").write_text("ок\n", encoding="utf-8")
        result = self.lint("--path", str(outside))
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("вне репозитория", result.stderr)

    def test_symlink_path_is_refused(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        real = self.base / "real-docs"
        real.mkdir()
        (real / "x.md").write_text("ок\n", encoding="utf-8")
        os.symlink(str(real), str(self.repo / "linked"))
        result = self.lint("--path", "linked")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("симлинк", result.stderr)

    def test_no_neutral_root_is_input_error(self):
        # Голый репозиторий без bootstrap: ни нейтрального корня, ни --path.
        result = self.lint()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn("нейтральный", result.stderr)


class DocsLintPortabilityTests(DocsLintTestBase):
    def test_every_host_lints_its_neutral_root(self):
        for host in all_hosts():
            with self.subTest(host=host):
                repo = self.base / f"lint-{host}"
                repo.mkdir()
                self.run_command(["git", "init", "-q", str(repo)])
                applied = self.run_command([str(KIT / "bootstrap.sh"),
                                            "--repo", str(repo), "--host", host])
                self.assertEqual(applied.returncode, 0, applied.stderr)
                clean = self.lint_in(repo, "--strict")
                self.assertEqual(clean.returncode, 0, clean.stdout)
                neutral = repo / host_conf(host)["HOST_NEUTRAL_ROOT"]
                (neutral / "lint-fixture.md").write_text("[нет](missing.md)\n",
                                                         encoding="utf-8")
                dirty = self.lint_in(repo, "--strict")
                self.assertEqual(dirty.returncode, 1, dirty.stdout)
                payload = json.loads(self.lint_in(repo, "--json").stdout)
                self.assertIn("broken-link",
                              [finding["rule"] for finding in payload["findings"]])
