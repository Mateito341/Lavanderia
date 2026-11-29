"""Genera las capturas anotadas del manual (docs/img/*.png).

Usa una base temporal con datos ficticios (NO toca lavanderia.db), levanta la app
en el puerto 5077 y maneja Chrome por DevTools para sacar las fotos. Las marcas
(recuadros rojos y círculos numerados, estilo Flameshot) se dibujan con Pillow.

Requisitos (solo para regenerar las capturas, no para usar la app):
    .venv/bin/pip install websocket-client pillow
    google-chrome instalado

    .venv/bin/python docs/capturas.py
"""
import base64
import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
from datetime import date
from urllib.request import urlopen

import websocket
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "docs", "img")
PY = sys.executable
PUERTO_APP, PUERTO_CDP = 5077, 9333
B = f"http://127.0.0.1:{PUERTO_APP}"
ANCHO = 1366
ROJO = (226, 35, 26)
FUENTE = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)

AYUDANTES = """
window.__el = (sel, txt) => {
  const els = [...document.querySelectorAll(sel)];
  return txt ? els.find(e => e.textContent.replace(/\\s+/g, ' ').includes(txt)) : els[0];
};
window.__rect = (sel, txt) => {
  const e = __el(sel, txt); if (!e) return null;
  const r = e.getBoundingClientRect();
  return [r.left + scrollX, r.top + scrollY, r.width, r.height];
};
"""


class Chrome:
    def __init__(self):
        self.perfil = tempfile.mkdtemp()
        self.proc = subprocess.Popen(
            ["google-chrome", "--headless=new", f"--remote-debugging-port={PUERTO_CDP}",
             "--remote-allow-origins=*", f"--user-data-dir={self.perfil}", "--hide-scrollbars",
             "--disable-gpu", "--no-first-run", "--lang=es-AR", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                pestañas = json.load(urlopen(f"http://127.0.0.1:{PUERTO_CDP}/json"))
                break
            except OSError:
                time.sleep(0.1)
        pagina = next(p for p in pestañas if p["type"] == "page")
        self.ws = websocket.create_connection(pagina["webSocketDebuggerUrl"])
        self.n = 0
        self.send("Emulation.setLocaleOverride", locale="es-AR")  # meses en castellano

    def send(self, metodo, **params):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": metodo, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self.n:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})

    def js(self, expr):
        r = self.send("Runtime.evaluate", expression=expr, returnByValue=True)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"])
        return r["result"].get("value")

    def tamaño(self, alto):
        self.send("Emulation.setDeviceMetricsOverride", width=ANCHO, height=alto,
                  deviceScaleFactor=1, mobile=False)

    def esperar_carga(self):
        for _ in range(100):
            time.sleep(0.1)
            if self.js("typeof window.__vieja === 'undefined' && document.readyState === 'complete'"):
                break
        self.js(AYUDANTES)
        time.sleep(0.3)

    def ir(self, url, alto=1400):
        self.tamaño(alto)
        self.js("window.__vieja = 1")
        self.send("Page.navigate", url=url)
        self.esperar_carga()

    def enviar(self, js_que_envia):
        """Ejecuta JS que envía un formulario y espera la página nueva."""
        self.js("window.__vieja = 1")
        self.js(js_que_envia)
        self.esperar_carga()

    def rect(self, sel, txt=None):
        r = self.js(f"__rect({json.dumps(sel)}, {json.dumps(txt)})")
        if r is None:
            raise RuntimeError(f"No encontré {sel!r} {txt!r}")
        return r

    def foto(self):
        datos = self.send("Page.captureScreenshot", format="png")["data"]
        return Image.open(io.BytesIO(base64.b64decode(datos))).convert("RGB")

    def cerrar(self):
        self.ws.close()
        self.proc.terminate()


def anotar(img, marcas):
    """Recuadro rojo + círculo numerado (como el contador de Flameshot)."""
    d = ImageDraw.Draw(img)
    for numero, (x, y, w, h) in marcas:
        p = 5
        d.rounded_rectangle([x - p, y - p, x + w + p, y + h + p], radius=7, outline=ROJO, width=3)
        if numero:
            r = 14
            cx, cy = max(x - p, r + 3), max(y - p, r + 3)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ROJO, outline="white", width=2)
            d.text((cx, cy), str(numero), fill="white", font=FUENTE, anchor="mm")
    return img


def sacar(ch, nombre, marcas, alto_min=300):
    """marcas: lista de (numero, selector, texto). Recorta debajo de la última marca."""
    rects = [(n, ch.rect(sel, txt)) for n, sel, txt in marcas]
    img = anotar(ch.foto(), rects)
    abajo = max(y + h for _, (x, y, w, h) in rects) + 70
    img = img.crop((0, 0, ANCHO, min(max(int(abajo), alto_min), img.height)))
    img.save(os.path.join(SALIDA, nombre + ".png"), optimize=True)
    print("  ", nombre)


def icono_escritorio():
    """Cómo se ve el acceso directo en el escritorio, marcado como las capturas."""
    fondo = Image.new("RGB", (360, 200), (40, 72, 110))
    ico = Image.open(os.path.join(RAIZ, "static", "marca", "logo.ico")).convert("RGBA")
    ico = ico.resize((96, 96), Image.LANCZOS)
    fondo.paste(ico, (132, 34), ico)
    d = ImageDraw.Draw(fondo)
    fuente = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    d.text((181, 152), "La Celeste", fill="white", font=fuente, anchor="mm",
           stroke_width=2, stroke_fill=(0, 0, 0))
    anotar(fondo, [(None, (118, 26, 126, 142))])
    fondo.save(os.path.join(SALIDA, "00-icono.png"), optimize=True)
    print("   00-icono")


def mes_menos(n):
    hoy = date.today()
    a, m = divmod(hoy.year * 12 + hoy.month - 1 - n, 12)
    return f"{a}-{m + 1:02d}"


def main():
    os.makedirs(SALIDA, exist_ok=True)
    icono_escritorio()
    db = os.path.join(tempfile.mkdtemp(), "demo.db")
    entorno = dict(os.environ, DB_PATH=db, PORT=str(PUERTO_APP))
    entorno.pop("APP_PASSWORD", None)
    subprocess.run([PY, "datos_prueba.py"], cwd=RAIZ, env=entorno, check=True)

    con = sqlite3.connect(db)
    pid, cid = con.execute("SELECT id, cliente_id FROM pedidos WHERE pagado=0 AND entregado=0"
                           " ORDER BY id DESC LIMIT 1").fetchone()
    con.execute("UPDATE pedidos SET observaciones='Mancha en la manga izquierda' WHERE id=?", (pid,))
    con.commit()
    nombre, apellido, tel = con.execute(
        "SELECT nombre, apellido, telefono FROM clientes WHERE id=?", (cid,)).fetchone()
    con.close()

    app = subprocess.Popen([PY, "app.py"], cwd=RAIZ, env=entorno,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ch = Chrome()
    try:
        for _ in range(50):
            try:
                urlopen(B + "/")
                break
            except OSError:
                time.sleep(0.2)

        # Inicio
        ch.ir(B + "/")
        sacar(ch, "01-inicio", [
            (1, ".barra nav a", "Inicio"), (2, ".barra nav a", "Nuevo pedido"),
            (3, ".barra nav a", "Pedidos"), (4, ".barra nav a", "Clientes"),
            (5, ".barra nav a", "Ingresos"), (6, "h2", "Para retirar"), (7, "h2", "Deben")])

        # Nuevo pedido: cliente existente
        ch.ir(B + "/pedidos/nuevo")
        ch.js(f"""
          document.querySelector('[name=cliente]').value = {json.dumps(f'{nombre} {apellido} ({tel})')};
          for (const v of ['Lavado Standart', 'Zapatillas'])
            document.querySelector(`[name=categorias][value="${{v}}"]`).checked = true;
          document.querySelector('[name=monto]').value = '19000';
          document.querySelector('[name=ubicacion]').value = 'Estantería 3';""")
        sacar(ch, "02-nuevo-existente", [
            (1, ".opciones-tipo label", "Cliente existente"), (2, "#bloque-existente label", None),
            (3, "fieldset", "Servicios"), (4, ".fila-2 label", "Monto"),
            (5, ".fila-2 label", "Ubicación"), (6, "label", "Observaciones"),
            (7, "label.check", "Ya está pagado"), (8, "button", "Guardar e imprimir")])

        # Nuevo pedido: cliente nuevo
        ch.js("""
          document.querySelector('[name=tipo_cliente][value=nuevo]').click();
          document.querySelector('[name=nombre]').value = 'Lucía';
          document.querySelector('[name=apellido]').value = 'Benítez';
          document.querySelector('[name=telefono]').value = '3415551234';""")
        sacar(ch, "03-nuevo-cliente-nuevo", [
            (1, ".opciones-tipo label", "Cliente nuevo"), (2, "#bloque-nuevo", None)])

        # Teléfono repetido
        ch.js(f"""
          document.querySelector('[name=telefono]').value = '{tel}';
          document.querySelector('[name=categorias][value="Peluche"]').checked = true;""")
        ch.enviar("document.querySelector('form.formulario').submit()")
        sacar(ch, "04-telefono-repetido", [(1, ".aviso.error", None)])

        # Etiqueta
        ch.ir(f"{B}/pedidos/{pid}/etiqueta")
        sacar(ch, "05-etiqueta", [
            (1, ".etiqueta", None), (2, ".botones-etiqueta button", "Imprimir"),
            (3, ".botones-etiqueta a", "Ver pedido"), (4, ".botones-etiqueta a", "Otro pedido")])

        # Pedidos
        ch.ir(B + "/pedidos")
        sacar(ch, "06-pedidos", [
            (1, ".filtros label", "Buscar por"), (2, "#buscar-q", None),
            (3, ".filtros label", "Pago"), (4, ".filtros label", "Entrega"),
            (5, ".tabla-pedidos tbody tr", None), (6, ".tabla-pedidos tbody tr a.boton", None)],
            alto_min=560)

        # Detalle del pedido
        ch.ir(f"{B}/pedidos/{pid}")
        sacar(ch, "07-pedido", [
            (1, ".detalle-cabecera .chips", None), (2, "dd.observaciones", None),
            (3, "form.en-linea", None), (4, ".acciones button", "Entregar y cobrar"),
            (5, ".acciones button", "Solo cobrar"), (6, ".acciones button", "Solo entregar"),
            (7, ".acciones a", "Reimprimir"), (8, ".acciones a", "Editar")])

        # Editar / borrar
        ch.ir(f"{B}/pedidos/{pid}/editar")
        sacar(ch, "08-editar", [
            (1, "input[name=cliente]", None), (2, "button", "Guardar cambios"),
            (3, ".zona-borrar button", None)])

        # Clientes
        ch.ir(B + "/clientes")
        sacar(ch, "09-clientes", [
            (1, ".filtros label", "Buscar por"), (2, "#buscar-q", None),
            (3, "th", "Debe"), (4, "th", "Sin entregar")], alto_min=620)

        # Página de un cliente
        ch.ir(f"{B}/clientes/{cid}")
        sacar(ch, "10-cliente", [
            (1, "p .chip.no", None), (2, "a.boton", "Editar datos"),
            (3, ".tarjeta.detalle", None), (4, "h2", "Pedidos anteriores")], alto_min=760)

        # Ingresos
        ch.ir(f"{B}/ingresos?desde={mes_menos(3)}&hasta={mes_menos(0)}")
        sacar(ch, "11-ingresos", [
            (1, ".filtros label", "Desde"), (2, ".filtros label", "Hasta"),
            (3, ".atajos", None), (4, ".kpis", None), (5, "h2", "Por mes")], alto_min=900)
    finally:
        ch.cerrar()
        app.terminate()


if __name__ == "__main__":
    main()
