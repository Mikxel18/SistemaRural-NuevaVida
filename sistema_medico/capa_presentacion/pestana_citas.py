"""Pantalla Tkinter para gestionar citas y consultar la agenda.

Los botones representan eventos de usuario y llaman a ``ServicioCitas``.
La pestaña muestra los estados con sus etiquetas en español y deshabilita
acciones que el rol de la sesión no puede realizar.
"""


from tkinter import messagebox, ttk

from ..configuracion import ESTADOS
from ..reglas_comunes import ErrorNegocio, de_iso, hoy_texto
from .utilidades_interfaz import (
    crear_tabla, manejar_errores, poner_texto, vaciar,
)


class PestanaCitas(ttk.Frame):
    """Programación de citas y agenda diaria."""

    def __init__(self, padre, servicios, sesion):
        """Guarda los servicios y la sesión y dibuja el formulario y la
        agenda del día.
        """
        super().__init__(padre, padding=10)
        self.servicios = servicios
        self.sesion = sesion
        self._crear_formulario()
        self._crear_agenda()
        self.cargar_agenda()

    def _crear_formulario(self):
        """Dibuja los campos y asocia cada botón con una acción de cita y su
        permiso requerido.
        """
        marco = ttk.LabelFrame(self, text="Cita médica", padding=8)
        marco.pack(fill="x")
        ttk.Label(marco, text="DNI del paciente").grid(
            row=0, column=0, sticky="e", padx=4, pady=3
        )
        self.dni = ttk.Entry(marco, width=14)
        self.dni.grid(row=0, column=1, sticky="w", padx=4)
        ttk.Label(marco, text="Profesional").grid(
            row=0, column=2, sticky="e", padx=4
        )
        self.profesional = ttk.Combobox(
            marco, width=30, state="readonly",
            postcommand=self._cargar_profesionales,
        )
        self.profesional.grid(row=0, column=3, sticky="w", padx=4)
        ttk.Label(marco, text="Fecha (DD/MM/AAAA)").grid(
            row=1, column=0, sticky="e", padx=4, pady=3
        )
        self.fecha = ttk.Entry(marco, width=14)
        self.fecha.grid(row=1, column=1, sticky="w", padx=4)
        poner_texto(self.fecha, hoy_texto())
        ttk.Label(marco, text="Hora (HH:MM)").grid(
            row=1, column=2, sticky="e", padx=4
        )
        self.hora = ttk.Entry(marco, width=10)
        self.hora.grid(row=1, column=3, sticky="w", padx=4)
        botones = ttk.Frame(marco)
        botones.grid(row=2, column=0, columnspan=4, pady=(8, 0))
        acciones = (
            ("Programar", self.programar, "citas_gestionar"),
            ("Reprogramar selección", self.reprogramar, "citas_gestionar"),
            ("Cancelar selección", self.cancelar, "citas_gestionar"),
            ("Marcar atendida", lambda: self.estado("atendida"),
             "citas_estado"),
            ("Marcar no asistió", lambda: self.estado("no_asistio"),
             "citas_estado"),
        )
        for texto, comando, permiso in acciones:
            boton = ttk.Button(botones, text=texto, command=comando)
            boton.pack(side="left", padx=3)
            if not self.sesion.permite(permiso):
                boton.state(["disabled"])

    def _crear_agenda(self):
        """Dibuja el selector de fecha y la tabla donde se muestra la agenda
        del servicio.
        """
        marco = ttk.LabelFrame(self, text="Agenda diaria", padding=8)
        marco.pack(fill="both", expand=True, pady=(10, 0))
        barra = ttk.Frame(marco)
        barra.pack(fill="x")
        ttk.Label(barra, text="Fecha").pack(side="left")
        self.fecha_agenda = ttk.Entry(barra, width=14)
        self.fecha_agenda.pack(side="left", padx=6)
        poner_texto(self.fecha_agenda, hoy_texto())
        self.fecha_agenda.bind("<Return>", lambda _e: self.cargar_agenda())
        ttk.Button(barra, text="Ver agenda",
                   command=self.cargar_agenda).pack(side="left")
        columnas = [
            ("hora", "Hora", 70), ("paciente", "Paciente", 280),
            ("dni", "DNI", 90), ("profesional", "Profesional", 230),
            ("estado", "Estado", 100),
        ]
        contenedor, self.tabla = crear_tabla(marco, columnas, alto=12)
        contenedor.pack(fill="both", expand=True, pady=6)

    def _cargar_profesionales(self):
        """Actualiza la lista desplegable con el personal asistencial
        registrado.
        """
        self.profesional["values"] = self.servicios.usuarios.profesionales()

    def _cita_seleccionada(self):
        """Obtiene el identificador seleccionado o comunica que se debe
        elegir una cita.
        """
        seleccion = self.tabla.selection()
        if not seleccion:
            raise ErrorNegocio("Seleccione una cita de la agenda.")
        return int(seleccion[0])

    @manejar_errores
    def cargar_agenda(self):
        """Consulta el servicio y vuelve a dibujar las filas de la agenda
        diaria.
        """
        filas = self.servicios.citas.agenda(self.fecha_agenda.get())
        vaciar(self.tabla)
        for c in filas:
            self.tabla.insert("", "end", iid=str(c["id"]), values=(
                c["hora"], f"{c['apellidos']}, {c['nombres']}", c["dni"],
                c["profesional"], ESTADOS[c["estado"]],
            ))

    def _mostrar_fecha(self, fecha_iso):
        """Muestra la fecha devuelta por el servicio y vuelve a cargar esa
        agenda.
        """
        poner_texto(self.fecha_agenda, de_iso(fecha_iso))
        self.cargar_agenda()

    @manejar_errores
    def programar(self):
        """Recoge los campos del formulario, solicita programar y actualiza
        la agenda.
        """
        fecha = self.servicios.citas.programar(
            self.dni.get(), self.profesional.get(), self.fecha.get(),
            self.hora.get(), self.sesion,
        )
        messagebox.showinfo("Cita programada",
                            "La cita se programó correctamente.")
        self._mostrar_fecha(fecha)

    @manejar_errores
    def reprogramar(self):
        """Envía la cita seleccionada y los nuevos datos al servicio de
        citas.
        """
        fecha = self.servicios.citas.reprogramar(
            self._cita_seleccionada(), self.profesional.get(),
            self.fecha.get(), self.hora.get(), self.sesion,
        )
        messagebox.showinfo("Cita reprogramada",
                            "La cita se reprogramó correctamente.")
        self._mostrar_fecha(fecha)

    @manejar_errores
    def cancelar(self):
        """Pide confirmación antes de cancelar la cita seleccionada."""
        cita_id = self._cita_seleccionada()
        if messagebox.askyesno("Cancelar cita", "¿Cancelar la cita?"):
            self.servicios.citas.cancelar(cita_id, self.sesion)
            self.cargar_agenda()

    @manejar_errores
    def estado(self, nuevo_estado):
        """Envía al servicio el estado elegido para la cita seleccionada."""
        self.servicios.citas.cambiar_estado(
            self._cita_seleccionada(), nuevo_estado, self.sesion
        )
        self.cargar_agenda()
