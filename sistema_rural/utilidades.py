# -*- coding: utf-8 -*-
"""Funciones de apoyo para validar datos (sin dependencias de tkinter ni de archivos)."""
from datetime import datetime

from sistema_rural.excepciones import SaludError

SEPARADOR = "|"  # separador de campos de los archivos TXT


def leer_fecha(texto, formato="%d/%m/%Y"):
    """Convierte un texto en fecha. Lanza SaludError si el formato es incorrecto."""
    if not texto or not texto.strip():
        raise SaludError("Seleccione la fecha (y la hora, si se solicita) completa.")
    try:
        return datetime.strptime(texto.strip(), formato)
    except ValueError:
        raise SaludError("Fecha u hora con formato incorrecto (ejemplo: 25/11/2026 08:30).")


def sin_separador(valor, campo):
    """Impide que un texto contenga el separador del TXT o saltos de línea (romperían el archivo)."""
    valor = (valor or "").strip()
    if SEPARADOR in valor or "\n" in valor or "\r" in valor:
        raise SaludError("El campo «" + campo + "» no puede contener el símbolo « | » ni saltos de línea.")
    return valor


def obligatorio(valor, campo):
    """Texto obligatorio, sin separador."""
    valor = sin_separador(valor, campo)
    if not valor:
        raise SaludError("El campo «" + campo + "» es obligatorio.")
    return valor


def codigo_nuevo(prefijo, cantidad_existente):
    """Genera códigos correlativos: HC-0001, PS-0001, C-0001."""
    return prefijo + "-" + str(cantidad_existente + 1).zfill(4)
