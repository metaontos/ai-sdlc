**English** | [Русский](python.ru.md)

# Playbook: Python

Stack: Python packages and services. Manager — `uv` (if `uv.lock` / `pyproject.toml` is present),
otherwise `pip` (`requirements.txt`).

## Install

```bash
uv sync                     # from pyproject/uv.lock
uv sync --all-extras        # with extras (if any)
python -m pip install -r requirements.txt   # fallback: pip
```

## Test

```bash
uv run pytest -q
uv run pytest -q path/to/test_file.py::test_name   # targeted
```

## Lint / format

```bash
uvx ruff check .
uvx ruff format --check .
```

## Typecheck

```bash
uvx mypy <package>          # or uv run mypy <package>
```

## Build

```bash
uv build                    # sdist + wheel
```

## Notes

- `uv run` uses the project environment; `uvx` runs a tool one-off.
- If `ruff`/`mypy` aren't configured in the project — report that, don't substitute the config.
