#!/usr/bin/env python3
"""review-risk.py — read-only классификация риска набора изменений (review gate).

Помогает выбрать **маршрут ревью** до merge: раскладывает изменённые файлы по уровням
риска ``low``/``medium``/``high``/``critical`` таксономии «последствия · охват ·
восстановление · неопределённость · полномочия» (перенято из `locus`, см. DECISIONS).
Уровень файла — **максимум** по сработавшим сигналам, уровень изменения — максимум по
файлам. Размер диффа риск не определяет (широкая правка документации остаётся ``low``).

Сигналы — фиксированные списки в самом инструменте:
  * ``PATH_RULES``    — совпадение по пути файла (миграции, секреты, публичный API,
    инфраструктура, governance-контур, зависимости, конфиги, конкурентность, тесты,
    документация, ассеты);
  * ``CONTENT_RULES`` — совпадение по **добавленным строкам** диффа (зашитый секрет,
    разрушающий SQL, подавление проверки).

Набор изменений берётся из git: ``git diff --name-status -M <BASE>`` (BASE по умолчанию
``HEAD`` — незакоммиченные и уже закоммиченные поверх BASE правки). Альтернативно можно
передать явные пути (``--path``): тогда контент-правила применяются к файлу целиком.

Инструмент **advisory** и ничего не пишет: ``0`` — отчёт (в том числе при риске без
``--strict``); ``1`` — только при ``--strict`` и достижении порога ``--fail-on``; ``2`` —
ошибка аргументов/окружения (нет git, неизвестный ref, путь вне репозитория).

Использование:
    python3 review-risk.py --repo /abs/path/to/repo
    python3 review-risk.py --repo . --base origin/main --strict --fail-on high
    python3 review-risk.py --repo . --json
    python3 review-risk.py --repo . --path src/api/router.py --path db/migrations/0007.sql
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

# Уровни риска по возрастанию. Порядок фиксирован — он же порядок в отчёте и гейте.
LEVELS = ("low", "medium", "high", "critical")
RANK = {level: rank for rank, level in enumerate(LEVELS)}
DEFAULT_FAIL_ON = "high"
DEFAULT_BASE = "HEAD"
# Разпознанные исходники: файл без сигнала, но с этим расширением — обычный код.
SOURCE_SUFFIXES = frozenset({
    ".py", ".pyi", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".vue", ".svelte",
    ".go", ".rs", ".java", ".kt", ".kts", ".scala", ".groovy", ".swift", ".m", ".mm",
    ".c", ".h", ".cc", ".cpp", ".hpp", ".cs", ".rb", ".php", ".lua", ".dart",
    ".ex", ".exs", ".erl", ".hs", ".clj", ".sh", ".bash", ".zsh", ".fish", ".ps1",
    ".sql", ".html", ".htm", ".css", ".scss", ".sass", ".less",
})
# (id, level, regex по posix-пути, пояснение). Уровень файла — максимум по совпавшим.
PATH_RULES = (
    ("secret-material", "critical",
     r"(^|/)(\.env(\..+)?|id_rsa|id_ed25519|credentials?|secrets?)(\.|/|$)|\.(pem|key|p12|pfx|jks)$",
     "материалы секретов (ключи, .env, credentials) — утечка необратима"),
    ("destructive-migration", "critical",
     r"(^|/)(migrations?|alembic|ddl)(/)|\.sql$|(^|/)schema\.(sql|prisma)$",
     "миграции данных/DDL — риск потери данных"),
    ("auth-surface", "high",
     r"(^|/)(auth|oauth|oidc|sso|permissions?|acl|rbac|crypto|cipher|session)s?(/|\.|_|-|$)",
     "аутентификация/права/криптография — широкая область отказа"),
    ("public-api", "high",
     r"(^|/)(api|public|openapi|contracts?)(/)|(^|/)index\.(ts|js|mjs)$|(^|/)__init__\.py$|\.(proto|graphql)$",
     "публичный API/контракт — влияние на потребителей"),
    ("infra-ci", "high",
     r"(^|/)(\.github/|\.gitlab-ci|ci/|deploy/|infra/|docker|terraform|k8s|helm|charts)|"
     r"(^|/)(Dockerfile|docker-compose\.ya?ml)$|\.tf$",
     "инфраструктура/CI/deploy — широкая область действия"),
    ("governance", "high",
     r"(^|/)(bootstrap\.sh|Makefile|AGENTS\.md|CLAUDE\.md|GEMINI\.md)$|(^|/)rules/|sdlc-|(^|/)tools/",
     "процесс/governance/инструменты контура — меняет сами правила"),
    ("dependencies", "medium",
     r"(^|/)(package(-lock)?\.json|requirements[^/]*\.txt|pyproject\.toml|go\.(mod|sum)|"
     r"Cargo\.(toml|lock)|Gemfile(\.lock)?|pom\.xml|build\.gradle(\.kts)?|composer\.(json|lock))$",
     "манифест/лок зависимостей — транзитивное влияние"),
    ("config", "medium",
     r"\.(ya?ml|toml|ini|cfg|conf|properties|json|env|xml)$",
     "конфигурация — влияет на окружение"),
    ("concurrency", "medium",
     r"(async|thread|queue|mutex|semaphore|worker|pool|scheduler|lock)",
     "конкурентность — недетерминированные отказы"),
    ("tests", "low",
     r"(^|/)(tests?|specs?|__tests__)(/|$)|(_test|\.test|\.spec)\.|(^|/)test_[^/]+$",
     "только тесты — локальное влияние"),
    ("docs", "low",
     r"\.(md|mdx|rst|adoc|txt)$|(^|/)(docs?|documentation)/",
     "только документация — локальное влияние"),
    ("assets", "low",
     r"\.(png|jpe?g|gif|svg|webp|ico|woff2?|ttf|otf|mp4|css|scss|sass|less)$",
     "ассеты/стили — локальное влияние"),
)
# (id, level, regex по добавленным строкам, пояснение).
CONTENT_RULES = (
    ("hardcoded-secret", "critical",
     r"(?i)(api[_-]?key|secret|passwd|password|access[_-]?token|auth[_-]?token|client[_-]?secret)"
     r"\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']|-----BEGIN [A-Z ]*PRIVATE KEY-----",
     "похоже на зашитый секрет — утечка необратима"),
    ("destructive-sql", "critical",
     r"(?i)\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE\s+TABLE|ALTER\s+TABLE\s+\S+\s+DROP\s+COLUMN)\b",
     "разрушающая SQL-операция — потеря данных"),
    ("suppressed-check", "medium",
     r"(?i)(#\s*noqa|#\s*type:\s*ignore|eslint-disable(?:-next-line)?|@ts-ignore|@ts-nocheck|"
     r"pytest\.mark\.skip|\bxfail\b)",
     "подавление проверки — маскирует скрытый дефект"),
)
# Файл без сработавших сигналов: код — консервативный `medium`, прочее — тоже `medium`
# (неизвестность не считается автоматически ни `low`, ни `critical`).
FALLBACK = {
    "source": ("medium", "распознанный исходник без явного сигнала"),
    "unclassified": ("medium", "нет распознанного сигнала — консервативная оценка"),
}
PATH_PATTERNS = [(rule[0], rule[1], re.compile(rule[2]), rule[3]) for rule in PATH_RULES]
CONTENT_PATTERNS = [(rule[0], rule[1], re.compile(rule[2]), rule[3]) for rule in CONTENT_RULES]
# Статус изменения в git (первая буква `--name-status`): A/M/D/R/C/T/U/X/B.
STATUS_LABELS = {"A": "added", "M": "modified", "D": "deleted", "R": "renamed",
                 "C": "copied", "T": "typechange", "B": "broken"}


def git(repo: pathlib.Path, *args: str):
    return subprocess.run(["git", "-C", str(repo), *args],
                          capture_output=True, text=True, check=False)


def parse_name_status(text: str):
    """Разбирает вывод ``git diff --name-status -M`` в список ``(status, path)``.

    Для переименований/копий (R/C) берётся **новый** путь — именно он существует на
    момент ревью. Некорректные строки молча пропускаются (защита от неожиданного формата).
    """
    entries = []
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        status = parts[0][:1]
        path = parts[2] if status in ("R", "C") and len(parts) >= 3 else parts[1]
        entries.append((status, path))
    return entries


def parse_added_lines(patch: str):
    """Собирает добавленные строки диффа по новому пути файла (``+++ b/<path>``)."""
    added: dict[str, list[str]] = {}
    current = None
    for line in patch.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
            added.setdefault(current, [])
        elif line.startswith("--- ") or line.startswith("+++ "):
            continue
        elif line.startswith("+") and current is not None:
            added[current].append(line[1:])
    return added


def collect_from_git(repo: pathlib.Path, base: str):
    """Возвращает ``(changes, content_by_path, inconclusive)`` для ``git diff BASE``."""
    names = git(repo, "diff", "--name-status", "-M", "--no-color", base)
    if names.returncode != 0:
        detail = names.stderr.strip() or "не удалось выполнить git diff"
        raise ValueError(f"git diff против {base!r} не удался: {detail}")
    entries = parse_name_status(names.stdout)
    patch = git(repo, "diff", "-M", "--no-color", "-U0", base)
    added = parse_added_lines(patch.stdout) if patch.returncode == 0 else {}
    changes = []
    inconclusive = []
    for status, path in entries:
        if status == "D":
            content = None  # файла больше нет: контент-правила неприменимы
        else:
            content = "\n".join(added.get(path, []))
        changes.append((status, path, content))
        if status != "D" and path not in added:
            inconclusive.append(path)
    return changes, inconclusive


def collect_from_paths(repo: pathlib.Path, paths):
    """Возвращает изменения по явным путям; контент читается целиком (advisory)."""
    changes = []
    inconclusive = []
    for raw in paths:
        candidate = pathlib.PurePosixPath(raw)
        target = (pathlib.Path(raw) if candidate.is_absolute() else repo / raw)
        try:
            relative = target.resolve().relative_to(repo).as_posix()
        except ValueError:
            raise ValueError(f"Путь вне репозитория: {raw}") from None
        if not target.exists():
            raise ValueError(f"Путь не существует: {raw}")
        if not target.is_file():
            raise ValueError(f"Путь не обычный файл: {raw}")
        try:
            content = target.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            content = None
            inconclusive.append(f"{relative} ({exc})")
        changes.append(("M", relative, content))
    return changes, inconclusive


def classify(path: str, content):
    """Возвращает ``(level, signals, reasons)`` для одного изменения."""
    hits = []
    for rid, level, pattern, detail in PATH_PATTERNS:
        if pattern.search(path):
            hits.append((rid, level, detail))
    if content:
        for rid, level, pattern, detail in CONTENT_PATTERNS:
            if pattern.search(content):
                hits.append((rid, level, detail))
    if not hits:
        key = "source" if pathlib.PurePosixPath(path).suffix.lower() in SOURCE_SUFFIXES \
            else "unclassified"
        hits.append((key, FALLBACK[key][0], FALLBACK[key][1]))
    level = max((hit[1] for hit in hits), key=lambda value: RANK[value])
    signals = [hit[0] for hit in hits]
    reasons = []
    for hit in hits:
        if hit[2] not in reasons:
            reasons.append(hit[2])
    return level, signals, reasons


def main(argv):
    parser = argparse.ArgumentParser(
        description="Read-only классификация риска набора изменений (маршрут ревью).")
    parser.add_argument("--repo", required=True, help="абсолютный путь к целевому репозиторию")
    parser.add_argument("--base", default=DEFAULT_BASE,
                        help=f"ref для git diff (по умолчанию {DEFAULT_BASE}: незакоммиченные/новые правки)")
    parser.add_argument("--path", action="append", default=None,
                        help="явный изменённый файл (можно несколько); отменяет git diff")
    parser.add_argument("--fail-on", choices=LEVELS, default=DEFAULT_FAIL_ON,
                        help=f"порог гейта при --strict (по умолчанию {DEFAULT_FAIL_ON})")
    parser.add_argument("--strict", action="store_true",
                        help="код 1 при достижении порога --fail-on (для гейта CI)")
    parser.add_argument("--json", action="store_true", help="вывод отчёта в JSON")
    args = parser.parse_args(argv)

    try:
        repo = pathlib.Path(args.repo).resolve()
        if not repo.is_dir():
            raise ValueError(f"Каталог {repo} не существует.")
        if args.path:
            source = "paths"
            changes, inconclusive = collect_from_paths(repo, args.path)
        else:
            source = "git"
            changes, inconclusive = collect_from_git(repo, args.base)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2

    results = []
    for status, path, content in changes:
        if pathlib.PurePosixPath(path).is_absolute() or ".." in pathlib.PurePosixPath(path).parts:
            continue  # защита: git не должен выдавать пути вне репозитория
        level, signals, reasons = classify(path, content)
        results.append({
            "path": path,
            "status": STATUS_LABELS.get(status, status),
            "level": level,
            "signals": signals,
            "reasons": reasons,
        })
    results.sort(key=lambda item: (-RANK[item["level"]], item["path"]))
    inconclusive.sort()

    by_level = {level: 0 for level in LEVELS}
    by_signal: dict[str, int] = {}
    for item in results:
        by_level[item["level"]] += 1
        for signal in item["signals"]:
            by_signal[signal] = by_signal.get(signal, 0) + 1
    aggregate = max((item["level"] for item in results), key=lambda v: RANK[v],
                    default="low")
    exceeded = RANK[aggregate] >= RANK[args.fail_on]
    result = {
        "schema": "ai-sdlc.review-risk.v1",
        "repo": str(repo),
        "source": source,
        "base": args.base if source == "git" else None,
        "changes": results,
        "inconclusive": inconclusive,
        "summary": {
            "changes": len(results),
            "by_level": by_level,
            "by_signal": by_signal,
            "aggregate": aggregate,
            "fail_on": args.fail_on,
            "exceeded": exceeded,
        },
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if args.strict and exceeded else 0

    print(f"Репозиторий: {repo}")
    if source == "git":
        print(f"База:        {args.base} (git diff --name-status -M)")
    else:
        print("Источник:    явные --path (контент читается целиком)")
    print(f"Изменений:   {len(results)}; агрегатный уровень: {aggregate}")
    if inconclusive:
        print(f"inconclusive (без добавленных строк): {len(inconclusive)} — "
              f"{', '.join(inconclusive)}")

    print("\n== Риск ревью (advisory) ==")
    if results:
        for item in results:
            signals = ", ".join(item["signals"])
            print(f"{item['level']:<8} {item['path']}  [{item['status']}]  {signals}")
    else:
        print("изменений нет")

    totals = ", ".join(f"{level}={by_level[level]}" for level in LEVELS)
    print(f"\nитого: {totals}")
    print()
    if not results:
        print("Изменений нет — классифицировать нечего.")
    elif exceeded:
        print(f"Агрегатный риск {aggregate} достигает порога {args.fail_on}.")
        if args.strict:
            print("Порог достигнут: --strict вернул код 1.")
        else:
            print("Advisory: порог не блокирует — для гейта запусти с --strict.")
    else:
        print(f"Агрегатный риск {aggregate} ниже порога {args.fail_on} — "
              "маршрут ревью пропорционален.")
    return 1 if args.strict and exceeded else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
