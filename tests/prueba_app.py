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
con.commit()
con.close()


def kpis(url):
    return re.findall(r"<strong>(.*?)</strong>", texto(url))[:3]


assert kpis("/ingresos?desde=2026-08&hasta=2026-11")[0] == "$ 20.500,50"
assert kpis("/ingresos?desde=2026-11&hasta=2026-08") == kpis("/ingresos?desde=2026-08&hasta=2026-11")
assert kpis("/ingresos?mes=2026-08")[0] == "$ 12.500"
assert kpis("/ingresos?desde=2026-09&hasta=2026-10")[0] == "$ 0"
ok(c.get("/ingresos?desde=malo"), 400)

print("TODO OK")
