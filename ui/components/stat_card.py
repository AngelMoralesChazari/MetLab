import customtkinter as ctk
from ui.theme import THEME, FONTS, RADIUS

class StatCard(ctk.CTkFrame):
    """Mini-tarjeta de estadística con número grande y etiqueta de soporte."""
    def __init__(self, master, label="Métrica", value="—", accent_color=None, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_surface"],
            border_color=THEME["border"],
            border_width=1,
            corner_radius=RADIUS["card"],
            **kwargs
        )
        self.accent_color = accent_color or THEME["accent_primary"]

        self.lbl_titulo = ctk.CTkLabel(
            self,
            text=label.upper(),
            font=ctk.CTkFont(family=FONTS["stat_label"][0], size=FONTS["stat_label"][1], weight="bold"),
            text_color=THEME["text_muted"],
            anchor="w"
        )
        self.lbl_titulo.pack(fill="x", padx=14, pady=(10, 2))

        self.lbl_valor = ctk.CTkLabel(
            self,
            text=str(value),
            font=ctk.CTkFont(family=FONTS["stat_number"][0], size=FONTS["stat_number"][1], weight="bold"),
            text_color=self.accent_color,
            anchor="w"
        )
        self.lbl_valor.pack(fill="x", padx=14, pady=(0, 10))

    def set_value(self, val, color=None):
        self.lbl_valor.configure(text=str(val))
        if color:
            self.lbl_valor.configure(text_color=color)
