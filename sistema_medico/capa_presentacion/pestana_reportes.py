"""Pantalla Tkinter para generar y exportar reportes de atención.

El usuario elige el periodo, la pestaña solicita el cálculo al servicio y
presenta los agrupamientos. La exportación abre el diálogo de archivo y
delega la escritura CSV al mismo módulo de negocio.
"""


import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from ..reglas_comunes import ErrorNegocio, de_iso, hoy_texto
from .utilidades_interfaz import (
    crear_tabla, manejar_errores, poner_texto, vaciar,
)


class PestanaReportes(ttk.Frame):
    """Reportes semanales o mensuales para la GERESA (RF-06)."""

    def __init__(self, padre, servicios, sesion):
        """Inicializa el estado del reporte y crea los controles de periodo,
        resumen y agrupamientos.
        """
        super().__init__(padre, padding=10)
        self.servicios = servicios
        self.sesion = sesion
        self.reporte = None
        marco = ttk.LabelFrame(self, text="Generar reporte", padding=8)
        marco.pack(fill="x")
        self.tipo = tk.StringVar(value="semanal")
        ttk.Radiobutton(marco, text="Semanal", value="semanal",
                        variable=self.tipo).pack(side="left", padx=4)
        ttk.Radiobutton(marco, text="Mensual", value="mensual",
                        variable=self.tipo).pack(side="left", padx=4)
        ttk.Label(marco, text="Fecha de referencia").pack(
            side="left", padx=(14, 4)
        )
        self.fecha = ttk.Entry(marco, width=14)
        self.fecha.pack(side="left")
        poner_texto(self.fecha, hoy_texto())
        ttk.Button(marco, text="Generar",
                   command=self.generar).pack(side="left", padx=8)
        self.boton_csv = ttk.Button(marco, text="Exportar a CSV",
                                    command=self.exportar)
        self.boton_csv.pack(side="left")
        self.boton_csv.state(["disabled"])
        self.resumen = ttk.Label(
            self, text="", font=("TkDefaultFont", 11, "bold")
        )
        self.resumen.pack(anchor="w", pady=10)
        paneles = ttk.Frame(self)
        paneles.pack(fill="both", expand=True)
        self.tabla_diag = self._panel(
            paneles, "Por diagnóstico", "Diagnóstico"
        )
        self.tabla_prof = self._panel(
            paneles, "Por profesional", "Profesional"
        )

    @staticmethod
    def _panel(padre, titulo, columna):
        """Crea una tabla secundaria para mostrar un agrupamiento del
        reporte.
        """
        marco = ttk.LabelFrame(padre, text=titulo, padding=6)
        marco.pack(side="left", fill="both", expand=True, padx=4)
        contenedor, tabla = crear_tabla(
            marco, [("nombre", columna, 230), ("n", "Atenciones", 80)],
            alto=14,
        )
        contenedor.pack(fill="both", expand=True)
        return tabla

    @manejar_errores
    def generar(self):
        """Solicita el cálculo, muestra totales y agrupamientos y habilita
        la exportación.
        """
        self.reporte = self.servicios.reportes.generar(
            self.tipo.get(), self.fecha.get(), self.sesion
        )
        r = self.reporte
        self.resumen.configure(
            text=f"Periodo {de_iso(r['desde'])} al {de_iso(r['hasta'])}: "
                 f"{r['total']} atenciones"
        )
        for tabla, clave in ((self.tabla_diag, "por_diagnostico"),
                             (self.tabla_prof, "por_profesional")):
            vaciar(tabla)
            for nombre, cantidad in self.servicios.reportes.ordenar(
                    r[clave]):
                tabla.insert("", "end", values=(nombre, cantidad))
        self.boton_csv.state(["!disabled"])

    @manejar_errores
    def exportar(self):
        """Solicita una ruta de archivo y delega al servicio la exportación
        a CSV.
        """
        if self.reporte is None:
            raise ErrorNegocio("Primero genere un reporte.")
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile=f"reporte_{self.reporte['desde']}.csv",
        )
        if ruta:
            self.servicios.reportes.exportar_csv(
                self.reporte, ruta, self.sesion
            )
            messagebox.showinfo("Reporte exportado",
                                "El archivo CSV se guardó correctamente.")
