import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from ui.theme import THEME, FONTS

class IterTable(ctk.CTkFrame):
    """
    Tabla de iteraciones construida con ttk.Treeview personalizado,
    con filas alternadas (zebra), scrollbars CTkScrollbar y colores dinámicos
    según el modo Claro/Oscuro.
    """
    def __init__(self, master, columns, headings, widths=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.columns = columns
        self.headings = headings
        self.widths = widths or {}

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Contenedor para Treeview
        self.frame_tree = tk.Frame(self, bg=THEME["bg_surface"][0])
        self.frame_tree.grid(row=0, column=0, sticky="nsew")
        self.frame_tree.grid_rowconfigure(0, weight=1)
        self.frame_tree.grid_columnconfigure(0, weight=1)

        self.style = ttk.Style(self)
        self.tree = ttk.Treeview(
            self.frame_tree,
            columns=self.columns,
            show="headings",
            selectmode="browse",
            style="MetLab.Treeview"
        )
        self.tree.grid(row=0, column=0, sticky="nsew")

        # Configurar columnas
        for col, head in zip(self.columns, self.headings):
            self.tree.heading(col, text=head)
            w = self.widths.get(col, 95)
            self.tree.column(col, width=w, anchor="center")

        # Scrollbars con CTkScrollbar
        self.sy = ctk.CTkScrollbar(self, orientation="vertical", command=self.tree.yview)
        self.sy.grid(row=0, column=1, sticky="ns", padx=(4, 0))

        self.sx = ctk.CTkScrollbar(self, orientation="horizontal", command=self.tree.xview)
        self.sx.grid(row=1, column=0, sticky="ew", pady=(4, 0))

        self.tree.configure(yscrollcommand=self.sy.set, xscrollcommand=self.sx.set)

        self.actualizar_estilo(ctk.get_appearance_mode())

    def actualizar_estilo(self, modo="Light"):
        idx = 0 if modo.lower() == "light" else 1

        bg_surface = THEME["bg_surface"][idx]
        text_main = THEME["text_main"][idx]
        hdr_bg = THEME["table_header_bg"][idx]
        hdr_fg = THEME["table_header_fg"][idx]
        row_even = THEME["table_row_even"][idx]
        row_odd = THEME["table_row_odd"][idx]
        sel_bg = THEME["table_select_bg"][idx]
        sel_fg = THEME["table_select_fg"][idx]

        self.frame_tree.configure(bg=bg_surface)

        # Configuración del estilo Treeview
        self.style.theme_use("clam")
        self.style.configure(
            "MetLab.Treeview",
            background=bg_surface,
            foreground=text_main,
            fieldbackground=bg_surface,
            rowheight=32,
            font=FONTS["mono_sm"],
            borderwidth=0,
            relief="flat"
        )
        self.style.configure(
            "MetLab.Treeview.Heading",
            background=hdr_bg,
            foreground=hdr_fg,
            relief="flat",
            borderwidth=0,
            font=(FONTS["body_bold"][0], FONTS["body_bold"][1], "bold")
        )
        self.style.map(
            "MetLab.Treeview.Heading",
            background=[("active", hdr_bg)],
            foreground=[("active", hdr_fg)]
        )
        self.style.map(
            "MetLab.Treeview",
            background=[("selected", sel_bg)],
            foreground=[("selected", sel_fg)]
        )

        # Configurar tags zebra
        self.tree.tag_configure("even", background=row_even, foreground=text_main)
        self.tree.tag_configure("odd", background=row_odd, foreground=text_main)

    def limpiar(self):
        self.tree.delete(*self.tree.get_children())

    def insertar_fila(self, valores, is_even=False):
        tag = "even" if is_even else "odd"
        self.tree.insert("", "end", values=valores, tags=(tag,))

    def get_todas_filas(self):
        filas = []
        for item in self.tree.get_children():
            filas.append(self.tree.item(item)["values"])
        return filas
