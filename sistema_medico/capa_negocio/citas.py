"""Módulo lógico de citas y agenda diaria (RF-04 y RF-05).

Este servicio valida profesional, fecha y hora, coordina programación,
reprogramación, cancelación y cambios de estado. SQLite también aplica el
índice único definido en la capa de datos para impedir citas superpuestas.
"""

import sqlite3
from datetime import date

from ..reglas_comunes import ErrorNegocio, a_iso, normalizar_hora


class ServicioCitas:
    """Citas sin superposición por profesional (RF-04, RF-05)."""

    MENSAJE_OCUPADO = (
        "El profesional ya tiene una cita en esa fecha y hora."
    )

    def __init__(self, bd, bitacora, pacientes):
        """Recibe los servicios compartidos para validar y guardar citas."""
        self.bd = bd
        self.bitacora = bitacora
        self.pacientes = pacientes

    @staticmethod
    def _validar(profesional, fecha_txt, hora_txt):
        """Verifica el profesional y convierte fecha y hora al formato
        normalizado que usa la base de datos.
        """
        if not profesional.strip():
            raise ErrorNegocio("Seleccione un profesional.")
        fecha = a_iso(fecha_txt, "La fecha de la cita")
        if fecha < date.today().isoformat():
            raise ErrorNegocio(
                "No se puede programar una cita en una fecha pasada."
            )
        return profesional.strip(), fecha, normalizar_hora(hora_txt)

    def _obtener(self, cita_id):
        """Recupera una cita existente o informa que debe seleccionarse una."""
        filas = self.bd.consultar(
            "SELECT * FROM citas WHERE id = ?", (cita_id,)
        )
        if not filas:
            raise ErrorNegocio("Seleccione una cita de la agenda.")
        return filas[0]

    def programar(self, dni, profesional, fecha_txt, hora_txt, sesion):
        """Comprueba permisos y paciente, valida los datos y registra la
        cita; SQLite rechaza una hora ya ocupada por el profesional.
        """
        sesion.exigir("citas_gestionar")
        paciente = self.pacientes.obtener_por_dni(dni)
        profesional, fecha, hora = self._validar(
            profesional, fecha_txt, hora_txt
        )
        try:
            cursor = self.bd.ejecutar(
                "INSERT INTO citas (paciente_id, profesional, fecha, hora) "
                "VALUES (?, ?, ?, ?)",
                (paciente["id"], profesional, fecha, hora),
            )
        except sqlite3.IntegrityError:
            raise ErrorNegocio(self.MENSAJE_OCUPADO) from None
        self.bitacora.registrar(
            sesion.usuario, "PROGRAMAR_CITA",
            f"cita {cursor.lastrowid}: {paciente['dni']} {fecha} {hora}",
        )
        return fecha

    def reprogramar(self, cita_id, profesional, fecha_txt, hora_txt,
                    sesion):
        """Cambia los datos de una cita pendiente y deja constancia de la
        modificación.
        """
        sesion.exigir("citas_gestionar")
        cita = self._obtener(cita_id)
        if cita["estado"] != "pendiente":
            raise ErrorNegocio("Solo se pueden reprogramar citas pendientes.")
        profesional, fecha, hora = self._validar(
            profesional, fecha_txt, hora_txt
        )
        try:
            self.bd.ejecutar(
                "UPDATE citas SET profesional = ?, fecha = ?, hora = ? "
                "WHERE id = ?", (profesional, fecha, hora, cita_id),
            )
        except sqlite3.IntegrityError:
            raise ErrorNegocio(self.MENSAJE_OCUPADO) from None
        self.bitacora.registrar(
            sesion.usuario, "REPROGRAMAR_CITA",
            f"cita {cita_id}: {fecha} {hora}",
        )
        return fecha

    def cancelar(self, cita_id, sesion):
        """Cancela una cita pendiente y registra la acción en la bitácora."""
        sesion.exigir("citas_gestionar")
        cita = self._obtener(cita_id)
        if cita["estado"] != "pendiente":
            raise ErrorNegocio("Solo se pueden cancelar citas pendientes.")
        self.bd.ejecutar(
            "UPDATE citas SET estado = 'cancelada' WHERE id = ?", (cita_id,)
        )
        self.bitacora.registrar(
            sesion.usuario, "CANCELAR_CITA", f"cita {cita_id}"
        )

    def cambiar_estado(self, cita_id, estado, sesion):
        """Marca una cita pendiente como atendida o no asistió (RF-05)."""
        sesion.exigir("citas_estado")
        if estado not in ("atendida", "no_asistio"):
            raise ErrorNegocio("Estado no válido.")
        cita = self._obtener(cita_id)
        if cita["estado"] != "pendiente":
            raise ErrorNegocio("Solo se actualizan citas pendientes.")
        self.bd.ejecutar(
            "UPDATE citas SET estado = ? WHERE id = ?", (estado, cita_id)
        )
        self.bitacora.registrar(
            sesion.usuario, "ESTADO_CITA", f"cita {cita_id}: {estado}"
        )

    def agenda(self, fecha_txt):
        """Agenda diaria de citas (RF-05)."""
        fecha = a_iso(fecha_txt, "La fecha de la agenda")
        return self.bd.consultar(
            "SELECT c.id, c.hora, c.estado, c.profesional, p.dni, "
            "p.apellidos, p.nombres FROM citas c "
            "JOIN pacientes p ON p.id = c.paciente_id "
            "WHERE c.fecha = ? ORDER BY c.hora, c.profesional", (fecha,)
        )
