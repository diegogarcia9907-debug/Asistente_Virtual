import re, json, unicodedata
from pathlib import Path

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