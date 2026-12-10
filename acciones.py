import os, sys, subprocess, webbrowser

def abrir_ruta(ruta):
    ruta = os.path.expanduser(ruta)
    if sys.platform == "win32":
        os.startfile(ruta)
    else:
        subprocess.Popen(["xdg-open", ruta])

def abrir_app(cmd):
    if sys.platform == "win32":
        os.startfile(cmd["windows"])
    else:
        subprocess.Popen([cmd["linux"]])

def ejecutar(cmd):
    try:
        if cmd["tipo"] == "web":
            webbrowser.open(cmd["destino"])
        elif cmd["tipo"] == "ruta":
            abrir_ruta(cmd["destino"])
        elif cmd["tipo"] == "app":
            abrir_app(cmd)
    except (OSError, KeyError) as e:
        print(f"No pude ejecutar eso: {e}")