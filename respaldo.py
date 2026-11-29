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


def verificar(ruta_gz):
    """Descomprime la copia y comprueba que la base esté sana y tenga los datos.

    Devuelve {"ok", "clientes", "pedidos", "ultimo_pedido", "ultima_fecha", "error"}.
    """
    resultado = {"ok": False, "clientes": None, "pedidos": None,
                 "ultimo_pedido": None, "ultima_fecha": None, "error": None}
    fd, temporal = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        with gzip.open(ruta_gz, "rb") as f_in, open(temporal, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)
        con = sqlite3.connect(temporal)
        try:
            chequeo = con.execute("PRAGMA integrity_check").fetchone()[0]
            if chequeo != "ok":
                raise ValueError(f"base dañada ({chequeo})")
            resultado["clientes"] = con.execute("SELECT COUNT(*) FROM clientes").fetchone()[0]
            resultado["pedidos"] = con.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
            ultimo = con.execute("SELECT id, creado FROM pedidos ORDER BY id DESC LIMIT 1").fetchone()
            if ultimo:
                resultado["ultimo_pedido"], resultado["ultima_fecha"] = ultimo
        finally:
            con.close()
        resultado["ok"] = True
    except Exception as e:  # noqa: BLE001 - copia ilegible, incompleta o que no es de este sistema
        resultado["error"] = str(e)
    finally:
        os.remove(temporal)
    return resultado


def contar(db_path):
    """(clientes, pedidos) de una base; (0, 0) si no existe o está vacía."""
    if not os.path.exists(db_path):
        return 0, 0
    con = sqlite3.connect(db_path)
    try:
        return tuple(con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                     for t in ("clientes", "pedidos"))
    except sqlite3.Error:
        return 0, 0
    finally:
        con.close()


def guardar_resguardo(db_path, motivo):
    """Copia de lo actual en backups/antes-de-<motivo>-<fecha_hora>.db.gz (None si no hay base).

    Estas copias no se borran solas y aparecen en la lista para restaurar.
    """
    if not os.path.exists(db_path):
        return None
    carpeta = carpeta_local(db_path)
    os.makedirs(carpeta, exist_ok=True)
    marca = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    resguardo = os.path.join(carpeta, f"antes-de-{motivo}-{marca}.db.gz")
    n = 2
    while os.path.exists(resguardo):  # nunca pisar otro resguardo (ni la copia a restaurar)
        resguardo = os.path.join(carpeta, f"antes-de-{motivo}-{marca}-{n}.db.gz")
        n += 1
    crear_copia(db_path, resguardo)
    return resguardo


def restaurar(ruta_gz, db_path):
    """Reemplaza el contenido de la base por el de una copia.

    Antes guarda lo actual en backups/antes-de-restaurar-<fecha_hora>.db.gz (para
    poder deshacer). Usa la API de copia de SQLite, así funciona con el sistema
    abierto. Devuelve la ruta de esa copia de resguardo (o None si no había base).
    """
    v = verificar(ruta_gz)
    if not v["ok"]:
        raise ValueError(f"la copia no sirve: {v['error']}")
    resguardo = guardar_resguardo(db_path, "restaurar")
    fd, temporal = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        with gzip.open(ruta_gz, "rb") as f_in, open(temporal, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)
        origen = sqlite3.connect(temporal)
        destino = sqlite3.connect(db_path)
        with destino:
            origen.backup(destino)
        destino.close()
        origen.close()
    finally:
        os.remove(temporal)
    return resguardo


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
              "kb": None, "drive": drive, "drive_ok": False, "error": None,
              "verificada": False, "pedidos": None, "clientes": None}
    try:
        if not os.path.exists(local):
            crear_copia(db_path, local)
        v = verificar(local)
        if not v["ok"]:
            os.remove(local)  # se reintenta en la próxima revisión (cada hora)
            raise ValueError(f"la copia salió dañada y se va a reintentar ({v['error']})")
        estado.update(verificada=True, pedidos=v["pedidos"], clientes=v["clientes"],
                      kb=round(os.path.getsize(local) / 1024, 1))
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


def copias_disponibles(db_path, drive=...):
    """Copias para elegir: las de la PC y las de Drive (sin repetir), de la más nueva
    a la más vieja. Incluye los resguardos "antes-de-restaurar" y "antes-de-actualizar"."""
    drive = carpeta_drive() if drive is ... else drive
    encontradas = {}
    for carpeta in (carpeta_local(db_path), drive):
        if carpeta and os.path.isdir(carpeta):
            for n in os.listdir(carpeta):
                if n.endswith(".db.gz") and (PATRON.match(n) or n.startswith("antes-de-")):
                    encontradas.setdefault(n, os.path.join(carpeta, n))  # primero la de la PC
    return [encontradas[n] for n in sorted(encontradas, key=lambda n: os.path.getmtime(encontradas[n]),
                                            reverse=True)]


def elegir_copia(db_path, preguntar=input, drive=...):
    """Muestra las copias numeradas y devuelve la ruta elegida (o None)."""
    copias = copias_disponibles(db_path, drive)
    if not copias:
        print("No hay copias de seguridad para restaurar.")
        return None
    print("\nCopias disponibles (la 1 es la más nueva):\n")
    for i, ruta in enumerate(copias[:40], 1):
        donde = "Drive" if drive and ruta.startswith(str(drive)) else "PC"
        nombre = os.path.basename(ruta).replace(".db.gz", "")
        print(f"  {i:>2}. {nombre:<42} ({donde})")
    respuesta = preguntar("\nEscribí el número de la copia (o Enter para cancelar): ").strip()
    if not respuesta.isdigit() or not 1 <= int(respuesta) <= min(len(copias), 40):
        print("Cancelado. No se cambió nada.")
        return None
    return copias[int(respuesta) - 1]


def mostrar_verificacion(ruta):
    print(f"\nCopia: {ruta}")
    if not os.path.exists(ruta):
        print("  ✗ No encontré ese archivo. Revisá que la ruta esté bien escrita,")
        print("    o escribí solo:  .venv\\Scripts\\python.exe respaldo.py restaurar")
        print("    para elegir la copia de una lista.")
        return False
    v = verificar(ruta)
    if not v["ok"]:
        print(f"  ✗ NO SIRVE: {v['error']}")
        return False
    print("  ✔ La copia está sana y se puede restaurar.")
    print(f"  Clientes: {v['clientes']}   Pedidos: {v['pedidos']}")
    if v["ultimo_pedido"]:
        print(f"  Último pedido: Nº {v['ultimo_pedido']:06d} del {v['ultima_fecha'][:16]}")
    return True


def restaurar_con_confirmacion(ruta, db_path, preguntar=input):
    if not mostrar_verificacion(ruta):
        return False
    clientes, pedidos = contar(db_path)
    print(f"\nAhora el sistema tiene: {clientes} clientes y {pedidos} pedidos.")
    print("Si restaurás, esos datos se reemplazan por los de la copia.")
    print("(Antes se guarda una copia de lo actual, por si hay que deshacer.)")
    if preguntar("\nEscribí SI para restaurar: ").strip().upper() != "SI":
        print("Cancelado. No se cambió nada.")
        return False
    resguardo = restaurar(ruta, db_path)
    from app import init_db
    init_db()  # si la copia es de una versión vieja, agrega las columnas nuevas
    clientes, pedidos = contar(db_path)
    print(f"\n✔ Restaurado: ahora hay {clientes} clientes y {pedidos} pedidos.")
    print("  Recargá la página del sistema (F5) para ver los datos.")
    if resguardo:
        print(f"  Lo que había antes quedó guardado como:\n  {os.path.basename(resguardo)}")
        print("  Para deshacer, ejecutá de nuevo 'respaldo.py restaurar' y elegí ese de la lista.")
    return True


if __name__ == "__main__":
    # python respaldo.py                      → hace (si falta) y verifica la copia de hoy
    # python respaldo.py verificar ARCHIVO     → revisa una copia cualquiera (.db.gz)
    # python respaldo.py restaurar             → elegir de una lista numerada y restaurar
    # python respaldo.py restaurar ARCHIVO     → vuelve la base a esa copia (pide confirmación)
    # python respaldo.py antes-de-actualizar   → resguardo de lo actual (lo usa actualizar.ps1)
    import sys
    if len(sys.argv) >= 3 and sys.argv[1] == "verificar":
        ok = all([mostrar_verificacion(r) for r in sys.argv[2:]])
        sys.exit(0 if ok else 1)
    from app import DB_PATH
    if len(sys.argv) == 2 and sys.argv[1] == "antes-de-actualizar":
        ruta = guardar_resguardo(DB_PATH, "actualizar")
        if ruta and not verificar(ruta)["ok"]:
            print("✗ No se pudo guardar una copia sana de los datos. No actualices.")
            sys.exit(1)
        print(f"✔ Copia de los datos guardada: {os.path.basename(ruta)}" if ruta
              else "No hay datos todavía (instalación nueva).")
        sys.exit(0)
    if len(sys.argv) in (2, 3) and sys.argv[1] == "restaurar":
        ruta = sys.argv[2] if len(sys.argv) == 3 else elegir_copia(DB_PATH)
        sys.exit(0 if ruta and restaurar_con_confirmacion(ruta, DB_PATH) else 1)
    est = respaldo_diario(DB_PATH)
    if est["error"]:
        print(f"\n✗ {est['error']}")
    else:
        print(f"\n✔ Copia del {est['fecha']} verificada: {est['clientes']} clientes, "
              f"{est['pedidos']} pedidos, {est['kb']} KB.")
        print(f"  En Google Drive: {est['drive']}" if est["drive_ok"]
              else "  Solo en esta PC (no se encontró Google Drive).")
