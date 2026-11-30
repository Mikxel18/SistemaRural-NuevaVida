"""Módulo lógico de atenciones médicas (RF-03).

Comprueba que exista el paciente, valida la fecha y los campos clínicos
obligatorios, guarda quién atendió y registra la acción en la bitácora.
También devuelve el historial ordenado que usa la ficha del paciente.
"""


from datetime import date

from ..reglas_comunes import ErrorNegocio, a_iso


class ServicioAtenciones:
    """Atenciones médicas asociadas a un paciente existente (RF-03)."""

    def __init__(self, bd, bitacora, pacientes):
        """Conecta las atenciones con pacientes, SQLite y la bitácora."""
        self.bd = bd
        self.bitacora = bitacora
        self.pacientes = pacientes

    def registrar(self, dni, datos, sesion):
        """Asocia la atención con un paciente existente, valida sus campos,
        guarda el profesional de la sesión y audita el registro.
        """
        sesion.exigir("atenciones")
        paciente = self.pacientes.obtener_por_dni(dni)
        fecha = a_iso(datos["fecha"], "La fecha de la atención")
        if fecha > date.today().isoformat():
            raise ErrorNegocio("La fecha de la atención no puede ser futura.")
        for clave, etiqueta in (("motivo", "Motivo de consulta"),
                                ("diagnostico", "Diagnóstico"),
                                ("tratamiento", "Tratamiento")):
            if not datos[clave].strip():
                raise ErrorNegocio(f"El campo «{etiqueta}» es obligatorio.")
        diagnostico = datos["diagnostico"].strip()
        diagnostico = diagnostico[:1].upper() + diagnostico[1:]
        self.bd.ejecutar(
            "INSERT INTO atenciones (paciente_id, fecha, motivo, "
            "diagnostico, tratamiento, profesional) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (paciente["id"], fecha, datos["motivo"].strip(), diagnostico,
             datos["tratamiento"].strip(), sesion.nombre),
        )
        self.bitacora.registrar(
            sesion.usuario, "REGISTRAR_ATENCION", paciente["dni"]
        )
        return paciente

    def historial(self, paciente_id):
        """Devuelve las atenciones de un paciente, de la más reciente a la
        más antigua.
        """
        return self.bd.consultar(
            "SELECT * FROM atenciones WHERE paciente_id = ? "
            "ORDER BY fecha DESC, id DESC", (paciente_id,)
        )
