"""Lo que ejecuta el acceso directo "La Celeste" (con pythonw: sin ventana negra).

1. Si el sistema no está corriendo, arranca servidor.py en segundo plano.
2. Abre el sistema en una ventana propia (Chrome o Edge en modo aplicación).
"""
import os
import subprocess
import sys
import time
import webbrowser
from urllib.request import urlopen

DIR = os.path.dirname(os.path.abspath(__file__))
URL = f"http://127.0.0.1:{os.environ.get('PORT', 5000)}/"


def responde():
    try:
        urlopen(URL, timeout=1)
        return True
    except OSError:
        return False


def avisar(mensaje):
    if os.name == "nt":
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, mensaje, "La Celeste", 0x10)
    else:
        print(mensaje, file=sys.stderr)


def arrancar_servidor():
    opciones = {}
    if os.name == "nt":  # que siga vivo aunque se cierre este lanzador
        opciones["creationflags"] = 0x00000008 | 0x00000200  # DETACHED | NEW_PROCESS_GROUP
    else:
        opciones["start_new_session"] = True
    subprocess.Popen([sys.executable, os.path.join(DIR, "servidor.py")], cwd=DIR,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, close_fds=True, **opciones)


def navegador():
    """Chrome si está instalado; si no, Edge (viene con Windows)."""
    if os.name != "nt":
        return None
    candidatos = []
    for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"),
                 os.environ.get("LOCALAPPDATA")):
        if base:
            candidatos += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                           os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")]
    candidatos.sort(key=lambda r: "Edge" in r)  # primero Chrome
    return next((c for c in candidatos if os.path.exists(c)), None)


def main():
    if not responde():
        arrancar_servidor()
        for _ in range(60):
            time.sleep(0.5)
            if responde():
                break
        else:
            avisar("No se pudo iniciar el sistema.\n\nRevisá el archivo logs\\servidor.log "
                   "en la carpeta del sistema.")
            return
    exe = navegador()
    if exe:
        subprocess.Popen([exe, f"--app={URL}", "--start-maximized"])
    else:
        webbrowser.open(URL)


if __name__ == "__main__":
    main()
