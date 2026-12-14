import csv
from tkinter import filedialog
import customtkinter as ctk
import numpy as np

from ui.theme import THEME, FONTS, RADIUS
from ui.components.card import Card
from ui.components.stat_card import StatCard
from ui.components.toast import Toast
from ui.components.iter_table import IterTable
from ui.components.plot_panel import PlotPanel
from ui.components.math_keyboard import MathKeyboard
from core.comun import crear_funcion, parsear_tolerancia


class BaseMethodView(ctk.CTkFrame):
    """
    Clase base para vistas de métodos numéricos.
    Estructura SaaS:
      1. Toast banner de errores.
      2. Tarjeta superior de parámetros con validación visual.
      3. Fila de mini-tarjetas con métricas destacadas.
      4. Dos columnas: Izquierda tabla de iteraciones, derecha gráficas.
    """
    def __init__(self, master, title="Método", category="Cerrado", accent_color=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.title_text = title
        self.category_text = category
        self.accent_color = accent_color or THEME["accent_primary"]

        self.campos_entry = {}
        self.filas_resultado = []
        self.raiz_resultado = None
        self.func_actual = None

        self._crear_interfaz()

    def _crear_interfaz(self):
        # Toast para mensajes de error
        self.toast = Toast(self)

        # Encabezado de la vista
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(12, 8))

        lbl_cat = ctk.CTkLabel(
            hdr,
            text=self.category_text.upper(),
            font=ctk.CTkFont(family=FONTS["badge"][0], size=10, weight="bold"),
            text_color=self.accent_color
        )
        lbl_cat.pack(anchor="w")

        lbl_t = ctk.CTkLabel(
            hdr,
            text=self.title_text,
            font=ctk.CTkFont(family=FONTS["view_title"][0], size=20, weight="bold"),
            text_color=THEME["text_main"]
        )
        lbl_t.pack(anchor="w")

        # -------------------------------------------------------------
        # 1. TARJETA DE PARÁMETROS
        # -------------------------------------------------------------
        self.card_params = Card(self)
        self.card_params.pack(fill="x", padx=24, pady=(0, 12))

        self.frame_inputs = ctk.CTkFrame(self.card_params, fg_color="transparent")
        self.frame_inputs.pack(fill="x", padx=16, pady=14)

        self._construir_campos_entrada(self.frame_inputs)

        # -------------------------------------------------------------
        # 2. FILA DE STAT CARDS (RESULTADOS DESTACADOS)
        # -------------------------------------------------------------
        self.frame_stats = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_stats.pack(fill="x", padx=24, pady=(0, 12))

        self.stat_raiz = StatCard(self.frame_stats, label="Raíz Estimada (x)", value="—", accent_color=self.accent_color)
        self.stat_raiz.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.stat_fx = StatCard(self.frame_stats, label="Evaluación f(x)", value="—", accent_color=THEME["text_main"])
        self.stat_fx.pack(side="left", fill="x", expand=True, padx=4)

        self.stat_iters = StatCard(self.frame_stats, label="Iteraciones", value="—", accent_color=THEME["text_main"])
        self.stat_iters.pack(side="left", fill="x", expand=True, padx=4)

        self.stat_error = StatCard(self.frame_stats, label="Error Final", value="—", accent_color=self.accent_color)
        self.stat_error.pack(side="left", fill="x", expand=True, padx=4)

        self.stat_paro = StatCard(self.frame_stats, label="Motivo de Paro", value="En espera", accent_color=THEME["text_muted"])
        self.stat_paro.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # -------------------------------------------------------------
        # 3. ZONA PRINCIPAL: TABLA (IZQ) Y GRÁFICAS (DER)
        # -------------------------------------------------------------
        self.split_pane = ctk.CTkFrame(self, fg_color="transparent")
        self.split_pane.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        self.split_pane.columnconfigure(0, weight=3)
        self.split_pane.columnconfigure(1, weight=3)
        self.split_pane.rowconfigure(0, weight=1)

        # Contenedor Tabla
        card_tabla = Card(self.split_pane)
        card_tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        top_tabla = ctk.CTkFrame(card_tabla, fg_color="transparent")
        top_tabla.pack(fill="x", padx=14, pady=(10, 6))

        lbl_tbl_t = ctk.CTkLabel(
            top_tabla,
            text="Tabla de Iteraciones",
            font=ctk.CTkFont(family=FONTS["section_title"][0], size=13, weight="bold"),
            text_color=THEME["text_main"]
        )
        lbl_tbl_t.pack(side="left")

        btn_csv = ctk.CTkButton(
            top_tabla,
            text="📥 Exportar CSV",
            width=100,
            height=26,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=THEME["bg_surface_subtle"],
            hover_color=THEME["border"],
            text_color=THEME["text_main"],
            command=self.exportar_csv
        )
        btn_csv.pack(side="right")

        cols, heads, widths = self._get_columnas_tabla()
        self.tabla = IterTable(card_tabla, columns=cols, headings=heads, widths=widths)
        self.tabla.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Contenedor Gráfica
        self.plot_panel = PlotPanel(self.split_pane)
        self.plot_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # Teclado Matemático Virtual dentro del espacio de la Tabla de Iteraciones
        self.math_keyboard = MathKeyboard(card_tabla, on_confirm=self.ejecutar_calculo)
        for clave_campo in ("f", "g", "df", "d2f"):
            if clave_campo in self.campos_entry:
                entry_w = self.campos_entry[clave_campo]
                entry_w.bind(
                    "<FocusIn>",
                    lambda _e, w=entry_w: self.math_keyboard.mostrar_para(
                        w, side="bottom", fill="x", padx=10, pady=(0, 10), before=self.tabla
                    )
                )

    def _construir_campos_entrada(self, parent):
        """Sobrescribir o configurar campos específicos en las subclases."""
        pass

    def _get_columnas_tabla(self):
        """Retorna (columnas, encabezados, anchos)."""
        return (("i",), ("i",), {"i": 50})

    def validar_entradas(self):
        """Retorna dict con datos o lanza excepción con mensaje amigable."""
        pass

    def ejecutar_calculo(self):
        self.toast.ocultar()
        self.math_keyboard.ocultar()
        # Resetear bordes de validación
        for entry in self.campos_entry.values():
            entry.configure(border_color=THEME["border"])

        try:
            datos = self.validar_entradas()
            filas, raiz, motivo = self._algoritmo(**datos)
            self.filas_resultado = filas
            self.raiz_resultado = raiz
            self.func_actual = datos.get("f") or datos.get("g")

            # Actualizar stats
            ult = filas[-1]
            raiz_txt = f"{raiz:.4e}" if (abs(raiz) >= 1e6 or (0 < abs(raiz) < 1e-6)) else f"{raiz:.7f}"
            self.stat_raiz.set_value(raiz_txt)
            res_val = datos["f"](raiz) if "f" in datos else (datos["g"](raiz) - raiz)
            self.stat_fx.set_value(f"{res_val:.2e}")
            self.stat_iters.set_value(str(len(filas)))
            self.stat_error.set_value(f"{ult[-2]:.2e}")
            self.stat_paro.set_value(motivo)

            # Llenar tabla
            self.tabla.limpiar()
            for idx, r in enumerate(filas):
                valores_fmt = self._formatear_fila(r)
                self.tabla.insertar_fila(valores_fmt, is_even=(idx % 2 == 0))

            # Dibujar gráfica
            self.plot_panel.redibujar(lambda fig: self._dibujar_grafica(fig, datos, filas, raiz))

        except ValueError as ex:
            self.toast.mostrar(str(ex))
        except Exception as ex:
            self.toast.mostrar(f"Error inesperado: {str(ex)}")

    def limpiar(self):
        self.toast.ocultar()
        self.tabla.limpiar()
        self.stat_raiz.set_value("—")
        self.stat_fx.set_value("—")
        self.stat_iters.set_value("—")
        self.stat_error.set_value("—")
        self.stat_paro.set_value("En espera")
        self.plot_panel.fig.clear()
        self.plot_panel.canvas.draw()

    def exportar_csv(self):
        filas = self.tabla.get_todas_filas()
        if not filas:
            self.toast.mostrar("No hay datos en la tabla para exportar. Realiza un cálculo primero.")
            return

        archivo = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv"), ("Todos los archivos", "*.*")],
            title="Exportar iteraciones a CSV"
        )
        if archivo:
            cols, heads, _ = self._get_columnas_tabla()
            with open(archivo, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(heads)
                writer.writerows(filas)

    def actualizar_estilo_modo(self, modo):
        self.tabla.actualizar_estilo(modo)
        if self.filas_resultado:
            self.plot_panel.redibujar()
