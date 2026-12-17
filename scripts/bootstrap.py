"""One-time environment bootstrap: installs pipenv and the project packages.

Run from anywhere (double-click or ``python scripts/bootstrap.py``); the
working directory is switched to the repository root first so pipenv picks up
the project's Pipfile.
"""

import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def ensure_pipenv():
    try:
        __import__("pipenv")
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pipenv"])


def main():
    os.chdir(REPO_ROOT)
    ensure_pipenv()
    subprocess.check_call([sys.executable, "-m", "pipenv", "install", "--system"])


if __name__ == "__main__":
    main()
