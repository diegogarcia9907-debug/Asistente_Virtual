import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000  # Whisper espera audio a 16 kHz

print("Cargando modelo de voz (la primera vez descarga ~500 MB)...")
modelo = WhisperModel("small", device="cpu", compute_type="int8")

def grabar(segundos=4):
    print(f"🎙️  Habla ahora ({segundos}s)...")
    audio = sd.rec(int(segundos * SAMPLE_RATE), samplerate=SAMPLE_RATE,
                   channels=1, dtype="float32")
    sd.wait()
    return audio.flatten()

def transcribir(audio):
    segmentos, _ = modelo.transcribe(
        audio, language="es", beam_size=5, vad_filter=True,
        initial_prompt="Comandos: abre YouTube, abre documentos, abre calculadora.",
    )
    return " ".join(s.text for s in segmentos).strip()
def interpretar(texto):
    texto = normalizar(texto).replace(" ", "")
    for clave, cmd in COMANDOS.items():
        if clave.replace(" ", "") in texto:
            return cmd
    return None

def escuchar():
    return transcribir(grabar())