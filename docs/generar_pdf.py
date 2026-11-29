"""Genera docs/Manual-La-Celeste.pdf a partir de docs/MANUAL.md.

Convierte el Markdown a una página HTML con estilo (portada, colores de la marca,
una sección por página) y la imprime a PDF con Chrome, con número de página.

Requisitos (solo para regenerar el PDF):
    .venv/bin/pip install markdown websocket-client pillow
    google-chrome instalado

    .venv/bin/python docs/generar_pdf.py
"""
import base64
import os
import re
import sys
from datetime import date

import markdown

DOCS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DOCS)
from capturas import Chrome  # noqa: E402

SALIDA = os.path.join(DOCS, "Manual-La-Celeste.pdf")
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def slug(texto, _sep="-"):
    """Mismo formato de anclas que GitHub, para que funcione el índice del Markdown."""
    return "-".join(re.sub(r"[^\w\s-]", "", texto.lower()).split())


CSS = """
* { box-sizing: border-box; }
body { font-family: "Noto Sans", "DejaVu Sans", sans-serif; font-size: 11pt; line-height: 1.5;
       color: #1d2329; margin: 0; }
.portada { height: 255mm; display: flex; flex-direction: column; align-items: center;
           justify-content: center; text-align: center; break-after: page; }
.portada img { width: 95mm; border-radius: 14px; }
.portada h1 { font-size: 30pt; color: #0071bc; margin: 18mm 0 2mm; }
.portada .sub { font-size: 14pt; color: #4a5560; margin: 0; }
.portada .fecha { margin-top: 10mm; color: #64707d; }
h1 { display: none; }  /* el título va en la portada */
h2 { color: #0071bc; font-size: 18pt; border-bottom: 3px solid #70bfea; padding-bottom: 4px;
     margin: 0 0 12px; break-before: page; break-after: avoid; }
h3 { color: #0071bc; font-size: 13pt; margin: 18px 0 6px; break-after: avoid; }
h2:first-of-type { break-before: auto; margin-top: 28px; }  /* "Abrir el sistema" va con el índice */
p, li { orphans: 3; widows: 3; }
img { width: 100%; border: 1px solid #c9d2da; border-radius: 6px; margin: 4px 0 10px; }
p:has(> img) { break-inside: avoid; margin: 0; }
img[src$="00-icono.png"] { width: 60mm; display: block; margin: 6px auto 12px; }
li { margin: 3px 0; }
blockquote { margin: 10px 0; padding: 8px 14px; background: #e8f5fc; border-left: 4px solid #0071bc;
             border-radius: 6px; break-inside: avoid; }
blockquote p { margin: 4px 0; }
code { background: #eef1f4; padding: 1px 5px; border-radius: 4px; font-size: 10pt; }
hr { display: none; }
a { color: #0071bc; text-decoration: none; }
/* Índice: la primera lista numerada después de "Contenido" */
.indice { font-size: 12pt; line-height: 1.9; }
"""

PIE = ('<div style="font-size:8px; width:100%; padding:0 15mm; color:#64707d; '
       'font-family:sans-serif; display:flex; justify-content:space-between;">'
       '<span>La Celeste Lavandería · Manual de uso</span>'
       '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>')


def main():
    md = open(os.path.join(DOCS, "MANUAL.md"), encoding="utf-8").read()
    # En papel no sirve un enlace a un archivo técnico
    md = re.sub(r"\[README\]\([^)]*\)", "archivo README del sistema", md)
    cuerpo = markdown.markdown(md, extensions=["toc", "sane_lists"],  # respeta "6." al empezar
                               extension_configs={"toc": {"slugify": slug}})
    cuerpo = cuerpo.replace("<p><strong>Contenido</strong></p>\n<ol>",
                            '<h3>Contenido</h3>\n<ol class="indice">', 1)
    hoy = date.today()
    portada = f"""
      <div class="portada">
        <img src="../static/marca/logo-completo.jpg" alt="">
        <h1 style="display:block">Manual de uso</h1>
        <p class="sub">Sistema de pedidos de la lavandería</p>
        <p class="fecha">{MESES[hoy.month - 1].capitalize()} {hoy.year}</p>
      </div>"""
    html = (f'<!doctype html><html lang="es"><head><meta charset="utf-8">'
            f'<title>Manual de uso – La Celeste Lavandería</title><style>{CSS}</style></head>'
            f'<body>{portada}{cuerpo}</body></html>')

    temporal = os.path.join(DOCS, "_manual_temporal.html")  # junto a img/ para las rutas
    with open(temporal, "w", encoding="utf-8") as f:
        f.write(html)
    ch = Chrome()
    try:
        ch.ir("file://" + temporal)
        pdf = ch.send("Page.printToPDF", paperWidth=8.27, paperHeight=11.69,  # A4
                      marginTop=0.6, marginBottom=0.6, marginLeft=0.6, marginRight=0.6,
                      printBackground=True, displayHeaderFooter=True,
                      headerTemplate="<div></div>", footerTemplate=PIE)["data"]
    finally:
        ch.cerrar()
        os.remove(temporal)
    with open(SALIDA, "wb") as f:
        f.write(base64.b64decode(pdf))
    print("Generado:", SALIDA)


if __name__ == "__main__":
    main()
