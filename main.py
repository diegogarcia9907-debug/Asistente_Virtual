from voz import escuchar
from cerebro import interpretar, vocabulario
from acciones import ejecutar

print("Enter = hablar | o escribe una orden | 'salir' para terminar")
while True:
    entrada = input("> ").strip()
    if entrada in ("salir", "chao"):
        break
    if entrada == "":
        entrada = escuchar(vocabulario())
        print(f"Escuché: {entrada!r}")
    cmd = interpretar(entrada)
    ejecutar(cmd) if cmd else print("No entendí esa orden.")