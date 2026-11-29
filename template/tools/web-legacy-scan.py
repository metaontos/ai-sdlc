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

# Расширение → основная категория файла (для учёта scanned/by_category).
# HTML/SFC-компоненты доп. прогоняют js/css-правила, но только внутри встроенных
# `<script>`/`<style>` блоков (см. scan_text); они считаются один раз как html.
EXT_PRIMARY = {
    ".html": "html",
    ".htm": "html",
    ".vue": "html",
    ".svelte": "html",
    ".js": "js",
    ".mjs": "js",
    ".cjs": "js",
    ".jsx": "js",
    ".ts": "js",
    ".tsx": "js",
    ".css": "css",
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
            elif EXT_PRIMARY.get(path.suffix.lower()) is not None:
                # FIFO/socket/устройство с релевантным расширением: не читаем
                # (чтение может заблокироваться), но сообщаем как inconclusive.
                yield "special", path, "не обычный файл"


def resolve_paths(repo: pathlib.Path, repo_arg: pathlib.Path, explicit):
    """Корни скана: по умолчанию — весь репозиторий; явные — внутри и существуют.

    `repo` — реальный путь (`resolve`), `repo_arg` — как передан `--repo`: равнозначный
    симлинк-алиас корня допустим, но ни один компонент пути скана после корня не должен
    быть симлинком (единая политика с обходом дерева).
    """
    candidates = ([pathlib.Path(p) if pathlib.Path(p).is_absolute() else repo / p
                   for p in explicit] if explicit else [repo])
    resolved = []
    for candidate in candidates:
        # Симлинк на любом компоненте после корня не разворачивается — единая политика
        # с обходом дерева. Сверяем и с реальным корнем, и с алиасом `--repo`: иначе
        # абсолютный `--path` мимо лексического дерева пропускал проверку.
        matched = False
        for base in (repo_arg, repo):
            try:
                relative = candidate.relative_to(base)
            except ValueError:
                continue
            matched = True
            current = base
            for part in relative.parts:
                current = current / part
                if current.is_symlink():
                    raise ValueError(f"Путь скана — симлинк (не разворачивается): {current}")
            break
        # Путь не под объявленным корнем (напр. `--path <внешний-симлинк-каталог>/f.js`)
        # мог бы попасть в репозиторий только через симлинк-компонент — не разворачиваем.
        if not matched:
            raise ValueError(f"Путь скана — симлинк или вне репозитория: {candidate}")
        # Сам путь (внешний или абсолютный) тоже может быть симлинком в репозиторий.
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


def _rules(category):
    return [rule for rule in RULES if rule[1] == category]


def scan_text(text: str, category: str):
    """Находит legacy-признаки построчно; границы строк — CR, LF, CRLF.

    Для HTML/SFC-файлов html-правила применяются ко всему тексту, а js/css-правила —
    только внутри встроенных `<script>`/`<style>` блоков (иначе проза, документация и
    UI-текст дают ложные срабатывания `legacy-var`/`legacy-vendor-prefix`).
    """
    findings = []
    lines = re.split(r"\r\n?|\n", text)
    if category == "html":
        html_rules, js_rules, css_rules = _rules("html"), _rules("js"), _rules("css")
        in_script = in_style = False
        for number, line in enumerate(lines, start=1):
            for rule_id, _c, pattern, hint in html_rules:
                if pattern.search(line):
                    findings.append((number, rule_id, hint))
            lowered = line.lower()
            # JS-правила применяем к тексту после открывающего `<script ...>`: иначе
            # однострочный `<script>var x;</script>` пропускается — перед `var` стоит
            # `>`, которого нет в префиксе правила legacy-var.
            if in_script:
                script_text = line
            else:
                start = lowered.find("<script")
                tag_end = line.find(">", start) if start != -1 else -1
                script_text = line[tag_end + 1:] if tag_end != -1 else None
            if script_text is not None:
                for rule_id, _c, pattern, hint in js_rules:
                    if pattern.search(script_text):
                        findings.append((number, rule_id, hint))
            if in_style or "<style" in lowered:
                for rule_id, _c, pattern, hint in css_rules:
                    if pattern.search(line):
                        findings.append((number, rule_id, hint))
            if "</script" in lowered:
                in_script = False
            elif "<script" in lowered:
                in_script = True
            if "</style" in lowered:
                in_style = False
            elif "<style" in lowered:
                in_style = True
        return findings
    applicable = _rules(category)
    for number, line in enumerate(lines, start=1):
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
        roots = resolve_paths(repo, pathlib.Path(args.repo), args.path)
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
            if kind != "file":
                # "error" — сбой обхода; "special" — FIFO/socket/устройство.
                # Единый формат: путь + причина (иначе причина теряется).
                inconclusive.append(f"{relative} ({exc})")
                continue
            category = EXT_PRIMARY.get(path.suffix.lower())
            if category is None:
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
            # артефакт остаётся в inconclusive и не искажает охват). Файл считается
            # один раз по своей основной категории (не тройной счёт для HTML/SFC).
            scanned.add(relative)
            by_category[category] += 1
            for number, rule_id, hint in scan_text(text, category):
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
