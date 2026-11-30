# -*- coding: utf-8 -*-
"""Reglas de negocio de las citas y las atenciones.

Recibe solo lectores de pacientes y personal (ISP) y un repositorio completo de citas.
"""
from datetime import date

from sistema_rural.excepciones import SaludError
from sistema_rural.modelos.cita import Cita
from sistema_rural.repositorios.interfaces import LectorRepositorio, Repositorio
from sistema_rural.seguridad import ProtectorIdentidad
from sistema_rural.utilidades import codigo_nuevo


class CitaService:
    def __init__(self, citas: Repositorio, pacientes: LectorRepositorio,
                 personal: LectorRepositorio, protector: ProtectorIdentidad):
        self._citas, self._pacientes, self._personal, self._protector = citas, pacientes, personal, protector

    def programar_cita(self, dni, codigo_personal, fecha_hora, servicio):
        dni_hash = self._protector.hash(dni)
        paciente = next((p for p in self._pacientes.listar() if p.dni_hash == dni_hash), None)
        if paciente is None:
            raise SaludError("No existe un paciente con ese DNI.")
        if self._personal.obtener(codigo_personal) is None:
            raise SaludError("El profesional no existe.")
        if fecha_hora.date() < date.today():
            raise SaludError("No se puede programar una cita en una fecha pasada.")
        if any(c.codigo_personal == codigo_personal and c.fecha_hora == fecha_hora
               and c.estado != "CANCELADA" for c in self._citas.listar()):
            raise SaludError("El profesional ya tiene una cita en ese horario.")
        cita = Cita(codigo_nuevo(Cita.PREFIJO, len(self._citas.listar())), paciente.codigo,
                    codigo_personal, fecha_hora, servicio)
        self._citas.guardar(cita)
        return cita

    def actualizar_cita(self, codigo, nuevo_estado, motivo="", tratamiento=""):
        cita = self._citas.obtener(codigo)
        if cita is None:
            raise SaludError("La cita no existe.")
        cita.cambiar_estado(nuevo_estado, motivo, tratamiento)
        self._citas.guardar(cita)
        return cita

    def listar_citas(self):
        return self._citas.listar()
