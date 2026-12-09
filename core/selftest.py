"""`JARVIS.exe --selftest report.txt` — checks the package has what it needs.

Opens no window, uses no microphone, key or network.
"""
from __future__ import annotations

import importlib
import importlib.util
from pathlib import Path

from core.paths import RESOURCE_DIR


def run(report_path: str) -> int:
    lines, failures = [], 0

    def check(label: str, ok: bool, detail: str = "") -> None:
        nonlocal failures
        failures += not ok
        lines.append(f"{'OK  ' if ok else 'FALHA'} {label} {detail}".rstrip())

    for rel in ("core/prompt.txt", "core/face_model.obj", "config/jarvis.ico",
                "dashboard/static/app.html",
                "providers/voices/pt_BR-faber-medium.onnx",
                "providers/voices/pt-BR-razo-medium.onnx",
                "runtime/whisper-vulkan/whisper-server.exe"):
        check(rel, (RESOURCE_DIR / rel).is_file())
    agents = list((RESOURCE_DIR / "agents").glob("*.md"))
    check("agentes", len(agents) >= 9, str(len(agents)))

    for name in ("PyQt6.QtWidgets", "piper", "faster_whisper", "sounddevice",
                 "google.genai", "ui", "providers.engine_pipeline"):
        try:
            importlib.import_module(name)
            check(f"módulo {name}", True)
        except Exception as e:
            check(f"módulo {name}", False, repr(e))

    try:
        from faster_whisper.vad import get_vad_model
        get_vad_model()
        check("detector de voz (palavra de ativação)", True)
    except Exception as e:
        check("detector de voz (palavra de ativação)", False, repr(e))

    for folder in ("actions", "plugins"):
        for path in sorted((RESOURCE_DIR / folder).glob("*.py")):
            if path.name.startswith("_"):
                continue
            try:
                spec = importlib.util.spec_from_file_location(f"_check_{path.stem}", path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                check(f"{folder}/{path.name}", True)
            except Exception as e:
                check(f"{folder}/{path.name}", False, repr(e))

    lines.append(f"falhas: {failures}")
    Path(report_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 1 if failures else 0
