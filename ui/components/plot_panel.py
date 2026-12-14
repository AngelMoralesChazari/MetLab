import os
from tkinter import filedialog
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from ui.theme import THEME, FONTS, RADIUS
from ui.mpl_style import aplicar_tema

class PlotPanel(ctk.CTkFrame):
    """
    Panel de gráficas con controles modernos integrados (Zoom, Home, Guardar PNG)
    y soporte de redibujado instantáneo al cambiar de tema Claro/Oscuro.
    """
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_surface"],
            border_color=THEME["border"],
            border_width=1,
            corner_radius=RADIUS["card"],
            **kwargs
        )
        self.pack_propagate(True)

        # Barra de herramientas superior propia (sustituye el toolbar viejo de matplotlib)
        self.toolbar_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.toolbar_frame.pack(fill="x", padx=12, pady=(10, 4))

        self.lbl_title = ctk.CTkLabel(
            self.toolbar_frame,
            text="Visualización Gráfica",
            font=ctk.CTkFont(family=FONTS["section_title"][0], size=FONTS["section_title"][1], weight="bold"),
            text_color=THEME["text_main"]
        )
        self.lbl_title.pack(side="left")

        # Botones de acción propios
        self.btn_save = ctk.CTkButton(
            self.toolbar_frame,
            text="📷 Guardar PNG",
            width=95,
            height=28,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=THEME["bg_surface_subtle"],
            hover_color=THEME["border"],
            text_color=THEME["text_main"],
            command=self.guardar_grafica
        )
        self.btn_save.pack(side="right", padx=(4, 0))

        self.btn_home = ctk.CTkButton(
            self.toolbar_frame,
            text="⟲ Reset Zoom",
            width=85,
            height=28,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=THEME["bg_surface_subtle"],
            hover_color=THEME["border"],
            text_color=THEME["text_main"],
            command=self.reset_zoom
        )
        self.btn_home.pack(side="right", padx=4)

        # Canvas Matplotlib
        self.fig = Figure(figsize=(5.5, 5.0), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.current_draw_callback = None

    def reset_zoom(self):
        if self.current_draw_callback:
            self.redibujar()

    def guardar_grafica(self):
        archivo = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("Imagen PNG", "*.png"), ("Todos los archivos", "*.*")],
            title="Guardar gráfica como PNG"
        )
        if archivo:
            self.fig.savefig(archivo, dpi=200, bbox_inches="tight")

    def redibujar(self, draw_func=None):
        if draw_func:
            self.current_draw_callback = draw_func
        if self.current_draw_callback:
            modo = ctk.get_appearance_mode()
            aplicar_tema(modo)
            self.fig.clear()
            self.current_draw_callback(self.fig)
            self.fig.tight_layout()
            self.canvas.draw()
            self.canvas_widget.update_idletasks()
