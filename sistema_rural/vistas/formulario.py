# -*- coding: utf-8 -*-
"""Componentes genéricos de la interfaz (orientado a eventos). No contienen reglas de negocio (SRP)."""
import calendar
from datetime import date

from sistema_rural.excepciones import SaludError

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
except ImportError:  # permite importar el paquete aunque no haya interfaz gráfica
    tk = filedialog = messagebox = ttk = None

FONDO, PRIMARIO, ACENTO, ALERTA = "#EAF4F8", "#0B6E99", "#17A589", "#C0392B"
MESES = ("Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
         "Septiembre", "Octubre", "Noviembre", "Diciembre")
HORAS = tuple("%02d" % h for h in range(24))   # 00:00 a 23:00: atención las 24 horas, todos los días
MINUTOS = ("00", "15", "30", "45")


class Fecha:
    """Describe un campo de fecha (y hora opcional) elegido con listas desplegables."""

    def __init__(self, anio_desde, anio_hasta, con_hora=False, hoy=False, descendente=False):
        self.anios = [str(a) for a in range(anio_desde, anio_hasta + 1)]
        if descendente:
            self.anios.reverse()
        self.con_hora, self.hoy = con_hora, hoy

    def inicial(self):
        """Valor inicial: hoy a las 08:00 (si se pidió) o vacío para obligar a elegir."""
        if not self.hoy:
            return ""
        texto = date.today().strftime("%d/%m/%Y")
        return texto + " 08:00" if self.con_hora else texto


if tk is not None:
    class SelectorFecha(tk.Frame):
        """Día, mes y año (y hora y minuto) en listas desplegables: evita errores de escritura."""

        def __init__(self, padre, campo):
            super().__init__(padre, bg=FONDO)
            self._campo = campo
            self.dia = ttk.Combobox(self, state="readonly", width=4, values=["%02d" % d for d in range(1, 32)])
            self.mes = ttk.Combobox(self, state="readonly", width=11, values=MESES)
            self.anio = ttk.Combobox(self, state="readonly", width=6, values=campo.anios)
            for cuadro in (self.dia, self.mes, self.anio):
                cuadro.pack(side="left", padx=(0, 6))
            for cuadro in (self.mes, self.anio):  # evento: al cambiar mes o año se ajustan los días
                cuadro.bind("<<ComboboxSelected>>", self._ajustar_dias)
            if campo.con_hora:
                tk.Label(self, text="Hora", bg=FONDO).pack(side="left", padx=(8, 4))
                self.hora = ttk.Combobox(self, state="readonly", width=4, values=HORAS)
                self.minuto = ttk.Combobox(self, state="readonly", width=4, values=MINUTOS)
                self.hora.pack(side="left")
                tk.Label(self, text=":", bg=FONDO).pack(side="left")
                self.minuto.pack(side="left")
            self.set(campo.inicial())

        def _ajustar_dias(self, evento=None):
            """Febrero con 28 o 29 días, abril con 30, etc."""
            try:
                total = calendar.monthrange(int(self.anio.get()), MESES.index(self.mes.get()) + 1)[1]
            except ValueError:
                total = 31
            self.dia["values"] = ["%02d" % d for d in range(1, total + 1)]
            if self.dia.get() and int(self.dia.get()) > total:
                self.dia.set("%02d" % total)

        def get(self):
            """Devuelve 'DD/MM/AAAA' o 'DD/MM/AAAA HH:MM'; cadena vacía si falta algún dato."""
            dia, mes, anio = self.dia.get(), self.mes.get(), self.anio.get()
            if not (dia and mes and anio):
                return ""
            texto = "%s/%02d/%s" % (dia, MESES.index(mes) + 1, anio)
            if self._campo.con_hora:
                if not (self.hora.get() and self.minuto.get()):
                    return ""
                texto += " %s:%s" % (self.hora.get(), self.minuto.get())
            return texto

        def set(self, texto):
            """Acepta '' (vaciar) o 'DD/MM/AAAA[ HH:MM]'."""
            partes = texto.split() if texto else []
            fecha = partes[0].split("/") if partes else ["", "", ""]
            self.dia.set(fecha[0])
            self.mes.set(MESES[int(fecha[1]) - 1] if fecha[1] else "")
            self.anio.set(fecha[2])
            self._ajustar_dias()
            if self._campo.con_hora:
                hora = partes[1].split(":") if len(partes) > 1 else ["", ""]
                self.hora.set(hora[0])
                self.minuto.set(hora[1])

        def reiniciar(self):
            self.set(self._campo.inicial())


def boton(padre, texto, comando, color=PRIMARIO, ancho=14):
    return tk.Button(padre, text=texto, command=comando, width=ancho, bg=color, fg="white",
                     font=("Arial", 10, "bold"), relief="flat", cursor="hand2")


def formulario(padre, titulo, campos, accion, boton_principal="Guardar", columnas=None,
               filas=None, extras=(), iniciales=(), limpiar=True):
    """Ventana genérica. campos: [(etiqueta, None | opciones | función | Fecha)].
    None = cuadro de texto; lista o función = lista desplegable; Fecha = selector de fecha.
    Con 'columnas' muestra una tabla; sin ellas, un cuadro de texto (reportes)."""
    ventana = tk.Toplevel(padre)
    ventana.title(titulo + " - SistemaRural-PE")
    ventana.geometry("760x580")
    ventana.config(bg=FONDO)
    tk.Label(ventana, text=titulo.upper(), font=("Arial", 15, "bold"), bg=PRIMARIO, fg="white",
             pady=10).pack(fill="x")
    marco = tk.Frame(ventana, bg=FONDO)
    marco.pack(fill="x", padx=15, pady=8)
    marco.columnconfigure(1, weight=1)
    widgets = []
    for i, (etiqueta, opciones) in enumerate(campos):
        tk.Label(marco, text=etiqueta, bg=FONDO, anchor="w").grid(row=i, column=0, sticky="w", pady=4)
        if opciones is None:
            w = tk.Entry(marco, width=48)
        elif isinstance(opciones, Fecha):
            w = SelectorFecha(marco, opciones)
        else:
            w = ttk.Combobox(marco, state="readonly", width=45)
        w.grid(row=i, column=1, sticky="w" if isinstance(opciones, Fecha) else "ew", pady=4, padx=(10, 0))
        widgets.append(w)
    barra = tk.Frame(ventana, bg=FONDO)
    barra.pack(fill="x", padx=15)
    if columnas:
        salida = ttk.Treeview(ventana, columns=tuple(columnas), show="headings", height=8)
        for nombre, ancho in columnas.items():
            salida.heading(nombre, text=nombre)
            salida.column(nombre, width=ancho)
    else:
        salida = tk.Text(ventana, height=16, font=("Consolas", 10))
    salida.pack(fill="both", expand=True, padx=15, pady=10)

    def poner(widget, texto):
        widget.set(texto) if hasattr(widget, "set") else widget.insert(0, texto)

    def vaciar(widget):
        if isinstance(widget, SelectorFecha):
            widget.reiniciar()
        elif hasattr(widget, "set"):
            widget.set("")
        else:
            widget.delete(0, tk.END)

    def refrescar():
        for w, (_, opciones) in zip(widgets, campos):
            if opciones is not None and not isinstance(opciones, Fecha):
                w["values"] = opciones() if callable(opciones) else opciones
        if columnas:
            salida.delete(*salida.get_children())
            for fila in filas():
                salida.insert("", "end", values=fila)

    def intentar(funcion, argumento):
        try:
            return True, funcion(argumento)
        except SaludError as error:
            messagebox.showerror("No se pudo completar", str(error), parent=ventana)
            return False, None

    def principal():
        ok, resultado = intentar(accion, [w.get().strip() for w in widgets])
        if not ok:
            return
        if columnas:
            messagebox.showinfo("Listo", resultado or "Operación realizada correctamente.", parent=ventana)
        else:
            salida.delete("1.0", tk.END)
            salida.insert("1.0", resultado)
        if limpiar:
            for w in widgets:
                vaciar(w)
        refrescar()

    def extra(funcion):
        if columnas:  # argumento: código de la fila seleccionada
            seleccion = salida.selection()
            argumento = salida.item(seleccion[0], "values")[0] if seleccion else ""
        else:  # argumento: texto del reporte mostrado
            argumento = salida.get("1.0", tk.END).strip()
        ok, mensaje = intentar(funcion, argumento)
        if ok and mensaje:
            messagebox.showinfo("Listo", mensaje, parent=ventana)
        refrescar()

    boton(barra, boton_principal, principal, ACENTO, 16).pack(side="left", padx=4)
    for texto, funcion in extras:
        boton(barra, texto, lambda f=funcion: extra(f)).pack(side="left", padx=4)
    boton(barra, "Cerrar", ventana.destroy, ALERTA, 10).pack(side="left", padx=4)
    ventana.bind("<Return>", lambda evento: principal())  # evento de teclado
    for w, texto in zip(widgets, iniciales):
        poner(w, texto)
    refrescar()
