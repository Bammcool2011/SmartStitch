"""Run the project's formatters and linter (black, isort, flake8)."""

import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def run(*args):
    subprocess.call([sys.executable, "-m", *args])


def main():
    os.chdir(REPO_ROOT)
    run("black", ".", "--skip-string-normalization")
    run("isort", ".")
    run("flake8")


if __name__ == "__main__":
    main()
