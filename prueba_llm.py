import time
from llm import consultar

frases = [
    "ponme el correo",
    "necesito la calculadora",
    "que es microsoft teams",
    "cuentame un chiste corto",
    "hmm eso mmm",
]

for f in frases:
    t = time.time()
    print(f"{f!r} -> {consultar(f)}  ({time.time() - t:.1f}s)")