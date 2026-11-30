# -*- coding: utf-8 -*-
"""Entidades de personas. Solo representan datos y validan sus propias reglas (SRP)."""
from abc import ABC, abstractmethod
from datetime import date

from sistema_rural.excepciones import SaludError
from sistema_rural.utilidades import obligatorio

CARGOS = ("Médico", "Obstetra", "Enfermería", "Odontólogo", "Técnico de enfermería")


class Persona(ABC):
    """Clase base. Contrato (LSP): detalle() devuelve siempre un texto no vacío."""

    PREFIJO = "P"
    CAMPOS = ("codigo", "dni_hash", "dni_mascara", "nombres", "apellidos")

    def __init__(self, codigo, dni_hash, dni_mascara, nombres, apellidos):
        self._codigo, self._dni_hash, self._dni_mascara = codigo, dni_hash, dni_mascara
        self.nombres = nombres  # usa el setter con validación
        self._apellidos = obligatorio(apellidos, "Apellidos")

    codigo = property(lambda self: self._codigo)
    dni_hash = property(lambda self: self._dni_hash)
    dni_mascara = property(lambda self: self._dni_mascara)
    nombre_completo = property(lambda self: self._nombres + " " + self._apellidos)

    @property
    def nombres(self):
        return self._nombres

    @nombres.setter
    def nombres(self, valor):
        self._nombres = obligatorio(valor, "Nombres")

    @abstractmethod
    def detalle(self):
        """Dato que distingue a cada tipo de persona."""

    def a_diccionario(self):
        return {campo: str(getattr(self, "_" + campo)) for campo in self.CAMPOS}

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(*[datos[campo] for campo in cls.CAMPOS])


class Paciente(Persona):
    PREFIJO = "HC"
    CAMPOS = Persona.CAMPOS + ("fecha_nacimiento",)

    def __init__(self, codigo, dni_hash, dni_mascara, nombres, apellidos, fecha_nacimiento):
        super().__init__(codigo, dni_hash, dni_mascara, nombres, apellidos)
        self._fecha_nacimiento = date.fromisoformat(str(fecha_nacimiento))
        if self._fecha_nacimiento > date.today():
            raise SaludError("La fecha de nacimiento no puede ser futura.")

    def detalle(self):
        hoy, nac = date.today(), self._fecha_nacimiento
        edad = hoy.year - nac.year - ((hoy.month, hoy.day) < (nac.month, nac.day))
        return str(edad) + " años"


class PersonalSalud(Persona):
    PREFIJO = "PS"
    CAMPOS = Persona.CAMPOS + ("cargo", "colegiatura")

    def __init__(self, codigo, dni_hash, dni_mascara, nombres, apellidos, cargo, colegiatura):
        super().__init__(codigo, dni_hash, dni_mascara, nombres, apellidos)
        self.cargo = cargo
        self._colegiatura = obligatorio(colegiatura, "Colegiatura")

    @property
    def cargo(self):
        return self._cargo

    @cargo.setter
    def cargo(self, valor):
        if valor not in CARGOS:
            raise SaludError("Seleccione un cargo válido.")
        self._cargo = valor

    def detalle(self):
        return self._cargo
