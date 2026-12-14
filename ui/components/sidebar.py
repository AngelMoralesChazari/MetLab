import os
import sys
import customtkinter as ctk
from PIL import Image
from ui.theme import THEME, FONTS, RADIUS


class Sidebar(ctk.CTkFrame):
    """
    Barra lateral colapsable con menú scrollable para todos los métodos numéricos:
    - Estado expandido: 220px
    - Estado colapsado: 68px
    """
    WIDTH_EXPANDED = 220
    WIDTH_COLLAPSED = 68

    def __init__(self, master, on_navigate, on_toggle_theme, **kwargs):
        super().__init__(
            master,
            width=self.WIDTH_EXPANDED,
            fg_color=THEME["bg_surface"],
            border_color=THEME["border"],
            border_width=1,
            corner_radius=0,
            **kwargs
        )
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.on_toggle_theme = on_toggle_theme
        self.is_collapsed = False

        # TOP HEADER: LOGO Y BOTÓN HAMBURGUESA / COLAPSO
        self.top = ctk.CTkFrame(self, fg_color="transparent")
        self.top.pack(fill="x", padx=10, pady=(14, 10))

        self.btn_toggle = ctk.CTkButton(
            self.top,
            text="☰",
            width=36,
            height=36,
            corner_radius=RADIUS["button"],
            fg_color="transparent",
            hover_color=THEME["bg_surface_subtle"],
            text_color=THEME["text_main"],
            font=ctk.CTkFont(size=16, weight="bold"),
            command=self.toggle_collapse
        )
        self.btn_toggle.pack(side="right")

        self.brand_frame = ctk.CTkFrame(self.top, fg_color="transparent")
        self.brand_frame.pack(side="left", fill="both", expand=True)

        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        icon_path = os.path.join(base_dir, "assets", "MetLab.png")
        logo_img = None
        if os.path.exists(icon_path):
            try:
                pil_img = Image.open(icon_path)
                logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(24, 24))
            except Exception:
                logo_img = None

        self.lbl_logo = ctk.CTkLabel(
            self.brand_frame,
            text=" MetLab" if logo_img else "🔬 MetLab",
            image=logo_img,
            compound="left",
            font=ctk.CTkFont(family=FONTS["hero_title"][0], size=18, weight="bold"),
            text_color=THEME["accent_primary"]
        )
        self.lbl_logo.pack(anchor="w")

        self.lbl_sub = ctk.CTkLabel(
            self.brand_frame,
            text="Laboratorio Numérico",
            font=ctk.CTkFont(family=FONTS["caption"][0], size=9),
            text_color=THEME["text_muted"]
        )
        self.lbl_sub.pack(anchor="w")

        # Separador
        self.sep = ctk.CTkFrame(self, height=1, fg_color=THEME["border"])
        self.sep.pack(fill="x", padx=12, pady=(0, 6))

        # Área scrollable de navegación
        self.nav_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.nav_scroll.pack(fill="both", expand=True, padx=2, pady=2)

        self.btn_items = {}
        self.section_labels = []

        secciones = [
            (None, [
                ("home", "🏠", "Inicio", THEME["accent_primary"]),
            ]),
            ("CERRADOS", [
                ("biseccion", "◤", "Bisección", THEME["accent_biseccion"]),
                ("falsa_posicion", "◇", "Falsa Posición", THEME["accent_falsa_posicion"]),
            ]),
            ("ABIERTOS (1 EC.)", [
                ("punto_fijo", "↻", "Punto Fijo", THEME["accent_punto_fijo"]),
                ("newton_raphson", "📐", "Newton-Raphson", THEME["accent_newton"]),
                ("secante", "≈", "Secante", THEME["accent_secante"]),
                ("secante_modificado", "δ", "Secante Mod.", THEME["accent_secante_mod"]),
            ]),
            ("RAÍCES MÚLTIPLES", [
                ("nr_multiplicidad", "m×", "N-R Multip. (m)", THEME["accent_multiples"]),
                ("nr_auxiliar_u", "u(x)", "N-R Aux. u(x)", THEME["accent_multiples"]),
                ("secante_multiples", "≈u", "Secante u(x)", THEME["accent_multiples"]),
            ]),
            ("SISTEMAS", [
                ("punto_fijo_sistema", "{G}", "Punto Fijo Sist.", THEME["accent_sistemas"]),
                ("newton_sistema", "J(X)", "Newton Sistemas", THEME["accent_sistemas"]),
            ]),
            ("SERIES", [
                ("taylor", "Σ", "Serie de Taylor", THEME["accent_taylor"]),
            ]),
            ("ANÁLISIS", [
                ("comparacion", "⚡", "Comparar", THEME["accent_comparar"]),
            ]),
        ]

        for sec_titulo, items in secciones:
            lbl = None
            if sec_titulo:
                lbl = ctk.CTkLabel(
                    self.nav_scroll,
                    text=sec_titulo,
                    font=ctk.CTkFont(family=FONTS["badge"][0], size=9, weight="bold"),
                    text_color=THEME["text_muted"]
                )
                lbl.pack(anchor="w", padx=10, pady=(10, 3))

            first_btn = None
            for clave, icon, label, acento in items:
                btn = ctk.CTkButton(
                    self.nav_scroll,
                    text=f"{icon}  {label}",
                    font=ctk.CTkFont(family=FONTS["body_bold"][0], size=11, weight="bold"),
                    anchor="w",
                    height=32,
                    corner_radius=RADIUS["button"],
                    fg_color="transparent",
                    text_color=THEME["text_main"],
                    hover_color=THEME["bg_surface_subtle"],
                    command=lambda c=clave: self._click_nav(c)
                )
                btn.pack(fill="x", padx=6, pady=2)
                if first_btn is None:
                    first_btn = btn
                self.btn_items[clave] = (btn, icon, label, acento)

            if lbl is not None and first_btn is not None:
                self.section_labels.append((lbl, first_btn))

        # Bottom Frame (Switch de Tema)
        self.bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_frame.pack(fill="x", padx=12, pady=12)

        self.switch_theme = ctk.CTkSwitch(
            self.bottom_frame,
            text="Modo Oscuro",
            font=ctk.CTkFont(family=FONTS["body"][0], size=11),
            text_color=THEME["text_main"],
            progress_color=THEME["accent_primary"],
            command=self.on_toggle_theme
        )
        self.switch_theme.pack(anchor="w")

        self.set_active("home")

    def toggle_collapse(self):
        """Alterna entre barra lateral expandida (220px) y colapsada (68px)."""
        self.is_collapsed = not self.is_collapsed

        if self.is_collapsed:
            self.configure(width=self.WIDTH_COLLAPSED)
            self.brand_frame.pack_forget()
            for lbl, _ in self.section_labels:
                lbl.pack_forget()
            self.switch_theme.configure(text="")
            for k, (btn, icon, label, acento) in self.btn_items.items():
                btn.configure(text=icon, anchor="center")
        else:
            self.configure(width=self.WIDTH_EXPANDED)
            self.brand_frame.pack(side="left", fill="both", expand=True)
            for lbl, first_btn in self.section_labels:
                lbl.pack(anchor="w", padx=10, pady=(10, 3), before=first_btn)
            self.switch_theme.configure(text="Modo Oscuro")
            for k, (btn, icon, label, acento) in self.btn_items.items():
                btn.configure(text=f"{icon}  {label}", anchor="w")

    def _click_nav(self, clave):
        self.set_active(clave)
        self.on_navigate(clave)

    def set_active(self, clave):
        for k, (btn, icon, label, acento) in self.btn_items.items():
            if k == clave:
                btn.configure(
                    fg_color=acento,
                    text_color="#FFFFFF"
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=THEME["text_main"]
                )
