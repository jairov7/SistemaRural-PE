# -*- coding: utf-8 -*-
"""Reportes de gestión. Cada tipo de reporte es una clase: se agregan nuevos sin tocar los existentes (OCP).

El cálculo usa funciones de orden superior (filter, map, reduce) y no modifica los datos recibidos.
"""
from abc import ABC, abstractmethod
from functools import reduce

from sistema_rural.excepciones import SaludError
from sistema_rural.repositorios.interfaces import LectorRepositorio


def contar_por(elementos, clave):
    """Cuenta elementos agrupándolos por una clave (reduce)."""
    return reduce(lambda acc, e: dict(acc, **{clave(e): acc.get(clave(e), 0) + 1}), elementos, {})


def en_periodo(citas, desde, hasta):
    return list(filter(lambda c: desde <= c.fecha_hora.date() <= hasta, citas))


def solo_atendidas(citas):
    return list(filter(lambda c: c.estado == "ATENDIDA", citas))


class Reporte(ABC):
    """Contrato (LSP): calcular() devuelve un diccionario {indicador: valor}."""

    NOMBRE = "Reporte"

    @abstractmethod
    def calcular(self, citas, desde, hasta):
        """Calcula los indicadores del periodo."""

    def generar(self, citas, desde, hasta):
        """Devuelve (texto, datos). Solo contiene totales: no identifica a los pacientes."""
        datos = self.calcular(citas, desde, hasta)
        lineas = ["REPORTE DE GESTIÓN SANITARIA - C.S. RURAL SANTA ROSA, CHUGUR",
                  "Tipo de reporte : " + self.NOMBRE,
                  "Periodo : " + desde.strftime("%d/%m/%Y") + " al " + hasta.strftime("%d/%m/%Y"),
                  "-" * 52]
        lineas += [k.ljust(42) + str(v).rjust(10) for k, v in datos.items()] or ["Sin registros en el periodo."]
        return "\n".join(lineas), datos


class ResumenGestion(Reporte):
    NOMBRE = "Resumen de gestión"

    def calcular(self, citas, desde, hasta):
        periodo = en_periodo(citas, desde, hasta)
        atendidas = solo_atendidas(periodo)
        return {"Citas en el periodo": len(periodo),
                "Atenciones realizadas": len(atendidas),
                "Pacientes distintos atendidos": len(set(map(lambda c: c.codigo_paciente, atendidas))),
                "Tasa de atención de citas (%)": round(len(atendidas) * 100 / len(periodo), 1) if periodo else 0.0}


class AtencionesPorServicio(Reporte):
    NOMBRE = "Atenciones por servicio"

    def calcular(self, citas, desde, hasta):
        return contar_por(solo_atendidas(en_periodo(citas, desde, hasta)), lambda c: c.servicio)


class CitasPorEstado(Reporte):
    NOMBRE = "Citas por estado"

    def calcular(self, citas, desde, hasta):
        return contar_por(en_periodo(citas, desde, hasta), lambda c: c.estado)


class ReporteService:
    """Orquesta los reportes. Solo necesita LEER citas (ISP) y recibe la lista de reportes (OCP/DIP)."""

    def __init__(self, citas: LectorRepositorio, reportes):
        self._citas = citas
        self._reportes = {r.NOMBRE: r for r in reportes}

    def tipos(self):
        return tuple(self._reportes)

    def generar(self, tipo, desde, hasta):
        if tipo not in self._reportes:
            raise SaludError("Seleccione un tipo de reporte válido.")
        if desde > hasta:
            raise SaludError("La fecha inicial no puede ser posterior a la final.")
        return self._reportes[tipo].generar(self._citas.listar(), desde, hasta)
