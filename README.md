# Sistema de pedidos – La Celeste Lavandería

Aplicación web mínima (Flask + SQLite) para registrar clientes y pedidos, imprimir etiquetas con código de barras, escanearlas y llevar el control de lo cobrado y entregado.

📖 **[Manual de uso con capturas](docs/MANUAL.md)**: para quien atiende el mostrador.

## Funciones

| Sección | Qué hace |
|---|---|
| **Inicio** | Lista "Para retirar" (no entregados), lista "Deben" (entregados sin pagar, con el total adeudado) y los últimos pedidos. |
| **Nuevo pedido** | Cliente existente (buscador por nombre que muestra el teléfono) o cliente nuevo. Servicios (varios), monto, ubicación y observaciones. Al guardar abre la etiqueta y lanza la impresión. |
| **Etiqueta** | Nº de pedido (único, ej. `000123`), código de barras Code128, cliente, servicios, observaciones, ubicación y monto. |
| **Pedidos** | Todos los pedidos. Búsqueda por **un** campo (Nº de pedido, nombre, apellido o teléfono) y filtros de pago y entrega. Escanear la etiqueta abre el pedido. |
| **Detalle del pedido** | "Entregar y cobrar" en un clic, o solo cobrar / solo entregar. Cambiar ubicación, reimprimir la etiqueta, editar o borrar. |
| **Clientes** | Todos los clientes con lo que deben y los pedidos sin entregar. Página del cliente con el pedido más reciente y el historial. |
| **Ingresos** | Facturado, cobrado y pendiente para un rango de meses, con detalle por mes. |

El teléfono es único y se normaliza: `+54 9 11 2345-6789`, `011 2345-6789` y `11 2345 6789` se guardan como `1123456789`.

## Configurar

En `app.py`, al principio del archivo:

- `CATEGORIAS`: los servicios (tomados del Google Form original).
- `UBICACIONES`: las estanterías del local (Estantería 1 a 7).
- `NOMBRE_LAVANDERIA`
- `ETIQUETA_ANCHO_MM` / `ETIQUETA_ALTO_MM`: el tamaño del rollo de etiquetas (por defecto 60 × 40 mm).

## Ejecutar en una PC

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows   (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
python app.py
```

Abrir http://localhost:5000. La base de datos queda en `lavanderia.db`, y se crea sola la primera vez.

Variables de entorno opcionales:

- `APP_PASSWORD`: si se define, la app pide esa clave para entrar. **Es obligatoria si la app está en internet.**
- `SECRET_KEY`: si no se define, se genera una sola vez y se guarda en `.secret_key`.
- `DB_PATH`: dónde guardar la base de datos.

## Hardware

**Impresora 3nStar RPT004 (etiquetas térmicas):**

1. Instalar el driver de Windows desde la web de 3nStar.
2. En *Preferencias de impresión* del driver, configurar el tamaño de papel igual al rollo (ej. 60 × 40 mm) y márgenes en 0.
3. La primera vez que imprimas desde el navegador, elegí la RPT004, márgenes **Ninguno**, escala **100 %** y desactivá "encabezados y pies de página". Chrome recuerda estos ajustes.
4. Si el rollo es de otro tamaño, cambiá `ETIQUETA_ANCHO_MM` / `ETIQUETA_ALTO_MM`.

(Opcional) Para imprimir sin el cuadro de diálogo, abrí Chrome con `--kiosk-printing` y dejá la RPT004 como impresora predeterminada.

**Pistola Gadmic CODBAR04:** funciona como un teclado USB. No hace falta instalar nada: "escribe" el número y aprieta Enter. Viene configurada para enviar Enter al final y leer Code128 (es la configuración de fábrica más común). Si no envía Enter, se configura escaneando el código "Add CR/Enter suffix" del manual.

## Deploy (opciones gratuitas)

Lo va a usar una sola persona a la vez, así que SQLite alcanza y no hace falta una base de datos aparte. La impresora y la pistola se conectan **a la PC donde está abierto el navegador**, no al servidor. Por eso cualquiera de las dos opciones funciona con el hardware.

### Opción A – Recomendada: en la PC del local (gratis, sin depender de internet)

- Instalar Python desde python.org, marcando **"Add python.exe to PATH"**.
- Copiar la carpeta del proyecto a la PC (por ejemplo `C:\Lavanderia`) y hacer doble clic en **`iniciar.bat`**. La primera vez instala lo necesario. Cada vez que arranca guarda una copia de la base en `backups\` (conserva las últimas 30) y abre el navegador.
- Para que arranque sola al prender la PC: `Win+R` → `shell:startup` → crear ahí un acceso directo a `iniciar.bat`.
- Se usa desde http://localhost:5000. Desde un celular en la misma WiFi también se puede entrar, con `http://IP-de-la-PC:5000`.
- **Ventajas:** costo cero, funciona aunque se caiga internet y es la opción más rápida.
- **Cuidado:** si la PC se rompe, se pierden los datos. Hay que hacer backups. Por ejemplo, poner la carpeta dentro de Google Drive para escritorio o copiar `lavanderia.db` a un pendrive o a Drive una vez por día. Es un único archivo.

### Opción B – En internet gratis: PythonAnywhere (plan *Beginner*)

Sirve si querés entrar desde cualquier lugar (por ejemplo, ver los ingresos desde casa).

1. Crear una cuenta gratis en pythonanywhere.com.
2. Subir la carpeta (sin `.venv` ni `.db`) desde la pestaña *Files* o con `git clone`.
3. En una consola Bash: `pip install --user -r requirements.txt`.
4. En la pestaña *Web*: *Add a new web app* → *Manual configuration* → la versión de Python correspondiente. En el archivo WSGI:
   ```python
   import os, sys
   sys.path.insert(0, "/home/TU_USUARIO/Lavanderia")
   os.environ["APP_PASSWORD"] = "una-clave-larga"
   from app import app as application
   ```
5. *Reload*. Queda en `https://TU_USUARIO.pythonanywhere.com`, con HTTPS incluido.

**Límites del plan gratis:**

- Hay que entrar a la web de PythonAnywhere y apretar "Run until 3 months from today" una vez cada 3 meses, o la app se desactiva.
- La URL es la de ellos.
- Sin internet en el local, no se puede trabajar.

Los datos (SQLite) se guardan de forma permanente. Igual conviene descargar `lavanderia.db` de vez en cuando como backup.

> Otras plataformas gratis (Render, Railway, Fly.io) no son buena idea para este caso: en el plan gratis borran el disco o "duermen" la app, y SQLite necesita un disco persistente.

## Para desarrollo

- **Pruebas:** `.venv/bin/python tests/prueba_app.py`. Usan una base temporal y no tocan `lavanderia.db`.
- **Datos de prueba:** `.venv/bin/python datos_prueba.py` los carga y `--borrar` los quita. Son los clientes con teléfono `11555…`.
- **Capturas del manual:** `.venv/bin/python docs/capturas.py` regenera `docs/img/` con datos ficticios. Requiere `pip install websocket-client pillow` y Google Chrome.
