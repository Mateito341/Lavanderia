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
- `ETIQUETA_ANCHO_MM` / `ETIQUETA_ALTO_MM`: el tamaño del rollo de etiquetas (80 × 50 mm). El diseño de la etiqueta se adapta solo al tamaño.

## Instalar en la PC del negocio (Windows)

**Antes:** instalar **Google Drive para escritorio** (drive.google.com/download) e iniciar sesión con la cuenta donde se quieren guardar las copias de seguridad.

1. Descargar desde GitHub: en https://github.com/Mateito341/Lavanderia, botón verde **Code → Download ZIP**. Descomprimir en una carpeta fija, por ejemplo `C:\LaCeleste`.
2. Doble clic en **`instalar.bat`**. Si Windows muestra "Windows protegió su PC", tocar *Más información → Ejecutar de todas formas*. El instalador:
   - instala Python si no está (con `winget`; si no se puede, avisa que hay que instalarlo desde python.org);
   - instala las dependencias;
   - crea el acceso directo **La Celeste** en el escritorio, con el logo;
   - abre el sistema.

**Uso diario:** doble clic en **La Celeste**. El sistema arranca en segundo plano, sin ventanas negras, y se abre en una ventana propia (Chrome en modo aplicación, o Edge si no hay Chrome). Si ya estaba andando, solo abre la ventana. Funciona sin internet y solo se puede entrar desde esa PC (`127.0.0.1:5000`).

### Copias de seguridad

- **Una por día**, automática: al abrir el sistema con el ícono se hace la del día, si falta, y después se revisa cada hora.
- **Comprimida:** con 93 pedidos pesa unos 5 KB.
- **Dónde se guarda:**
  - en `backups\` dentro de la carpeta del sistema;
  - en **`Mi unidad\Backups La Celeste`** de Google Drive, que la sube sola. La carpeta de Drive se detecta automáticamente. Para usar otra, crear `configuracion.json` con `{"carpeta_drive": "D:\\otra\\carpeta"}`.
- **Cuántas se guardan:** las de los últimos 30 días y la primera de cada mes.
- **Control:** la pantalla de inicio muestra si la copia del día se hizo y si llegó a Drive. Si algo falla, aparece un aviso en rojo arriba. El detalle queda en `logs\servidor.log`.
- **Verificación:** después de cada copia, el sistema la descomprime, revisa que la base esté sana y cuenta clientes y pedidos. En el Inicio se ve, por ejemplo, "verificada (93 pedidos)". Si la copia sale dañada, se borra y se reintenta a la hora.
- **Copia manual:** `.venv\Scripts\python.exe respaldo.py`.
- **Revisar cualquier copia**, por ejemplo una bajada de Drive: `.venv\Scripts\python.exe respaldo.py verificar "D:\Mi unidad\Backups La Celeste\lavanderia-2026-11-29.db.gz"`. Muestra si está sana, cuántos clientes y pedidos tiene y cuál es el último pedido.

**Restaurar una copia** (no hace falta cerrar el sistema):

```
.venv\Scripts\python.exe respaldo.py restaurar
```

Muestra una lista numerada con las copias de la PC y de Drive, de la más nueva a la más vieja, y se elige con el número. También se puede pasar la ruta de un archivo después de `restaurar`. El comando:

- verifica la copia;
- muestra cuántos pedidos hay ahora y cuántos tiene la copia;
- pide escribir **SI**;
- guarda lo actual en `backups\antes-de-restaurar-<fecha_hora>.db.gz`. Para deshacer, se elige ese archivo de la lista;
- reemplaza los datos. Después hay que recargar el sistema con F5.

Si la copia es de una versión anterior del sistema, se adapta sola.

### Actualizar el sistema

Doble clic en **`actualizar.bat`**. El script:

1. guarda una copia de los datos (`backups\antes-de-actualizar-*.db.gz`);
2. baja la última versión de GitHub;
3. cierra el sistema si estaba abierto;
4. copia los archivos nuevos (la base, las copias y la configuración no vienen en el ZIP);
5. instala las dependencias.

Después se abre el sistema con el ícono.

**Desde otra computadora:** con [Escritorio remoto de Chrome](https://remotedesktop.google.com) se entra a la pantalla de la PC del negocio y se hace doble clic en `actualizar.bat`. La preparación está en la sección 20 del [manual](docs/MANUAL.md#20-conectarse-a-la-pc-del-negocio-desde-otra-computadora).

### Variables de entorno opcionales

- `APP_PASSWORD`: si se define, la app pide esa clave para entrar. **Es obligatoria si la app está en internet.**
- `SECRET_KEY`: si no se define, se genera una sola vez y se guarda en `.secret_key`.
- `DB_PATH`: dónde guardar la base de datos.

## Hardware

**Impresora SCH TEC SCH-451B (etiquetas térmicas, 203 dpi):**

Windows la reconoce como **4BARCODE 4B-2054TG**. Se conecta por **USB**.

1. Instalar *Drivers by Seagull* desde [seagullscientific.com](https://www.seagullscientific.com/downloads/printer-drivers/) (modelo **4BARCODE 4B-2054TG**, puerto **USB001**).
2. En *Preferencias de impresión* del driver:
   - *Preparar página* → **Nuevo...**: material "Lavanderia", tipo **Etiquetas troqueladas**, **80 × 50 mm**. Orientación **Vertical**.
   - *Material* → método **Térmica directa**. Se usa sin ribbon: si queda en "transferencia térmica", las etiquetas salen en blanco.
3. La primera vez que imprimas desde el navegador, elegí la **4BARCODE 4B-2054TG**, tamaño de papel **Lavanderia**, márgenes **Ninguno**, escala **100 %** y desactivá "encabezados y pies de página". Chrome recuerda estos ajustes.
4. Si el rollo es de otro tamaño, cambiá `ETIQUETA_ANCHO_MM` / `ETIQUETA_ALTO_MM`.

> ⚠️ **No conectar la impresora a la red (puerto LAN)** sin cambiarle antes la IP: su IP de fábrica choca con la red del local y deja a todos sin internet. Por USB funciona sin problemas.

(Opcional) Para imprimir sin el cuadro de diálogo, abrí Chrome con `--kiosk-printing` y dejá la 4B-2054TG como impresora predeterminada.

**Pistola Gadmic CODBAR04:** funciona como un teclado USB. No hace falta instalar nada: "escribe" el número y aprieta Enter. Viene configurada para enviar Enter al final y leer Code128 (es la configuración de fábrica más común). Si no envía Enter, se configura escaneando el código "Add CR/Enter suffix" del manual.

## Deploy (opciones gratuitas)

Lo va a usar una sola persona a la vez, así que SQLite alcanza y no hace falta una base de datos aparte. La impresora y la pistola se conectan **a la PC donde está abierto el navegador**, no al servidor. Por eso cualquiera de las dos opciones funciona con el hardware.

### Opción A – Recomendada: en la PC del local (la que se usa)

Ver [Instalar en la PC del negocio](#instalar-en-la-pc-del-negocio-windows). No cuesta nada, funciona aunque se caiga internet y las copias de seguridad van a Google Drive.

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

- **Correr en modo desarrollo:** `python -m venv .venv`, `.venv/bin/pip install -r requirements.txt` y `.venv/bin/python app.py` (http://localhost:5000). La base `lavanderia.db` se crea sola.
- **Pruebas:** `.venv/bin/python tests/prueba_app.py`. Usan una base temporal y no tocan `lavanderia.db`.
- **Datos de prueba:** `.venv/bin/python datos_prueba.py` los carga y `--borrar` los quita. Son los clientes con teléfono `11555…`.
- **Capturas del manual:** `.venv/bin/python docs/capturas.py` regenera `docs/img/` con datos ficticios. Requiere `pip install websocket-client pillow` y Google Chrome.
