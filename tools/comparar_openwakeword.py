"""Same sentences as the wake-word test, scored by openWakeWord's hey_jarvis."""
import numpy as np
import openwakeword.utils
from openwakeword.model import Model
from piper import PiperVoice

CASES = [("Jarvis", True), ("Hey Jarvis", True), ("Ei, Jarvis, que horas são?", True),
         ("Hoje o dia está muito bonito.", False), ("Vamos almoçar daqui a pouco.", False),
         ("Já vi esse filme ontem.", False), ("Preciso de um serviço de jardinagem.", False),
         ("O Jair disse que vai chegar tarde.", False)]

openwakeword.utils.download_models(["hey_jarvis"])
model = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")
for name in ("pt_BR-faber-medium", "pt-BR-razo-medium"):
    voice = PiperVoice.load(f"providers/voices/{name}.onnx")
    for text, expected in CASES:
        chunks = list(voice.synthesize(text))
        audio = np.concatenate([c.audio_float_array for c in chunks])
        rate = chunks[0].sample_rate
        audio = np.interp(np.arange(0, len(audio), rate / 16000), np.arange(len(audio)), audio)
        pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
        pcm = np.concatenate((np.zeros(32000, np.int16), pcm, np.zeros(32000, np.int16)))
        model.reset()
        best = max(max(model.predict(pcm[i:i + 1280]).values())
                   for i in range(0, len(pcm) - 1279, 1280))
        print(f"RESULTADO {name} | {text!r} | esperado={expected} | nota={best:.3f}")
