from voz import escuchar_frase, hablar, calibrar
from cerebro import interpretar, vocabulario, detectar_activacion, normalizar, NOMBRE
from acciones import ejecutar

ACTIVACION = f"Oye {NOMBRE}, abre Outlook."
VENTANA = 8   # segundos que sigue atento después de una orden


def procesar(orden):
    if normalizar(orden) in ("salir", "chao", "hasta luego"):
        hablar("Hasta luego")
        return False
    cmd = interpretar(orden)            # 1) catálogo: rápido y gratis
    if cmd:
        hablar(f"Listo, abriendo {cmd['alias'][0]}")
        ejecutar(cmd)
        return True
    tipo, valor = consultar(orden)      # 2) LLM solo si el catálogo no encontró nada
    if tipo == "abrir":
        hablar(f"Listo, abriendo {valor['alias'][0]}")
        ejecutar(valor)
    elif tipo == "responder":
        hablar(valor)
    else:
        hablar("No entendí esa orden")
    return True


def conversar():
    """Tras una orden, sigue escuchando sin pedir el nombre.
    Devuelve False si el usuario pidió salir."""
    while True:
        orden = escuchar_frase(timeout=VENTANA, prompt=vocabulario())
        print(f"[oí] {orden!r}")
        if not orden:
            return True                      # silencio: vuelve a modo espera
        if normalizar(orden) in ("gracias", "eso es todo", "nada mas"):
            hablar("Con gusto")
            return True
        if not procesar(orden):
            return False


calibrar()
print(f"Manos libres activo. Di 'oye {NOMBRE}' (Ctrl+C para salir)")
try:
    while True:
        texto = escuchar_frase(prompt=ACTIVACION)
        print(f"[oí] {texto!r}")
        if not texto:
            continue
        orden = detectar_activacion(texto)
        if orden is None:
            continue                         # no era para el asistente
        if not orden:
            hablar("Dime")
            orden = escuchar_frase(timeout=6, prompt=vocabulario())
            print(f"[oí] {orden!r}")
            if not orden:
                hablar("No te escuché")
                continue
        print(f"Orden: {orden!r}")
        if not procesar(orden):
            break
        if not conversar():
            break
except KeyboardInterrupt:
    print("\nCerrado.")