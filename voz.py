import asyncio, os, tempfile, queue, time, collections
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import numpy as np
import sounddevice as sd
import pyttsx3
import edge_tts
import pygame
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
VOZ = "es-CO-SalomeNeural"   # pon aquí la voz que elegiste

print("Cargando modelo de voz...")
modelo = WhisperModel("small", device="cpu", compute_type="int8")


# ---------- Micrófono: se abre una sola vez ----------
_q = queue.Queue()
BLOQUE = int(SAMPLE_RATE * 0.03)   # bloques de 30 ms
_umbral = 0.01


def _callback(indata, frames, t, status):
    _q.put(indata.copy().flatten())


_stream = sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32",
                         blocksize=BLOQUE, callback=_callback)
_stream.start()


def vaciar_cola():
    while not _q.empty():
        try:
            _q.get_nowait()
        except queue.Empty:
            break


def calibrar(segundos=1.5):
    """Mide el ruido de fondo. Haz silencio durante este momento."""
    global _umbral
    print("Calibrando ruido de fondo, haz silencio...")
    vaciar_cola()
    niveles = []
    fin = time.time() + segundos
    while time.time() < fin:
        b = _q.get()
        niveles.append(float(np.sqrt(np.mean(b ** 2))))
    _umbral = max(0.01, float(np.mean(niveles)) * 3)
    print(f"Umbral de voz: {_umbral:.4f}")


# ---------- Oído ----------
def transcribir(audio, prompt=""):
    segmentos, _ = modelo.transcribe(
        audio, language="es", beam_size=5, vad_filter=True,
        initial_prompt=prompt or None,
    )
    return " ".join(s.text for s in segmentos).strip()


def grabar_frase(timeout=None, max_seg=10):
    """Espera a que hables y graba hasta que haces silencio.
    Devuelve el audio, o None si no hablaste a tiempo."""
    previo = collections.deque(maxlen=10)   # ~300 ms antes de hablar
    audio, hablando, silencio = [], False, 0
    inicio = time.time()
    while True:
        try:
            b = _q.get(timeout=0.5)
        except queue.Empty:
            if timeout and time.time() - inicio > timeout:
                return None
            continue
        fuerte = float(np.sqrt(np.mean(b ** 2))) > _umbral
        if not hablando:
            previo.append(b)
            if fuerte:
                hablando = True
                audio = list(previo)
            elif timeout and time.time() - inicio > timeout:
                return None
        else:
            audio.append(b)
            silencio = 0 if fuerte else silencio + 1
            if silencio > 27 or len(audio) > max_seg / 0.03:   # ~0.8 s de silencio
                break
    audio = np.concatenate(audio)
    return audio if len(audio) > SAMPLE_RATE * 0.4 else None


def escuchar_frase(timeout=None, prompt=""):
    audio = grabar_frase(timeout)
    return transcribir(audio, prompt) if audio is not None else ""


def escuchar(prompt=""):
    """Versión simple (solo para pruebas): vacía la cola y espera una frase."""
    vaciar_cola()
    return escuchar_frase(timeout=6, prompt=prompt)


# ---------- Voz ----------
def hablar_local(texto):
    motor = pyttsx3.init()
    for v in motor.getProperty("voices"):
        if "spanish" in v.name.lower() or "es-" in v.id.lower() or "es_" in v.id.lower():
            motor.setProperty("voice", v.id)
            break
    motor.setProperty("rate", 175)
    motor.say(texto)
    motor.runAndWait()


def _hablar_tts(texto):
    try:
        ruta = os.path.join(tempfile.gettempdir(), "asistente_tts.mp3")
        asyncio.run(edge_tts.Communicate(texto, VOZ, rate="+5%").save(ruta))
        pygame.mixer.init()
        pygame.mixer.music.load(ruta)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.wait(50)
        pygame.mixer.music.unload()
    except Exception as e:
        print(f"(Sin voz natural: {e}) usando voz local")
        hablar_local(texto)


def hablar(texto):
    _hablar_tts(texto)
    vaciar_cola()   # descarta lo que el micrófono captó mientras el asistente hablaba