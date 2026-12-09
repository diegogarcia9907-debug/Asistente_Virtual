import os, sys, subprocess, webbrowser, re, unicodedata
from pathlib import Path
from voz import escuchar

COMANDOS = {
    "youtube":     {"tipo": "web",  "destino": "https://youtube.com"},
    "documentos":  {"tipo": "ruta", "destino": str(Path.home() / "Documents")},
    "calculadora": {"tipo": "app",  "windows": "calc.exe", "linux": "gnome-calculator"},
}

def abrir_ruta(ruta):
    if sys.platform == "win32":
        os.startfile(ruta)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", ruta])
    else:
        subprocess.Popen(["xdg-open", ruta])

def ejecutar(cmd):
    if cmd["tipo"] == "web":
        webbrowser.open(cmd["destino"])
    elif cmd["tipo"] == "ruta":
        abrir_ruta(cmd["destino"])
    elif cmd["tipo"] == "app":
        so = "windows" if sys.platform == "win32" else "linux"
        subprocess.Popen([cmd[so]])

# NUEVO: limpia lo que devuelve Whisper ("Abre YouTube." -> "abre youtube")
def normalizar(texto):
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")  # quita tildes
    return re.sub(r"[^\w\s]", "", texto).strip()                          # quita puntuación

def interpretar(texto):
    texto = normalizar(texto)
    for prefijo in ("abre ", "abrir ", "abreme ", "ponme "):
        if texto.startswith(prefijo):
            return COMANDOS.get(texto[len(prefijo):].strip())
    return None

print("Enter = hablar | o escribe una orden | 'salir' para terminar")
while True:
    entrada = input("> ").strip()
    if entrada in ("salir", "chao"):
        break
    if entrada == "":
        entrada = escuchar()
        print(f"Escuché: {entrada!r}")
    cmd = interpretar(entrada)
    ejecutar(cmd) if cmd else print("No entendí esa orden.")