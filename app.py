"""Sistema básico de pedidos para la lavandería.

Flask + SQLite. Ejecutar con:  python app.py   (abre en http://localhost:5000)
"""
import io
import os
import re
import secrets
import sqlite3
import unicodedata
from datetime import datetime
from functools import wraps
from zoneinfo import ZoneInfo

import barcode
from barcode.writer import SVGWriter
from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from markupsafe import Markup

import respaldo

# ---------------------------------------------------------------------------
# Configuración (editar acá)
# ---------------------------------------------------------------------------
NOMBRE_LAVANDERIA = "La Celeste"

# Servicios (tomados del Google Form)
CATEGORIAS = [
    "Lavado Standart",
    "Lavado Standart+",
    "Manta chica",
    "Acolchado 1 plaza",
    "Acolchado 2 plazas",
    "Acolchado 2 plazas+",
    "Plumón",
    "Zapatillas",
    "Peluche",
    "Alfombra",
    "Otro",
]

# Estanterías del local (tomadas del Google Form)
UBICACIONES = [f"Estantería {n}" for n in range(1, 8)]

# Tamaño del rollo de etiquetas de la SCH-451B / 4B-2054TG (203 dpi). El diseño se adapta solo.
ETIQUETA_ANCHO_MM = 80
ETIQUETA_ALTO_MM = 50

ZONA = ZoneInfo("America/Argentina/Buenos_Aires")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "lavanderia.db"))
APP_PASSWORD = os.environ.get("APP_PASSWORD")  # si no se define, no pide clave


def _secret_key():
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    path = os.path.join(BASE_DIR, ".secret_key")
    if not os.path.exists(path):
        with open(path, "w") as f:
            f.write(secrets.token_hex(32))
    with open(path) as f:
        return f.read().strip()


app = Flask(__name__)
app.secret_key = _secret_key()

# ---------------------------------------------------------------------------
# Base de datos
# ---------------------------------------------------------------------------
SCHEMA = """
CREATE TABLE IF NOT EXISTS clientes (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre    TEXT NOT NULL,
    apellido  TEXT NOT NULL,
    telefono  TEXT NOT NULL UNIQUE,
    creado    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pedidos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id  INTEGER NOT NULL REFERENCES clientes(id),
    categorias  TEXT NOT NULL,
    monto       REAL NOT NULL,
    ubicacion   TEXT NOT NULL,
    pagado      INTEGER NOT NULL DEFAULT 0,
    entregado   INTEGER NOT NULL DEFAULT 0,
    observaciones TEXT NOT NULL DEFAULT '',
    creado      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_pedidos_cliente ON pedidos(cliente_id);
CREATE INDEX IF NOT EXISTS idx_pedidos_creado ON pedidos(creado);
"""


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.create_function("normalizar", 1, normalizar, deterministic=True)
    return g.db


def normalizar(texto):
    """Minúsculas y sin tildes, para que 'perez' encuentre 'Pérez'."""
    t = unicodedata.normalize("NFD", (texto or "").lower())
    return "".join(ch for ch in t if unicodedata.category(ch) != "Mn")


@app.teardown_appcontext
def cerrar_db(_exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    # Bases creadas antes de agregar columnas nuevas
    columnas = [fila[1] for fila in conn.execute("PRAGMA table_info(pedidos)")]
    for nombre, definicion in (("entregado", "INTEGER NOT NULL DEFAULT 0"),
                               ("observaciones", "TEXT NOT NULL DEFAULT ''")):
        if nombre not in columnas:
            conn.execute(f"ALTER TABLE pedidos ADD COLUMN {nombre} {definicion}")
    conn.commit()
    conn.close()


init_db()

PEDIDO_SQL = """
SELECT p.*, c.nombre, c.apellido, c.telefono
FROM pedidos p JOIN clientes c ON c.id = p.cliente_id
"""

# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------


def ahora():
    return datetime.now(ZONA).strftime("%Y-%m-%d %H:%M:%S")


def limpiar_telefono(tel):
    """Deja el número nacional de 10 dígitos (código de área + número).

    '+54 9 11 2345-6789', '+54 11 2345 6789', '011 2345-6789' y '11 2345 6789'
    quedan todos como '1123456789'.
    """
    d = re.sub(r"\D", "", tel or "")
    if d.startswith("549") and len(d) == 13:
        d = d[3:]
    elif d.startswith("54") and len(d) == 12:
        d = d[2:]
    if d.startswith("0") and len(d) == 11:
        d = d[1:]
    return d


def parsear_monto(texto):
    """Acepta '12500', '12.500', '12500,50', '12.500,50', '$ 12.500'."""
    t = re.sub(r"[^\d,.]", "", texto or "")
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        valor = float(t)
    except ValueError:
        return None
    return valor if valor >= 0 else None


def codigo_pedido(pedido_id):
    return f"{pedido_id:06d}"


@app.template_filter("codigo")
def _f_codigo(pedido_id):
    return codigo_pedido(pedido_id)


@app.template_filter("pesos")
def _f_pesos(valor):
    entero, dec = f"{valor or 0:,.2f}".split(".")
    entero = entero.replace(",", ".")
    return f"$ {entero}" if dec == "00" else f"$ {entero},{dec}"


@app.template_filter("fecha")
def _f_fecha(texto):
    d = datetime.strptime(texto, "%Y-%m-%d %H:%M:%S")
    return d.strftime("%d/%m/%Y %H:%M")


@app.template_filter("fecha_corta")
def _f_fecha_corta(texto):
    return datetime.strptime(texto, "%Y-%m-%d %H:%M:%S").strftime("%d/%m/%y %H:%M")


def svg_codigo_barras(texto):
    buf = io.BytesIO()
    barcode.get("code128", texto, writer=SVGWriter()).write(
        # Barras de 4 puntos de la impresora (0,5 mm) en rollos anchos; 3 puntos en chicos
        buf, {"write_text": False, "module_width": 0.5 if ETIQUETA_ANCHO_MM >= 70 else 0.375,
              "module_height": 12, "quiet_zone": 3})
    svg = buf.getvalue().decode()
    return Markup(svg[svg.index("<svg"):])


@app.context_processor
def _globales():
    return {"NOMBRE_LAVANDERIA": NOMBRE_LAVANDERIA,
            "login_activo": bool(APP_PASSWORD)}

# ---------------------------------------------------------------------------
# Login (solo si APP_PASSWORD está definida)
# ---------------------------------------------------------------------------


@app.before_request
def requerir_login():
    if not APP_PASSWORD or request.endpoint in ("login", "static"):
        return None
    if not session.get("ok"):
        return redirect(url_for("login", next=request.full_path))
    return None


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if secrets.compare_digest(request.form.get("clave", ""), APP_PASSWORD or ""):
            session["ok"] = True
            session.permanent = True
            destino = request.args.get("next") or "/"
            return redirect(destino if destino.startswith("/") else "/")
        flash("Clave incorrecta", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------------------------------------------------------------------
# Páginas
# ---------------------------------------------------------------------------


@app.route("/")
def inicio():
    # Ropa todavía en el local (pagada o no)
    para_retirar = db().execute(
        PEDIDO_SQL + " WHERE p.entregado = 0 ORDER BY p.id DESC").fetchall()
    # Se la llevaron sin pagar
    deben = db().execute(
        PEDIDO_SQL + " WHERE p.entregado = 1 AND p.pagado = 0 ORDER BY p.id DESC").fetchall()
    recientes = db().execute(
        PEDIDO_SQL + " ORDER BY p.id DESC LIMIT 15").fetchall()
    copia = respaldo.leer_estado(DB_PATH)
    if copia:
        copia["dias"] = (datetime.now(ZONA).date()
                         - datetime.strptime(copia["fecha"], "%Y-%m-%d").date()).days
    return render_template("inicio.html", para_retirar=para_retirar, deben=deben,
                           recientes=recientes, copia=copia)


def todos_los_clientes():
    return db().execute("SELECT * FROM clientes ORDER BY nombre, apellido").fetchall()


def cliente_de_lista(texto):
    """Id del cliente elegido en el buscador ("Nombre Apellido (telefono)"), o None."""
    m = re.search(r"\((\d+)\)\s*$", texto or "")
    fila = m and db().execute(
        "SELECT id FROM clientes WHERE telefono = ?", (m.group(1),)).fetchone()
    return fila["id"] if fila else None


def leer_detalle(form, errores):
    """Valida servicios, monto, ubicación y observaciones del formulario."""
    elegidas = form.getlist("categorias")
    categorias = [c for c in CATEGORIAS if c in elegidas]  # siempre en el orden de la lista
    if not categorias:
        errores.append("Elegí al menos un servicio.")
    monto = parsear_monto(form.get("monto"))
    if monto is None:
        errores.append("El monto no es válido.")
    ubicacion = form.get("ubicacion", "")
    if ubicacion not in UBICACIONES:
        errores.append("Elegí una ubicación.")
    return {"categorias": ", ".join(categorias), "monto": monto, "ubicacion": ubicacion,
            "observaciones": form.get("observaciones", "").strip()[:500]}


def monto_para_formulario(valor):
    return f"{valor:.0f}" if valor == int(valor) else f"{valor:.2f}".replace(".", ",")


@app.route("/pedidos/nuevo", methods=["GET", "POST"])
def nuevo_pedido():
    clientes = todos_los_clientes()
    form = request.form

    if request.method == "POST":
        errores = []
        cliente_id = None

        if form.get("tipo_cliente") == "nuevo":
            nombre = form.get("nombre", "").strip()
            apellido = form.get("apellido", "").strip()
            telefono = limpiar_telefono(form.get("telefono"))
            if not (nombre and apellido and telefono):
                errores.append("Para un cliente nuevo completá nombre, apellido y teléfono.")
            else:
                existente = db().execute(
                    "SELECT * FROM clientes WHERE telefono = ?", (telefono,)).fetchone()
                if existente:
                    errores.append(
                        f"El teléfono {telefono} ya pertenece a {existente['nombre']} "
                        f"{existente['apellido']}. Elegilo como cliente existente.")
        else:
            cliente_id = cliente_de_lista(form.get("cliente"))
            if cliente_id is None:
                errores.append("Elegí un cliente de la lista (o marcá 'Cliente nuevo').")

        d = leer_detalle(form, errores)
        if errores:
            for e in errores:
                flash(e, "error")
            return render_template("nuevo.html", clientes=clientes, form=form,
                                   elegidas=form.getlist("categorias"),
                                   categorias=CATEGORIAS, ubicaciones=UBICACIONES)

        conn = db()
        if cliente_id is None:
            cur = conn.execute(
                "INSERT INTO clientes (nombre, apellido, telefono, creado) VALUES (?,?,?,?)",
                (nombre, apellido, telefono, ahora()))
            cliente_id = cur.lastrowid
        cur = conn.execute(
            "INSERT INTO pedidos (cliente_id, categorias, monto, ubicacion, observaciones,"
            " pagado, creado) VALUES (?,?,?,?,?,?,?)",
            (cliente_id, d["categorias"], d["monto"], d["ubicacion"], d["observaciones"],
             1 if form.get("pagado") else 0, ahora()))
        conn.commit()
        return redirect(url_for("etiqueta", pedido_id=cur.lastrowid, imprimir=1))

    return render_template("nuevo.html", clientes=clientes, form={}, elegidas=[],
                           categorias=CATEGORIAS, ubicaciones=UBICACIONES)


def obtener_pedido(pedido_id):
    p = db().execute(PEDIDO_SQL + " WHERE p.id = ?", (pedido_id,)).fetchone()
    if p is None:
        abort(404)
    return p


POR_PAGINA = 50


BUSCAR_POR = {"pedido": "Nº de pedido", "nombre": "Nombre",
              "apellido": "Apellido", "telefono": "Teléfono"}


def filtro_cliente(campo, q):
    """Condición SQL para buscar clientes (alias c) por UN campo."""
    if campo == "telefono":
        return "c.telefono LIKE ?", [f"%{limpiar_telefono(q) or q}%"]
    columna = "c.apellido" if campo == "apellido" else "c.nombre"
    return f"normalizar({columna}) LIKE ?", [f"%{normalizar(q)}%"]


@app.route("/pedidos")
def pedidos():
    q = request.args.get("q", "").strip()
    por = request.args.get("por", "pedido")
    if por not in BUSCAR_POR:
        por = "pedido"
    pagado = request.args.get("pagado", "")        # "", "si", "no"
    entregado = request.args.get("entregado", "")  # "", "si", "no"
    pagina = max(request.args.get("pagina", 1, type=int), 1)

    condiciones, params = [], []
    if q and por == "pedido":
        digitos = re.sub(r"\D", "", q)
        numero = int(digitos) if digitos else 0
        # Escaneo o número exacto: abrir el pedido directamente
        if not (pagado or entregado) and db().execute(
                "SELECT 1 FROM pedidos WHERE id = ?", (numero,)).fetchone():
            return redirect(url_for("pedido", pedido_id=numero))
        condiciones.append("p.id = ?")
        params.append(numero)
    elif q:
        sql, p = filtro_cliente(por, q)
        condiciones.append(sql)
        params += p
    for campo, valor in (("pagado", pagado), ("entregado", entregado)):
        if valor in ("si", "no"):
            condiciones.append(f"p.{campo} = ?")
            params.append(1 if valor == "si" else 0)
    where = (" WHERE " + " AND ".join(condiciones)) if condiciones else ""

    cantidad = db().execute(
        "SELECT COUNT(*) FROM pedidos p JOIN clientes c ON c.id = p.cliente_id" + where,
        params).fetchone()[0]
    filas = db().execute(
        PEDIDO_SQL + where + " ORDER BY p.id DESC LIMIT ? OFFSET ?",
        params + [POR_PAGINA, (pagina - 1) * POR_PAGINA]).fetchall()
    return render_template("pedidos.html", pedidos=filas, q=q, por=por,
                           buscar_por=BUSCAR_POR, pagado=pagado,
                           entregado=entregado, pagina=pagina, cantidad=cantidad,
                           paginas=max((cantidad - 1) // POR_PAGINA + 1, 1))


@app.route("/pedidos/<int:pedido_id>")
def pedido(pedido_id):
    p = obtener_pedido(pedido_id)
    otros = db().execute(
        "SELECT * FROM pedidos WHERE cliente_id = ? AND id != ? ORDER BY id DESC",
        (p["cliente_id"], pedido_id)).fetchall()
    return render_template("pedido.html", p=p, otros=otros, ubicaciones=UBICACIONES)


@app.route("/pedidos/<int:pedido_id>/editar", methods=["GET", "POST"])
def editar_pedido(pedido_id):
    p = obtener_pedido(pedido_id)
    if request.method == "POST":
        form = request.form
        errores = []
        cliente_id = cliente_de_lista(form.get("cliente"))
        if cliente_id is None:
            errores.append("Elegí un cliente de la lista.")
        d = leer_detalle(form, errores)
        if not errores:
            db().execute(
                "UPDATE pedidos SET cliente_id=?, categorias=?, monto=?, ubicacion=?,"
                " observaciones=? WHERE id=?",
                (cliente_id, d["categorias"], d["monto"], d["ubicacion"],
                 d["observaciones"], pedido_id))
            db().commit()
            flash(f"Pedido {codigo_pedido(pedido_id)} actualizado", "ok")
            return redirect(url_for("pedido", pedido_id=pedido_id))
        for e in errores:
            flash(e, "error")
        elegidas = form.getlist("categorias")
    else:
        form = {"cliente": f"{p['nombre']} {p['apellido']} ({p['telefono']})",
                "monto": monto_para_formulario(p["monto"]),
                "ubicacion": p["ubicacion"], "observaciones": p["observaciones"]}
        elegidas = p["categorias"].split(", ")
    return render_template("editar_pedido.html", p=p, form=form, elegidas=elegidas,
                           clientes=todos_los_clientes(),
                           categorias=CATEGORIAS, ubicaciones=UBICACIONES)


@app.route("/pedidos/<int:pedido_id>/borrar", methods=["POST"])
def borrar_pedido(pedido_id):
    p = obtener_pedido(pedido_id)
    db().execute("DELETE FROM pedidos WHERE id = ?", (pedido_id,))
    db().commit()
    flash(f"Pedido {codigo_pedido(pedido_id)} de {p['nombre']} {p['apellido']} borrado", "ok")
    return redirect(url_for("cliente", cliente_id=p["cliente_id"]))


@app.route("/pedidos/<int:pedido_id>/entregar-y-cobrar", methods=["POST"])
def entregar_y_cobrar(pedido_id):
    obtener_pedido(pedido_id)
    db().execute("UPDATE pedidos SET pagado = 1, entregado = 1 WHERE id = ?", (pedido_id,))
    db().commit()
    flash(f"Pedido {codigo_pedido(pedido_id)}: ENTREGADO y PAGADO", "ok")
    volver = request.form.get("volver", "")
    return redirect(volver if volver.startswith("/") else url_for("pedido", pedido_id=pedido_id))


ESTADOS = {"pagado": ("PAGADO", "NO pagado"), "entregado": ("ENTREGADO", "NO entregado")}


@app.route("/pedidos/<int:pedido_id>/<campo>", methods=["POST"])
def cambiar_estado(pedido_id, campo):
    """Marca pagado / entregado (sí o no)."""
    if campo not in ESTADOS:
        abort(404)
    obtener_pedido(pedido_id)
    valor = 1 if request.form.get("valor") == "1" else 0
    db().execute(f"UPDATE pedidos SET {campo} = ? WHERE id = ?", (valor, pedido_id))
    db().commit()
    flash(f"Pedido {codigo_pedido(pedido_id)}: {ESTADOS[campo][0 if valor else 1]}", "ok")
    volver = request.form.get("volver", "")
    return redirect(volver if volver.startswith("/") else url_for("pedido", pedido_id=pedido_id))


@app.route("/pedidos/<int:pedido_id>/ubicacion", methods=["POST"])
def cambiar_ubicacion(pedido_id):
    obtener_pedido(pedido_id)
    ubicacion = request.form.get("ubicacion")
    if ubicacion in UBICACIONES:
        db().execute("UPDATE pedidos SET ubicacion = ? WHERE id = ?", (ubicacion, pedido_id))
        db().commit()
        flash(f"Ubicación cambiada a {ubicacion}", "ok")
    return redirect(url_for("pedido", pedido_id=pedido_id))


@app.route("/pedidos/<int:pedido_id>/etiqueta")
def etiqueta(pedido_id):
    p = obtener_pedido(pedido_id)
    return render_template("etiqueta.html", p=p,
                           barras=svg_codigo_barras(codigo_pedido(pedido_id)),
                           ancho=ETIQUETA_ANCHO_MM, alto=ETIQUETA_ALTO_MM,
                           imprimir=request.args.get("imprimir") == "1")


@app.route("/escanear")
def escanear():  # dirección vieja: el escaneo ahora se hace en Pedidos
    return redirect(url_for("pedidos", q=request.args.get("codigo", ""), por="pedido"))


@app.route("/clientes")
def clientes():
    q = request.args.get("q", "").strip()
    por = request.args.get("por", "nombre")
    if por not in ("nombre", "apellido", "telefono"):
        por = "nombre"
    where, params = "", []
    if q:
        sql, params = filtro_cliente(por, q)
        where = " WHERE " + sql
    filas = db().execute(
        """SELECT c.*, COUNT(p.id) AS cant, MAX(p.creado) AS ultimo,
                  COALESCE(SUM(CASE WHEN p.pagado = 0 THEN p.monto END), 0) AS deuda,
                  COALESCE(SUM(CASE WHEN p.entregado = 0 THEN 1 END), 0) AS sin_entregar
           FROM clientes c LEFT JOIN pedidos p ON p.cliente_id = c.id""" + where +
        " GROUP BY c.id ORDER BY c.nombre, c.apellido", params).fetchall()
    # Buscando por nombre: si hay un solo cliente, ir directo a su pedido más reciente
    if q and len(filas) == 1:
        return redirect(url_for("cliente", cliente_id=filas[0]["id"]))
    return render_template("clientes.html", q=q, por=por, clientes=filas,
                           buscar_por={k: v for k, v in BUSCAR_POR.items() if k != "pedido"})


@app.route("/clientes/<int:cliente_id>")
def cliente(cliente_id):
    c = db().execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,)).fetchone()
    if c is None:
        abort(404)
    pedidos = db().execute(
        "SELECT * FROM pedidos WHERE cliente_id = ? ORDER BY id DESC", (cliente_id,)).fetchall()
    deuda = sum(p["monto"] for p in pedidos if not p["pagado"])
    return render_template("cliente.html", c=c, pedidos=pedidos, deuda=deuda)


@app.route("/clientes/<int:cliente_id>/editar", methods=["GET", "POST"])
def editar_cliente(cliente_id):
    c = db().execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,)).fetchone()
    if c is None:
        abort(404)
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        telefono = limpiar_telefono(request.form.get("telefono"))
        if not (nombre and apellido and telefono):
            flash("Completá nombre, apellido y teléfono.", "error")
        else:
            try:
                db().execute(
                    "UPDATE clientes SET nombre=?, apellido=?, telefono=? WHERE id=?",
                    (nombre, apellido, telefono, cliente_id))
                db().commit()
                flash("Cliente actualizado", "ok")
                return redirect(url_for("cliente", cliente_id=cliente_id))
            except sqlite3.IntegrityError:
                flash(f"El teléfono {telefono} ya pertenece a otro cliente.", "error")
    return render_template("editar_cliente.html", c=c)


@app.route("/ingresos")
def ingresos():
    """Ingresos brutos de un rango de meses (desde/hasta en formato AAAA-MM)."""
    hoy = datetime.now(ZONA)
    este_mes = hoy.strftime("%Y-%m")
    desde = request.args.get("desde") or request.args.get("mes") or este_mes
    hasta = request.args.get("hasta") or request.args.get("mes") or desde
    if not (re.fullmatch(r"\d{4}-\d{2}", desde) and re.fullmatch(r"\d{4}-\d{2}", hasta)):
        abort(400)
    if desde > hasta:
        desde, hasta = hasta, desde

    rango = " WHERE substr(p.creado, 1, 7) BETWEEN ? AND ?"
    pedidos = db().execute(PEDIDO_SQL + rango + " ORDER BY p.id DESC", (desde, hasta)).fetchall()
    total = sum(p["monto"] for p in pedidos)
    cobrado = sum(p["monto"] for p in pedidos if p["pagado"])
    por_mes = db().execute(
        """SELECT substr(p.creado, 1, 7) AS mes, COUNT(*) AS cant, SUM(p.monto) AS total,
                  SUM(CASE WHEN p.pagado = 1 THEN p.monto ELSE 0 END) AS cobrado
           FROM pedidos p""" + rango + " GROUP BY mes ORDER BY mes DESC", (desde, hasta)).fetchall()

    def mes_menos(n):  # mes actual menos n meses, como AAAA-MM
        a, m = divmod(hoy.year * 12 + hoy.month - 1 - n, 12)
        return f"{a}-{m + 1:02d}"

    atajos = [("Este mes", este_mes, este_mes),
              ("Mes pasado", mes_menos(1), mes_menos(1)),
              ("Últimos 3 meses", mes_menos(2), este_mes),
              ("Últimos 6 meses", mes_menos(5), este_mes),
              ("Este año", f"{hoy.year}-01", este_mes)]
    return render_template("ingresos.html", desde=desde, hasta=hasta, pedidos=pedidos,
                           total=total, cobrado=cobrado, pendiente=total - cobrado,
                           por_mes=por_mes, atajos=atajos)


if __name__ == "__main__":
    # host 0.0.0.0 permite entrar también desde el celular en la misma red WiFi
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("DEBUG") == "1")
