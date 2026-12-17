# Keep the qdarktheme base stylesheet via pyqtdarktheme-fork

The GUI layers its custom `LIGHT_STYLE_SHEET` over `qdarktheme.load_stylesheet("light")` from `pyqtdarktheme`, whose last release (2.1.0, 2022) declares `Requires-Python <3.12`; on newer Python, pip silently backtracks to a 2023-era 0.1.7 build. Rather than rewrite the look, we depend on `pyqtdarktheme-fork` (2.3.6, `>=3.8,<3.15`), which ships the same `qdarktheme` module and API, so the base look needed no change. (`load_styling()` was still edited for an unrelated fix: the checkbox icon URL is now built from the file next to the module instead of a cwd-relative `./assets/...` path.) Verified on Python 3.14 + PySide6 6.12.1: `load_stylesheet("light")` returns a 23 KB base sheet and `load_styling()` returns the combined sheet.

## Considered Options

- Qt built-in `Fusion` style + `QStyleHints.setColorScheme(Light)` — rejected for now: removes the dependency but changes widgets the custom sheet does not cover.
- `qdarkstyle` 3.2.3 — rejected: also stale (2023) and dark-first.
- Vendor the generated light stylesheet string into `gui/` — rejected: freezes 23 KB of generated CSS in the repo; the fork keeps it maintainable.
