#!/usr/bin/env bash
#
# bootstrap.sh — идемпотентное применение переносимого AI-SDLC контура к git-репозиторию.
#
# Хост выбирается флагом --host NAME (по умолчанию trae). Контур один и тот же;
# слой хоста (template/hosts/<NAME>/host.conf) задаёт раскладку: куда класть правила,
# skill, каноническое содержимое и как объявлять MCP-сервер archcore.
#
# Каноническое содержимое кладётся в <HOST_NEUTRAL_ROOT>:
#   playbooks/ spec-package/ contracts/ context/ metrics/ tools/ agents/ hosts/
# Правила — в <HOST_RULES_DIR>; skill egm-review — в <HOST_SKILLS_DIR>/egm-review.
# Корневой файл инструкций хоста (HOST_AGENTS_FILE: AGENTS.md | CLAUDE.md | GEMINI.md)
# получает managed-блок ai-sdlc-toolkit.
#
# НЕ создаёт .archcore/ — это отдельный шаг `archcore init` (см. ONBOARDING.md).
#
# Использование:
#   ./bootstrap.sh --repo /abs/path/to/repo [опции]
#
# Опции:
#   --repo PATH          абсолютный путь к целевому git-репозиторию (обязателен)
#   --host NAME          агентный хост из template/hosts/ (по умолчанию: trae)
#   --mode full|lite     состав контура (по умолчанию — режим из манифеста, иначе full)
#   --project-name NAME  имя проекта (по умолчанию — basename репозитория)
#   --doc-root PATH      путь к канонической документации (по умолчанию — авто-детект)
#   --baseline-target BL  целевой Baseline MWG (по умолчанию — Widely available)
#   --profile NAME       профиль из template/profiles/<NAME> (напр. algoinsight)
#   --with-ci            дополнительно положить workflow в .github/workflows/
#   --dry-run            показать план, ничего не записывать
#   --no-backup          не сохранять состояние A в .sdlc-backup-A/

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE_DIR="$SCRIPT_DIR/template"
# Версия и коммит kit фиксируются в <NEUTRAL_ROOT>/manifest.json целевого репозитория,
# чтобы потребитель мог сопоставить установленный контур с версией kit (drift/аудит).
KIT_VERSION="$(cat "$SCRIPT_DIR/VERSION" 2>/dev/null || true)"
KIT_VERSION="${KIT_VERSION:-unknown}"
KIT_COMMIT="$(git -C "$SCRIPT_DIR" rev-parse --short HEAD 2>/dev/null || true)"

REPO=""
HOST="trae"
MODE=""
PROJECT_NAME=""
PROJECT_NAME_EXPLICIT=0
DOC_ROOT=""
BASELINE_TARGET=""
PROFILE=""
WITH_CI=0
DRY_RUN=0
NO_BACKUP=0

usage() {
  cat <<'EOF'
Использование:
  ./bootstrap.sh --repo /abs/path/to/repo [опции]

Опции:
  --repo PATH          абсолютный путь к целевому git-репозиторию (обязателен)
  --host NAME          агентный хост из template/hosts/ (по умолчанию: trae)
  --mode full|lite     состав контура (по умолчанию — режим из манифеста, иначе full)
  --project-name NAME  имя проекта (по умолчанию — basename репозитория)
  --doc-root PATH      путь к канонической документации (по умолчанию — авто-детект)
  --baseline-target BL целевой Baseline MWG (по умолчанию — Widely available)
  --profile NAME       профиль из template/profiles/<NAME> (напр. algoinsight)
  --with-ci            дополнительно положить workflow в .github/workflows/
  --dry-run            показать план, ничего не записывать
  --no-backup          не сохранять состояние A в .sdlc-backup-A/
  -h, --help           показать эту справку
EOF
  exit "${1:-0}"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo|--host|--mode|--project-name|--doc-root|--baseline-target|--profile)
      # Флаг со значением: отсутствие значения — чистый отказ, а не молчаливый `shift 2`.
      [[ $# -ge 2 ]] || { echo "Ошибка: у флага '$1' нет значения." >&2; usage 1; }
      case "$1" in
        --repo)            REPO="$2" ;;
        --host)            HOST="$2" ;;
        --mode)
          case "$2" in
            full|lite) MODE="$2" ;;
            *) echo "Ошибка: неизвестный режим '$2' (доступны: full, lite)." >&2; exit 1 ;;
          esac ;;
        --project-name)    PROJECT_NAME="$2"; PROJECT_NAME_EXPLICIT=1 ;;
        --doc-root)        DOC_ROOT="$2" ;;
        --baseline-target) BASELINE_TARGET="$2" ;;
        --profile)         PROFILE="$2" ;;
      esac
      shift 2 ;;
    --with-ci)      WITH_CI=1; shift ;;
    --dry-run)      DRY_RUN=1; shift ;;
    --no-backup)    NO_BACKUP=1; shift ;;
    -h|--help)      usage 0 ;;
    *) echo "Неизвестный аргумент: $1" >&2; usage 1 ;;
  esac
done

# --- Fail-first preflight ---
[[ -n "$REPO" ]] || { echo "Ошибка: --repo обязателен." >&2; usage 1; }
[[ -d "$TEMPLATE_DIR" ]] || { echo "Ошибка: не найден каталог шаблонов $TEMPLATE_DIR" >&2; exit 1; }
for f in agents-sdlc-block.md rules/sdlc-core.md rules/sdlc-gates.md \
         agents-lite-block.md rules/ai-sdlc-lite.md; do
  [[ -f "$TEMPLATE_DIR/$f" ]] || { echo "Ошибка: нет шаблона $TEMPLATE_DIR/$f" >&2; exit 1; }
done
command -v python3 >/dev/null 2>&1 \
  || { echo "Ошибка: требуется python3." >&2; exit 1; }

# Хост: реестр template/hosts/hosts.conf; неизвестный хост — fail-first.
HOSTS_CONF="$TEMPLATE_DIR/hosts/hosts.conf"
[[ -f "$HOSTS_CONF" ]] || { echo "Ошибка: нет реестра хостов $HOSTS_CONF" >&2; exit 1; }
KNOWN_HOSTS="$(sed -n 's/^HOSTS="\(.*\)".*/\1/p' "$HOSTS_CONF")"
HOST_DIR="$TEMPLATE_DIR/hosts/$HOST"
# Точное сравнение слов реестра (без `grep -qw`): regex-метасимволы и опции
# (`..`, `-v`) не должны совпадать с именем хоста и не должны выводить Usage grep.
host_known=0
for known in $KNOWN_HOSTS; do
  if [[ "$HOST" == "$known" ]]; then host_known=1; break; fi
done
if [[ $host_known -eq 0 || ! -d "$HOST_DIR" ]]; then
  echo "Ошибка: неизвестный хост '$HOST' (доступны: $KNOWN_HOSTS)." >&2
  exit 1
fi
[[ -f "$HOST_DIR/host.conf" ]] || { echo "Ошибка: нет $HOST_DIR/host.conf" >&2; exit 1; }

# archcore обязателен только когда хост объявляет MCP-сервер (HOST_MCP_MODE != none).
# Хост-нейтральный адаптер (generic/pi) раскладывается без MCP и не требует archcore.
HOST_MCP_MODE_VAL="$(sed -n 's/^HOST_MCP_MODE=//p' "$HOST_DIR/host.conf")"
if [[ "${HOST_MCP_MODE_VAL:-merge-json}" == "none" ]]; then
  ARCHCORE_BIN="$(command -v archcore || echo archcore)"
else
  ARCHCORE_BIN="$(command -v archcore || true)"
  [[ -n "$ARCHCORE_BIN" ]] \
    || { echo "Ошибка: archcore не найден в PATH. Установи Archcore CLI и добавь в PATH." >&2; exit 1; }
fi

# Профиль: fail-first, если запрошен неизвестный профиль (без записи в целевой репо).
# Имя профиля — один компонент пути (без '/' и не '.'/'..'): иначе '..' подхватывал
# template/rules как профильные правила и дублировал базовые инварианты.
PROFILE_DIR=""
PROFILE_DOC_ROOT=""
PROFILE_GRAPHIFY=0
if [[ -n "$PROFILE" ]]; then
  if [[ "$PROFILE" == */* || "$PROFILE" == "." || "$PROFILE" == ".." ]]; then
    echo "Ошибка: некорректное имя профиля '$PROFILE' (ожидается один компонент пути)." >&2
    exit 1
  fi
  PROFILE_DIR="$TEMPLATE_DIR/profiles/$PROFILE"
  [[ -d "$PROFILE_DIR" ]] \
    || { echo "Ошибка: неизвестный профиль '$PROFILE' (нет $PROFILE_DIR)." >&2; exit 1; }
  [[ -f "$PROFILE_DIR/profile.conf" ]] \
    || { echo "Ошибка: у профиля '$PROFILE' нет $PROFILE_DIR/profile.conf." >&2; exit 1; }
  while IFS='=' read -r key val; do
    case "${key// /}" in
      ''|\#*) continue ;;
      DOC_ROOT_DEFAULT)     PROFILE_DOC_ROOT="$val" ;;
      RUN_GRAPHIFY_INSTALL) PROFILE_GRAPHIFY="$val" ;;
    esac
  done < "$PROFILE_DIR/profile.conf"
fi

# Платформа Graphify нужна только при RUN_GRAPHIFY_INSTALL=1. Пустой HOST_GRAPHIFY_PLATFORM
# (например, у generic) не блокирует установку: git-независимый процесс не отменяется
# отсутствием graphify — ниже печатается предупреждение и шаг пропускается.
GRAPHIFY_PLATFORM=""
if [[ "$PROFILE_GRAPHIFY" == "1" ]]; then
  GRAPHIFY_PLATFORM="$(sed -n 's/^HOST_GRAPHIFY_PLATFORM=//p' "$HOST_DIR/host.conf")"
fi

[[ -d "$REPO" ]] || { echo "Ошибка: каталог $REPO не существует." >&2; exit 1; }
REPO="$(cd "$REPO" && pwd)"
git -C "$REPO" rev-parse --is-inside-work-tree >/dev/null 2>&1 \
  || { echo "Ошибка: $REPO не является git-репозиторием." >&2; exit 1; }

# --- Авто-детект параметров ---
[[ -n "$PROJECT_NAME" ]] || PROJECT_NAME="$(basename "$REPO")"
# Кандидаты авто-детекта DOC_ROOT задаёт адаптер хоста (HOST_DOC_ROOT_CANDIDATES);
# ядро не хардкодит `.trae/specs` — этот путь специфичен для TRAE.
HOST_DOC_CANDIDATES="$(sed -n 's/^HOST_DOC_ROOT_CANDIDATES=//p' "$HOST_DIR/host.conf")"
HOST_DOC_CANDIDATES="${HOST_DOC_CANDIDATES:-docs/spec docs}"
if [[ -z "$DOC_ROOT" ]]; then
  for cand in $HOST_DOC_CANDIDATES; do
    if [[ -d "$REPO/$cand" ]]; then DOC_ROOT="$cand"; break; fi
  done
fi
[[ -n "$DOC_ROOT" ]] || DOC_ROOT="$PROFILE_DOC_ROOT"

echo "Репозиторий:  $REPO"
echo "Хост:         $HOST"
echo "Проект:       $PROJECT_NAME"
echo "DOC_ROOT:     ${DOC_ROOT:-<не найден — нейтральная формулировка>}"
echo "Baseline:     ${BASELINE_TARGET:-<по умолчанию MWG>}"
echo "Профиль:      ${PROFILE:-<нет>}"
echo "archcore:     $ARCHCORE_BIN"
echo "Режим:        $([[ $DRY_RUN -eq 1 ]] && echo 'dry-run' || echo 'apply')"
echo "with-ci:      $WITH_CI"
echo ""

# --- Мутации: python3 (кроссплатформенно, идемпотентно) ---
python3 - "$REPO" "$TEMPLATE_DIR" "$ARCHCORE_BIN" "$PROJECT_NAME" "$DOC_ROOT" \
         "$BASELINE_TARGET" "$WITH_CI" "$DRY_RUN" "$NO_BACKUP" "$PROFILE_DIR" "$HOST_DIR" \
         "$PROJECT_NAME_EXPLICIT" "$KIT_VERSION" "$KIT_COMMIT" "$MODE" <<'PY'
"""Применяет шаблоны kit ai-sdlc к целевому репозиторию (идемпотентно)."""

import copy
import hashlib
import json
import pathlib
import re
import shutil
import stat
import sys

# Валидация TOML-конфигов хоста (merge-toml). Стандартный `tomllib` доступен с
# Python 3.11; на более старых версиях пробуем опциональный backport `tomli`, а при
# его отсутствии деградируем — слияние и защитные проверки всё равно работают,
# но об отключённой TOML-валидации печатается предупреждение (нужен merge-toml).
try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    try:
        import tomli as tomllib
    except ModuleNotFoundError:
        tomllib = None

(
    repo_raw,
    template_raw,
    archcore_bin,
    project_name,
    doc_root,
    baseline_target,
    with_ci_raw,
    dry_run_raw,
    no_backup_raw,
    profile_dir_raw,
    host_dir_raw,
    project_name_explicit_raw,
    kit_version,
    kit_commit,
    mode_arg,
) = sys.argv[1:16]

project_name_explicit = project_name_explicit_raw == "1"

repo = pathlib.Path(repo_raw).resolve()
template = pathlib.Path(template_raw).resolve()
with_ci = with_ci_raw == "1"
dry_run = dry_run_raw == "1"
no_backup = no_backup_raw == "1"
profile_dir = pathlib.Path(profile_dir_raw).resolve() if profile_dir_raw else None
host_dir = pathlib.Path(host_dir_raw).resolve()


def read_conf(path: pathlib.Path) -> dict:
    conf = {}
    if not path.is_file():
        return conf
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        conf[key.strip()] = val.strip()
    return conf


host = read_conf(host_dir / "host.conf")
host_name = host.get("HOST_NAME", "trae")
host_status = host.get("HOST_STATUS", "reference")
neutral_root = host.get("HOST_NEUTRAL_ROOT", ".trae/ai-sdlc")
rules_rel = host.get("HOST_RULES_DIR", ".trae/rules")
skills_rel = host.get("HOST_SKILLS_DIR", ".trae/skills")
# Корневой файл инструкций хоста: AGENTS.md (по умолчанию), CLAUDE.md, GEMINI.md.
agents_rel = host.get("HOST_AGENTS_FILE", "AGENTS.md")
# Шапка правил: trae (alwaysApply/globs — как есть) | claude (description/paths) | none.
rule_frontmatter = host.get("HOST_RULE_FRONTMATTER", "none")
mcp_rel = host.get("HOST_MCP_PATH", ".trae/mcp.json")
mcp_mode = host.get("HOST_MCP_MODE", "merge-json")
mcp_tmpl_rel = host.get("HOST_MCP_TEMPLATE", "").strip()
mcp_key = host.get("HOST_MCP_JSON_KEY", "mcpServers")
mcp_union = [x.strip() for x in host.get("HOST_MCP_JSON_UNION", "").split(",") if x.strip()]

# Fail-first не сработал, но валидация TOML недоступна: предупреждаем, что защита
# от битого TOML-конфига хоста (merge-toml) отключена. Не отказ — слияние работает.
if mcp_mode == "merge-toml" and tomllib is None:
    print("Внимание: tomllib недоступен (Python < 3.11 без `tomli`) — "
          "валидация TOML-конфига хоста (merge-toml) пропущена.")

# Fail-first: шаблон MCP-конфига обязателен при mcp_mode != none и проверяется
# до любых записей в целевой репозиторий. Путь задаётся в host.conf относительно template/.
mcp_tmpl_path = (template / mcp_tmpl_rel) if mcp_tmpl_rel else None
if mcp_mode != "none" and (mcp_tmpl_path is None or not mcp_tmpl_path.is_file()):
    raise SystemExit(
        f"Ошибка: нет шаблона MCP-конфига хоста "
        f"(HOST_MCP_TEMPLATE={mcp_tmpl_rel!r} в {host_dir}/host.conf)"
    )

required_groups = {
    "playbooks": ("README.md", "ios.md", "android.md", "node.md", "python.md", "kotlin-jvm.md", "web.md"),
    "agents": ("egm-comprehension.md", "egm-critic.md", "egm-readiness.md", "egm-zoom-out.md"),
    "spec-package": ("README.md", "SPEC.tmpl.md", "traceability.md", "evidence-bundle.md",
                     "security-checklist.md", "observation-loop.md"),
    "contracts": ("README.md",),
    "context": ("compilation.md",),
    "metrics": ("sdd-metrics.md",),
    "hosts": ("README.md", "hosts.conf"),
    "tools": ("README.md", "sdd_audit.py", "web-legacy-scan.py", "toolkit-drift.py",
              "debt-ratchet.py", "docs-lint.py", "review-risk.py", "skill-index.py",
              "context-pack.py"),
    "skill/egm-review": ("SKILL.md",),
}
for directory, names in required_groups.items():
    for name in names:
        source = template / directory / name
        if not source.is_file():
            raise SystemExit(f"Ошибка: обязательный ресурс отсутствует или не обычный файл: {source}")

# Fail-first: шаблон CI-workflow обязателен при --with-ci и проверяется до записей.
ci_tmpl = template / "ci" / "sdlc-gates.yml.tmpl"
if with_ci and not ci_tmpl.is_file():
    raise SystemExit(f"Ошибка: нет шаблона CI-workflow {ci_tmpl} (--with-ci)")


def validate_token_value(flag: str, value: str, auto: bool = False) -> None:
    """Отклоняет значения, ломающие генерируемый Markdown, до любых записей.

    Помимо C0/DEL отвергаются C1 и Unicode-разделители строк (`\\u2028`/`\\u2029`),
    которыми YAML/Markdown могут разбить или подделать шапку, а также HTML-комментарии
    (`<!--`/`-->`) — иначе значение подделывает managed-маркеры `AGENTS.md`.

    `auto=True` — значение получено не от пользователя, а авто-детектом (basename
    репозитория): сообщение об ошибке не должно винить флаг, который не передавали.
    """
    if any(ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F or ch in "\u2028\u2029"
           for ch in value) or "`" in value or "{{" in value or "}}" in value \
            or "<!--" in value or "-->" in value:
        if auto:
            raise SystemExit(
                f"Ошибка: имя каталога репозитория недопустимо как PROJECT_NAME "
                f"(control-символы, backtick, HTML-комментарий или шаблонные скобки): "
                f"{value!r}; задай --project-name явно."
            )
        raise SystemExit(
            f"Ошибка: недопустимое значение {flag} (control-символы, backtick, "
            f"HTML-комментарий или шаблонные скобки): {value!r}"
        )


def validate_doc_root(value: str) -> None:
    """DOC_ROOT попадает в генерируемые правила: путь должен быть относительным.

    Обратные слэши (Windows-разделитель) отклоняются — в токенах и `--doc-root`
    это не путь внутри POSIX-репозитория. Несуществующий каталог не блокирует
    установку (правила рендерятся), но даёт предупреждение.
    """
    pure = pathlib.PurePath(value)
    if pure.is_absolute() or ".." in pure.parts:
        raise SystemExit(
            f"Ошибка: --doc-root должен быть относительным путём внутри репозитория: {value!r}"
        )
    if "\\" in value:
        raise SystemExit(
            f"Ошибка: --doc-root не должен содержать обратные слэши (Windows-разделитель): {value!r}"
        )
    if not (repo / value).is_dir():
        print(f"Внимание: каталог --doc-root {value!r} не существует в репозитории — "
              f"правила всё равно рендерятся, но locus может быть некорректен.")


validate_token_value("--project-name", project_name, auto=not project_name_explicit)
if doc_root:
    validate_token_value("--doc-root", doc_root)
    validate_doc_root(doc_root)

# Baseline MWG: допустимы только статусы Baseline (см. спека MWG, Failure Behavior #2).
BASELINE_ALLOWED = ("Limited availability", "Newly available", "Widely available")
if baseline_target:
    validate_token_value("--baseline-target", baseline_target)
    if baseline_target not in BASELINE_ALLOWED:
        raise SystemExit(
            f"Ошибка: неизвестное значение --baseline-target {baseline_target!r}; "
            f"допустимо: {', '.join(BASELINE_ALLOWED)}."
        )

# Режим контура: `full` — полный состав, `lite` — одно правило процесса и короткий
# managed-блок. Без --mode режим берётся из манифеста нейтрального корня хоста.
MAIN_RULES = {"full": "sdlc-core.md", "lite": "ai-sdlc-lite.md"}


def read_manifest(path: pathlib.Path):
    """Манифест контура: словарь, `None` (файла нет) или `False` (не читается)."""
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return data if isinstance(data, dict) else False


def manifest_mode(data: dict, path: pathlib.Path) -> str:
    """Режим из манифеста; записи о режиме нет у версий kit до его появления."""
    value = data.get("mode", "full")
    if not isinstance(value, str) or value not in MAIN_RULES:
        raise SystemExit(f"Ошибка: неизвестный режим в {path}: {value!r} "
                         f"(допустимо: {', '.join(MAIN_RULES)}).")
    return value


own_root = repo / neutral_root
manifests = {}
for conf_path in sorted(host_dir.parent.glob("*/host.conf")):
    root = read_conf(conf_path).get("HOST_NEUTRAL_ROOT")
    if root:
        path = repo / root / "manifest.json"
        manifests[path] = read_manifest(path)
installed = manifests.get(own_root / "manifest.json") or None
installed_mode = manifest_mode(installed, own_root / "manifest.json") if installed else None
mode = mode_arg or installed_mode or "full"
switching = installed_mode is not None and installed_mode != mode
print(f"Состав:       {mode}")

if mode == "lite":
    for flag, used in (("--profile", profile_dir), ("--with-ci", with_ci),
                       ("--baseline-target", baseline_target)):
        if used:
            raise SystemExit(f"Ошибка: {flag} не поддерживается в режиме lite.")
    if installed and installed.get("profile"):
        raise SystemExit(
            f"Ошибка: в проекте установлен профиль {installed['profile']!r}; режим lite "
            f"профили не поддерживает. Оставь режим full."
        )
    for path, data in manifests.items():
        if data is False:
            raise SystemExit(f"Ошибка: не удалось прочитать {path}; установленный режим "
                             f"неизвестен. Восстанови манифест и повтори запуск.")

# Корневой файл инструкций у хостов может быть общим, поэтому режим один на репозиторий.
for path, data in manifests.items():
    if not data or manifest_mode(data, path) == mode:
        continue
    names = data.get("hosts") if isinstance(data.get("hosts"), list) else []
    others = sorted({name for name in [data.get("host"), *names]
                     if isinstance(name, str) and name != host_name})
    if others:
        raise SystemExit(
            f"Ошибка: другой хост использует режим {manifest_mode(data, path)}: "
            f"{', '.join(others)}. В репозитории допустим один режим для всех хостов."
        )

installed_artifacts = [entry for entry in (installed or {}).get("artifacts") or []
                       if isinstance(entry, dict) and isinstance(entry.get("path"), str)]
recorded_paths = {entry["path"] for entry in installed_artifacts}
other_mode = "lite" if mode == "full" else "full"
other_rule = f"{rules_rel}/{MAIN_RULES[other_mode]}"
if (repo / other_rule).exists() and other_rule not in recorded_paths:
    raise SystemExit(
        f"Ошибка: {other_rule} — правило режима {other_mode}, которого нет в манифесте. "
        f"Два главных правила противоречат друг другу. Если прерван переход на "
        f"{other_mode}, повтори его с --mode {other_mode}; иначе убери файл сам."
    )

TOKENS = {
    "PROJECT_NAME": project_name,
    "REPO_PATH": str(repo),
    "ARCHCORE_BIN": archcore_bin,
    # Значение — чистый путь: markdown-обрамление добавляют шаблоны-проза (rules/agents),
    # а YAML-front-matter (`locus`) получает путь без backticks. При пустом DOC_ROOT
    # подставляется `<не задан>` — это не путь, а явный маркер «укажи --doc-root»
    # (иначе в `locus:` попадала прозаическая строка, непригодная для --doc-root).
    "DOC_ROOT": doc_root if doc_root else "<не задан>",
    # Целевой Baseline MWG: значение подставляет потребитель; иначе — дефолт набора MWG.
    "BASELINE_TARGET": baseline_target if baseline_target else "Widely available",
    "HOST": host_name,
    "HOST_STATUS": host_status,
    "NEUTRAL_ROOT": neutral_root,
    "RULES_DIR": rules_rel,
    "SKILLS_DIR": skills_rel,
    "AGENTS_FILE": agents_rel,
    "MAIN_RULE": f"{rules_rel}/{MAIN_RULES[mode]}",
    # Процессные точки привязки адаптера: имя процедуры triage (первый шаг Mandatory
    # workflow) и post-code review (Gate 5); `none` — встроенная процедура правил.
    "TRIAGE_SKILL": host.get("HOST_TRIAGE_SKILL", "none"),
    "REVIEW_SKILL": host.get("HOST_REVIEW_SKILL", "none"),
}

START = "<!-- ai-sdlc-toolkit:start -->"
END = "<!-- ai-sdlc-toolkit:end -->"
# Managed-маркеры для TOML-конфигов хоста (комментарии `#`): merge-toml вкладывает
# фрагмент MCP между ними, пользовательская часть файла сохраняется.
TOML_START = "# ai-sdlc-toolkit:start"
TOML_END = "# ai-sdlc-toolkit:end"
TOKEN_RE = re.compile(r"\{\{([A-Z_]+)\}\}")
pending_writes = {}
# Реестр управляемых артефактов для manifest.json: заполняется на каждой
# управляемой записи независимо от того, изменился ли файл, — поэтому манифест
# детерминирован при повторном прогоне (нужно для идемпотентности `make verify`).
managed_artifacts = []


def record_managed(path: pathlib.Path, content: str, kind: str, **extra) -> None:
    """Фиксирует управляемый артефакт (путь, вид, SHA-256 содержимого)."""
    managed_artifacts.append({
        "path": path.relative_to(repo).as_posix(),
        "kind": kind,
        "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        **extra,
    })


def apply_rule_frontmatter(text: str, mode: str) -> str:
    """Приводит YAML-шапку файла правил к формату хоста.

    `trae` — оставить как есть (alwaysApply/globs); `claude` — `globs` → `paths`,
    `alwaysApply` убрать; `none` — шапку убрать (плоский Markdown). Ядро правил
    хранит TRAE-совместимую шапку, а слой адаптера хост-нейтрализует её.
    """
    if mode not in ("trae", "claude", "none"):
        raise SystemExit(f"Ошибка: неизвестный HOST_RULE_FRONTMATTER '{mode}'.")
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return text
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise SystemExit("Ошибка: не закрыта YAML-шапка файла правил.")
    if mode == "trae":
        return text
    if mode == "none":
        return "\n".join(lines[end + 1:]).lstrip("\n")
    head = []
    for line in lines[1:end]:
        key, sep, val = line.partition(":")
        if key.strip() == "globs":
            # Пустой список глобов → unconditional rule: ключ `paths` опускается
            # (в Claude Code пустой `paths:` невалиден/неоднозначен).
            if val.strip():
                head.append(f"paths:{val}")
        elif key.strip() == "alwaysApply":
            continue
        else:
            head.append(line)
    return "\n".join(["---", *head, "---", *lines[end + 1:]])


def render_toml(text: str) -> str:
    """Рендер токенов с экранированием под TOML basic string.

    Значения подставляются в строки в двойных кавычках (`command = "..."`,
    `args = [...]`), поэтому кавычки и обратные слэши (в т.ч. Windows-пути
    `C:\\Users\\...`) обязаны экранироваться — иначе конфиг становится
    синтаксически невалидным TOML. Экранирование JSON-строки (`json.dumps`)
    совместимо с TOML basic string.
    """
    return TOKEN_RE.sub(
        lambda m: json.dumps(TOKENS[m.group(1)], ensure_ascii=False)[1:-1]
        if m.group(1) in TOKENS else m.group(0), text)


def render(text: str) -> str:
    # Одиночный проход: подставленные значения не сканируются повторно (нет каскада).
    return TOKEN_RE.sub(lambda m: TOKENS.get(m.group(1), m.group(0)), text)


# Таблица Archcore в TOML-конфиге хоста: дубликат ломает файл.
TOML_TABLE_RE = re.compile(r"^\[\s*mcp_servers\s*\.\s*archcore\s*\]")


def validate_toml(path: pathlib.Path, text: str, when: str) -> None:
    """Fail-first валидация TOML (при доступном tomllib; иначе пропускается)."""
    if tomllib is None or not text.strip():
        return
    try:
        tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise SystemExit(f"Ошибка: {path} — невалидный TOML ({when}): {exc}")


def reject_conflicting_toml_table(lines, start, end, path: pathlib.Path) -> None:
    """Отказ, если `[mcp_servers.archcore]` объявлена вне managed-блока.

    `archcore init --agent codex-cli` пишет свою секцию без managed-маркеров;
    последующее слияние дало бы дубликат таблицы и невалидный TOML.
    """
    for index, line in enumerate(lines):
        if start is not None and start <= index <= end:
            continue
        if TOML_TABLE_RE.match(line.strip()):
            raise SystemExit(
                f"Ошибка: {path} уже содержит таблицу [mcp_servers.archcore] вне "
                f"managed-блока ai-sdlc-toolkit (например, после "
                f"`archcore init --agent codex-cli`). Удали эту секцию (или перенеси её "
                f"внутрь маркеров ai-sdlc-toolkit) и повтори слияние."
            )


def reject_absorbed_toml_keys(post: str, path: pathlib.Path) -> None:
    """Отказ, если top-level ключ после `TOML_END` поглощается таблицей блока."""
    for line in post.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("["):
            return  # далее идёт новая таблица — ключи принадлежат ей, не блоку
        raise SystemExit(
            f"Ошибка: {path} содержит top-level ключ после managed-блока "
            f"({stripped!r}); в TOML он поглотится таблицей [mcp_servers.archcore]. "
            f"Перенеси managed-блок ai-sdlc-toolkit в конец файла."
        )


def validate_output(path: pathlib.Path, directory: bool = False) -> None:
    """Reject linked managed paths before reading or writing outside the plan."""
    try:
        relative = path.relative_to(repo)
        path.resolve().relative_to(repo)
    except ValueError:
        raise SystemExit(f"Ошибка: управляемый путь выходит за границы репозитория: {path}")
    current = repo
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise SystemExit(f"Ошибка: симлинк в управляемом пути: {current}")
        if current != path and current.exists() and not current.is_dir():
            raise SystemExit(f"Ошибка: родительский путь не является каталогом: {current}")
    if path.exists():
        info = path.stat()
        valid_type = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)
        if not valid_type:
            raise SystemExit(f"Ошибка: неверный тип управляемого пути: {path}")
        if not directory and info.st_nlink > 1:
            raise SystemExit(f"Ошибка: hardlink в управляемом пути: {path}")


def existing_newline(path: pathlib.Path) -> str:
    """Сохраняет перевод строк существующего файла (CRLF или LF)."""
    if not path.exists():
        return "\n"
    try:
        return "\r\n" if b"\r\n" in path.read_bytes() else "\n"
    except OSError:
        return "\n"


def read_text_checked(path: pathlib.Path) -> str:
    """Читает управляемый файл; не-UTF-8 содержимое — чистый отказ без traceback."""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise SystemExit(f"Ошибка: {path} — файл не в кодировке UTF-8: {exc}")
    except OSError as exc:
        raise SystemExit(f"Ошибка: не удалось прочитать {path}: {exc}")


def write_text(path: pathlib.Path, content: str) -> str:
    """Plans a write; all inputs are validated before any filesystem mutation."""
    validate_output(path)
    existed = path.exists()
    current = pending_writes.get(path)
    if current is None and existed:
        current = read_text_checked(path)
    if current == content:
        return "unchanged"
    pending_writes[path] = content
    return "updated" if existed else "created"


plan_log = []


def report(status: str, path: pathlib.Path) -> None:
    """Буферизует план; статусы печатаются только после применения плана."""
    plan_log.append((status, path))


def flush_plan() -> None:
    for status, path in plan_log:
        prefix = "[dry-run] " if dry_run and status != "unchanged" else ""
        print(f"{prefix}{status:<9} {path}")


def copy_markdown(src_dir: pathlib.Path, dst_dir: pathlib.Path) -> None:
    """Копирует *.md с рендером токенов (идемпотентно)."""
    if not src_dir.is_dir():
        raise SystemExit(f"Ошибка: отсутствует обязательный каталог: {src_dir}")
    for src in sorted(src_dir.glob("*.md")):
        dst = dst_dir / src.name
        content = render(src.read_text(encoding="utf-8"))
        record_managed(dst, content, "copy")
        report(write_text(dst, content), dst)


def copy_raw(src_dir: pathlib.Path, dst_dir: pathlib.Path, suffix: str) -> None:
    """Копирует файлы как есть (без рендера — напр. *.py)."""
    if not src_dir.is_dir():
        raise SystemExit(f"Ошибка: отсутствует обязательный каталог: {src_dir}")
    for src in sorted(src_dir.glob(f"*{suffix}")):
        dst = dst_dir / src.name
        content = src.read_text(encoding="utf-8")
        record_managed(dst, content, "copy")
        report(write_text(dst, content), dst)


def plan_removals() -> list:
    """Файлы прежнего режима: только записанные в манифесте и неизменённые.

    Манифест лежит в репозитории и мог быть исправлен вручную, поэтому путь обязан
    находиться в каталогах, которыми управляет kit.
    """
    kept = {entry["path"] for entry in managed_artifacts}
    managed_roots = [pathlib.PurePosixPath(p) for p in (neutral_root, rules_rel, skills_rel)]
    removals, modified = [], []
    for entry in installed_artifacts:
        relative = pathlib.PurePosixPath(entry["path"])
        if entry.get("kind") != "copy" or entry["path"] in kept:
            continue
        if ".." in relative.parts or not any(root in relative.parents for root in managed_roots):
            raise SystemExit(f"Ошибка: {own_root / 'manifest.json'} — путь вне управляемых "
                             f"каталогов, удаление отменено: {entry['path']!r}")
        path = repo / relative
        validate_output(path)
        if not path.exists():
            continue  # удалён раньше, например прерванным переходом
        digest = hashlib.sha256(read_text_checked(path).encode("utf-8")).hexdigest()
        if digest != entry.get("sha256"):
            modified.append(entry["path"])
        removals.append(path)
    if modified:
        raise SystemExit(
            f"Ошибка: переход на {mode} удалил бы файлы, изменённые вручную: "
            f"{', '.join(sorted(modified))}. Перенеси правки в другое место, верни исходный "
            f"вид запуском с --mode {installed_mode} и повтори переход."
        )
    return removals


# 2. Правила (база + дополнение профиля): один рендер и одна запись на файл —
# итоговый контент считается в памяти до единственного write_text/report.
rule_contents = {}
for name in (("sdlc-core.md", "sdlc-gates.md") if mode == "full" else ("ai-sdlc-lite.md",)):
    content = render((template / "rules" / name).read_text(encoding="utf-8"))
    rule_contents[name] = apply_rule_frontmatter(content, rule_frontmatter)

# 2b. Profile adds project context without replacing the shared invariants.
if profile_dir is not None:
    profile_rules = profile_dir / "rules"
    if profile_rules.is_dir():
        for src in sorted(profile_rules.glob("*.md")):
            content = render(src.read_text(encoding="utf-8"))
            base = template / "rules" / src.name
            if base.is_file():
                base_content = rule_contents.get(src.name) or render(base.read_text(encoding="utf-8"))
                content = base_content.rstrip() + "\n\n" + content.lstrip()
            else:
                # Новое профильное правило без базы: его TRAE-шапка обязана пройти
                # ту же хост-нейтрализацию, что и базовые правила.
                content = apply_rule_frontmatter(content, rule_frontmatter)
            rule_contents[src.name] = content

for name, content in rule_contents.items():
    dst = repo / rules_rel / name
    if name == MAIN_RULES["lite"] and f"{rules_rel}/{name}" not in recorded_paths \
            and dst.exists() and read_text_checked(dst) != content:
        raise SystemExit(
            f"Ошибка: {rules_rel}/{name} отличается от шаблона и не записан в манифесте; "
            f"файл не заменён. Сохрани его под другим именем и повтори запуск."
        )
    record_managed(dst, content, "copy")
    report(write_text(dst, content), dst)

# 3. MCP-конфигурация хоста --------------------------------------------------
if mcp_mode != "none":
    template_text = mcp_tmpl_path.read_text(encoding="utf-8")
    mcp_path = repo / mcp_rel
    validate_output(mcp_path)
    if mcp_mode == "write-file":
        if mcp_tmpl_path.name.endswith(".toml.tmpl"):
            # Одиночный проход с JSON-экранированием: значения не сканируются повторно.
            rendered = TOKEN_RE.sub(
                lambda m: json.dumps(TOKENS[m.group(1)], ensure_ascii=False)[1:-1]
                if m.group(1) in TOKENS else m.group(0), template_text)
        else:
            rendered = render(template_text)
        report(write_text(mcp_path, rendered), mcp_path)
    elif mcp_mode == "merge-json":
        def render_json(value):
            if isinstance(value, str):
                return render(value)
            if isinstance(value, list):
                return [render_json(item) for item in value]
            if isinstance(value, dict):
                return {key: render_json(item) for key, item in value.items()}
            return value

        tmp_data = render_json(json.loads(template_text))
        existing_data = None
        if mcp_path.exists():
            try:
                existing_data = json.loads(read_text_checked(mcp_path))
            except json.JSONDecodeError as exc:
                # OpenCode допускает JSONC, но kit сливает строгий JSON; отказ явный —
                # без риска затереть комментарии пользователя молча.
                raise SystemExit(
                    f"Ошибка: {mcp_path} — невалидный JSON ({exc}). "
                    f"Требуется строгий JSON без комментариев (JSONC не поддерживается)."
                )
            data = copy.deepcopy(existing_data)
        else:
            # Нет файла — берём шаблон целиком (сохраняет $schema и прочие ключи хоста).
            data = tmp_data
        if not isinstance(data, dict):
            raise SystemExit(f"Ошибка: {mcp_path} — ожидался JSON-объект верхнего уровня.")
        servers = data.setdefault(mcp_key, {})
        if not isinstance(servers, dict):
            raise SystemExit(f"Ошибка: {mcp_path} — ключ '{mcp_key}' должен быть объектом.")
        servers.update(tmp_data.get(mcp_key, {}))
        for union_key in mcp_union:
            # Не-списочное пользовательское значение не перезаписываем молча: fail-first.
            if union_key in data and not isinstance(data[union_key], list):
                raise SystemExit(
                    f"Ошибка: {mcp_path} — ключ '{union_key}' должен быть списком; "
                    f"объединение отменено, значение не перезаписано."
                )
            base = data.get(union_key, [])
            if switching:
                base = [x for x in base if x != other_rule]
            extra = tmp_data.get(union_key, [])
            data[union_key] = list(extra) + [x for x in base if x not in extra]
        if existing_data is not None and existing_data == data:
            # Семантика совпала: внешний инструмент (напр. `graphify install`)
            # мог переформатировать файл/убрать завершающий перевод строки —
            # не переписываем, чтобы не плодить ложный `updated`.
            report("unchanged", mcp_path)
        else:
            report(write_text(mcp_path, json.dumps(data, ensure_ascii=False, indent=2) + "\n"), mcp_path)
    elif mcp_mode == "merge-toml":
        # Проектный TOML-конфиг хоста (напр. `.codex/config.toml`): фрагмент
        # вкладывается в managed-маркеры, пользовательская часть сохраняется.
        # Значения экранируются под TOML basic string; входной и итоговый текст
        # валидируются fail-first (при доступном tomllib).
        existing = read_text_checked(mcp_path) if mcp_path.exists() else ""
        validate_toml(mcp_path, existing, "входной")
        lines = existing.split("\n")

        def marker_lines(edge: str):
            pattern = re.compile(rf"^\s*#\s*ai-sdlc-toolkit:{edge}\s*$")
            return [i for i, line in enumerate(lines) if pattern.match(line)]

        start_hits, end_hits = marker_lines("start"), marker_lines("end")
        if start_hits or end_hits:
            if len(start_hits) != 1 or len(end_hits) != 1 or start_hits[0] >= end_hits[0]:
                raise SystemExit(f"Ошибка: неверное число или порядок managed-маркеров в {mcp_path}")
            start_line, end_line = start_hits[0], end_hits[0]
        else:
            start_line = end_line = None
        # Дубликат `[mcp_servers.archcore]` вне managed-блока делает TOML невалидным.
        reject_conflicting_toml_table(lines, start_line, end_line, mcp_path)

        block = f"{TOML_START}\n{render_toml(template_text).rstrip(chr(10))}\n{TOML_END}"
        if start_line is not None:
            pre = "\n".join(lines[:start_line]).rstrip("\n")
            tail = "\n".join(lines[end_line + 1:])
            # Top-level ключ после TOML_END поглотился бы таблицей блока — отказ.
            reject_absorbed_toml_keys(tail, mcp_path)
            post = tail.strip("\n")
            new_text = "\n\n".join(p for p in (pre, block, post) if p.strip()) + "\n"
        else:
            base = existing.rstrip("\n")
            new_text = (base + "\n\n" if base else "") + block + "\n"
        validate_toml(mcp_path, new_text, "итоговый")
        report(write_text(mcp_path, new_text), mcp_path)
    else:
        raise SystemExit(f"Ошибка: неизвестный HOST_MCP_MODE '{mcp_mode}'.")

elif mode == "lite":
    print(f"Внимание: формат MCP для хоста {host_name} не подтверждён — "
          f"подключи Archcore вручную.")

# 4. Каноническое содержимое в нейтральный корень хоста ----------------------
neutral = repo / neutral_root
if mode == "full":
    copy_markdown(template / "playbooks", neutral / "playbooks")
    copy_markdown(template / "agents", neutral / "agents")
    copy_markdown(template / "spec-package", neutral / "spec-package")
    copy_markdown(template / "contracts", neutral / "contracts")
    copy_markdown(template / "context", neutral / "context")
    copy_markdown(template / "metrics", neutral / "metrics")
    copy_markdown(template / "hosts", neutral / "hosts")
    copy_raw(template / "hosts", neutral / "hosts", ".conf")
    copy_raw(template / "tools", neutral / "tools", ".py")
    copy_markdown(template / "tools", neutral / "tools")

    # 5. Skill egm-review --------------------------------------------------------
    skill_src = template / "skill" / "egm-review" / "SKILL.md"
    skill_dst = repo / skills_rel / "egm-review" / "SKILL.md"
    skill_content = render(skill_src.read_text(encoding="utf-8"))
    record_managed(skill_dst, skill_content, "copy")
    report(write_text(skill_dst, skill_content), skill_dst)

# 6. Корневой файл инструкций хоста (AGENTS.md | CLAUDE.md | GEMINI.md) ---------
agents = repo / agents_rel
validate_output(agents)
block_name = "agents-sdlc-block.md" if mode == "full" else "agents-lite-block.md"
block = render((template / block_name).read_text(encoding="utf-8").rstrip("\n"))
text = read_text_checked(agents) if agents.exists() else ""
start_count, end_count = text.count(START), text.count(END)
if start_count or end_count:
    if start_count != 1 or end_count != 1 or text.index(START) >= text.index(END):
        raise SystemExit(f"Ошибка: неверное число или порядок managed-маркеров в {agents}")
    pre = text.split(START)[0].rstrip("\n")
    post = text.split(END, 1)[1].strip("\n")
    new_text = "\n\n".join(p for p in (pre, block, post) if p.strip()) + "\n"
else:
    base = text.rstrip("\n")
    new_text = (base + "\n\n" if base else "") + block + "\n"
report(write_text(agents, new_text), agents)
# Хэш — по управляемому сегменту (block целиком, вместе с маркерами): правка
# пользовательской части файла вне блока не даёт ложного дрейфа.
record_managed(agents, block, "managed-block", start=START, end=END)

# 7. .gitignore --------------------------------------------------------------
gitignore = repo / ".gitignore"
validate_output(gitignore)
ignore_line = ".sdlc-backup-*/"
existing = read_text_checked(gitignore) if gitignore.exists() else ""
if ignore_line in existing.splitlines():
    report("unchanged", gitignore)
else:
    new_ignore = existing
    if new_ignore and not new_ignore.endswith("\n"):
        new_ignore += "\n"
    if new_ignore and not new_ignore.endswith("\n\n"):
        new_ignore += "\n"
    new_ignore += "# локальные бэкапы AI-SDLC (не в git)\n" + ignore_line + "\n"
    report(write_text(gitignore, new_ignore), gitignore)

# 8. CI (опционально) --------------------------------------------------------
if with_ci:
    ci_src = template / "ci" / "sdlc-gates.yml.tmpl"
    ci_dst = repo / ".github" / "workflows" / "ai-sdlc-gates.yml"
    validate_output(ci_dst)
    if ci_dst.exists():
        report("preserved", ci_dst)
    else:
        report(write_text(ci_dst, ci_src.read_text(encoding="utf-8")), ci_dst)

# 9. Манифест управляемых артефактов (детерминированный реестр с SHA-256) -----
# База для read-only drift-проверки (`tools/toolkit-drift.py`): сравнение с
# фактически установленным содержимым, а не повторный рендер шаблонов, поэтому
# смена DOC_ROOT/окружения не вызывает ложного дрейфа. Ключи сортируются для
# детерминизма; сам манифест в свой список артефактов не входит.
#
# Несколько хостов с общим нейтральным корнем (codex/opencode/pi/gemini/generic →
# `.ai-sdlc`) СЛИВАЮТСЯ по ключу host: артефакты других хостов сохраняются (иначе
# apply второго хоста терял бы их из реестра и drift не видел подмену AGENTS.md
# или `.agents/skills/…`). Артефакты помечаются полем `host`; при совпадении пути
# приоритет за текущим хостом.
manifest_path = neutral / "manifest.json"
validate_output(manifest_path)
existing_manifest = None
removals = plan_removals() if switching else []
if manifest_path.is_file():
    try:
        loaded = json.loads(read_text_checked(manifest_path))
        if isinstance(loaded, dict):
            existing_manifest = loaded
    except (OSError, ValueError):
        existing_manifest = None

prior_artifacts = []
extra_hosts = []
if existing_manifest:
    old_host = existing_manifest.get("host")
    for entry in existing_manifest.get("artifacts", []):
        if isinstance(entry, dict):
            entry_host = entry.get("host", old_host)
            if entry_host != host_name:
                prior_artifacts.append(entry)
    extra_hosts = [h for h in existing_manifest.get("hosts", []) if isinstance(h, str)]
    if isinstance(old_host, str) and old_host != host_name:
        extra_hosts.append(old_host)

# Дедупликация по пути: артефакты текущего хоста приоритетнее (общий контент
# разных хостов совпадает, а AGENTS.md/GEMINI.md и каталоги skills — уникальны).
merged = {entry["path"]: entry for entry in prior_artifacts
          if isinstance(entry.get("path"), str)}
for entry in managed_artifacts:
    merged[entry["path"]] = {**entry, "host": host_name}

manifest = {
    "schema": 2,
    "kit": "ai-sdlc",
    "kit_version": kit_version,
    "kit_commit": kit_commit or None,
    "mode": mode,
    "host": host_name,
    "host_status": host_status,
    "hosts": sorted(set(extra_hosts) | {host_name}),
    "profile": profile_dir.name if profile_dir else None,
    "doc_root": doc_root or None,
    "neutral_root": neutral_root,
    "artifacts": sorted(merged.values(), key=lambda item: item["path"]),
}
manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
for path in removals:
    report("removed", path)
report(write_text(manifest_path, manifest_text), manifest_path)

# Workflow принадлежит проекту и остаётся, но мог вызывать удаляемые инструменты.
if switching and mode == "lite":
    workflows = repo / ".github" / "workflows"
    for path in sorted([*workflows.glob("*.yml"), *workflows.glob("*.yaml")]):
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        if any(f"{neutral_root}/tools/" in line and not line.lstrip().startswith("#")
               for line in lines):
            print(f"Внимание: workflow {path.relative_to(repo).as_posix()} вызывает инструменты "
                  f"режима full, которых в lite нет. Убери эти шаги.")

# Only commit the plan after every template and existing config has been read.
backup_dir = repo / ".sdlc-backup-A"
if not no_backup:
    validate_output(backup_dir, directory=True)
    for path in [*pending_writes, *removals]:
        validate_output(backup_dir / path.relative_to(repo))
if no_backup:
    print("Бэкап состояния A: пропущен (--no-backup)")
elif backup_dir.exists():
    print(f"Бэкап состояния A: сохранён без изменений ({backup_dir})")
elif dry_run:
    print(f"[dry-run] Бэкап состояния A: {backup_dir}")
else:
    backup_dir.mkdir()
    saved = 0
    for path in [*pending_writes, *removals]:
        if path.is_file():
            dst = backup_dir / path.relative_to(repo)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dst)
            saved += 1
    print(f"Бэкап состояния A: {backup_dir} (файлов: {saved})")




def remove_planned() -> None:
    """Удаляет файлы прежнего режима и каталоги, которые после этого опустели."""
    for path in removals:
        validate_output(path)
        path.unlink()
        for parent in path.parents:
            if parent == repo or any(parent.iterdir()):
                break
            parent.rmdir()


if not dry_run:
    for path, content in pending_writes.items():
        # Манифест пишется последним: прерванную смену режима можно повторить.
        if path == manifest_path:
            remove_planned()
        validate_output(path)
        if path.exists() and read_text_checked(path) == content:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        newline = existing_newline(path)
        with path.open("w", encoding="utf-8", newline="") as handle:
            handle.write(content.replace("\n", newline) if newline != "\n" else content)

# План печатается последним: строки created/updated не появляются при отказе.
flush_plan()
PY

# --- Профиль: авто-установка graphify (RUN_GRAPHIFY_INSTALL=1) ---------------
if [[ "$PROFILE_GRAPHIFY" == "1" ]]; then
  if [[ -z "$GRAPHIFY_PLATFORM" ]]; then
    echo "Внимание: хост $HOST не задаёт HOST_GRAPHIFY_PLATFORM — шаг graphify пропущен (профиль $PROFILE)."
  elif command -v graphify >/dev/null 2>&1; then
    # `graphify install` не идемпотентен по git: он переписывает целевой конфиг
    # хоста и создаёт `<config>.graphify-bak`. Повторный запуск ломает чистоту
    # дерева, поэтому пропускаем установку, если footprint graphify уже есть.
    HOST_SKILLS_REL="$(sed -n 's/^HOST_SKILLS_DIR=//p' "$HOST_DIR/host.conf")"
    HOST_MCP_REL="$(sed -n 's/^HOST_MCP_PATH=//p' "$HOST_DIR/host.conf")"
    graphify_present=0
    # Проверяем целевые артефакты установки, а не текст MCP-конфига: `grep graphify`
    # по конфигу ложно срабатывает, если сам путь репозитория содержит «graphify»,
    # и не видит `.codex/skills/graphify` (там HOST_SKILLS_DIR=.agents/skills).
    # Хост-специфичные ветки ограничены текущей платформой: иначе установка второго
    # хоста в тот же репозиторий (codex → trae) ложно «пропускается» из-за чужого
    # footprint и graphify не ставится для нового хоста.
    if [[ -n "$HOST_SKILLS_REL" && -e "$REPO/$HOST_SKILLS_REL/graphify" ]] \
       || [[ "$GRAPHIFY_PLATFORM" == "codex" && -e "$REPO/.codex/skills/graphify" ]] \
       || [[ "$GRAPHIFY_PLATFORM" == "opencode" && -e "$REPO/.opencode/plugins/graphify.js" ]] \
       || [[ -n "$HOST_MCP_REL" && -f "$REPO/$HOST_MCP_REL.graphify-bak" ]]; then
      graphify_present=1
    fi
    if [[ $DRY_RUN -eq 1 ]]; then
      if [[ "$graphify_present" -eq 1 ]]; then
        echo "[dry-run] graphify install пропущен (footprint уже присутствует)."
      else
        echo "[dry-run] graphify install --platform $GRAPHIFY_PLATFORM --project (в $REPO)"
      fi
    elif [[ "$graphify_present" -eq 1 ]]; then
      echo "graphify install: пропущен (уже установлен для $GRAPHIFY_PLATFORM)."
    else
      ( cd "$REPO" && graphify install --platform "$GRAPHIFY_PLATFORM" --project >/dev/null )
      echo "graphify install: секция ## graphify обновлена."
    fi
  else
    echo "Внимание: graphify не найден в PATH — пропуск (профиль $PROFILE)."
  fi
fi

echo ""
if [[ $DRY_RUN -eq 1 ]]; then
  echo "Dry-run завершён. Изменения не применялись."
else
  echo "Готово. Дальше: archcore init → проверка MCP → верификация по CHECKLIST.md."
fi
