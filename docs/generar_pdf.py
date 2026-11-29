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
h2 { color: #0071bc; font-size: 18pt; border-bottom: 3px solid #70bfea; padding-bottom: 4px;
     margin: 0 0 12px; break-before: page; break-after: avoid; }
h3 { color: #0071bc; font-size: 13pt; margin: 18px 0 6px; break-after: avoid; }
/* Página separadora de cada parte */
.separador { height: 250mm; display: flex; flex-direction: column; justify-content: center;
             align-items: center; text-align: center; break-before: page; break-after: page; }
.separador span { font-size: 14pt; color: #64707d; letter-spacing: 3px; text-transform: uppercase; }
.separador h1 { font-size: 34pt; color: #0071bc; margin: 4mm 0; padding: 0 12mm 4mm;
                border-bottom: 4px solid #70bfea; }
.separador p { font-size: 13pt; color: #4a5560; }
.separador + h2 { break-before: auto; }
/* En la parte técnica las secciones son cortas: van seguidas */
.tecnico h2 { break-before: auto; margin-top: 30px; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 14px; font-size: 10pt; break-inside: avoid; }
th, td { border: 1px solid #c9d2da; padding: 5px 8px; text-align: left; vertical-align: top; }
th { background: #e8f5fc; }
pre { background: #1d2329; color: #f2f4f6; padding: 8px 12px; border-radius: 6px; font-size: 9.5pt;
      white-space: pre-wrap; word-break: break-all; break-inside: avoid; }
pre code { background: none; color: inherit; padding: 0; font-size: inherit; }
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
.indice { font-size: 11.5pt; line-height: 1.75; margin-top: 2px; }
.indice-parte { font-weight: 700; color: #0071bc; margin: 12px 0 0; }
"""

PIE = ('<div style="font-size:8px; width:100%; padding:0 15mm; color:#64707d; '
       'font-family:sans-serif; display:flex; justify-content:space-between;">'
       '<span>La Celeste Lavandería · Manual</span>'
       '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>')


def main():
    md = open(os.path.join(DOCS, "MANUAL.md"), encoding="utf-8").read()
    # En papel no sirve un enlace a un archivo técnico
    md = re.sub(r"\[README\]\([^)]*\)", "archivo README del sistema", md)
    cuerpo = markdown.markdown(
        md, extensions=["toc", "sane_lists", "tables", "fenced_code"],  # sane_lists: respeta "11."
        extension_configs={"toc": {"slugify": slug}})
    cuerpo = re.sub(r"<h1[^>]*>.*?</h1>", "", cuerpo, count=1)  # el título va en la portada
    cuerpo = cuerpo.replace("<p><strong>Contenido</strong></p>", "<h3>Contenido</h3>", 1)
    cuerpo = re.sub(r"<p><strong>(Parte \d · [^<]+)</strong></p>\s*<ol",
                    r'<p class="indice-parte">\1</p>\n<ol class="indice"', cuerpo)
    subtitulos = {"1": "Para quien atiende el mostrador", "2": "Instalación, actualizaciones y copias de seguridad"}

    def separador(m):  # grupos: 1 = id del ancla, 2 = número de parte, 3 = nombre
        ident, n, nombre = m.group(1), m.group(2), m.group(3)
        seccion = '<section class="tecnico">' if n == "2" else ""
        return (f'<div class="separador" id="{ident}"><span>Parte {n}</span><h1>{nombre}</h1>'
                f'<p>{subtitulos[n]}</p></div>{seccion}')
    cuerpo = re.sub(r'<h1 id="([^"]+)">Parte (\d) · ([^<]+)</h1>', separador, cuerpo)
    if '<section class="tecnico">' in cuerpo:
        cuerpo += "</section>"
    hoy = date.today()
    portada = f"""
      <div class="portada">
        <img src="../static/marca/logo-completo.jpg" alt="">
        <h1>Manual del sistema</h1>
        <p class="sub">Uso diario y manual técnico</p>
        <p class="fecha">{MESES[hoy.month - 1].capitalize()} {hoy.year}</p>
      </div>"""
    html = (f'<!doctype html><html lang="es"><head><meta charset="utf-8">'
            f'<title>Manual – La Celeste Lavandería</title><style>{CSS}</style></head>'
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
