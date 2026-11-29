"""Servidor del sistema para la PC del negocio (lo arranca abrir.pyw, sin ventana).

- Sirve la app con waitress en http://127.0.0.1:5000 (solo esta PC).
- Cada hora revisa si ya se hizo la copia de seguridad del día.
- Los mensajes y errores quedan en logs/servidor.log.
"""
import logging
import os
import threading
import time
from logging.handlers import RotatingFileHandler

DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(DIR)
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[RotatingFileHandler("logs/servidor.log", maxBytes=1_000_000, backupCount=3,
                                  encoding="utf-8")])
log = logging.getLogger("lavanderia")

from app import DB_PATH, app  # noqa: E402
import respaldo  # noqa: E402


def copias_diarias():
    while True:
        try:
            estado = respaldo.respaldo_diario(DB_PATH)
            if estado["error"]:
                log.warning(estado["error"])
        except Exception:  # noqa: BLE001
            log.exception("Fallo la copia de seguridad")
        time.sleep(3600)


if __name__ == "__main__":
    from waitress import serve

    threading.Thread(target=copias_diarias, daemon=True).start()
    host = os.environ.get("HOST", "127.0.0.1")
    puerto = int(os.environ.get("PORT", 5000))
    log.info("Iniciando en http://%s:%s", host, puerto)
    serve(app, host=host, port=puerto, threads=4)
