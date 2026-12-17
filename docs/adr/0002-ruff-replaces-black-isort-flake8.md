# Use ruff for linting and formatting

Formatting and linting used three tools configured across `Pipfile` and `setup.cfg` (`black --skip-string-normalization`, `isort`, `flake8` with `select = B,C,E,F,W,T4` where the `B`/`T4` plugins were never installed). We replaced all three with `ruff` (check + format), configured in `ruff.toml`: line length 88, `quote-style = "preserve"` to keep the project's single-quoted strings, the existing ignore list (`E203`, `E266`, `E501`), and `C90` with `max-complexity = 18` to keep the one flake8 rule that was actually active. `setup.cfg` was removed and `scripts/formatter.py` now runs `ruff check --fix` then `ruff format`.

## Consequences

The initial switch reformatted four files and re-sorted import blocks in three others.
