"""Punto de composición de servicios de la capa de negocio.

Construye una única instancia de cada módulo lógico y comparte entre ellos
la base de datos, la bitácora y el servicio de pacientes cuando corresponde.
La presentación recibe este contenedor para acceder a los casos de uso.
"""


from .seguridad_usuarios import Bitacora, ServicioUsuarios
from .pacientes import ServicioPacientes
from .citas import ServicioCitas
from .atenciones import ServicioAtenciones
from .reportes import ServicioReportes


class Servicios:
    """Contenedor que arma todos los servicios sobre una base de datos."""

    def __init__(self, bd):
        """Crea y conecta los servicios que la presentación utiliza durante
        la sesión.
        """
        self.bd = bd
        self.bitacora = Bitacora(bd)
        self.usuarios = ServicioUsuarios(bd, self.bitacora)
        self.pacientes = ServicioPacientes(bd, self.bitacora)
        self.citas = ServicioCitas(bd, self.bitacora, self.pacientes)
        self.atenciones = ServicioAtenciones(
            bd, self.bitacora, self.pacientes
        )
        self.reportes = ServicioReportes(bd, self.bitacora)
