"""Entidades de dominio con herencia y encapsulamiento (POO)."""

from ..reglas_comunes import ErrorNegocio


class Persona:
    """Superclase que encapsula los atributos comunes de identificación."""

    def __init__(self, dni: str, nombres: str, apellidos: str):
        self.dni = dni
        self.__nombres = nombres.strip().upper()
        self.__apellidos = apellidos.strip().upper()

    @property
    def dni(self) -> str:
        return self.__dni

    @dni.setter
    def dni(self, valor: str):
        valor = (valor or "").strip()
        if not (valor.isdigit() and len(valor) == 8):
            raise ErrorNegocio("El DNI debe contener exactamente 8 dígitos numéricos.")
        self.__dni = valor

    @property
    def nombres(self) -> str:
        return self.__nombres

    @property
    def apellidos(self) -> str:
        return self.__apellidos

    @property
    def nombre_completo(self) -> str:
        return f"{self.__apellidos}, {self.__nombres}"


class Paciente(Persona):
    """Entidad clínica del paciente del C.S. Rural Nueva Vida."""

    def __init__(self, dni: str, nombres: str, apellidos: str,
                 fecha_nacimiento: str, sexo: str, direccion: str, telefono: str = ""):
        super().__init__(dni, nombres, apellidos)
        self.__fecha_nacimiento = fecha_nacimiento.strip()
        self.__sexo = sexo.strip().upper()
        self.__direccion = direccion.strip()
        self.__telefono = (telefono or "").strip()

    @property
    def fecha_nacimiento(self) -> str:
        return self.__fecha_nacimiento

    @property
    def sexo(self) -> str:
        return self.__sexo

    @property
    def direccion(self) -> str:
        return self.__direccion

    @property
    def telefono(self) -> str:
        return self.__telefono


class PersonalSalud(Persona):
    """Entidad que representa a un trabajador del establecimiento."""

    def __init__(self, dni: str, nombres: str, apellidos: str, usuario: str, rol: str):
        super().__init__(dni, nombres, apellidos)
        self.__usuario = usuario.strip().lower()
        self.__rol = rol.strip()

    @property
    def usuario(self) -> str:
        return self.__usuario

    @property
    def rol(self) -> str:
        return self.__rol
