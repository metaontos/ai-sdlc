"""Regressions round 14: классификация риска ревью (review-risk.py).

Инструмент read-only; git-диффы и явные пути живут во временной фикстуре.
"""

import json
import sys

from test_regressions import KIT, TemporaryRepoTest

RISK = KIT / "template/tools/review-risk.py"


class RiskTestBase(TemporaryRepoTest):
    def risk(self, *args, repo=None):
        return self.run_command([sys.executable, str(RISK),
                                 "--repo", str(repo or self.repo), *args])

    def git(self, *args):
        return self.run_command(["git", "-C", str(self.repo), *args])

    def write(self, relative, text):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def commit(self, message="baseline"):
        self.git("add", "-A")
        self.run_command(["git", "-C", str(self.repo), "-c", "user.email=t@t",
                          "-c", "user.name=t", "commit", "-qm", message])

    def baseline(self):
        self.write("README.md", "# repo\n")
        self.commit()

    def change(self, relative, text):
        """Пишет файл и ставит его в индекс, чтобы он попал в `git diff HEAD`."""
        path = self.write(relative, text)
        self.git("add", "-A")
        return path

    def report(self, *args):
        result = self.risk("--json", *args)
        return result, json.loads(result.stdout)

    def level_of(self, data, path):
        for item in data["changes"]:
            if item["path"] == path:
                return item["level"]
        self.fail(f"{path} отсутствует в отчёте: {data['changes']}")


class RiskPathTests(RiskTestBase):
    def test_migrations_are_critical(self):
        self.baseline()
        self.change("db/migrations/0007_add.sql", "CREATE TABLE t (id int);\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(self.level_of(data, "db/migrations/0007_add.sql"), "critical")
        self.assertEqual(data["summary"]["aggregate"], "critical")

    def test_secrets_file_is_critical(self):
        self.baseline()
        self.change(".env", "TOKEN=xxxxxxxx\n")
        _, data = self.report()
        self.assertEqual(self.level_of(data, ".env"), "critical")
        self.assertIn("secret-material", data["changes"][0]["signals"])

    def test_auth_surface_is_high(self):
        self.baseline()
        self.change("src/auth/login.py", "def login():\n    return True\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(self.level_of(data, "src/auth/login.py"), "high")

    def test_public_api_is_high(self):
        self.baseline()
        self.change("src/api/router.py", "ROUTES = {}\n")
        _, data = self.report()
        self.assertEqual(self.level_of(data, "src/api/router.py"), "high")

    def test_ordinary_source_is_medium(self):
        self.baseline()
        self.change("src/util.py", "def helper():\n    return 1\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.level_of(data, "src/util.py"), "medium")
        self.assertEqual(data["changes"][0]["signals"], ["source"])

    def test_docs_only_is_low(self):
        self.baseline()
        self.change("docs/guide.md", "# guide\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.level_of(data, "docs/guide.md"), "low")

    def test_tests_only_is_low(self):
        self.baseline()
        self.change("tests/test_widget.py", "def test_x():\n    assert True\n")
        _, data = self.report()
        self.assertEqual(self.level_of(data, "tests/test_widget.py"), "low")

    def test_governance_change_is_high(self):
        self.baseline()
        self.change("bootstrap.sh", "#!/bin/sh\nexit 0\n")
        _, data = self.report()
        self.assertEqual(self.level_of(data, "bootstrap.sh"), "high")

    def test_dependency_change_is_medium(self):
        self.baseline()
        self.change("package.json", '{"name": "x"}\n')
        _, data = self.report()
        self.assertEqual(self.level_of(data, "package.json"), "medium")


class RiskContentTests(RiskTestBase):
    def test_hardcoded_secret_in_added_line_is_critical(self):
        self.baseline()
        self.change("src/settings.py", 'API_KEY = "abcdef123456"\n')
        _, data = self.report()
        self.assertEqual(self.level_of(data, "src/settings.py"), "critical")
        self.assertIn("hardcoded-secret", data["changes"][0]["signals"])

    def test_destructive_sql_is_critical(self):
        self.baseline()
        self.change("db/cleanup.sql", "DROP TABLE users;\n")
        _, data = self.report()
        self.assertEqual(self.level_of(data, "db/cleanup.sql"), "critical")
        self.assertIn("destructive-sql", data["changes"][0]["signals"])

    def test_suppressed_check_is_medium_signal(self):
        self.baseline()
        self.change("src/util.py", "value = 1  # noqa\n")
        _, data = self.report()
        self.assertIn("suppressed-check", data["changes"][0]["signals"])
        self.assertEqual(data["changes"][0]["level"], "medium")

    def test_content_rule_reads_whole_file_in_path_mode(self):
        self.write("src/blob.py", 'SECRET = "topsecret99"\n')
        _, data = self.report("--path", "src/blob.py")
        self.assertEqual(data["changes"][0]["level"], "critical")


class RiskStatusTests(RiskTestBase):
    def test_deleted_file_keeps_path_risk(self):
        self.baseline()
        self.change("src/api/router.py", "ROUTES = {}\n")
        self.commit("add router")
        self.git("rm", "-q", "src/api/router.py")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        item = data["changes"][0]
        self.assertEqual(item["status"], "deleted")
        self.assertEqual(item["level"], "high")

    def test_rename_uses_new_path(self):
        self.baseline()
        self.change("src/migrations/old.sql", "SELECT 1;\n")
        self.commit("add sql")
        self.git("mv", "src/migrations/old.sql", "src/migrations/new.sql")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        paths = [item["path"] for item in data["changes"]]
        self.assertIn("src/migrations/new.sql", paths)

    def test_aggregate_is_max_over_files(self):
        self.baseline()
        self.change("docs/a.md", "# a\n")
        self.change("src/auth/session.py", "def f():\n    return 1\n")
        _, data = self.report()
        self.assertEqual(data["summary"]["aggregate"], "high")
        self.assertEqual(data["summary"]["by_level"]["low"], 1)
        self.assertEqual(data["summary"]["by_level"]["high"], 1)

    def test_changes_sorted_by_level_desc(self):
        self.baseline()
        self.change("docs/a.md", "# a\n")
        self.change("src/auth/session.py", "def f():\n    return 1\n")
        _, data = self.report()
        self.assertEqual(data["changes"][0]["level"], "high")
        self.assertEqual(data["changes"][-1]["level"], "low")


class RiskGateTests(RiskTestBase):
    def test_clean_repo_returns_zero(self):
        self.baseline()
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(data["changes"], [])
        self.assertEqual(data["summary"]["aggregate"], "low")

    def test_advisory_returns_zero_on_high_risk(self):
        self.baseline()
        self.change("src/api/router.py", "ROUTES = {}\n")
        result = self.risk()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Advisory", result.stdout)

    def test_strict_returns_one_at_threshold(self):
        self.baseline()
        self.change("src/api/router.py", "ROUTES = {}\n")
        result = self.risk("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("код 1", result.stdout)

    def test_fail_on_critical_ignores_high(self):
        self.baseline()
        self.change("src/api/router.py", "ROUTES = {}\n")
        result = self.risk("--strict", "--fail-on", "critical")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_fail_on_medium_trips_on_medium(self):
        self.baseline()
        self.change("src/util.py", "def helper():\n    return 1\n")
        result = self.risk("--strict", "--fail-on", "medium")
        self.assertEqual(result.returncode, 1, result.stdout)


class RiskUntrackedTests(RiskTestBase):
    """A02: неотслеживаемые файлы должны попадать в отчёт в режиме по умолчанию (BASE=HEAD)."""

    def test_untracked_env_is_critical(self):
        self.baseline()
        self.write(".env", 'API_KEY="sk-live-abcdef1234567890"\n')
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(self.level_of(data, ".env"), "critical")

    def test_untracked_drop_migration_is_critical(self):
        self.baseline()
        self.write("migrations/0001_drop.sql", "DROP TABLE users;\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        item = next(i for i in data["changes"] if i["path"] == "migrations/0001_drop.sql")
        self.assertEqual(item["status"], "added")
        self.assertIn("destructive-sql", item["signals"])

    def test_repo_without_commits_is_not_an_error(self):
        self.write("src/util.py", "def helper():\n    return 1\n")
        result, data = self.report()
        self.assertNotEqual(result.returncode, 2, result.stderr)
        self.assertEqual(data["source"], "git")
        self.assertEqual(self.level_of(data, "src/util.py"), "medium")

    def test_repo_without_commits_sees_secret(self):
        self.write(".env", 'TOKEN=xxxxxxxx\n')
        result, data = self.report("--strict")
        self.assertNotEqual(result.returncode, 2, result.stderr)
        self.assertEqual(self.level_of(data, ".env"), "critical")


class RiskQuotingTests(RiskTestBase):
    """A03: пути с не-ASCII и пробелами не должны экранироваться git."""

    def test_cyrillic_secret_path_is_critical(self):
        self.baseline()
        self.write("конфиг/.env", "TOKEN=xxxxxxxx\n")
        self.commit("add cyrillic env")
        self.change("конфиг/.env", 'password = "SuperSecret123456"\n')
        _, data = self.report()
        item = next(i for i in data["changes"] if i["path"] == "конфиг/.env")
        self.assertEqual(item["level"], "critical")
        self.assertIn("secret-material", item["signals"])

    def test_path_with_space_is_classified(self):
        self.baseline()
        self.change("src/my file.py", "def helper():\n    return 1\n")
        _, data = self.report()
        self.assertEqual(self.level_of(data, "src/my file.py"), "medium")


class RiskHeuristicTests(RiskTestBase):
    """A20: *.sql вне миграций — не critical; заголовки патча — только после diff --git."""

    def test_plain_sql_outside_migrations_is_medium(self):
        self.baseline()
        self.change("db/cleanup.sql", "SELECT 1;\n")
        _, data = self.report()
        self.assertEqual(self.level_of(data, "db/cleanup.sql"), "medium")

    def test_added_line_like_patch_header_does_not_switch_file(self):
        self.baseline()
        self.change("src/notes.py", 'x = 1\n++ b/other.py\nAPI_KEY = "abcdef123456"\n')
        _, data = self.report()
        self.assertEqual(self.level_of(data, "src/notes.py"), "critical")
        paths = [item["path"] for item in data["changes"]]
        self.assertNotIn("other.py", paths)


class RiskInputTests(RiskTestBase):
    def test_json_shape(self):
        self.baseline()
        self.change("src/util.py", "def helper():\n    return 1\n")
        result, data = self.report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(data["schema"], "ai-sdlc.review-risk.v1")
        self.assertEqual(data["source"], "git")
        self.assertEqual(set(data["summary"]["by_level"]),
                         {"low", "medium", "high", "critical"})

    def test_unknown_base_is_input_error(self):
        self.baseline()
        result = self.risk("--base", "does-not-exist")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)

    def test_non_git_directory_is_input_error(self):
        plain = self.base / "plain"
        plain.mkdir()
        result = self.risk(repo=plain)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_missing_path_is_input_error(self):
        result = self.risk("--path", "nope.py")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("не существует", result.stderr)

    def test_path_outside_repo_is_input_error(self):
        outside = self.base / "outside.py"
        outside.write_text("x = 1\n", encoding="utf-8")
        result = self.risk("--path", str(outside))
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("вне репозитория", result.stderr)

    def test_path_mode_ignores_git(self):
        self.baseline()
        self.change("src/util.py", "def helper():\n    return 1\n")
        _, data = self.report("--path", "src/util.py")
        self.assertEqual(data["source"], "paths")
        self.assertIsNone(data["base"])
        self.assertEqual(len(data["changes"]), 1)

    def test_installed_by_bootstrap(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        tool = self.repo / ".trae/ai-sdlc/tools/review-risk.py"
        self.assertTrue(tool.is_file())
