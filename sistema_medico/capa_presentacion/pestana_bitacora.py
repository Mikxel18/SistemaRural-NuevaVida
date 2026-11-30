"""Pantalla Tkinter para consultar el registro de auditoría.

La tabla presenta las acciones más recientes que devuelve ``Bitacora``.
Esta pestaña no modifica registros clínicos ni consulta información del
paciente.
"""


from tkinter import ttk

from .utilidades_interfaz import crear_tabla, vaciar


class PestanaBitacora(ttk.Frame):
    """Consulta de la bitácora de auditoría (jefatura)."""

    def __init__(self, padre, servicios, sesion):
        """Crea la tabla de auditoría y muestra los registros recientes."""
        super().__init__(padre, padding=10)
        self.servicios = servicios
        ttk.Button(self, text="Actualizar",
                   command=self.actualizar).pack(anchor="w")
        columnas = [("fecha", "Fecha y hora", 150),
                    ("usuario", "Usuario", 110),
                    ("accion", "Acción", 170),
                    ("detalle", "Detalle", 450)]
        contenedor, self.tabla = crear_tabla(self, columnas, alto=20)
        contenedor.pack(fill="both", expand=True, pady=6)
        self.actualizar()

    def actualizar(self):
        """Vuelve a consultar y mostrar las acciones recientes de auditoría."""
        vaciar(self.tabla)
        for b in self.servicios.bitacora.ultimos():
            self.tabla.insert("", "end", values=(
                b["fecha_hora"].replace("T", " "), b["usuario"],
                b["accion"], b["detalle"] or "",
            ))
