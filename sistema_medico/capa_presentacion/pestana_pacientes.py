"""Pantalla Tkinter para registrar, buscar y consultar pacientes.

Los campos y la tabla pertenecen a la interfaz; todas las reglas se delegan
en ``ServicioPacientes``. La selección de una fila solicita la ficha y el
historial, y la interfaz los presenta en un área de texto de solo lectura.
"""


import tkinter as tk
from tkinter import messagebox, ttk

from ..reglas_comunes import de_iso
from .utilidades_interfaz import (
    crear_tabla, limpiar_campo, manejar_errores, poner_texto, vaciar,
)


class PestanaPacientes(ttk.Frame):
    """Registro y búsqueda de pacientes, con ficha e historial."""

    CAMPOS = (
        ("dni", "DNI"),
        ("apellidos", "Apellidos"),
        ("nombres", "Nombres"),
        ("fecha_nacimiento", "Nacimiento (DD/MM/AAAA)"),
        ("sexo", "Sexo"),
        ("direccion", "Comunidad o dirección"),
        ("telefono", "Teléfono"),
    )

    def __init__(self, padre, servicios, sesion):
        """Guarda los servicios y la sesión actual y prepara el formulario,
        la búsqueda y el área de ficha.
        """
        super().__init__(padre, padding=10)
        self.servicios = servicios
        self.sesion = sesion
        self._crear_formulario()
        self._crear_busqueda()

    def _crear_formulario(self):
        """Dibuja los campos de registro y deshabilita el botón si el rol no
        tiene permiso para registrar.
        """
        marco = ttk.LabelFrame(self, text="Registrar paciente", padding=8)
        marco.pack(fill="x")
        self.campos = {}
        for indice, (clave, texto) in enumerate(self.CAMPOS):
            fila, columna = divmod(indice, 2)
            ttk.Label(marco, text=texto).grid(
                row=fila, column=columna * 2, sticky="e", padx=4, pady=3
            )
            if clave == "sexo":
                widget = ttk.Combobox(
                    marco, values=("M", "F"), state="readonly", width=6
                )
            else:
                widget = ttk.Entry(marco, width=32)
            widget.grid(row=fila, column=columna * 2 + 1, sticky="w",
                        padx=4, pady=3)
            self.campos[clave] = widget
        botones = ttk.Frame(marco)
        botones.grid(row=4, column=0, columnspan=4, pady=(6, 0))
        registrar = ttk.Button(
            botones, text="Registrar paciente", command=self.registrar
        )
        registrar.pack(side="left", padx=4)
        if not self.sesion.permite("pacientes_registrar"):
            registrar.state(["disabled"])
        ttk.Button(botones, text="Limpiar", command=self.limpiar).pack(
            side="left", padx=4
        )

    def _crear_busqueda(self):
        """Dibuja la búsqueda, la tabla de resultados y la ficha de solo
        lectura que se actualiza al seleccionar un paciente.
        """
        marco = ttk.LabelFrame(
            self, text="Buscar paciente (DNI o apellidos)", padding=8
        )
        marco.pack(fill="both", expand=True, pady=(10, 0))
        barra = ttk.Frame(marco)
        barra.pack(fill="x")
        self.busqueda = ttk.Entry(barra, width=30)
        self.busqueda.pack(side="left", padx=(0, 6))
        self.busqueda.bind("<Return>", lambda _e: self.buscar())
        ttk.Button(barra, text="Buscar", command=self.buscar).pack(
            side="left"
        )
        columnas = [
            ("dni", "DNI", 80), ("apellidos", "Apellidos", 170),
            ("nombres", "Nombres", 150), ("nacimiento", "Nacimiento", 90),
            ("sexo", "Sexo", 45), ("direccion", "Comunidad", 190),
            ("telefono", "Teléfono", 90),
        ]
        contenedor, self.tabla = crear_tabla(marco, columnas, alto=6)
        contenedor.pack(fill="both", expand=True, pady=6)
        self.tabla.bind("<<TreeviewSelect>>", self.mostrar_ficha)
        ttk.Label(marco, text="Ficha e historial de atenciones").pack(
            anchor="w"
        )
        self.ficha = tk.Text(marco, height=9, state="disabled", wrap="word")
        self.ficha.pack(fill="both", expand=True)

    def limpiar(self):
        """Vacía los controles del formulario de registro."""
        for widget in self.campos.values():
            limpiar_campo(widget)

    @manejar_errores
    def registrar(self):
        """Recoge el formulario y delega la validación y el guardado al
        servicio de pacientes.
        """
        datos = {clave: w.get() for clave, w in self.campos.items()}
        dni = self.servicios.pacientes.registrar(datos, self.sesion)
        messagebox.showinfo(
            "Paciente registrado", "El paciente se registró correctamente."
        )
        self.limpiar()
        poner_texto(self.busqueda, dni)
        self.buscar()

    @manejar_errores
    def buscar(self):
        """Actualiza la tabla con los resultados de la búsqueda y limpia la
        ficha anterior.
        """
        resultados = self.servicios.pacientes.buscar(self.busqueda.get())
        vaciar(self.tabla)
        self._escribir_ficha("")
        for p in resultados:
            self.tabla.insert("", "end", iid=str(p["id"]), values=(
                p["dni"], p["apellidos"], p["nombres"],
                de_iso(p["fecha_nacimiento"]), p["sexo"], p["direccion"],
                p["telefono"] or "",
            ))
        if not resultados:
            messagebox.showinfo("Sin resultados",
                                "No se encontraron pacientes.")

    def _escribir_ficha(self, texto):
        """Reemplaza el texto de la ficha y vuelve a dejar el control como
        solo lectura.
        """
        self.ficha.configure(state="normal")
        self.ficha.delete("1.0", "end")
        self.ficha.insert("1.0", texto)
        self.ficha.configure(state="disabled")

    @manejar_errores
    def mostrar_ficha(self, _evento=None):
        """Al seleccionar una fila, solicita la ficha autorizada y la
        presenta junto con el historial.
        """
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        paciente, historial = self.servicios.pacientes.ficha(
            int(seleccion[0]), self.sesion
        )
        lineas = [
            f"{paciente['apellidos']}, {paciente['nombres']}  "
            f"(DNI {paciente['dni']})",
            f"Nacimiento: {de_iso(paciente['fecha_nacimiento'])}   "
            f"Sexo: {paciente['sexo']}",
            f"Comunidad: {paciente['direccion']}   "
            f"Teléfono: {paciente['telefono'] or '-'}",
            "",
            f"Historial de atenciones ({len(historial)}):",
        ]
        for a in historial:
            lineas.append(
                f"- {de_iso(a['fecha'])} | {a['motivo']} | "
                f"Dx: {a['diagnostico']} | Tto: {a['tratamiento']} | "
                f"{a['profesional']}"
            )
        self._escribir_ficha("\n".join(lineas))
