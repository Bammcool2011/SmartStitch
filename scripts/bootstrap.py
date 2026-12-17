"""One-time environment bootstrap: installs uv if missing and syncs the project.

Run from anywhere (double-click or ``python scripts/bootstrap.py``); the
working directory is switched to the repository root first so uv picks up
the project's pyproject.toml.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def uv_command() -> list[str]:
    if shutil.which("uv"):
        return ["uv"]
    pip_args = [sys.executable, "-m", "pip", "install"]
    if sys.prefix == sys.base_prefix:
        # Outside a virtualenv: install for the current user so no admin is needed.
        pip_args.append("--user")
    subprocess.check_call([*pip_args, "uv"])
    return [sys.executable, "-m", "uv"]


def main():
    os.chdir(REPO_ROOT)
    subprocess.check_call([*uv_command(), "sync"])
    print(
        "Bootstrap complete. Launch the app with: "
        "python -m uv run smartstitch-gui (console: python -m uv run smartstitch)"
    )


if __name__ == "__main__":
    main()
