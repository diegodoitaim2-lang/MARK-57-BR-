"""
Speech recognition — on this machine, or through a transcription API.

TWO BACKENDS, ONE FILE, FOR THE SAME REASON AS THE LANGUAGE MODEL
    `faster-whisper` runs Whisper locally on the CPU. `/v1/audio/transcriptions`
    is the same job over HTTP, and it is what OpenAI, Groq and several local
    servers all speak. Somebody who wants recognition to stay on their machine
    and somebody who wants it fast and hosted are asking for the same thing in
    two places, so it is one provider with a switch.

CPU IS THE DEFAULT AND THAT IS A PROMISE, NOT A FALLBACK
    The project states that no GPU is required. A provider that quietly needs
    one breaks that for everybody who read it, so `device` defaults to "cpu" and
    CUDA is something a person turns on. `compute_type` follows the device
    rather than being left on "auto": auto picks the best thing the *library*
    supports, which on a CPU without AVX512 can be a type that then fails at
    load time with a message about instruction sets.

NO FFMPEG, ON ANY PLATFORM
    `WhisperModel.transcribe()` accepts a numpy array as well as a file path.
    Given a path it decodes with PyAV and can want ffmpeg; given samples it
    decodes nothing. The microphone already hands us raw 16 kHz PCM, so the
    audio never becomes a file and the whole class of "works on my Linux box,
    fails on Windows because ffmpeg is not on PATH" never arises.

THE LANGUAGE IS DETECTED, NOT CONFIGURED
    `language` defaults to empty, which means Whisper decides per utterance.
    This assistant is used in many languages and people switch mid-conversation;
    pinning a language would make it mis-transcribe the moment somebody says a
    sentence in another one. Setting it is available for the case where someone
    knows they only ever speak one and wants the small accuracy gain.

RECOGNITION IS BLOCKING WORK AND IS KEPT OFF THE EVENT LOOP
    `transcribe()` is CPU-bound and synchronous, and it returns a GENERATOR —
    the work happens while the segments are iterated, not when the call returns.
    Doing that on the asyncio thread freezes the audio loops, the UI bridge and
    the receive loop for the whole of the recognition. It runs in a worker
    thread here, and the model is loaded in one too.
"""
from __future__ import annotations

import asyncio
import os
import io
import subprocess
import wave
import time
from importlib.util import find_spec

from providers import whisper_vulkan_model
from typing import Optional

from . import audio
from .base import DEFAULT_CAPS, Field

# Ordered small to large. Every one of them is multilingual except the `.en`
# variants, which are deliberately not offered: this assistant is not an English
# appliance, and an English-only model is a trap that only shows itself when
# somebody speaks their own language into it.
MODELS = ("tiny", "base", "small", "medium", "large-v3", "large-v3-turbo")

# Measured guidance rather than marketing: on an ordinary desktop CPU, `base`
# transcribes a few seconds of speech in well under a second and is the right
# default for a voice assistant, where being fast matters more than catching a
# rare proper noun. `small` is noticeably better and roughly twice the wait.
DEFAULT_MODEL = "base"


def _threads() -> int:
    """How many CPU threads recognition may use.

    Not all of them. This runs while the assistant is also playing audio,
    drawing an avatar at ~50 mouth shapes a second and holding a socket open.
    ctranslate2's default is to take every core, which starves exactly those and
    produces stuttering playback during recognition — a fault that looks like a
    sound problem and is really a scheduling one.
    """
    try:
        n = os.cpu_count() or 4
    except Exception:
        n = 4
    return max(1, min(8, n // 2))


class WhisperSTT:
    def __init__(self, cfg: dict):
        self.backend = (cfg.get("backend") or "local").strip().lower()
        self.model_name = (cfg.get("model") or DEFAULT_MODEL).strip()
        self.device = (cfg.get("device") or "cpu").strip().lower()
        self.acceleration = (cfg.get("acceleration") or "auto").strip().lower()
        # AMD Vulkan is provided by whisper.cpp, not CTranslate2. Keep the
        # current provider safe on CPU until that backend is installed.
        if self.acceleration in ("auto", "vulkan"):
            self.device = "cpu"
        # This installation is the Brazilian-Portuguese Jarvis build.  Whisper
        # may confidently misclassify short phrases (especially names and
        # single-word answers) as Spanish or English; allowing that guess to
        # drive the reply language makes the assistant change language between
        # turns.  An explicit config value still wins for another deployment.
        # faster-whisper expects ISO-639-1 codes such as ``pt``.  The panel
        # may persist the more explicit Brazilian locale ``pt_BR``; normalize
        # it here while keeping the UI label clear for the user.
        self.language = (cfg.get("language") or "pt").strip().replace("_", "-")
        if self.language.lower() in ("pt-br", "pt-pt"):
            self.language = "pt"
        self.base_url = (cfg.get("base_url") or "").strip()
        self.api_key = (cfg.get("api_key") or "").strip()
        self.download_root = (cfg.get("download_root") or "").strip() or None
        self._model = None
        self._vulkan_proc = None
        self._vulkan_url = "http://127.0.0.1:8811/inference"
        self._load_lock = asyncio.Lock()
        # Set by each recognition: the language Whisper heard, as a code like
        # "tr". Empty until something has been said.
        self.detected_language = ""
        self.caps = dict(DEFAULT_CAPS)

    # ── local ────────────────────────────────────────────────────────────────
    def _compute_type(self) -> str:
        # int8 on CPU is several times faster than float32 and the accuracy cost
        # on speech this short is not audible. float16 is a GPU format; asking
        # for it on a CPU fails at load, not at use, which is at least loud.
        return "float16" if self.device.startswith("cuda") else "int8"

    def _load_blocking(self):
        t0 = time.monotonic()
        if self.acceleration == "vulkan":
            root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "runtime", "whisper-vulkan"))
            exe = os.path.join(root, "whisper-server.exe")
            if not os.path.exists(exe):
                raise RuntimeError("Backend Vulkan (whisper-server.exe) não encontrado")
            model = whisper_vulkan_model.ensure()
            log_path = model.parent / "whisper-server.log"
            with open(log_path, "wb") as server_log:
                self._vulkan_proc = subprocess.Popen(
                    [exe, "-m", str(model), "--host", "127.0.0.1", "--port", "8811", "-l", "pt", "-nt"],
                    cwd=root, stdout=server_log, stderr=subprocess.STDOUT,
                )
            import urllib.request
            for _ in range(120):
                if self._vulkan_proc.poll() is not None:
                    break
                try:
                    urllib.request.urlopen("http://127.0.0.1:8811/", timeout=0.25)
                    return "vulkan", time.monotonic() - t0
                except Exception:
                    time.sleep(0.25)
            self._vulkan_proc.kill()
            self._vulkan_proc = None
            raise RuntimeError(f"O servidor de voz pela placa de vídeo não iniciou. Veja {log_path}")
        from faster_whisper import WhisperModel
        model = WhisperModel(
            self.model_name,
            device=self.device,
            compute_type=self._compute_type(),
            cpu_threads=_threads(),
            download_root=self.download_root,
        )
        return model, time.monotonic() - t0

    async def _ensure_model(self, log=None):
        if self._model is not None:
            return self._model
        async with self._load_lock:
            if self._model is not None:
                return self._model
            if find_spec("faster_whisper") is None:
                raise RuntimeError(
                    "faster-whisper não está instalado — instale pelo "
                    "painel de provedores ou com: pip install faster-whisper")
            if log:
                log(f"SYS: carregando o modelo de fala {self.model_name} "
                    f"(na primeira vez ele também será baixado)")
            # Loading is slow the first time — it downloads the model — and
            # blocking, so it happens in a thread like the recognition itself.
            self._model, took = await asyncio.to_thread(self._load_blocking)
            if log:
                log(f"SYS: modelo de fala pronto em {took:.1f}s "
                    f"({self.acceleration}, {self.device}, {self._compute_type()}, "
                    f"{_threads()} threads)")
            return self._model

    def _transcribe_blocking(self, samples) -> str:
        if self.acceleration == "vulkan":
            pcm = (samples * 32767.0).clip(-32768, 32767).astype("<i2").tobytes()
            buf = io.BytesIO()
            with wave.open(buf, "wb") as wav:
                wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(16000)
                wav.writeframes(pcm)
            import httpx
            response = httpx.post(
                self._vulkan_url,
                files={"file": ("audio.wav", buf.getvalue(), "audio/wav")},
                data={"language": "pt", "response_format": "json"},
                timeout=120,
            )
            response.raise_for_status()
            payload = response.json()
            return str(payload.get("text", "")).strip()
        segments, info = self._model.transcribe(
            samples,
            language=self.language or None,     # None = detect it
            beam_size=1,          # greedy: a voice command is short and beam
                                  # search costs multiples of the time for an
                                  # accuracy gain that does not show up here
            vad_filter=True,      # drops the silence a push-to-talk release
                                  # leaves at both ends, which Whisper otherwise
                                  # fills with an invented sentence
            condition_on_previous_text=False,   # stops one bad transcript from
                                                # steering every one after it
        )
        # The work happens HERE — `segments` is a generator.
        text = " ".join(s.text.strip() for s in segments).strip()
        self._accept_language(
            str(getattr(info, "language", "") or ""),
            float(getattr(info, "language_probability", 0.0) or 0.0),
            text,
        )
        return text

    # How sure Whisper has to be, and how much it has to have heard, before the
    # answer switches to another language.
    #
    # THIS EXISTS BECAUSE THE VOICE CHANGED ACCENT AT RANDOM.
    #     Whisper reports a language for EVERY utterance and is confident about
    #     all of them, including "ok", "hmm", "evet" and "thanks". One-word
    #     replies carry almost no signal, so the guess lands on whatever the
    #     phonemes resemble — and because tts_piper follows the reported code,
    #     the assistant answered one turn in a Portuguese voice and the next in
    #     an English one, with the user having done nothing.
    #
    #     `language_probability` was sitting on the same object and was being
    #     thrown away. It is the whole fix: below the threshold the previous
    #     language stands, because "I could not tell" should keep the voice
    #     where it is rather than move it somewhere new.
    #
    #     The length rule catches the other half — a short utterance can score
    #     high and still be a coin toss, since there is not enough audio to be
    #     wrong about.
    _LANG_MIN_CONFIDENCE = 0.65
    _LANG_MIN_CHARS = 12

    def _accept_language(self, code: str, confidence: float, text: str) -> None:
        """Update the language the voice follows — only on real evidence.

        The FIRST detection is always taken, whatever it scores: at the start of
        a session there is nothing to keep, and refusing to choose would leave
        the assistant with no language at all.
        """
        code = code.strip().lower()
        if not code:
            return
        if not self.detected_language:
            self.detected_language = code
            return
        if code == self.detected_language:
            return
        if confidence >= self._LANG_MIN_CONFIDENCE and len(text) >= self._LANG_MIN_CHARS:
            print(f"[STT] language {self.detected_language} -> {code} "
                  f"({confidence:.0%}, {len(text)} chars)")
            self.detected_language = code
            return
        print(f"[STT] ignoring language guess {code} ({confidence:.0%}, "
              f"{len(text)} chars) - keeping {self.detected_language}")

    # ── hosted ───────────────────────────────────────────────────────────────
    def _api_blocking(self, pcm: bytes, sample_rate: int) -> str:
        import httpx
        from .llm_openai import _normalise, _is_loopback, _terse

        base = _normalise(self.base_url)
        wav = audio.to_wav(pcm, rate=sample_rate)
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        data = {"model": self.model_name, "response_format": "json"}
        if self.language:
            data["language"] = self.language
        with httpx.Client(timeout=60.0, trust_env=not _is_loopback(base)) as cl:
            r = cl.post(f"{base}/audio/transcriptions", headers=headers,
                        data=data,
                        files={"file": ("speech.wav", wav, "audio/wav")})
            if r.status_code >= 400:
                raise RuntimeError(f"{r.status_code} {_terse(r.text)}")
            payload = r.json()
        # The hosted endpoint reports no confidence, so a language it names is
        # taken as it always was — but through the same door, so the first-vs-
        # switch rules stay in one place.
        self._accept_language(
            str(payload.get("language") or self.language or ""), 1.0, "x" * 99)
        return (payload.get("text") or "").strip()

    # ── the contract ─────────────────────────────────────────────────────────
    async def transcribe(self, pcm: bytes, sample_rate: int = audio.MIC_RATE,
                         language: str = "", log=None) -> str:
        if not pcm:
            return ""
        # Whisper invents sentences out of silence — the well-known artefact
        # where a fraction of a second of room tone becomes "Thank you." in
        # whatever language it guessed. A quarter of a second is below anything
        # a person says on purpose, so it is dropped before it can become one.
        if audio.duration_s(pcm, sample_rate) < 0.25:
            return ""
        if language:
            self.language = language

        if self.backend == "api":
            return await asyncio.to_thread(self._api_blocking, pcm, sample_rate)

        await self._ensure_model(log)
        samples = audio.to_float32(
            audio.resample(pcm, sample_rate, 16_000))    # Whisper is a 16 kHz model
        return await asyncio.to_thread(self._transcribe_blocking, samples)

    async def warmup(self, log=None) -> None:
        """Load the model AND run one throwaway recognition, before the user
        ever speaks.

        Loading alone is not enough, and the difference was measured rather than
        assumed. On this machine, `base` on the CPU:

            load the model                 1.4s
            FIRST transcription            8.5s
            every transcription after      1.1s   (for 3.9s of speech)

        The eight seconds are ctranslate2 bringing up its kernels on first use,
        and without this they are paid by whatever the user says first — which
        is the single worst moment to spend them, because a person who gets no
        answer for eight seconds concludes the assistant is broken and says it
        again, producing two overlapping turns.

        A tenth of a second of silence is enough to trigger all of it, so the
        warm-up costs nothing but the wait it is moving off the critical path.
        """
        if self.backend != "local":
            return
        try:
            await self._ensure_model(log)
            t0 = time.monotonic()
            silence = audio.to_float32(b"\x00" * 3200)   # 0.1s at 16 kHz
            await asyncio.to_thread(self._transcribe_blocking, silence)
            if log:
                log(f"SYS: speech recognition warm "
                    f"({time.monotonic() - t0:.1f}s, paid once)")
        except Exception as e:
            if log:
                log(f"SYS: speech model not ready — {type(e).__name__}: "
                    f"{str(e)[:100]}")

    def probe(self) -> tuple[bool, str]:
        if self.backend == "api":
            if not self.base_url:
                return False, "No address set."
            return True, "Will be checked on first use."
        if find_spec("faster_whisper") is None:
            return False, "faster-whisper is not installed."
        return True, (f"{self.model_name} on {self.device} "
                      f"({self._compute_type()}, {_threads()} threads)")


def _make(cfg: dict) -> WhisperSTT:
    return WhisperSTT(cfg)


PROVIDER = {
    "id": "whisper",
    "kind": "stt",
    "label": "Whisper",
    "hint": "Neste computador com faster-whisper ou por uma API de transcrição",
    # Neither backend's dependency is required to LIST this provider — httpx is
    # always present, and faster-whisper is only needed once "local" is chosen.
    # Reporting it as unavailable would hide the API backend, which needs
    # nothing installed at all.
    "requires": (),
    "install": "faster-whisper",
    # Hearing, named the way somebody choosing it would name it. The local entry
    # is first and is the one that needs no account, no key and no connection.
    "catalog": (
        {"id": "local", "label": "Whisper neste computador",
         "note": "grátis · privado · executado na CPU", "local": True,
         "values": {"backend": "local", "base_url": "", "api_key": ""}},
        {"id": "groq", "label": "Groq Whisper",
         "note": "nuvem · muito rápido · plano gratuito", "local": False,
         "values": {"backend": "api", "model": "whisper-large-v3-turbo",
                    "base_url": "https://api.groq.com/openai/v1"}},
        {"id": "openai", "label": "OpenAI Whisper",
         "note": "nuvem · precisa de uma chave", "local": False,
         "values": {"backend": "api", "model": "whisper-1",
                    "base_url": "https://api.openai.com/v1"}},
    ),
    "needs": (
        Field("backend", "Onde é executado", kind="choice",
              choices=("local", "api"), default="local",
              hint="local = neste computador, nada sai dele"),
        Field("model", "Modelo", kind="choice", choices=MODELS,
              default=DEFAULT_MODEL,
              hint="base é o padrão rápido; small é mais preciso e mais lento"),
        Field("device", "Processador", kind="choice", choices=("cpu", "cuda"),
              default="cpu", required=False, advanced=True,
              hint="CPU é o padrão e não precisa de placa de vídeo"),
        Field("acceleration", "Aceleração", kind="choice",
              choices=("auto", "cpu", "vulkan"), default="auto",
              hint="Automático usa Vulkan quando disponível; caso contrário usa CPU"),
        Field("language", "Idioma", default="pt_BR", required=False, advanced=True,
              hint="pt_BR ativa o reconhecimento de português brasileiro; deixe vazio para detectar automaticamente"),
        Field("base_url", "Endereço da API", default="", required=False,
              hint="Somente para o modo API, por exemplo https://api.groq.com/openai/v1"),
        Field("api_key", "Chave de API", kind="secret", default="", required=False),
        Field("download_root", "Pasta do modelo", kind="path", default="",
              required=False, advanced=True,
              hint="Deixe vazio para usar o cache padrão da sua pasta pessoal"),
    ),
    "caps": {},
    "factory": _make,
}


def available() -> bool:
    # The API backend needs nothing beyond httpx, which ships with the app.
    return find_spec("httpx") is not None
