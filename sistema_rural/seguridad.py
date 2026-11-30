# -*- coding: utf-8 -*-
"""Protección del DNI (Ley N.° 29733): nunca se guarda en texto plano."""
import hashlib
import os
import secrets
from abc import ABC, abstractmethod

from sistema_rural.excepciones import SaludError


class ProtectorIdentidad(ABC):
    """Abstracción que usan los servicios para proteger un documento de identidad (DIP)."""

    @abstractmethod
    def hash(self, dni):
        """Devuelve el hash del documento."""

    @abstractmethod
    def mascara(self, dni):
        """Devuelve una versión enmascarada para mostrar en pantalla."""


class ProtectorDNI(ProtectorIdentidad):
    """Implementación con SHA-256 y una sal local."""

    def __init__(self, sal):
        self.__sal = sal  # atributo privado

    @staticmethod
    def _validar(dni):
        if not (dni.isdigit() and len(dni) == 8):
            raise SaludError("El DNI debe tener 8 dígitos numéricos.")

    def hash(self, dni):
        self._validar(dni)
        return hashlib.sha256((self.__sal + dni).encode("utf-8")).hexdigest()

    def mascara(self, dni):
        self._validar(dni)
        return "*****" + dni[-3:]

    @classmethod
    def desde_archivo(cls, ruta):
        """Lee la sal del archivo; si no existe, la crea con un valor aleatorio."""
        try:
            if not os.path.exists(ruta):
                os.makedirs(os.path.dirname(ruta), exist_ok=True)
                with open(ruta, "w", encoding="utf-8") as archivo:
                    archivo.write(secrets.token_hex(16))
            with open(ruta, encoding="utf-8") as archivo:
                return cls(archivo.read().strip())
        except OSError as error:
            raise SaludError("No se pudo acceder a la carpeta de datos: " + str(error))
