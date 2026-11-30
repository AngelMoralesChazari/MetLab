import customtkinter as ctk
from ui.theme import THEME, FONTS, RADIUS

# ==============================================================================
# CONFIGURACIÓN DE TAMAÑO DE TARJETA INDIVIDUAL (Modifica aquí a tu gusto)
# ==============================================================================
PADDING_X_CARD = 16          # Margen horizontal interno
PADDING_Y_CARD = 14          # Margen vertical interno
WRAP_DESC_CARD = 350         # Longitud del texto antes de saltar de línea
# ==============================================================================


class MethodCard(ctk.CTkFrame):
    """
    Tarjeta de método para el Dashboard con padding compacto
    y efecto hover de color de acento.
    """
    def __init__(self, master, icon, title, category, description, accent_color, on_click, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_surface"],
            border_color=THEME["border"],
            border_width=1,
            corner_radius=RADIUS["card"],
            cursor="hand2",
            **kwargs
        )
        self.accent_color = accent_color
        self.on_click = on_click

        # Contenedor interior con padding compacto
        self.inner = ctk.CTkFrame(self, fg_color="transparent")
        self.inner.pack(fill="both", expand=True, padx=PADDING_X_CARD, pady=PADDING_Y_CARD)

        # Fila superior (Ícono y flecha)
        top = ctk.CTkFrame(self.inner, fg_color="transparent")
        top.pack(fill="x", pady=(0, 6))

        self.lbl_icon = ctk.CTkLabel(
            top,
            text=icon,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.accent_color
        )
        self.lbl_icon.pack(side="left")

        self.lbl_arrow = ctk.CTkLabel(
            top,
            text="Entrar →",
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=10, weight="bold"),
            text_color=THEME["text_muted"]
        )
        self.lbl_arrow.pack(side="right")

        # Título
        self.lbl_title = ctk.CTkLabel(
            self.inner,
            text=title,
            font=ctk.CTkFont(family=FONTS["section_title"][0], size=13, weight="bold"),
            text_color=THEME["text_main"],
            anchor="w"
        )
        self.lbl_title.pack(fill="x", pady=(0, 2))

        # Badge de Categoría
        badge_frame = ctk.CTkFrame(self.inner, fg_color=THEME["bg_surface_subtle"], corner_radius=RADIUS["badge"])
        badge_frame.pack(anchor="w", pady=(0, 6))
        self.lbl_cat = ctk.CTkLabel(
            badge_frame,
            text=category.upper(),
            font=ctk.CTkFont(family=FONTS["badge"][0], size=9, weight="bold"),
            text_color=self.accent_color
        )
        self.lbl_cat.pack(padx=7, pady=2)

        # Descripción
        self.lbl_desc = ctk.CTkLabel(
            self.inner,
            text=description,
            font=ctk.CTkFont(family=FONTS["body"][0], size=11),
            text_color=THEME["text_muted"],
            anchor="w",
            justify="left",
            wraplength=WRAP_DESC_CARD
        )
        self.lbl_desc.pack(fill="x")

        # Enlazar eventos de hover y click
        elementos = [self, self.inner, top, self.lbl_icon, self.lbl_arrow, self.lbl_title, badge_frame, self.lbl_cat, self.lbl_desc]
        for w in elementos:
            w.bind("<Button-1>", lambda _e: self.on_click())
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)

    def _on_enter(self, _e):
        self.configure(border_color=self.accent_color)
        self.lbl_arrow.configure(text_color=self.accent_color)

    def _on_leave(self, _e):
        self.configure(border_color=THEME["border"])
        self.lbl_arrow.configure(text_color=THEME["text_muted"])
