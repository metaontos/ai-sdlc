"""Regressions round 15: golden/differential-фикстуры портируемости хостов (P5).

Идея перенята из `locus` (differential/golden-фикстуры, см. D-k40): эталонная
(«golden») раскладка каждого хоста и матрица эквивалентности зафиксированы в
``tests/fixtures/``. Тест применяет ``bootstrap.sh`` во временном репозитории и
сравнивает **наблюдаемую** раскладку с эталоном.

Раскладка нормализуется: пути берутся относительно репозитория в POSIX-виде и
сортируются; машино-зависимые артефакты (``.git``, ``.sdlc-backup-A``) исключаются,
поэтому фикстура переносима между машинами. Факты хоста (нейтральный корень,
каталоги правил/skill, агентский файл, режим и путь MCP) фиксируются в эталоне как
**замороженные ожидания** и сверяются с живым ``host.conf``: изменение адаптера
требует осознанного обновления фикстуры.

Differential-часть: матрица эквивалентности утверждает, что канонический набор
(``playbooks``/``agents``/``spec-package``/``contracts``/``context``/``metrics``/
``hosts``/``tools``/``manifest.json``) одинаков по составу у всех хостов; правительственный
подкаталог ``rules/`` присутствует в нейтральном корне тогда и только тогда, когда
``HOST_RULES_DIR`` лежит внутри ``HOST_NEUTRAL_ROOT``.

Обновление эталонов (после намеренного изменения раскладки/адаптера):
    AI_SDLC_UPDATE_FIXTURES=1 python3 -m unittest discover -s tests -p 'test_round15_*.py'
"""

import json
import os
from pathlib import Path

from test_regressions import KIT, TemporaryRepoTest, all_hosts, host_conf

FIXTURES = Path(__file__).resolve().parent / "fixtures"
LAYOUT_FIXTURE = FIXTURES / "host-layout.json"
EQUIVALENCE_FIXTURE = FIXTURES / "host-equivalence.json"
LAYOUT_SCHEMA = "ai-sdlc.host-layout.v1"
EQUIVALENCE_SCHEMA = "ai-sdlc.host-equivalence.v1"
# Машино-зависимые каталоги верхнего уровня: их нет в эталонной раскладке.
EXCLUDED_TOP = (".git", ".sdlc-backup-A")
# Факты адаптера хоста: базовое имя ключа в host.conf — ``HOST_<KEY.upper()>``.
FACT_KEYS = ("neutral_root", "rules_dir", "skills_dir", "agents_file", "mcp_mode", "mcp_path")
RULES_SUBDIR = "rules"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class HostLayoutTestBase(TemporaryRepoTest):
    def install(self, host):
        """Применяет bootstrap для одного хоста в отдельном временном репозитории."""
        repo = self.base / f"layout-{host}"
        repo.mkdir()
        self.run_command(["git", "init", "-q", str(repo)])
        applied = self.run_command([str(KIT / "bootstrap.sh"),
                                    "--repo", str(repo), "--host", host])
        self.assertEqual(applied.returncode, 0, applied.stderr)
        return repo

    def observed_paths(self, repo):
        """Нормализованный список установленных файлов (POSIX, отсортирован)."""
        paths = []
        for path in repo.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(repo)
            if rel.parts[0] in EXCLUDED_TOP:
                continue
            paths.append(rel.as_posix())
        return sorted(paths)

    def observe(self, host):
        """Наблюдаемая раскладка хоста: факты адаптера + нормализованные пути."""
        conf = host_conf(host)
        facts = {key: conf.get(f"HOST_{key.upper()}", "") for key in FACT_KEYS}
        return {**facts, "paths": self.observed_paths(self.install(host))}

    def canonical_paths(self, observation):
        """Канонический набор относительно нейтрального корня (без ``rules/``)."""
        prefix = observation["neutral_root"] + "/"
        canonical = []
        for path in observation["paths"]:
            if not path.startswith(prefix):
                continue
            rel = path[len(prefix):]
            if not rel.startswith(RULES_SUBDIR + "/"):
                canonical.append(rel)
        return sorted(canonical)

    def rules_inside(self, observation):
        """Есть ли ``rules/`` внутри нейтрального корня этого хоста."""
        prefix = observation["neutral_root"] + "/" + RULES_SUBDIR + "/"
        return any(path.startswith(prefix) for path in observation["paths"])

    def write_fixtures(self, observed, equivalence):
        FIXTURES.mkdir(parents=True, exist_ok=True)
        payload = {"schema": LAYOUT_SCHEMA, "hosts": observed}
        LAYOUT_FIXTURE.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        EQUIVALENCE_FIXTURE.write_text(
            json.dumps(equivalence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class HostGoldenTests(HostLayoutTestBase):
    def test_fixture_contains_every_registry_host(self):
        self.assertTrue(LAYOUT_FIXTURE.is_file(), "нет эталонной раскладки — обнови фикстуры")
        self.assertEqual(set(load(LAYOUT_FIXTURE)["hosts"]), set(all_hosts()))

    def test_layouts_match_golden_and_equivalence(self):
        observed = {host: self.observe(host) for host in all_hosts()}
        golden = load(LAYOUT_FIXTURE)["hosts"]
        equivalence = load(EQUIVALENCE_FIXTURE)
        self.assertEqual(equivalence["schema"], EQUIVALENCE_SCHEMA)
        self.assertEqual(equivalence["host_specific_keys"], list(FACT_KEYS))
        self.assertEqual(equivalence["rules_subdir"], RULES_SUBDIR)

        for host in all_hosts():
            with self.subTest(host=host):
                self.assertEqual(observed[host], golden[host])
                # Differential: канонический набор одинаков по составу у всех хостов.
                self.assertEqual(self.canonical_paths(observed[host]),
                                 equivalence["canonical_paths"])
                # Правительственный каталог лежит в нейтральном корне тогда и только
                # тогда, когда HOST_RULES_DIR — подкаталог HOST_NEUTRAL_ROOT.
                expected_inside = (observed[host]["rules_dir"]
                                   == observed[host]["neutral_root"] + "/" + RULES_SUBDIR)
                self.assertEqual(self.rules_inside(observed[host]), expected_inside)


class HostFixtureUpdateTests(HostLayoutTestBase):
    def test_update_fixtures_when_requested(self):
        if not os.environ.get("AI_SDLC_UPDATE_FIXTURES"):
            self.skipTest("регенерация только при AI_SDLC_UPDATE_FIXTURES=1")
        observed = {host: self.observe(host) for host in all_hosts()}
        reference = observed[all_hosts()[0]]
        equivalence = {
            "schema": EQUIVALENCE_SCHEMA,
            "host_specific_keys": list(FACT_KEYS),
            "rules_subdir": RULES_SUBDIR,
            "canonical_paths": self.canonical_paths(reference),
        }
        self.write_fixtures(observed, equivalence)
