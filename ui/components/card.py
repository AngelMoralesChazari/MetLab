import customtkinter as ctk
from ui.theme import THEME, RADIUS

class Card(ctk.CTkFrame):
    """Tarjeta base reutilizable con esquinas redondeadas y borde sutil."""
    def __init__(self, master, border_color=None, fg_color=None, corner_radius=None, **kwargs):
        border = border_color if border_color is not None else THEME["border"]
        fg = fg_color if fg_color is not None else THEME["bg_surface"]
        radius = corner_radius if corner_radius is not None else RADIUS["card"]

        super().__init__(
            master,
            fg_color=fg,
            border_color=border,
            border_width=1,
            corner_radius=radius,
            **kwargs
        )
