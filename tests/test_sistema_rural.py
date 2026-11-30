# -*- coding: utf-8 -*-
"""Pruebas automatizadas de SistemaRural-PE (ejecutar con: pytest -v)."""
from datetime import date, datetime, timedelta

import pytest

from sistema_rural.excepciones import SaludError
from sistema_rural.modelos.cita import Cita
from sistema_rural.modelos.persona import Paciente, PersonalSalud, Persona
from sistema_rural.repositorios.interfaces import EscritorRepositorio, LectorRepositorio, Repositorio
from sistema_rural.repositorios.memoria_repositorio import MemoriaRepositorio
from sistema_rural.repositorios.txt_repositorio import TxtRepositorio
from sistema_rural.seguridad import ProtectorDNI
from sistema_rural.servicios.citas_service import CitaService
from sistema_rural.servicios.personas_service import PersonaService
from sistema_rural.servicios.reportes import (AtencionesPorServicio, CitasPorEstado, Reporte,
                                              ReporteService, ResumenGestion)
from sistema_rural.utilidades import leer_fecha


def manana(hora=9):
    return (datetime.now() + timedelta(days=1)).replace(hour=hora, minute=0, second=0, microsecond=0)


def construir(repos):
    """Arma los servicios con los repositorios recibidos (inyección de dependencias)."""
    pacientes, personal, citas = repos
    protector = ProtectorDNI("sal-de-prueba")
    personas = PersonaService(pacientes, personal, protector)
    servicio_citas = CitaService(citas, pacientes, personal, protector)
    reportes = ReporteService(citas, [ResumenGestion(), AtencionesPorServicio(), CitasPorEstado()])
    personas.registrar_paciente("12345678", "Juan", "Prueba", date(1990, 5, 20))
    personas.registrar_personal("87654321", "Ana", "Prueba", "Médico", "CMP-00001")
    return personas, servicio_citas, reportes


def repos_txt(carpeta):
    return (TxtRepositorio(str(carpeta / "pacientes.txt"), Paciente),
            TxtRepositorio(str(carpeta / "personal.txt"), PersonalSalud),
            TxtRepositorio(str(carpeta / "citas.txt"), Cita))


@pytest.fixture
def sistema(tmp_path):
    return construir(repos_txt(tmp_path))


def atender(citas, hora):
    cita = citas.programar_cita("12345678", "PS-0001", manana(hora), "Medicina general")
    citas.actualizar_cita(cita.codigo, "CONFIRMADA")
    citas.actualizar_cita(cita.codigo, "ATENDIDA", "Control", "Reposo")
    return cita


# ---------- reglas de negocio ----------
def test_dni_invalido_lanza_error(sistema):
    personas, _, _ = sistema
    with pytest.raises(SaludError):
        personas.registrar_paciente("123", "Luis", "P", date(2000, 1, 1))


def test_no_permite_paciente_duplicado(sistema):
    personas, _, _ = sistema
    with pytest.raises(SaludError):
        personas.registrar_paciente("12345678", "Otro", "P", date(1980, 1, 1))


def test_ciclo_completo_de_una_cita(sistema):
    _, citas, _ = sistema
    assert atender(citas, 9).estado == "ATENDIDA"


def test_no_se_atiende_una_cita_sin_confirmar(sistema):
    _, citas, _ = sistema
    cita = citas.programar_cita("12345678", "PS-0001", manana(), "Medicina general")
    with pytest.raises(SaludError):
        citas.actualizar_cita(cita.codigo, "ATENDIDA", "Control", "Reposo")


def test_no_se_programa_cita_en_fecha_pasada(sistema):
    _, citas, _ = sistema
    with pytest.raises(SaludError):
        citas.programar_cita("12345678", "PS-0001", datetime.now() - timedelta(days=2), "Medicina general")


def test_no_se_programa_dos_citas_en_el_mismo_horario(sistema):
    _, citas, _ = sistema
    citas.programar_cita("12345678", "PS-0001", manana(), "Medicina general")
    with pytest.raises(SaludError):
        citas.programar_cita("12345678", "PS-0001", manana(), "Medicina general")


def test_fecha_con_formato_incorrecto():
    with pytest.raises(SaludError):
        leer_fecha("2026-11-10")


# ---------- persistencia en TXT ----------
def test_dni_no_se_guarda_en_texto_plano(sistema, tmp_path):
    contenido = (tmp_path / "pacientes.txt").read_text(encoding="utf-8")
    assert "12345678" not in contenido and "*****678" in contenido


def test_los_datos_se_guardan_en_archivos_txt(sistema, tmp_path):
    for nombre in ("pacientes.txt", "personal.txt"):
        assert (tmp_path / nombre).exists()
    lineas = (tmp_path / "pacientes.txt").read_text(encoding="utf-8").splitlines()
    assert lineas[0].startswith("codigo|dni_hash|") and lineas[1].startswith("HC-0001|")


def test_los_datos_persisten_al_reiniciar(sistema, tmp_path):
    _, citas, _ = sistema
    atender(citas, 9)
    personas2, citas2, _ = (lambda r: (
        PersonaService(r[0], r[1], ProtectorDNI("sal-de-prueba")),
        CitaService(r[2], r[0], r[1], ProtectorDNI("sal-de-prueba")), None))(repos_txt(tmp_path))
    assert len(personas2.listar_pacientes()) == 1
    assert citas2.listar_citas()[0].estado == "ATENDIDA"


def test_texto_con_separador_es_rechazado(sistema):
    personas, _, _ = sistema
    with pytest.raises(SaludError):
        personas.registrar_paciente("11111111", "Ana|Maria", "P", date(2000, 1, 1))


def test_archivo_danado_se_informa(tmp_path):
    (tmp_path / "pacientes.txt").write_text("codigo|x\nHC-0001|solo-dos\n", encoding="utf-8")
    with pytest.raises(SaludError):
        TxtRepositorio(str(tmp_path / "pacientes.txt"), Paciente)


# ---------- reportes (OCP) ----------
def test_reporte_atenciones_por_servicio(sistema):
    _, citas, reportes = sistema
    atender(citas, 9)
    atender(citas, 10)
    _, datos = reportes.generar("Atenciones por servicio", date.today(), date.today() + timedelta(days=1))
    assert datos == {"Medicina general": 2}


def test_tasa_de_atencion_del_resumen(sistema):
    _, citas, reportes = sistema
    atender(citas, 9)
    citas.programar_cita("12345678", "PS-0001", manana(10), "Medicina general")
    _, datos = reportes.generar("Resumen de gestión", date.today(), date.today() + timedelta(days=1))
    assert datos["Tasa de atención de citas (%)"] == 50.0


def test_rango_de_fechas_invalido(sistema):
    _, _, reportes = sistema
    with pytest.raises(SaludError):
        reportes.generar("Citas por estado", date(2026, 12, 1), date(2026, 11, 1))


def test_se_agrega_un_reporte_nuevo_sin_modificar_el_servicio():
    class TotalCitas(Reporte):  # reporte nuevo: solo una clase más
        NOMBRE = "Total de citas"

        def calcular(self, citas, desde, hasta):
            return {"Total": len(citas)}

    citas = MemoriaRepositorio()
    servicio = ReporteService(citas, [TotalCitas()])
    _, datos = servicio.generar("Total de citas", date.today(), date.today())
    assert datos == {"Total": 0}


# ---------- LSP, ISP, DIP ----------
def test_lsp_subclases_de_persona_cumplen_el_contrato(sistema):
    personas, _, _ = sistema
    for persona in personas.listar_pacientes() + personas.listar_personal():
        assert isinstance(persona, Persona) and isinstance(persona.detalle(), str) and persona.detalle()


def test_lsp_los_servicios_funcionan_igual_con_repositorio_txt_o_memoria(tmp_path):
    for repos in (repos_txt(tmp_path), (MemoriaRepositorio(), MemoriaRepositorio(), MemoriaRepositorio())):
        _, citas, _ = construir(repos)
        assert atender(citas, 9).estado == "ATENDIDA"
        tmp_path = tmp_path / "otra"


def test_isp_interfaces_de_lectura_y_escritura_estan_separadas():
    assert not issubclass(LectorRepositorio, EscritorRepositorio)
    assert not issubclass(EscritorRepositorio, LectorRepositorio)
    assert issubclass(Repositorio, LectorRepositorio) and issubclass(Repositorio, EscritorRepositorio)


def test_isp_reportes_funcionan_con_un_lector_de_solo_lectura():
    class SoloLectura(LectorRepositorio):  # no implementa guardar()
        def listar(self):
            return []

        def obtener(self, codigo):
            return None

    servicio = ReporteService(SoloLectura(), [CitasPorEstado()])
    texto, datos = servicio.generar("Citas por estado", date.today(), date.today())
    assert datos == {} and "Sin registros" in texto


def test_dip_servicio_acepta_cualquier_implementacion_de_repositorio():
    pacientes, personal = MemoriaRepositorio(), MemoriaRepositorio()
    servicio = PersonaService(pacientes, personal, ProtectorDNI("x"))
    paciente = servicio.registrar_paciente("12345678", "Luz", "Prueba", date(1995, 1, 1))
    assert pacientes.obtener(paciente.codigo) is paciente
