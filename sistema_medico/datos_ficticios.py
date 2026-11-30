"""Carga las cuentas y los registros ficticios usados en la demostración.

Los ejemplos se insertan únicamente si corresponde y se crean a través de
los mismos servicios que usa la interfaz, de modo que respeten las reglas de
validación. No deben reemplazarse por datos de pacientes reales (RD-05).
"""


from datetime import date, timedelta

from .capa_negocio.seguridad_usuarios import Sesion
from .reglas_comunes import ErrorNegocio


def cargar_datos_ficticios(servicios):
    """Asegura los usuarios de prueba y, si la base está vacía, carga
    pacientes, atenciones y citas FICTICIOS."""
    sistema = Sesion(0, "sistema", "Sistema", "sistema")
    for usuario, nombre, rol, clave in (
        ("admision1", "Marta Ríos Tuanama", "admision", "Admision2026"),
        ("medico1", "Dr. Luis Pezo Vela", "asistencial", "Medico2026"),
        ("obstetra1", "Obst. Rosa Díaz Pinedo", "asistencial",
         "Obstetra2026"),
        ("geresa1", "GERESA Loreto", "geresa", "Geresa2026"),
    ):
        try:
            servicios.usuarios.crear(usuario, nombre, rol, clave, sistema)
        except ErrorNegocio:
            pass
    # La comprobación evita mezclar ejemplos con los registros existentes.
    if servicios.bd.consultar("SELECT 1 FROM pacientes LIMIT 1"):
        return  # ya hay datos: no duplicar pacientes ni atenciones
    pacientes = (
        ("70000001", "Vásquez Tapullima", "Juan Carlos", "M"),
        ("70000002", "Ushiñahua Pérez", "María Elena", "F"),
        ("70000003", "Shahuano Ruiz", "Pedro", "M"),
        ("70000004", "Tuanama Cachique", "Rosa Isabel", "F"),
        ("70000005", "Mozombite Vela", "Luis Alberto", "M"),
    )
    for dni, apellidos, nombres, sexo in pacientes:
        try:
            servicios.pacientes.registrar({
                "dni": dni, "apellidos": apellidos, "nombres": nombres,
                "fecha_nacimiento": "15/03/1990", "sexo": sexo,
                "direccion": "Nueva Vida, Napo", "telefono": "",
            }, sistema)
        except ErrorNegocio:
            pass
    medico = Sesion(0, "medico1", "Dr. Luis Pezo Vela", "asistencial")
    obstetra = Sesion(0, "obstetra1", "Obst. Rosa Díaz Pinedo",
                      "asistencial")
    diagnosticos = ("Infección respiratoria aguda", "Parasitosis",
                    "Control prenatal", "Diarrea aguda")
    for indice, (dni, *_resto) in enumerate(pacientes):
        profesional = obstetra if indice % 2 else medico
        dias = date.today() - timedelta(days=indice * 2)
        try:
            servicios.atenciones.registrar(dni, {
                "fecha": dias.strftime("%d/%m/%Y"),
                "motivo": "Consulta de rutina",
                "diagnostico": diagnosticos[indice % len(diagnosticos)],
                "tratamiento": "Según indicación médica",
            }, profesional)
        except ErrorNegocio:
            pass
    manana = (date.today() + timedelta(days=1)).strftime("%d/%m/%Y")
    for hora, (dni, *_resto) in zip(("08:00", "08:30", "09:00"), pacientes):
        try:
            servicios.citas.programar(
                dni, "Dr. Luis Pezo Vela", manana, hora, sistema
            )
        except ErrorNegocio:
            pass
