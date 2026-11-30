"""Regressions round 16: индекс скиллов (skill-index.py, P6).

Инструмент read-only; все фикстуры-скиллы живут во временном репозитории.
"""

import json
import os
import sys

from test_regressions import KIT, TemporaryRepoTest, host_conf

INDEX = KIT / "template/tools/skill-index.py"


class SkillIndexTestBase(TemporaryRepoTest):
    def index(self, *args):
        return self.run_command([sys.executable, str(INDEX), "--repo", str(self.repo), *args])

    def report(self, *args):
        result = self.index("--json", *args)
        return result, json.loads(result.stdout)

    def skill(self, directory, body, frontmatter=None):
        """Создаёт скилл ``directory/SKILL.md`` и возвращает путь каталога."""
        path = self.repo / directory
        path.mkdir(parents=True, exist_ok=True)
        if frontmatter is None:
            text = body
        else:
            header = "\n".join(f"{key}: {value}" for key, value in frontmatter.items())
            text = f"---\n{header}\n---\n{body}"
        (path / "SKILL.md").write_text(text, encoding="utf-8")
        return path

    def entry(self, data, skill_id):
        return next(item for item in data["skills"] if item["id"] == skill_id)

    def findings(self, data, skill_id):
        return self.entry(data, skill_id)["findings"]


class SkillIndexCleanTests(SkillIndexTestBase):
    def test_installed_by_bootstrap(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        tools = self.repo / host_conf("trae")["HOST_NEUTRAL_ROOT"] / "tools"
        self.assertTrue((tools / "skill-index.py").is_file())

    def test_clean_install_has_no_recommendations(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        result = self.index("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("инвентарь чист", result.stdout)

    def test_json_shape_on_clean_install(self):
        self.assertEqual(self.bootstrap().returncode, 0)
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(data["schema"], "ai-sdlc.skill-index.v1")
        self.assertEqual(data["roots"], ["."])
        self.assertEqual(data["max_lines"], 500)
        self.assertEqual(data["inconclusive"], [])
        self.assertEqual(data["summary"]["skills"], 1)
        self.assertEqual(data["summary"]["by_recommendation"],
                         {"KEEP": 1, "REVIEW": 0, "MERGE_CANDIDATE": 0,
                          "REMOVE_CANDIDATE": 0})
        entry = self.entry(data, ".trae/skills/egm-review")
        self.assertEqual(entry["name"], "egm-review")
        self.assertIsNotNone(entry["description"])
        self.assertEqual(entry["findings"], [])
        self.assertEqual(entry["files"], 1)


class SkillIndexFindingTests(SkillIndexTestBase):
    def test_missing_frontmatter_is_review(self):
        self.skill("sk/no-header", "# Just a body\n")
        _, data = self.report()
        self.assertEqual(self.findings(data, "sk/no-header"), ["missing-frontmatter"])
        self.assertEqual(self.entry(data, "sk/no-header")["recommendation"], "REVIEW")
        self.assertEqual(self.entry(data, "sk/no-header")["name"], "no-header")

    def test_missing_description_is_review(self):
        self.skill("sk/no-desc", "# body\n", frontmatter={"name": "no-desc"})
        _, data = self.report()
        self.assertEqual(self.findings(data, "sk/no-desc"), ["missing-description"])

    def test_oversized_body_is_review(self):
        self.skill("sk/big", "# body\n" + "line\n" * 20,
                   frontmatter={"name": "big", "description": "d"})
        _, data = self.report("--max-lines", "5")
        self.assertEqual(self.findings(data, "sk/big"), ["oversized"])

    def test_empty_body_is_remove_candidate(self):
        self.skill("sk/stub", "\n", frontmatter={"name": "stub", "description": "d"})
        _, data = self.report()
        self.assertEqual(self.findings(data, "sk/stub"), ["stub"])
        self.assertEqual(self.entry(data, "sk/stub")["recommendation"], "REMOVE_CANDIDATE")

    def test_external_without_license_is_review(self):
        self.skill("sk/ext", "# body\n",
                   frontmatter={"name": "ext", "description": "d", "source": "https://x"})
        _, data = self.report()
        self.assertEqual(self.findings(data, "sk/ext"), ["unlicensed-external"])
        self.assertEqual(self.entry(data, "sk/ext")["source"], "https://x")

    def test_external_with_license_is_keep(self):
        self.skill("sk/ok", "# body\n",
                   frontmatter={"name": "ok", "description": "d", "source": "https://x",
                                "license": "MIT"})
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.findings(data, "sk/ok"), [])
        self.assertEqual(data["summary"]["external"], 1)
        self.assertEqual(data["summary"]["licensed"], 1)

    def test_duplicate_name_marks_both_as_merge_candidate(self):
        self.skill("sk/a", "# A\n", frontmatter={"name": "shared", "description": "d"})
        self.skill("sk/b", "# B\n", frontmatter={"name": "shared", "description": "d"})
        _, data = self.report()
        self.assertIn("duplicate-name", self.findings(data, "sk/a"))
        self.assertIn("duplicate-name", self.findings(data, "sk/b"))
        self.assertEqual(self.entry(data, "sk/a")["recommendation"], "MERGE_CANDIDATE")

    def test_duplicate_content_is_detected_without_same_name(self):
        # Без frontmatter имя берётся из каталога, поэтому имена разные, а SKILL.md — один.
        self.skill("sk/c", "# identical\n")
        self.skill("sk/d", "# identical\n")
        _, data = self.report()
        self.assertIn("duplicate-content", self.findings(data, "sk/c"))
        self.assertNotIn("duplicate-name", self.findings(data, "sk/c"))

    def test_nested_references_are_counted(self):
        path = self.skill("sk/refs", "# body\n",
                          frontmatter={"name": "refs", "description": "d"})
        (path / "references").mkdir()
        (path / "references/notes.md").write_text("notes\n", encoding="utf-8")
        _, data = self.report()
        self.assertEqual(self.entry(data, "sk/refs")["files"], 2)


class SkillIndexDiscoveryTests(SkillIndexTestBase):
    def test_build_directories_are_skipped(self):
        self.skill("node_modules/pkg", "# body\n", frontmatter={"name": "x", "description": "d"})
        self.skill("sk/kept", "# body\n", frontmatter={"name": "kept", "description": "d"})
        _, data = self.report()
        self.assertEqual([item["id"] for item in data["skills"]], ["sk/kept"])

    def test_hidden_skill_directories_are_traversed(self):
        self.skill(".agents/skills/hidden", "# body\n",
                   frontmatter={"name": "hidden", "description": "d"})
        _, data = self.report()
        self.assertEqual([item["id"] for item in data["skills"]],
                         [".agents/skills/hidden"])

    def test_explicit_path_restricts_scan(self):
        self.skill("sk/a", "# A\n", frontmatter={"name": "a", "description": "d"})
        self.skill("other/b", "# B\n", frontmatter={"name": "b", "description": "d"})
        result, data = self.report("--path", "sk")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(data["roots"], ["sk"])
        self.assertEqual([item["id"] for item in data["skills"]], ["sk/a"])

    def test_symlinked_skill_file_is_inconclusive(self):
        real = self.skill("sk/real", "# body\n",
                          frontmatter={"name": "real", "description": "d"})
        link = self.repo / "sk/link"
        link.mkdir()
        os.symlink(str(real / "SKILL.md"), str(link / "SKILL.md"))
        result, data = self.report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([item["id"] for item in data["skills"]], ["sk/real"])
        self.assertTrue(any("симлинк" in item for item in data["inconclusive"]))

    def test_symlinked_skill_directory_is_inconclusive(self):
        # A13: симлинк-каталог скилла не разворачивается, но фиксируется в inconclusive.
        self.skill("src/sk", "# body\n",
                   frontmatter={"name": "sk", "description": "d"})
        skills_dir = self.repo / ".claude/skills"
        skills_dir.mkdir(parents=True)
        os.symlink("../../src/sk", str(skills_dir / "linked"))
        result, data = self.report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([item["id"] for item in data["skills"]], ["src/sk"])
        self.assertTrue(any("симлинк-каталог" in item for item in data["inconclusive"]),
                        data["inconclusive"])

    def test_non_utf8_skill_is_inconclusive(self):
        path = self.repo / "sk/broken"
        path.mkdir(parents=True)
        (path / "SKILL.md").write_bytes(b"\xff\xfe\x00bad")
        result, data = self.report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(data["skills"], [])
        self.assertEqual(len(data["inconclusive"]), 1)

    def test_no_skills_is_not_an_error(self):
        result = self.index()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Скиллов нет", result.stdout)


class SkillIndexGateTests(SkillIndexTestBase):
    def test_advisory_returns_zero_on_review(self):
        self.skill("sk/a", "# body\n")
        result = self.index()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Advisory", result.stdout)

    def test_strict_returns_one_on_review(self):
        self.skill("sk/a", "# body\n")
        result = self.index("--strict")
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_strict_json_returns_one_on_review(self):
        self.skill("sk/a", "# body\n")
        result, data = self.report("--strict")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(data["summary"]["by_recommendation"]["REVIEW"], 1)

    def test_sorted_by_severity_then_id(self):
        self.skill("sk/keep", "# body\n",
                   frontmatter={"name": "keep", "description": "d"})
        self.skill("sk/zzz", "\n", frontmatter={"name": "zzz", "description": "d"})
        self.skill("sk/aaa", "# body\n")
        _, data = self.report()
        self.assertEqual([item["id"] for item in data["skills"]],
                         ["sk/zzz", "sk/aaa", "sk/keep"])


class SkillIndexInputTests(SkillIndexTestBase):
    def test_missing_path_is_input_error(self):
        result = self.index("--path", "nope")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn("не существует", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_path_outside_repo_is_input_error(self):
        outside = self.base / "outside"
        outside.mkdir()
        result = self.index("--path", str(outside))
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("вне репозитория", result.stderr)

    def test_file_path_is_input_error(self):
        (self.repo / "file.txt").write_text("x\n", encoding="utf-8")
        result = self.index("--path", "file.txt")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("не каталог", result.stderr)

    def test_symlink_path_is_refused(self):
        real = self.repo / "real"
        real.mkdir()
        os.symlink(str(real), str(self.repo / "linked"))
        result = self.index("--path", "linked")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("симлинк", result.stderr)

    def test_nonexistent_repo_is_input_error(self):
        result = self.run_command([sys.executable, str(INDEX),
                                   "--repo", str(self.base / "nope")])
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, "")

    def test_non_positive_max_lines_is_input_error(self):
        result = self.index("--max-lines", "0")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("положительным", result.stderr)
