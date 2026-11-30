#!/usr/bin/env python3
"""sdd_audit.py — read-only аудит трассируемости и метрик SDD.

Просматривает каноническую документацию репозитория (`.archcore/` и DOC_ROOT),
извлекает документы, требования и типизированные связи, считает:

  --trace    : документы, требования, связи, orphan-требования/документы, trace completeness
  --metrics  : сводка по статусам/lifecycle + число коммитов документации

Авто-корни: `.archcore`, `docs/spec`, `docs` (существующие) плюс `doc_root` из
`NEUTRAL_ROOT/manifest.json` — адаптер хоста может задать нестандартный DOC_ROOT
(`.trae/specs`, `documentation`). Явный `--docs-root` (можно несколько) отменяет авто-детект.

Инструмент ничего не пишет и не меняет; читает документированные TRACE-секции.
Граф Archcore напрямую не запрашивается.

Использование:
    python3 sdd_audit.py --repo /abs/path/to/repo --trace --metrics
    python3 sdd_audit.py --repo . --trace --json

Коды возврата: 0 — отчёт построен; 2 — ошибка аргументов/окружения.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import subprocess
import sys

# Типы связей (см. spec-package/traceability.md). Словарь файлового аудитора шире,
# чем add_relation в Archcore, поэтому в TRACE допустимы оба варианта написания:
# `A <тип> B` и `A rel:<тип> B` (последнее — явная пометка файлового ребра, в том
# числе для типов без прямого аналога в графе Archcore).
RELATIONS = (
    "satisfies",
    "refines",
    "implements",
    "verifies",
    "derives-from",
    "depends-on",
    "mitigates",
    "supersedes",
)
# Архкоровский вариант имени (`add_relation`) нормализуется к каноническому.
RELATION_ALIASES = {"depends_on": "depends-on"}
REQ_RE = re.compile(r"\b((?:R|Q|BR|AC|RISK|OUTCOME)-\d+)\b")
REQ_DEFINITION_RE = re.compile(
    r"^(?:#{1,6}\s+|(?:[-*]\s+)?)(?P<id>(?:R|Q|BR|AC|RISK|OUTCOME)-\d+)"
    r"(?=\s*(?::|←|$))"
)
ID_PATTERN = r"(?:`[^`\r\n]+`|[A-Za-z0-9_][A-Za-z0-9_./:#-]*)"
LINK_RE = re.compile(
    r"^(?:[-*]\s+)?(" + ID_PATTERN + r")\s+(?:rel:)?("
    + "|".join(re.escape(r) for r in (*RELATIONS, *RELATION_ALIASES))
    + r")\s+(" + ID_PATTERN + r")\s*$"
)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
META_HEADINGS = ("meta", "metadata", "мета")
# Поля `# Meta`, для которых синтаксическая ошибка значения — это ошибка ввода,
# а не повод молча подставить сырую строку (контракт: битые метаданные → код 2).
META_STRICT_KEYS = frozenset({"id", "status", "lifecycle", "type"})

# Открытие fenced code block: не менее трёх backticks или тильд при отступе до трёх
# пробелов. Используется и `content_lines`, и вырезанием HTML-комментариев.
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")

DEFAULT_ROOTS = (".archcore", "docs/spec", "docs")
# Манифест установки: его `doc_root` добавляется авто-корнем, когда `--docs-root` не задан
# (адаптер хоста может выбрать нестандартный DOC_ROOT, которого нет в DEFAULT_ROOTS).
NEUTRAL_MANIFESTS = (".trae/ai-sdlc/manifest.json", ".ai-sdlc/manifest.json")
MANIFEST_DOC_ROOT_KEY = "doc_root"


def frontmatter_value(value: str) -> str:
    """Parse the flat string fields we use, preserving hashes inside quoted values."""
    value = value.strip()
    if value.startswith('"'):
        parsed, end = json.JSONDecoder().raw_decode(value)
        tail = value[end:].strip()
    elif value.startswith("'"):
        match = re.fullmatch(r"'((?:[^']|'')*)'(.*)", value)
        if match is None:
            raise ValueError("незакрытая строка frontmatter")
        parsed = match.group(1).replace("''", "'")
        tail = match.group(2).strip()
    else:
        return re.split(r"(?:^|\s)#", value, maxsplit=1)[0].strip()
    if tail and not tail.startswith("#"):
        raise ValueError("лишний текст после строки frontmatter")
    return parsed


def parse_frontmatter(text: str) -> dict:
    # Единая политика разбиения строк с content_lines(): только CR/LF/CRLF, без
    # Unicode-разделителей (\x0b, \x0c, \x85, \u2028, \u2029), иначе шапка/тело
    # разбираются по-разному и `\u2028` подделывает границу frontmatter.
    lines = re.split(r"\r\n?|\n", text)
    if not lines or lines[0].strip() != "---":
        return {}
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise ValueError("не закрыта шапка frontmatter")
    fm = {}
    for line in lines[1:end]:
        if line.startswith((" ", "\t", "#")):
            continue
        if ":" in line:
            key, _, val = line.partition(":")
            fm[key.strip()] = frontmatter_value(val)
    return fm


def iter_markdown(roots: list[pathlib.Path]):
    seen = set()
    seen_directories = set()
    pending = list(reversed(roots))
    while pending:
        directory = pending.pop()
        resolved = directory.resolve()
        if resolved in seen_directories:
            continue
        seen_directories.add(resolved)
        try:
            with os.scandir(directory) as iterator:
                entries = sorted(iterator, key=lambda entry: entry.name)
        except OSError as exc:
            raise ValueError(f"Не удалось перечислить каталог {directory}: {exc}") from exc
        for entry in entries:
            path = pathlib.Path(entry.path)
            if entry.is_dir(follow_symlinks=True):
                if entry.is_symlink():
                    raise ValueError(f"Симлинк-каталог в корне документации: {path}")
                pending.append(path)
                continue
            if not path.name.endswith(".md") or path.name.endswith(".tmpl.md"):
                continue
            if not entry.is_file(follow_symlinks=True):
                raise ValueError(f"Документ не является обычным файлом: {path}")
            rp = path.resolve()
            if rp in seen:
                continue
            seen.add(rp)
            yield path


def content_lines(text: str):
    """Ignore frontmatter and example code blocks, not executable TRACE syntax."""
    lines = re.split(r"\r\n?|\n", text)
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is not None:
            lines = lines[end + 1:]
    fence = None
    for line in lines:
        marker = FENCE_RE.match(line)
        if fence is not None:
            if marker:
                delimiter, suffix = marker.groups()
                if (delimiter[0] == fence[0] and len(delimiter) >= len(fence)
                        and not suffix.strip(" \t")):
                    fence = None
            continue
        if marker:
            delimiter, suffix = marker.groups()
            if delimiter[0] == "~" or "`" not in suffix:
                fence = delimiter
                continue
        if not line.startswith(("    ", "\t")):
            yield line.strip()


def strip_html_comments(text: str) -> str:
    """Удаляет HTML-комментарии `<!-- ... -->` вне fenced code blocks.

    Глобальный `re.sub` по сырому тексту опасен: незакрытый `<!--` внутри примера
    до секции `# Meta` съедал бы всю секцию. Границы примеров определяются так же,
    как в `content_lines()`, поэтому fenced-регионы не трогаются, а многострочные
    комментарии в теле (в том числе с `-->` на строке с отступом) вырезаются целиком.
    """
    lines = re.split(r"\r\n?|\n", text)
    out: list[str] = []
    buffer: list[str] = []
    fence = None

    def flush():
        if buffer:
            out.append(re.sub(r"<!--.*?-->", "", "\n".join(buffer), flags=re.S))
            buffer.clear()

    for line in lines:
        marker = FENCE_RE.match(line)
        if fence is not None:
            out.append(line)
            if marker:
                delimiter, suffix = marker.groups()
                if (delimiter[0] == fence[0] and len(delimiter) >= len(fence)
                        and not suffix.strip(" \t")):
                    fence = None
            continue
        if marker:
            delimiter, suffix = marker.groups()
            if delimiter[0] == "~" or "`" not in suffix:
                flush()
                out.append(line)
                fence = delimiter
                continue
        buffer.append(line)
    flush()
    return "\n".join(out)


def parse_meta(text: str) -> dict:
    """Поля `key: value` из секции `# Meta` тела документа.

    Archcore `create_document`/`update_document` сохраняют из YAML-шапки только часть
    полей (`title`, `status`), поэтому `id:` и `lifecycle:` ведутся в секции тела
    документа и читаются отсюда. Значения из шапки имеют приоритет.
    """
    # HTML-комментарии вырезаем до разбора строк, но только вне examples: fenced-код
    # в документе может содержать незакрытый `<!--`, который не должен влиять на `# Meta`.
    text = strip_html_comments(text)
    meta = {}
    active = False
    in_comment = False
    for line in content_lines(text):
        if in_comment:
            # Незакрытый `<!--` без `-->`: внутренние строки — не поля метаданных.
            if "-->" in line:
                in_comment = False
            continue
        if line.startswith("<!--"):
            in_comment = True
            continue
        heading = HEADING_RE.match(line)
        if heading:
            active = heading.group(2).strip().lower() in META_HEADINGS
            continue
        if not active:
            continue
        entry = re.sub(r"^[-*]\s+", "", line)
        key, sep, val = entry.partition(":")
        key = key.strip()
        if not sep or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", key):
            continue
        try:
            meta[key] = frontmatter_value(val)
        except ValueError:
            if key in META_STRICT_KEYS:
                raise ValueError(f"Некорректное значение поля {key!r}: {val.strip()!r}")
            meta[key] = val.strip()
    return meta


def collect(repo: pathlib.Path, roots: list[pathlib.Path]):
    repo = repo.resolve()
    roots = resolve_roots(repo, [str(root) for root in roots]) if roots else []
    documents = []
    edges = []          # (source, type, target, file)
    requirements = {}   # document-scoped id -> file
    scopes = {}
    aliases = {}
    raw_edges = []
    scope_owners = {}

    for path in iter_markdown(roots):
        try:
            relative = path.resolve().relative_to(repo).as_posix()
        except ValueError:
            raise ValueError(f"Документ вне репозитория: {path}") from None
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise ValueError(f"Не удалось прочитать документ {path}: {exc}") from exc
        try:
            fm = parse_frontmatter(text)
        except ValueError as exc:
            raise ValueError(f"Невалидная шапка документа {path}: {exc}") from exc
        try:
            meta = parse_meta(text)
        except ValueError as exc:
            raise ValueError(f"Невалидная секция # Meta документа {path}: {exc}") from exc
        doc_id = fm.get("id") or meta.get("id", "")
        scope = doc_id or relative
        if scope in scope_owners:
            raise ValueError(
                f"Коллизия ID/области {scope!r}: {scope_owners[scope]} и {relative}"
            )
        scope_owners[scope] = relative
        scopes[relative] = scope
        documents.append({
            "path": relative,
            "id": doc_id,
            "status": fm.get("status") or meta.get("status", ""),
            "lifecycle": fm.get("lifecycle") or meta.get("lifecycle", ""),
        })

        # Тип документа может лежать и в шапке, и в секции `# Meta` (Archcore
        # сохраняет только title/status из YAML), поэтому учитываем оба источника.
        doc_type = fm.get("type") or meta.get("type")
        trace_document = path.stem.lower() == "trace" or doc_type in ("trace", "relations")
        trace_level = None
        for line in content_lines(text):
            heading = HEADING_RE.match(line)
            definition = REQ_DEFINITION_RE.match(heading.group(2) if heading else line)
            if definition:
                req = definition.group("id")
                scoped = f"{scope}/{req}"
                requirements[scoped] = relative
                aliases.setdefault(req, set()).add(scoped)
            if heading:
                level = len(heading.group(1))
                if trace_level is not None and level <= trace_level:
                    trace_level = None
                if heading.group(2).lower() in ("trace links", "trace"):
                    trace_level = level
                continue
            if not trace_document and trace_level is None:
                continue
            link = LINK_RE.fullmatch(line)
            if link:
                source, rel, target = link.groups()
                rel = RELATION_ALIASES.get(rel, rel)
                raw_edges.append((source.strip("`"), rel, target.strip("`"), relative))

    def resolve_id(token, file):
        if not REQ_RE.fullmatch(token):
            return token
        local = f"{scopes[file]}/{token}"
        if local in requirements:
            return local
        candidates = aliases.get(token, set())
        return next(iter(candidates)) if len(candidates) == 1 else token

    seen_edges = set()
    for source, rel, target, file in raw_edges:
        edge = (resolve_id(source, file), rel, resolve_id(target, file))
        if edge not in seen_edges:
            seen_edges.add(edge)
            edges.append((*edge, file))
    return documents, edges, requirements


def trace_report(documents, edges, requirements):
    rel_by_type: dict[str, int] = {}
    for _, rel, _, _ in edges:
        rel_by_type[rel] = rel_by_type.get(rel, 0) + 1

    verified = {d for _, rel, d, _ in edges if rel == "verifies" and d}
    implemented = {d for _, rel, d, _ in edges if rel == "implements" and d}

    req_ids = set(requirements)
    orphan_reqs = sorted(r for r in req_ids if r not in verified or r not in implemented)

    linked_ids = set()
    for s, _, d, _ in edges:
        linked_ids.add(s)
        linked_ids.add(d)
    orphan_docs = sorted(
        doc["path"] for doc in documents
        if doc["id"] and not any(
            node == doc["id"] or node.startswith(doc["id"] + "/") for node in linked_ids
        )
    )

    covered = len(req_ids) - len(orphan_reqs)
    completeness = round(covered / len(req_ids), 3) if req_ids else None

    return {
        "documents": len(documents),
        "requirements": len(req_ids),
        "edges": len(edges),
        "by_relation": rel_by_type,
        "orphan_requirements": orphan_reqs,
        "orphan_documents": orphan_docs,
        "trace_completeness": completeness,
    }


def metrics_report(repo: pathlib.Path, documents, roots: list[pathlib.Path]):
    by_status: dict[str, int] = {}
    by_lifecycle: dict[str, int] = {}
    for doc in documents:
        by_status[doc["status"] or "<none>"] = by_status.get(doc["status"] or "<none>", 0) + 1
        by_lifecycle[doc["lifecycle"] or "<none>"] = by_lifecycle.get(doc["lifecycle"] or "<none>", 0) + 1

    documentation_commits = 0
    if roots:
        documentation_commits = None
        try:
            commits = subprocess.run(
                ["git", "-C", str(repo), "log", "--oneline", "--", *[str(r) for r in roots]],
                capture_output=True, text=True, check=False,
            )
            if commits.returncode == 0:
                documentation_commits = len([line for line in commits.stdout.splitlines() if line.strip()])
        except OSError:
            documentation_commits = None

    return {
        "by_status": by_status,
        "by_lifecycle": by_lifecycle,
        "documentation_commits": documentation_commits,
    }


def manifest_doc_root(repo: pathlib.Path):
    """DOC_ROOT из ``NEUTRAL_ROOT/manifest.json`` (или ``None``).

    Адаптер хоста может задать нестандартный DOC_ROOT (например, ``.trae/specs``), которого
    нет в ``DEFAULT_ROOTS``; манифест установки хранит его, чтобы авто-детект не отвечал
    ложным «требований нет». Битый/отсутствующий манифест молча игнорируется.
    """
    for relative in NEUTRAL_MANIFESTS:
        manifest = repo / relative
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        value = data.get(MANIFEST_DOC_ROOT_KEY)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def resolve_roots(repo: pathlib.Path, explicit):
    repo = repo.resolve()
    if explicit:
        candidates = [pathlib.Path(p) if pathlib.Path(p).is_absolute() else repo / p
                      for p in explicit]
    else:
        candidates = []
        detected = manifest_doc_root(repo)
        if detected and (repo / detected).is_dir():
            candidates.append(repo / detected)
        candidates.extend(repo / d for d in DEFAULT_ROOTS
                          if (repo / d).exists() or (repo / d).is_symlink())
    roots = []
    for candidate in candidates:
        root = candidate.resolve()
        try:
            root.relative_to(repo)
        except ValueError:
            raise ValueError(f"Корень документации вне репозитория: {candidate}") from None
        if not root.is_dir():
            raise ValueError(f"Корень документации не существует или не каталог: {candidate}")
        if root not in roots:
            roots.append(root)
    return roots


def main(argv):
    parser = argparse.ArgumentParser(description="Read-only аудит трассируемости и метрик SDD.")
    parser.add_argument("--repo", required=True, help="абсолютный путь к целевому репозиторию")
    parser.add_argument("--docs-root", action="append", default=None,
                        help="корень документации (можно несколько); по умолчанию — авто-детект")
    parser.add_argument("--trace", action="store_true", help="отчёт по трассируемости")
    parser.add_argument("--metrics", action="store_true", help="отчёт по метрикам")
    parser.add_argument("--json", action="store_true", help="вывод в JSON")
    args = parser.parse_args(argv)

    if not (args.trace or args.metrics):
        args.trace = args.metrics = True

    try:
        repo = pathlib.Path(args.repo).resolve()
        if not repo.is_dir():
            raise ValueError(f"Каталог {repo} не существует.")
        roots = resolve_roots(repo, args.docs_root)
        documents, edges, requirements = collect(repo, roots)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2

    result = {"repo": str(repo), "roots": [str(r) for r in roots]}
    if args.trace:
        result["trace"] = trace_report(documents, edges, requirements)
    if args.metrics:
        result["metrics"] = metrics_report(repo, documents, roots)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print(f"Репозиторий: {repo}")
    print(f"Корни документации: {', '.join(str(r) for r in roots) or '<нет>'}")
    if args.trace:
        t = result["trace"]
        print("\n== Трассируемость ==")
        print(f"документов: {t['documents']}; требований: {t['requirements']}; связей: {t['edges']}")
        print(f"связи по типам: {t['by_relation'] or '<нет>'}")
        completeness = t["trace_completeness"]
        print(f"trace completeness: {completeness if completeness is not None else '<нет требований>'}")
        print(f"orphan-требования ({len(t['orphan_requirements'])}): {', '.join(t['orphan_requirements']) or '<нет>'}")
        print(f"orphan-документы ({len(t['orphan_documents'])}): {', '.join(t['orphan_documents']) or '<нет>'}")
    if args.metrics:
        m = result["metrics"]
        print("\n== Метрики ==")
        print(f"по статусу: {m['by_status'] or '<нет>'}")
        print(f"по lifecycle: {m['by_lifecycle'] or '<нет>'}")
        print(f"коммитов, затрагивающих документацию: {m['documentation_commits']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
