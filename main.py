# -*- coding: utf-8 -*-
"""SistemaRural-PE - Centro de Salud Rural «Santa Rosa» (Chugur, Cajamarca).

Raíz de composición: aquí (y solo aquí) se eligen las implementaciones concretas
y se inyectan en los servicios (principio de inversión de dependencias).
Requiere Python 3.8+. Ejecutar:  python main.py
"""
import os

from sistema_rural.excepciones import SaludError
from sistema_rural.modelos.cita import Cita
from sistema_rural.modelos.persona import Paciente, PersonalSalud
from sistema_rural.repositorios.txt_repositorio import TxtRepositorio
from sistema_rural.seguridad import ProtectorDNI
from sistema_rural.servicios.citas_service import CitaService
from sistema_rural.servicios.personas_service import PersonaService
from sistema_rural.servicios.reportes import (AtencionesPorServicio, CitasPorEstado,
                                              ReporteService, ResumenGestion)
from sistema_rural.vistas.ventana_principal import VentanaPrincipal

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos")


def construir_aplicacion(carpeta=CARPETA):
    protector = ProtectorDNI.desde_archivo(os.path.join(carpeta, "sal.key"))
    pacientes = TxtRepositorio(os.path.join(carpeta, "pacientes.txt"), Paciente)
    personal = TxtRepositorio(os.path.join(carpeta, "personal.txt"), PersonalSalud)
    citas = TxtRepositorio(os.path.join(carpeta, "citas.txt"), Cita)
    personas = PersonaService(pacientes, personal, protector)
    servicio_citas = CitaService(citas, pacientes, personal, protector)
    reportes = ReporteService(citas, [ResumenGestion(), AtencionesPorServicio(), CitasPorEstado()])
    return VentanaPrincipal(personas, servicio_citas, reportes)


if __name__ == "__main__":
    try:
        construir_aplicacion().iniciar()
    except SaludError as error:
        print("Error al iniciar:", error)
