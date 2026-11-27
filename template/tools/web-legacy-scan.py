#!/usr/bin/env python3
"""web-legacy-scan.py — read-only advisory-скан legacy-практик в web-коде.

Просматривает исходники web-проекта (HTML/JS/TS/CSS и SFC-компоненты) и сообщает
о найденных legacy-практиках по фиксированному списку признаков (RULES ниже).
Инструмент **advisory**: он ничего не пишет и **не блокирует** сборку — отчёт
возвращает код `0`, код `2` означает только ошибку аргументов/окружения.

Использование:
    python3 web-legacy-scan.py --repo /abs/path/to/repo
    python3 web-legacy-scan.py --repo . --path src --path public --json

Нечитаемые артефакты помечаются как `inconclusive`, скан продолжается.
Целевой Baseline контура задаётся отдельно — см. playbooks/web.md.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys

# Список legacy-признаков: (id, категория, regex, подсказка).
# Это advisory-эвристики (BCP 14: рекомендация), а не нормативный запрет.
RULES = (
    ("legacy-dom-write", "js", re.compile(r"\bdocument\s*\.\s*write\s*\("),
     "document.write устарел; используй DOM API или шаблонизацию."),
    ("legacy-xhr", "js", re.compile(r"\bXMLHttpRequest\b"),
     "XMLHttpRequest — legacy; предпочтительнее fetch()."),
    ("legacy-sync-xhr", "js", re.compile(r"\.open\s*\([^)]*,\s*[^,)]*,\s*false\s*\)"),
     "Синхронный XHR блокирует поток; используй асинхронный запрос."),
    ("legacy-var", "js", re.compile(r"(?:^|[;{}\s])var\s+[A-Za-z_$]"),
     "var — legacy-область видимости; используй let/const."),
    ("legacy-substr", "js", re.compile(r"\.substr\s*\("),
     "String.prototype.substr устарел; используй slice/substring."),
    ("legacy-escape", "js", re.compile(r"(?<![\w$.])(?:escape|unescape)\s*\("),
     "escape/unescape устарели; используй encodeURIComponent/decodeURIComponent."),
    ("legacy-attachevent", "js", re.compile(r"\.attachEvent\s*\("),
     "attachEvent — legacy IE; используй addEventListener."),
    ("legacy-activex", "js", re.compile(r"\bActiveXObject\b"),
     "ActiveXObject — legacy IE; в современных браузерах неприменим."),
    ("legacy-window-event", "js", re.compile(r"\bwindow\s*\.\s*event\b"),
     "window.event — legacy; принимай event из обработчика."),
    ("legacy-ua-sniff", "js", re.compile(r"\bnavigator\s*\.\s*userAgent\b"),
     "Сниффинг userAgent хрупок; используй feature detection и CSS @supports."),
    ("legacy-appcache", "html", re.compile(r"<\s*html[^>]*\bmanifest\s*="),
     "Application Cache (manifest) удалён; используй service worker."),
    ("legacy-presentational", "html", re.compile(r"<\s*(?:font|center|marquee)\b"),
     "Презентационные теги устарели; используй CSS."),
    ("legacy-js-url", "html", re.compile(r"javascript\s*:"),
     "javascript:-URL — legacy; используй обработчики событий."),
    ("legacy-img-attrs", "html", re.compile(r"<\s*img[^>]*\b(?:hspace|vspace|align)\s*="),
     "Атрибуты img hspace/vspace/align устарели; используй CSS."),
    ("legacy-vendor-prefix", "css", re.compile(r"(?<![\w-])-(?:webkit|moz|ms|o)-[a-z-]+"),
     "Vendor-префикс без причины; полагайся на Baseline-поддержку."),
)

# Расширение → категории правил, применимые к содержимому файла.
EXT_CATEGORIES = {
    ".html": ("html", "js", "css"),
    ".htm": ("html", "js", "css"),
    ".js": ("js",),
    ".mjs": ("js",),
    ".cjs": ("js",),
    ".jsx": ("js",),
    ".ts": ("js",),
    ".tsx": ("js",),
    ".css": ("css",),
    ".vue": ("html", "js", "css"),
    ".svelte": ("html", "js", "css"),
}

# Каталоги, которые не сканируются (плюс любые каталоги с ведущей точкой).
SKIP_DIRS = frozenset({
    "node_modules", "dist", "build", "coverage", "vendor", "bower_components",
})


def iter_candidates(root: pathlib.Path):
    """Обходит дерево без следования симлинкам; отдаёт ('file'|'error', path, exc)."""
    pending = [root]
    while pending:
        directory = pending.pop()
        try:
            with os.scandir(directory) as iterator:
                entries = sorted(iterator, key=lambda entry: entry.name)
        except OSError as exc:
            yield "error", pathlib.Path(directory), exc
            continue
        for entry in entries:
            path = pathlib.Path(entry.path)
            if entry.is_symlink():
                continue
            if entry.is_dir(follow_symlinks=False):
                if entry.name.startswith(".") or entry.name in SKIP_DIRS:
                    continue
                pending.append(path)
            elif entry.is_file(follow_symlinks=False):
                yield "file", path, None


def resolve_paths(repo: pathlib.Path, explicit):
    """Корни скана: по умолчанию — весь репозиторий; явные — внутри и существуют."""
    candidates = ([pathlib.Path(p) if pathlib.Path(p).is_absolute() else repo / p
                   for p in explicit] if explicit else [repo])
    resolved = []
    for candidate in candidates:
        # Симлинки не разворачиваются и для явного `--path` (единая политика с обходом).
        if candidate.is_symlink():
            raise ValueError(f"Путь скана — симлинк (не разворачивается): {candidate}")
        path = candidate.resolve()
        try:
            path.relative_to(repo)
        except ValueError:
            raise ValueError(f"Путь скана вне репозитория: {candidate}") from None
        if not path.exists():
            raise ValueError(f"Путь скана не существует: {candidate}")
        if path not in resolved:
            resolved.append(path)
    return resolved


def scan_text(text: str, categories):
    """Находит legacy-признаки построчно; границы строк — CR, LF, CRLF."""
    applicable = [rule for rule in RULES if rule[1] in categories]
    findings = []
    for number, line in enumerate(re.split(r"\r\n?|\n", text), start=1):
        for rule_id, _category, pattern, hint in applicable:
            if pattern.search(line):
                findings.append((number, rule_id, hint))
    return findings


def main(argv):
    parser = argparse.ArgumentParser(
        description="Read-only advisory-скан legacy-практик в web-коде.")
    parser.add_argument("--repo", required=True, help="абсолютный путь к целевому репозиторию")
    parser.add_argument("--path", action="append", default=None,
                        help="корень скана внутри репозитория (можно несколько); "
                             "по умолчанию — весь репозиторий")
    parser.add_argument("--json", action="store_true", help="вывод в JSON")
    args = parser.parse_args(argv)

    try:
        repo = pathlib.Path(args.repo).resolve()
        if not repo.is_dir():
            raise ValueError(f"Каталог {repo} не существует.")
        roots = resolve_paths(repo, args.path)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2

    findings = []
    inconclusive = []
    by_category = {"js": 0, "html": 0, "css": 0}
    scanned = set()
    seen_files = set()

    for root in roots:
        walker = [("file", root, None)] if root.is_file() else iter_candidates(root)
        for kind, path, exc in walker:
            try:
                relative = path.resolve().relative_to(repo).as_posix()
            except ValueError:
                relative = path.as_posix()
            if kind == "error":
                # Единый формат: путь + причина (иначе причина ошибки обхода теряется).
                inconclusive.append(f"{relative} ({exc})")
                continue
            categories = EXT_CATEGORIES.get(path.suffix.lower())
            if categories is None:
                continue
            resolved = path.resolve()
            if resolved in seen_files:
                continue
            seen_files.add(resolved)
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as read_exc:
                inconclusive.append(f"{relative} ({read_exc})")
                continue
            # Учёт в scanned/by_category — только после успешного чтения (нечитаемый
            # артефакт остаётся в inconclusive и не искажает охват).
            scanned.add(relative)
            for category in categories:
                by_category[category] += 1
            for number, rule_id, hint in scan_text(text, categories):
                findings.append({"path": relative, "line": number,
                                 "rule": rule_id, "hint": hint})

    findings.sort(key=lambda f: (f["path"], f["line"], f["rule"]))
    inconclusive.sort()

    rules_matched = sorted({f["rule"] for f in findings})
    files_with_findings = sorted({f["path"] for f in findings})
    result = {
        "repo": str(repo),
        "roots": [str(r) for r in roots],
        "scanned": {"files": len(scanned), "by_category": by_category},
        "inconclusive": inconclusive,
        "findings": findings,
        "summary": {
            "findings": len(findings),
            "files_with_findings": len(files_with_findings),
            "rules_matched": rules_matched,
        },
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print(f"Репозиторий: {repo}")
    print(f"Просканировано файлов: {len(scanned)} "
          f"(js={by_category['js']}, html={by_category['html']}, css={by_category['css']})")
    print(f"inconclusive (не прочитаны): {len(inconclusive)}"
          + (f" — {', '.join(inconclusive)}" if inconclusive else ""))
    print("\n== Legacy-признаки (advisory) ==")
    if findings:
        for finding in findings:
            print(f"{finding['path']}:{finding['line']}  {finding['rule']}  {finding['hint']}")
        print(f"\nитого: {len(findings)} находок в {len(files_with_findings)} файлах; "
              f"правил сработало: {len(rules_matched)}")
    else:
        print("находок нет")
    print("\nAdvisory: находки не блокируют сборку. Целевой Baseline — см. playbooks/web.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
