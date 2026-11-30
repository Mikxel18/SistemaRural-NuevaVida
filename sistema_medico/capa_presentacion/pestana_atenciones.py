"""Pantalla Tkinter para registrar atenciones y ver su historial.

La búsqueda de DNI identifica al paciente y actualiza su historial visible.
Al guardar, el formulario entrega los datos al servicio; no valida ni escribe
directamente en la base de datos.
"""


import tkinter as tk
from tkinter import messagebox, ttk

from ..reglas_comunes import de_iso, hoy_texto
from .utilidades_interfaz import (
    crear_tabla, manejar_errores, poner_texto, vaciar,
)


class PestanaAtenciones(ttk.Frame):
    """Registro de atenciones médicas (RF-03)."""

    def __init__(self, padre, servicios, sesion):
        """Guarda los servicios y la sesión y prepara el formulario y el
        historial.
        """
        super().__init__(padre, padding=10)
        self.servicios = servicios
        self.sesion = sesion
        self._crear_formulario()
        self._crear_historial()

    def _crear_formulario(self):
        """Dibuja los campos de la atención y muestra el profesional
        correspondiente a la sesión.
        """
        marco = ttk.LabelFrame(self, text="Nueva atención", padding=8)
        marco.pack(fill="x")
        ttk.Label(marco, text="DNI del paciente").grid(
            row=0, column=0, sticky="e", padx=4, pady=3
        )
        self.dni = ttk.Entry(marco, width=14)
        self.dni.grid(row=0, column=1, sticky="w", padx=4)
        self.dni.bind("<Return>", lambda _e: self.cargar_paciente())
        ttk.Button(marco, text="Buscar paciente",
                   command=self.cargar_paciente).grid(row=0, column=2)
        self.nombre = ttk.Label(marco, text="", foreground="#1a5fb4")
        self.nombre.grid(row=0, column=3, sticky="w", padx=8)
        ttk.Label(marco, text="Fecha (DD/MM/AAAA)").grid(
            row=1, column=0, sticky="e", padx=4, pady=3
        )
        self.fecha = ttk.Entry(marco, width=14)
        self.fecha.grid(row=1, column=1, sticky="w", padx=4)
        poner_texto(self.fecha, hoy_texto())
        ttk.Label(marco, text="Profesional").grid(
            row=1, column=2, sticky="e", padx=4
        )
        ttk.Label(marco, text=self.sesion.nombre).grid(
            row=1, column=3, sticky="w", padx=8
        )
        ttk.Label(marco, text="Motivo de consulta").grid(
            row=2, column=0, sticky="e", padx=4, pady=3
        )
        self.motivo = ttk.Entry(marco, width=70)
        self.motivo.grid(row=2, column=1, columnspan=3, sticky="w", padx=4)
        ttk.Label(marco, text="Diagnóstico").grid(
            row=3, column=0, sticky="e", padx=4, pady=3
        )
        self.diagnostico = ttk.Entry(marco, width=70)
        self.diagnostico.grid(row=3, column=1, columnspan=3, sticky="w",
                              padx=4)
        ttk.Label(marco, text="Tratamiento").grid(
            row=4, column=0, sticky="ne", padx=4, pady=3
        )
        self.tratamiento = tk.Text(marco, width=68, height=3, wrap="word")
        self.tratamiento.grid(row=4, column=1, columnspan=3, sticky="w",
                              padx=4)
        ttk.Button(marco, text="Registrar atención",
                   command=self.registrar).grid(
            row=5, column=0, columnspan=4, pady=(8, 0)
        )

    def _crear_historial(self):
        """Crea la tabla de atenciones previas del paciente."""
        marco = ttk.LabelFrame(self, text="Historial del paciente",
                               padding=8)
        marco.pack(fill="both", expand=True, pady=(10, 0))
        columnas = [
            ("fecha", "Fecha", 90), ("motivo", "Motivo", 220),
            ("diagnostico", "Diagnóstico", 190),
            ("tratamiento", "Tratamiento", 250),
            ("profesional", "Profesional", 180),
        ]
        contenedor, self.tabla = crear_tabla(marco, columnas, alto=10)
        contenedor.pack(fill="both", expand=True)

    @manejar_errores
    def cargar_paciente(self):
        """Busca al paciente por DNI y actualiza el historial visible."""
        paciente = self.servicios.pacientes.obtener_por_dni(self.dni.get())
        self.nombre.configure(
            text=f"{paciente['apellidos']}, {paciente['nombres']}"
        )
        vaciar(self.tabla)
        for a in self.servicios.atenciones.historial(paciente["id"]):
            self.tabla.insert("", "end", values=(
                de_iso(a["fecha"]), a["motivo"], a["diagnostico"],
                a["tratamiento"], a["profesional"],
            ))

    @manejar_errores
    def registrar(self):
        """Recoge los campos clínicos, los envía al servicio y limpia el
        formulario tras guardar.
        """
        datos = {
            "fecha": self.fecha.get(),
            "motivo": self.motivo.get(),
            "diagnostico": self.diagnostico.get(),
            "tratamiento": self.tratamiento.get("1.0", "end"),
        }
        self.servicios.atenciones.registrar(
            self.dni.get(), datos, self.sesion
        )
        messagebox.showinfo("Atención registrada",
                            "La atención se registró correctamente.")
        for entrada in (self.motivo, self.diagnostico):
            entrada.delete(0, "end")
        self.tratamiento.delete("1.0", "end")
        self.cargar_paciente()
