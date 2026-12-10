import difflib
import re, json, unicodedata
from pathlib import Path

NOMBRE = "asistente"   # cámbialo por el nombre que quieras darle

def detectar_activacion(texto):
    """Si oye el nombre, devuelve lo que viene después (puede ser '').
    Si no lo oye, devuelve None."""
    palabras = normalizar(texto).split()
    for i, p in enumerate(palabras):
        if difflib.SequenceMatcher(None, p, NOMBRE).ratio() >= 0.75:
            return " ".join(palabras[i + 1:])
    return None
def cargar_catalogo():
    ruta = Path(__file__).parent / "catalogo.json"
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)

CATALOGO = cargar_catalogo()

def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.lower().strip())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w\s]", "", texto).strip()

def interpretar(texto):
    texto = normalizar(texto)
    mejor, largo = None, 0
    for cmd in CATALOGO.values():
        for alias in cmd["alias"]:
            a = normalizar(alias)
            if a in texto and len(a) > largo:
                mejor, largo = cmd, len(a)
    return mejor

def vocabulario():
    return "Comandos: " + ", ".join(
        f"abre {a}" for c in CATALOGO.values() for a in c["alias"]) + "."