import customtkinter as ctk
import numpy as np

from ui.theme import THEME, FONTS, RADIUS
from ui.views.base_method_view import BaseMethodView
from core.comun import crear_funcion, parsear_tolerancia
from core.secante_modificado import secante_modificado


class SecanteModificadoView(BaseMethodView):
    """Vista moderna para el Método de la Secante Modificado (perturbación δ)."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Método de la Secante Modificado",
            category="Método Abierto • Perturbación Fraccionaria δ",
            accent_color=THEME["accent_secante_mod"],
            **kwargs
        )

    def _construir_campos_entrada(self, parent):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x")

        # f(x)
        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=185, corner_radius=RADIUS["input"], placeholder_text="ej. exp(-x) - x")
        self.entry_f.insert(0, "exp(-x) - x")
        self.entry_f.grid(row=0, column=1, padx=(0, 8))
        self.campos_entry["f"] = self.entry_f

        # x0
        ctk.CTkLabel(grid, text="x₀ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_x0 = ctk.CTkEntry(grid, width=65, corner_radius=RADIUS["input"], placeholder_text="1")
        self.entry_x0.insert(0, "1")
        self.entry_x0.grid(row=0, column=3, padx=(0, 8))
        self.campos_entry["x0"] = self.entry_x0

        # delta
        ctk.CTkLabel(grid, text="δ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_delta = ctk.CTkEntry(grid, width=70, corner_radius=RADIUS["input"], placeholder_text="0.01")
        self.entry_delta.insert(0, "0.01")
        self.entry_delta.grid(row=0, column=5, padx=(0, 8))
        self.campos_entry["delta"] = self.entry_delta

        # Tolerancia
        ctk.CTkLabel(grid, text="Tol:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=6, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=85, corner_radius=RADIUS["input"], placeholder_text="1x10^-4")
        self.entry_tol.insert(0, "1x10^-4")
        self.entry_tol.grid(row=0, column=7, padx=(0, 8))
        self.campos_entry["tol"] = self.entry_tol

        # Criterio
        self.opt_criterio = ctk.CTkOptionMenu(
            grid,
            values=["Error Absoluto", "Error Relativo %"],
            width=130,
            corner_radius=RADIUS["input"],
            fg_color=THEME["bg_surface_subtle"],
            button_color=THEME["border"],
            text_color=THEME["text_main"]
        )
        self.opt_criterio.grid(row=0, column=8, padx=(0, 8))

        # Iter máx
        ctk.CTkLabel(grid, text="Iter:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=9, padx=(0, 4), sticky="e")
        self.entry_iter = ctk.CTkEntry(grid, width=50, corner_radius=RADIUS["input"], placeholder_text="50")
        self.entry_iter.insert(0, "50")
        self.entry_iter.grid(row=0, column=10, padx=(0, 10))
        self.campos_entry["iter"] = self.entry_iter

        # Botones
        ctk.CTkButton(
            grid, text="Calcular", width=85, height=32, corner_radius=RADIUS["button"],
            fg_color=self.accent_color, hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.ejecutar_calculo
        ).grid(row=0, column=11, padx=4)

        ctk.CTkButton(
            grid, text="Limpiar", width=70, height=32, corner_radius=RADIUS["button"],
            fg_color="transparent", border_color=THEME["border"], border_width=1,
            hover_color=THEME["bg_surface_subtle"], text_color=THEME["text_main"],
            font=ctk.CTkFont(family=FONTS["body"][0], size=12),
            command=self.limpiar
        ).grid(row=0, column=12, padx=(4, 0))

        for e in [self.entry_f, self.entry_x0, self.entry_delta, self.entry_tol, self.entry_iter]:
            e.bind("<Return>", lambda _ev: self.ejecutar_calculo())

    def _get_columnas_tabla(self):
        cols = ("i", "xi", "fx", "fxp", "xn", "fn", "err", "errrel")
        heads = ("i", "xᵢ", "f(xᵢ)", "f(xᵢ+δxᵢ)", "xᵢ₊₁", "f(xᵢ₊₁)", "Error Abs.", "Error Rel. %")
        widths = {"i": 35, "xi": 80, "fx": 80, "fxp": 90, "xn": 85, "fn": 80, "err": 95, "errrel": 85}
        return cols, heads, widths

    def validar_entradas(self):
        try:
            f = crear_funcion(self.entry_f.get())
        except Exception:
            self.entry_f.configure(border_color=THEME["error"])
            raise ValueError("La función f(x) tiene un error de sintaxis.")

        try:
            x0 = float(self.entry_x0.get())
        except ValueError:
            self.entry_x0.configure(border_color=THEME["error"])
            raise ValueError("El valor inicial x₀ debe ser un número válido.")

        try:
            delta = float(self.entry_delta.get())
            if delta == 0:
                raise ValueError()
        except ValueError:
            self.entry_delta.configure(border_color=THEME["error"])
            raise ValueError("El valor de δ (delta) debe ser un número distinto de 0.")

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
            raise ValueError("Las iteraciones máximas deben ser un entero >= 1.")

        criterio = "porcentual" if "Relativo" in self.opt_criterio.get() else "absoluto"
        return {"f": f, "x0": x0, "delta": delta, "max_iter": max_iter, "tol": tol, "criterio_error": criterio}

    def _algoritmo(self, **kwargs):
        return secante_modificado(**kwargs)

    def _formatear_fila(self, r):
        i, xi, fx, fxp, xn, fn, ea, er = r
        return (i, f"{xi:.6f}", f"{fx:.4e}", f"{fxp:.4e}", f"{xn:.7f}", f"{fn:.4e}", f"{ea:.4e}", "—" if er is None else f"{er:.4f}%")

    def _dibujar_grafica(self, fig, datos, filas, raiz):
        ax1 = fig.add_subplot(211)
        ax2 = fig.add_subplot(212)

        f = datos["f"]
        todos_x = [r[1] for r in filas] + [raiz]
        min_x, max_x = min(todos_x), max(todos_x)
        span = max(abs(max_x - min_x), 1.0)
        xs = np.linspace(min_x - span * 0.4, max_x + span * 0.4, 400)

        ys = []
        for x in xs:
            try:
                ys.append(f(float(x)))
            except Exception:
                ys.append(np.nan)

        line_f, = ax1.plot(xs, ys, color=self.accent_color[0], lw=2.2, label="f(x)")
        self.plot_panel.registrar_funcion(ax1, line_f, f)
        ax1.axhline(0, color="gray", lw=0.8, ls="--")

        pts_x = [r[4] for r in filas]
        pts_y = [r[5] for r in filas]
        ax1.scatter(pts_x, pts_y, c=range(1, len(pts_x) + 1), cmap="viridis", s=35, zorder=4, label="Aproximaciones")
        ax1.scatter([raiz], [f(raiz)], color="#EF4444", s=90, marker="*", zorder=5, label=f"Raíz ≈ {raiz:.5f}")
        ax1.set_title(f"Secante Modificado (δ = {datos['delta']:g})")
        ax1.set_xlabel("x")
        ax1.set_ylabel("f(x)")
        ax1.legend(loc="best")

        ns = [r[0] for r in filas]
        errs = [max(r[6], 1e-16) for r in filas]
        diverge = len(errs) >= 2 and errs[-1] > errs[0] * 1.05
        color_err = "#DC2626" if diverge else self.accent_color[0]
        titulo_err = "Divergencia del Error Absoluto" if diverge else "Convergencia del Error Absoluto"
        ax2.plot(ns, errs, "o-", color=color_err, lw=1.8, ms=4)
        ax2.fill_between(ns, errs, color=color_err, alpha=0.15)
        ax2.set_yscale("log")
        ax2.set_title(titulo_err)
        ax2.set_xlabel("Iteración (i)")
        ax2.set_ylabel("Error (log)")
