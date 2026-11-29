"""Carga o borra datos de prueba.

    python datos_prueba.py           carga 25 clientes y 90 pedidos (últimos ~4 meses)
    python datos_prueba.py --borrar  borra SOLO los datos de prueba

Los clientes de prueba tienen teléfono que empieza con 11555, así se pueden
borrar sin tocar los datos reales.
"""
import random
import sqlite3
import sys
from datetime import datetime, timedelta

from app import CATEGORIAS, DB_PATH, UBICACIONES, ZONA, init_db

PREFIJO = "11555"
PRECIOS = {
    "Lavado Standart": 9000, "Lavado Standart+": 12000, "Manta chica": 7000,
    "Acolchado 1 plaza": 14000, "Acolchado 2 plazas": 18000, "Acolchado 2 plazas+": 22000,
    "Plumón": 25000, "Zapatillas": 10000, "Peluche": 6000, "Alfombra": 20000, "Otro": 8000,
}
CLIENTES = [
    ("María", "González"), ("María", "González"), ("Juan", "Pérez"), ("Lucía", "Fernández"),
    ("Carlos", "Rodríguez"), ("Sofía", "López"), ("Martín", "Martínez"), ("Valentina", "García"),
    ("Diego", "Sánchez"), ("Camila", "Romero"), ("Federico", "Díaz"), ("Agustina", "Álvarez"),
    ("Pablo", "Torres"), ("Florencia", "Ruiz"), ("Nicolás", "Ramírez"), ("Julieta", "Flores"),
    ("Gustavo", "Acosta"), ("Rocío", "Benítez"), ("Hernán", "Medina"), ("Carolina", "Herrera"),
    ("Ana", "Pérez"), ("Jorge", "Castro"), ("Laura", "Suárez"), ("Ramiro", "Giménez"),
    ("Silvia", "Molina"),
]


def cargar(conn):
    if conn.execute("SELECT 1 FROM clientes WHERE telefono LIKE ?", (PREFIJO + "%",)).fetchone():
        print("Ya hay datos de prueba cargados. Borralos primero con --borrar.")
        return
    rnd = random.Random(42)
    hoy = datetime.now(ZONA).replace(tzinfo=None)
    inicio = (hoy.replace(day=1) - timedelta(days=62)).replace(day=1)  # hace ~3 meses

    ids = []
    for i, (nombre, apellido) in enumerate(CLIENTES):
        alta = inicio + timedelta(days=rnd.randint(0, 20), hours=rnd.randint(9, 19))
        cur = conn.execute(
            "INSERT INTO clientes (nombre, apellido, telefono, creado) VALUES (?,?,?,?)",
            (nombre, apellido, f"{PREFIJO}{i:05d}", alta.strftime("%Y-%m-%d %H:%M:%S")))
        ids.append(cur.lastrowid)

    fechas = sorted(
        inicio + timedelta(days=rnd.uniform(0, (hoy - inicio).days),
                           hours=rnd.randint(9, 19), minutes=rnd.randint(0, 59))
        for _ in range(90))
    for fecha in fechas:
        servicios = rnd.sample(CATEGORIAS, rnd.choice([1, 1, 1, 2, 2, 3]))
        servicios.sort(key=CATEGORIAS.index)
        monto = sum(PRECIOS[s] for s in servicios) + rnd.choice([0, 0, 500, 1000, 1500])
        dias = (hoy - fecha).days
        # Lo viejo casi todo pagado y entregado; lo reciente, mezclado
        entregado = rnd.random() < (0.97 if dias > 10 else 0.6 if dias > 3 else 0.15)
        pagado = entregado and rnd.random() < 0.95 or (not entregado and rnd.random() < 0.4)
        conn.execute(
            "INSERT INTO pedidos (cliente_id, categorias, monto, ubicacion, pagado, entregado, creado)"
            " VALUES (?,?,?,?,?,?,?)",
            (rnd.choice(ids), ", ".join(servicios), monto, rnd.choice(UBICACIONES),
             int(pagado), int(entregado), fecha.strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    print(f"Cargados {len(ids)} clientes y {len(fechas)} pedidos de prueba.")


def borrar(conn):
    sub = "SELECT id FROM clientes WHERE telefono LIKE ?"
    n = conn.execute(f"DELETE FROM pedidos WHERE cliente_id IN ({sub})", (PREFIJO + "%",)).rowcount
    m = conn.execute("DELETE FROM clientes WHERE telefono LIKE ?", (PREFIJO + "%",)).rowcount
    conn.commit()
    print(f"Borrados {m} clientes y {n} pedidos de prueba.")


if __name__ == "__main__":
    init_db()
    conexion = sqlite3.connect(DB_PATH)
    borrar(conexion) if "--borrar" in sys.argv else cargar(conexion)
    conexion.close()
