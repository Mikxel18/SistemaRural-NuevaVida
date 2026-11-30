"""Módulo lógico de pacientes (RF-01 y RF-02).

Centraliza la validación de los campos, el registro sin DNI duplicado, la
búsqueda por DNI o apellidos y la consulta de la ficha con su historial.
Los manejadores gráficos solo entregan los valores introducidos; las reglas
se aplican aquí antes de guardar o revelar información.
"""

import sqlite3
from datetime import date

from ..reglas_comunes import ErrorNegocio, a_iso


class ServicioPacientes:
    """Pacientes: registro sin duplicados, búsqueda y ficha (RF-01, RF-02)."""

    CAMPOS_OBLIGATORIOS = (
        ("apellidos", "Apellidos"),
        ("nombres", "Nombres"),
        ("direccion", "Comunidad o dirección"),
    )

    def __init__(self, bd, bitacora):
        """Prepara el acceso a datos y la auditoría de pacientes."""
        self.bd = bd
        self.bitacora = bitacora

    def _validar(self, datos):
        """Comprueba DNI, campos obligatorios, sexo, fecha de nacimiento y
        teléfono; devuelve los valores normalizados que se guardarán.
        """
        dni = datos["dni"].strip()
        # Se valida aquí y SQLite conserva la unicidad como última barrera.
        if not (dni.isdigit() and len(dni) == 8):
            raise ErrorNegocio("El DNI debe tener exactamente 8 dígitos.")
        for clave, etiqueta in self.CAMPOS_OBLIGATORIOS:
            if not datos[clave].strip():
                raise ErrorNegocio(
                    f"El campo «{etiqueta}» es obligatorio."
                )
        if datos["sexo"] not in ("M", "F"):
            raise ErrorNegocio("Seleccione el sexo (M o F).")
        nacimiento = a_iso(datos["fecha_nacimiento"],
                           "La fecha de nacimiento")
        if nacimiento > date.today().isoformat():
            raise ErrorNegocio(
                "La fecha de nacimiento no puede ser futura."
            )
        telefono = datos["telefono"].strip()
        if telefono and not (telefono.isdigit() and 6 <= len(telefono) <= 12):
            raise ErrorNegocio(
                "El teléfono debe tener entre 6 y 12 dígitos."
            )
        return dni, nacimiento, telefono

    def registrar(self, datos, sesion):
        """Exige el permiso de registro, aplica las validaciones y guarda al
        paciente. La restricción UNIQUE de SQLite evita duplicar el DNI.
        """
        sesion.exigir("pacientes_registrar")
        dni, nacimiento, telefono = self._validar(datos)
        try:
            self.bd.ejecutar(
                "INSERT INTO pacientes (dni, apellidos, nombres, "
                "fecha_nacimiento, sexo, direccion, telefono) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (dni, datos["apellidos"].strip().upper(),
                 datos["nombres"].strip().upper(), nacimiento,
                 datos["sexo"], datos["direccion"].strip(),
                 telefono or None),
            )
        except sqlite3.IntegrityError:
            raise ErrorNegocio(
                f"Ya existe un paciente registrado con el DNI {dni}."
            ) from None
        self.bitacora.registrar(sesion.usuario, "REGISTRAR_PACIENTE", dni)
        return dni

    def buscar(self, texto):
        """Busca por DNI exacto o por apellidos (RF-02)."""
        texto = texto.strip()
        if not texto:
            raise ErrorNegocio("Escriba un DNI o unos apellidos.")
        if texto.isdigit():
            return self.bd.consultar(
                "SELECT * FROM pacientes WHERE dni = ?", (texto,)
            )
        return self.bd.consultar(
            "SELECT * FROM pacientes WHERE apellidos LIKE ? "
            "ORDER BY apellidos, nombres LIMIT 200",
            (f"%{texto.upper()}%",),
        )

    def obtener_por_dni(self, dni):
        """Devuelve el paciente asociado al DNI o informa que debe
        registrarse.
        """
        filas = self.bd.consultar(
            "SELECT * FROM pacientes WHERE dni = ?", (dni.strip(),)
        )
        if not filas:
            raise ErrorNegocio(
                "No existe un paciente con ese DNI. Regístrelo primero."
            )
        return filas[0]

    def ficha(self, paciente_id, sesion):
        """Devuelve (paciente, historial) y deja constancia del acceso."""
        sesion.exigir("pacientes_consultar")
        filas = self.bd.consultar(
            "SELECT * FROM pacientes WHERE id = ?", (paciente_id,)
        )
        if not filas:
            raise ErrorNegocio("El paciente no existe.")
        historial = self.bd.consultar(
            "SELECT * FROM atenciones WHERE paciente_id = ? "
            "ORDER BY fecha DESC, id DESC", (paciente_id,)
        )
        self.bitacora.registrar(
            sesion.usuario, "CONSULTAR_FICHA", filas[0]["dni"]
        )
        return filas[0], historial
