import asyncio, os, tempfile
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import edge_tts
import pygame

VOCES = [
    "es-CO-SalomeNeural",
    "es-CO-GonzaloNeural",
    "es-MX-DaliaNeural",
    "es-MX-JorgeNeural",
    "es-ES-ElviraNeural",
    "es-AR-ElenaNeural",
]
FRASE = "Listo, abriendo Outlook. ¿Necesitas algo más?"

pygame.mixer.init()
ruta = os.path.join(tempfile.gettempdir(), "prueba_voz.mp3")

for voz in VOCES:
    print(f"Probando: {voz}")
    try:
        asyncio.run(edge_tts.Communicate(FRASE, voz).save(ruta))
        pygame.mixer.music.load(ruta)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.wait(50)
        pygame.mixer.music.unload()
    except Exception as e:
        print(f"  No disponible: {e}")
    input("  Enter para la siguiente...")