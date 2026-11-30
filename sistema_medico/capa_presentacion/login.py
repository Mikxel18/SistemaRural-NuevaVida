"""Pantalla de inicio de sesión de la capa de presentación.

El formulario recopila usuario y contraseña y delega la autenticación al
módulo de seguridad. Si la credencial es válida, comunica la sesión a la
ventana principal mediante la función ``al_ingresar``.
"""


from tkinter import messagebox, ttk

from .utilidades_interfaz import manejar_errores


class PantallaLogin(ttk.Frame):
    """Inicio de sesión (RF-07)."""

    def __init__(self, padre, servicios, al_ingresar):
        """Construye los campos de acceso y conserva el servicio y la acción
        que abrirá la sesión.
        """
        super().__init__(padre, padding=30)
        self.servicios = servicios
        self.al_ingresar = al_ingresar
        ttk.Label(
            self, text="Centro de Salud Rural «Nueva Vida»",
            font=("TkDefaultFont", 16, "bold"),
        ).grid(row=0, column=0, columnspan=2, pady=(0, 4))
        ttk.Label(
            self, text="Sistema de registro clínico · Distrito de Napo"
        ).grid(row=1, column=0, columnspan=2, pady=(0, 20))
        ttk.Label(self, text="Usuario").grid(row=2, column=0, sticky="e")
        self.usuario = ttk.Entry(self, width=28)
        self.usuario.grid(row=2, column=1, padx=6, pady=5)
        ttk.Label(self, text="Contraseña").grid(row=3, column=0, sticky="e")
        self.clave = ttk.Entry(self, width=28, show="•")
        self.clave.grid(row=3, column=1, padx=6, pady=5)
        ttk.Button(
            self, text="Ingresar", command=self.ingresar
        ).grid(row=4, column=0, columnspan=2, pady=15)
        ttk.Label(
            self, foreground="gray",
            text="Los datos de salud son sensibles (Ley N.° 29733).",
        ).grid(row=5, column=0, columnspan=2)
        self.usuario.focus_set()
        self.usuario.bind("<Return>", lambda _e: self.clave.focus_set())
        self.clave.bind("<Return>", lambda _e: self.ingresar())

    @manejar_errores
    def ingresar(self):
        sesion = self.servicios.usuarios.autenticar(
            self.usuario.get(), self.clave.get()
        )
        self.al_ingresar(sesion)
