"""Copia de seguridad diaria de la base, comprimida, local y en Google Drive.

- Una copia por día: backups/lavanderia-AAAA-MM-DD.db.gz (pesa pocos KB).
- Si hay Google Drive para escritorio, la copia también va a
  "<unidad>:\\Mi unidad\\Backups La Celeste" y Drive la sube sola.
  La carpeta se detecta sola; para usar otra, crear configuracion.json con
  {"carpeta_drive": "D:\\\\otra\\\\carpeta"}.
- Se guardan las copias de los últimos 30 días y la primera de cada mes.
- El resultado queda en backups/estado.json (lo muestra la pantalla de inicio).
  La carpeta backups/ está siempre al lado de la base de datos.
"""
import gzip
import json
import os
import re
import shutil
import sqlite3
import string
import tempfile
from datetime import date, datetime, timedelta

DIR = os.path.dirname(os.path.abspath(__file__))
NOMBRE_DRIVE = "Backups La Celeste"
DIAS_A_GUARDAR = 30
PATRON = re.compile(r"^lavanderia-(\d{4}-\d{2}-\d{2})\.db\.gz$")


def carpeta_drive():
    """Carpeta de Drive configurada o detectada. None si no hay Drive."""
    config = os.path.join(DIR, "configuracion.json")
    if os.path.exists(config):
        with open(config, encoding="utf-8") as f:
            ruta = json.load(f).get("carpeta_drive")
        if ruta:
            return ruta
    if os.name == "nt":  # Google Drive para escritorio monta una unidad (G:, H:, ...)
        for letra in string.ascii_uppercase:
            for nombre in ("Mi unidad", "My Drive"):
                raiz = f"{letra}:\\{nombre}"
                if os.path.isdir(raiz):
                    return os.path.join(raiz, NOMBRE_DRIVE)
    return None


def crear_copia(db_path, destino):
    """Copia consistente (aunque la app esté en uso) y comprimida con gzip."""
    fd, temporal = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        origen = sqlite3.connect(db_path)
        copia = sqlite3.connect(temporal)
        with copia:
            origen.backup(copia)
        copia.close()
        origen.close()
        parcial = destino + ".parcial"
        with open(temporal, "rb") as f_in, gzip.open(parcial, "wb", compresslevel=9) as f_out:
            shutil.copyfileobj(f_in, f_out)
        os.replace(parcial, destino)
    finally:
        os.remove(temporal)


def limpiar(carpeta, hoy):
    """Borra copias viejas: deja los últimos 30 días y la primera de cada mes."""
    fechas = sorted(PATRON.match(n).group(1) for n in os.listdir(carpeta) if PATRON.match(n))
    limite = (hoy - timedelta(days=DIAS_A_GUARDAR)).isoformat()
    primera_del_mes = {}
    for f in fechas:
        primera_del_mes.setdefault(f[:7], f)
    for f in fechas:
        if f < limite and primera_del_mes[f[:7]] != f:
            os.remove(os.path.join(carpeta, f"lavanderia-{f}.db.gz"))


def carpeta_local(db_path):
    """La carpeta backups/ queda al lado de la base."""
    return os.path.join(os.path.dirname(os.path.abspath(db_path)), "backups")


def respaldo_diario(db_path, hoy=None, drive=...):
    """Hace la copia del día si todavía no existe. Devuelve el estado."""
    hoy = hoy or date.today()
    drive = carpeta_drive() if drive is ... else drive
    nombre = f"lavanderia-{hoy.isoformat()}.db.gz"
    carpeta = carpeta_local(db_path)
    os.makedirs(carpeta, exist_ok=True)
    local = os.path.join(carpeta, nombre)
    estado = {"fecha": hoy.isoformat(), "hora": datetime.now().strftime("%H:%M"),
              "kb": None, "drive": drive, "drive_ok": False, "error": None}
    try:
        if not os.path.exists(local):
            crear_copia(db_path, local)
        estado["kb"] = round(os.path.getsize(local) / 1024, 1)
        limpiar(carpeta, hoy)
    except Exception as e:  # noqa: BLE001 - el error se muestra en la pantalla de inicio
        estado["error"] = f"No se pudo hacer la copia: {e}"
    if drive and not estado["error"]:
        try:
            os.makedirs(drive, exist_ok=True)
            en_drive = os.path.join(drive, nombre)
            if not os.path.exists(en_drive):
                shutil.copy2(local, en_drive + ".parcial")
                os.replace(en_drive + ".parcial", en_drive)
            limpiar(drive, hoy)
            estado["drive_ok"] = True
        except Exception as e:  # noqa: BLE001
            estado["error"] = f"La copia se hizo en la PC pero no en Drive: {e}"
    with open(os.path.join(carpeta, "estado.json"), "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False)
    return estado


def leer_estado(db_path):
    try:
        with open(os.path.join(carpeta_local(db_path), "estado.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


if __name__ == "__main__":  # copia manual: python respaldo.py
    from app import DB_PATH
    print(respaldo_diario(DB_PATH))
