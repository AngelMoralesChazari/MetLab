import customtkinter as ctk
import numpy as np

from ui.theme import THEME, FONTS, RADIUS
from ui.views.base_method_view import BaseMethodView
from core.comun import crear_funcion, parsear_tolerancia
from core.raices_multiples import (
    newton_multiplicidad,
    newton_auxiliar_u,
    secante_raices_multiples,
)


def _graficar_raices_multiples(fig, plot_panel, accent_color, titulo, f, x_pts, errs, ns, raiz):
    ax1 = fig.add_subplot(211)
    ax2 = fig.add_subplot(212)

    min_x, max_x = min(x_pts), max(x_pts)
    span = max(abs(max_x - min_x), 1.0)
    xs = np.linspace(min_x - span * 0.4, max_x + span * 0.4, 400)

    ys = []
    for x in xs:
        try:
            ys.append(f(float(x)))
        except Exception:
            ys.append(np.nan)

    line_f, = ax1.plot(xs, ys, color=accent_color[0], lw=2.2, label="f(x)")
    plot_panel.registrar_funcion(ax1, line_f, f)
    ax1.axhline(0, color="gray", lw=0.8, ls="--")
    ax1.scatter(x_pts, [f(x) for x in x_pts], c=range(len(x_pts)), cmap="viridis", s=35, zorder=4, label="Iteraciones")
    ax1.scatter([raiz], [f(raiz)], color="#EF4444", s=95, marker="*", zorder=5, label=f"Raíz múltiple ≈ {raiz:.5f}")
    ax1.set_title(titulo)
    ax1.set_xlabel("x")
    ax1.set_ylabel("f(x)")
    ax1.legend(loc="best")

    errs_plot = [max(e, 1e-16) for e in errs]
    diverge = len(errs_plot) >= 2 and errs_plot[-1] > errs_plot[0] * 1.05
    color_err = "#DC2626" if diverge else accent_color[0]
    titulo_err = "Divergencia del Error Absoluto" if diverge else "Convergencia del Error Absoluto"
    ax2.plot(ns, errs_plot, "o-", color=color_err, lw=1.8, ms=4)
    ax2.fill_between(ns, errs_plot, color=color_err, alpha=0.15)
    ax2.set_yscale("log")
    ax2.set_title(titulo_err)
    ax2.set_xlabel("Iteración (i)")
    ax2.set_ylabel("Error (log)")


class NewtonMultiplicidadView(BaseMethodView):
    """Newton-Raphson modificado por factor de multiplicidad m."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Newton-Raphson por Multiplicidad (m)",
            category="Raíces Múltiples • xᵢ₊₁ = xᵢ − m·f(xᵢ)/f'(xᵢ)",
            accent_color=THEME["accent_multiples"],
            **kwargs
        )

    def _construir_campos_entrada(self, parent):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x")

        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=155, corner_radius=RADIUS["input"], placeholder_text="x^3 - 3x + 2")
        self.entry_f.insert(0, "x^3 - 3x + 2")
        self.entry_f.grid(row=0, column=1, padx=(0, 8))
        self.campos_entry["f"] = self.entry_f

        ctk.CTkLabel(grid, text="f'(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_df = ctk.CTkEntry(grid, width=115, corner_radius=RADIUS["input"], placeholder_text="(auto si vacío)")
        self.entry_df.insert(0, "3x^2 - 3")
        self.entry_df.grid(row=0, column=3, padx=(0, 8))
        self.campos_entry["df"] = self.entry_df

        ctk.CTkLabel(grid, text="m =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_m = ctk.CTkEntry(grid, width=45, corner_radius=RADIUS["input"], placeholder_text="2")
        self.entry_m.insert(0, "2")
        self.entry_m.grid(row=0, column=5, padx=(0, 8))
        self.campos_entry["m"] = self.entry_m

        ctk.CTkLabel(grid, text="x₀ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=6, padx=(0, 4), sticky="e")
        self.entry_x0 = ctk.CTkEntry(grid, width=55, corner_radius=RADIUS["input"], placeholder_text="2")
        self.entry_x0.insert(0, "2")
        self.entry_x0.grid(row=0, column=7, padx=(0, 8))
        self.campos_entry["x0"] = self.entry_x0

        ctk.CTkLabel(grid, text="Tol:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=8, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=80, corner_radius=RADIUS["input"], placeholder_text="1x10^-5")
        self.entry_tol.insert(0, "1x10^-5")
        self.entry_tol.grid(row=0, column=9, padx=(0, 8))
        self.campos_entry["tol"] = self.entry_tol

        self.opt_criterio = ctk.CTkOptionMenu(
            grid, values=["Error Absoluto", "Error Relativo %"], width=125,
            corner_radius=RADIUS["input"], fg_color=THEME["bg_surface_subtle"],
            button_color=THEME["border"], text_color=THEME["text_main"]
        )
        self.opt_criterio.grid(row=0, column=10, padx=(0, 8))

        ctk.CTkLabel(grid, text="Iter:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=11, padx=(0, 4), sticky="e")
        self.entry_iter = ctk.CTkEntry(grid, width=45, corner_radius=RADIUS["input"], placeholder_text="50")
        self.entry_iter.insert(0, "50")
        self.entry_iter.grid(row=0, column=12, padx=(0, 8))
        self.campos_entry["iter"] = self.entry_iter

        ctk.CTkButton(
            grid, text="Calcular", width=80, height=32, corner_radius=RADIUS["button"],
            fg_color=self.accent_color, hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.ejecutar_calculo
        ).grid(row=0, column=13, padx=3)

        ctk.CTkButton(
            grid, text="Limpiar", width=65, height=32, corner_radius=RADIUS["button"],
            fg_color="transparent", border_color=THEME["border"], border_width=1,
            hover_color=THEME["bg_surface_subtle"], text_color=THEME["text_main"],
            font=ctk.CTkFont(family=FONTS["body"][0], size=12),
            command=self.limpiar
        ).grid(row=0, column=14, padx=(3, 0))

        for e in [self.entry_f, self.entry_df, self.entry_m, self.entry_x0, self.entry_tol, self.entry_iter]:
            e.bind("<Return>", lambda _ev: self.ejecutar_calculo())

    def _get_columnas_tabla(self):
        cols = ("i", "xi", "fx", "dfx", "xn", "fn", "err", "errrel")
        heads = ("i", "xᵢ", "f(xᵢ)", "f'(xᵢ)", "xᵢ₊₁", "f(xᵢ₊₁)", "Error Abs.", "Error Rel. %")
        widths = {"i": 35, "xi": 80, "fx": 80, "dfx": 80, "xn": 85, "fn": 80, "err": 95, "errrel": 85}
        return cols, heads, widths

    def validar_entradas(self):
        try:
            f = crear_funcion(self.entry_f.get())
        except Exception:
            self.entry_f.configure(border_color=THEME["error"])
            raise ValueError("La función f(x) tiene un error de sintaxis.")

        df_txt = self.entry_df.get().strip()
        if df_txt:
            try:
                df = crear_funcion(df_txt)
            except Exception:
                self.entry_df.configure(border_color=THEME["error"])
                raise ValueError("La derivada f'(x) tiene un error de sintaxis.")
        else:
            df = None

        try:
            m = float(self.entry_m.get())
            if m <= 0:
                raise ValueError()
        except ValueError:
            self.entry_m.configure(border_color=THEME["error"])
            raise ValueError("La multiplicidad m debe ser un número positivo (> 0).")

        try:
            x0 = float(self.entry_x0.get())
        except ValueError:
            self.entry_x0.configure(border_color=THEME["error"])
            raise ValueError("El valor inicial x₀ debe ser un número válido.")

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
        return {"f": f, "x0": x0, "m": m, "df": df, "max_iter": max_iter, "tol": tol, "criterio_error": criterio}

    def _algoritmo(self, **kwargs):
        return newton_multiplicidad(**kwargs)

    def _formatear_fila(self, r):
        i, xi, fx, dfx, xn, fn, ea, er = r
        return (i, f"{xi:.6f}", f"{fx:.4e}", f"{dfx:.4e}", f"{xn:.7f}", f"{fn:.4e}", f"{ea:.4e}", "—" if er is None else f"{er:.4f}%")

    def _dibujar_grafica(self, fig, datos, filas, raiz):
        _graficar_raices_multiples(
            fig, self.plot_panel, self.accent_color,
            f"Newton-Raphson Modificado (m = {datos['m']:g})",
            datos["f"], [r[1] for r in filas] + [raiz], [r[6] for r in filas], [r[0] for r in filas], raiz
        )


class NewtonAuxiliarUView(BaseMethodView):
    """Newton-Raphson modificado con función auxiliar u(x) = f(x)/f'(x)."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Newton-Raphson con Función Auxiliar u(x)",
            category="Raíces Múltiples • u(x) = f(x)/f'(x) (Sin conocer m)",
            accent_color=THEME["accent_multiples"],
            **kwargs
        )

    def _construir_campos_entrada(self, parent):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x")

        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=145, corner_radius=RADIUS["input"], placeholder_text="x^3 - 3x + 2")
        self.entry_f.insert(0, "x^3 - 3x + 2")
        self.entry_f.grid(row=0, column=1, padx=(0, 6))
        self.campos_entry["f"] = self.entry_f

        ctk.CTkLabel(grid, text="f'(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_df = ctk.CTkEntry(grid, width=105, corner_radius=RADIUS["input"], placeholder_text="(auto)")
        self.entry_df.insert(0, "3x^2 - 3")
        self.entry_df.grid(row=0, column=3, padx=(0, 6))
        self.campos_entry["df"] = self.entry_df

        ctk.CTkLabel(grid, text="f''(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_d2f = ctk.CTkEntry(grid, width=85, corner_radius=RADIUS["input"], placeholder_text="(auto)")
        self.entry_d2f.insert(0, "6x")
        self.entry_d2f.grid(row=0, column=5, padx=(0, 6))
        self.campos_entry["d2f"] = self.entry_d2f

        ctk.CTkLabel(grid, text="x₀ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=6, padx=(0, 4), sticky="e")
        self.entry_x0 = ctk.CTkEntry(grid, width=50, corner_radius=RADIUS["input"], placeholder_text="2")
        self.entry_x0.insert(0, "2")
        self.entry_x0.grid(row=0, column=7, padx=(0, 6))
        self.campos_entry["x0"] = self.entry_x0

        ctk.CTkLabel(grid, text="Tol:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=8, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=75, corner_radius=RADIUS["input"], placeholder_text="1x10^-5")
        self.entry_tol.insert(0, "1x10^-5")
        self.entry_tol.grid(row=0, column=9, padx=(0, 6))
        self.campos_entry["tol"] = self.entry_tol

        self.opt_criterio = ctk.CTkOptionMenu(
            grid, values=["Error Absoluto", "Error Relativo %"], width=120,
            corner_radius=RADIUS["input"], fg_color=THEME["bg_surface_subtle"],
            button_color=THEME["border"], text_color=THEME["text_main"]
        )
        self.opt_criterio.grid(row=0, column=10, padx=(0, 6))

        ctk.CTkLabel(grid, text="Iter:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=11, padx=(0, 4), sticky="e")
        self.entry_iter = ctk.CTkEntry(grid, width=45, corner_radius=RADIUS["input"], placeholder_text="50")
        self.entry_iter.insert(0, "50")
        self.entry_iter.grid(row=0, column=12, padx=(0, 8))
        self.campos_entry["iter"] = self.entry_iter

        ctk.CTkButton(
            grid, text="Calcular", width=80, height=32, corner_radius=RADIUS["button"],
            fg_color=self.accent_color, hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.ejecutar_calculo
        ).grid(row=0, column=13, padx=3)

        ctk.CTkButton(
            grid, text="Limpiar", width=65, height=32, corner_radius=RADIUS["button"],
            fg_color="transparent", border_color=THEME["border"], border_width=1,
            hover_color=THEME["bg_surface_subtle"], text_color=THEME["text_main"],
            font=ctk.CTkFont(family=FONTS["body"][0], size=12),
            command=self.limpiar
        ).grid(row=0, column=14, padx=(3, 0))

        for e in [self.entry_f, self.entry_df, self.entry_d2f, self.entry_x0, self.entry_tol, self.entry_iter]:
            e.bind("<Return>", lambda _ev: self.ejecutar_calculo())

    def _get_columnas_tabla(self):
        cols = ("i", "xi", "fx", "ux", "xn", "fn", "err", "errrel")
        heads = ("i", "xᵢ", "f(xᵢ)", "u(xᵢ)", "xᵢ₊₁", "f(xᵢ₊₁)", "Error Abs.", "Error Rel. %")
        widths = {"i": 35, "xi": 80, "fx": 80, "ux": 80, "xn": 85, "fn": 80, "err": 95, "errrel": 85}
        return cols, heads, widths

    def validar_entradas(self):
        try:
            f = crear_funcion(self.entry_f.get())
        except Exception:
            self.entry_f.configure(border_color=THEME["error"])
            raise ValueError("La función f(x) tiene un error de sintaxis.")

        df_txt = self.entry_df.get().strip()
        df = None
        if df_txt:
            try:
                df = crear_funcion(df_txt)
            except Exception:
                self.entry_df.configure(border_color=THEME["error"])
                raise ValueError("La derivada f'(x) tiene un error de sintaxis.")

        d2f_txt = self.entry_d2f.get().strip()
        d2f = None
        if d2f_txt:
            try:
                d2f = crear_funcion(d2f_txt)
            except Exception:
                self.entry_d2f.configure(border_color=THEME["error"])
                raise ValueError("La segunda derivada f''(x) tiene un error de sintaxis.")

        try:
            x0 = float(self.entry_x0.get())
        except ValueError:
            self.entry_x0.configure(border_color=THEME["error"])
            raise ValueError("El valor inicial x₀ debe ser un número válido.")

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
        return {"f": f, "x0": x0, "df": df, "d2f": d2f, "max_iter": max_iter, "tol": tol, "criterio_error": criterio}

    def _algoritmo(self, **kwargs):
        return newton_auxiliar_u(**kwargs)

    def _formatear_fila(self, r):
        i, xi, fx, ux, xn, fn, ea, er = r
        return (i, f"{xi:.6f}", f"{fx:.4e}", f"{ux:.4e}", f"{xn:.7f}", f"{fn:.4e}", f"{ea:.4e}", "—" if er is None else f"{er:.4f}%")

    def _dibujar_grafica(self, fig, datos, filas, raiz):
        _graficar_raices_multiples(
            fig, self.plot_panel, self.accent_color,
            "Newton-Raphson con Función Auxiliar u(x)",
            datos["f"], [r[1] for r in filas] + [raiz], [r[6] for r in filas], [r[0] for r in filas], raiz
        )


class SecanteMultiplesView(BaseMethodView):
    """Método de la Secante para raíces múltiples usando u(x) = f(x)/f'(x)."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Secante para Raíces Múltiples",
            category="Raíces Múltiples • Secante sobre u(x) = f(x)/f'(x)",
            accent_color=THEME["accent_multiples"],
            **kwargs
        )

    def _construir_campos_entrada(self, parent):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x")

        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=145, corner_radius=RADIUS["input"], placeholder_text="x^3 - 3x + 2")
        self.entry_f.insert(0, "x^3 - 3x + 2")
        self.entry_f.grid(row=0, column=1, padx=(0, 6))
        self.campos_entry["f"] = self.entry_f

        ctk.CTkLabel(grid, text="f'(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_df = ctk.CTkEntry(grid, width=105, corner_radius=RADIUS["input"], placeholder_text="(auto)")
        self.entry_df.insert(0, "3x^2 - 3")
        self.entry_df.grid(row=0, column=3, padx=(0, 6))
        self.campos_entry["df"] = self.entry_df

        ctk.CTkLabel(grid, text="x₋₁ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_xp = ctk.CTkEntry(grid, width=55, corner_radius=RADIUS["input"], placeholder_text="2.5")
        self.entry_xp.insert(0, "2.5")
        self.entry_xp.grid(row=0, column=5, padx=(0, 6))
        self.campos_entry["xp"] = self.entry_xp

        ctk.CTkLabel(grid, text="x₀ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=6, padx=(0, 4), sticky="e")
        self.entry_xc = ctk.CTkEntry(grid, width=55, corner_radius=RADIUS["input"], placeholder_text="2")
        self.entry_xc.insert(0, "2")
        self.entry_xc.grid(row=0, column=7, padx=(0, 6))
        self.campos_entry["xc"] = self.entry_xc

        ctk.CTkLabel(grid, text="Tol:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=8, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=75, corner_radius=RADIUS["input"], placeholder_text="1x10^-5")
        self.entry_tol.insert(0, "1x10^-5")
        self.entry_tol.grid(row=0, column=9, padx=(0, 6))
        self.campos_entry["tol"] = self.entry_tol

        self.opt_criterio = ctk.CTkOptionMenu(
            grid, values=["Error Absoluto", "Error Relativo %"], width=120,
            corner_radius=RADIUS["input"], fg_color=THEME["bg_surface_subtle"],
            button_color=THEME["border"], text_color=THEME["text_main"]
        )
        self.opt_criterio.grid(row=0, column=10, padx=(0, 6))

        ctk.CTkLabel(grid, text="Iter:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=11, padx=(0, 4), sticky="e")
        self.entry_iter = ctk.CTkEntry(grid, width=45, corner_radius=RADIUS["input"], placeholder_text="50")
        self.entry_iter.insert(0, "50")
        self.entry_iter.grid(row=0, column=12, padx=(0, 8))
        self.campos_entry["iter"] = self.entry_iter

        ctk.CTkButton(
            grid, text="Calcular", width=80, height=32, corner_radius=RADIUS["button"],
            fg_color=self.accent_color, hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.ejecutar_calculo
        ).grid(row=0, column=13, padx=3)

        ctk.CTkButton(
            grid, text="Limpiar", width=65, height=32, corner_radius=RADIUS["button"],
            fg_color="transparent", border_color=THEME["border"], border_width=1,
            hover_color=THEME["bg_surface_subtle"], text_color=THEME["text_main"],
            font=ctk.CTkFont(family=FONTS["body"][0], size=12),
            command=self.limpiar
        ).grid(row=0, column=14, padx=(3, 0))

        for e in [self.entry_f, self.entry_df, self.entry_xp, self.entry_xc, self.entry_tol, self.entry_iter]:
            e.bind("<Return>", lambda _ev: self.ejecutar_calculo())

    def _get_columnas_tabla(self):
        cols = ("i", "xp", "xc", "xn", "uc", "fn", "err", "errrel")
        heads = ("i", "xᵢ₋₁", "xᵢ", "xᵢ₊₁", "u(xᵢ)", "f(xᵢ₊₁)", "Error Abs.", "Error Rel. %")
        widths = {"i": 35, "xp": 75, "xc": 75, "xn": 85, "uc": 80, "fn": 80, "err": 95, "errrel": 85}
        return cols, heads, widths

    def validar_entradas(self):
        try:
            f = crear_funcion(self.entry_f.get())
        except Exception:
            self.entry_f.configure(border_color=THEME["error"])
            raise ValueError("La función f(x) tiene un error de sintaxis.")

        df_txt = self.entry_df.get().strip()
        df = None
        if df_txt:
            try:
                df = crear_funcion(df_txt)
            except Exception:
                self.entry_df.configure(border_color=THEME["error"])
                raise ValueError("La derivada f'(x) tiene un error de sintaxis.")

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
            raise ValueError("x₋₁ y x₀ deben ser distintos.")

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
        return {"f": f, "x_prev": xp, "x_curr": xc, "df": df, "max_iter": max_iter, "tol": tol, "criterio_error": criterio}

    def _algoritmo(self, **kwargs):
        return secante_raices_multiples(**kwargs)

    def _formatear_fila(self, r):
        i, xp, xc, xn, up, uc, fn, ea, er = r
        return (i, f"{xp:.6f}", f"{xc:.6f}", f"{xn:.7f}", f"{uc:.4e}", f"{fn:.4e}", f"{ea:.4e}", "—" if er is None else f"{er:.4f}%")

    def _dibujar_grafica(self, fig, datos, filas, raiz):
        _graficar_raices_multiples(
            fig, self.plot_panel, self.accent_color,
            "Secante para Raíces Múltiples (sobre u(x))",
            datos["f"], [datos["x_prev"], datos["x_curr"]] + [r[3] for r in filas],
            [r[7] for r in filas], [r[0] for r in filas], raiz
        )
