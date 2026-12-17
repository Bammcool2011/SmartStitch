## Agent skills

### Issue tracker

Issues live in GitHub Issues on Bammcool2011/SmartStitch (fork of MechTechnology/SmartStitch), via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical roles with default label strings (needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Repository layout

- `src/smartstitch/` — the application package (`console/`, `core/`, `gui/`). Root entry points `SmartStitchGUI.py` and `SmartStitchConsole.py` add `src/` to `sys.path` and launch it.
- `packaging/` — PyInstaller specs (`uv run pyinstaller packaging/SmartStitch.spec`, `.../SmartStitchNoIcon.spec`).
- `scripts/` — `bootstrap.py` (installs uv + `uv sync`), `formatter.py` (ruff check --fix + ruff format).
- `assets/` — logo files. `docs/agents/` — agent workflow docs. `docs/adr/` and `GLOSSARY.md` — domain docs.
- `core/utils/constants.py` holds runtime paths that are relative to the process working directory (`__logs__/`, `__settings__/`); keep running the app from the repo root.

## Commands

- `uv sync` — create/refresh `.venv` from `pyproject.toml` + `uv.lock` (runtime + dev dependencies). If `uv` is not on PATH (e.g. after `scripts/bootstrap.py` installed it with `pip --user`), use `python -m uv` in place of `uv` in every command.
- `uv run ruff check` / `uv run ruff format` (or `uv run python scripts/formatter.py`).
- `uv run python -m unittest discover -s tests` — tests (`tests/`).
- `uv run smartstitch ...` (console), `uv run smartstitch-gui` (desktop app).
- `requires-python = ">=3.14"`; Python floor is pinned by latest Pillow/numpy/psd-tools and `pyqtdarktheme-fork` (<3.15 ceiling for now).
