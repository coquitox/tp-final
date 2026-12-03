
import sqlite3
import os
from datetime import datetime

DB_NAME = "lavadero.db"


def get_connection():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(base_dir, DB_NAME)
    conexion = sqlite3.connect(ruta)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas():
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            telefono TEXT NOT NULL UNIQUE,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS servicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            precio REAL NOT NULL,
            duracion_minutos INTEGER NOT NULL,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS turnos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            servicio_id INTEGER NOT NULL,
            fecha_turno DATE NOT NULL,
            hora TIME NOT NULL,
            estado TEXT DEFAULT 'agendado',
            codigo_turno TEXT UNIQUE,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
                ON DELETE CASCADE,
            FOREIGN KEY (servicio_id) REFERENCES servicios(id)
                ON DELETE RESTRICT
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_turnos_fecha
        ON turnos(fecha_turno, hora)
    """)

    conexion.commit()
    conexion.close()


SERVICIOS_PREDETERMINADOS = [
    ("Lavado exterior", "Limpieza de carrocería y ruedas", 4500, 30),
    ("Lavado completo", "Limpieza exterior e interior", 7500, 60),
    ("Limpieza interior", "Aspirado de asientos y alfombras", 5000, 40),
    ("Encerado", "Aplicación de cera para dar brillo", 6500, 45),
    ("Lavado de motor", "Limpieza superficial del motor", 5500, 35)
]


def insertar_servicios_iniciales():
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("SELECT COUNT(*) FROM servicios")

    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO servicios
            (nombre, descripcion, precio, duracion_minutos)
            VALUES (?, ?, ?, ?)
        """, SERVICIOS_PREDETERMINADOS)

    conexion.commit()
    conexion.close()


# CLIENTES

def crear_cliente(nombre, apellido, telefono):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO clientes (nombre, apellido, telefono)
        VALUES (?, ?, ?)
    """, (nombre, apellido, telefono))

    conexion.commit()
    cliente_id = cursor.lastrowid
    conexion.close()
    return cliente_id


def obtener_clientes():
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT * FROM clientes
        ORDER BY apellido, nombre
    """)

    datos = cursor.fetchall()
    conexion.close()
    return datos


def actualizar_cliente(cliente_id, nombre, apellido, telefono):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE clientes
        SET nombre=?, apellido=?, telefono=?
        WHERE id=?
    """, (nombre, apellido, telefono, cliente_id))

    conexion.commit()
    conexion.close()


def eliminar_cliente(cliente_id):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM clientes WHERE id=?", (cliente_id,))

    conexion.commit()
    conexion.close()


# SERVICIOS

def crear_servicio(nombre, descripcion, precio, duracion):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO servicios
        (nombre, descripcion, precio, duracion_minutos)
        VALUES (?, ?, ?, ?)
    """, (nombre, descripcion, precio, duracion))

    conexion.commit()
    servicio_id = cursor.lastrowid
    conexion.close()
    return servicio_id


def obtener_servicios():
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM servicios ORDER BY nombre")

    datos = cursor.fetchall()
    conexion.close()
    return datos


def actualizar_servicio(servicio_id, nombre, descripcion, precio, duracion):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE servicios
        SET nombre=?, descripcion=?, precio=?, duracion_minutos=?
        WHERE id=?
    """, (nombre, descripcion, precio, duracion, servicio_id))

    conexion.commit()
    conexion.close()


def eliminar_servicio(servicio_id):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM servicios WHERE id=?", (servicio_id,))

    conexion.commit()
    conexion.close()


# RESERVAS

def generar_codigo_turno(fecha):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM turnos WHERE fecha_turno=?
    """, (fecha,))

    cantidad = cursor.fetchone()[0]
    conexion.close()

    fecha_codigo = fecha.replace("-", "")
    return f"RES-{fecha_codigo}-{cantidad + 1:03d}"


def verificar_disponibilidad(fecha, hora, turno_excluir=None):
    conexion = get_connection()
    cursor = conexion.cursor()

    if turno_excluir:
        cursor.execute("""
            SELECT id FROM turnos
            WHERE fecha_turno=? AND hora=? AND id!=?
        """, (fecha, hora, turno_excluir))
    else:
        cursor.execute("""
            SELECT id FROM turnos
            WHERE fecha_turno=? AND hora=?
        """, (fecha, hora))

    ocupado = cursor.fetchone() is not None
    conexion.close()

    return not ocupado


def crear_turno(cliente_id, servicio_id, fecha, hora):
    if not verificar_disponibilidad(fecha, hora):
        return None

    codigo = generar_codigo_turno(fecha)

    conexion = get_connection()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            INSERT INTO turnos
            (cliente_id, servicio_id, fecha_turno, hora, codigo_turno)
            VALUES (?, ?, ?, ?, ?)
        """, (cliente_id, servicio_id, fecha, hora, codigo))

        conexion.commit()
        turno_id = cursor.lastrowid

    except sqlite3.IntegrityError:
        conexion.rollback()
        turno_id = None

    finally:
        conexion.close()

    return turno_id


def obtener_turnos():
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            t.id,
            t.codigo_turno,
            t.fecha_turno,
            t.hora,
            t.estado,
            c.nombre || ' ' || c.apellido AS cliente_nombre,
            s.nombre AS servicio_nombre,
            s.precio
        FROM turnos t
        INNER JOIN clientes c ON t.cliente_id=c.id
        INNER JOIN servicios s ON t.servicio_id=s.id
        ORDER BY t.fecha_turno, t.hora
    """)

    datos = cursor.fetchall()
    conexion.close()
    return datos


def obtener_turnos_hoy():
    hoy = datetime.now().strftime("%Y-%m-%d")

    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            t.id,
            t.codigo_turno,
            t.hora,
            t.estado,
            c.nombre || ' ' || c.apellido AS cliente_nombre,
            s.nombre AS servicio_nombre
        FROM turnos t
        INNER JOIN clientes c ON t.cliente_id=c.id
        INNER JOIN servicios s ON t.servicio_id=s.id
        WHERE t.fecha_turno=?
        ORDER BY t.hora
    """, (hoy,))

    datos = cursor.fetchall()
    conexion.close()
    return datos


def actualizar_turno(turno_id, estado):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE turnos SET estado=? WHERE id=?
    """, (estado, turno_id))

    conexion.commit()
    conexion.close()


def eliminar_turno(turno_id):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM turnos WHERE id=?", (turno_id,))

    conexion.commit()
    conexion.close()


def obtener_turnos_por_cliente(cliente_id):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            t.codigo_turno,
            t.fecha_turno,
            t.hora,
            t.estado,
            s.nombre AS servicio_nombre,
            s.precio
        FROM turnos t
        INNER JOIN servicios s ON t.servicio_id=s.id
        WHERE t.cliente_id=?
        ORDER BY t.fecha_turno DESC
    """, (cliente_id,))

    datos = cursor.fetchall()
    conexion.close()
    return datos
