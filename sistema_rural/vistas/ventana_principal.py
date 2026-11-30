# -*- coding: utf-8 -*-
"""Ventana principal y formularios. Recibe los servicios ya construidos (DIP): no crea repositorios."""
from datetime import date

from sistema_rural.excepciones import SaludError
from sistema_rural.modelos.cita import SERVICIOS
from sistema_rural.modelos.persona import CARGOS
from sistema_rural.utilidades import leer_fecha
from sistema_rural.vistas import formulario as f
from sistema_rural.vistas.formulario import ALERTA, FONDO, PRIMARIO, Fecha, boton, formulario


class VentanaPrincipal:
    def __init__(self, personas, citas, reportes):
        self._personas, self._citas, self._reportes = personas, citas, reportes

    # ---- acciones auxiliares ----
    def _cambiar_cita(self, codigo, estado):
        if not codigo:
            raise SaludError("Seleccione una cita de la tabla.")
        self._citas.actualizar_cita(codigo, estado)
        return "Cita actualizada."

    @staticmethod
    def _exportar_reporte(texto):
        if not texto:
            raise SaludError("Primero genere un reporte.")
        ruta = f.filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Texto", "*.txt")])
        if ruta:
            try:
                with open(ruta, "w", encoding="utf-8") as archivo:
                    archivo.write(texto)
            except OSError as error:
                raise SaludError("No se pudo exportar el reporte: " + str(error))
        return "Reporte exportado correctamente."

    # ---- formularios ----
    def abrir_pacientes(self, padre):
        formulario(padre, "Registro de pacientes",
                   [("DNI (8 dígitos)", None), ("Nombres", None), ("Apellidos", None),
                    ("Fecha de nacimiento", Fecha(1920, date.today().year, descendente=True))],
                   lambda v: "Historia clínica asignada: " + self._personas.registrar_paciente(
                       v[0], v[1], v[2], leer_fecha(v[3]).date()).codigo,
                   columnas={"Historia": 90, "DNI": 100, "Paciente": 330, "Edad": 90},
                   filas=lambda: [(p.codigo, p.dni_mascara, p.nombre_completo, p.detalle())
                                  for p in self._personas.listar_pacientes()])

    def abrir_personal(self, padre):
        formulario(padre, "Registro de personal de salud",
                   [("DNI (8 dígitos)", None), ("Nombres", None), ("Apellidos", None),
                    ("Cargo", CARGOS), ("N.° de colegiatura", None)],
                   lambda v: "Código asignado: " + self._personas.registrar_personal(
                       v[0], v[1], v[2], v[3], v[4]).codigo,
                   columnas={"Código": 80, "DNI": 100, "Nombre": 300, "Cargo": 160},
                   filas=lambda: [(p.codigo, p.dni_mascara, p.nombre_completo, p.detalle())
                                  for p in self._personas.listar_personal()])

    def abrir_citas(self, padre):
        nombre = self._personas.nombre
        formulario(padre, "Programación de citas",
                   [("DNI del paciente", None),
                    ("Profesional", lambda: [p.codigo + " | " + p.nombre_completo
                                             for p in self._personas.listar_personal()]),
                    ("Servicio", SERVICIOS),
                    ("Fecha y hora de la cita", Fecha(date.today().year, date.today().year + 1, con_hora=True, hoy=True))],
                   lambda v: "Código de cita: " + self._citas.programar_cita(
                       v[0], v[1].split("|")[0].strip(), leer_fecha(v[3], "%d/%m/%Y %H:%M"), v[2]).codigo,
                   boton_principal="Programar cita",
                   columnas={"Código": 60, "Paciente": 200, "Fecha y hora": 120, "Servicio": 130,
                             "Profesional": 150, "Estado": 90},
                   filas=lambda: [(c.codigo, nombre(c.codigo_paciente),
                                   c.fecha_hora.strftime("%d/%m/%Y %H:%M"), c.servicio,
                                   nombre(c.codigo_personal), c.estado)
                                  for c in self._citas.listar_citas()],
                   extras=(("Confirmar", lambda cod: self._cambiar_cita(cod, "CONFIRMADA")),
                           ("Cancelar cita", lambda cod: self._cambiar_cita(cod, "CANCELADA"))))

    def abrir_atenciones(self, padre):
        nombre = self._personas.nombre
        formulario(padre, "Registro de atenciones",
                   [("Cita confirmada", lambda: [
                       c.codigo + " | " + c.fecha_hora.strftime("%d/%m/%Y %H:%M") + " | "
                       + nombre(c.codigo_paciente)
                       for c in self._citas.listar_citas() if c.estado == "CONFIRMADA"]),
                    ("Motivo de consulta", None), ("Tratamiento indicado", None)],
                   lambda v: self._citas.actualizar_cita(v[0].split("|")[0].strip(), "ATENDIDA", v[1], v[2])
                   and "Atención registrada correctamente.",
                   boton_principal="Registrar atención",
                   columnas={"Código": 60, "Fecha y hora": 120, "Paciente": 220, "Servicio": 140, "Motivo": 190},
                   filas=lambda: [(c.codigo, c.fecha_hora.strftime("%d/%m/%Y %H:%M"),
                                   nombre(c.codigo_paciente), c.servicio, c.motivo)
                                  for c in self._citas.listar_citas() if c.estado == "ATENDIDA"])

    def abrir_reportes(self, padre):
        hoy = date.today()
        tipos = self._reportes.tipos()
        formulario(padre, "Reportes de gestión sanitaria",
                   [("Tipo de reporte", tipos), ("Desde", Fecha(hoy.year - 2, hoy.year + 1)), ("Hasta", Fecha(hoy.year - 2, hoy.year + 1))],
                   lambda v: self._reportes.generar(v[0], leer_fecha(v[1]).date(), leer_fecha(v[2]).date())[0],
                   boton_principal="Generar reporte", extras=(("Exportar TXT", self._exportar_reporte),),
                   iniciales=(tipos[0], hoy.replace(day=1).strftime("%d/%m/%Y"), hoy.strftime("%d/%m/%Y")),
                   limpiar=False)

    # ---- ventana del menú ----
    def iniciar(self):
        tk, ttk, messagebox = f.tk, f.ttk, f.messagebox
        if tk is None:
            print("No se encontró tkinter. En Linux instale: sudo apt install python3-tk")
            return
        ventana = tk.Tk()
        ventana.title("SistemaRural-PE")
        ventana.geometry("440x560")
        ventana.resizable(False, False)
        ventana.config(bg=FONDO)
        estilo = ttk.Style(ventana)
        estilo.theme_use("clam")
        estilo.configure("Treeview.Heading", font=("Arial", 10, "bold"), background=PRIMARIO, foreground="white")
        tk.Label(ventana, text="SistemaRural-PE", font=("Arial", 22, "bold"), bg=PRIMARIO, fg="white",
                 pady=14).pack(fill="x")
        tk.Label(ventana, text="Centro de Salud Rural «Santa Rosa»\nChugur, Cajamarca",
                 font=("Arial", 11), bg=FONDO, pady=14).pack()
        opciones = (("Registro de pacientes", self.abrir_pacientes), ("Personal de salud", self.abrir_personal),
                    ("Programación de citas", self.abrir_citas), ("Registro de atenciones", self.abrir_atenciones),
                    ("Reportes de gestión", self.abrir_reportes))
        for texto, funcion in opciones:
            boton(ventana, texto, lambda fn=funcion: fn(ventana), PRIMARIO, 30).pack(pady=8, ipady=6)
        boton(ventana, "Salir", lambda: messagebox.askyesno("Salir", "¿Desea salir?") and ventana.destroy(),
              ALERTA, 30).pack(pady=14, ipady=6)
        ventana.mainloop()
