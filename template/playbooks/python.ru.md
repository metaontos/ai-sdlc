[English](python.md) | **Русский**

# Playbook: Python

Стек: пакеты и сервисы на Python. Менеджер — `uv` (если есть `uv.lock` / `pyproject.toml`),
иначе `pip` (`requirements.txt`).

## Install

```bash
uv sync                     # из pyproject/uv.lock
uv sync --all-extras        # с extras (если есть)
python -m pip install -r requirements.txt   # fallback: pip
```

## Test

```bash
uv run pytest -q
uv run pytest -q path/to/test_file.py::test_name   # точечно
```

## Lint / format

```bash
uvx ruff check .
uvx ruff format --check .
```

## Typecheck

```bash
uvx mypy <package>          # или uv run mypy <package>
```

## Build

```bash
uv build                    # sdist + wheel
```

## Заметки

- `uv run` использует окружение проекта; `uvx` — одноразовый запуск инструмента.
- Если `ruff`/`mypy` не сконфигурированы в проекте — сообщи об этом, не подменяй конфиг.
