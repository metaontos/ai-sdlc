"""Regressions round 12: ratchet структурного долга (debt-ratchet.py).

По умолчанию инструмент read-only; запись бюджета — только явным `--write-budget`
и только вниз. Все установки и правки живут во временной фикстуре.
"""

import json
import os
import stat
import sys

from test_regressions import KIT, TemporaryRepoTest, all_hosts, host_conf

DEBT = KIT / "template/tools/debt-ratchet.py"
DRIFT = KIT / "template/tools/toolkit-drift.py"


class DebtTestBase(TemporaryRepoTest):
    def debt(self, *args):
        return self.run_command([sys.executable, str(DEBT), "--repo", str(self.repo), *args])

    def debt_in(self, repo, *args):
        return self.run_command([sys.executable, str(DEBT), "--repo", str(repo), *args])

    def budget(self, host="trae"):
        neutral = host_conf(host)["HOST_NEUTRAL_ROOT"]
        return self.repo / neutral / "debt-budget.json"

    def payload(self, host="trae"):
        return json.loads(self.budget(host).read_text(encoding="utf-8"))

    def source(self, name="app.py", markers=0):
        """Пишет исходник с заданным числом меток долга (`# TODO …`)."""
        text = "".join(f"# TODO marker {i}\n" for i in range(markers)) or "x = 1\n"
        (self.repo / name).write_text(text, encoding="utf-8")


class DebtReportTests(DebtTestBase):
    def test_no_budget_is_advisory_and_clean(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=2)
        result = self.debt("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Бюджет не задан", result.stdout)

    def test_report_json_shape_without_budget(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=1)
        result = self.debt("--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "no-budget")
        self.assertIsNone(data["budget"])
        self.assertEqual(data["current"]["debt-marker"], 1)
        self.assertEqual(data["current"]["total"], 1)

    def test_write_budget_creates_budget_file(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=2)
        result = self.debt("--write-budget")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = self.payload()
        self.assertEqual(data["schema"], 1)
        self.assertEqual(data["metric"], "ai-sdlc-debt")
        self.assertEqual(data["max_lines"], 400)
        self.assertEqual(data["budget"], {"oversized-file": 0, "debt-marker": 2})
        self.assertEqual(data["total"], 2)
        # Детерминированная сериализация (sort_keys) и завершающий перевод строки.
        self.assertTrue(self.budget().read_text(encoding="utf-8").endswith("\n"))

    def test_repeated_write_budget_is_idempotent(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=2)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        before = self.budget().read_bytes()
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        self.assertEqual(self.budget().read_bytes(), before)

    def test_write_budget_leaves_no_temp_files(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=1)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        leftovers = list(self.repo.rglob(".debt-budget-*.tmp"))
        self.assertEqual(leftovers, [])

    def test_growth_blocks_only_under_strict(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        self.source(markers=3)
        advisory = self.debt("--json")
        self.assertEqual(advisory.returncode, 0, advisory.stderr)
        data = json.loads(advisory.stdout)
        self.assertEqual(data["status"], "growth")
        self.assertIn("debt-marker", data["exceeded"])
        self.assertEqual(data["delta"]["debt-marker"], 3)
        strict = self.debt("--strict")
        self.assertEqual(strict.returncode, 1, strict.stdout)

    def test_ratchet_never_raises_budget(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=2)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        # Рост не поднимает бюджет: min(2, 4) = 2.
        self.source(markers=4)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        self.assertEqual(self.payload()["budget"]["debt-marker"], 2)

    def test_ratchet_lowers_then_blocks_regrowth(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=2)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        # Снижение защёлкивается.
        self.source(markers=0)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        self.assertEqual(self.payload()["budget"]["debt-marker"], 0)
        # Повторный рост сверх защёлкнутого уровня снова блокирует гейт.
        self.source(markers=1)
        self.assertEqual(self.debt("--strict").returncode, 1)

    def test_only_source_markers_counted(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        (self.repo / "README.md").write_text("TODO: оформить\n")
        (self.repo / "notes.txt").write_text("TODO: заметка\n")
        (self.repo / ".hidden").mkdir()
        (self.repo / ".hidden/hidden.py").write_text("# TODO hidden\n")
        (self.repo / "node_modules").mkdir()
        (self.repo / "node_modules/vendor.py").write_text("# TODO vendor\n")
        self.source(markers=1)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        # Учитывается только app.py: документы, скрытые и vendor-каталоги не в счёт.
        self.assertEqual(self.payload()["budget"]["debt-marker"], 1)

    def test_threshold_mismatch_is_flagged(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=1)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        result = self.debt("--max-lines", "50", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["max_lines"], 50)
        self.assertTrue(data["threshold_mismatch"])

    def test_invalid_budget_is_input_error(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.budget().write_text("{broken", encoding="utf-8")
        result = self.debt()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn("бюджет", result.stderr.lower())
        self.assertNotIn("Traceback", result.stderr)

    def test_write_without_neutral_root_is_input_error(self):
        # Голый репозиторий: нет ни бюджета, ни нейтрального каталога — писать некуда.
        self.source(markers=1)
        result = self.debt("--write-budget")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn("--budget", result.stderr)
        self.assertFalse(self.budget().exists())

    def test_symlink_budget_write_is_refused(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=1)
        target = self.repo / "real-budget.json"
        target.write_text("{}\n", encoding="utf-8")
        os.symlink(str(target), str(self.budget()))
        result = self.debt("--write-budget")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("симлинк", result.stderr)
        self.assertEqual(target.read_text(encoding="utf-8"), "{}\n")

    def test_budget_is_not_a_managed_artifact(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=2)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        manifest = json.loads(
            (self.repo / ".trae/ai-sdlc/manifest.json").read_text(encoding="utf-8"))
        paths = {entry["path"] for entry in manifest["artifacts"]}
        self.assertNotIn(".trae/ai-sdlc/debt-budget.json", paths)
        # Дрейф управляемого контента не затронут: бюджет вне манифеста.
        check = self.run_command([sys.executable, str(DRIFT),
                                  "--repo", str(self.repo), "--strict"])
        self.assertEqual(check.returncode, 0, check.stdout)


class DebtThresholdTests(DebtTestBase):
    """A04/A05: права записанного бюджета и порог, унаследованный из бюджета."""

    def test_written_budget_is_world_readable(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=1)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        mode = stat.S_IMODE(self.budget().stat().st_mode)
        self.assertEqual(mode, 0o644)

    def test_threshold_defaults_from_budget(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        for name in ("a", "b"):
            (self.repo / f"{name}.py").write_text("x = 1\n" * 10, encoding="utf-8")
        self.assertEqual(self.debt("--write-budget", "--max-lines", "5").returncode, 0)
        self.assertEqual(self.payload()["max_lines"], 5)
        self.assertEqual(self.payload()["budget"]["oversized-file"], 2)
        # Без явного --max-lines порог берётся из бюджета (5), а не из константы 400.
        data = json.loads(self.debt("--json").stdout)
        self.assertEqual(data["max_lines"], 5)
        # Две новые крупные (10 строк) файла — рост виден только при пороге из бюджета.
        for name in ("c", "d"):
            (self.repo / f"{name}.py").write_text("x = 1\n" * 10, encoding="utf-8")
        result = self.debt("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("oversized-file", result.stdout)

    def test_explicit_threshold_mismatch_blocks_strict(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=1)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        result = self.debt("--strict", "--max-lines", "50")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("расходится", result.stdout)

    def test_write_budget_with_other_threshold_is_refused(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.source(markers=1)
        self.assertEqual(self.debt("--write-budget").returncode, 0)
        before = self.budget().read_bytes()
        result = self.debt("--write-budget", "--max-lines", "50")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn("порог", result.stderr)
        self.assertEqual(self.budget().read_bytes(), before)


class DebtPortabilityTests(DebtTestBase):
    def test_every_host_writes_budget_to_neutral_root(self):
        for host in all_hosts():
            with self.subTest(host=host):
                repo = self.base / f"debt-{host}"
                repo.mkdir()
                self.run_command(["git", "init", "-q", str(repo)])
                applied = self.run_command([str(KIT / "bootstrap.sh"),
                                            "--repo", str(repo), "--host", host])
                self.assertEqual(applied.returncode, 0, applied.stderr)
                (repo / "app.py").write_text("# TODO x\n", encoding="utf-8")
                written = self.debt_in(repo, "--write-budget")
                self.assertEqual(written.returncode, 0, written.stderr)
                neutral = host_conf(host)["HOST_NEUTRAL_ROOT"]
                budget = repo / neutral / "debt-budget.json"
                self.assertTrue(budget.is_file())
                data = json.loads(budget.read_text(encoding="utf-8"))
                self.assertEqual(data["budget"]["debt-marker"], 1)
                check = self.debt_in(repo, "--strict")
                self.assertEqual(check.returncode, 0, check.stdout)
