import os
import sys
import subprocess
import customtkinter as ctk

from ui.theme import THEME, FONTS, RADIUS
from ui.components.card import Card


class TaylorView(ctk.CTkFrame):
    """
    Vista lanzadora para el sistema completo independiente de Serie de Taylor (PySide6).
    """
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.accent_color = THEME["accent_taylor"]
        self._proc = None

        self._crear_interfaz()

    def _crear_interfaz(self):
        wrapper = ctk.CTkFrame(self, fg_color="transparent")
        wrapper.pack(expand=True, padx=40, pady=40)

        card = Card(wrapper, border_color=self.accent_color)
        card.pack(padx=20, pady=20)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=40, pady=36)

        ctk.CTkLabel(
            inner,
            text="Σ  SERIE DE TAYLOR",
            font=ctk.CTkFont(family=FONTS["badge"][0], size=11, weight="bold"),
            text_color=self.accent_color
        ).pack(pady=(0, 6))

        ctk.CTkLabel(
            inner,
            text="Sistema Completo de Serie de Taylor",
            font=ctk.CTkFont(family=FONTS["hero_title"][0], size=22, weight="bold"),
            text_color=THEME["text_main"]
        ).pack(pady=(0, 10))

        ctk.CTkLabel(
            inner,
            text="Esta herramienta abre el sistema completo de Series de Taylor con:\n"
                 "• Teclado matemático integrado y renderizado LaTeX paso a paso\n"
                 "• Derivadas sucesivas, evaluación puntual y análisis de errores\n"
                 "• Gráficas interactivas de polinomios, residuos y exportación",
            font=ctk.CTkFont(family=FONTS["body"][0], size=12),
            text_color=THEME["text_muted"],
            justify="left"
        ).pack(pady=(0, 22))

        self.btn_abrir = ctk.CTkButton(
            inner,
            text="🚀 Abrir Sistema de Serie de Taylor",
            height=42,
            width=260,
            corner_radius=RADIUS["button"],
            fg_color=self.accent_color,
            hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=13, weight="bold"),
            command=self.lanzar_sistema
        )
        self.btn_abrir.pack(pady=(0, 10))

        self.lbl_estado = ctk.CTkLabel(
            inner,
            text="Se abrirá en su propia ventana independiente.",
            font=ctk.CTkFont(family=FONTS["caption"][0], size=11),
            text_color=THEME["text_muted"]
        )
        self.lbl_estado.pack()

    def lanzar_si_no_esta_abierto(self):
        if self._proc is None or self._proc.poll() is not None:
            self.lanzar_sistema()

    def lanzar_sistema(self):
        try:
            if getattr(sys, "frozen", False):
                cmd = [sys.executable, "--taylor"]
            else:
                root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                main_py = os.path.join(root_dir, "main.py")
                cmd = [sys.executable, main_py, "--taylor"]

            self._proc = subprocess.Popen(cmd)
            self.lbl_estado.configure(
                text="✅ Sistema de Serie de Taylor abierto en una ventana independiente.",
                text_color=THEME["success"]
            )
        except Exception as ex:
            self.lbl_estado.configure(
                text=f"❌ No se pudo abrir Serie de Taylor: {ex}",
                text_color=THEME["error"]
            )
