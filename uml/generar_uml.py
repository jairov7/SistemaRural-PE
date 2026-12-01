# -*- coding: utf-8 -*-
"""Genera los 5 diagramas UML (uno por principio SOLID) con Graphviz.
Uso:  python generar_uml.py      (requiere Graphviz instalado: comando «dot»)
Los nombres de clases y métodos son los del código real del proyecto."""
import subprocess

AZUL, GRIS, VERDE = "#D6EAF8", "#EEEEEE", "#D5F5E3"


def clase(nombre, atributos=(), metodos=(), estereotipo=None, abstracta=False, color=GRIS):
    titulo = ("<I><B>%s</B></I>" if abstracta else "<B>%s</B>") % nombre
    if estereotipo:
        titulo = '<FONT POINT-SIZE="9">«%s»</FONT><BR/>%s' % (estereotipo, titulo)

    def bloque(lineas):
        if not lineas:
            return '<TD ALIGN="LEFT"> </TD>'
        return '<TD ALIGN="LEFT" BALIGN="LEFT">%s<BR ALIGN="LEFT"/></TD>' % '<BR ALIGN="LEFT"/>'.join(
            l.replace("<", "&lt;").replace(">", "&gt;") for l in lineas)

    return ('<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="5">'
            '<TR><TD BGCOLOR="%s">%s</TD></TR><HR/><TR>%s</TR><HR/><TR>%s</TR></TABLE>>'
            % (color, titulo, bloque(atributos), bloque(metodos)))


def dibujar(archivo, titulo, nodos, aristas, rankdir="BT", nota=None):
    lineas = ['digraph G {', 'rankdir=%s; nodesep=0.55; ranksep=0.8; splines=true;' % rankdir,
              'labelloc=t; fontsize=16; fontname="DejaVu Sans Bold"; label="%s";' % titulo,
              'node [shape=plain, fontname="DejaVu Sans", fontsize=11];',
              'edge [fontname="DejaVu Sans", fontsize=10];']
    if nota:
        lineas.append('nota [shape=note, style=filled, fillcolor="#FFF9C4", fontsize=10, label="%s"];' % nota)
    for id_, etiqueta in nodos.items():
        lineas.append('%s [label=%s];' % (id_, etiqueta))
    lineas += aristas
    lineas.append('}')
    with open(archivo + ".dot", "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    subprocess.run(["dot", "-Tpng", "-Gdpi=170", archivo + ".dot", "-o", archivo + ".png"], check=True)


HERENCIA = 'arrowhead=empty'
REALIZA = 'arrowhead=empty, style=dashed'
USA = 'arrowhead=vee, style=dashed'
ASOC = 'arrowhead=vee'

# ---------------------------------------------------------------- 1. SRP
dibujar("01_SRP", "UML – SRP: una clase, una responsabilidad", {
    "ui": clase("VentanaPrincipal", [], ["iniciar()", "abrir_pacientes(padre)", "abrir_citas(padre)", "abrir_reportes(padre)"],
                color=AZUL),
    "ps": clase("PersonaService", ["- _pacientes: Repositorio", "- _personal: Repositorio", "- _protector: ProtectorIdentidad"],
                ["registrar_paciente(dni, nombres, apellidos, fecha_nacimiento)", "registrar_personal(dni, nombres, apellidos, cargo, colegiatura)",
                 "listar_pacientes()", "nombre(codigo)"], color=AZUL),
    "cs": clase("CitaService", ["- _citas: Repositorio"], ["programar_cita(dni, codigo_personal, fecha_hora, servicio)",
                                                      "actualizar_cita(codigo, nuevo_estado, motivo, tratamiento)"], color=AZUL),
    "pac": clase("Paciente", ["# _fecha_nacimiento: date"], ["detalle(): str"], color=AZUL),
    "cita": clase("Cita", ["# _estado: str", "# _fecha_hora: datetime"], ["cambiar_estado(nuevo, motivo, tratamiento)"], color=AZUL),
    "txt": clase("TxtRepositorio", ["- _ruta: str", "- _datos: dict"], ["listar()", "obtener(codigo)", "guardar(entidad)"], color=AZUL),
    "prot": clase("ProtectorDNI", ["- __sal: str"], ["hash(dni)", "mascara(dni)"], color=AZUL),
    "repi": clase("Repositorio", [], ["listar()", "obtener(codigo)", "guardar(entidad)"], estereotipo="interface"),
    "proi": clase("ProtectorIdentidad", [], ["hash(dni)", "mascara(dni)"], estereotipo="interface"),
}, [
    'ui -> ps [%s, label="  usa"];' % ASOC, 'ui -> cs [%s, label="  usa"];' % ASOC,
    'ps -> pac [%s, label="  crea"];' % USA, 'cs -> cita [%s, label="  crea"];' % USA,
    'ps -> repi [%s, label="  persiste mediante"];' % USA, 'cs -> repi [%s];' % USA,
    'txt -> repi [%s];' % REALIZA,
    'ps -> proi [%s, label="  protege el DNI mediante"];' % USA,
    'prot -> proi [%s];' % REALIZA,
], rankdir="TB",
    nota="Interfaz → VentanaPrincipal\\lReglas del negocio → PersonaService, CitaService\\lDatos y validación → Paciente, Cita\\lPersistencia → TxtRepositorio\\lSeguridad del DNI → ProtectorDNI\\l")

# ---------------------------------------------------------------- 2. OCP
dibujar("02_OCP", "UML – OCP: abierto a la extensión, cerrado a la modificación", {
    "rep": clase("Reporte", ["+ NOMBRE: str"], ["+ calcular(citas, desde, hasta): dict {abstract}", "+ generar(citas, desde, hasta): (str, dict)"],
                 abstracta=True, color=AZUL),
    "r1": clase("ResumenGestion", [], ["+ calcular(citas, desde, hasta)"]),
    "r2": clase("AtencionesPorServicio", [], ["+ calcular(citas, desde, hasta)"]),
    "r3": clase("CitasPorEstado", [], ["+ calcular(citas, desde, hasta)"]),
    "r4": clase("NuevoReporte", [], ["+ calcular(citas, desde, hasta)"], estereotipo="extensión futura", color=VERDE),
    "srv": clase("ReporteService", ["- _citas: LectorRepositorio", "- _reportes: dict"], ["+ tipos(): tuple", "+ generar(tipo, desde, hasta)"]),
}, [
    'r1 -> rep [%s];' % HERENCIA, 'r2 -> rep [%s];' % HERENCIA, 'r3 -> rep [%s];' % HERENCIA,
    'r4 -> rep [%s, style=dashed];' % HERENCIA,
    'rep -> srv [arrowhead=odiamond, label="  recibe la lista de reportes   1..*"];',
], rankdir="BT",
    nota="Agregar un reporte = crear una clase nueva\\ly pasarla a ReporteService.\\lReporteService y los reportes existentes\\lNO se modifican.\\l")

# ---------------------------------------------------------------- 3. LSP
dibujar("03_LSP", "UML – LSP: las subclases sustituyen a su clase base", {
    "per": clase("Persona", ["# _codigo: str", "# _dni_hash: str", "# _nombres: str", "# _apellidos: str"],
                 ["+ nombre_completo: str", "+ detalle(): str {abstract}", "+ a_diccionario(): dict"], abstracta=True, color=AZUL),
    "pac": clase("Paciente", ["# _fecha_nacimiento: date"], ["+ detalle(): str  «edad»"]),
    "ps": clase("PersonalSalud", ["# _cargo: str", "# _colegiatura: str"], ["+ detalle(): str  «cargo»"]),
    "repo": clase("Repositorio", [], ["+ listar(): list", "+ obtener(codigo): entidad | None", "+ guardar(entidad)"],
                  estereotipo="interface", color=AZUL),
    "txt": clase("TxtRepositorio", ["- _ruta: str"], ["+ listar()", "+ obtener(codigo)", "+ guardar(entidad)"]),
    "mem": clase("MemoriaRepositorio", ["- _datos: dict"], ["+ listar()", "+ obtener(codigo)", "+ guardar(entidad)"]),
    "svc": clase("PersonaService", [], ["+ listar_pacientes()", "+ nombre(codigo)"]),
}, [
    'pac -> per [%s];' % HERENCIA, 'ps -> per [%s];' % HERENCIA,
    'txt -> repo [%s];' % REALIZA, 'mem -> repo [%s];' % REALIZA,
    'svc -> repo [%s, label="  usa"];' % USA,
    'svc -> per [%s, label="  usa"];' % USA,
], rankdir="BT",
    nota="Contrato de Persona: detalle() siempre devuelve un texto no vacío.\\lContrato de Repositorio: obtener() devuelve la entidad o None.\\lPaciente y PersonalSalud se usan donde se espera una Persona;\\lTxtRepositorio y MemoriaRepositorio donde se espera un Repositorio.\\l")

# ---------------------------------------------------------------- 4. ISP
dibujar("04_ISP", "UML – ISP: interfaces pequeñas y específicas", {
    "lec": clase("LectorRepositorio", [], ["+ listar(): list", "+ obtener(codigo)"], estereotipo="interface", color=AZUL),
    "esc": clase("EscritorRepositorio", [], ["+ guardar(entidad)"], estereotipo="interface", color=AZUL),
    "rep": clase("Repositorio", [], [], estereotipo="interface"),
    "txt": clase("TxtRepositorio", [], ["+ listar()", "+ obtener(codigo)", "+ guardar(entidad)"]),
    "mem": clase("MemoriaRepositorio", [], ["+ listar()", "+ obtener(codigo)", "+ guardar(entidad)"]),
    "rs": clase("ReporteService", ["- _citas: LectorRepositorio"], ["+ generar(tipo, desde, hasta)"], color=VERDE),
    "cs": clase("CitaService", ["- _citas: Repositorio", "- _pacientes: LectorRepositorio", "- _personal: LectorRepositorio"],
                ["+ programar_cita(...)", "+ actualizar_cita(...)"], color=VERDE),
    "ps": clase("PersonaService", ["- _pacientes: Repositorio", "- _personal: Repositorio"], ["+ registrar_paciente(...)", "+ registrar_personal(...)"],
                color=VERDE),
}, [
    'rep -> lec [%s];' % HERENCIA, 'rep -> esc [%s];' % HERENCIA,
    'txt -> rep [%s];' % REALIZA, 'mem -> rep [%s];' % REALIZA,
    'rs -> lec [%s, label="  solo lee"];' % USA,
    'cs -> lec [%s, label="  lee pacientes y personal"];' % USA,
    'cs -> rep [%s];' % USA, 'ps -> rep [%s];' % USA,
], rankdir="BT",
    nota="ReporteService no necesita guardar(): depende solo de LectorRepositorio.\\lCitaService solo LEE pacientes y personal, pero lee y escribe citas.\\l")

# ---------------------------------------------------------------- 5. DIP
dibujar("05_DIP", "UML – DIP: los servicios dependen de abstracciones", {
    "ps": clase("PersonaService", [], ["+ registrar_paciente(...)", "+ registrar_personal(...)"], color=AZUL),
    "cs": clase("CitaService", [], ["+ programar_cita(...)", "+ actualizar_cita(...)"], color=AZUL),
    "rs": clase("ReporteService", [], ["+ generar(tipo, desde, hasta)"], color=AZUL),
    "rep": clase("Repositorio", [], ["+ listar()", "+ obtener(codigo)", "+ guardar(entidad)"], estereotipo="interface"),
    "pro": clase("ProtectorIdentidad", [], ["+ hash(dni)", "+ mascara(dni)"], estereotipo="interface", abstracta=False),
    "lec": clase("LectorRepositorio", [], ["+ listar()", "+ obtener(codigo)"], estereotipo="interface"),
    "txt": clase("TxtRepositorio", [], ["+ guardar(entidad)"]),
    "mem": clase("MemoriaRepositorio", [], ["+ guardar(entidad)"]),
    "pdni": clase("ProtectorDNI", ["- __sal: str"], ["+ hash(dni)", "+ mascara(dni)"]),
    "main": clase("main.py", [], ["construir_aplicacion()"], estereotipo="raíz de composición", color=VERDE),
}, [
    'ps -> rep [%s, label="  depende de"];' % ASOC, 'cs -> rep [%s];' % ASOC, 'rs -> lec [%s];' % ASOC, 'rep -> lec [%s];' % HERENCIA,
    'ps -> pro [%s];' % ASOC, 'cs -> pro [%s];' % ASOC,
    'txt -> rep [%s];' % REALIZA, 'mem -> rep [%s];' % REALIZA, 'pdni -> pro [%s];' % REALIZA,
    'main -> txt [%s, label="  crea"];' % USA, 'main -> pdni [%s];' % USA,
    'main -> ps [%s, label="  inyecta"];' % USA, 'main -> cs [%s];' % USA, 'main -> rs [%s];' % USA,
], rankdir="BT",
    nota="Los servicios (alto nivel) no importan TxtRepositorio ni ProtectorDNI.\\lmain.py elige las implementaciones y las inyecta por el constructor.\\l")
print("diagramas generados")

# ---------------------------------------------------------------- Arquitectura en capas (apoyo)
dibujar("00_arquitectura", "Arquitectura por capas de SistemaRural-PE", {
    "v": clase("Vistas (Tkinter)", [], ["VentanaPrincipal", "formulario()"], color=AZUL),
    "s": clase("Servicios (reglas del negocio)", [], ["PersonaService", "CitaService", "ReporteService"], color=AZUL),
    "m": clase("Modelos (datos y validación)", [], ["Persona · Paciente · PersonalSalud", "Cita"]),
    "i": clase("Interfaces (abstracciones)", [], ["LectorRepositorio · EscritorRepositorio · Repositorio", "ProtectorIdentidad"], color=VERDE),
    "r": clase("Implementaciones", [], ["TxtRepositorio · MemoriaRepositorio", "ProtectorDNI"]),
    "f": clase("Archivos TXT", [], ["pacientes.txt", "personal.txt", "citas.txt", "sal.key"], estereotipo="datos"),
}, [
    'v -> s [%s, label="  invoca"];' % ASOC, 's -> m [%s, label="  usa"];' % ASOC,
    's -> i [%s, label="  depende de"];' % ASOC, 'r -> i [%s, label="  implementa"];' % REALIZA,
    'r -> f [%s, label="  lee / escribe"];' % ASOC,
], rankdir="TB")
