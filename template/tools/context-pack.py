#!/usr/bin/env python3
"""context-pack.py — read-only single-call сборка контекста под scope.

Идея **одного вызова на сборку** и фиксированного порядка категорий перенята из `locus`
(ADR-012 «One context call per skill run», см. DECISIONS D-k42): там контекст собирается
одним детерминированным вызовом из пяти категорий в неизменном порядке, лимит размера
превышать нельзя (`CONTEXT_TOO_LARGE`), а неполный или нечитаемый вход **отклоняется
целиком** — частично загруженный контекст молча теряет источник, и агент работает без
него, не замечая этого.

У kit нет рантайма агента, но есть методичка `context/compilation.md`: контекст выбирается
**под scope** (`trivial`/`small`/`standard`/`complex`/`debug`/`vague`/`onboard`) по трём
плоскостям — `knowledge`/`execution`/`verification`. Инструмент материализует этот контракт:
собирает **явно заданные** источники в один блок с фиксированным порядком плоскостей и
маркерами, добавляет каноническую строку фиксации `context: scope=…, sources=[…], graph=on|off`
(см. `compilation.md`) и **ничего не пишет**.

Плоскость задаётся флагом (`--knowledge`/`--execution`/`--verification`, можно несколько).
Плоскость, которой нет в scope (например, `knowledge` для `trivial`), отклоняется: «лишний
контекст размывает требования» — прямой антипаттерн `compilation.md`. Непустые плоскости
scope обязательны; отсутствие любой из них — отказ `CONTEXT_INCOMPLETE`.

Контекст попадает в промпт агента, поэтому инструмент перед сборкой применяет политики
безопасности (согласованные с остальными инструментами kit):
  * **секреты в контекст не попадают никогда** — путь, совпадающий с паттерном материалов
    секретов (`.env`, `id_rsa`, `credentials`, `*.pem`/`*.key`; тот же паттерн, что
    `secret-material` в `review-risk.py`), отклоняется (`SECRET_SOURCE`);
  * **симлинки не разворачиваются** — симлинк-источник (или симлинк-компонент пути)
    отклоняется (`SOURCE_SYMLINK`), как в `web-legacy-scan.py`/`sdd_audit.py`;
  * **собственные маркеры kit в источнике недопустимы** — если содержимое содержит
    подстроку `ai-sdlc-context:`, границы блока становятся неоднозначными (источник — сам
    вывод `context-pack.py`), поэтому это отказ `SOURCE_HAS_MARKERS`.

Коды возврата (по образцу ADR-012):
  * ``0`` — контекст собран (stdout — единый блок; в JSON-режиме — конверт);
  * ``1`` — внутренняя ошибка (``INTERNAL_ERROR``);
  * ``2`` — отказ аргументов/окружения (``INVALID_ARGUMENT``, ``UNKNOWN_SCOPE``,
    ``PLANE_NOT_IN_SCOPE``, ``DUPLICATE_SOURCE``, ``PATH_ESCAPE``, ``SECRET_SOURCE``,
    ``CONTEXT_TOO_LARGE``, ``ROOT_NOT_FOUND``);
  * ``3`` — источник/путь не разрешён (``SOURCE_NOT_RESOLVED``, ``SOURCE_UNREADABLE``,
    ``SOURCE_SYMLINK``, ``SOURCE_HAS_MARKERS``);
  * ``4`` — недопустимое состояние выбранного scope (``CONTEXT_INCOMPLETE``).

На любом ненулевом коде stdout пуст. Ошибки печатаются в stderr как
``Ошибка: <КОД>: <детали>`` без traceback.

Использование:
    python3 context-pack.py --repo . --scope standard --knowledge .archcore/SPEC-12/SPEC.md \\
        --execution src/api/router.py --verification tests/test_router.py
    python3 context-pack.py --repo . --scope debug --knowledge spec/DEBUG.md \\
        --execution logs/repro.txt --verification tests/test_regression.py --graph --json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys

SCHEMA = "ai-sdlc.context-pack.v1"
# Плоскости контекста в фиксированном порядке — совпадают с колонками таблицы
# ``context/compilation.md``: знание -> исполнение -> верификация.
PLANES = ("knowledge", "execution", "verification")
# Плоскости scope: он же и разрешённый, и обязательный набор (контекст собирается
# «под scope», лишняя плоскость — антипаттерн «прочитаю всё на всякий случай»).
SCOPE_PLANES = {
    "trivial": ("execution", "verification"),
    "small": ("knowledge", "execution", "verification"),
    "standard": ("knowledge", "execution", "verification"),
    "complex": ("knowledge", "execution", "verification"),
    "debug": ("knowledge", "execution", "verification"),
    "vague": ("knowledge",),
    "onboard": ("knowledge", "execution"),
}
# Лимит собранного текста в байтах (перенято из ADR-012: 262 144). Превышение —
# отказ ``CONTEXT_TOO_LARGE``; текст **никогда** не усекается.
DEFAULT_LIMIT = 262_144
MARKER_BEGIN = "<!-- ai-sdlc-context:begin -->"
MARKER_END = "<!-- ai-sdlc-context:end -->"
# Подстрока всех собственных маркеров (begin/end/source/source-end): в источнике
# она означает, что источник — сам вывод context-pack.py, и границы блока неоднозначны.
KIT_MARKER = "ai-sdlc-context:"
# Материалы секретов: зеркало правила `secret-material` из `review-risk.py`
# (инструменты kit автономны и не разделяют общий модуль — паттерн синхронизируется
# дисциплиной; см. DECISIONS). Секреты и `.env` в контекст не попадают никогда.
SECRET_PATH = re.compile(
    r"(^|/)(\.env(\..+)?|id_rsa|id_ed25519|credentials?|secrets?)(\.|/|$)"
    r"|\.(pem|key|p12|pfx|jks)$")
# Коды возврата (см. docstring).
INTERNAL = 1
ARG_REFUSED = 2
SOURCE_UNRESOLVED = 3
STATE_INVALID = 4


class Refusal(Exception):
    """Отказ с кодом возврата и меткой (по образцу ADR-012)."""

    def __init__(self, code: int, label: str, message: str):
        super().__init__(message)
        self.code = code
        self.label = label
        self.message = message


def resolve_root(raw: str) -> pathlib.Path:
    """Разрешает ``--repo``; каталог обязателен."""
    repo = pathlib.Path(raw).resolve()
    if not repo.is_dir():
        raise Refusal(ARG_REFUSED, "ROOT_NOT_FOUND", f"каталог не существует: {raw}")
    return repo


def read_source(repo: pathlib.Path, raw: str):
    """Возвращает ``(relative, content)`` для одного источника.

    Отказ при: пути вне репозитория; симлинке (или симлинк-компоненте) — симлинки не
    разворачиваются; материале секретов (``SECRET_SOURCE``); отсутствии/необычном типе
    файла (FIFO и т.п. — без чтения, чтобы не зависнуть); ошибке чтения/UTF-8; наличии
    собственных маркеров kit в содержимом (``SOURCE_HAS_MARKERS``).
    """
    pure = pathlib.PurePosixPath(raw)
    target = pathlib.Path(raw) if pure.is_absolute() else repo / raw
    try:
        relative_parts = target.relative_to(repo).parts
    except ValueError:
        relative_parts = None  # путь лексически вне repo: решит resolve ниже
    if relative_parts is not None:
        current = repo
        for part in relative_parts:
            current = current / part
            if current.is_symlink():
                raise Refusal(SOURCE_UNRESOLVED, "SOURCE_SYMLINK",
                              f"симлинк не разворачивается: {raw}")
    try:
        relative = target.resolve().relative_to(repo).as_posix()
    except ValueError:
        raise Refusal(ARG_REFUSED, "PATH_ESCAPE",
                      f"источник вне репозитория: {raw}") from None
    if SECRET_PATH.search(relative):
        raise Refusal(ARG_REFUSED, "SECRET_SOURCE",
                      f"материал секретов в контекст не попадает: {relative}")
    if not target.is_file():
        raise Refusal(SOURCE_UNRESOLVED, "SOURCE_NOT_RESOLVED",
                      f"источник не найден или не обычный файл: {raw}")
    try:
        content = target.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise Refusal(SOURCE_UNRESOLVED, "SOURCE_UNREADABLE",
                      f"источник нечитаем: {relative} ({exc})") from None
    if KIT_MARKER in content:
        raise Refusal(SOURCE_UNRESOLVED, "SOURCE_HAS_MARKERS",
                      f"источник содержит маркеры контекста kit "
                      f"(границы блока неоднозначны): {relative}")
    return relative, content


def collect(repo: pathlib.Path, plane_paths):
    """Собирает ``{plane: [(relative, content), …]}``; внутри плоскости — по пути.

    Дубликат одного и того же пути в одной плоскости — отказ (детерминизм и защита
    от случайного повторения источника).
    """
    by_plane: dict[str, list] = {}
    seen = set()
    for plane in PLANES:
        entries = []
        for raw in plane_paths[plane]:
            relative, content = read_source(repo, raw)
            key = (plane, relative)
            if key in seen:
                raise Refusal(ARG_REFUSED, "DUPLICATE_SOURCE",
                              f"источник повторён: {plane}:{relative}")
            seen.add(key)
            entries.append((relative, content))
        entries.sort(key=lambda item: item[0])
        by_plane[plane] = entries
    return by_plane


def assemble(scope: str, by_plane, graph: str) -> str:
    """Собирает единый блок: маркеры, плоскости по порядку, строка фиксации."""
    lines = [MARKER_BEGIN, f"# Контекст сборки (scope: {scope})", ""]
    for plane in PLANES:
        entries = by_plane[plane]
        if not entries:
            continue
        lines.append(f"## {plane}")
        lines.append("")
        for relative, content in entries:
            lines.append(f"<!-- ai-sdlc-context:source plane={plane} path={relative} -->")
            lines.append(content.rstrip("\n"))
            lines.append("<!-- ai-sdlc-context:source-end -->")
            lines.append("")
    sources = ", ".join(relative for plane in PLANES for relative, _ in by_plane[plane])
    lines.append(f"context: scope={scope}, sources=[{sources}], graph={graph}")
    lines.append(MARKER_END)
    return "\n".join(lines) + "\n"


def main(argv):
    parser = argparse.ArgumentParser(
        description="Read-only single-call сборка контекста под scope (по ADR-012).")
    parser.add_argument("--repo", required=True, help="абсолютный путь к репозиторию")
    parser.add_argument("--scope", required=True,
                        help=f"scope сборки: {', '.join(SCOPE_PLANES)}")
    parser.add_argument("--knowledge", action="append", default=[],
                        help="источник плоскости knowledge (можно несколько)")
    parser.add_argument("--execution", action="append", default=[],
                        help="источник плоскости execution (можно несколько)")
    parser.add_argument("--verification", action="append", default=[],
                        help="источник плоскости verification (можно несколько)")
    parser.add_argument("--graph", action="store_true",
                        help="карта кода (Graphify) собрана — в строку фиксации graph=on "
                             "(см. compilation.md)")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT,
                        help=f"лимит собранного текста в байтах (по умолчанию {DEFAULT_LIMIT})")
    parser.add_argument("--json", action="store_true", help="вывод отчёта в JSON")
    args = parser.parse_args(argv)

    graph = "on" if args.graph else "off"
    try:
        repo = resolve_root(args.repo)
        if args.scope not in SCOPE_PLANES:
            raise Refusal(ARG_REFUSED, "UNKNOWN_SCOPE",
                          f"неизвестный scope {args.scope!r}; "
                          f"допустимо: {', '.join(SCOPE_PLANES)}")
        if args.limit <= 0:
            raise Refusal(ARG_REFUSED, "INVALID_ARGUMENT",
                          f"--limit должен быть положительным: {args.limit}")
        plane_paths = {"knowledge": args.knowledge, "execution": args.execution,
                       "verification": args.verification}
        allowed = SCOPE_PLANES[args.scope]
        for plane in PLANES:
            if plane_paths[plane] and plane not in allowed:
                raise Refusal(ARG_REFUSED, "PLANE_NOT_IN_SCOPE",
                              f"плоскость {plane} не входит в scope {args.scope}")
        by_plane = collect(repo, plane_paths)
        missing = [plane for plane in allowed if not by_plane[plane]]
        if missing:
            raise Refusal(STATE_INVALID, "CONTEXT_INCOMPLETE",
                          f"scope {args.scope} требует непустые плоскости: "
                          f"{', '.join(missing)}")
        text = assemble(args.scope, by_plane, graph)
        size = len(text.encode("utf-8"))
        if size > args.limit:
            raise Refusal(ARG_REFUSED, "CONTEXT_TOO_LARGE",
                          f"собранный контекст {size} байт превышает лимит "
                          f"{args.limit} (текст не усекается)")
    except Refusal as refusal:
        print(f"Ошибка: {refusal.label}: {refusal.message}", file=sys.stderr)
        return refusal.code
    except OSError as exc:
        print(f"Ошибка: INTERNAL_ERROR: {exc}", file=sys.stderr)
        return INTERNAL

    sources = [
        {
            "plane": plane,
            "path": relative,
            "bytes": len(content.encode("utf-8")),
            "lines": len(content.splitlines()),
            "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest()[:12],
        }
        for plane in PLANES
        for relative, content in by_plane[plane]
    ]
    result = {
        "schema": SCHEMA,
        "repo": str(repo),
        "scope": args.scope,
        "graph": graph,
        "text": text,
        "sources": sources,
        "summary": {
            "sources": len(sources),
            "bytes": size,
            "limit": args.limit,
            "planes": [plane for plane in PLANES if by_plane[plane]],
        },
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
