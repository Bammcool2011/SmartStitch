"""Root entry point for the console version.

Adds ``src/`` to ``sys.path`` so the ``smartstitch`` package can be imported
straight from a clone, without installing the project.
"""

import os
import sys

_SRC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if os.path.isdir(_SRC_DIR) and _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from smartstitch.console.launcher import launch  # noqa: E402

if __name__ == "__main__":
    launch()
