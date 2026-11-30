"""Pantalla Tkinter de administración de usuarios para jefatura.

Permite crear cuentas y cambiar la contraseña de la cuenta seleccionada.
Los controles recogen los valores y el servicio de seguridad aplica las
validaciones y registra las modificaciones en la bitácora.
"""


from tkinter import messagebox, simpledialog, ttk

from ..configuracion import ROLES
from ..reglas_comunes import ErrorNegocio
from .utilidades_interfaz import (
    crear_tabla, limpiar_campo, manejar_errores, vaciar,
)


class PestanaUsuarios(ttk.Frame):
    """Administración de usuarios y roles (jefatura)."""

    def __init__(self, padre, servicios, sesion):
        """Prepara los controles para crear usuarios, cambiar claves y
        consultar las cuentas existentes.
        """
        super().__init__(padre, padding=10)
        self.servicios = servicios
        self.sesion = sesion
        marco = ttk.LabelFrame(self, text="Nuevo usuario", padding=8)
        marco.pack(fill="x")
        self.campos = {}
        etiquetas = (("usuario", "Usuario"), ("nombre", "Nombre completo"),
                     ("rol", "Rol"), ("clave", "Contraseña"))
        for indice, (clave, texto) in enumerate(etiquetas):
            fila, columna = divmod(indice, 2)
            ttk.Label(marco, text=texto).grid(
                row=fila, column=columna * 2, sticky="e", padx=4, pady=3
            )
            if clave == "rol":
                widget = ttk.Combobox(
                    marco, values=list(ROLES), state="readonly", width=28
                )
            else:
                widget = ttk.Entry(
                    marco, width=30, show="•" if clave == "clave" else ""
                )
            widget.grid(row=fila, column=columna * 2 + 1, sticky="w",
                        padx=4)
            self.campos[clave] = widget
        botones = ttk.Frame(marco)
        botones.grid(row=2, column=0, columnspan=4, pady=(6, 0))
        ttk.Button(botones, text="Crear usuario",
                   command=self.crear).pack(side="left", padx=4)
        ttk.Button(botones, text="Cambiar contraseña del seleccionado",
                   command=self.cambiar_clave).pack(side="left", padx=4)
        columnas = [("usuario", "Usuario", 140),
                    ("nombre", "Nombre completo", 300),
                    ("rol", "Rol", 220)]
        contenedor, self.tabla = crear_tabla(self, columnas, alto=14)
        contenedor.pack(fill="both", expand=True, pady=(10, 0))
        self.actualizar()

    def actualizar(self):
        """Recarga la tabla de usuarios sin exponer información de
        autenticación.
        """
        vaciar(self.tabla)
        for u in self.servicios.usuarios.listar():
            self.tabla.insert("", "end", iid=str(u["id"]), values=(
                u["usuario"], u["nombre"], ROLES[u["rol"]],
            ))

    @manejar_errores
    def crear(self):
        """Envía los datos del formulario al servicio y actualiza la lista
        si se creó la cuenta.
        """
        valores = {c: w.get() for c, w in self.campos.items()}
        self.servicios.usuarios.crear(
            valores["usuario"], valores["nombre"], valores["rol"],
            valores["clave"], self.sesion,
        )
        for widget in self.campos.values():
            limpiar_campo(widget)
        self.actualizar()
        messagebox.showinfo("Usuario creado",
                            "El usuario se creó correctamente.")

    @manejar_errores
    def cambiar_clave(self):
        """Solicita una nueva clave y la asigna al usuario seleccionado."""
        seleccion = self.tabla.selection()
        if not seleccion:
            raise ErrorNegocio("Seleccione un usuario de la lista.")
        nueva = simpledialog.askstring(
            "Cambiar contraseña", "Nueva contraseña (mínimo 8 caracteres):",
            show="•", parent=self,
        )
        if nueva is not None:
            self.servicios.usuarios.cambiar_clave(
                int(seleccion[0]), nueva, self.sesion
            )
            messagebox.showinfo("Contraseña cambiada",
                                "La contraseña se actualizó.")
