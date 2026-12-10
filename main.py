from voz import escuchar, hablar
from cerebro import interpretar, vocabulario
from acciones import ejecutar

print("Enter = hablar | o escribe una orden | 'salir' para terminar")
hablar("Hola, ¿en qué te ayudo?")
while True:
    entrada = input("> ").strip()
    if entrada in ("salir", "chao"):
        hablar("Hasta luego")
        break
    if entrada == "":
        entrada = escuchar(vocabulario())
        print(f"Escuché: {entrada!r}")
    cmd = interpretar(entrada)
    if cmd:
        hablar(f"Abriendo {cmd['alias'][0]}")
        ejecutar(cmd)
    else:
        hablar("No entendí esa orden")