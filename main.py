from voz import escuchar, escuchar_frase, hablar
from cerebro import interpretar, vocabulario, detectar_activacion, normalizar, NOMBRE
from acciones import ejecutar

ACTIVACION = f"Oye {NOMBRE}, abre Outlook."

def procesar(orden):
    if normalizar(orden) in ("salir", "chao", "hasta luego"):
        hablar("Hasta luego")
        return False
    cmd = interpretar(orden)
    if cmd:
        hablar(f"Listo, abriendo {cmd['alias'][0]}")
        ejecutar(cmd)
    else:
        hablar("No entendí esa orden")
    return True

print(f"Manos libres activo. Di 'oye {NOMBRE}' (Ctrl+C para salir)")
try:
    while True:
        texto = escuchar_frase(prompt=ACTIVACION)
        if not texto:
            continue
        orden = detectar_activacion(texto)
        if orden is None:
            continue                      # no era para el asistente
        if not orden:
            hablar("Dime")
            orden = escuchar_frase(timeout=6, prompt=vocabulario())
            if not orden:
                hablar("No te escuché")
                continue
        print(f"Orden: {orden!r}")
        if not procesar(orden):
            break
except KeyboardInterrupt:
    print("\nCerrado.")