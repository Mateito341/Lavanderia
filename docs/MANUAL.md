# Manual de uso – La Celeste Lavandería

Guía para el día a día en el mostrador: cargar pedidos, imprimir la etiqueta, encontrar un pedido, entregarlo y cobrarlo.

> Los números en rojo de cada imagen coinciden con los números del texto.
> Los nombres y teléfonos de las imágenes son inventados.

**Contenido**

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

---

## 1. Abrir el sistema

En la PC del local, el sistema **se abre solo al prender la computadora**.

Si lo cerraste o no se abrió, hacé **doble clic en el ícono "La Celeste" del escritorio**:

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
En la ventana de impresión elegí la impresora de etiquetas, con márgenes en **Ninguno** y escala **100 %**. La configuración técnica de la impresora está en el [README](../README.md#hardware).

**¿Se pierden los datos si se apaga la PC o se corta la luz?**
No. Cada pedido se guarda en el momento en que tocás el botón. Además, el sistema hace **una copia de seguridad por día** y la guarda en Google Drive. Al final de la pantalla de inicio dice si la copia del día se hizo. Si aparece un aviso rojo de "Copia de seguridad", avisale a quien instaló el sistema.

**Un cliente cambió de teléfono.**
**Clientes** → elegí al cliente → **Editar datos**.
