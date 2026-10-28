#!/usr/bin/env bash
#
# bootstrap.sh — идемпотентное применение переносимого AI-SDLC контура к git-репозиторию.
#
# Кладёт в целевой репозиторий:
#   - <repo>/.trae/rules/sdlc-core.md, sdlc-gates.md
#   - <repo>/.trae/mcp.json                      (merge/create сервера archcore)
#   - <repo>/AGENTS.md                           (managed-блок ai-sdlc-toolkit)
#   - <repo>/.trae/ai-sdlc/playbooks/*.md        (копия polyglot-плейбуков)
#   - <repo>/.trae/ai-sdlc/agents/egm-*.md       (персоны Goldfish-ревью)
#   - <repo>/.trae/skills/egm-review/SKILL.md    (skill Goldfish-ревью)
#   - <repo>/.github/workflows/ai-sdlc-gates.yml (только с --with-ci)
#   - <repo>/.gitignore                          (строка .sdlc-backup-*/)
#   - <repo>/.sdlc-backup-A/                     (бэкап состояния A)
#
# С --profile NAME дополнительно накладываются переопределения профиля
# (template/profiles/<NAME>): правила и настройки (напр. авто-`graphify install`).
#
# НЕ создаёт .archcore/ — это отдельный шаг `archcore init` (см. ONBOARDING.md).
#
# Использование:
#   ./bootstrap.sh --repo /abs/path/to/repo [опции]
#
# Опции:
#   --repo PATH          абсолютный путь к целевому git-репозиторию (обязателен)
#   --project-name NAME  имя проекта (по умолчанию — basename репозитория)
#   --doc-root PATH      путь к канонической документации (по умолчанию — авто-детект)
#   --profile NAME       профиль из template/profiles/<NAME> (напр. algoinsight)
#   --with-ci            дополнительно положить workflow в .github/workflows/
#   --dry-run            показать план, ничего не записывать
#   --no-backup          не сохранять состояние A в .sdlc-backup-A/

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE_DIR="$SCRIPT_DIR/template"

REPO=""
PROJECT_NAME=""
DOC_ROOT=""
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
  --project-name NAME  имя проекта (по умолчанию — basename репозитория)
  --doc-root PATH      путь к канонической документации (по умолчанию — авто-детект)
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
    --repo)         REPO="${2:-}"; shift 2 ;;
    --project-name) PROJECT_NAME="${2:-}"; shift 2 ;;
    --doc-root)     DOC_ROOT="${2:-}"; shift 2 ;;
    --profile)      PROFILE="${2:-}"; shift 2 ;;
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
for f in agents-sdlc-block.md rules/sdlc-core.md rules/sdlc-gates.md mcp.json.tmpl; do
  [[ -f "$TEMPLATE_DIR/$f" ]] || { echo "Ошибка: нет шаблона $TEMPLATE_DIR/$f" >&2; exit 1; }
done
command -v python3 >/dev/null 2>&1 \
  || { echo "Ошибка: требуется python3." >&2; exit 1; }
ARCHCORE_BIN="$(command -v archcore || true)"
[[ -n "$ARCHCORE_BIN" ]] \
  || { echo "Ошибка: archcore не найден в PATH. Установи Archcore CLI и добавь в PATH." >&2; exit 1; }

# Профиль: fail-first, если запрошен неизвестный профиль (без записи в целевой репо).
PROFILE_DIR=""
PROFILE_DOC_ROOT=""
PROFILE_GRAPHIFY=0
if [[ -n "$PROFILE" ]]; then
  PROFILE_DIR="$TEMPLATE_DIR/profiles/$PROFILE"
  [[ -d "$PROFILE_DIR" ]] \
    || { echo "Ошибка: неизвестный профиль '$PROFILE' (нет $PROFILE_DIR)." >&2; exit 1; }
  if [[ -f "$PROFILE_DIR/profile.conf" ]]; then
    while IFS='=' read -r key val; do
      case "${key// /}" in
        ''|\#*) continue ;;
        DOC_ROOT_DEFAULT)     PROFILE_DOC_ROOT="$val" ;;
        RUN_GRAPHIFY_INSTALL) PROFILE_GRAPHIFY="$val" ;;
      esac
    done < "$PROFILE_DIR/profile.conf"
  fi
fi

[[ -d "$REPO" ]] || { echo "Ошибка: каталог $REPO не существует." >&2; exit 1; }
REPO="$(cd "$REPO" && pwd)"
git -C "$REPO" rev-parse --is-inside-work-tree >/dev/null 2>&1 \
  || { echo "Ошибка: $REPO не является git-репозиторием." >&2; exit 1; }

# --- Авто-детект параметров ---
[[ -n "$PROJECT_NAME" ]] || PROJECT_NAME="$(basename "$REPO")"
if [[ -z "$DOC_ROOT" ]]; then
  for cand in "docs/spec" ".trae/specs" "docs"; do
    if [[ -d "$REPO/$cand" ]]; then DOC_ROOT="$cand"; break; fi
  done
fi
[[ -n "$DOC_ROOT" ]] || DOC_ROOT="$PROFILE_DOC_ROOT"

echo "Репозиторий:  $REPO"
echo "Проект:       $PROJECT_NAME"
echo "DOC_ROOT:     ${DOC_ROOT:-<не найден — нейтральная формулировка>}"
echo "Профиль:      ${PROFILE:-<нет>}"
echo "archcore:     $ARCHCORE_BIN"
echo "Режим:        $([[ $DRY_RUN -eq 1 ]] && echo 'dry-run' || echo 'apply')"
echo "with-ci:      $WITH_CI"
echo ""

# --- Мутации: python3 (кроссплатформенно, идемпотентно) ---
python3 - "$REPO" "$TEMPLATE_DIR" "$ARCHCORE_BIN" "$PROJECT_NAME" "$DOC_ROOT" \
         "$WITH_CI" "$DRY_RUN" "$NO_BACKUP" "$PROFILE_DIR" <<'PY'
"""Применяет шаблоны kit ai-sdlc к целевому репозиторию (идемпотентно)."""

import json
import pathlib
import shutil
import sys

(
    repo_raw,
    template_raw,
    archcore_bin,
    project_name,
    doc_root,
    with_ci_raw,
    dry_run_raw,
    no_backup_raw,
    profile_dir_raw,
) = sys.argv[1:10]

repo = pathlib.Path(repo_raw).resolve()
template = pathlib.Path(template_raw).resolve()
with_ci = with_ci_raw == "1"
dry_run = dry_run_raw == "1"
no_backup = no_backup_raw == "1"
profile_dir = pathlib.Path(profile_dir_raw).resolve() if profile_dir_raw else None

TOKENS = {
    "PROJECT_NAME": project_name,
    "REPO_PATH": str(repo),
    "ARCHCORE_BIN": archcore_bin,
    # Значение включает markdown-обрамление, чтобы в шаблонах писать {{DOC_ROOT}} без backticks.
    "DOC_ROOT": f"`{doc_root}`" if doc_root else "Документация проекта",
}

START = "<!-- ai-sdlc-toolkit:start -->"
END = "<!-- ai-sdlc-toolkit:end -->"


def render(text: str) -> str:
    for key, value in TOKENS.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def write_text(path: pathlib.Path, content: str) -> str:
    """Пишет файл; возвращает created | updated | unchanged."""
    existed = path.exists()
    if existed and path.read_text(encoding="utf-8") == content:
        return "unchanged"
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return "updated" if existed else "created"


def report(status: str, path: pathlib.Path) -> None:
    prefix = "[dry-run] " if dry_run and status != "unchanged" else ""
    print(f"{prefix}{status:<9} {path}")


# 1. Бэкап состояния A -------------------------------------------------------
backup_dir = repo / ".sdlc-backup-A"
backup_files = [
    "AGENTS.md",
    ".trae/mcp.json",
    ".trae/rules/sdlc-core.md",
    ".trae/rules/sdlc-gates.md",
]
if no_backup:
    print("Бэкап состояния A: пропущен (--no-backup)")
elif dry_run:
    print(f"[dry-run] Бэкап состояния A: {backup_dir}")
else:
    saved = 0
    for rel in backup_files:
        src = repo / rel
        if src.exists():
            dst = backup_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            saved += 1
    print(f"Бэкап состояния A: {backup_dir} (файлов: {saved})")

# 2. TRAE rules --------------------------------------------------------------
for name in ("sdlc-core.md", "sdlc-gates.md"):
    src = template / "rules" / name
    dst = repo / ".trae" / "rules" / name
    report(write_text(dst, render(src.read_text(encoding="utf-8"))), dst)

# 2b. Профиль: переопределения правил (накладываются поверх базовых) ----------
if profile_dir is not None:
    profile_rules = profile_dir / "rules"
    if profile_rules.is_dir():
        for src in sorted(profile_rules.glob("*.md")):
            dst = repo / ".trae" / "rules" / src.name
            report(write_text(dst, render(src.read_text(encoding="utf-8"))), dst)

# 3. .trae/mcp.json — merge/create сервера archcore --------------------------
mcp_path = repo / ".trae" / "mcp.json"
server = {"command": archcore_bin, "args": ["mcp", "--project", str(repo)]}
if mcp_path.exists():
    raw = mcp_path.read_text(encoding="utf-8")
else:
    # Создание: тот же путь через json.loads/dumps, что и merge — единый формат (идемпотентность).
    raw = render((template / "mcp.json.tmpl").read_text(encoding="utf-8"))
try:
    data = json.loads(raw)
except json.JSONDecodeError as exc:
    raise SystemExit(f"Ошибка: {mcp_path} — невалидный JSON: {exc}")
if not isinstance(data, dict):
    raise SystemExit(f"Ошибка: {mcp_path} — ожидался JSON-объект верхнего уровня.")
servers = data.setdefault("mcpServers", {})
if not isinstance(servers, dict):
    raise SystemExit(f"Ошибка: {mcp_path} — ключ 'mcpServers' должен быть объектом.")
servers["archcore"] = server
report(write_text(mcp_path, json.dumps(data, ensure_ascii=False, indent=2) + "\n"), mcp_path)

# 4. Playbooks ---------------------------------------------------------------
playbooks_src = template / "playbooks"
playbooks_dst = repo / ".trae" / "ai-sdlc" / "playbooks"
if playbooks_src.is_dir():
    for src in sorted(playbooks_src.glob("*.md")):
        report(write_text(playbooks_dst / src.name, src.read_text(encoding="utf-8")),
               playbooks_dst / src.name)

# 4b. Персоны Goldfish-ревью -------------------------------------------------
agents_src = template / "agents"
agents_dst = repo / ".trae" / "ai-sdlc" / "agents"
if agents_src.is_dir():
    for src in sorted(agents_src.glob("*.md")):
        report(write_text(agents_dst / src.name, src.read_text(encoding="utf-8")),
               agents_dst / src.name)

# 4c. Skill egm-review -------------------------------------------------------
skill_src = template / "skill" / "egm-review" / "SKILL.md"
skill_dst = repo / ".trae" / "skills" / "egm-review" / "SKILL.md"
if skill_src.is_file():
    report(write_text(skill_dst, skill_src.read_text(encoding="utf-8")), skill_dst)

# 5. AGENTS.md — managed-блок ------------------------------------------------
agents = repo / "AGENTS.md"
block = render((template / "agents-sdlc-block.md").read_text(encoding="utf-8").rstrip("\n"))
text = agents.read_text(encoding="utf-8") if agents.exists() else ""
if START in text and END in text:
    pre = text.split(START)[0].rstrip("\n")
    post = text.split(END, 1)[1].lstrip("\n")
    new_text = "\n\n".join(p for p in (pre, block, post) if p.strip()) + "\n"
else:
    base = text.rstrip("\n")
    new_text = (base + "\n\n" if base else "") + block + "\n"
report(write_text(agents, new_text), agents)

# 6. .gitignore --------------------------------------------------------------
gitignore = repo / ".gitignore"
ignore_line = ".sdlc-backup-*/"
existing = gitignore.read_text(encoding="utf-8") if gitignore.exists() else ""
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

# 7. CI (опционально) --------------------------------------------------------
if with_ci:
    ci_src = template / "ci" / "sdlc-gates.yml.tmpl"
    ci_dst = repo / ".github" / "workflows" / "ai-sdlc-gates.yml"
    report(write_text(ci_dst, ci_src.read_text(encoding="utf-8")), ci_dst)
PY

# --- Профиль: авто-установка graphify (RUN_GRAPHIFY_INSTALL=1) ---------------
if [[ "$PROFILE_GRAPHIFY" == "1" ]]; then
  if command -v graphify >/dev/null 2>&1; then
    if [[ $DRY_RUN -eq 1 ]]; then
      echo "[dry-run] graphify install --platform trae --project (в $REPO)"
    else
      ( cd "$REPO" && graphify install --platform trae --project >/dev/null )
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
