## Agent skills

### Issue tracker

Issues live in GitHub Issues on Bammcool2011/SmartStitch (fork of MechTechnology/SmartStitch), via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical roles with default label strings (needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Repository layout

- `src/smartstitch/` — the application package (`console/`, `core/`, `gui/`). Root entry points `SmartStitchGUI.py` and `SmartStitchConsole.py` add `src/` to `sys.path` and launch it.
- `packaging/` — PyInstaller specs (`pipenv run build`, `pipenv run build-no-icon`).
- `scripts/` — `bootstrap.py` (one-time environment setup), `formatter.py` (`pipenv run format`).
- `assets/` — logo files. `docs/agents/` — agent workflow docs. `docs/adr/` and `GLOSSARY.md` — domain docs, created lazily by the domain-modeling skill.
- `core/utils/constants.py` holds runtime paths that are relative to the process working directory (`__logs__/`, `__settings__/`); keep running the app from the repo root.
