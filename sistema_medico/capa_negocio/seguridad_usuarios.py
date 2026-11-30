"""Módulo lógico de seguridad, usuarios, roles y auditoría (RF-07, RD-04).

La sesión responde qué puede hacer cada rol. ``ServicioUsuarios`` valida y
autentica cuentas, mientras ``Bitacora`` guarda las acciones relevantes.
Las contraseñas se almacenan como hash con sal; las pantallas nunca reciben
la clave guardada en SQLite.
"""


import hashlib
import hmac
import secrets
import sqlite3
from dataclasses import dataclass
from datetime import datetime

from ..configuracion import PERMISOS, ROLES
from ..reglas_comunes import ErrorNegocio


@dataclass(frozen=True)
class Sesion:
    """Usuario autenticado y sus permisos."""

    id: int
    usuario: str
    nombre: str
    rol: str

    def permite(self, permiso):
        """Indica si el rol de esta sesión incluye el permiso solicitado."""
        return permiso in PERMISOS.get(self.rol, set())

    def exigir(self, permiso):
        """Aplica la regla de acceso común: si falta el permiso, detiene la
        operación con un mensaje que la interfaz puede mostrar.
        """
        if not self.permite(permiso):
            raise ErrorNegocio("No tiene permiso para realizar esta acción.")


class Bitacora:
    """Registro de auditoría de accesos y modificaciones (RD-04)."""

    def __init__(self, bd):
        """Conecta la bitácora con el acceso de datos compartido."""
        self.bd = bd

    def registrar(self, usuario, accion, detalle=""):
        """Guarda quién realizó una acción, cuándo ocurrió y el detalle
        mínimo necesario para la auditoría.
        """
        self.bd.ejecutar(
            "INSERT INTO bitacora (fecha_hora, usuario, accion, detalle) "
            "VALUES (?, ?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"),
             usuario, accion, detalle),
        )

    def ultimos(self, limite=300):
        """Devuelve las acciones más recientes de auditoría."""
        return self.bd.consultar(
            "SELECT fecha_hora, usuario, accion, detalle FROM bitacora "
            "ORDER BY id DESC LIMIT ?", (limite,)
        )


class ServicioUsuarios:
    """Seguridad y usuarios: autenticación con contraseñas con hash y sal."""

    ITERACIONES = 200_000
    CLAVE_MINIMA = 8

    def __init__(self, bd, bitacora):
        """Recibe la base y la bitácora que usa para gestionar cuentas."""
        self.bd = bd
        self.bitacora = bitacora

    @classmethod
    def _derivar(cls, clave, sal_hex):
        # PBKDF2 aplica un hash lento y la sal aleatoria distingue cada cuenta.
        return hashlib.pbkdf2_hmac(
            "sha256", clave.encode("utf-8"), bytes.fromhex(sal_hex),
            cls.ITERACIONES,
        ).hex()

    def _validar_clave(self, clave):
        """Rechaza contraseñas que no alcanzan la longitud mínima definida."""
        if len(clave) < self.CLAVE_MINIMA:
            raise ErrorNegocio(
                f"La contraseña debe tener al menos {self.CLAVE_MINIMA} "
                "caracteres."
            )

    def crear(self, usuario, nombre, rol, clave, sesion=None):
        """Crea un usuario; ``sesion`` es None solo en la carga inicial."""
        if sesion is not None:
            sesion.exigir("usuarios")
        usuario = usuario.strip().lower()
        nombre = nombre.strip()
        if len(usuario) < 4 or not usuario.isalnum():
            raise ErrorNegocio(
                "El usuario debe tener al menos 4 letras o números, "
                "sin espacios."
            )
        if not nombre:
            raise ErrorNegocio("El nombre completo es obligatorio.")
        if rol not in ROLES:
            raise ErrorNegocio("Seleccione un rol válido.")
        self._validar_clave(clave)
        sal = secrets.token_hex(16)
        try:
            self.bd.ejecutar(
                "INSERT INTO usuarios (usuario, nombre, rol, sal, "
                "clave_hash) VALUES (?, ?, ?, ?, ?)",
                (usuario, nombre, rol, sal, self._derivar(clave, sal)),
            )
        except sqlite3.IntegrityError:
            raise ErrorNegocio(
                f"Ya existe el usuario «{usuario}»."
            ) from None
        actor = sesion.usuario if sesion else "sistema"
        self.bitacora.registrar(
            actor, "CREAR_USUARIO", f"{usuario} ({rol})"
        )

    def cambiar_clave(self, usuario_id, nueva_clave, sesion):
        """Valida la nueva clave y sustituye tanto la sal como el hash;
        nunca guarda la contraseña en texto plano.
        """
        sesion.exigir("usuarios")
        self._validar_clave(nueva_clave)
        sal = secrets.token_hex(16)
        cursor = self.bd.ejecutar(
            "UPDATE usuarios SET sal = ?, clave_hash = ? WHERE id = ?",
            (sal, self._derivar(nueva_clave, sal), usuario_id),
        )
        if cursor.rowcount == 0:
            raise ErrorNegocio("Seleccione un usuario de la lista.")
        self.bitacora.registrar(
            sesion.usuario, "CAMBIAR_CLAVE", f"usuario id {usuario_id}"
        )

    def autenticar(self, usuario, clave):
        """Devuelve una Sesion o lanza ErrorNegocio (RF-07, CE-05)."""
        usuario = usuario.strip().lower()
        filas = self.bd.consultar(
            "SELECT * FROM usuarios WHERE usuario = ?", (usuario,)
        )
        fila = filas[0] if filas else None
        # compare_digest reduce filtraciones por diferencias de tiempo.
        valido = fila is not None and hmac.compare_digest(
            self._derivar(clave, fila["sal"]), fila["clave_hash"]
        )
        if not valido:
            self.bitacora.registrar(
                usuario or "(vacío)", "ACCESO_FALLIDO", ""
            )
            raise ErrorNegocio("Usuario o contraseña incorrectos.")
        self.bitacora.registrar(usuario, "ACCESO", "")
        return Sesion(fila["id"], fila["usuario"], fila["nombre"],
                      fila["rol"])

    def listar(self):
        """Devuelve las cuentas visibles para la administración, sin hashes
        ni sales.
        """
        return self.bd.consultar(
            "SELECT id, usuario, nombre, rol FROM usuarios ORDER BY usuario"
        )

    def profesionales(self):
        """Nombres del personal asistencial, para agendar citas."""
        filas = self.bd.consultar(
            "SELECT nombre FROM usuarios WHERE rol = 'asistencial' "
            "ORDER BY nombre"
        )
        return [fila["nombre"] for fila in filas]

    def asegurar_inicial(self):
        """Crea el usuario de jefatura la primera vez. Devuelve la clave
        generada, o None si ya existían usuarios."""
        if self.listar():
            return None
        clave = "Jefatura" + secrets.token_hex(3)
        self.crear("jefatura", "Jefatura del establecimiento",
                   "jefatura", clave)
        return clave
