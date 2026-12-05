"""Prueba de punta a punta sobre una base temporal (no toca lavanderia.db).

    .venv/bin/python tests/prueba_app.py
"""
import os
import re
import sqlite3
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(tempfile.mkdtemp(), "prueba.db")
os.environ["DB_PATH"] = DB
os.environ.pop("APP_PASSWORD", None)
sys.path.insert(0, RAIZ)

from app import app  # noqa: E402

c = app.test_client()


def ok(r, code=200):
    assert r.status_code == code, (r.status_code, r.get_data(as_text=True)[:300])
    return r


def texto(url):
    return ok(c.get(url)).get_data(as_text=True)


def nros(url):
    return sorted(set(re.findall(r'/pedidos/(\d+)"', texto(url))), key=int)


def nuevo(**datos):
    return c.post("/pedidos/nuevo", data=datos)


# --- Alta de pedidos ---
assert 'id="bloque-nuevo"' in texto("/pedidos/nuevo")
r = ok(nuevo(tipo_cliente="nuevo", nombre="Ana", apellido="Pérez", telefono="11 2345-6789",
             categorias=["Lavado Standart", "Plumón"], monto="12.500", ubicacion="Estantería 1"), 302)
assert r.headers["Location"] == "/pedidos/1/etiqueta?imprimir=1"
t = texto(r.headers["Location"])
assert "<svg" in t and "000001" in t and 'class="barra"' in t  # etiqueta con encabezado

t = ok(nuevo(tipo_cliente="nuevo", nombre="X", apellido="Y", telefono="1123456789",
             categorias=["Peluche"], monto="1", ubicacion="Estantería 1")).get_data(as_text=True)
assert "ya pertenece" in t  # teléfono único
for variante in ("+54 9 11 2345-6789", "+54 11 2345 6789", "011 2345-6789"):
    t = ok(nuevo(tipo_cliente="nuevo", nombre="X", apellido="Y", telefono=variante,
                 categorias=["Peluche"], monto="1", ubicacion="Estantería 1")).get_data(as_text=True)
    assert "ya pertenece a Ana Pérez" in t, variante  # mismo número con prefijo

ok(nuevo(tipo_cliente="nuevo", nombre="Ana", apellido="Gómez", telefono="1199998888",
         categorias=["Peluche"], monto="5000,50", ubicacion="Estantería 7", pagado="1"), 302)
ok(nuevo(tipo_cliente="existente", cliente="Ana Pérez (1123456789)",
         categorias=["Zapatillas"], monto="3000", ubicacion="Estantería 3"), 302)
assert "al menos un servicio" in ok(nuevo(tipo_cliente="existente", cliente="Ana Pérez (1123456789)",
                                  monto="3000", ubicacion="Estantería 3")).get_data(as_text=True)

# --- Escaneo / búsqueda por número ---
assert ok(c.get("/pedidos?q=000003&por=pedido"), 302).headers["Location"] == "/pedidos/3"
assert ok(c.get("/escanear?codigo=3", follow_redirects=True)).request.path == "/pedidos/3"
assert "No existe" in texto("/pedidos?q=999&por=pedido")

# --- Estados ---
t = texto("/pedidos/3")
assert "No pagado" in t and "No entregado" in t and "$ 3.000" in t
ok(c.post("/pedidos/3/pagado", data={"valor": "1"}), 302)
r = ok(c.post("/pedidos/3/entregado", data={"valor": "1", "volver": "/clientes/1"}), 302)
assert r.headers["Location"] == "/clientes/1"
assert ok(c.post("/pedidos/3/entregado", data={"valor": "1", "volver": "https://x.com"}), 302) \
    .headers["Location"] == "/pedidos/3"
ok(c.post("/pedidos/3/otracosa", data={"valor": "1"}), 404)
t = texto("/pedidos/3")
assert "Marcar como NO pagado" in t and "Marcar como NO entregado" in t
ok(c.post("/pedidos/1/ubicacion", data={"ubicacion": "Estantería 7"}), 302)
pend = texto("/").split("Últimos pedidos")[0]
assert '/pedidos/3"' not in pend and '/pedidos/1"' in pend

# --- Clientes ---
t = texto("/clientes?q=ana")
assert "1123456789" in t and "1199998888" in t
assert ok(c.get("/clientes?q=perez&por=apellido"), 302).headers["Location"] == "/clientes/1"
assert ok(c.get("/clientes?q=1199&por=telefono"), 302).headers["Location"] == "/clientes/2"
t = texto("/clientes/1")
assert "Pedido más reciente: Nº 000003" in t and "Debe $ 12.500" in t
assert "ya pertenece" in ok(c.post("/clientes/2/editar", data={
    "nombre": "Ana", "apellido": "Gómez", "telefono": "1123456789"})).get_data(as_text=True)

# --- Listado y filtros de pedidos ---
assert nros("/pedidos") == ["1", "2", "3"]
assert nros("/pedidos?pagado=si") == ["2", "3"]
assert nros("/pedidos?pagado=no") == ["1"]
assert nros("/pedidos?entregado=si") == ["3"]
assert nros("/pedidos?entregado=no&pagado=si") == ["2"]
assert nros("/pedidos?q=gomez&por=apellido") == ["2"]
assert nros("/pedidos?q=perez&por=apellido&entregado=no") == ["1"]
assert nros("/pedidos?q=ana&por=nombre") == ["1", "2", "3"]
assert nros("/pedidos?q=ana&por=apellido") == []
assert nros("/pedidos?q=1199998888&por=telefono") == ["2"]
assert nros("/pedidos?q=%2B54 9 11 9999-8888&por=telefono") == ["2"]
assert nros("/pedidos?q=3&pagado=si") == ["3"]
ok(c.get("/pedidos?pagina=99"))

# --- Inicio: "Para retirar" y "Deben" ---
# Estado: 1 Ana P (no pagado, no entregado) · 2 Ana G (pagado, no entregado) · 3 (pagado y entregado)
ok(c.post("/pedidos/2/pagado", data={"valor": "0"}), 302)
ok(c.post("/pedidos/2/entregado", data={"valor": "1"}), 302)  # 2: entregado sin pagar
t = texto("/")
retirar, resto = t.split("Deben", 1)
deben = resto.split("Últimos pedidos")[0]
assert '/pedidos/1"' in retirar and '/pedidos/2"' not in retirar and '/pedidos/3"' not in retirar
assert '/pedidos/2"' in deben and '/pedidos/1"' not in deben and "Total $ 5.000,50" in deben

# --- Entregar y cobrar ---
t = texto("/pedidos/1")
assert "Entregar y cobrar" in t and "Solo cobrar" in t and "Solo entregar" in t
assert "Entregar y cobrar" not in texto("/pedidos/2")  # ya entregado: solo falta cobrar
r = ok(c.post("/pedidos/1/entregar-y-cobrar", data={"volver": "/"}), 302)
assert r.headers["Location"] == "/"
t = texto("/pedidos/1")
assert "Marcar como NO pagado" in t and "Marcar como NO entregado" in t

# --- Observaciones ---
r = ok(nuevo(tipo_cliente="existente", cliente="Ana Gómez (1199998888)", categorias=["Otro"],
             monto="4000", ubicacion="Estantería 2", observaciones="Otro = cortinas\nMancha"), 302)
n4 = r.headers["Location"].split("/")[2]
assert "Obs: Otro = cortinas" in texto(r.headers["Location"])  # en la etiqueta
assert "Otro = cortinas" in texto(f"/pedidos/{n4}")
assert "📝" in texto("/pedidos")

# --- Editar pedido ---
t = texto(f"/pedidos/{n4}/editar")
assert 'value="Ana Gómez (1199998888)"' in t and 'value="4000"' in t and "Otro = cortinas" in t
assert 'value="Otro" checked' in t
r = ok(c.post(f"/pedidos/{n4}/editar", data={
    "cliente": "Ana Pérez (1123456789)", "categorias": ["Alfombra", "Peluche"],
    "monto": "9.999,50", "ubicacion": "Estantería 6", "observaciones": "corregido"}), 302)
t = texto(f"/pedidos/{n4}")
assert "Ana Pérez" in t and "Peluche, Alfombra" in t and "$ 9.999,50" in t \
    and "Estantería 6" in t and "corregido" in t
t = ok(c.post(f"/pedidos/{n4}/editar", data={
    "cliente": "Nadie (000)", "monto": "x", "ubicacion": "?"})).get_data(as_text=True)
assert "Elegí un cliente" in t and "al menos un servicio" in t and "monto no es válido" in t
assert "$ 9.999,50" in texto(f"/pedidos/{n4}")  # no cambió nada

# --- Borrar pedido ---
r = ok(c.post(f"/pedidos/{n4}/borrar"), 302)
assert r.headers["Location"] == "/clientes/1"
ok(c.get(f"/pedidos/{n4}"), 404)
r = ok(nuevo(tipo_cliente="existente", cliente="Ana Pérez (1123456789)", categorias=["Otro"],
             monto="1", ubicacion="Estantería 1"), 302)
assert r.headers["Location"].split("/")[2] == str(int(n4) + 1)  # el número borrado no se reutiliza
ok(c.post(f"/pedidos/{int(n4) + 1}/borrar"), 302)
ok(c.post("/pedidos/2/pagado", data={"valor": "1"}), 302)  # volver al estado anterior
ok(c.post("/pedidos/2/entregado", data={"valor": "0"}), 302)
ok(c.post("/pedidos/1/entregado", data={"valor": "0"}), 302)
ok(c.post("/pedidos/1/pagado", data={"valor": "0"}), 302)

# --- Ingresos por rango ---
con = sqlite3.connect(DB)
con.execute("UPDATE pedidos SET creado='2026-08-15 10:00:00' WHERE id=1")
con.execute("UPDATE pedidos SET creado='2026-11-20 10:00:00' WHERE id<>1")  # fijo: no depende de la fecha de hoy
con.commit()
con.close()


def kpis(url):
    return re.findall(r"<strong>(.*?)</strong>", texto(url))[:3]


assert kpis("/ingresos?desde=2026-08&hasta=2026-11")[0] == "$ 20.500,50"
assert kpis("/ingresos?desde=2026-11&hasta=2026-08") == kpis("/ingresos?desde=2026-08&hasta=2026-11")
assert kpis("/ingresos?mes=2026-08")[0] == "$ 12.500"
assert kpis("/ingresos?desde=2026-09&hasta=2026-10")[0] == "$ 0"
ok(c.get("/ingresos?desde=malo"), 400)

# --- Copias de seguridad ---
import gzip  # noqa: E402
import json  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import respaldo  # noqa: E402

drive = os.path.join(tempfile.mkdtemp(), "Backups La Celeste")
hoy = date.today()
est = respaldo.respaldo_diario(DB, drive=drive)
nombre = f"lavanderia-{hoy.isoformat()}.db.gz"
local = os.path.join(respaldo.carpeta_local(DB), nombre)
assert est["drive_ok"] and not est["error"] and est["kb"] > 0
assert os.path.exists(local) and os.path.exists(os.path.join(drive, nombre))
# la copia comprimida se abre y tiene los mismos pedidos
restaurada = os.path.join(tempfile.mkdtemp(), "restaurada.db")
with gzip.open(local) as f_in, open(restaurada, "wb") as f_out:
    f_out.write(f_in.read())
con = sqlite3.connect(restaurada)
assert con.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0] == 3
con.close()
mtime = os.path.getmtime(local)
respaldo.respaldo_diario(DB, drive=drive)
assert os.path.getmtime(local) == mtime  # una sola copia por día
assert "verificada (3 pedidos) y guardada en Google Drive" in texto("/")

# verificación de copias
v = respaldo.verificar(local)
assert v["ok"] and v["pedidos"] == 3 and v["clientes"] == 2 and v["ultimo_pedido"] == 3
danada = os.path.join(tempfile.mkdtemp(), "danada.db.gz")
with gzip.open(danada, "wb") as f:
    f.write(b"esto no es una base de datos" * 100)
assert not respaldo.verificar(danada)["ok"]
cortada = os.path.join(tempfile.mkdtemp(), "cortada.db.gz")
with open(local, "rb") as f_in, open(cortada, "wb") as f_out:
    f_out.write(f_in.read()[:200])  # descarga a medias
assert not respaldo.verificar(cortada)["ok"]
import subprocess  # noqa: E402
r = subprocess.run([sys.executable, os.path.join(RAIZ, "respaldo.py"), "verificar", local],
                   capture_output=True, text=True, cwd=RAIZ)
assert r.returncode == 0 and "Pedidos: 3" in r.stdout and "Nº 000003" in r.stdout, r.stdout + r.stderr
r = subprocess.run([sys.executable, os.path.join(RAIZ, "respaldo.py"), "verificar", danada],
                   capture_output=True, text=True, cwd=RAIZ)
assert r.returncode == 1 and "NO SIRVE" in r.stdout

# restaurar: se agrega un pedido después de la copia y al restaurar desaparece
ok(nuevo(tipo_cliente="existente", cliente="Ana Pérez (1123456789)", categorias=["Peluche"],
         monto="777", ubicacion="Estantería 1"), 302)
assert respaldo.contar(DB) == (2, 4)
assert not respaldo.restaurar_con_confirmacion(local, DB, preguntar=lambda _: "no")
assert respaldo.contar(DB) == (2, 4)  # cancelado: no cambió nada
assert respaldo.restaurar_con_confirmacion(local, DB, preguntar=lambda _: "si")
assert respaldo.contar(DB) == (2, 3)
assert "$ 777" not in texto("/pedidos")  # funciona con el sistema "abierto"
resguardos = sorted(n for n in os.listdir(respaldo.carpeta_local(DB)) if n.startswith("antes-de-restaurar"))
assert len(resguardos) == 1
resguardo = os.path.join(respaldo.carpeta_local(DB), resguardos[0])
assert respaldo.verificar(resguardo)["pedidos"] == 4  # se puede deshacer
respaldo.restaurar(resguardo, DB)
assert respaldo.contar(DB) == (2, 4) and "$ 777" in texto("/pedidos")
try:
    respaldo.restaurar(danada, DB)  # una copia dañada no toca nada
    raise AssertionError("debió rechazar la copia dañada")
except ValueError:
    pass
assert respaldo.contar(DB) == (2, 4)
# copia de una versión vieja (sin "observaciones"): al restaurar se agrega la columna
vieja_db = os.path.join(tempfile.mkdtemp(), "vieja.db")
con = sqlite3.connect(vieja_db)
con.executescript("""
  CREATE TABLE clientes (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL,
    apellido TEXT NOT NULL, telefono TEXT NOT NULL UNIQUE, creado TEXT NOT NULL);
  CREATE TABLE pedidos (id INTEGER PRIMARY KEY AUTOINCREMENT, cliente_id INTEGER NOT NULL,
    categorias TEXT NOT NULL, monto REAL NOT NULL, ubicacion TEXT NOT NULL,
    pagado INTEGER NOT NULL DEFAULT 0, creado TEXT NOT NULL);
  INSERT INTO clientes VALUES (1, 'Vieja', 'Copia', '3410000000', '2026-01-01 10:00:00');
  INSERT INTO pedidos VALUES (1, 1, 'Peluche', 100, 'Estantería 1', 1, '2026-01-01 10:00:00');""")
con.commit()
con.close()
vieja_gz = os.path.join(tempfile.mkdtemp(), "lavanderia-2026-01-01.db.gz")
respaldo.crear_copia(vieja_db, vieja_gz)
assert respaldo.restaurar_con_confirmacion(vieja_gz, DB, preguntar=lambda _: "SI")
assert "Vieja Copia" in texto("/pedidos/1") and "No entregado" in texto("/pedidos/1")
respaldo.restaurar(resguardo, DB)  # volver a los datos de la prueba
assert respaldo.contar(DB) == (2, 4)
con = sqlite3.connect(DB)
id_777 = con.execute("SELECT id FROM pedidos WHERE monto = 777").fetchone()[0]
con.close()
ok(c.post(f"/pedidos/{id_777}/borrar"), 302)
assert respaldo.contar(DB) == (2, 3)

# elegir la copia de una lista (sin escribir rutas)
lista = respaldo.copias_disponibles(DB, drive=drive)
nombres = [os.path.basename(r) for r in lista]
assert nombre in nombres and len(nombres) == len(set(nombres))  # la de hoy, sin repetir PC/Drive
assert any(n.startswith("antes-de-restaurar") for n in nombres)
assert os.path.dirname(lista[nombres.index(nombre)]) == respaldo.carpeta_local(DB)  # prefiere la PC
assert respaldo.elegir_copia(DB, preguntar=lambda _: "", drive=drive) is None  # Enter = cancelar
assert respaldo.elegir_copia(DB, preguntar=lambda _: "99", drive=drive) is None
elegida = respaldo.elegir_copia(DB, preguntar=lambda _: str(nombres.index(nombre) + 1), drive=drive)
assert elegida == lista[nombres.index(nombre)]
solo_drive = os.path.join(drive, "lavanderia-2026-01-15.db.gz")  # una copia que está solo en Drive
shutil_copy = __import__("shutil").copy
shutil_copy(local, solo_drive)
assert solo_drive in respaldo.copias_disponibles(DB, drive=drive)
os.remove(solo_drive)
# resguardo antes de actualizar: aparece en la lista para restaurar
r = subprocess.run([sys.executable, os.path.join(RAIZ, "respaldo.py"), "antes-de-actualizar"],
                   capture_output=True, text=True, cwd=RAIZ, env=dict(os.environ, DB_PATH=DB))
assert r.returncode == 0 and "antes-de-actualizar-" in r.stdout, r.stdout + r.stderr
assert any(os.path.basename(x).startswith("antes-de-actualizar-")
           for x in respaldo.copias_disponibles(DB, drive=drive))
# ruta mal escrita: mensaje claro, no toca nada
assert not respaldo.restaurar_con_confirmacion(r"D:\Mi unidad\Backups\no-existe.db.gz", DB,
                                               preguntar=lambda _: "SI")
assert respaldo.contar(DB) == (2, 3)

# limpieza: últimos 30 días + la primera de cada mes
viejas = tempfile.mkdtemp()
fechas = [hoy - timedelta(days=d) for d in range(0, 120, 3)]
for f in fechas:
    open(os.path.join(viejas, f"lavanderia-{f.isoformat()}.db.gz"), "w").close()
open(os.path.join(viejas, "otra-cosa.txt"), "w").close()
respaldo.limpiar(viejas, hoy)
quedan = sorted(os.listdir(viejas))
limite = hoy - timedelta(days=30)
esperadas = {f for f in fechas if f >= limite}
for mes in {f.strftime("%Y-%m") for f in fechas}:
    esperadas.add(min(f for f in fechas if f.strftime("%Y-%m") == mes))
assert quedan == sorted([f"lavanderia-{f.isoformat()}.db.gz" for f in esperadas] + ["otra-cosa.txt"])

# Drive con problemas: la copia local se hace igual y se avisa en el inicio
archivo = os.path.join(tempfile.mkdtemp(), "no-es-carpeta")
open(archivo, "w").close()
est = respaldo.respaldo_diario(DB, drive=archivo)
assert not est["drive_ok"] and "no en Drive" in est["error"]
assert "⚠ Copia de seguridad" in texto("/")
# Sin Drive instalado
est = respaldo.respaldo_diario(DB, drive=None)
assert not est["drive_ok"] and not est["error"]
assert "solo en esta PC" in texto("/")
# Copia vieja (el sistema estuvo días sin abrirse)
estado_json = os.path.join(respaldo.carpeta_local(DB), "estado.json")
datos = json.load(open(estado_json))
datos["fecha"] = (hoy - timedelta(days=5)).isoformat()
json.dump(datos, open(estado_json, "w"))
assert "la última es del" in texto("/")

print("TODO OK")
