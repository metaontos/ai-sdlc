"""Regressions round 11: манифест управляемых артефактов и drift-проверка.

Все установки и правки живут в временном фикстуре; инструмент read-only.
"""

import json
import sys
from pathlib import Path

from test_regressions import KIT, TemporaryRepoTest, all_hosts, host_conf

DRIFT = KIT / "template/tools/toolkit-drift.py"


class DriftTestBase(TemporaryRepoTest):
    def drift(self, *args):
        return self.run_command([sys.executable, str(DRIFT), "--repo", str(self.repo), *args])

    def manifest(self, host="trae"):
        neutral = host_conf(host)["HOST_NEUTRAL_ROOT"]
        return self.repo / neutral / "manifest.json"

    def payload(self):
        return json.loads(self.manifest().read_text(encoding="utf-8"))

    def statuses(self, *args):
        result = self.drift("--json", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        return {entry["path"]: entry["status"] for entry in data["artifacts"]}, data


class ManifestTests(DriftTestBase):
    def test_manifest_is_written_and_repo_is_clean(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        data = self.payload()
        self.assertEqual(data["schema"], 2)
        self.assertEqual(data["host"], "trae")
        self.assertEqual(data["hosts"], ["trae"])
        self.assertTrue(data["kit_version"])
        # Артефакты помечены хостом-владельцем (для слияния по host).
        self.assertTrue(all(entry["host"] == "trae" for entry in data["artifacts"]))
        self.assertEqual(data["neutral_root"], ".trae/ai-sdlc")
        self.assertGreater(len(data["artifacts"]), 10)
        # Манифест не перечисляет себя и детерминирован по ключам.
        self.assertNotIn(".trae/ai-sdlc/manifest.json",
                         {entry["path"] for entry in data["artifacts"]})
        self.assertEqual(list(data), sorted(data))
        result = self.drift("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("дрейфа нет", result.stdout)

    def test_manifest_records_both_artifact_kinds(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        kinds = {entry["kind"] for entry in self.payload()["artifacts"]}
        self.assertEqual(kinds, {"copy", "managed-block"})
        agents = next(e for e in self.payload()["artifacts"] if e["path"] == "AGENTS.md")
        self.assertEqual(agents["kind"], "managed-block")
        self.assertEqual(agents["start"], "<!-- ai-sdlc-toolkit:start -->")
        self.assertEqual(agents["end"], "<!-- ai-sdlc-toolkit:end -->")

    def test_repeated_bootstrap_keeps_manifest_stable(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        before = self.manifest().read_bytes()
        self.assertEqual(self.bootstrap().returncode, 0)
        self.assertEqual(self.manifest().read_bytes(), before)

    def test_missing_manifest_is_input_error(self):
        (self.repo / "AGENTS.md").write_text("user\n")
        result = self.drift()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn("manifest", result.stderr.lower())
        self.assertNotIn("Traceback", result.stderr)

    def test_invalid_manifest_json_is_input_error(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        self.manifest().write_text("{broken", encoding="utf-8")
        result = self.drift()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)


class DriftDetectionTests(DriftTestBase):
    def test_edited_copy_artifact_is_drift(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        playbook = self.repo / ".trae/ai-sdlc/playbooks/python.md"
        playbook.write_text(playbook.read_text(encoding="utf-8") + "\nmanual edit\n")
        statuses, _ = self.statuses()
        self.assertEqual(statuses[".trae/ai-sdlc/playbooks/python.md"], "drift")
        strict = self.drift("--strict")
        self.assertEqual(strict.returncode, 1, strict.stdout)

    def test_deleted_copy_artifact_is_missing(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        (self.repo / ".trae/ai-sdlc/contracts/README.md").unlink()
        statuses, _ = self.statuses()
        self.assertEqual(statuses[".trae/ai-sdlc/contracts/README.md"], "missing")
        self.assertEqual(self.drift("--strict").returncode, 1)

    def test_edit_inside_managed_block_is_drift(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        agents = self.repo / "AGENTS.md"
        agents.write_text(agents.read_text(encoding="utf-8").replace(
            "AI-SDLC (управляемый блок)", "AI-SDLC (правка вручную)"))
        statuses, _ = self.statuses()
        self.assertEqual(statuses["AGENTS.md"], "drift")
        self.assertEqual(self.drift("--strict").returncode, 1)

    def test_removed_managed_block_is_missing_block(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        (self.repo / "AGENTS.md").write_text("# User instructions only\n")
        statuses, _ = self.statuses()
        self.assertEqual(statuses["AGENTS.md"], "missing-block")
        self.assertEqual(self.drift("--strict").returncode, 1)

    def test_edit_outside_managed_block_is_not_drift(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        agents = self.repo / "AGENTS.md"
        agents.write_text(agents.read_text(encoding="utf-8") + "\n## Мои заметки\nuser\n")
        statuses, data = self.statuses()
        self.assertEqual(statuses["AGENTS.md"], "ok")
        self.assertEqual(data["summary"]["drift"], 0)
        self.assertEqual(self.drift("--strict").returncode, 0)

    def test_extra_file_in_managed_dir_is_advisory_untracked(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        (self.repo / ".trae/ai-sdlc/playbooks/custom.md").write_text("custom\n")
        statuses, data = self.statuses()
        self.assertIn(".trae/ai-sdlc/playbooks/custom.md", data["untracked"])
        # untracked — advisory: строгий код остаётся 0, дрейфа нет.
        self.assertEqual(self.drift("--strict").returncode, 0)


class DriftPortabilityTests(DriftTestBase):
    def test_every_host_manifest_round_trips(self):
        for host in all_hosts():
            with self.subTest(host=host):
                # Свежий репозиторий на каждый хост: в одном репо жил бы один манифест
                # (один хост), а авто-обнаружение по нескольким корням неоднозначно.
                repo = self.base / f"repo-{host}"
                repo.mkdir()
                self.run_command(["git", "init", "-q", str(repo)])
                result = self.run_command([str(KIT / "bootstrap.sh"),
                                           "--repo", str(repo), "--host", host])
                self.assertEqual(result.returncode, 0, result.stderr)
                neutral = host_conf(host)["HOST_NEUTRAL_ROOT"]
                self.assertTrue((repo / neutral / "manifest.json").is_file())
                check = self.run_command([sys.executable, str(DRIFT),
                                          "--repo", str(repo), "--strict"])
                self.assertEqual(check.returncode, 0, check.stdout)

    def test_multiple_manifests_require_explicit_choice(self):
        # Два хоста в одном репозитории → авто-обнаружение неоднозначно.
        self.assertEqual(self.bootstrap("--host", "trae").returncode, 0)
        self.assertEqual(self.bootstrap("--host", "claude").returncode, 0)
        result = self.drift()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("--manifest", result.stderr)

    def test_explicit_manifest_disambiguates(self):
        self.assertEqual(self.bootstrap("--host", "trae").returncode, 0)
        self.assertEqual(self.bootstrap("--host", "claude").returncode, 0)
        explicit = host_conf("claude")["HOST_NEUTRAL_ROOT"] + "/manifest.json"
        result = self.drift("--manifest", explicit, "--strict")
        self.assertEqual(result.returncode, 0, result.stdout)


class MultiHostManifestTests(DriftTestBase):
    def test_shared_neutral_root_merges_manifests_by_host(self):
        # codex и gemini делят нейтральный корень `.ai-sdlc`: apply второго хоста
        # не должен терять артефакты первого (A06).
        self.assertEqual(self.bootstrap("--host", "codex").returncode, 0)
        self.assertEqual(self.bootstrap("--host", "gemini").returncode, 0)
        path = self.repo / ".ai-sdlc/manifest.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["hosts"], ["codex", "gemini"])
        paths = {entry["path"] for entry in data["artifacts"]}
        self.assertIn("AGENTS.md", paths)   # уникален для codex
        self.assertIn("GEMINI.md", paths)   # уникален для gemini
        # Подмена артефакта ПЕРВОГО хоста видна drift'у после apply второго.
        agents = self.repo / "AGENTS.md"
        agents.write_text(agents.read_text(encoding="utf-8").replace(
            "AI-SDLC (управляемый блок)", "AI-SDLC (HACKED)"))
        result = self.drift("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("AGENTS.md", result.stdout)

    def test_repeated_two_host_apply_is_stable(self):
        for host in ("codex", "gemini"):
            self.assertEqual(self.bootstrap("--host", host).returncode, 0)
        path = self.repo / ".ai-sdlc/manifest.json"
        before = path.read_bytes()
        for host in ("codex", "gemini"):
            self.assertEqual(self.bootstrap("--host", host).returncode, 0)
        self.assertEqual(path.read_bytes(), before)
