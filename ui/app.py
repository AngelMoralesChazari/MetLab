import os
import sys
import json
import tkinter as tk
import customtkinter as ctk

from ui.theme import THEME
from ui.mpl_style import aplicar_tema
from ui.components.sidebar import Sidebar
from ui.views.home_view import HomeView
from ui.views.biseccion_view import BiseccionView
from ui.views.falsa_posicion_view import FalsaPosicionView
from ui.views.punto_fijo_view import PuntoFijoView
from ui.views.newton_raphson_view import NewtonRaphsonView
from ui.views.secante_view import SecanteView
from ui.views.secante_modificado_view import SecanteModificadoView
from ui.views.raices_multiples_views import (
    NewtonMultiplicidadView,
    NewtonAuxiliarUView,
    SecanteMultiplesView,
)
from ui.views.sistemas_views import (
    PuntoFijoSistemaView,
    NewtonSistemaView,
)
from ui.views.taylor_view import TaylorView
from ui.views.comparacion_view import ComparacionView


class MetLabApp(ctk.CTk):
    """Ventana principal de MetLab con soporte de temas y enrutador de vistas."""
    CONFIG_FILE = os.path.expanduser("~/.metlab_config.json")

    def __init__(self):
        super().__init__()
        self.withdraw()  # Ocultar mientras se construye la UI para evitar parpadeo inicial
        self.title("MetLab - Laboratorio de Métodos Numéricos")
        self.geometry("1280x800")
        self.minsize(1100, 700)
        self._configurar_icono()

        modo_guardado = self._cargar_preferencia_tema()
        ctk.set_appearance_mode(modo_guardado)
        ctk.set_default_color_theme("blue")
        aplicar_tema(modo_guardado)

        self._crear_layout()

        if modo_guardado.lower() == "dark":
            self.sidebar.switch_theme.select()
        else:
            self.sidebar.switch_theme.deselect()

        self._centrar_ventana(1280, 800)
        self.deiconify()  # Mostrar ventana ya completamente renderizada
        self.lift()
        self.focus_force()

    def _configurar_icono(self):
        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        png_path = os.path.join(base_dir, "assets", "MetLab.png")
        ico_path = os.path.join(base_dir, "assets", "MetLab.ico")
        try:
            if os.path.exists(png_path):
                self._app_icon = tk.PhotoImage(file=png_path)
                self.iconphoto(True, self._app_icon)
            if os.name == "nt" and os.path.exists(ico_path):
                self.iconbitmap(ico_path)
        except Exception:
            pass

    def _centrar_ventana(self, ancho, alto):
        self.update_idletasks()
        pantalla_w = self.winfo_screenwidth()
        pantalla_h = self.winfo_screenheight()
        x = max(0, int((pantalla_w - ancho) / 2))
        y = max(0, int((pantalla_h - alto) / 2))
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _cargar_preferencia_tema(self):
        try:
            if os.path.exists(self.CONFIG_FILE):
                with open(self.CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get("theme", "Light")
        except Exception:
            pass
        return "Light"

    def _guardar_preferencia_tema(self, modo):
        try:
            with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({"theme": modo}, f)
        except Exception:
            pass

    def _crear_layout(self):
        self.sidebar = Sidebar(
            master=self,
            on_navigate=self.navegar_a,
            on_toggle_theme=self.alternar_tema
        )
        self.sidebar.pack(side="left", fill="y")

        self.contenedor_vistas = ctk.CTkFrame(self, fg_color=THEME["bg_app"], corner_radius=0)
        self.contenedor_vistas.pack(side="right", fill="both", expand=True)

        # Fábrica de vistas bajo demanda (lazy loading) para arranque instantáneo
        self._view_factories = {
            "biseccion": lambda: BiseccionView(self.contenedor_vistas),
            "falsa_posicion": lambda: FalsaPosicionView(self.contenedor_vistas),
            "punto_fijo": lambda: PuntoFijoView(self.contenedor_vistas),
            "newton_raphson": lambda: NewtonRaphsonView(self.contenedor_vistas),
            "secante": lambda: SecanteView(self.contenedor_vistas),
            "secante_modificado": lambda: SecanteModificadoView(self.contenedor_vistas),
            "nr_multiplicidad": lambda: NewtonMultiplicidadView(self.contenedor_vistas),
            "nr_auxiliar_u": lambda: NewtonAuxiliarUView(self.contenedor_vistas),
            "secante_multiples": lambda: SecanteMultiplesView(self.contenedor_vistas),
            "punto_fijo_sistema": lambda: PuntoFijoSistemaView(self.contenedor_vistas),
            "newton_sistema": lambda: NewtonSistemaView(self.contenedor_vistas),
            "taylor": lambda: TaylorView(self.contenedor_vistas),
            "comparacion": lambda: ComparacionView(self.contenedor_vistas),
        }

        self.vistas = {
            "home": HomeView(self.contenedor_vistas, on_select_method=self._on_select_from_home),
        }

        self.vista_actual = None
        self.navegar_a("home")

    def _on_select_from_home(self, clave):
        self.sidebar.set_active(clave)
        self.navegar_a(clave)

    def navegar_a(self, clave):
        if self.vista_actual == clave:
            return

        if self.vista_actual and self.vista_actual in self.vistas:
            self.vistas[self.vista_actual].pack_forget()

        if clave not in self.vistas and clave in self._view_factories:
            self.vistas[clave] = self._view_factories[clave]()

        vista = self.vistas.get(clave)
        if vista:
            vista.pack(fill="both", expand=True)
            self.vista_actual = clave
            if clave == "taylor" and hasattr(vista, "lanzar_si_no_esta_abierto"):
                vista.lanzar_si_no_esta_abierto()

    def alternar_tema(self):
        nuevo_modo = "Dark" if self.sidebar.switch_theme.get() == 1 else "Light"
        ctk.set_appearance_mode(nuevo_modo)
        self._guardar_preferencia_tema(nuevo_modo)
        aplicar_tema(nuevo_modo)

        for vista in self.vistas.values():
            if hasattr(vista, "actualizar_estilo_modo"):
                vista.actualizar_estilo_modo(nuevo_modo)
