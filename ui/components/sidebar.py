import customtkinter as ctk
from ui.theme import THEME, FONTS, RADIUS

class Sidebar(ctk.CTkFrame):
    """
    Barra lateral con soporte de colapso y expansión dinámica:
    - Estado expandido: 220px con textos, íconos y logo.
    - Estado colapsado: 68px solo con íconos compactos para maximizar el espacio de trabajo.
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

        # -------------------------------------------------------------
        # TOP HEADER: LOGO Y BOTÓN HAMBURGUESA / COLAPSO
        # -------------------------------------------------------------
        self.top = ctk.CTkFrame(self, fg_color="transparent")
        self.top.pack(fill="x", padx=10, pady=(16, 12))

        # Botón para colapsar/expandir el panel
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

        self.lbl_logo = ctk.CTkLabel(
            self.brand_frame,
            text="🔬 MetLab",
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
        self.sep.pack(fill="x", padx=12, pady=(0, 12))

        # Menú de navegación
        self.lbl_menu = ctk.CTkLabel(
            self,
            text="NAVEGACIÓN",
            font=ctk.CTkFont(family=FONTS["badge"][0], size=9, weight="bold"),
            text_color=THEME["text_muted"]
        )
        self.lbl_menu.pack(anchor="w", padx=16, pady=(0, 6))

        self.btn_items = {}
        self.rutas = [
            ("home", "🏠", "Inicio", THEME["accent_primary"]),
            ("biseccion", "◤", "Bisección", THEME["accent_biseccion"]),
            ("falsa_posicion", "◇", "Falsa Posición", THEME["accent_falsa_posicion"]),
            ("secante", "≈", "Secante", THEME["accent_secante"]),
            ("comparacion", "⚡", "Comparar", THEME["accent_comparar"]),
        ]

        for clave, icon, label, acento in self.rutas:
            btn = ctk.CTkButton(
                self,
                text=f"{icon}  {label}",
                font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
                anchor="w",
                height=38,
                corner_radius=RADIUS["button"],
                fg_color="transparent",
                text_color=THEME["text_main"],
                hover_color=THEME["bg_surface_subtle"],
                command=lambda c=clave: self._click_nav(c)
            )
            btn.pack(fill="x", padx=10, pady=3)
            self.btn_items[clave] = (btn, icon, label, acento)

        # Espacio expandible
        spacer = ctk.CTkFrame(self, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        # Bottom Frame (Switch de Tema)
        self.bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_frame.pack(fill="x", padx=12, pady=16)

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
            self.lbl_menu.pack_forget()
            self.switch_theme.configure(text="")
            # En modo colapsado, mostrar solo los íconos centrados
            for k, (btn, icon, label, acento) in self.btn_items.items():
                btn.configure(text=icon, anchor="center")
        else:
            self.configure(width=self.WIDTH_EXPANDED)
            self.brand_frame.pack(side="left", fill="both", expand=True)
            self.lbl_menu.pack(anchor="w", padx=16, pady=(0, 6))
            self.switch_theme.configure(text="Modo Oscuro")
            # En modo expandido, restaurar ícono y texto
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
