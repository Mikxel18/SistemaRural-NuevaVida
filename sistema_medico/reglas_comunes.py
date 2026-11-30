"""Errores de negocio y conversiones comunes de fecha y hora.

La capa de negocio usa estas funciones para validar entradas sin depender
de Tkinter. La interfaz puede mostrar el mensaje de ``ErrorNegocio`` y los
servicios pueden reutilizar las mismas conversiones al guardar en SQLite.
"""


from datetime import date, datetime


class ErrorNegocio(Exception):
    """Error de validación o de regla de negocio, con mensaje claro."""


def a_iso(texto, campo="La fecha"):
    """Convierte DD/MM/AAAA a AAAA-MM-DD o lanza ErrorNegocio."""
    try:
        return datetime.strptime(texto.strip(), "%d/%m/%Y").date().isoformat()
    except ValueError:
        raise ErrorNegocio(
            f"{campo} no es válida. Use el formato DD/MM/AAAA."
        ) from None


def de_iso(texto_iso):
    """Convierte AAAA-MM-DD a DD/MM/AAAA para mostrarla al usuario."""
    return datetime.strptime(texto_iso, "%Y-%m-%d").strftime("%d/%m/%Y")


def normalizar_hora(texto):
    """Valida una hora HH:MM (24 horas) y la devuelve normalizada."""
    try:
        return datetime.strptime(texto.strip(), "%H:%M").strftime("%H:%M")
    except ValueError:
        raise ErrorNegocio(
            "La hora no es válida. Use el formato HH:MM (24 horas)."
        ) from None


def hoy_texto():
    """Fecha de hoy en formato DD/MM/AAAA."""
    return date.today().strftime("%d/%m/%Y")
