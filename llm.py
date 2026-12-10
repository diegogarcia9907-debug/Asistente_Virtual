import json
import ollama
from cerebro import CATALOGO

MODELO = "qwen2.5:1.5b"

SISTEMA = (
    "Eres un asistente de voz en español. Respondes SOLO con JSON.\n"
    "Formato: {\"accion\": \"abrir\" | \"responder\" | \"nada\", "
    "\"objetivo\": \"...\", \"respuesta\": \"...\"}\n"
    "- Si el usuario quiere abrir algo, accion=\"abrir\" y objetivo debe ser "
    "EXACTAMENTE el nombre principal (lo que va antes del paréntesis) de: {lista}.\n"
    "- Si hace una pregunta o conversa, accion=\"responder\" y respuesta es "
    "una frase corta (máximo 25 palabras).\n"
    "- NUNCA digas que hiciste algo (enviar, abrir, borrar). Solo puedes abrir "
    "cosas del catálogo; si piden otra acción, accion=\"nada\".\n"
    "- Si no tiene sentido o no es para ti, accion=\"nada\"."
)

# Palabras que delatan una respuesta que finge haber hecho una acción
FRASES_PROHIBIDAS = ("envié", "envie", "abrí", "abri", "borré", "borre",
                     "listo", "hecho", "ya lo hice", "te envié")


def _lista_opciones():
    """Nombre principal de cada comando junto con sus alias."""
    return "; ".join(
        f"{clave} (también: {', '.join(c['alias'])})"
        for clave, c in CATALOGO.items()
    )


def consultar(texto):
    """Devuelve ('abrir', comando) | ('responder', texto) | (None, None)."""
    sistema = SISTEMA.replace("{lista}", _lista_opciones())
    try:
        r = ollama.chat(
            model=MODELO,
            messages=[{"role": "system", "content": sistema},
                      {"role": "user", "content": texto}],
            format="json",
            options={"temperature": 0, "num_predict": 100},
            keep_alive="2m",   # libera la RAM tras 2 min sin uso
        )
        datos = json.loads(r["message"]["content"])
    except Exception as e:
        print(f"(LLM no disponible: {e})")
        return None, None

    accion = datos.get("accion")

    # Validación: solo se abre lo que existe en el catálogo
    if accion == "abrir" and datos.get("objetivo") in CATALOGO:
        return "abrir", CATALOGO[datos["objetivo"]]

    # Filtro: se descartan respuestas que afirmen haber hecho algo
    if accion == "responder" and datos.get("respuesta"):
        resp = str(datos["respuesta"])
        if any(p in resp.lower() for p in FRASES_PROHIBIDAS):
            return None, None
        return "responder", resp

    return None, None