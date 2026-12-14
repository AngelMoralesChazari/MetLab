import customtkinter as ctk
import numpy as np

from ui.theme import THEME, FONTS, RADIUS
from ui.views.base_method_view import BaseMethodView
from core.comun import crear_funcion, parsear_tolerancia
from core.biseccion import biseccion


class BiseccionView(BaseMethodView):
    """Vista moderna para el Método de Bisección."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Método de Bisección",
            category="Método Cerrado • División a la mitad",
            accent_color=THEME["accent_biseccion"],
            **kwargs
        )

    def _construir_campos_entrada(self, parent):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x")

        # Entrada f(x)
        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=190, corner_radius=RADIUS["input"], placeholder_text="ej. 3x^2 + 6x - 2")
        self.entry_f.insert(0, "3x^2 + 6x - 2")
        self.entry_f.grid(row=0, column=1, padx=(0, 10))
        self.campos_entry["f"] = self.entry_f

        # a
        ctk.CTkLabel(grid, text="a =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_a = ctk.CTkEntry(grid, width=70, corner_radius=RADIUS["input"], placeholder_text="0")
        self.entry_a.insert(0, "0")
        self.entry_a.grid(row=0, column=3, padx=(0, 10))
        self.campos_entry["a"] = self.entry_a

        # b
        ctk.CTkLabel(grid, text="b =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_b = ctk.CTkEntry(grid, width=70, corner_radius=RADIUS["input"], placeholder_text="2")
        self.entry_b.insert(0, "2")
        self.entry_b.grid(row=0, column=5, padx=(0, 10))
        self.campos_entry["b"] = self.entry_b

        # Tolerancia
        ctk.CTkLabel(grid, text="Tolerancia:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=6, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=100, corner_radius=RADIUS["input"], placeholder_text="1x10^-3")
        self.entry_tol.insert(0, "1x10^-3")
        self.entry_tol.grid(row=0, column=7, padx=(0, 10))
        self.campos_entry["tol"] = self.entry_tol

        # Criterio
        ctk.CTkLabel(grid, text="Criterio:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=8, padx=(0, 4), sticky="e")
        self.opt_criterio = ctk.CTkOptionMenu(
            grid,
            values=["Error Absoluto", "Error Relativo %"],
            width=140,
            corner_radius=RADIUS["input"],
            fg_color=THEME["bg_surface_subtle"],
            button_color=THEME["border"],
            text_color=THEME["text_main"]
        )
        self.opt_criterio.grid(row=0, column=9, padx=(0, 10))

        # Iter máx
        ctk.CTkLabel(grid, text="Iter. máx:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=10, padx=(0, 4), sticky="e")
        self.entry_iter = ctk.CTkEntry(grid, width=65, corner_radius=RADIUS["input"], placeholder_text="50")
        self.entry_iter.insert(0, "50")
        self.entry_iter.grid(row=0, column=11, padx=(0, 12))
        self.campos_entry["iter"] = self.entry_iter

        # Botones
        self.btn_calc = ctk.CTkButton(
            grid,
            text="Calcular",
            width=90,
            height=32,
            corner_radius=RADIUS["button"],
            fg_color=self.accent_color,
            hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.ejecutar_calculo
        )
        self.btn_calc.grid(row=0, column=12, padx=4)

        self.btn_clean = ctk.CTkButton(
            grid,
            text="Limpiar",
            width=80,
            height=32,
            corner_radius=RADIUS["button"],
            fg_color="transparent",
            border_color=THEME["border"],
            border_width=1,
            hover_color=THEME["bg_surface_subtle"],
            text_color=THEME["text_main"],
            font=ctk.CTkFont(family=FONTS["body"][0], size=12),
            command=self.limpiar
        )
        self.btn_clean.grid(row=0, column=13, padx=(4, 0))

        # Binds Return
        for e in [self.entry_f, self.entry_a, self.entry_b, self.entry_tol, self.entry_iter]:
            e.bind("<Return>", lambda _ev: self.ejecutar_calculo())

    def _get_columnas_tabla(self):
        cols = ("n", "a", "b", "c", "fa", "fb", "fc", "err", "errrel")
        heads = ("n", "a", "b", "c (medio)", "f(a)", "f(b)", "f(c)", "Error Abs. (b-a)/2", "Error Rel. %")
        widths = {"n": 35, "a": 70, "b": 70, "c": 80, "fa": 75, "fb": 75, "fc": 75, "err": 110, "errrel": 90}
        return cols, heads, widths

    def validar_entradas(self):
        try:
            f = crear_funcion(self.entry_f.get())
        except Exception:
            self.entry_f.configure(border_color=THEME["error"])
            raise ValueError("La función f(x) tiene un error de sintaxis.")

        try:
            a = float(self.entry_a.get())
        except ValueError:
            self.entry_a.configure(border_color=THEME["error"])
            raise ValueError("El valor de 'a' debe ser un número válido.")

        try:
            b = float(self.entry_b.get())
        except ValueError:
            self.entry_b.configure(border_color=THEME["error"])
            raise ValueError("El valor de 'b' debe ser un número válido.")

        if a >= b:
            self.entry_a.configure(border_color=THEME["error"])
            self.entry_b.configure(border_color=THEME["error"])
            raise ValueError("Debe cumplirse que a < b.")

        try:
            tol = parsear_tolerancia(self.entry_tol.get())
        except ValueError:
            self.entry_tol.configure(border_color=THEME["error"])
            raise ValueError("La tolerancia ingresada no es válida (usa ej. 1x10^-3 o 0.001).")

        try:
            max_iter = int(self.entry_iter.get())
            if max_iter < 1:
                raise ValueError()
        except ValueError:
            self.entry_iter.configure(border_color=THEME["error"])
            raise ValueError("Las iteraciones máximas deben ser un número entero >= 1.")

        criterio = "porcentual" if "Relativo" in self.opt_criterio.get() else "absoluto"
        return {"f": f, "a": a, "b": b, "max_iter": max_iter, "tol": tol, "criterio_error": criterio}

    def _algoritmo(self, **kwargs):
        return biseccion(**kwargs)

    def _formatear_fila(self, r):
        n, ai, bi, c, fa, fb, fc, ea, er = r[:9]
        return (
            n, f"{ai:.6f}", f"{bi:.6f}", f"{c:.7f}",
            f"{fa:.4e}", f"{fb:.4e}", f"{fc:.4e}",
            f"{ea:.4e}", "—" if er is None else f"{er:.4f}%"
        )

    def _dibujar_grafica(self, fig, datos, filas, raiz):
        ax1 = fig.add_subplot(211)
        ax2 = fig.add_subplot(212)

        a, b = datos["a"], datos["b"]
        f = datos["f"]
        span = max(abs(b - a), 1.0)
        xs = np.linspace(a - span * 0.3, b + span * 0.3, 500)
        ys = []
        for x in xs:
            try:
                ys.append(f(float(x)))
            except Exception:
                ys.append(np.nan)

        # Gráfica f(x)
        line_f, = ax1.plot(xs, ys, color=self.accent_color[0], lw=2.2, label="f(x)")
        self.plot_panel.registrar_funcion(ax1, line_f, f)
        ax1.axhline(0, color="gray", lw=0.8, ls="--")
        ax1.axvline(a, color="gray", ls=":", label=f"a={a:g}")
        ax1.axvline(b, color="gray", ls=":", label=f"b={b:g}")

        cs = [r[3] for r in filas]
        fcs = [r[6] for r in filas]
        ax1.scatter(cs, fcs, c=range(1, len(cs) + 1), cmap="viridis", s=35, zorder=4, label="Puntos medios")
        ax1.scatter([raiz], [f(raiz)], color="#EF4444", s=90, marker="*", zorder=5, label=f"Raíz ≈ {raiz:.5f}")
        ax1.set_title("Método de Bisección")
        ax1.set_xlabel("x")
        ax1.set_ylabel("f(x)")
        ax1.legend(loc="best")

        # Gráfica error
        ns = [r[0] for r in filas]
        errs = [r[7] for r in filas]
        ax2.plot(ns, errs, "o-", color=self.accent_color[0], lw=1.8, ms=4)
        ax2.fill_between(ns, errs, color=self.accent_color[0], alpha=0.15)
        ax2.set_yscale("log")
        ax2.set_title("Convergencia del Error Absoluto")
        ax2.set_xlabel("Iteración (n)")
        ax2.set_ylabel("Error (log)")
