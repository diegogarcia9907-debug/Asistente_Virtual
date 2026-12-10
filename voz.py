import numpy as np
import sounddevice as sd
import pyttsx3 
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000

print("Cargando modelo de voz...")
modelo = WhisperModel("small", device="cpu", compute_type="int8")

def grabar(segundos=4):
    print(f"Habla ahora ({segundos}s)...")
    audio = sd.rec(int(segundos * SAMPLE_RATE), samplerate=SAMPLE_RATE,
                   channels=1, dtype="float32")
    sd.wait()
    return audio.flatten()

def transcribir(audio, prompt=""):
    segmentos, _ = modelo.transcribe(
        audio, language="es", beam_size=5, vad_filter=True,
        initial_prompt=prompt or None,
    )
    return " ".join(s.text for s in segmentos).strip()

def escuchar(prompt=""):
    return transcribir(grabar(), prompt)

def hablar(texto):
    # Creamos el motor en cada llamada: evita un fallo conocido de pyttsx3
    # donde la segunda frase no se dice
    motor = pyttsx3.init()
    for v in motor.getProperty("voices"):
        if "spanish" in v.name.lower() or "es-" in v.id.lower() or "es_" in v.id.lower():
            motor.setProperty("voice", v.id)
            break
    motor.setProperty("rate", 175)  # velocidad; baja a 150 si va muy rápido
    motor.say(texto)
    motor.runAndWait()