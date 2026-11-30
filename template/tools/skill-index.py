#!/usr/bin/env python3
"""skill-index.py — read-only индекс скиллов репозитория (advisory-инвентарь).

Идея инвентаря скиллов и рекомендаций перенята из `locus` (``locus.skill-inventory.v1``,
see DECISIONS D-k41): там каталог скиллов сопровождается аннотациями с рекомендациями
``KEEP``/``REVIEW``/``MERGE_CANDIDATE``/``REMOVE_CANDIDATE`` и полями провенанса
(источник/лицензия/атрибуция). У kit нет реестра скиллов, поэтому индекс **выводится из
файловой системы**: скилл — это каталог с файлом ``SKILL.md``.

Инструмент ничего не пишет и не меняет. По каждому найденному скиллу собираются факты
(имя и описание из frontmatter, признак внешнего провенанса, лицензия, размер, число
файлов, хэш ``SKILL.md``) и выводятся **advisory**-рекомендации по фиксированному списку
правил ``RULES``. Рекомендации — предложения, а не действие: инструмент не переименовывает
и не удаляет скиллы.

Уровни рекомендации (по возрастанию): ``KEEP`` → ``REVIEW`` → ``MERGE_CANDIDATE`` →
``REMOVE_CANDIDATE``. Берётся максимум по сработавшим правилам скилла. Кандидаты уровня
репозитория (дубликаты) помечают **все** скиллы-участники.

Использование:
    python3 skill-index.py --repo /abs/path/to/repo
    python3 skill-index.py --repo . --strict --json
    python3 skill-index.py --repo . --path .trae/skills

Коды возврата: ``0`` — отчёт (в том числе при рекомендациях без ``--strict`` и когда
скиллов нет); ``1`` — только при ``--strict`` и наличии хотя бы одной не-``KEEP``
рекомендации; ``2`` — ошибка аргументов/окружения.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import sys

# Имя файла-манифеста скилла: каталог с ним считается скиллом.
SKILL_FILE = "SKILL.md"
# Порядок уровней по возрастанию; он же порядок в отчёте и гейте.
RECOMMENDATIONS = ("KEEP", "REVIEW", "MERGE_CANDIDATE", "REMOVE_CANDIDATE")
RANK = {level: rank for rank, level in enumerate(RECOMMENDATIONS)}
DEFAULT_MAX_LINES = 500
# Каталоги, которые никогда не обходятся: служебные и артефакты сборки.
ALWAYS_SKIP = frozenset({".git", ".sdlc-backup-A"})
SKIP_DIRS = frozenset({"node_modules", "dist", "build", "coverage", "vendor", "target", "venv"})
# Ключ frontmatter с признаком внешнего провенанса (источник скилла вне репозитория).
PROVENANCE_KEYS = ("source", "origin", "upstream")
# Правила: (id, уровень, пояснение). Уровень — рекомендация при срабатывании правила.
RULES = (
    ("missing-frontmatter", "REVIEW", "нет frontmatter-шапки с именем/описанием"),
    ("missing-description", "REVIEW", "в frontmatter нет непустого `description`"),
    ("oversized", "REVIEW", "тело SKILL.md длиннее порога строк"),
    ("unlicensed-external", "REVIEW", "внешний скилл (есть source) без лицензии"),
    ("duplicate-name", "MERGE_CANDIDATE", "имя скилла совпадает с другим скиллом"),
    ("duplicate-content", "MERGE_CANDIDATE", "SKILL.md совпадает с другим скиллом"),
    ("stub", "REMOVE_CANDIDATE", "тело SKILL.md пустое — скилл-заглушка"),
)
RULE_LEVEL = {rule[0]: rule[1] for rule in RULES}


def unquote(value: str) -> str:
    """Снимает кавычки и хвостовой комментарий из значения frontmatter (упрощённо)."""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value.split(" #", 1)[0].strip()


def parse_frontmatter(text: str):
    """Возвращает ``(frontmatter, body)``; при отсутствии/незакрытии шапки — ``(None, text)``."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, text
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return None, text
    front = {}
    for line in lines[1:end]:
        if not line.strip() or line.startswith((" ", "\t", "#")):
            continue
        key, sep, value = line.partition(":")
        if sep:
            front[key.strip()] = unquote(value.strip())
    return front, "\n".join(lines[end + 1:])


def iter_skill_files(root: pathlib.Path):
    """Обходит ``root`` и отдаёт ``(path, inconclusive)`` для файлов ``SKILL.md``.

    Симлинки не разворачиваются: и симлинк-``SKILL.md``, и симлинк-**каталог** попадают
    в ``inconclusive`` (``os.walk(followlinks=False)`` не заходит в симлинк-каталог, но
    сам факт встречи фиксируется); служебные и сборочные каталоги пропускаются.
    """
    found = []
    inconclusive = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        kept = []
        for name in sorted(dirnames):
            if name in ALWAYS_SKIP or name in SKIP_DIRS:
                continue
            candidate = pathlib.Path(dirpath) / name
            if candidate.is_symlink():
                inconclusive.append(f"{candidate} (симлинк-каталог)")
                continue
            kept.append(name)
        dirnames[:] = kept
        if SKILL_FILE not in filenames:
            continue
        candidate = pathlib.Path(dirpath) / SKILL_FILE
        if candidate.is_symlink():
            inconclusive.append(f"{candidate} (симлинк)")
            continue
        found.append(candidate)
    return found, inconclusive


def count_files(directory: pathlib.Path, limit: int = 5000):
    """Считает обычные файлы внутри каталога скилла (без служебных/сборочных)."""
    total = 0
    for dirpath, dirnames, filenames in os.walk(directory, followlinks=False):
        dirnames[:] = [d for d in dirnames if d not in ALWAYS_SKIP and d not in SKIP_DIRS]
        total += len(filenames)
        if total > limit:
            return total
    return total


def read_skill(repo: pathlib.Path, path: pathlib.Path):
    """Собирает факты по одному скиллу; при ошибке чтения отдаёт ``(None, причина)``."""
    try:
        data = path.read_bytes()
    except OSError as exc:
        return None, f"{path} ({exc})"
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        return None, f"{path} ({exc})"
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    parsed, body = parse_frontmatter(normalized)
    directory = path.parent
    relative = path.relative_to(repo).as_posix()
    skill_id = directory.relative_to(repo).as_posix()
    front = parsed or {}
    provenance = next((front[k] for k in PROVENANCE_KEYS if front.get(k)), None)
    facts = {
        "id": skill_id,
        "path": relative,
        "name": front.get("name") or directory.name,
        "description": front.get("description") or None,
        "version": front.get("version") or None,
        "license": front.get("license") or None,
        "source": provenance or None,
        "frontmatter": parsed is not None,
        "bytes": len(data),
        "lines": len(normalized.split("\n")),
        "files": count_files(directory),
        "sha256": hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:12],
        "_body_empty": not body.strip(),
    }
    return facts, None


def findings_for(skill: dict, max_lines: int, name_counts: dict, content_counts: dict):
    """Список сработавших правил для одного скилла (детерминированный порядок)."""
    hits = []
    if not skill["frontmatter"]:
        hits.append("missing-frontmatter")
    elif not skill["description"]:
        hits.append("missing-description")
    if skill["lines"] > max_lines:
        hits.append("oversized")
    if skill["source"] and not skill["license"]:
        hits.append("unlicensed-external")
    if name_counts.get(skill["name"], 0) > 1:
        hits.append("duplicate-name")
    if content_counts.get(skill["sha256"], 0) > 1:
        hits.append("duplicate-content")
    if skill["_body_empty"]:
        hits.append("stub")
    return [rid for rid in (rule[0] for rule in RULES) if rid in hits]


def resolve_paths(repo: pathlib.Path, paths):
    """Проверяет явные корни: существуют, каталоги внутри репозитория, не симлинки."""
    roots = []
    for raw in paths:
        candidate = pathlib.PurePosixPath(raw)
        target = pathlib.Path(raw) if candidate.is_absolute() else repo / raw
        if target.is_symlink():
            raise ValueError(f"Путь — симлинк: {raw}")
        try:
            resolved = target.resolve()
            relative = resolved.relative_to(repo)
        except ValueError:
            raise ValueError(f"Путь вне репозитория: {raw}") from None
        if not target.exists():
            raise ValueError(f"Путь не существует: {raw}")
        if not target.is_dir():
            raise ValueError(f"Путь не каталог: {raw}")
        roots.append((relative.as_posix() or ".", target))
    return roots


def collect(repo: pathlib.Path, roots, max_lines: int):
    """Возвращает ``(skills, inconclusive)`` с фактами и рекомендациями."""
    raw = []
    inconclusive = []
    for _label, directory in roots:
        files, skipped = iter_skill_files(directory)
        inconclusive.extend(s for s in skipped)
        for path in files:
            facts, reason = read_skill(repo, path)
            if facts is None:
                inconclusive.append(reason)
                continue
            raw.append(facts)
    name_counts = {}
    content_counts = {}
    for facts in raw:
        name_counts[facts["name"]] = name_counts.get(facts["name"], 0) + 1
        content_counts[facts["sha256"]] = content_counts.get(facts["sha256"], 0) + 1
    seen = set()
    skills = []
    for facts in raw:
        if facts["id"] in seen:
            continue
        seen.add(facts["id"])
        hits = findings_for(facts, max_lines, name_counts, content_counts)
        level = max((RULE_LEVEL[rid] for rid in hits), key=lambda v: RANK[v], default="KEEP")
        entry = {k: v for k, v in facts.items() if not k.startswith("_")}
        entry["findings"] = hits
        entry["recommendation"] = level
        skills.append(entry)
    skills.sort(key=lambda item: (-RANK[item["recommendation"]], item["id"]))
    inconclusive.sort()
    return skills, inconclusive


def main(argv):
    parser = argparse.ArgumentParser(
        description="Read-only индекс скиллов репозитория (advisory-инвентарь).")
    parser.add_argument("--repo", required=True, help="абсолютный путь к целевому репозиторию")
    parser.add_argument("--path", action="append", default=None,
                        help="явный корень поиска скиллов (можно несколько); по умолчанию весь репозиторий")
    parser.add_argument("--max-lines", type=int, default=DEFAULT_MAX_LINES,
                        help=f"порог строк тела SKILL.md (по умолчанию {DEFAULT_MAX_LINES})")
    parser.add_argument("--strict", action="store_true",
                        help="код 1 при наличии рекомендации выше KEEP (для гейта CI)")
    parser.add_argument("--json", action="store_true", help="вывод отчёта в JSON")
    args = parser.parse_args(argv)

    try:
        repo = pathlib.Path(args.repo).resolve()
        if not repo.is_dir():
            raise ValueError(f"Каталог {repo} не существует.")
        if args.max_lines < 1:
            raise ValueError("--max-lines должен быть положительным.")
        if args.path:
            roots = resolve_paths(repo, args.path)
        else:
            roots = [(".", repo)]
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2

    skills, inconclusive = collect(repo, roots, args.max_lines)

    by_recommendation = {level: 0 for level in RECOMMENDATIONS}
    by_finding = {}
    for item in skills:
        by_recommendation[item["recommendation"]] += 1
        for rid in item["findings"]:
            by_finding[rid] = by_finding.get(rid, 0) + 1
    actionable = [item for item in skills if item["recommendation"] != "KEEP"]
    result = {
        "schema": "ai-sdlc.skill-index.v1",
        "repo": str(repo),
        "roots": [label for label, _ in roots],
        "max_lines": args.max_lines,
        "skills": skills,
        "inconclusive": inconclusive,
        "summary": {
            "skills": len(skills),
            "by_recommendation": by_recommendation,
            "by_finding": by_finding,
            "external": sum(1 for item in skills if item["source"]),
            "licensed": sum(1 for item in skills if item["license"]),
        },
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if args.strict and actionable else 0

    print(f"Репозиторий: {repo}")
    print(f"Корни:       {', '.join(label for label, _ in roots)}")
    print(f"Скиллов:     {len(skills)} (внешних: {result['summary']['external']}, "
          f"с лицензией: {result['summary']['licensed']})")
    if inconclusive:
        print(f"inconclusive: {len(inconclusive)} — {', '.join(inconclusive)}")

    print("\n== Индекс скиллов (advisory) ==")
    if skills:
        for item in skills:
            marks = f"  [{', '.join(item['findings'])}]" if item["findings"] else ""
            print(f"{item['recommendation']:<17} {item['id']}  "
                  f"name={item['name']}  files={item['files']}  lines={item['lines']}{marks}")
    else:
        print("скиллов не найдено")

    totals = ", ".join(f"{level}={by_recommendation[level]}" for level in RECOMMENDATIONS)
    print(f"\nитого: {totals}")
    print()
    if not skills:
        print("Скиллов нет — индексировать нечего.")
    elif actionable:
        print(f"Рекомендаций выше KEEP: {len(actionable)}. Это предложения, "
              "а не действие: ничего не переименовано и не удалено.")
        if args.strict:
            print("Найдены не-KEEP рекомендации: --strict вернул код 1.")
        else:
            print("Advisory: не блокирует — для гейта запусти с --strict.")
    else:
        print("Все скиллы KEEP — инвентарь чист.")
    return 1 if args.strict and actionable else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
