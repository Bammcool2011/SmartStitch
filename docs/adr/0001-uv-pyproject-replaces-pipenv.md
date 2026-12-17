# Package the project with uv and pyproject.toml

SmartStitch was managed with `pipenv` (`Pipfile` + a `Pipfile.lock` generated on Python 3.10 whose markers excluded PySide6 on Python ≥3.14), with no installable package metadata. We replaced that with `pyproject.toml` + `uv.lock`: runtime dependencies (including PySide6 and the theme) live in `[project.dependencies]`, build tools (PyInstaller, ruff) sit in the `dev` dependency group, and `smartstitch` / `smartstitch-gui` become real console-script entry points. The project requires Python 3.14+, the newest stable interpreter available on the maintainer's machine and within the support window of every dependency (PySide6/PyInstaller <3.16, pyqtdarktheme-fork <3.15). Console-only users keep the `pip install` path, which is the same four packages.

## Considered Options

- Keep `pipenv` and regenerate the lock — rejected: lockfile markers are tied to the Python version and pipenv must be installed separately.
- Pin exact versions in `Pipfile` without a lock — rejected: no reproducibility for PyInstaller builds.
- Drop `[project]` metadata and only keep a dependency list — rejected: entry points would stay behind `sys.path` hacks.
- Split the GUI stack into an optional extra — rejected: uv 0.13 has no stable `default-extras` setting, so `uv sync` would silently skip PySide6 and the GUI would not start.
