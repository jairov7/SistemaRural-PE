# -*- coding: utf-8 -*-
"""Repositorio en memoria: sustituye al TXT sin cambiar los servicios (LSP y DIP)."""
from sistema_rural.repositorios.interfaces import Repositorio


class MemoriaRepositorio(Repositorio):
    def __init__(self):
        self._datos = {}

    def listar(self):
        return list(self._datos.values())

    def obtener(self, codigo):
        return self._datos.get(codigo)

    def guardar(self, entidad):
        self._datos[entidad.codigo] = entidad
