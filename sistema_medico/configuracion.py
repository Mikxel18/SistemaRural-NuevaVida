"""Configuración compartida por las tres capas.

Aquí se centralizan la ruta local de SQLite, los nombres visibles de los
roles, los permisos de cada rol y las etiquetas de estado de las citas.
Mantener estos valores en un solo módulo evita que las pantallas y los
servicios definan versiones distintas de las mismas reglas.
"""


import os


RUTA_BD = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "centro_salud.db"
)


ROLES = {
    "admision": "Personal de admisión",
    "asistencial": "Personal asistencial",
    "jefatura": "Jefatura del establecimiento",
    "geresa": "GERESA (actor externo)",
}


PERMISOS = {
    "admision": {
        "pacientes_consultar", "pacientes_registrar",
        "citas_ver", "citas_gestionar", "citas_estado",
    },
    "asistencial": {
        "pacientes_consultar", "citas_ver", "citas_estado", "atenciones",
    },
    "jefatura": {
        "pacientes_consultar", "citas_ver", "reportes",
        "usuarios", "bitacora",
    },
    # Actor externo: solo recibe reportes (datos agregados, sin fichas).
    "geresa": {"reportes"},
}


PERMISOS["sistema"] = set().union(*PERMISOS.values())


ESTADOS = {
    "pendiente": "Pendiente",
    "atendida": "Atendida",
    "no_asistio": "No asistió",
    "cancelada": "Cancelada",
}
