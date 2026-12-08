"""The ggml model whisper-server needs. Not in the package (142 MB): it is
downloaded on first use and checked against the hash published by whisper.cpp.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

from core.paths import DATA_DIR

URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin"
SHA1 = "465707469ff3a37a2b9b8d8f89f2f99de7299dac"


def ensure() -> Path:
    target = DATA_DIR / "runtime" / "whisper-vulkan" / "ggml-base.bin"
    if target.is_file():
        return target
    import httpx

    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(".part")
    digest = hashlib.sha1()
    print("[STT] baixando o modelo de voz da placa de vídeo (142 MB, só uma vez)…")
    try:
        with httpx.stream("GET", URL, follow_redirects=True, timeout=60) as r:
            r.raise_for_status()
            with open(part, "wb") as out:
                for chunk in r.iter_bytes(1 << 20):
                    out.write(chunk)
                    digest.update(chunk)
        if digest.hexdigest() != SHA1:
            raise RuntimeError("o arquivo baixado não confere com o original")
        os.replace(part, target)
    finally:
        part.unlink(missing_ok=True)
    return target
