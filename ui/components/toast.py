import customtkinter as ctk
from ui.theme import THEME, FONTS, RADIUS

class Toast(ctk.CTkFrame):
    """Banner de notificación / error desplegable dentro de la aplicación."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["error_bg"],
            border_color=THEME["error"],
            border_width=1,
            corner_radius=RADIUS["toast"],
            **kwargs
        )
        self.pack_propagate(True)

        self.lbl_icon = ctk.CTkLabel(
            self,
            text="⚠️",
            font=ctk.CTkFont(size=14),
            text_color=THEME["error"]
        )
        self.lbl_icon.pack(side="left", padx=(12, 6), pady=8)

        self.lbl_msg = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(family=FONTS["body"][0], size=FONTS["body"][1]),
            text_color=THEME["error"],
            anchor="w",
            justify="left",
            wraplength=700
        )
        self.lbl_msg.pack(side="left", fill="x", expand=True, padx=4, pady=8)

        self.btn_cerrar = ctk.CTkButton(
            self,
            text="✕",
            width=24,
            height=24,
            fg_color="transparent",
            hover_color=THEME["border"],
            text_color=THEME["error"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.ocultar
        )
        self.btn_cerrar.pack(side="right", padx=8, pady=8)

    def mostrar(self, mensaje):
        self.lbl_msg.configure(text=mensaje)
        self.pack(fill="x", padx=20, pady=(6, 10))

    def ocultar(self):
        self.pack_forget()
