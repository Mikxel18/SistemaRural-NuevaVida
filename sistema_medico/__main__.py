"""Arranque estructurado de la aplicación.

Este módulo compone la base SQLite, los servicios y la interfaz, prepara la
cuenta inicial y los ejemplos ficticios, y finalmente inicia el ciclo de
eventos de Tkinter. Se ejecuta con ``python -m sistema_medico``.
"""


from .capa_datos.base_datos import BaseDatos
from .capa_negocio.servicios import Servicios
from .capa_presentacion.aplicacion import Aplicacion
from .datos_ficticios import cargar_datos_ficticios
from .reglas_comunes import ErrorNegocio


def main():
    """Punto de entrada (paradigma estructurado)."""
    bd = BaseDatos()
    servicios = Servicios(bd)
    clave_inicial = servicios.usuarios.asegurar_inicial()
    if clave_inicial:
        print("Primer uso. Usuario: jefatura | Contraseña: "
              f"{clave_inicial}")
        print("Anótela y cámbiela desde la pestaña Usuarios.")
    try:
        servicios.usuarios.crear(
            "admin1", "Administrador", "jefatura", "Admin12345"
        )
    except ErrorNegocio:
        pass
    cargar_datos_ficticios(servicios)
    Aplicacion(servicios).mainloop()
    bd.cerrar()


if __name__ == "__main__":
    main()
