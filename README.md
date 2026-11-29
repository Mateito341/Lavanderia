# Sistema de pedidos – Lavandería

Aplicación web mínima (Flask + SQLite) para registrar clientes y pedidos, imprimir etiquetas con código de barras, escanearlas y llevar el control de lo cobrado.

## Funciones

| Sección | Qué hace |
|---|---|
| **Nuevo pedido** | Cliente existente (buscador por nombre que muestra el teléfono) o cliente nuevo (nombre, apellido, teléfono). Categorías (varias), monto y ubicación. Al guardar abre la etiqueta y lanza la impresión. |
| **Etiqueta** | Nº de pedido (único, ej. `000123`), código de barras Code128, cliente, teléfono, categorías, ubicación y monto. |
| **Escanear / código** | El cursor ya está en el campo: se escanea con la pistola (o se escribe el número y Enter) y abre el pedido. |
| **Detalle del pedido** | Todos los datos, botones **Pagado / No pagado** y **Entregado / No entregado**, cambiar ubicación y reimprimir la etiqueta. |
| **Buscar cliente** | Por nombre, apellido o teléfono (sin importar tildes ni mayúsculas). Si hay varios con el mismo nombre se elige por teléfono. Muestra el pedido más reciente y su estado de pago, más el historial. |
| **Ingresos** | Total bruto del mes elegido, cobrado y pendiente, y el resumen de los últimos 12 meses. |
| **Inicio** | Pedidos pendientes (sin pagar o sin entregar) y los últimos cargados. |

El teléfono es único: no se pueden cargar dos clientes con el mismo teléfono (se guarda solo con dígitos).

## Configurar

En `app.py`, al principio del archivo:

- `CATEGORIAS`: las categorías de la lavandería (**ahora tiene valores de ejemplo**).
- `UBICACIONES`: los lugares del local donde se guardan los pedidos (**ahora tiene valores de ejemplo**).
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
