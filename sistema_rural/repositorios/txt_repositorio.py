# -*- coding: utf-8 -*-
"""Persistencia en archivos TXT: un registro por línea, campos separados por « | »."""
import os

from sistema_rural.excepciones import SaludError
from sistema_rural.repositorios.interfaces import Repositorio
from sistema_rural.utilidades import SEPARADOR


class TxtRepositorio(Repositorio):
    """Guarda cualquier entidad que ofrezca CAMPOS, a_diccionario() y desde_diccionario()."""

    def __init__(self, ruta, clase):
        self._ruta, self._clase = ruta, clase
        self._datos = {}
        self._cargar()

    def _cargar(self):
        """Lee el archivo (si existe) y reconstruye los objetos en memoria."""
        if not os.path.exists(self._ruta):
            return
        try:
            with open(self._ruta, encoding="utf-8") as archivo:
                lineas = [linea.rstrip("\r\n") for linea in archivo if linea.strip()]
            for linea in lineas[1:]:  # la primera línea es el encabezado
                campos = linea.split(SEPARADOR)
                if len(campos) != len(self._clase.CAMPOS):
                    raise SaludError("línea con formato incorrecto")
                entidad = self._clase.desde_diccionario(dict(zip(self._clase.CAMPOS, campos)))
                self._datos[entidad.codigo] = entidad
        except (OSError, ValueError, KeyError, SaludError) as error:
            raise SaludError("El archivo " + os.path.basename(self._ruta) + " está dañado o no se pudo leer: " + str(error))

    def _escribir(self):
        """Escribe primero un temporal y luego lo reemplaza: evita archivos a medias."""
        try:
            os.makedirs(os.path.dirname(self._ruta) or ".", exist_ok=True)
            with open(self._ruta + ".tmp", "w", encoding="utf-8") as archivo:
                archivo.write(SEPARADOR.join(self._clase.CAMPOS) + "\n")
                for entidad in self._datos.values():
                    fila = entidad.a_diccionario()
                    archivo.write(SEPARADOR.join(fila[campo] for campo in self._clase.CAMPOS) + "\n")
            os.replace(self._ruta + ".tmp", self._ruta)
        except OSError as error:
            raise SaludError("No se pudo guardar " + os.path.basename(self._ruta) + ": " + str(error))

    def listar(self):
        return list(self._datos.values())

    def obtener(self, codigo):
        return self._datos.get(codigo)

    def guardar(self, entidad):
        self._datos[entidad.codigo] = entidad
        self._escribir()
