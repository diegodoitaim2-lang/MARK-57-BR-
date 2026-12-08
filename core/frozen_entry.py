"""Inside the .exe, `sys.executable` is JARVIS.exe, not Python.

Reminders and scheduled updates call it with a script to run; installers call it
with `-m pip`. Without this, each of those just opened a second JARVIS window.
"""
from __future__ import annotations

import os
import runpy
import sys

NO_PIP = "Indisponível no JARVIS.exe: não é possível instalar pacotes Python aqui."


def handle_child_invocation() -> None:
    if not getattr(sys, "frozen", False) or len(sys.argv) < 2:
        return
    first = sys.argv[1]
    is_script = first.lower().endswith((".py", ".pyw")) and os.path.isfile(first)
    if not is_script and first not in ("-m", "-c"):
        return
    for name, fd in (("stdout", 1), ("stderr", 2)):
        if getattr(sys, name) is None:
            try:
                stream = open(fd, "w", encoding="utf-8", errors="replace", closefd=False)
            except OSError:
                stream = open(os.devnull, "w")
            setattr(sys, name, stream)
    if not is_script:
        print(NO_PIP, file=sys.stderr, flush=True)
        sys.exit(1)
    sys.argv = sys.argv[1:]
    runpy.run_path(first, run_name="__main__")
    sys.exit(0)
