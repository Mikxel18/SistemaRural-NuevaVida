"""Suite de pruebas automatizadas con unittest (Integridad, Seguridad y Reportes)."""

import os
import unittest
from datetime import date, timedelta

from sistema_medico.capa_datos.base_datos import BaseDatos
from sistema_medico.capa_negocio.servicios import Servicios
from sistema_medico.capa_negocio.seguridad_usuarios import Sesion
from sistema_medico.reglas_comunes import ErrorNegocio


class TestSistemaMedico(unittest.TestCase):

    def setUp(self):
        self.ruta_test = "test_nueva_vida.db"
        if os.path.exists(self.ruta_test):
            os.remove(self.ruta_test)
        self.bd = BaseDatos(self.ruta_test)
        self.servicios = Servicios(self.bd)
        self.sesion = Sesion(1, "sistema", "Sistema", "sistema")

    def tearDown(self):
        self.bd.cerrar()
        if os.path.exists(self.ruta_test):
            os.remove(self.ruta_test)

    def test_01_rechazo_dni_duplicado(self):
        datos = {
            "dni": "70000010", "apellidos": "Cordova", "nombres": "Milagros",
            "fecha_nacimiento": "08/06/2006", "sexo": "F",
            "direccion": "Santa Clotilde", "telefono": "998877663"
        }
        self.servicios.pacientes.registrar(datos, self.sesion)
        with self.assertRaises(ErrorNegocio):
            self.servicios.pacientes.registrar(datos, self.sesion)

    def test_02_rechazo_cita_superpuesta(self):
        datos = {
            "dni": "70000011", "apellidos": "Rios", "nombres": "Carlos",
            "fecha_nacimiento": "10/05/1995", "sexo": "M",
            "direccion": "Nueva Vida", "telefono": ""
        }
        self.servicios.pacientes.registrar(datos, self.sesion)
        manana = (date.today() + timedelta(days=1)).strftime("%d/%m/%Y")
        self.servicios.citas.programar("70000011", "Dr. Luis Pezo Vela", manana, "08:00", self.sesion)
        with self.assertRaises(ErrorNegocio):
            self.servicios.citas.programar("70000011", "Dr. Luis Pezo Vela", manana, "08:00", self.sesion)

    def test_03_seguridad_hash_pbkdf2(self):
        self.servicios.usuarios.crear("enfermera1", "Ana Torres", "asistencial", "ClaveSegura2026", self.sesion)
        fila = self.bd.consultar("SELECT sal, clave_hash FROM usuarios WHERE usuario = 'enfermera1'")[0]
        self.assertNotEqual(fila["clave_hash"], "ClaveSegura2026")
        sesion_ok = self.servicios.usuarios.autenticar("enfermera1", "ClaveSegura2026")
        self.assertEqual(sesion_ok.rol, "asistencial")
        with self.assertRaises(ErrorNegocio):
            self.servicios.usuarios.autenticar("enfermera1", "ClaveIncorrecta")

    def test_04_reporte_funcional_filter_map_reduce(self):
        datos = {
            "dni": "70000012", "apellidos": "Vela", "nombres": "Rosa",
            "fecha_nacimiento": "20/08/1988", "sexo": "F",
            "direccion": "Nueva Vida", "telefono": ""
        }
        self.servicios.pacientes.registrar(datos, self.sesion)
        hoy = date.today().strftime("%d/%m/%Y")
        self.servicios.atenciones.registrar("70000012", {
            "fecha": hoy, "motivo": "Fiebre", "diagnostico": "Malaria", "tratamiento": "Antipaludico"
        }, self.sesion)
        reporte = self.servicios.reportes.generar("semanal", hoy, self.sesion)
        self.assertEqual(reporte["total"], 1)
        self.assertEqual(reporte["por_diagnostico"]["Malaria"], 1)


if __name__ == "__main__":
    unittest.main()
