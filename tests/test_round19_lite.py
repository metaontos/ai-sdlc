"""Regressions round 19: режим `lite` установщика (SPEC-LITE-001).

Режим меняет состав контура, а не процесс `full`: установка без `--mode` обязана
давать прежнюю раскладку. Смена режима удаляет файлы, поэтому каждый отказ
проверяется сравнением дерева до и после запуска.

Обновление эталона раскладки Lite (после намеренного изменения):
    AI_SDLC_UPDATE_FIXTURES=1 python3 -m unittest discover -s tests -p 'test_round19_*.py'
"""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys

from test_regressions import KIT, TemporaryRepoTest, all_hosts, host_conf

FIXTURE = Path(__file__).resolve().parent / "fixtures/host-layout-lite.json"
LITE_RULE = KIT / "template/rules/ai-sdlc-lite.md"
LITE_BLOCK = KIT / "template/agents-lite-block.md"
DRIFT = KIT / "template/tools/toolkit-drift.py"
MAIN_RULES = {"full": "sdlc-core.md", "lite": "ai-sdlc-lite.md"}


class LiteTestBase(TemporaryRepoTest):
    def ok(self, *args, **kwargs):
        result = self.bootstrap(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def refuse(self, *args, mentions=()):
        """Отказ: ненулевой код, понятное сообщение, дерево не изменилось."""
        before = self.snapshot()
        result = self.bootstrap(*args)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        for text in mentions:
            self.assertIn(text, result.stderr)
        self.assertEqual(self.snapshot(), before)
        return result

    def tree(self):
        """Дерево без бэкапа: он зависит от того, что было до первого запуска."""
        return {path: data for path, data in self.snapshot().items()
                if not path.startswith(".sdlc-backup-A")}

    def reset(self):
        shutil.rmtree(self.repo)
        self.repo.mkdir()
        self.run_command(["git", "init", "-q", str(self.repo)])

    def manifest_path(self, host="trae"):
        return self.repo / host_conf(host)["HOST_NEUTRAL_ROOT"] / "manifest.json"

    def manifest(self, host="trae"):
        return json.loads(self.manifest_path(host).read_text(encoding="utf-8"))

    def rule(self, mode, host="trae"):
        return self.repo / host_conf(host)["HOST_RULES_DIR"] / MAIN_RULES[mode]

    def drop_mode(self, host="trae"):
        """Манифест версии kit, которая ещё не знала о режимах."""
        data = self.manifest(host)
        data.pop("mode", None)
        self.manifest_path(host).write_text(json.dumps(data), encoding="utf-8")


class ModeSelectionTests(LiteTestBase):
    def test_default_is_full_and_equals_explicit_full(self):
        for host in all_hosts():
            with self.subTest(host=host):
                self.reset()
                self.ok("--host", host)
                default = self.tree()
                self.assertEqual(self.manifest(host)["mode"], "full")
                self.reset()
                self.ok("--host", host, "--mode", "full")
                self.assertEqual(self.tree(), default)

    def test_mode_is_taken_from_manifest(self):
        self.ok("--mode", "lite")
        before = self.snapshot()
        self.ok()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.manifest()["mode"], "lite")

    def test_manifest_without_mode_means_full(self):
        self.ok()
        self.drop_mode()
        self.ok()
        self.assertEqual(self.manifest()["mode"], "full")
        self.assertTrue(self.rule("full").is_file())

    def test_mode_is_printed(self):
        for args, mode in (((), "full"), (("--mode", "lite"), "lite")):
            result = self.ok(*args, "--dry-run")
            self.assertRegex(result.stdout, rf"(?m)^Состав: +{mode}$")
        self.assertEqual(self.snapshot(), {})

    def test_manifest_schema_is_unchanged(self):
        self.ok("--mode", "lite")
        self.assertEqual(self.manifest()["schema"], 2)

    def test_unknown_mode_is_refused(self):
        self.refuse("--mode", "light", mentions=("light", "full", "lite"))

    def test_unknown_mode_in_manifest_is_refused(self):
        self.ok()
        data = self.manifest()
        for value in ("light", ["lite"], None):
            with self.subTest(value=value):
                data["mode"] = value
                self.manifest_path().write_text(json.dumps(data), encoding="utf-8")
                self.refuse(mentions=("manifest.json",))


class LiteLayoutTests(LiteTestBase):
    def test_layouts_match_golden_and_are_idempotent(self):
        observed = {}
        for host in all_hosts():
            with self.subTest(host=host):
                self.reset()
                self.ok("--host", host, "--mode", "lite")
                observed[host] = sorted(self.tree())
                before = self.snapshot()
                self.ok("--host", host, "--mode", "lite")
                self.assertEqual(self.snapshot(), before)
        payload = {"schema": "ai-sdlc.host-layout-lite.v1", "hosts": observed}
        if os.environ.get("AI_SDLC_UPDATE_FIXTURES"):
            FIXTURE.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8")
        self.assertEqual(json.loads(FIXTURE.read_text(encoding="utf-8")), payload)

    def test_block_points_to_installed_rule(self):
        for host in all_hosts():
            with self.subTest(host=host):
                self.reset()
                self.ok("--host", host, "--mode", "lite")
                conf = host_conf(host)
                text = (self.repo / conf["HOST_AGENTS_FILE"]).read_text(encoding="utf-8")
                rule = self.rule("lite", host)
                self.assertTrue(rule.is_file())
                self.assertIn(f"`{rule.relative_to(self.repo).as_posix()}`", text)
                for path in (text, rule.read_text(encoding="utf-8")):
                    self.assertNotIn("{{", path)

    def test_rule_header_follows_host(self):
        for host, expected in (("trae", "alwaysApply: true"), ("claude", "description:"),
                               ("codex", None)):
            with self.subTest(host=host):
                self.reset()
                self.ok("--host", host, "--mode", "lite")
                text = self.rule("lite", host).read_text(encoding="utf-8")
                if expected:
                    self.assertIn(expected, text)
                else:
                    self.assertTrue(text.startswith("# "), text[:40])

    def test_opencode_loads_lite_rule(self):
        self.ok("--host", "opencode", "--mode", "lite")
        data = json.loads((self.repo / "opencode.json").read_text(encoding="utf-8"))
        self.assertEqual(data["instructions"], [".ai-sdlc/rules/ai-sdlc-lite.md"])

    def test_host_without_mcp_warns(self):
        for host in all_hosts():
            with self.subTest(host=host):
                self.reset()
                result = self.ok("--host", host, "--mode", "lite")
                expected = host_conf(host)["HOST_MCP_MODE"] == "none"
                self.assertEqual("подключи Archcore вручную" in result.stdout, expected)

    def test_user_part_of_agents_file_survives(self):
        (self.repo / "AGENTS.md").write_text("# Мой проект\n\nmake check\n", encoding="utf-8")
        self.ok("--mode", "lite")
        self.assertTrue((self.repo / "AGENTS.md").read_text(encoding="utf-8")
                        .startswith("# Мой проект\n\nmake check\n"))

    def test_drift_tool_accepts_lite_manifest(self):
        self.ok("--mode", "lite")
        args = [sys.executable, str(DRIFT), "--repo", str(self.repo), "--strict"]
        result = self.run_command(args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rule = self.rule("lite")
        rule.write_text(rule.read_text(encoding="utf-8") + "правка\n", encoding="utf-8")
        self.assertEqual(self.run_command(args).returncode, 1)


class LiteRuleTextTests(LiteTestBase):
    @classmethod
    def setUpClass(cls):
        cls.rule_text = " ".join(LITE_RULE.read_text(encoding="utf-8").split())
        cls.block = LITE_BLOCK.read_text(encoding="utf-8")

    def assertPhrases(self, *phrases):
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.rule_text)

    def test_size_is_announced(self):  # R-008
        self.assertPhrases("scope=<small|debug|standard>", "Before changing, declare")

    def test_standard_scope(self):  # R-009
        self.assertPhrases("Behavior, a command, data format, storage, or permissions change")

    def test_spec_and_plan_are_drafts(self):  # R-010
        self.assertPhrases("Through Archcore, create a `spec` in status `draft`",
                           "create a `plan` in status `draft`", "a check for each")

    def test_no_code_before_approval(self):  # R-011
        self.assertPhrases("Do not change code until the owner agrees")

    def test_accept_then_failing_test(self):  # R-012
        self.assertPhrases("move both documents to `accepted`", "a failing test first")

    def test_result_report(self):  # R-013
        self.assertPhrases('"criterion → test → result"', "diff", "what was not checked")

    def test_plan_is_removed_and_spec_kept(self):  # R-014
        self.assertPhrases("delete the plan through Archcore; keep the specification")

    def test_permissions(self):  # R-015
        self.assertPhrases("Commit, push, merge, release, and data deletion: "
                           "only with the owner's explicit permission")

    def test_works_without_praxis(self):  # R-016
        self.assertPhrases("Praxis is not mandatory", "Reproduce the bug", "Re-read the diff")

    def test_project_specifics(self):  # R-017
        self.assertPhrases("`{{AGENTS_FILE}}`", "outside the managed block",
                           "do not cancel agreement before code or the owner's permission")

    def test_secret_files_are_not_read(self):  # R-030
        self.assertPhrases("Do not read `.env` and other files with secrets",
                           "do not output their contents")

    def test_stops_without_archcore(self):  # R-029
        self.assertPhrases("No Archcore tools", "and stop",
                           "ask the owner to connect the `archcore` server")

    def test_size_limit(self):  # Q-002
        words = len((LITE_RULE.read_text(encoding="utf-8") + self.block).split())
        self.assertLessEqual(words, 700)

    def test_text_is_project_neutral(self):  # Q-003
        text = self.rule_text + self.block
        self.assertNotRegex(
            text, r"(?i)enterprise|marketing|mkit|ekit|побудь|pobud|algoinsight|/Users/|\.\./")
        # Правило описывает процесс, а не команды запуска конкретного проекта.
        self.assertNotIn("python3", self.rule_text)

    def test_block_uses_common_markers(self):
        self.assertTrue(self.block.startswith("<!-- ai-sdlc-toolkit:start -->\n"))
        self.assertTrue(self.block.endswith("<!-- ai-sdlc-toolkit:end -->\n"))
        self.assertIn("{{MAIN_RULE}}", self.block)


class ModeSwitchTests(LiteTestBase):
    def test_switch_equals_clean_install(self):
        for host in all_hosts():
            for source, target in (("full", "lite"), ("lite", "full")):
                with self.subTest(host=host, target=target):
                    self.reset()
                    self.ok("--host", host, "--mode", target)
                    clean = self.tree()
                    self.reset()
                    self.ok("--host", host, "--mode", source)
                    self.ok("--host", host, "--mode", target)
                    self.assertEqual(self.tree(), clean)
                    before = self.snapshot()
                    self.ok("--host", host)
                    self.assertEqual(self.snapshot(), before)

    def test_empty_directories_are_removed(self):
        self.ok()
        self.ok("--mode", "lite")
        neutral = self.repo / ".trae/ai-sdlc"
        self.assertEqual([p.name for p in neutral.iterdir()], ["manifest.json"])
        self.assertFalse((self.repo / ".trae/skills").exists())

    def test_manifest_without_mode_can_switch(self):
        self.ok()
        self.drop_mode()
        self.ok("--mode", "lite")
        self.assertFalse(self.rule("full").exists())

    def test_user_files_survive(self):
        self.ok("--with-ci")
        user = {
            ".archcore/work/note.md": "заметка\n",
            ".trae/rules/mine.md": "моё правило\n",
            ".trae/ai-sdlc/playbooks/mine.md": "мой плейбук\n",
            ".trae/skills/mine/SKILL.md": "мой навык\n",
        }
        for path, text in user.items():
            target = self.repo / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        ci = self.repo / ".github/workflows/ai-sdlc-gates.yml"
        ci_before = ci.read_bytes()
        self.ok("--mode", "lite")
        for path, text in user.items():
            self.assertEqual((self.repo / path).read_text(encoding="utf-8"), text)
        self.assertEqual(ci.read_bytes(), ci_before)

    def test_workflow_using_removed_tools_is_reported(self):
        self.ok("--with-ci")
        ci = self.repo / ".github/workflows/ai-sdlc-gates.yml"
        self.assertNotIn("Внимание: workflow", self.ok("--mode", "lite", "--dry-run").stdout)
        ci.write_text("jobs:\n  g:\n    steps:\n"
                      "      - run: python3 .trae/ai-sdlc/tools/docs-lint.py --repo .\n",
                      encoding="utf-8")
        result = self.ok("--mode", "lite")
        self.assertIn("Внимание: workflow .github/workflows/ai-sdlc-gates.yml", result.stdout)

    def test_mcp_keeps_user_values_and_drops_old_rule(self):
        self.ok("--host", "opencode")
        path = self.repo / "opencode.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["instructions"].append("docs/mine.md")
        data["theme"] = "dark"
        path.write_text(json.dumps(data), encoding="utf-8")
        self.ok("--host", "opencode", "--mode", "lite")
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["instructions"],
                         [".ai-sdlc/rules/ai-sdlc-lite.md", "docs/mine.md"])
        self.assertEqual(data["theme"], "dark")
        self.ok("--host", "opencode", "--mode", "full")
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["instructions"], [".ai-sdlc/rules/sdlc-core.md", "docs/mine.md"])

    def test_dry_run_lists_removals_only(self):
        self.ok()
        before = self.snapshot()
        artifacts = [a["path"] for a in self.manifest()["artifacts"] if a["kind"] == "copy"]
        result = self.ok("--mode", "lite", "--dry-run")
        self.assertEqual(self.snapshot(), before)
        removed = re.findall(r"(?m)^\[dry-run\] removed +(.+)$", result.stdout)
        self.assertEqual(sorted(Path(p).relative_to(self.repo.resolve()).as_posix()
                                for p in removed), sorted(artifacts))

    def test_interrupted_switch_is_repeatable(self):
        for source, target in (("full", "lite"), ("lite", "full")):
            with self.subTest(target=target):
                self.reset()
                self.ok("--mode", target)
                clean = self.tree()
                self.reset()
                self.ok("--mode", source)
                old_manifest = self.manifest_path().read_bytes()
                old_rule = self.rule(source).read_bytes()
                self.ok("--mode", target)
                # Остановка до манифеста: новые файлы на месте, часть старых удалена.
                self.manifest_path().write_bytes(old_manifest)
                self.rule(source).write_bytes(old_rule)
                self.ok("--mode", target)
                self.assertEqual(self.tree(), clean)

    def test_manifest_is_written_last(self):
        """Сбой удаления не должен оставить манифест нового режима."""
        if os.geteuid() == 0:
            self.skipTest("root игнорирует права каталога")
        self.ok()
        locked = self.repo / ".trae/ai-sdlc/tools"
        old_manifest = self.manifest_path().read_bytes()
        locked.chmod(0o555)
        try:
            result = self.bootstrap("--mode", "lite")
        finally:
            locked.chmod(0o755)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.manifest_path().read_bytes(), old_manifest)
        self.ok("--mode", "lite")
        self.assertEqual(self.manifest()["mode"], "lite")
        self.assertFalse(locked.exists())


class ModeRefusalTests(LiteTestBase):
    def test_full_only_flags(self):  # R-023
        for args in (("--profile", "algoinsight"), ("--with-ci",),
                     ("--baseline-target", "Newly available")):
            with self.subTest(args=args):
                self.refuse("--mode", "lite", *args, mentions=(args[0],))
        self.ok("--mode", "lite")
        self.refuse("--with-ci", mentions=("--with-ci",))

    def test_modified_file_blocks_switch(self):  # R-024
        self.ok()
        for name in ("rules/sdlc-core.md", "ai-sdlc/playbooks/web.md"):
            path = self.repo / ".trae" / name
            path.write_text(path.read_text(encoding="utf-8") + "\nправка\n", encoding="utf-8")
        self.refuse("--mode", "lite",
                    mentions=(".trae/rules/sdlc-core.md", ".trae/ai-sdlc/playbooks/web.md"))

    def test_unrecorded_main_rule(self):  # R-025
        for target, other in (("lite", "full"), ("full", "lite")):
            with self.subTest(target=target):
                self.reset()
                rule = self.rule(other)
                rule.parent.mkdir(parents=True)
                rule.write_text("моё правило\n", encoding="utf-8")
                self.refuse("--mode", target,
                            mentions=(rule.relative_to(self.repo).as_posix(),))

    def test_foreign_lite_rule_is_not_replaced(self):  # R-026
        rule = self.rule("lite")
        rule.parent.mkdir(parents=True)
        rule.write_text("моё правило\n", encoding="utf-8")
        self.refuse("--mode", "lite", mentions=(".trae/rules/ai-sdlc-lite.md",))

    def test_other_host_uses_other_mode(self):  # R-027, Q-004
        # codex и opencode делят один манифест, trae хранит свой.
        for first, second in (("codex", "opencode"), ("codex", "trae"), ("trae", "codex")):
            for mode, other in (("full", "lite"), ("lite", "full")):
                with self.subTest(first=first, second=second, mode=mode):
                    self.reset()
                    self.ok("--host", first, "--mode", mode)
                    self.refuse("--host", second, "--mode", other, mentions=(first,))

    def test_switch_with_two_hosts(self):  # R-027
        self.ok("--host", "codex")
        self.ok("--host", "opencode")
        self.refuse("--host", "codex", "--mode", "lite", mentions=("opencode",))

    def test_two_hosts_in_same_mode(self):
        self.ok("--host", "codex", "--mode", "lite")
        self.ok("--host", "opencode", "--mode", "lite")
        self.assertEqual(self.manifest("codex")["hosts"], ["codex", "opencode"])

    def test_profile_blocks_lite(self):  # R-028
        self.ok("--profile", "algoinsight")
        self.refuse("--mode", "lite", mentions=("algoinsight",))

    def test_broken_manifest_blocks_lite(self):  # Q-004: чужой режим неизвестен
        self.ok("--host", "codex")
        self.manifest_path("codex").write_text("{broken", encoding="utf-8")
        self.refuse("--host", "trae", "--mode", "lite", mentions=(".ai-sdlc/manifest.json",))

    def test_removal_stays_in_managed_directories(self):
        self.ok()
        victim = self.repo / "README.md"
        victim.write_text("мой файл\n", encoding="utf-8")
        outside = self.base / "outside.md"
        outside.write_text("мой файл\n", encoding="utf-8")
        digest = hashlib.sha256("мой файл\n".encode()).hexdigest()
        original = self.manifest()
        for path in ("README.md", "../outside.md", ".trae/rules/../../README.md", str(outside)):
            with self.subTest(path=path):
                data = json.loads(json.dumps(original))
                data["artifacts"].append(
                    {"path": path, "kind": "copy", "sha256": digest, "host": "trae"})
                self.manifest_path().write_text(json.dumps(data), encoding="utf-8")
                self.refuse("--mode", "lite", mentions=("manifest.json",))
        self.assertTrue(victim.is_file() and outside.is_file())

    def test_symlinked_file_blocks_switch(self):
        self.ok()
        path = self.repo / ".trae/ai-sdlc/playbooks/web.md"
        copy = self.repo / "web.md"
        path.rename(copy)
        path.symlink_to(copy)
        self.refuse("--mode", "lite", mentions=("симлинк",))
