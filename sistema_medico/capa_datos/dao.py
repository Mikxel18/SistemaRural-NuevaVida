"""Patrón DAO (Data Access Object) para desacoplar consultas SQL."""

import sqlite3
from ..reglas_comunes import ErrorNegocio


class PacienteDAO:
    """Encapsula las operaciones de persistencia de pacientes en SQLite."""

    def __init__(self, bd):
        self.bd = bd

    def insertar(self, dni, apellidos, nombres, nacimiento, sexo, direccion, telefono):
        try:
            self.bd.ejecutar(
                "INSERT INTO pacientes (dni, apellidos, nombres, "
                "fecha_nacimiento, sexo, direccion, telefono) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (dni, apellidos, nombres, nacimiento, sexo, direccion, telefono),
            )
        except sqlite3.IntegrityError:
            raise ErrorNegocio(
                f"Ya existe un paciente registrado con el DNI {dni}."
            ) from None

    def buscar_por_dni(self, dni):
        filas = self.bd.consultar("SELECT * FROM pacientes WHERE dni = ?", (dni,))
        return filas if filas else None


class CitaDAO:
    """Encapsula el acceso a datos de citas médicas."""

    def __init__(self, bd):
        self.bd = bd

    def insertar(self, paciente_id, profesional, fecha, hora):
        try:
            return self.bd.ejecutar(
                "INSERT INTO citas (paciente_id, profesional, fecha, hora) "
                "VALUES (?, ?, ?, ?)",
                (paciente_id, profesional, fecha, hora),
            )
        except sqlite3.IntegrityError:
            raise ErrorNegocio(
                "El profesional ya tiene una cita en esa fecha y hora."
            ) from None
