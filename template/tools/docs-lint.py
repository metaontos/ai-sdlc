#!/usr/bin/env python3
"""docs-lint.py — read-only линтер канонической документации kit.

Проверяет Markdown управляемого контента (по умолчанию — нейтральный корень
``NEUTRAL_ROOT``) на два класса дефектов:

  * ``broken-link``      — локальная ссылка, которая не разрешается в существующий
    файл внутри репозитория (внешние URL, `mailto:`/`tel:`/`data:` и чистые якоря
    ``#…`` пропускаются). Разбираются инлайновые ссылки ``[т](цель)`` (цель может быть
    в ``<…>`` и содержать пробелы) и определения reference-style ``[метка]: цель``;
  * ``token-*``          — токен шаблона ``{{ИМЯ}}``: ``unrendered-token`` (известное
    имя, но осталось не отрендеренным), ``unknown-token`` (имени нет в контракте
    токенов) и ``malformed-token`` (одиночный ``{{`` без закрытия).

Inline-code span (текст в одиночных обратных кавычках) исключается из обеих проверок —
это литеральный пример синтаксиса; строки внутри fence-блоков (````` ``` ````` или ``~~~``)
не сканируются на ссылки, но токены в них проверяются.

Инструмент **advisory** и ничего не пишет: отчёт возвращает код ``0``, ``1`` — только
при ``--strict`` и находках (для гейта CI), ``2`` — ошибка аргументов/окружения.

Использование:
    python3 docs-lint.py --repo /abs/path/to/repo
    python3 docs-lint.py --repo . --strict --json
    python3 docs-lint.py --repo . --path .trae/ai-sdlc/spec-package --path docs/spec
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys
import urllib.parse

# Кандидаты нейтрального корня (по одному на хосты ядра) — как в раскладке bootstrap.sh.
DEFAULT_NEUTRAL_ROOTS = (".trae/ai-sdlc", ".ai-sdlc")
SKIP_DIRS = frozenset({
    "node_modules", "dist", "build", "coverage", "vendor", "bower_components",
    "target", "venv", "__pycache__",
})
# Имена токенов из контракта bootstrap.sh (TOKENS): известное имя, оставшееся в
# установленном контенте, означает неотрендеренный шаблон.
KNOWN_TOKENS = frozenset({
    "PROJECT_NAME", "REPO_PATH", "ARCHCORE_BIN", "DOC_ROOT", "BASELINE_TARGET",
    "HOST", "HOST_STATUS", "NEUTRAL_ROOT", "RULES_DIR", "SKILLS_DIR",
    "TRIAGE_SKILL", "REVIEW_SKILL",
})
RULES = ("broken-link", "unrendered-token", "unknown-token", "malformed-token")
TOKEN_RE = re.compile(r"\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}")
# Инлайновая ссылка: цель — в ``<…>`` (может содержать пробелы) или без угловых скобок.
LINK_RE = re.compile(
    r"!?\[[^\]]*\]\("
    r"\s*(?:<([^<>\n]*)>|([^)\s]*))"
    r"(?:\s+[\"'][^\"']*[\"'])?\s*\)")
# Определение reference-style ссылки: ``[метка]: цель`` (отступ до 3 пробелов).
DEF_RE = re.compile(r"^ {0,3}\[([^\]]+)\]:[ \t]*(\S.*?)[ \t]*$")
FENCE_OPEN_RE = re.compile(r"(`{3,}|~{3,})")
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "tel:", "data:")


def iter_markdown(root: pathlib.Path):
    """Обходит дерево без следования симлинкам; отдаёт ('file'|'special'|'error', path, exc).

    Обрабатываются только ``.md``: точечные каталоги и `SKIP_DIRS` пропускаются.
    """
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
                if path.suffix.lower() == ".md":
                    yield "file", path, None
            elif path.suffix.lower() == ".md":
                yield "special", path, "не обычный файл"


def resolve_roots(repo: pathlib.Path, repo_arg: pathlib.Path, explicit):
    """Корни линта: явные `--path` (обязаны существовать) или нейтральные корни.

    Ни один компонент пути после корня репозитория не должен быть симлинком (единая
    политика с обходом дерева). Отсутствующий авто-корень пропускается; если корней
    не осталось — это ошибка.
    """
    if explicit:
        candidates = [(pathlib.Path(p) if pathlib.Path(p).is_absolute() else repo / p)
                      for p in explicit]
    else:
        candidates = [repo / root for root in DEFAULT_NEUTRAL_ROOTS]
    roots = []
    for candidate in candidates:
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
                    raise ValueError(f"Путь линта — симлинк (не разворачивается): {current}")
            break
        if not matched:
            raise ValueError(f"Путь линта — симлинк или вне репозитория: {candidate}")
        if candidate.is_symlink():
            raise ValueError(f"Путь линта — симлинк (не разворачивается): {candidate}")
        path = candidate.resolve()
        try:
            path.relative_to(repo)
        except ValueError:
            raise ValueError(f"Путь линта вне репозитория: {candidate}") from None
        if not path.exists():
            if explicit:
                raise ValueError(f"Путь линта не существует: {candidate}")
            continue
        if path not in roots:
            roots.append(path)
    if not roots:
        raise ValueError("нейтральный каталог не найден; укажи --path")
    return roots


def _mask_inline_code(line: str) -> str:
    """Заменяет содержимое inline-code span (`…`) пробелами, сохраняя длину строки.

    Код в обратных кавычках — литеральный текст: `[…](target)` и `{{ИМЯ}}` в нём
    документируют синтаксис и не являются ни ссылкой, ни токеном. Длина сохраняется,
    поэтому позиции находок на исходной строке не смещаются.
    """
    chars = list(line)
    index = 0
    length = len(line)
    while index < length:
        if line[index] != "`":
            index += 1
            continue
        opening = index
        while index < length and line[index] == "`":
            index += 1
        ticks = index - opening
        cursor = index
        close = -1
        while cursor < length:
            if line[cursor] == "`":
                end = cursor
                while end < length and line[end] == "`":
                    end += 1
                if end - cursor == ticks:
                    close = cursor
                    break
                cursor = end
            else:
                cursor += 1
        stop = length if close == -1 else close + ticks
        for position in range(opening, stop):
            chars[position] = " "
        index = stop
    return "".join(chars)


def _link_target(raw: str):
    """Локальная цель ссылки или `None` (внешняя/якорь). Отбрасывает `#`-фрагмент и query."""
    target = raw.strip()
    if not target or target.startswith("#") or target.startswith("//"):
        return None
    if target.startswith(EXTERNAL_PREFIXES) or "://" in target:
        return None
    clean = target.split("#", 1)[0].split("?", 1)[0]
    if not clean:
        return None
    return urllib.parse.unquote(clean)


def _definition_target(raw: str):
    """Цель из определения ``[метка]: цель`` (учитывает ``<…>`` и хвостовой заголовок)."""
    text = raw.strip()
    if text.startswith("<"):
        end = text.find(">")
        return text[1:end] if end != -1 else None
    parts = text.split()
    return parts[0] if parts else None


def lint_markdown(path: pathlib.Path, text: str, repo: pathlib.Path):
    """Возвращает находки `(line, rule, detail)` для одного Markdown-файла."""
    findings = []
    fence = None  # (символ ограждения, длина), пока открыт блок кода
    for number, line in enumerate(re.split(r"\r\n?|\n", text), start=1):
        stripped = line.lstrip()
        if fence is None:
            opener = FENCE_OPEN_RE.match(stripped)
            if opener:
                fence = (opener.group(1)[0], len(opener.group(1)))
        elif re.match(r"%s{%d,}\s*$" % (re.escape(fence[0]), fence[1]), stripped):
            fence = None
            continue
        scanned = _mask_inline_code(line)
        starts = set()
        for match in TOKEN_RE.finditer(scanned):
            starts.add(match.start())
            rule = "unrendered-token" if match.group(1) in KNOWN_TOKENS else "unknown-token"
            findings.append((number, rule, line[match.start():match.end()]))
        for match in re.finditer(re.escape("{{"), scanned):
            if match.start() not in starts:
                findings.append((number, "malformed-token", line[match.start():match.start() + 24]))
        if fence is not None:
            continue
        targets = []
        for match in LINK_RE.finditer(scanned):
            targets.append(match.group(1) if match.group(1) is not None else match.group(2))
        definition = DEF_RE.match(scanned)
        if definition:
            definition_target = _definition_target(definition.group(2))
            if definition_target is not None:
                targets.append(definition_target)
        for raw in targets:
            target = _link_target(raw)
            if target is None:
                continue
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(repo)
                inside = True
            except ValueError:
                inside = False
            if not inside or not resolved.exists():
                findings.append((number, "broken-link", raw))
    return findings


def main(argv):
    parser = argparse.ArgumentParser(
        description="Read-only линтер канонической документации (ссылки и токены).")
    parser.add_argument("--repo", required=True, help="абсолютный путь к целевому репозиторию")
    parser.add_argument("--path", action="append", default=None,
                        help="корень линта внутри репозитория (можно несколько); "
                             "по умолчанию — нейтральный корень хоста")
    parser.add_argument("--strict", action="store_true",
                        help="код 1 при находках (для гейта CI)")
    parser.add_argument("--json", action="store_true", help="вывод в JSON")
    args = parser.parse_args(argv)

    try:
        repo = pathlib.Path(args.repo).resolve()
        if not repo.is_dir():
            raise ValueError(f"Каталог {repo} не существует.")
        roots = resolve_roots(repo, pathlib.Path(args.repo), args.path)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2

    findings = []
    inconclusive = []
    scanned = set()
    seen_files = set()
    for root in roots:
        walker = [("file", root, None)] if root.is_file() else iter_markdown(root)
        for kind, path, exc in walker:
            try:
                relative = path.resolve().relative_to(repo).as_posix()
            except ValueError:
                relative = path.as_posix()
            if kind != "file":
                inconclusive.append(f"{relative} ({exc})")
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
            scanned.add(relative)
            for number, rule, detail in lint_markdown(path, text, repo):
                findings.append({"path": relative, "line": number,
                                 "rule": rule, "detail": detail})

    findings.sort(key=lambda f: (f["path"], f["line"], f["rule"], f["detail"]))
    inconclusive.sort()

    counts = {rule: 0 for rule in RULES}
    for finding in findings:
        counts[finding["rule"]] += 1
    files_with_findings = sorted({f["path"] for f in findings})
    result = {
        "repo": str(repo),
        "roots": [str(r) for r in roots],
        "scanned": len(scanned),
        "inconclusive": inconclusive,
        "findings": findings,
        "summary": {"findings": len(findings), "counts": counts,
                    "files_with_findings": len(files_with_findings)},
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if args.strict and findings else 0

    print(f"Репозиторий: {repo}")
    print(f"Корни:       {', '.join(str(r) for r in roots)}")
    print(f"Просканировано .md: {len(scanned)}")
    if inconclusive:
        print(f"inconclusive (не прочитаны): {len(inconclusive)} — {', '.join(inconclusive)}")

    print("\n== Документация (advisory) ==")
    if findings:
        for finding in findings:
            print(f"{finding['path']}:{finding['line']}  {finding['rule']}  {finding['detail']}")
        totals = ", ".join(f"{rule}={counts[rule]}" for rule in RULES)
        print(f"\nитого: {len(findings)} находок в {len(files_with_findings)} файлах ({totals})")
    else:
        print("находок нет")

    print()
    if findings:
        if args.strict:
            print("Находки обнаружены: --strict вернул код 1.")
        else:
            print("Advisory: находки не блокируют — для гейта запусти с --strict.")
    else:
        print("Документация чиста: битых ссылок и нерешённых токенов нет.")
    return 1 if args.strict and findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
