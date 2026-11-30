"""Módulo lógico de reportes semanales y mensuales (RF-06).

Calcula el periodo solicitado, filtra las atenciones y agrupa los totales
por diagnóstico y profesional con ``filter``, ``map`` y ``reduce``. El mismo
resultado se muestra en pantalla o se exporta a CSV.
"""


import csv
import functools
from datetime import date, timedelta

from ..reglas_comunes import ErrorNegocio, a_iso, de_iso


def _acumular(conteo, valor):
    """Suma una ocurrencia de ``valor`` (función para ``reduce``)."""
    conteo[valor] = conteo.get(valor, 0) + 1
    return conteo


def contar(valores):
    """Cuenta ocurrencias con reduce (estilo funcional)."""
    return functools.reduce(_acumular, valores, {})


class ServicioReportes:
    """Reportes de atención por periodo, exportables a CSV (RF-06)."""

    def __init__(self, bd, bitacora):
        """Recibe el acceso de datos y la bitácora del sistema."""
        self.bd = bd
        self.bitacora = bitacora

    @staticmethod
    def rango(tipo, referencia_iso):
        """Devuelve (desde, hasta) ISO: semana lunes-domingo o mes."""
        ref = date.fromisoformat(referencia_iso)
        if tipo == "semanal":
            inicio = ref - timedelta(days=ref.weekday())
            fin = inicio + timedelta(days=6)
        else:
            inicio = ref.replace(day=1)
            fin = (inicio + timedelta(days=32)).replace(day=1) \
                - timedelta(days=1)
        return inicio.isoformat(), fin.isoformat()

    def generar(self, tipo, fecha_txt, sesion):
        """Filtra las atenciones del periodo, calcula el total y agrupa por
        diagnóstico y profesional; registra la generación del reporte.
        """
        sesion.exigir("reportes")
        if tipo not in ("semanal", "mensual"):
            raise ErrorNegocio("Seleccione el tipo de reporte.")
        desde, hasta = self.rango(
            tipo, a_iso(fecha_txt, "La fecha de referencia")
        )
        filas = self.bd.consultar(
            "SELECT fecha, diagnostico, profesional FROM atenciones"
        )
        # Se consultan solo las columnas del reporte; filter limita el periodo.
        del_periodo = list(
            filter(lambda f: desde <= f["fecha"] <= hasta, filas)
        )
        reporte = {
            "tipo": tipo,
            "desde": desde,
            "hasta": hasta,
            "total": functools.reduce(
                lambda total, _fila: total + 1, del_periodo, 0
            ),
            # map extrae cada categoría y reduce acumula sus frecuencias.
            "por_diagnostico": contar(
                map(lambda f: f["diagnostico"], del_periodo)
            ),
            "por_profesional": contar(
                map(lambda f: f["profesional"], del_periodo)
            ),
        }
        self.bitacora.registrar(
            sesion.usuario, "GENERAR_REPORTE", f"{tipo} {desde} a {hasta}"
        )
        return reporte

    @staticmethod
    def ordenar(conteo):
        """Pares (nombre, cantidad) de mayor a menor cantidad."""
        return sorted(conteo.items(), key=lambda par: (-par[1], par[0]))

    def exportar_csv(self, reporte, ruta, sesion):
        """Escribe en CSV el periodo, el total y ambos agrupamientos, y
        audita la exportación.
        """
        sesion.exigir("reportes")
        with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo, delimiter=";")
            escritor.writerow(["Reporte de atenciones", reporte["tipo"]])
            escritor.writerow(["Desde", de_iso(reporte["desde"])])
            escritor.writerow(["Hasta", de_iso(reporte["hasta"])])
            escritor.writerow(["Total de atenciones", reporte["total"]])
            escritor.writerow([])
            escritor.writerow(["Diagnóstico", "Atenciones"])
            escritor.writerows(self.ordenar(reporte["por_diagnostico"]))
            escritor.writerow([])
            escritor.writerow(["Profesional", "Atenciones"])
            escritor.writerows(self.ordenar(reporte["por_profesional"]))
        self.bitacora.registrar(sesion.usuario, "EXPORTAR_REPORTE", ruta)
