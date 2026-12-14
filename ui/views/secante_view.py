import customtkinter as ctk
import numpy as np

from ui.theme import THEME, FONTS, RADIUS
from ui.views.base_method_view import BaseMethodView
from core.comun import crear_funcion, parsear_tolerancia
from core.secante import secante


class SecanteView(BaseMethodView):
    """Vista moderna para el Método de la Secante."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Método de la Secante",
            category="Método Abierto • Dos puntos iniciales",
            accent_color=THEME["accent_secante"],
            **kwargs
        )

    def _construir_campos_entrada(self, parent):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x")

        # Entrada f(x)
        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=190, corner_radius=RADIUS["input"], placeholder_text="ej. -2x^2 + 3x + 3")
        self.entry_f.insert(0, "-2x^2 + 3x + 3")
        self.entry_f.grid(row=0, column=1, padx=(0, 10))
        self.campos_entry["f"] = self.entry_f

        # x_{i-1}
        ctk.CTkLabel(grid, text="x₋₁ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_xp = ctk.CTkEntry(grid, width=70, corner_radius=RADIUS["input"], placeholder_text="2")
        self.entry_xp.insert(0, "2")
        self.entry_xp.grid(row=0, column=3, padx=(0, 10))
        self.campos_entry["xp"] = self.entry_xp

        # x_i
        ctk.CTkLabel(grid, text="x₀ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_xc = ctk.CTkEntry(grid, width=70, corner_radius=RADIUS["input"], placeholder_text="3")
        self.entry_xc.insert(0, "3")
        self.entry_xc.grid(row=0, column=5, padx=(0, 10))
        self.campos_entry["xc"] = self.entry_xc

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

        for e in [self.entry_f, self.entry_xp, self.entry_xc, self.entry_tol, self.entry_iter]:
            e.bind("<Return>", lambda _ev: self.ejecutar_calculo())

    def _get_columnas_tabla(self):
        cols = ("i", "xp", "xc", "xn", "fc", "fn", "err", "errrel")
        heads = ("i", "xᵢ₋₁", "xᵢ", "xᵢ₊₁", "f(xᵢ)", "f(xᵢ₊₁)", "Error Abs. |xᵢ₊₁ − xᵢ|", "Error Rel. %")
        widths = {"i": 35, "xp": 70, "xc": 70, "xn": 80, "fc": 75, "fn": 75, "err": 110, "errrel": 90}
        return cols, heads, widths

    def validar_entradas(self):
        try:
            f = crear_funcion(self.entry_f.get())
        except Exception:
            self.entry_f.configure(border_color=THEME["error"])
            raise ValueError("La función f(x) tiene un error de sintaxis.")

        try:
            xp = float(self.entry_xp.get())
        except ValueError:
            self.entry_xp.configure(border_color=THEME["error"])
            raise ValueError("El valor de 'x₋₁' debe ser un número válido.")

        try:
            xc = float(self.entry_xc.get())
        except ValueError:
            self.entry_xc.configure(border_color=THEME["error"])
            raise ValueError("El valor de 'x₀' debe ser un número válido.")

        if xp == xc:
            self.entry_xp.configure(border_color=THEME["error"])
            self.entry_xc.configure(border_color=THEME["error"])
            raise ValueError("x₋₁ y x₀ deben ser valores distintos.")

        try:
            tol = parsear_tolerancia(self.entry_tol.get())
        except ValueError:
            self.entry_tol.configure(border_color=THEME["error"])
            raise ValueError("La tolerancia ingresada no es válida.")

        try:
            max_iter = int(self.entry_iter.get())
            if max_iter < 1:
                raise ValueError()
        except ValueError:
            self.entry_iter.configure(border_color=THEME["error"])
            raise ValueError("Las iteraciones máximas deben ser un número entero >= 1.")

        criterio = "porcentual" if "Relativo" in self.opt_criterio.get() else "absoluto"
        return {"f": f, "x_prev": xp, "x_curr": xc, "max_iter": max_iter, "tol": tol, "criterio_error": criterio}

    def _algoritmo(self, **kwargs):
        return secante(**kwargs)

    def _formatear_fila(self, r):
        i, xprev, xcurr, xnext, fp, fc, fn, ea, er = r[:9]
        return (
            i, f"{xprev:.6f}", f"{xcurr:.6f}", f"{xnext:.7f}",
            f"{fc:.4e}", f"{fn:.4e}",
            f"{ea:.4e}", "—" if er is None else f"{er:.4f}%"
        )

    def _dibujar_grafica(self, fig, datos, filas, raiz):
        ax1 = fig.add_subplot(211)
        ax2 = fig.add_subplot(212)

        xp, xc = datos["x_prev"], datos["x_curr"]
        f = datos["f"]
        todos_x = [xp, xc] + [r[3] for r in filas]
        min_x, max_x = min(todos_x), max(todos_x)
        span = max(abs(max_x - min_x), 1.0)
        xs = np.linspace(min_x - span * 0.4, max_x + span * 0.4, 500)
        ys = []
        for x in xs:
            try:
                ys.append(f(float(x)))
            except Exception:
                ys.append(np.nan)

        line_f, = ax1.plot(xs, ys, color=self.accent_color[0], lw=2.2, label="f(x)")
        self.plot_panel.registrar_funcion(ax1, line_f, f)
        ax1.axhline(0, color="gray", lw=0.8, ls="--")

        for r in filas[:3]:
            x1, x2 = r[1], r[2]
            y1, y2 = r[4], r[5]
            ax1.plot([x1, x2], [y1, y2], "o--", alpha=0.7, label=f"Secante {r[0]}")

        ax1.scatter([raiz], [f(raiz)], color="#EF4444", s=90, marker="*", zorder=5, label=f"Raíz ≈ {raiz:.5f}")
        ax1.set_title("Método de la Secante")
        ax1.set_xlabel("x")
        ax1.set_ylabel("f(x)")
        ax1.legend(loc="best")

        ns = [r[0] for r in filas]
        errs = [max(r[7], 1e-16) for r in filas]
        diverge = len(errs) >= 2 and errs[-1] > errs[0] * 1.05
        color_err = "#DC2626" if diverge else self.accent_color[0]
        titulo_err = "Divergencia del Error Absoluto" if diverge else "Convergencia del Error Absoluto"
        ax2.plot(ns, errs, "o-", color=color_err, lw=1.8, ms=4)
        ax2.fill_between(ns, errs, color=color_err, alpha=0.15)
        ax2.set_yscale("log")
        ax2.set_title(titulo_err)
        ax2.set_xlabel("Iteración (i)")
        ax2.set_ylabel("Error (log)")
