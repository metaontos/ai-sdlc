#!/usr/bin/env python3
"""toolkit-drift.py — read-only проверка дрейфа управляемого контента AI-SDLC kit.

Сравнивает фактическое содержимое управляемых артефактов в целевом репозитории
с реестром `NEUTRAL_ROOT/manifest.json`, который записал `bootstrap.sh`. Реестр
хранит SHA-256 **на момент установки**, поэтому проверка не зависит от повторного
рендера шаблонов: смена `DOC_ROOT`/окружения не даёт ложного дрейфа.

Проверяются артефакты двух видов:
  * `copy` — файл целиком управляется kit (правила, плейбуки, пакет спецификации,
    контракты, контекст, метрики, hosts, tools, skill);
  * `managed-block` — сегмент между маркерами `ai-sdlc-toolkit:start/end` корневого
    файла инструкций (AGENTS.md | CLAUDE.md | GEMINI.md).

Инструмент **advisory** и ничего не пишет: код `0` — отчёт (в том числе при дрейфе);
код `1` — только при `--strict` и обнаруженном дрейфе/пропаже; код `2` — ошибка
аргументов/окружения (например, манифест не найден).

Использование:
    python3 toolkit-drift.py --repo /abs/path/to/repo
    python3 toolkit-drift.py --repo . --strict --json
    python3 toolkit-drift.py --repo . --manifest .trae/ai-sdlc/manifest.json

Дополнительно (advisory) сообщает о файлах в управляемых каталогах, которых нет
в манифесте (`untracked`): они не влияют на код возврата.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

# Кандидаты нейтрального корня для авто-обнаружения манифеста (по одному на хосты
# ядра: `.trae/ai-sdlc` для trae, `.ai-sdlc` для остальных адаптеров).
DEFAULT_NEUTRAL_ROOTS = (".trae/ai-sdlc", ".ai-sdlc")
# Расширения файлов, которые kit считает управляемыми в своих каталогах
# (для advisory-детекта `untracked`).
MANAGED_SUFFIXES = (".md", ".py", ".conf")
# Статусы, которые при `--strict` меняют код возврата на `1`.
FAILING = ("drift", "missing", "missing-block")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def unresolved_candidates(repo: pathlib.Path, manifest_arg):
    if manifest_arg:
        candidate = pathlib.Path(manifest_arg)
        return [candidate if candidate.is_absolute() else repo / candidate]
    return [repo / root / "manifest.json" for root in DEFAULT_NEUTRAL_ROOTS]


def find_manifest(repo: pathlib.Path, manifest_arg):
    """Находит и читает манифест; структурные ошибки — чистый отказ (без traceback)."""
    candidates = unresolved_candidates(repo, manifest_arg)
    found = [c for c in candidates if c.is_file()]
    if not found:
        wanted = ", ".join(str(c) for c in candidates)
        raise ValueError(
            "манифест не найден (ожидался: " + wanted + "). "
            "Запусти bootstrap.sh — он записывает manifest.json в нейтральный корень."
        )
    if len(found) > 1:
        raise ValueError(
            "найдено несколько манифестов (" + ", ".join(str(c) for c in found)
            + "); укажи нужный через --manifest"
        )
    path = found[0].resolve()
    try:
        path.relative_to(repo)
    except ValueError:
        raise ValueError(f"манифест вне репозитория: {path}") from None
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"{path} — не удалось прочитать манифест: {exc}")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} — невалидный JSON манифеста: {exc}")
    if not isinstance(data, dict) or not isinstance(data.get("artifacts"), list):
        raise ValueError(f"{path} — неожиданный формат манифеста (нет списка artifacts)")
    return path, data


def artifact_path(repo: pathlib.Path, relative: str) -> pathlib.Path:
    candidate = pathlib.PurePosixPath(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"некорректный путь артефакта в манифесте: {relative!r}")
    target = repo / candidate
    try:
        target.resolve().relative_to(repo)
    except ValueError:
        raise ValueError(f"путь артефакта вне репозитория: {relative}") from None
    return target


def check_artifact(repo: pathlib.Path, artifact) -> dict:
    if not isinstance(artifact, dict):
        raise ValueError("элемент artifacts должен быть объектом")
    relative = artifact.get("path")
    kind = artifact.get("kind")
    expected = artifact.get("sha256")
    if not isinstance(relative, str) or not isinstance(kind, str) or not isinstance(expected, str):
        raise ValueError(f"у артефакта нет строковых полей path/kind/sha256: {artifact!r}")
    target = artifact_path(repo, relative)
    entry = {"path": relative, "kind": kind, "expected": expected, "actual": None}

    if kind == "copy":
        if not target.exists():
            return {**entry, "status": "missing"}
        if not target.is_file():
            return {**entry, "status": "missing"}
        try:
            actual = sha256_text(target.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as exc:
            raise ValueError(f"{relative} — не удалось прочитать управляемый файл: {exc}")
        entry["actual"] = actual
        return {**entry, "status": "ok" if actual == expected else "drift"}

    if kind == "managed-block":
        start = artifact.get("start")
        end = artifact.get("end")
        if not isinstance(start, str) or not isinstance(end, str):
            raise ValueError(f"managed-block без маркеров start/end: {relative}")
        if not target.exists() or not target.is_file():
            return {**entry, "status": "missing-block"}
        try:
            text = target.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise ValueError(f"{relative} — не удалось прочитать управляемый файл: {exc}")
        begin = text.find(start)
        finish = text.find(end, begin + len(start)) if begin != -1 else -1
        if begin == -1 or finish == -1:
            return {**entry, "status": "missing-block"}
        actual = sha256_text(text[begin:finish + len(end)])
        entry["actual"] = actual
        return {**entry, "status": "ok" if actual == expected else "drift"}

    raise ValueError(f"неизвестный kind артефакта в манифесте: {kind!r}")


def find_untracked(repo: pathlib.Path, artifacts, tracked) -> list:
    """Advisory: файлы управляемых каталогов, отсутствующие в манифесте."""
    directories = set()
    for artifact in artifacts:
        if artifact.get("kind") == "copy" and isinstance(artifact.get("path"), str):
            directories.add(str(pathlib.PurePosixPath(artifact["path"]).parent))
    untracked = []
    for relative_dir in sorted(directories):
        # Корень репозитория не сканируем: файл инструкций (AGENTS.md) лежит рядом
        # с пользовательскими файлами — они не «untracked» управляемого каталога.
        if relative_dir in (".", ""):
            continue
        directory = repo / relative_dir
        try:
            entries = sorted(directory.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.name == "manifest.json" or not entry.is_file():
                continue
            if entry.suffix.lower() not in MANAGED_SUFFIXES:
                continue
            relative = entry.relative_to(repo).as_posix()
            if relative not in tracked:
                untracked.append(relative)
    return sorted(untracked)


def main(argv):
    parser = argparse.ArgumentParser(
        description="Read-only проверка дрейфа управляемого контента AI-SDLC kit.")
    parser.add_argument("--repo", required=True, help="абсолютный путь к целевому репозиторию")
    parser.add_argument("--manifest", default=None,
                        help="явный путь к manifest.json (относительно --repo или абсолютный)")
    parser.add_argument("--strict", action="store_true",
                        help="код 1 при дрейфе или пропаже (для гейта CI)")
    parser.add_argument("--json", action="store_true", help="вывод в JSON")
    args = parser.parse_args(argv)

    try:
        repo = pathlib.Path(args.repo).resolve()
        if not repo.is_dir():
            raise ValueError(f"Каталог {repo} не существует.")
        manifest_path, manifest = find_manifest(repo, args.manifest)
        results = [check_artifact(repo, artifact) for artifact in manifest["artifacts"]]
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2

    tracked = {entry["path"] for entry in results}
    try:
        untracked = find_untracked(repo, manifest["artifacts"], tracked)
    except ValueError:
        untracked = []

    summary = {status: 0 for status in ("ok", *FAILING)}
    for entry in results:
        summary[entry["status"]] = summary.get(entry["status"], 0) + 1
    summary["artifacts"] = len(results)
    summary["untracked"] = len(untracked)
    failures = sum(summary[status] for status in FAILING)

    manifest_rel = manifest_path.relative_to(repo).as_posix()
    result = {
        "repo": str(repo),
        "manifest": manifest_rel,
        "host": manifest.get("host"),
        "profile": manifest.get("profile"),
        "artifacts": results,
        "untracked": untracked,
        "summary": summary,
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if args.strict and failures else 0

    print(f"Репозиторий: {repo}")
    print(f"Манифест:    {manifest_rel} "
          f"(host={manifest.get('host')}, profile={manifest.get('profile')})")
    print(f"Артефактов:  {len(results)}")

    print("\n== Управляемый контент ==")
    problems = [entry for entry in results if entry["status"] != "ok"]
    if not problems:
        print("дрейфа нет — управляемые артефакты совпадают с манифестом")
    for entry in problems:
        if entry["status"] == "drift":
            print(f"drift        {entry['path']} "
                  f"(ожидался {entry['expected'][:12]}, получен {str(entry['actual'])[:12]})")
        else:
            print(f"{entry['status']:<12} {entry['path']}")
    if untracked:
        print("\nuntracked (advisory, не в манифесте):")
        for relative in untracked:
            print(f"  {relative}")

    print(f"\nИтог: ok={summary['ok']}, drift={summary['drift']}, "
          f"missing={summary['missing']}, missing-block={summary['missing-block']}, "
          f"untracked={summary['untracked']}")
    if failures and not args.strict:
        print("Advisory: дрейф не блокирует — для гейта запусти с --strict.")
    elif failures:
        print("Дрейф обнаружен: --strict вернул код 1.")
    return 1 if args.strict and failures else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
