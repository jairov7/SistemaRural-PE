# -*- coding: utf-8 -*-
"""Reglas de negocio de pacientes y personal. Depende de abstracciones, no de archivos (DIP)."""
from sistema_rural.excepciones import SaludError
from sistema_rural.modelos.persona import Paciente, PersonalSalud
from sistema_rural.repositorios.interfaces import Repositorio
from sistema_rural.seguridad import ProtectorIdentidad
from sistema_rural.utilidades import codigo_nuevo


class PersonaService:
    def __init__(self, pacientes: Repositorio, personal: Repositorio, protector: ProtectorIdentidad):
        self._pacientes, self._personal, self._protector = pacientes, personal, protector

    def _registrar(self, repositorio, clase, dni, **datos):
        dni_hash = self._protector.hash(dni)  # valida el DNI
        if any(p.dni_hash == dni_hash for p in repositorio.listar()):
            raise SaludError("Ya existe una persona registrada con ese DNI.")
        persona = clase(codigo_nuevo(clase.PREFIJO, len(repositorio.listar())), dni_hash,
                        self._protector.mascara(dni), **datos)
        repositorio.guardar(persona)
        return persona

    def registrar_paciente(self, dni, nombres, apellidos, fecha_nacimiento):
        return self._registrar(self._pacientes, Paciente, dni, nombres=nombres,
                               apellidos=apellidos, fecha_nacimiento=fecha_nacimiento)

    def registrar_personal(self, dni, nombres, apellidos, cargo, colegiatura):
        return self._registrar(self._personal, PersonalSalud, dni, nombres=nombres,
                               apellidos=apellidos, cargo=cargo, colegiatura=colegiatura)

    def listar_pacientes(self):
        return self._pacientes.listar()

    def listar_personal(self):
        return self._personal.listar()

    def nombre(self, codigo):
        """Nombre completo de un paciente o profesional a partir de su código."""
        persona = self._pacientes.obtener(codigo) or self._personal.obtener(codigo)
        return persona.nombre_completo if persona else codigo
