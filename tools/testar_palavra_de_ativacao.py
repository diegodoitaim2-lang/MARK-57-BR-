"""Speaks sentences with the bundled voices and feeds them to the real detector."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
from piper import PiperVoice

from core.wake_word import WakeWordDetector

CASES = [("Jarvis", True), ("Hey Jarvis", True), ("Ei, Jarvis, que horas são?", True),
         ("Hoje o dia está muito bonito.", False), ("Vamos almoçar daqui a pouco.", False),
         ("Já vi esse filme ontem.", False), ("Preciso de um serviço de jardinagem.", False),
         ("O Jair disse que vai chegar tarde.", False)]

heard = []
detector = WakeWordDetector(on_detect=lambda: heard.append(1))
assert detector.start(), "o detector não iniciou"
wrong = 0
for name in ("pt_BR-faber-medium", "pt-BR-razo-medium"):
    voice = PiperVoice.load(f"providers/voices/{name}.onnx")
    for text, expected in CASES:
        chunks = list(voice.synthesize(text))
        audio = np.concatenate([c.audio_float_array for c in chunks])
        rate = chunks[0].sample_rate
        audio = np.interp(np.arange(0, len(audio), rate / 16000), np.arange(len(audio)), audio)
        pcm = (np.clip(audio, -1, 1) * 32767 / 3).astype(np.int16)   # feed() applies x3
        pcm = np.concatenate((np.zeros(16000, np.int16), pcm, np.zeros(32000, np.int16)))
        detector.reset()
        cpu0, wall0 = time.process_time(), time.monotonic()
        detector._trace = []
        heard.clear()
        for i in range(0, len(pcm), 1280):
            detector.feed(pcm[i:i + 1280])
            time.sleep(0.08)
        used = (time.process_time() - cpu0) / (time.monotonic() - wall0)
        time.sleep(3)
        ok = bool(heard) == expected
        wrong += not ok
        print(f"CPU {used:.2f} nucleos")
        print(f"{'OK   ' if ok else 'ERRO '} {name} | {text!r} | acordou={bool(heard)} | ouviu={detector._trace[-3:]}")
print(f"erros: {wrong} de {2 * len(CASES)}")
# Long continuous talk with no wake word: the CPU must stay low.
voice = PiperVoice.load("providers/voices/pt_BR-faber-medium.onnx")
talk = "Hoje o dia está muito bonito e vamos almoçar daqui a pouco. Preciso de um serviço de jardinagem. " * 3
chunks = list(voice.synthesize(talk))
audio = np.concatenate([c.audio_float_array for c in chunks])
rate = chunks[0].sample_rate
audio = np.interp(np.arange(0, len(audio), rate / 16000), np.arange(len(audio)), audio)
pcm = (np.clip(audio, -1, 1) * 32767 / 3).astype(np.int16)
detector.reset()
heard.clear()
cpu0, wall0 = time.process_time(), time.monotonic()
for i in range(0, len(pcm), 1280):
    detector.feed(pcm[i:i + 1280])
    time.sleep(0.08)
print(f"FALA LONGA: {len(pcm) / 16000:.0f}s de fala, CPU {(time.process_time() - cpu0) / (time.monotonic() - wall0):.2f} nucleos, acordou={bool(heard)}")
detector.stop()
