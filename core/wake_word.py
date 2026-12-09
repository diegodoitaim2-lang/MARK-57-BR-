"""
Local wake-word detection for JARVIS ("Hey Jarvis").

Design goals:
  • ZERO cost when the feature is off — openwakeword is imported ONLY inside
    start()/install helpers, never at module load. If the user never enables
    wake word, none of this touches the app.
  • ZERO latency on the audio path — the microphone callback only ever does a
    cheap, non-blocking queue push (feed()); the actual model inference runs in
    this module's own background thread, so the real-time audio thread and the
    Gemini stream are never slowed.
  • Fully local & offline — audio fed here never leaves the machine; there is no
    network call except the one-time model download the user triggers from the UI.

openwakeword ships small ONNX models (a few MB each) and runs comfortably on a
CPU. The pretrained wake phrase used here is "Hey Jarvis".
"""
from __future__ import annotations

import queue
import re
import threading
import time
from typing import Callable

# Pretrained openwakeword model that listens for "Hey Jarvis".
WAKE_MODEL = "hey_jarvis"
# Score in [0,1]; above this counts as a detection. Tunable per environment.
# A lower threshold caused ordinary conversation to wake the assistant.  Keep
# the detector local, but require a stronger match before opening the command
# microphone path.
DEFAULT_THRESHOLD = 0.50
# Mic frames arrive at 16 kHz int16; this is just the detector's input rate.
SAMPLE_RATE = 16000
DETECTOR_BLOCK = 1280  # 80 ms, the native openWakeWord inference window
LANGUAGE = "en"
VAD_STEP = 0.3           # how often the cheap speech detector looks
UTTERANCE_WINDOW = 3.0   # seconds of audio kept
UTTERANCE_MIN = 1.3      # transcribe this long after the utterance began
# No "hotwords" hint on purpose: it woke on "já vi" and "jardinagem".
# How "Jarvis" tends to be transcribed when said with a Portuguese accent.
_WAKE_RE = re.compile(r"\b(?:d?jar?a?v[ie]se?|jervis|jarves)\b", re.IGNORECASE)
# The selected Windows capture endpoint is arriving unusually quiet on this
# machine. Boost only the local wake-word copy; the command audio path remains
# unchanged after activation.
INPUT_GAIN = 3.0


def is_installed() -> bool:
    """True if the speech library the detector uses is importable."""
    try:
        import importlib.util
        return importlib.util.find_spec("faster_whisper") is not None
    except Exception:
        return False


def is_ready() -> bool:
    """The model is fetched by the detector itself on first start."""
    return is_installed()


def heard_wake_word(text: str) -> bool:
    return bool(_WAKE_RE.search(text or ""))


def install_and_download(logger: Callable[[str], None] = print,
                         notify: Callable[[str], None] | None = None) -> tuple[bool, str]:
    if is_installed():
        return True, "Palavra de ativação pronta."
    return False, "Falta o reconhecimento de voz (faster-whisper)."


class WakeWordDetector:
    """
    Runs the wake model in a dedicated thread. The mic thread calls feed() with
    raw int16 frames; detections invoke on_detect() (called from this thread —
    the callback must marshal to whatever loop/UI it needs).
    """

    def __init__(self, on_detect: Callable[[], None],
                 threshold: float = DEFAULT_THRESHOLD,
                 logger: Callable[[str], None] = print,
                 notify: Callable[[str], None] | None = None):
        self._on_detect = on_detect
        self._threshold = threshold
        self._logger    = logger
        # See PluginRegistry: `logger` is the console and gets everything,
        # `notify` is the activity log and gets only what the user must act on.
        self._notify    = notify or (lambda _msg: None)
        self._queue: queue.Queue = queue.Queue(maxsize=50)
        self._thread: threading.Thread | None = None
        self._running = False
        self._model = None
        self._ready = False
        self._reset_pending = False
        self._pending_audio = None
        self._whisper = None
        self._trace = None      # tests collect transcripts here; never logged

    def start(self) -> bool:
        """Load the model and spawn the inference thread. Returns True on success.
        Safe to call again — a no-op if already running. Never raises."""
        if self._running:
            return True
        try:
            # Whisper is used locally as the wake detector because the bundled
            # openWakeWord model does not recognize this machine's microphone.
            from faster_whisper import WhisperModel
            self._whisper = WhisperModel("base", device="cpu", compute_type="int8",
                                       cpu_threads=2, num_workers=1)
        except Exception as e:
            self._logger(f"Wake word: could not load model — {e}")
            self._notify("Wake word unavailable — use the WAKE NOW button.")
            self._model = None
            return False
        self._running = True
        self._ready = True
        self._thread = threading.Thread(target=self._loop, daemon=True, name="WakeWordThread")
        self._thread.start()
        self._logger("Wake word: listening for 'Hey Jarvis'.")
        return True

    def stop(self) -> None:
        self._running = False
        # unblock the thread if it's waiting on the queue
        try:
            self._queue.put_nowait(None)
        except Exception:
            pass
        self._model = None
        self._ready = False

    @property
    def ready(self) -> bool:
        return self._ready

    def reset(self) -> None:
        """Forget what was heard so far — call it when the assistant goes to sleep."""
        self._reset_pending = True
        self._pending_audio = None

    def feed(self, frame_int16) -> None:
        """Called from the mic callback (real-time thread). Must stay cheap and
        never block — the frame is copied and dropped if the queue is backed up."""
        if not self._running:
            return
        try:
            # frame_int16 is a numpy int16 array (possibly 2-D mono) — flatten to 1-D
            data = frame_int16[:, 0].copy() if getattr(frame_int16, "ndim", 1) > 1 else frame_int16.copy()
            if INPUT_GAIN != 1.0:
                import numpy as np
                data = np.clip(data.astype(np.float32) * INPUT_GAIN,
                               -32768, 32767).astype(np.int16)
            import numpy as np
            if self._pending_audio is not None:
                data = np.concatenate((self._pending_audio, data))
            while len(data) >= DETECTOR_BLOCK:
                self._queue.put_nowait(data[:DETECTOR_BLOCK].copy())
                data = data[DETECTOR_BLOCK:]
            self._pending_audio = data.copy() if len(data) else None
        except queue.Full:
            pass
        except Exception:
            pass

    def _loop(self) -> None:
        """Listen for the name at the START of each utterance, once.

        The earlier version transcribed a sliding window every second, so any
        long stretch of talk nearby (a TV, a call) kept the CPU busy. A call to
        the assistant starts a sentence, so each utterance is transcribed once,
        a moment after it begins, and then ignored until the next pause.
        """
        import numpy as np
        try:
            from faster_whisper.vad import VadOptions, get_speech_timestamps
            vad = VadOptions(min_silence_duration_ms=400, speech_pad_ms=100)
        except Exception as e:
            self._notify(f"Detector sem filtro de voz ({e}); usando o volume.")
            vad = None

            def get_speech_timestamps(audio, _opt):
                # Fallback: loud 100 ms blocks count as speech.
                blk = SAMPLE_RATE // 10
                n = len(audio) // blk
                if n == 0:
                    return []
                rms = np.sqrt((audio[:n * blk].reshape(n, blk) ** 2).mean(axis=1))
                on = np.where(rms > 0.02)[0]
                if on.size == 0:
                    return []
                return [{"start": int(on[0] * blk), "end": int((on[-1] + 1) * blk)}]
        size = int(SAMPLE_RATE * UTTERANCE_WINDOW)
        window = np.zeros(0, dtype=np.int16)
        total = 0               # samples received since the thread started
        fresh = 0
        done_onset = -10 ** 9   # absolute start of the last utterance handled
        next_allowed = 0.0
        while self._running:
            try:
                frame = self._queue.get()
                if frame is None or not self._running:
                    break
                if self._reset_pending:
                    self._reset_pending = False
                    window, fresh = window[:0], 0
                    done_onset = -10 ** 9
                window = np.concatenate((window, frame))[-size:]
                total += len(frame)
                fresh += len(frame)
                if fresh < SAMPLE_RATE * VAD_STEP or time.monotonic() < next_allowed:
                    continue
                fresh = 0
                audio = window.astype(np.float32) / 32768.0
                spans = get_speech_timestamps(audio, vad)
                if not spans:
                    continue
                start, end = spans[-1]["start"], spans[-1]["end"]
                if start == 0 and len(window) >= size:
                    continue    # began before the window: already had its chance
                onset = total - len(window) + start
                if abs(onset - done_onset) < SAMPLE_RATE * 1.0:
                    continue    # same utterance as the last one handled
                length = (end - start) / SAMPLE_RATE
                over = end < len(window) - SAMPLE_RATE * 0.4
                if length < UTTERANCE_MIN and not over:
                    continue
                if length < 0.25:
                    continue    # a click or a cough
                done_onset = onset
                started = time.monotonic()
                clip = audio[max(0, start - int(SAMPLE_RATE * 0.2)):]
                segments, _ = self._whisper.transcribe(
                    clip, language=LANGUAGE, beam_size=1, best_of=1,
                    vad_filter=True, condition_on_previous_text=False)
                text = " ".join(s.text for s in segments).strip()
                if text and self._trace is not None:
                    self._trace.append(text)
                self._logger(f"Detector ouviu: \"{text[:80]}\"" if text
                             else "Detector ouviu um som sem palavras.")
                if heard_wake_word(text):
                    window = window[:0]
                    self._drain()
                    self._on_detect()
                # Never more than about a third of the time, however long it talks.
                next_allowed = time.monotonic() + 2.0 * (time.monotonic() - started)
            except Exception as e:
                now = time.monotonic()
                if now - getattr(self, "_err_at", 0.0) > 10.0:
                    self._err_at = now
                    self._logger(f"Wake word: erro no detector — {type(e).__name__}: {e}")

    def _drain(self) -> None:
        try:
            while True:
                self._queue.get_nowait()
        except Exception:
            pass
