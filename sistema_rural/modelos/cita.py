# -*- coding: utf-8 -*-
"""Entidad Cita: controla su propio ciclo de vida (SRP)."""
from datetime import datetime

from sistema_rural.excepciones import SaludError
from sistema_rural.utilidades import obligatorio, sin_separador

SERVICIOS = ("Medicina general", "Obstetricia", "Enfermería", "Odontología", "Crecimiento y desarrollo")


class Cita:
    PREFIJO = "C"
    CAMPOS = ("codigo", "codigo_paciente", "codigo_personal", "fecha_hora", "servicio",
              "estado", "motivo", "tratamiento")
    PERMITIDO = {"PROGRAMADA": ("CONFIRMADA", "CANCELADA"),
                 "CONFIRMADA": ("ATENDIDA", "CANCELADA")}

    def __init__(self, codigo, codigo_paciente, codigo_personal, fecha_hora, servicio,
                 estado="PROGRAMADA", motivo="", tratamiento=""):
        if servicio not in SERVICIOS:
            raise SaludError("Seleccione un servicio válido.")
        self._codigo, self._codigo_paciente, self._codigo_personal = codigo, codigo_paciente, codigo_personal
        self._fecha_hora = datetime.fromisoformat(str(fecha_hora))
        self._servicio, self._estado = servicio, estado
        self._motivo = sin_separador(motivo, "Motivo de consulta")
        self._tratamiento = sin_separador(tratamiento, "Tratamiento")

    codigo = property(lambda self: self._codigo)
    codigo_paciente = property(lambda self: self._codigo_paciente)
    codigo_personal = property(lambda self: self._codigo_personal)
    fecha_hora = property(lambda self: self._fecha_hora)
    servicio = property(lambda self: self._servicio)
    estado = property(lambda self: self._estado)
    motivo = property(lambda self: self._motivo)
    tratamiento = property(lambda self: self._tratamiento)

    def cambiar_estado(self, nuevo, motivo="", tratamiento=""):
        """Aplica una transición permitida; al atender exige motivo y tratamiento."""
        if nuevo not in self.PERMITIDO.get(self._estado, ()):
            raise SaludError("No se puede pasar de " + self._estado + " a " + nuevo + ".")
        if nuevo == "ATENDIDA":
            motivo = obligatorio(motivo, "Motivo de consulta")
            tratamiento = obligatorio(tratamiento, "Tratamiento")
            self._motivo, self._tratamiento = motivo, tratamiento
        self._estado = nuevo

    def a_diccionario(self):
        return {campo: str(getattr(self, "_" + campo)) for campo in self.CAMPOS}

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(*[datos[campo] for campo in cls.CAMPOS])
