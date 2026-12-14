import tkinter as tk
import customtkinter as ctk
from ui.theme import THEME, FONTS, RADIUS


class MathKeyboard(ctk.CTkFrame):
    """
    Teclado matemático compacto optimizado para escritorio (sin teclado numérico redundante).
    Incluye pestañas [Símbolos] y [f(x)], y se enlaza automáticamente al CTkEntry activo.
    """
    def __init__(self, master, on_confirm=None, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_surface"],
            border_color=THEME["border"],
            border_width=1,
            corner_radius=RADIUS["card"],
            **kwargs
        )
        self.on_confirm = on_confirm
        self._target_entry = None
        self._visible = False
        self._pack_kwargs = {}

        self._crear_ui()

    def _crear_ui(self):
        # Barra superior: pestañas [Símbolos], [f(x)] + cerrar
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=(6, 4))

        ctk.CTkLabel(
            top,
            text="⌨ Teclado Matemático",
            font=ctk.CTkFont(family=FONTS["badge"][0], size=10, weight="bold"),
            text_color=THEME["text_muted"]
        ).pack(side="left", padx=(4, 10))

        self.tab_var = ctk.StringVar(value="Símbolos")
        self.seg_tabs = ctk.CTkSegmentedButton(
            top,
            values=["Símbolos", "f(x)"],
            variable=self.tab_var,
            command=self._cambiar_pestana,
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=11, weight="bold"),
            corner_radius=RADIUS["button"],
            selected_color=THEME["accent_primary"],
            selected_hover_color=THEME["accent_hover"],
            height=26
        )
        self.seg_tabs.pack(side="left", expand=True)

        self.btn_cerrar = ctk.CTkButton(
            top,
            text="✕",
            width=26,
            height=26,
            corner_radius=RADIUS["button"],
            fg_color="transparent",
            hover_color=THEME["bg_surface_subtle"],
            text_color=THEME["text_muted"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.ocultar
        )
        self.btn_cerrar.pack(side="right")

        # Contenedor de paneles
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="x", padx=8, pady=(0, 8))

        self.panel_simbolos = self._crear_panel_simbolos(self.container)
        self.panel_fx = self._crear_panel_fx(self.container)

        self.panel_simbolos.pack(fill="x")

    def _crear_boton(self, parent, texto, accion, tipo="normal"):
        if tipo == "op":
            fg = THEME["bg_surface_subtle"]
            tc = THEME["accent_primary"]
            hov = THEME["border"]
            fnt = ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold")
        elif tipo == "enter":
            fg = THEME["accent_primary"]
            tc = "#FFFFFF"
            hov = THEME["accent_hover"]
            fnt = ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold")
        else:
            fg = THEME["bg_surface"]
            tc = THEME["text_main"]
            hov = THEME["bg_surface_subtle"]
            fnt = ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold")

        return ctk.CTkButton(
            parent,
            text=texto,
            height=30,
            corner_radius=6,
            fg_color=fg,
            hover_color=hov,
            text_color=tc,
            border_color=THEME["border"],
            border_width=1 if tipo != "enter" else 0,
            font=fnt,
            command=lambda a=accion: self._manejar_tecla(a)
        )

    def _crear_panel_simbolos(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        for c in range(5):
            frame.columnconfigure(c, weight=1)

        filas = [
            [("x", "x", "normal"), ("y", "y", "normal"), ("z", "z", "normal"), ("π", "pi", "normal"), ("e", "E", "normal")],
            [("x²", ("^2", "wrap_pow2"), "normal"), ("xⁿ", ("^", "wrap_pow"), "normal"),
             ("√", ("sqrt(", "wrap_sqrt"), "normal"), ("ⁿ√", ("root(x, 3)", "wrap_nroot"), "normal"),
             ("|x|", ("abs(", "wrap_abs"), "normal")],
            [("(", "(", "normal"), (")", ")", "normal"), ("a/b", ("/", "wrap_frac"), "op"),
             ("exp", "exp(", "op"), ("ln", "ln(", "op")],
            [(",", ",", "normal"), ("←", self._mover_izq, "normal"), ("→", self._mover_der, "normal"),
             ("⌫", self._backspace, "op"), ("↵", self._confirmar, "enter")],
        ]

        for r_idx, fila in enumerate(filas):
            for c_idx, (txt, act, tipo) in enumerate(fila):
                btn = self._crear_boton(frame, txt, act, tipo)
                btn.grid(row=r_idx, column=c_idx, padx=2, pady=2, sticky="ew")

        return frame

    def _crear_panel_fx(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        for c in range(5):
            frame.columnconfigure(c, weight=1)

        funcs = [
            [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("exp", "exp("), ("ln", "ln(")],
            [("asin", "asin("), ("acos", "acos("), ("atan", "atan("), ("log₁₀", "log10("), ("log₂", "log2(")],
            [("sinh", "sinh("), ("cosh", "cosh("), ("tanh", "tanh("), ("cbrt", "cbrt("), ("C", self._limpiar_input)],
        ]

        for r_idx, fila in enumerate(funcs):
            for c_idx, (txt, act) in enumerate(fila):
                tipo = "enter" if txt == "C" else "op"
                btn = self._crear_boton(frame, txt, act, tipo)
                btn.grid(row=r_idx, column=c_idx, padx=2, pady=2, sticky="ew")

        return frame

    def _cambiar_pestana(self, tab):
        self.panel_simbolos.pack_forget()
        self.panel_fx.pack_forget()
        if tab == "Símbolos":
            self.panel_simbolos.pack(fill="x")
        else:
            self.panel_fx.pack(fill="x")

    def mostrar_para(self, entry_widget, **pack_kwargs):
        """Enlaza el teclado a un CTkEntry y lo muestra automáticamente."""
        self._target_entry = entry_widget
        if pack_kwargs:
            self._pack_kwargs = pack_kwargs
        if not self._visible:
            kwargs = self._pack_kwargs or {"side": "bottom", "fill": "x", "padx": 10, "pady": (0, 10)}
            self.pack(**kwargs)
            self._visible = True

    def ocultar(self):
        if self._visible:
            self.pack_forget()
            self._visible = False

    def _get_tk_entry(self):
        if self._target_entry is None:
            return None
        return getattr(self._target_entry, "_entry", self._target_entry)

    def _insertar(self, texto, mover_cursor_atras=0):
        tk_entry = self._get_tk_entry()
        if tk_entry is None:
            return
        tk_entry.focus_set()
        try:
            if tk_entry.selection_present():
                tk_entry.delete("sel.first", "sel.last")
        except tk.TclError:
            pass
        pos = tk_entry.index("insert")
        tk_entry.insert(pos, texto)
        if mover_cursor_atras > 0:
            tk_entry.icursor(pos + len(texto) - mover_cursor_atras)

    def _obtener_seleccion(self):
        tk_entry = self._get_tk_entry()
        if tk_entry is None:
            return ""
        try:
            if tk_entry.selection_present():
                return tk_entry.selection_get()
        except tk.TclError:
            pass
        return ""

    def _manejar_tecla(self, accion):
        if callable(accion):
            accion()
            return

        sel = self._obtener_seleccion()

        if isinstance(accion, tuple):
            _, comp = accion
            if comp == "wrap_pow2":
                self._insertar(f"({sel})^2" if sel else "^2")
            elif comp == "wrap_pow":
                self._insertar(f"({sel})^" if sel else "^")
            elif comp == "wrap_sqrt":
                if sel:
                    self._insertar(f"sqrt({sel})")
                else:
                    self._insertar("sqrt()", mover_cursor_atras=1)
            elif comp == "wrap_abs":
                if sel:
                    self._insertar(f"abs({sel})")
                else:
                    self._insertar("abs()", mover_cursor_atras=1)
            elif comp == "wrap_frac":
                self._insertar(f"({sel})/" if sel else "/")
            elif comp == "wrap_nroot":
                self._insertar(f"root({sel}, 3)" if sel else "root(x, 3)")
        elif isinstance(accion, str):
            if accion.endswith("("):
                if sel:
                    self._insertar(f"{accion}{sel})")
                else:
                    self._insertar(f"{accion})", mover_cursor_atras=1)
            else:
                self._insertar(accion)

    def _backspace(self):
        tk_entry = self._get_tk_entry()
        if tk_entry is None:
            return
        tk_entry.focus_set()
        try:
            if tk_entry.selection_present():
                tk_entry.delete("sel.first", "sel.last")
                return
        except tk.TclError:
            pass
        pos = tk_entry.index("insert")
        if pos > 0:
            tk_entry.delete(pos - 1, pos)

    def _limpiar_input(self):
        tk_entry = self._get_tk_entry()
        if tk_entry is not None:
            tk_entry.delete(0, "end")
            tk_entry.focus_set()

    def _mover_izq(self):
        tk_entry = self._get_tk_entry()
        if tk_entry is not None:
            tk_entry.focus_set()
            pos = tk_entry.index("insert")
            tk_entry.icursor(max(0, pos - 1))

    def _mover_der(self):
        tk_entry = self._get_tk_entry()
        if tk_entry is not None:
            tk_entry.focus_set()
            pos = tk_entry.index("insert")
            tk_entry.icursor(min(len(tk_entry.get()), pos + 1))

    def _confirmar(self):
        self.ocultar()
        if self.on_confirm:
            self.on_confirm()
