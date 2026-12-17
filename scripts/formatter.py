"""Run ruff lint autofixes and formatting across the repository."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def ruff_command() -> list[str]:
    exe = shutil.which("ruff")
    if exe:
        return [exe]
    return [sys.executable, "-m", "ruff"]


def main():
    os.chdir(REPO_ROOT)
    ruff = ruff_command()
    subprocess.call([*ruff, "check", "--fix"])
    subprocess.call([*ruff, "format"])


if __name__ == "__main__":
    main()
