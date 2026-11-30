# Manual – La Celeste Lavandería

Este manual tiene dos partes:

- **Parte 1 · Uso diario**: para quien atiende el mostrador. Cómo cargar pedidos, imprimir la etiqueta, encontrar un pedido, entregarlo y cobrarlo.
- **Parte 2 · Manual técnico**: para quien instala y mantiene el sistema. Cómo instalarlo, actualizarlo y manejar las copias de seguridad.

> Los números en rojo de cada imagen coinciden con los números del texto.
> Los nombres y teléfonos de las imágenes son inventados.

**Contenido**

**Parte 1 · Uso diario**

1. [Abrir el sistema](#1-abrir-el-sistema)
2. [La pantalla de inicio](#2-la-pantalla-de-inicio)
3. [Cargar un pedido nuevo](#3-cargar-un-pedido-nuevo)
4. [La etiqueta](#4-la-etiqueta)
5. [Buscar o escanear un pedido](#5-buscar-o-escanear-un-pedido)
6. [Cuando el cliente viene a retirar](#6-cuando-el-cliente-viene-a-retirar)
7. [Corregir o borrar un pedido](#7-corregir-o-borrar-un-pedido)
8. [Clientes](#8-clientes)
9. [Ingresos del mes](#9-ingresos-del-mes)
10. [Preguntas frecuentes](#10-preguntas-frecuentes)

**Parte 2 · Manual técnico**

11. [Antes de empezar](#11-antes-de-empezar)
12. [Instalar por primera vez](#12-instalar-por-primera-vez)
13. [Actualizar el sistema](#13-actualizar-el-sistema)
14. [Cómo funcionan las copias de seguridad](#14-cómo-funcionan-las-copias-de-seguridad)
15. [Forzar y verificar una copia](#15-forzar-y-verificar-una-copia)
16. [Restaurar una copia](#16-restaurar-una-copia)
17. [Cerrar o reiniciar el sistema](#17-cerrar-o-reiniciar-el-sistema)
18. [Impresora y lector de códigos](#18-impresora-y-lector-de-códigos)
19. [Problemas técnicos](#19-problemas-técnicos)
20. [Conectarse a la PC del negocio desde otra computadora](#20-conectarse-a-la-pc-del-negocio-desde-otra-computadora)
21. [Actualizar desde otra computadora (SSH)](#21-actualizar-desde-otra-computadora-ssh)

---

# Parte 1 · Uso diario

## 1. Abrir el sistema

Para abrir el sistema, hacé **doble clic en el ícono "La Celeste" del escritorio**:

![Ícono del escritorio](img/00-icono.png)

Se abre en una ventana propia, como cualquier programa. Si el sistema ya estaba abierto, el ícono solo abre otra ventana: no pasa nada malo por tocarlo dos veces.

---

## 2. La pantalla de inicio

![Pantalla de inicio](img/01-inicio.png)

Arriba está el **menú**, que se ve en todas las pantallas. La sección donde estás aparece resaltada.

1. **Inicio**: vuelve a esta pantalla. Tocar el logo hace lo mismo.
2. **+ Nuevo pedido**: carga un pedido.
3. **Pedidos**: todos los pedidos, para buscarlos o escanearlos.
4. **Clientes**: todos los clientes.
5. **Ingresos**: cuánto se facturó y cuánto se cobró.

Debajo hay dos listas para ver de un vistazo qué está pendiente:

6. **Para retirar**: pedidos que **todavía están en el local** (no entregados). Los pagados por adelantado aparecen igual, con la marca verde "Pagado".
7. **Deben**: clientes que **se llevaron la ropa sin pagar**. Al lado aparece el total adeudado.

Al final está la lista de los **últimos pedidos cargados**.

> Tocando cualquier fila de una tabla se abre el detalle de ese pedido.

---

## 3. Cargar un pedido nuevo

Tocá **+ Nuevo pedido** en el menú.

### Si el cliente ya vino antes

![Nuevo pedido con cliente existente](img/02-nuevo-existente.png)

1. Dejá marcado **Cliente existente**.
2. Empezá a escribir el **nombre** y **elegí al cliente de la lista** que aparece. Junto al nombre se ve el teléfono, así podés distinguir a dos personas que se llaman igual.
3. Marcá los **servicios**. Podés marcar varios.
4. Escribí el **monto**: solo el número, sin puntos, comas ni signo $. Por ejemplo: `12500`.
5. Elegí la **ubicación**: la estantería donde vas a dejar la ropa.
6. **Observaciones** (opcional): cualquier aclaración, como qué es "Otro", una mancha o quién lo retira. Aparece en el pedido y en la etiqueta.
7. Marcá **Ya está pagado** solo si el cliente paga en el momento de dejar la ropa.
8. Tocá **Guardar e imprimir etiqueta**.

### Si es un cliente nuevo

![Nuevo pedido con cliente nuevo](img/03-nuevo-cliente-nuevo.png)

1. Marcá **Cliente nuevo**.
2. Completá **nombre, apellido y teléfono**. Los tres son obligatorios. El teléfono va **solo con números**: la característica y el número, todo junto, sin 0, sin 15, sin espacios ni guiones. Por ejemplo: `3415551234`.

El resto del formulario (servicios, monto, ubicación) se completa igual que antes.

### Si el teléfono ya está cargado

No puede haber dos clientes con el mismo teléfono. Si cargás como "nuevo" a alguien cuyo teléfono ya existe, el sistema no guarda el pedido y te avisa:

![Aviso de teléfono repetido](img/04-telefono-repetido.png)

1. El aviso dice **a quién pertenece** ese teléfono. Cambiá a **Cliente existente** y elegí a esa persona. Lo demás que habías cargado queda completo.

---

## 4. La etiqueta

Al guardar el pedido se abre la etiqueta y aparece la ventana para imprimir.

![Etiqueta del pedido](img/05-etiqueta.png)

1. **La etiqueta**: lleva el número de pedido, el cliente, los servicios, las observaciones, la estantería, el monto, si está pagado o "A COBRAR", y el **código de barras** para escanearla después.
2. **Imprimir**: vuelve a abrir la ventana de impresión, por si la cerraste o falló.
3. **Ver pedido**: abre el detalle del pedido.
4. **+ Otro pedido**: carga el siguiente pedido directamente.

Al imprimir sale **solo la etiqueta**, sin el menú ni los botones.

---

## 5. Buscar o escanear un pedido

Tocá **Pedidos** en el menú.

![Lista de pedidos](img/06-pedidos.png)

1. **Buscar por**: elegí cómo buscar: **Nº de pedido**, **Nombre**, **Apellido** o **Teléfono**. Se busca por una sola cosa a la vez.
2. **Campo de búsqueda**: al entrar, el cursor ya está acá y está elegido "Nº de pedido".
    - **Para escanear**: apuntá la pistola a la etiqueta. Se abre directo el pedido.
    - **A mano**: escribí el número (`89` o `000089`, da igual) y apretá Enter.
    - **Por nombre o apellido**: no importan las mayúsculas ni las tildes (`perez` encuentra a "Pérez").
    - **Por teléfono**: escribilo solo con números, igual que al cargarlo.
3. **Pago**: muestra todos los pedidos, solo los pagados o solo los no pagados.
4. **Entrega**: muestra todos los pedidos, solo los entregados o solo los no entregados.

    Los filtros se combinan. Por ejemplo, apellido "Romero" + "No entregados".

5. **Tocá cualquier fila** para ver el detalle del pedido.
6. **🏷** abre la etiqueta de ese pedido, para reimprimirla.

---

## 6. Cuando el cliente viene a retirar

Escaneá la etiqueta (o buscá el pedido) y se abre el detalle:

![Detalle del pedido](img/07-pedido.png)

1. **Estado**: si está **pagado o no** y si está **entregado o no**.
2. **Observaciones** del pedido, si tiene.
3. **Ubicación**: si cambiaste la ropa de estantería, elegí la nueva y tocá **Cambiar**.
4. **✔ Entregar y cobrar**: el caso más común. El cliente se lleva la ropa y paga, y con un solo botón queda marcado como **pagado y entregado**.
5. **Solo cobrar**: paga pero todavía no se lleva la ropa.
6. **Solo entregar**: se lleva la ropa **sin pagar**. El pedido pasa a la lista **Deben** del inicio.
7. **Reimprimir etiqueta**: imprime la etiqueta de nuevo.
8. **✏ Editar / borrar**: corrige datos del pedido (ver la sección siguiente).

Cuando falta solo una de las dos cosas, aparece únicamente ese botón; por ejemplo, **Marcar como PAGADO** si ya se entregó. Si te equivocaste al marcar algo, aparece **Marcar como NO pagado** o **Marcar como NO entregado** para deshacerlo.

---

## 7. Corregir o borrar un pedido

Desde el detalle del pedido, tocá **✏ Editar / borrar**.

![Editar pedido](img/08-editar.png)

1. **Cliente**: si cargaste el pedido a la persona equivocada, borrá el nombre y elegí la correcta de la lista.

    Servicios, monto, ubicación y observaciones se cambian como al cargarlo.

2. **Guardar cambios**. Si cambiaste algo que figura en la etiqueta, reimprimila.
3. **Borrar pedido**: **solo** para pedidos cargados por error. Te pide confirmación y no se puede deshacer. El número del pedido borrado no se vuelve a usar.

> El pago y la entrega no se cambian acá: se marcan con los botones del detalle del pedido.

---

## 8. Clientes

Tocá **Clientes** en el menú.

![Lista de clientes](img/09-clientes.png)

1. **Buscar por**: Nombre, Apellido o Teléfono.
2. **Campo de búsqueda**. Si hay un solo cliente que coincide, se abre directamente su página. Si hay varios (por ejemplo, dos "María González"), elegís por teléfono.
3. **Debe**: cuánta plata debe ese cliente, sumando sus pedidos sin pagar.
4. **Sin entregar**: cuántos pedidos suyos siguen en el local.

Tocá un cliente para ver su página:

![Página del cliente](img/10-cliente.png)

1. **Debe**: el total que adeuda, si debe algo.
2. **Editar datos**: corrige nombre, apellido o teléfono.
3. **Pedido más reciente**, con sus botones para entregar y cobrar sin tener que buscarlo.
4. **Pedidos anteriores**: el historial completo. Tocá uno para abrirlo.

---

## 9. Ingresos del mes

Tocá **Ingresos** en el menú.

![Ingresos](img/11-ingresos.png)

1. **Desde**: el primer mes del rango.
2. **Hasta**: el último mes del rango. Después tocá **Ver**.
3. **Atajos**: Este mes, Mes pasado, Últimos 3 meses, Últimos 6 meses y Este año.
4. **Totales del período**:
    - **Total facturado**: la suma de todos los pedidos.
    - **Cobrado**: lo que ya se pagó.
    - **Pendiente de cobro**: lo que falta cobrar.
5. **Por mes**: el detalle mes por mes, cuando el rango tiene más de un mes. Tocá un mes para ver solo ese.

Más abajo está la lista de los pedidos del período.

> Los ingresos se cuentan por la **fecha en que se cargó el pedido**. Un pedido de noviembre que se paga en diciembre figura en noviembre.

---

## 10. Preguntas frecuentes

**Marqué "pagado" o "entregado" por error.**
Abrí el pedido y tocá **Marcar como NO pagado** o **Marcar como NO entregado**.

**Cargué mal el monto, los servicios o el cliente.**
Abrí el pedido → **✏ Editar / borrar** → corregí → **Guardar cambios**. Si cambiaron datos de la etiqueta, reimprimila.

**Escaneo la etiqueta y no pasa nada.**
Entrá a **Pedidos**. Fijate que en **Buscar por** diga **Nº de pedido** y que el cursor esté en el campo de búsqueda (hacé clic adentro si hace falta). Después escaneá de nuevo.

**La etiqueta no sale o sale cortada.**
En la ventana de impresión elegí la impresora de etiquetas, con márgenes en **Ninguno** y escala **100 %**. La configuración de la impresora está en la [sección 18](#18-impresora-y-lector-de-códigos).

**La pantalla no muestra un cambio, o quedó "trabada".**
Apretá **F5** en el teclado. Recarga la pantalla con los datos actualizados y no se pierde nada de lo guardado.

**¿Se pierden los datos si se apaga la PC o se corta la luz?**
No. Cada pedido se guarda en el momento en que tocás el botón. Además, el sistema hace **una copia de seguridad por día** y la guarda en Google Drive. Al final de la pantalla de inicio dice si la copia del día se hizo. Si aparece un aviso rojo de "Copia de seguridad", avisale a quien instaló el sistema.

**Un cliente cambió de teléfono.**
**Clientes** → elegí al cliente → **Editar datos**.

---

# Parte 2 · Manual técnico

Esta parte es para quien instala y mantiene el sistema. Quien atiende el mostrador no la necesita.

**Código del sistema y versiones nuevas:** https://github.com/Mateito341/Lavanderia

## 11. Antes de empezar

### F5: recargar la pantalla

El sistema funciona dentro de una ventana de navegador. Apretando **F5** se recarga la pantalla y muestra los datos actualizados. Hay que hacerlo después de **restaurar una copia** o de **actualizar el sistema**, y en cualquier momento en que la pantalla no muestre un cambio. Recargar nunca borra nada.

### Dónde está cada cosa

Todo vive en la carpeta donde se instaló, por ejemplo `C:\LaCeleste`:

| Archivo o carpeta | Qué es |
|---|---|
| `lavanderia.db` | **La base de datos**: todos los clientes y pedidos. |
| `backups\` | Copias de seguridad diarias en esta PC. |
| `logs\servidor.log` | Registro del sistema; sirve para ver errores. |
| `instalar.bat` | Instalador: se ejecuta una sola vez, al instalar. |
| `actualizar.bat` | Actualiza a la última versión (ver [sección 13](#13-actualizar-el-sistema)). |
| `configuracion.json` | *(Opcional)* Otra carpeta de Drive para las copias. |
| `.venv\` | Python y las librerías del sistema. No se toca. |

Las copias también se guardan en Google Drive, en **`Mi unidad\Backups La Celeste`**.

### Abrir la consola en la carpeta del sistema

Los comandos de esta parte se escriben en una consola abierta **dentro de la carpeta del sistema**:

1. Abrí la carpeta `C:\LaCeleste` en el Explorador de archivos.
2. Hacé clic en la barra de dirección (donde dice la ruta), escribí **`cmd`** y apretá Enter.

Se abre una ventana negra que ya está en la carpeta correcta. Los comandos se copian tal cual, se apreta Enter y se espera la respuesta.

---

## 12. Instalar por primera vez

**Antes:** instalá **Google Drive para escritorio** (drive.google.com/download) e iniciá sesión con la cuenta donde se van a guardar las copias. Al terminar, en *Este equipo* aparece una unidad "Google Drive" (por ejemplo `D:` o `G:`).

1. Descargá el sistema: **[Lavanderia-main.zip](https://github.com/Mateito341/Lavanderia/archive/refs/heads/main.zip)**. También se puede bajar desde la página del proyecto, https://github.com/Mateito341/Lavanderia, con el botón verde **Code → Download ZIP**.
2. Clic derecho en el ZIP → **Extraer todo…** → escribí `C:\` → **Extraer**. Se crea `C:\Lavanderia-main`.
3. Renombrá esa carpeta a **`LaCeleste`**. Tiene que quedar `C:\LaCeleste\instalar.bat`.
    - Puede ir en otra carpeta, siempre que sea fija y **no** esté dentro de OneDrive, Google Drive, el Escritorio, Documentos ni "Archivos de programa".
4. Doble clic en **`instalar.bat`**. Si aparece "Windows protegió su PC": *Más información → Ejecutar de todas formas*.
5. Esperá a que termine. Tiene que mostrar:
    - **Python OK** (si no estaba, lo instala solo);
    - **Accesos directos creados**;
    - **Google Drive detectado**, en verde;
    - **Listo. Abriendo La Celeste…**

    Si sale un mensaje en amarillo o rojo, ver la [sección 19](#19-problemas-técnicos).

6. Apretá una tecla para cerrar la ventana negra.

**Resultado:**

- en el Escritorio queda el ícono **La Celeste**: el sistema se abre al hacerle doble clic, no solo al prender la PC;
- al final de la pantalla de inicio aparece "Copia de seguridad … verificada y guardada en Google Drive".

> La primera vez el sistema arranca **vacío**, sin clientes ni pedidos.

---

## 13. Actualizar el sistema

Cuando haya una versión nueva, conviene hacerlo **fuera del horario de atención**, porque el sistema se cierra unos segundos.

1. En la carpeta `C:\LaCeleste`, doble clic en **`actualizar.bat`**.
2. Se abre una ventana negra que hace todo solo:
    - guarda una copia de los datos (`antes-de-actualizar-…`);
    - descarga la última versión desde GitHub;
    - cierra el sistema si estaba abierto;
    - reemplaza los archivos, sin tocar la base de datos, las copias ni la configuración;
    - instala lo que haga falta.
3. Tiene que terminar con **"Listo: La Celeste quedó actualizada"**, en verde. Apretá una tecla para cerrar la ventana.
4. Abrí el sistema con el ícono **La Celeste**. Si la ventana del sistema había quedado abierta, cerrala y abrila de nuevo con el ícono.

> Si algo sale mal a mitad de camino, los datos no se tocan. Además queda la copia `antes-de-actualizar-…`, que se puede [restaurar](#16-restaurar-una-copia).

### Sin el script (a mano)

1. Descargá la última versión: **[Lavanderia-main.zip](https://github.com/Mateito341/Lavanderia/archive/refs/heads/main.zip)**.
2. Extraelo, abrí la carpeta `Lavanderia-main`, seleccioná **todo** lo de adentro y copialo **encima** de `C:\LaCeleste`. Cuando pregunte, elegí **Reemplazar los archivos en el destino**.
3. Doble clic en **`instalar.bat`**.
4. Reiniciá la PC y abrí el sistema con el ícono.

---

## 14. Cómo funcionan las copias de seguridad

- **Una por día, automática.** Al abrir el sistema con el ícono, lo primero que hace es la copia del día, si todavía no existe. Si la PC queda prendida de un día para otro, revisa cada hora.
- **Verificada.** Después de hacerla, el sistema la abre, revisa que esté sana y cuenta los pedidos. Si sale dañada, la borra y reintenta a la hora.
- **En dos lugares:** en `backups\` de la PC y en **`Mi unidad\Backups La Celeste`** de Google Drive, que la sube sola.
- **Si un día no se abre el sistema**, ese día no hay copia. Tampoco hace falta, porque nadie cargó nada.
- **Liviana:** está comprimida. Con unos 100 pedidos pesa alrededor de 5 KB.
- **Se guardan** las de los **últimos 30 días** y la **primera de cada mes para siempre**. Las más viejas se borran solas.

**Cómo ver si está todo bien:** al final de la pantalla de inicio dice, por ejemplo:

> ✔ Copia de seguridad del 29/11 verificada (95 pedidos) y guardada en Google Drive (4.9 KB).

Si algo falla, aparece **arriba** un aviso rojo que empieza con "⚠ Copia de seguridad", con el motivo.

---

## 15. Forzar y verificar una copia

### Forzar una copia ahora

El sistema hace **una sola copia por día**. Para forzar una nueva hoy, primero hay que borrar la de hoy:

1. Borrá el archivo `lavanderia-AAAA-MM-DD.db.gz` con la fecha de hoy en `C:\LaCeleste\backups` y en `Mi unidad\Backups La Celeste`.
2. En la consola ([cómo abrirla](#abrir-la-consola-en-la-carpeta-del-sistema)):

        .venv\Scripts\python.exe respaldo.py

3. Tiene que responder algo así:

        ✔ Copia del 2026-11-29 verificada: 27 clientes, 95 pedidos, 4.9 KB.
          En Google Drive: D:\Mi unidad\Backups La Celeste

Si no borrás la de hoy, el comando no crea otra: solo comprueba que esté y muestra el estado.

### Verificar una copia cualquiera

Para revisar una copia, por ejemplo una de Drive de hace unos días:

```
.venv\Scripts\python.exe respaldo.py verificar "D:\Mi unidad\Backups La Celeste\lavanderia-2026-11-29.db.gz"
```

Responde si está sana, cuántos clientes y pedidos tiene y cuál es el último pedido. Si dice **"✗ NO SIRVE"**, esa copia no se puede usar; probá con otra fecha.

---

## 16. Restaurar una copia

Restaurar vuelve **todos** los datos al momento de esa copia: lo que se cargó después se pierde. No hace falta cerrar el sistema.

1. En la consola:

        .venv\Scripts\python.exe respaldo.py restaurar

2. Aparece la lista de copias de la PC y de Drive, de la más nueva a la más vieja:

        Copias disponibles (la 1 es la más nueva):

           1. lavanderia-2026-11-29                      (PC)
           2. lavanderia-2026-11-28                      (PC)
           ...

    Escribí el **número** de la copia y apretá Enter. Con Enter solo, se cancela.

3. Muestra cuántos pedidos tiene la copia y cuántos hay ahora. Para seguir, escribí **SI** y Enter.
4. **Apretá F5** en el sistema para ver los datos restaurados.

### Deshacer una restauración

Antes de restaurar, el sistema guarda lo que había en un archivo **`antes-de-restaurar-…`**. Para volver atrás, ejecutá de nuevo `respaldo.py restaurar`, elegí ese archivo de la lista (aparece primero, porque es el más nuevo), escribí **SI** y apretá **F5**.

---

## 17. Cerrar o reiniciar el sistema

El sistema queda funcionando en segundo plano aunque se cierre la ventana. Para volver a abrirla, alcanza con el ícono del Escritorio.

- **Reiniciarlo**, por ejemplo después de actualizar: **reiniciá la PC** y abrilo con el ícono.
- **Cerrarlo del todo** sin reiniciar: *Administrador de tareas* (Ctrl+Shift+Esc) → pestaña *Detalles* → finalizar los procesos **`pythonw.exe`**.

---

## 18. Impresora y lector de códigos

**Impresora de etiquetas 3nStar RPT004:**

1. Instalá el driver de Windows desde la web de 3nStar.
2. En *Preferencias de impresión* del driver, configurá el tamaño de papel igual al rollo, **80 × 50 mm**, y los márgenes en 0.
3. La primera vez que imprimas una etiqueta desde el sistema, en la ventana de impresión elegí:
    - la impresora RPT004;
    - márgenes **Ninguno**;
    - escala **100 %**;
    - sin "encabezados y pies de página".

    El navegador recuerda estos ajustes.

4. Si el rollo es de otro tamaño, hay que cambiarlo en el sistema (`ETIQUETA_ANCHO_MM` y `ETIQUETA_ALTO_MM` en `app.py`).

**Lector de códigos Gadmic CODBAR04:** funciona como un teclado USB y no hace falta instalar nada. Lee el número de la etiqueta y aprieta Enter solo. Si al escanear aparece el número pero no se abre el pedido, el lector no está mandando el Enter: se configura escaneando el código "Add CR/Enter suffix" de su manual.

---

## 19. Problemas técnicos

**El ícono no abre nada, o aparece "No se pudo iniciar el sistema".**
Reiniciá la PC y tocá el ícono de nuevo. Si sigue igual, abrí `C:\LaCeleste\logs\servidor.log` con el Bloc de notas: las últimas líneas dicen qué falló.

**Aviso rojo "⚠ Copia de seguridad: … no en Drive".**
La copia se hizo en la PC, pero no se pudo copiar a Drive. Revisá que Google Drive para escritorio esté abierto y con la sesión iniciada: es el ícono de Drive junto al reloj. Al rato el sistema reintenta solo. También podés [forzar una copia](#15-forzar-y-verificar-una-copia).

**Aviso rojo "⚠ Copia de seguridad: la última es del …".**
Hace más de un día que no se hace una copia, aunque el sistema está abierto. Reiniciá la PC y abrilo con el ícono. Si el aviso sigue, mirá las últimas líneas de `logs\servidor.log`.

**El instalador dice "no encontré Google Drive".**
Instalá Google Drive para escritorio e iniciá sesión. Si Drive está instalado pero no aparece como unidad, creá en `C:\LaCeleste` un archivo `configuracion.json` con el Bloc de notas, que diga:

```
{"carpeta_drive": "C:/ruta/de/la/carpeta/de/Drive"}
```

Usá barras `/` y, al guardar, elegí *Tipo: Todos los archivos*.

**El instalador dice que no pudo instalar Python.**
Instalalo desde python.org, marcando **"Add python.exe to PATH"**, y ejecutá `instalar.bat` de nuevo.

**Moví la carpeta del sistema a otro lugar y el ícono dejó de funcionar.**
Borrá la carpeta `.venv` de adentro y ejecutá `instalar.bat` de nuevo.

**La PC se rompió o hay que cambiarla.**
En la PC nueva: [instalá el sistema](#12-instalar-por-primera-vez) con la misma cuenta de Google Drive y después [restaurá](#16-restaurar-una-copia) la copia más nueva, que va a aparecer en la lista desde Drive.

---

## 20. Conectarse a la PC del negocio desde otra computadora

Con **Escritorio remoto de Chrome** (gratis, de Google) se ve la pantalla de la PC del negocio desde otra computadora o desde el celular, y se puede usar el mouse y el teclado como si estuvieras ahí. Sirve para ayudar a quien atiende, revisar algo o actualizar el sistema sin ir al local.

![Escritorio remoto de Chrome](img/12-escritorio-remoto.png)

En la página **remotedesktop.google.com** hay dos opciones:

1. **Acceder a mi computadora**: es la que se usa. Te conectás cuando quieras con un PIN, sin que nadie en el local tenga que aceptar.
2. **Compartir mi pantalla**: para una ayuda puntual. Quien está en el local genera un código de un solo uso, te lo dicta y acepta la conexión. Sirve de respaldo si la opción 1 no anda.

### Preparación (una sola vez, en la PC del negocio)

1. En Chrome, entrá a **remotedesktop.google.com** con la cuenta de Google que vas a usar para conectarte y tocá **Acceder a mi computadora** (1).
2. En **Configurar el acceso remoto**, tocá el botón azul de descarga, instalá lo que baja y aceptá los permisos de Windows.
3. Poné un nombre, por ejemplo **La Celeste**, y un **PIN de 6 números o más**. Guardá el PIN en un lugar seguro.
4. Para que la PC no se suspenda: *Configuración → Sistema → Energía* → "Suspender" en **Nunca** (con la PC enchufada).

### Conectarse

1. Desde tu computadora o celular (app **Escritorio remoto de Chrome**), entrá a **remotedesktop.google.com** con **la misma cuenta de Google** y tocá **Acceder a mi computadora** (1).
2. Elegí **La Celeste**, que tiene que aparecer "En línea", y escribí el PIN.

> - El acceso con PIN funciona **solo con la cuenta de Google con la que se configuró**. Para que otra persona pueda ayudar con su propia cuenta, se usa **Compartir mi pantalla** (2), o se repite la preparación con esa cuenta.
> - Si la PC del negocio está apagada o suspendida, no se puede entrar.
> - No compartas el PIN: con la cuenta y el PIN se controla la PC.

---

## 21. Actualizar desde otra computadora (SSH)

Con el [Escritorio remoto](#20-conectarse-a-la-pc-del-negocio-desde-otra-computadora) alcanza para actualizar: entrás a la pantalla y hacés doble clic en `actualizar.bat`. Esta sección es una alternativa avanzada, para hacerlo por consola sin interrumpir a quien atiende.

Se usan dos herramientas gratuitas:

- **Servidor OpenSSH**, que viene con Windows: permite conectarse y escribir comandos en la PC del negocio.
- **Tailscale**: conecta las dos computadoras de forma segura aunque estén en lugares distintos, sin tocar el router.

### Preparación (una sola vez, en la PC del negocio)

1. *Configuración → Sistema → Características opcionales → Agregar una característica* → buscá **Servidor OpenSSH** e instalalo.
2. Abrí **PowerShell como administrador** (clic derecho en Inicio → *Terminal (Administrador)*) y ejecutá:

        Start-Service sshd
        Set-Service sshd -StartupType Automatic

3. Instalá **Tailscale** (tailscale.com/download) e iniciá sesión. Hacé lo mismo en tu computadora, **con la misma cuenta**. Cada computadora recibe un nombre fijo, por ejemplo `pc-lavanderia`.
4. *(Recomendado)* Entrar con una clave SSH en vez de la contraseña de Windows. Copiá tu clave pública (`id_ed25519.pub`) en la PC del negocio:
    - si el usuario de Windows es **administrador**: en `C:\ProgramData\ssh\administrators_authorized_keys`;
    - si no lo es: en `C:\Users\<usuario>\.ssh\authorized_keys`.

> No abras el puerto 22 del router hacia internet: con Tailscale no hace falta, y es mucho más seguro.

### Actualizar

Desde tu computadora:

```
ssh <usuario>@pc-lavanderia "powershell -NoProfile -ExecutionPolicy Bypass -File C:\LaCeleste\actualizar.ps1"
```

Hace lo mismo que el doble clic en `actualizar.bat`: guarda una copia, descarga, cierra el sistema y actualiza. **Avisá en el local**, o hacelo fuera de horario, porque quien esté usando el sistema va a tener que volver a tocar el ícono.

### Otros comandos útiles por SSH

| Para… | Comando (después de `ssh <usuario>@pc-lavanderia`) |
|---|---|
| Ver si la copia de hoy se hizo | `cd C:\LaCeleste && .venv\Scripts\python.exe respaldo.py` |
| Ver los últimos errores | `powershell Get-Content C:\LaCeleste\logs\servidor.log -Tail 30` |
| Restaurar una copia | `cd C:\LaCeleste && .venv\Scripts\python.exe respaldo.py restaurar` |
| Reiniciar la PC | `shutdown /r /t 0` |

> El sistema no se puede **abrir** por SSH, porque se cerraría al desconectarte. Después de actualizar o reiniciar, quien esté en el local lo abre con el ícono.

