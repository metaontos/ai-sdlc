"""Round 10 regressions (внешний аудит раунда 2): адаптеры новых хостов,
merge-toml, хост-нейтрализация frontmatter правил, HOST_MCP_MODE=none без
archcore и правки web-legacy-scan (A12/B05)."""

import json
import os
from pathlib import Path
import shutil
import sys
import unittest

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    try:
        import tomli as tomllib
    except ModuleNotFoundError:
        tomllib = None

from test_regressions import AUDIT, KIT, TemporaryRepoTest, all_hosts, host_conf
from test_round4_audit import BoundedRepoTest

SCAN = KIT / "template/tools/web-legacy-scan.py"


class MergeTomlTests(TemporaryRepoTest):
    """`--host codex` (HOST_MCP_MODE=merge-toml) — экранирование, валидация,
    конфликт таблиц, поглощение top-level ключей и инъекция managed-маркера."""

    def config(self):
        return self.repo / ".codex/config.toml"

    def bootstrap_codex(self):
        return self.bootstrap("--host", "codex")

    @unittest.skipIf(tomllib is None, "нужен tomllib/tomli для разбора TOML")
    def test_escapes_special_characters_in_toml_strings(self):
        quoted = self.base / 'toml"quote\\slash'
        self.repo.rename(quoted)
        self.repo = quoted
        result = self.bootstrap_codex()
        self.assertEqual(result.returncode, 0, result.stderr)
        data = tomllib.loads(self.config().read_text(encoding="utf-8"))
        server = data["mcp_servers"]["archcore"]
        self.assertEqual(server["args"][-1], str(self.repo.resolve()))
        self.assertEqual(Path(server["command"]), self.bin / "archcore")

    @unittest.skipIf(tomllib is None, "нужен tomllib/tomli для разбора TOML")
    def test_merge_into_valid_config_preserves_user_content(self):
        (self.repo / ".codex").mkdir()
        self.config().write_text('model = "gpt-5"\n', encoding="utf-8")
        result = self.bootstrap_codex()
        self.assertEqual(result.returncode, 0, result.stderr)
        data = tomllib.loads(self.config().read_text(encoding="utf-8"))
        self.assertEqual(data["model"], "gpt-5")
        self.assertIn("archcore", data["mcp_servers"])

    @unittest.skipIf(tomllib is None, "нужен tomllib/tomli для разбора TOML")
    def test_invalid_existing_toml_is_refused_without_writes(self):
        (self.repo / ".codex").mkdir()
        self.config().write_text("[broken_header\n", encoding="utf-8")
        before = self.snapshot()
        result = self.bootstrap_codex()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_duplicate_archcore_table_is_refused(self):
        # Так выглядит `.codex/config.toml` после `archcore init --agent codex-cli`.
        (self.repo / ".codex").mkdir()
        self.config().write_text('[mcp_servers.archcore]\ncommand = "archcore"\n', encoding="utf-8")
        before = self.snapshot()
        result = self.bootstrap_codex()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("mcp_servers", result.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_absorbed_top_level_key_is_refused(self):
        (self.repo / ".codex").mkdir()
        self.config().write_text(
            "# ai-sdlc-toolkit:start\n[mcp_servers.archcore]\ncommand = \"old\"\n"
            "# ai-sdlc-toolkit:end\n\nmodel = \"gpt-5\"\n", encoding="utf-8")
        before = self.snapshot()
        result = self.bootstrap_codex()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("top-level", result.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_repo_path_with_marker_text_is_idempotent(self):
        injected = self.base / "# ai-sdlc-toolkit:end"
        self.repo.rename(injected)
        self.repo = injected
        first = self.bootstrap_codex()
        self.assertEqual(first.returncode, 0, first.stderr)
        before = self.snapshot()
        second = self.bootstrap_codex()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.snapshot(), before)


class RuleFrontmatterTests(TemporaryRepoTest):
    """Хост-нейтрализация YAML-шапки правил (B02)."""

    def head_block(self, path):
        lines = path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], "---")
        return "\n".join(lines[:lines.index("---", 1) + 1])

    def test_claude_rules_omit_empty_paths(self):
        result = self.bootstrap("--host", "claude")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("sdlc-core.md", "sdlc-gates.md"):
            with self.subTest(name=name):
                block = self.head_block(self.repo / ".claude/rules" / name)
                self.assertIn("description:", block)
                self.assertNotIn("paths:", block)
                self.assertNotIn("globs:", block)
                self.assertNotIn("alwaysApply:", block)

    def test_none_mode_rules_drop_frontmatter(self):
        result = self.bootstrap("--host", "codex")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.repo / ".ai-sdlc/rules/sdlc-core.md").read_text(encoding="utf-8")
        self.assertFalse(text.startswith("---"))
        self.assertTrue(text.startswith("# Project Rules"))


class ProfileRuleFrontmatterTests(TemporaryRepoTest):
    """Новое профильное правило без базы проходит хост-нейтрализацию (B02.2)."""

    def kit_with_extra_rule(self):
        kit = self.base / "kit"
        kit.mkdir()
        shutil.copy2(KIT / "bootstrap.sh", kit / "bootstrap.sh")
        shutil.copytree(KIT / "template", kit / "template")
        rules = kit / "template/profiles/demo/rules"
        rules.mkdir(parents=True)
        (kit / "template/profiles/demo/profile.conf").write_text(
            "DOC_ROOT_DEFAULT=docs\n", encoding="utf-8")
        (rules / "extra.md").write_text(
            "---\ndescription: Extra rule\nglobs:\nalwaysApply: true\n---\n\n# Extra\n",
            encoding="utf-8")
        return kit

    def test_claude_profile_rule_is_neutralized(self):
        kit = self.kit_with_extra_rule()
        result = self.run_command([str(kit / "bootstrap.sh"), "--repo", str(self.repo),
                                   "--host", "claude", "--profile", "demo"])
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.repo / ".claude/rules/extra.md").read_text(encoding="utf-8")
        self.assertIn("description: Extra rule", text)
        self.assertIn("# Extra", text)
        self.assertNotIn("globs:", text)
        self.assertNotIn("alwaysApply:", text)
        self.assertNotIn("paths:", text)

    def test_flat_markdown_host_drops_profile_frontmatter(self):
        kit = self.kit_with_extra_rule()
        result = self.run_command([str(kit / "bootstrap.sh"), "--repo", str(self.repo),
                                   "--host", "codex", "--profile", "demo"])
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.repo / ".ai-sdlc/rules/extra.md").read_text(encoding="utf-8")
        self.assertFalse(text.startswith("---"))
        self.assertTrue(text.startswith("# Extra"))
        self.assertNotIn("alwaysApply:", text)


class NoMcpHostTests(TemporaryRepoTest):
    """HOST_MCP_MODE=none раскладывается без archcore в PATH; MCP-хосты требуют его."""

    def env_without_archcore(self):
        path = os.environ["PATH"]
        parts = [p for p in path.split(os.pathsep) if p]
        kept = [p for p in parts if not (Path(p) / "archcore").exists()]
        # Каталог с python3/git может совпадать с каталогом archcore (Homebrew,
        # /usr/local/bin, CI): возвращаем нужные бинарники шим-каталогом, иначе
        # bootstrap.sh не найдёт python3 и тест зависит от раскладки PATH.
        shim = self.base / "no-archcore-bin"
        shim.mkdir(exist_ok=True)
        for name in ("python3", "git"):
            found = shutil.which(name, path=path)
            if found and str(Path(found).parent) not in kept and not (shim / name).exists():
                (shim / name).symlink_to(found)
        return dict(os.environ, PATH=os.pathsep.join([str(shim)] + kept))

    def bootstrap_with(self, env, *args):
        return self.run_command([str(KIT / "bootstrap.sh"), "--repo", str(self.repo), *args], env=env)

    def test_none_mode_hosts_run_without_archcore(self):
        env = self.env_without_archcore()
        hosts = [h for h in all_hosts() if host_conf(h).get("HOST_MCP_MODE") == "none"]
        self.assertEqual(sorted(hosts), ["generic", "pi"])
        for host in hosts:
            with self.subTest(host=host):
                result = self.bootstrap_with(env, "--host", host)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse((self.repo / ".trae/mcp.json").exists())
                self.assertTrue((self.repo / host_conf(host)["HOST_AGENTS_FILE"]).is_file())

    def test_mcp_hosts_require_archcore(self):
        env = self.env_without_archcore()
        result = self.bootstrap_with(env, "--host", "trae")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("archcore", result.stderr)


class WebLegacyScanTests(BoundedRepoTest):
    """A12/B05: симлинки, ограничение JS/CSS-скана блоками и by_category."""

    def scan(self, *args):
        return self.bounded([sys.executable, str(SCAN), "--repo", str(self.repo), "--json", *args])

    def scan_json(self, *args):
        result = self.scan(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_symlink_parent_component_is_refused(self):
        real = self.repo / "real_sub"
        real.mkdir()
        (real / "in.js").write_text("var b = 2;\n", encoding="utf-8")
        (self.repo / "in_link").symlink_to(real, target_is_directory=True)
        result = self.scan("--path", "in_link/in.js")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("симлинк", result.stderr)

    def test_html_prose_does_not_trigger_js_or_css_rules(self):
        (self.repo / "page.html").write_text(
            "<p>Do not use var x = 1 in prose, nor window.event or -webkit-transition: all.</p>\n",
            encoding="utf-8")
        data = self.scan_json("--path", "page.html")
        self.assertEqual(data["findings"], [])
        self.assertEqual(data["scanned"]["files"], 1)
        self.assertEqual(data["scanned"]["by_category"], {"js": 0, "html": 1, "css": 0})

    def test_embedded_script_and_style_blocks_are_scanned(self):
        (self.repo / "page.html").write_text(
            "<html>\n<script>\nvar x = 1;\n</script>\n"
            "<style>\na { -webkit-transition: all; }\n</style>\n</html>\n",
            encoding="utf-8")
        data = self.scan_json("--path", "page.html")
        self.assertEqual({f["rule"] for f in data["findings"]},
                         {"legacy-var", "legacy-vendor-prefix"})

    def test_js_findings_use_posix_path(self):
        (self.repo / "src").mkdir()
        (self.repo / "src/app.js").write_text("var a = 1;\n", encoding="utf-8")
        data = self.scan_json("--path", "src")
        self.assertEqual([(f["path"], f["line"], f["rule"]) for f in data["findings"]],
                         [("src/app.js", 1, "legacy-var")])

    def test_explicit_fifo_path_is_inconclusive(self):
        os.mkfifo(self.repo / "pipe.js")
        data = self.scan_json("--path", "pipe.js")
        self.assertTrue(any("pipe.js" in item for item in data["inconclusive"]))
        self.assertEqual(data["findings"], [])

    def test_fifo_inside_scan_root_is_inconclusive(self):
        os.mkfifo(self.repo / "pipe.js")
        data = self.scan_json("--path", ".")
        self.assertTrue(any("pipe.js" in item for item in data["inconclusive"]))
        self.assertEqual(data["scanned"]["files"], 0)

    def test_external_symlink_into_repo_is_refused(self):
        real = self.repo / "real_sub"
        real.mkdir()
        (real / "in.js").write_text("var b = 2;\n", encoding="utf-8")
        link = self.base / "ext-link"
        link.symlink_to(real / "in.js")
        result = self.scan("--path", str(link))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("симлинк", result.stderr)

    def test_repo_alias_with_symlink_path_component_is_refused(self):
        real = self.repo / "real_sub"
        real.mkdir()
        (real / "in.js").write_text("var b = 2;\n", encoding="utf-8")
        (self.repo / "in_link").symlink_to(real, target_is_directory=True)
        alias = self.base / "alias"
        alias.symlink_to(self.repo, target_is_directory=True)
        result = self.bounded([sys.executable, str(SCAN), "--repo", str(alias),
                               "--path", str(alias / "in_link/in.js"), "--json"])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("симлинк", result.stderr)

    def test_inline_script_var_on_same_line_is_detected(self):
        (self.repo / "page.html").write_text(
            "<script>var realJs = 1;</script>\n", encoding="utf-8")
        data = self.scan_json("--path", "page.html")
        self.assertEqual([(f["line"], f["rule"]) for f in data["findings"]],
                         [(1, "legacy-var")])


class MetaParsingTests(TemporaryRepoTest):
    """C04: секция `# Meta` — комментарии, путь в ошибке и `type: trace` (B04)."""

    def cli(self, *args):
        return self.run_command([sys.executable, str(KIT / "template/tools/sdd_audit.py"),
                                 "--repo", str(self.repo), "--docs-root", ".", *args])

    def collect_meta(self, name, body):
        (self.repo / name).write_text(body, encoding="utf-8")
        documents, _edges, _reqs = AUDIT.collect(self.repo, [self.repo])
        return documents[0]

    def test_multiline_html_comment_in_meta_preserves_fields(self):
        doc = self.collect_meta(
            "SPEC.md",
            "# Meta\nid: SPEC-1\n<!-- start\ncomment\nend -->\n"
            "lifecycle: approved\n## R-001\nMUST work.\n")
        self.assertEqual(doc["id"], "SPEC-1")
        self.assertEqual(doc["lifecycle"], "approved")

    def test_unclosed_comment_in_fenced_example_does_not_eat_meta(self):
        doc = self.collect_meta(
            "code-comment.md",
            "```html\n<!-- unclosed example tag\n```\n# Meta\nid: SPEC-SURVIVE\n"
            "lifecycle: approved\n<!-- real comment -->\n## R-001\nMUST work.\n")
        self.assertEqual(doc["id"], "SPEC-SURVIVE")
        self.assertEqual(doc["lifecycle"], "approved")

    def test_broken_strict_meta_value_reports_file_path(self):
        (self.repo / "bad-meta.md").write_text(
            '# Meta\nid: "unterminated\n## R-001\n', encoding="utf-8")
        result = self.cli("--trace", "--metrics", "--json")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("bad-meta.md", result.stderr)

    def test_trace_type_in_meta_is_recognized(self):
        (self.repo / "REL.md").write_text(
            "# Meta\ntype: trace\nid: SPEC-9\n## R-001\n"
            "# Trace links\nmodule.x implements R-001\n", encoding="utf-8")
        documents, edges, _reqs = AUDIT.collect(self.repo, [self.repo])
        self.assertEqual(documents[0]["id"], "SPEC-9")
        self.assertEqual([edge[1] for edge in edges], ["implements"])


if __name__ == "__main__":
    unittest.main()
