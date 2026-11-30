"""Acceso a datos local con SQLite (capa de datos, RD-02 y RD-03).

Este módulo define el esquema y concentra la conexión, las escrituras y las
consultas. Las otras capas reciben ``BaseDatos`` y no abren conexiones por
su cuenta; así el almacenamiento queda aislado de las reglas y de Tkinter.
"""


import sqlite3
from ..configuracion import RUTA_BD


ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT NOT NULL UNIQUE,
    nombre TEXT NOT NULL,
    rol TEXT NOT NULL,
    sal TEXT NOT NULL,
    clave_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pacientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dni TEXT NOT NULL UNIQUE,
    apellidos TEXT NOT NULL,
    nombres TEXT NOT NULL,
    fecha_nacimiento TEXT NOT NULL,
    sexo TEXT NOT NULL,
    direccion TEXT NOT NULL,
    telefono TEXT
);
CREATE INDEX IF NOT EXISTS ix_pacientes_apellidos
    ON pacientes (apellidos);
CREATE TABLE IF NOT EXISTS citas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id INTEGER NOT NULL REFERENCES pacientes (id),
    profesional TEXT NOT NULL,
    fecha TEXT NOT NULL,
    hora TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'pendiente'
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_cita_profesional
    ON citas (profesional, fecha, hora) WHERE estado <> 'cancelada';
CREATE TABLE IF NOT EXISTS atenciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id INTEGER NOT NULL REFERENCES pacientes (id),
    fecha TEXT NOT NULL,
    motivo TEXT NOT NULL,
    diagnostico TEXT NOT NULL,
    tratamiento TEXT NOT NULL,
    profesional TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_atenciones_paciente
    ON atenciones (paciente_id);
CREATE TABLE IF NOT EXISTS bitacora (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_hora TEXT NOT NULL,
    usuario TEXT NOT NULL,
    accion TEXT NOT NULL,
    detalle TEXT
);
"""


class BaseDatos:
    """Acceso a SQLite: único punto que conoce el motor de persistencia."""

    def __init__(self, ruta=RUTA_BD):
        """Abre o crea el archivo SQLite, activa las claves foráneas y
        aplica el esquema definido para el sistema.
        """
        # sqlite3.Row permite leer cada columna por nombre en los servicios.
        self.conexion = sqlite3.connect(ruta)
        self.conexion.row_factory = sqlite3.Row
        # SQLite no activa claves foráneas por defecto en cada conexión.
        self.conexion.execute("PRAGMA foreign_keys = ON")
        self.conexion.executescript(ESQUEMA)

    def ejecutar(self, sql, parametros=()):
        """Ejecuta una sentencia de escritura y confirma la transacción."""
        cursor = self.conexion.execute(sql, parametros)
        self.conexion.commit()
        return cursor

    def consultar(self, sql, parametros=()):
        """Ejecuta una consulta y devuelve todas las filas."""
        return self.conexion.execute(sql, parametros).fetchall()

    def cerrar(self):
        """Cierra la conexión local cuando termina la aplicación."""
        self.conexion.close()
