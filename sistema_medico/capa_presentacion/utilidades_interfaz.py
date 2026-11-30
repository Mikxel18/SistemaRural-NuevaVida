"""Elementos reutilizables de la presentación Tkinter (RD-06).

Reúne el aviso uniforme de errores esperados, la tabla con desplazamiento y
pequeñas operaciones comunes sobre campos. No contiene reglas clínicas ni
acceso a SQLite.
"""


import functools
from tkinter import messagebox, ttk

from ..reglas_comunes import ErrorNegocio


def manejar_errores(metodo):
    """Muestra los ErrorNegocio como avisos en lugar de cerrar la app."""

    @functools.wraps(metodo)
    def envoltura(self, *args, **kwargs):
        try:
            return metodo(self, *args, **kwargs)
        # Solo se capturan errores esperados; otros fallos no se ocultan.
        except ErrorNegocio as error:
            messagebox.showwarning("Aviso", str(error))
        return None

    return envoltura


def crear_tabla(padre, columnas, alto=8):
    """Crea un Treeview con barra de desplazamiento.

    ``columnas`` es una lista de tuplas (id, título, ancho).
    Devuelve (marco, tabla).
    """
    marco = ttk.Frame(padre)
    tabla = ttk.Treeview(
        marco, columns=[c[0] for c in columnas], show="headings",
        height=alto, selectmode="browse",
    )
    for ident, titulo, ancho in columnas:
        tabla.heading(ident, text=titulo)
        tabla.column(ident, width=ancho, anchor="w")
    barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=barra.set)
    tabla.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")
    return marco, tabla


def vaciar(tabla):
    """Elimina todas las filas actuales de una tabla Treeview."""
    tabla.delete(*tabla.get_children())


def limpiar_campo(widget):
    """Borra el contenido de una entrada o de una lista desplegable."""
    if isinstance(widget, ttk.Combobox):
        widget.set("")
    else:
        widget.delete(0, "end")


def poner_texto(entrada, texto):
    """Reemplaza todo el contenido de una entrada por el texto indicado."""
    entrada.delete(0, "end")
    entrada.insert(0, texto)
