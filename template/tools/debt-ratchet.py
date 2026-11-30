#!/usr/bin/env python3
"""debt-ratchet.py — ratchet структурного долга кода (read-only по умолчанию).

Считает по исходникам репозитория два агрегата (единый «долг» = их сумма):

  * ``oversized-file`` — число файлов длиннее порога строк (по умолчанию 400);
  * ``debt-marker``   — число меток ``TODO``/``FIXME``/``HACK``/``XXX``.

Бюджет — хранимый реестр (``NEUTRAL_ROOT/debt-budget.json``) с этими числами на момент
принятия. Ratchet: рост сверх бюджета блокирует гейт (``--strict`` → код 1), а снижение
можно «защёлкнуть» явным флагом ``--write-budget``.

Инструмент по умолчанию **read-only** и ничего не пишет. Единственная запись — явный
``--write-budget``: он атомарно создаёт ``NEUTRAL_ROOT/debt-budget.json`` (права ``0644``,
либо права уже существующего файла) и может **только снижать** уровень:
``{rule: min(сохранённое, текущее)}``. Поэтому бюджет монотонно не возрастает — поднять
его выше уже принятого уровня невозможно по конструкции.

Порог ``--max-lines`` по умолчанию берётся из самого бюджета (поле ``max_lines``); явное
расхождение с бюджетом под ``--strict`` блокирует гейт, а ``--write-budget`` с другим
порогом отклоняется — иначе смена порога обходила бы ratchet.

Использование:
    python3 debt-ratchet.py --repo /abs/path/to/repo
    python3 debt-ratchet.py --repo . --strict --json
    python3 debt-ratchet.py --repo . --max-lines 500
    python3 debt-ratchet.py --repo . --write-budget      # защёлкнуть (только вниз)

Коды возврата: ``0`` — отчёт (в том числе рост без ``--strict`` и отсутствующий бюджет);
``1`` — только при ``--strict`` и росте долга сверх бюджета; ``2`` — ошибка
аргументов/окружения.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import stat
import sys
import tempfile

# Кандидаты нейтрального корня для авто-обнаружения бюджета (по одному на хосты ядра:
# `.trae/ai-sdlc` для trae, `.ai-sdlc` для остальных адаптеров). Имя совпадает с
# раскладкой `bootstrap.sh`.
DEFAULT_NEUTRAL_ROOTS = (".trae/ai-sdlc", ".ai-sdlc")
BUDGET_NAME = "debt-budget.json"
SCHEMA = 1
METRIC = "ai-sdlc-debt"
DEFAULT_MAX_LINES = 400
# Агрегаты ratchet'а. Порядок фиксирован — он же порядок в отчёте и бюджете.
RULES = ("oversized-file", "debt-marker")
# Исходники, которые считаются структурным долгом. Документы/конфиги/данные сюда не
# входят: TODO в README или lock-файле — не долг кода.
SOURCE_SUFFIXES = frozenset({
    ".py", ".pyi",
    ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".vue", ".svelte",
    ".go", ".rs", ".java", ".kt", ".kts", ".scala", ".groovy",
    ".swift", ".m", ".mm", ".c", ".h", ".cc", ".cpp", ".hpp", ".cs",
    ".rb", ".php", ".lua", ".dart", ".ex", ".exs", ".erl", ".hs", ".clj",
    ".sh", ".bash", ".zsh", ".fish", ".ps1",
    ".sql", ".html", ".htm", ".css", ".scss", ".sass", ".less",
})
# Каталоги, которые не сканируются (плюс любые каталоги с ведущей точкой).
SKIP_DIRS = frozenset({
    "node_modules", "dist", "build", "coverage", "vendor", "bower_components",
    "target", "venv", "__pycache__",
})
MARKER_RE = re.compile(r"\b(?:TODO|FIXME|HACK|XXX)\b")


def iter_sources(root: pathlib.Path):
    """Обходит дерево без следования симлинкам; отдаёт ('file'|'special'|'error', path, exc).

    Симлинки не разворачиваются; каталоги с ведущей точкой и `SKIP_DIRS` пропускаются.
    Специальные файлы (FIFO/socket/устройство) с релевантным расширением не читаются
    (чтение может заблокироваться), но сообщаются как `special`.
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
                yield "file", path, None
            elif path.suffix.lower() in SOURCE_SUFFIXES:
                yield "special", path, "не обычный файл"


def scan_tree(repo: pathlib.Path, max_lines: int):
    """Считает агрегаты долга; нечитаемые артефакты — `inconclusive`, скан продолжается."""
    oversized = []
    marker_files = []
    markers_total = 0
    inconclusive = []
    scanned = 0
    for kind, path, exc in iter_sources(repo):
        try:
            relative = path.resolve().relative_to(repo).as_posix()
        except ValueError:
            relative = path.as_posix()
        if kind != "file":
            inconclusive.append(f"{relative} ({exc})")
            continue
        if path.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as read_exc:
            inconclusive.append(f"{relative} ({read_exc})")
            continue
        scanned += 1
        lines = len(text.splitlines())
        if lines > max_lines:
            oversized.append({"path": relative, "lines": lines})
        count = len(MARKER_RE.findall(text))
        if count:
            marker_files.append({"path": relative, "count": count})
            markers_total += count
    oversized.sort(key=lambda item: (-item["lines"], item["path"]))
    marker_files.sort(key=lambda item: (-item["count"], item["path"]))
    inconclusive.sort()
    current = {"oversized-file": len(oversized), "debt-marker": markers_total}
    current["total"] = sum(current[rule] for rule in RULES)
    return current, oversized, marker_files, inconclusive, scanned


def resolve_budget(repo: pathlib.Path, budget_arg, *, allow_new):
    """Определяет путь бюджета и признак его существования.

    Явный ``--budget`` обязан быть внутри ``repo``; при ``allow_new=False`` — ещё и
    существовать. Без ``--budget`` бюджет ищется авто-обнаружением по нейтральным
    корням; при ``allow_new=True`` и отсутствии бюджета берётся единственный
    существующий нейтральный каталог (иначе — ``--budget``).

    Возвращает ``(path | None, exists)``; ``None`` — бюджета нет и он не требуется
    (это не ошибка: гейт не активен).
    """
    if budget_arg:
        candidate = pathlib.Path(budget_arg)
        if not candidate.is_absolute():
            candidate = repo / candidate
        if allow_new and candidate.is_symlink():
            raise ValueError(f"бюджет — симлинк, отказ записи: {candidate}")
        resolved = candidate.resolve()
        try:
            resolved.relative_to(repo)
        except ValueError:
            raise ValueError(f"бюджет вне репозитория: {candidate}") from None
        if resolved.is_file():
            return resolved, True
        if allow_new:
            return resolved, False
        raise ValueError(f"бюджет не найден или не обычный файл: {candidate}")
    found = [repo / root / BUDGET_NAME for root in DEFAULT_NEUTRAL_ROOTS]
    found = [path for path in found if path.is_file()]
    if len(found) > 1:
        names = ", ".join(path.relative_to(repo).as_posix() for path in found)
        raise ValueError(f"найдено несколько бюджетов ({names}); укажи нужный через --budget")
    if found:
        if allow_new and found[0].is_symlink():
            raise ValueError(f"бюджет — симлинк, отказ записи: {found[0]}")
        return found[0].resolve(), True
    if not allow_new:
        return None, False
    dirs = [repo / root for root in DEFAULT_NEUTRAL_ROOTS if (repo / root).is_dir()]
    if len(dirs) > 1:
        raise ValueError("несколько нейтральных каталогов; укажи --budget")
    if not dirs:
        raise ValueError("нейтральный каталог не найден; укажи --budget")
    return dirs[0] / BUDGET_NAME, False


def load_budget(path: pathlib.Path):
    """Читает и валидирует бюджет; структурные ошибки — чистый отказ (без traceback)."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"{path} — не удалось прочитать бюджет: {exc}")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} — невалидный JSON бюджета: {exc}")
    if not isinstance(data, dict) or data.get("schema") != SCHEMA or data.get("metric") != METRIC:
        raise ValueError(f"{path} — неожиданный формат бюджета (нужны schema={SCHEMA}, metric={METRIC})")
    budget = data.get("budget")
    if not isinstance(budget, dict):
        raise ValueError(f"{path} — поле budget должно быть объектом")
    values = {}
    for rule in RULES:
        value = budget.get(rule)
        if value is None:
            continue  # правило, добавленное в инструмент позже: «дедушкина» поблажка
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{path} — значение budget[{rule!r}] должно быть целым ≥ 0: {value!r}")
        values[rule] = value
    max_lines = data.get("max_lines")
    if max_lines is not None and (isinstance(max_lines, bool) or not isinstance(max_lines, int)):
        raise ValueError(f"{path} — поле max_lines должно быть целым: {max_lines!r}")
    return {"values": values, "max_lines": max_lines}


def emit_budget(current, stored):
    """Защёлкнутый бюджет = минимум по каждому правилу (монотонно не возрастает)."""
    return {rule: min(stored.get(rule, current[rule]), current[rule]) for rule in RULES}


def write_budget(path: pathlib.Path, payload: dict):
    """Атомарно пишет бюджет; отказ при симлинке/hardlink по пути назначения.

    Запись через временный файл рядом с целевым + ``os.replace`` — читатель никогда
    не видит частично записанный бюджет. Итоговые права — ``0644`` (а не ``0600`` от
    ``mkstemp``) либо права уже существующего файла: иначе в git попадал бы приватный
    режим доступа.
    """
    if path.is_symlink():
        raise ValueError(f"бюджет — симлинк, отказ записи: {path}")
    if path.exists():
        if not path.is_file():
            raise ValueError(f"бюджет — не обычный файл, отказ записи: {path}")
        if path.stat().st_nlink > 1:
            raise ValueError(f"бюджет — hardlink, отказ записи: {path}")
        mode = stat.S_IMODE(path.stat().st_mode)
    else:
        mode = 0o644
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".debt-budget-", suffix=".tmp")
    tmp_path = pathlib.Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.chmod(tmp_path, mode)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            tmp_path.unlink()
        except OSError:
            pass
        raise


def main(argv):
    parser = argparse.ArgumentParser(
        description="Read-only ratchet структурного долга кода (oversized-файлы и метки долга).")
    parser.add_argument("--repo", required=True, help="абсолютный путь к целевому репозиторию")
    parser.add_argument("--budget", default=None,
                        help="явный путь к debt-budget.json (относительно --repo или абсолютный)")
    parser.add_argument("--max-lines", type=int, default=None,
                        help="порог «крупного» файла в строках "
                             f"(по умолчанию — из бюджета либо {DEFAULT_MAX_LINES})")
    parser.add_argument("--strict", action="store_true",
                        help="код 1 при росте долга сверх бюджета или расхождении порога "
                             "(для гейта CI)")
    parser.add_argument("--write-budget", action="store_true",
                        help="атомарно записать бюджет (min с сохранённым — только вниз) "
                             "вместо отчёта")
    parser.add_argument("--json", action="store_true", help="вывод отчёта в JSON")
    args = parser.parse_args(argv)

    try:
        repo = pathlib.Path(args.repo).resolve()
        if not repo.is_dir():
            raise ValueError(f"Каталог {repo} не существует.")
        if args.max_lines is not None and args.max_lines < 1:
            raise ValueError(f"--max-lines должен быть положительным: {args.max_lines}")
        budget_path, budget_exists = resolve_budget(repo, args.budget, allow_new=args.write_budget)
        budget_info = load_budget(budget_path) if budget_exists else None
        stored_max_lines = budget_info["max_lines"] if budget_info else None
        # Порог по умолчанию берётся из бюджета, а не из константы CLI: иначе смена
        # --max-lines обходила бы ratchet (см. A05).
        if args.max_lines is not None:
            max_lines = args.max_lines
        elif stored_max_lines is not None:
            max_lines = stored_max_lines
        else:
            max_lines = DEFAULT_MAX_LINES
        threshold_mismatch = (args.max_lines is not None and stored_max_lines is not None
                              and args.max_lines != stored_max_lines)
        if args.write_budget and threshold_mismatch:
            raise ValueError(
                f"--write-budget отклонён: порог {args.max_lines} не совпадает с бюджетом "
                f"({stored_max_lines}); запись бюджета с другим порогом запрещена")
        current, oversized, marker_files, inconclusive, scanned = scan_tree(repo, max_lines)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2

    stored = budget_info["values"] if budget_info else {}

    if args.write_budget:
        values = emit_budget(current, stored)
        payload = {
            "schema": SCHEMA,
            "metric": METRIC,
            "max_lines": max_lines,
            "budget": values,
            "total": sum(values.values()),
        }
        try:
            write_budget(budget_path, payload)
        except (OSError, ValueError) as exc:
            print(f"Ошибка: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
            return 0
        print(f"Бюджет записан: {budget_path.relative_to(repo).as_posix()}")
        print(f"  порог файла: {max_lines} строк")
        for rule in RULES:
            old = stored.get(rule)
            new = values[rule]
            if old is None:
                print(f"  {rule:<16} {new}")
            elif new < old:
                print(f"  {rule:<16} {old} → {new} (защёлкнуто)")
            else:
                print(f"  {rule:<16} {new} (без изменений)")
        print(f"  {'итого':<16} {sum(values.values())}")
        print("Уровень может только снижаться: рост сюда не запишется.")
        return 0

    budget_present = budget_info is not None
    effective = {rule: stored.get(rule, current[rule]) for rule in RULES} if budget_present else None
    exceeded = [rule for rule in RULES if budget_present and current[rule] > effective[rule]]
    growth = bool(exceeded)
    if budget_present:
        total_budget = sum(effective.values())
        delta = {rule: current[rule] - effective[rule] for rule in RULES}
        delta["total"] = current["total"] - total_budget
    else:
        total_budget = None
        delta = None

    result = {
        "repo": str(repo),
        "budget_file": budget_path.relative_to(repo).as_posix() if budget_path else None,
        "max_lines": max_lines,
        "status": "growth" if growth else ("ok" if budget_present else "no-budget"),
        "scanned": scanned,
        "inconclusive": inconclusive,
        "current": current,
        "budget": ({**effective, "total": total_budget} if budget_present else None),
        "delta": delta,
        "exceeded": exceeded,
        "threshold_mismatch": threshold_mismatch,
        "oversized_files": oversized,
        "marker_files": marker_files,
    }
    failing = args.strict and (growth or threshold_mismatch)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if failing else 0

    print(f"Репозиторий: {repo}")
    print(f"Бюджет:      {result['budget_file'] or '<нет>'}")
    print(f"Порог файла: {max_lines} строк; просканировано файлов: {scanned}")
    if inconclusive:
        print(f"inconclusive (не прочитаны): {len(inconclusive)} — {', '.join(inconclusive)}")

    print("\n== Структурный долг ==")
    for rule in RULES:
        if budget_present:
            value = effective[rule]
            d = delta[rule]
            print(f"{rule:<16} {current[rule]:>5}  (бюджет {value})  {'+' if d > 0 else ''}{d}")
        else:
            print(f"{rule:<16} {current[rule]:>5}")
    if budget_present:
        d = delta["total"]
        print(f"{'итого':<16} {current['total']:>5}  (бюджет {total_budget})  {'+' if d > 0 else ''}{d}")
    else:
        print(f"{'итого':<16} {current['total']:>5}")

    if oversized:
        print(f"\nКрупные файлы (>{max_lines} строк, {len(oversized)}):")
        for item in oversized[:10]:
            print(f"  {item['lines']:>6}  {item['path']}")
        if len(oversized) > 10:
            print(f"  … ещё {len(oversized) - 10}")
    if marker_files:
        print(f"\nФайлы с метками долга ({len(marker_files)}):")
        for item in marker_files[:10]:
            print(f"  {item['count']:>6}  {item['path']}")
        if len(marker_files) > 10:
            print(f"  … ещё {len(marker_files) - 10}")

    if threshold_mismatch:
        print(f"\nВнимание: бюджет снят при --max-lines {stored_max_lines}, "
              f"сейчас {max_lines} — сравнение по порогу некорректно.")

    print()
    if not budget_present:
        print("Бюджет не задан — гейт не активен (advisory). Создай бюджет:")
        print("  python3 debt-ratchet.py --repo . --write-budget")
    elif growth:
        print(f"Рост долга сверх бюджета: {', '.join(exceeded)}.")
        if args.strict:
            print("Рост обнаружен: --strict вернул код 1.")
        else:
            print("Advisory: рост не блокирует — для гейта запусти с --strict.")
    elif threshold_mismatch:
        print(f"Порог {max_lines} расходится с бюджетом ({stored_max_lines}).")
        if args.strict:
            print("Расхождение порога: --strict вернул код 1.")
        else:
            print("Advisory: расхождение не блокирует — для гейта запусти с --strict.")
    else:
        print("Роста нет — долг в пределах бюджета.")
        if delta["total"] < 0:
            print("Можно защёлкнуть бюджет: python3 debt-ratchet.py --repo . --write-budget")
    return 1 if failing else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
