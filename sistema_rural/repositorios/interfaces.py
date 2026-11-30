# -*- coding: utf-8 -*-
"""Interfaces de almacenamiento. Pequeñas y separadas (ISP); los servicios dependen de ellas (DIP)."""
from abc import ABC, abstractmethod


class LectorRepositorio(ABC):
    """Solo consulta. Lo usan quienes no necesitan modificar datos (p. ej. los reportes)."""

    @abstractmethod
    def listar(self):
        """Devuelve la lista de entidades almacenadas."""

    @abstractmethod
    def obtener(self, codigo):
        """Devuelve la entidad con ese código o None si no existe."""


class EscritorRepositorio(ABC):
    """Solo escritura."""

    @abstractmethod
    def guardar(self, entidad):
        """Inserta o actualiza una entidad."""


class Repositorio(LectorRepositorio, EscritorRepositorio):
    """Repositorio completo: lectura y escritura."""
