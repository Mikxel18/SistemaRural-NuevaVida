"""Ventana principal y navegación de la presentación Tkinter.

La aplicación inicia en el login y, tras autenticar, crea solo las pestañas
permitidas por la sesión. Cada pestaña recibe el contenedor de servicios y
la sesión para solicitar acciones en la capa de negocio.
"""


import tkinter as tk
from tkinter import ttk

from ..configuracion import ROLES
from .login import PantallaLogin
from .pestana_pacientes import PestanaPacientes
from .pestana_citas import PestanaCitas
from .pestana_atenciones import PestanaAtenciones
from .pestana_reportes import PestanaReportes
from .pestana_usuarios import PestanaUsuarios
from .pestana_bitacora import PestanaBitacora


class Aplicacion(tk.Tk):
    """Ventana principal: login y pestañas según el rol."""

    PESTANAS = (
        ("Pacientes", PestanaPacientes, "pacientes_consultar"),
        ("Citas", PestanaCitas, "citas_ver"),
        ("Atenciones", PestanaAtenciones, "atenciones"),
        ("Reportes", PestanaReportes, "reportes"),
        ("Usuarios", PestanaUsuarios, "usuarios"),
        ("Bitácora", PestanaBitacora, "bitacora"),
    )

    def __init__(self, servicios):
        """Configura la ventana principal y muestra el login como primera
        vista.
        """
        super().__init__()
        self.title("Registro clínico · C.S. Rural «Nueva Vida»")
        self.geometry("1020x700")
        self.minsize(900, 620)
        self.servicios = servicios
        ttk.Style(self).theme_use("clam")
        self.mostrar_login()

    def _limpiar(self):
        """Retira los controles de la pantalla actual antes de mostrar la
        siguiente vista.
        """
        for hijo in self.winfo_children():
            hijo.destroy()

    def mostrar_login(self):
        """Muestra el formulario de inicio de sesión."""
        self._limpiar()
        PantallaLogin(self, self.servicios, self.iniciar_sesion).pack(
            expand=True
        )

    def iniciar_sesion(self, sesion):
        """Construye el encabezado y solo agrega las pestañas que permite el
        rol autenticado.
        """
        self._limpiar()
        encabezado = ttk.Frame(self, padding=(10, 8))
        encabezado.pack(fill="x")
        ttk.Label(
            encabezado, font=("TkDefaultFont", 11, "bold"),
            text=f"{sesion.nombre} · {ROLES[sesion.rol]}",
        ).pack(side="left")
        ttk.Button(
            encabezado, text="Cerrar sesión",
            command=lambda: self.cerrar_sesion(sesion),
        ).pack(side="right")
        cuaderno = ttk.Notebook(self)
        cuaderno.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        # La pestaña solo se construye si el rol tiene su permiso asociado.
        for titulo, clase, permiso in self.PESTANAS:
            if sesion.permite(permiso):
                cuaderno.add(clase(cuaderno, self.servicios, sesion),
                             text=titulo)

    def cerrar_sesion(self, sesion):
        """Registra el cierre y vuelve al formulario de inicio de sesión."""
        self.servicios.bitacora.registrar(sesion.usuario, "CIERRE_SESION")
        self.mostrar_login()
