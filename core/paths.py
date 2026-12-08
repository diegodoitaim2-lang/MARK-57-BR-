"""Where the app's files live, from source and inside the .exe.

PyInstaller puts bundled files (prompt, agents, static pages) in `_internal/`,
which is where `__file__` points. The user's own data (keys, memory, reports)
belongs beside JARVIS.exe, so a new build never wipes it.
"""
from __future__ import annotations

import sys
from pathlib import Path

FROZEN = bool(getattr(sys, "frozen", False))
RESOURCE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(sys.executable).resolve().parent if FROZEN else RESOURCE_DIR
