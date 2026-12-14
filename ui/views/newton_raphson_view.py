import customtkinter as ctk
import numpy as np

from ui.theme import THEME, FONTS, RADIUS
from ui.views.base_method_view import BaseMethodView
from core.comun import crear_funcion, parsear_tolerancia
from core.newton_raphson import newton_raphson


class NewtonRaphsonView(BaseMethodView):
    """Vista moderna para el Método de Newton-Raphson."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Método de Newton-Raphson",
            category="Método Abierto • Tangente con Primera Derivada",
            accent_color=THEME["accent_newton"],
            **kwargs
        )

    def _construir_campos_entrada(self, parent):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x")

        # f(x)
        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=165, corner_radius=RADIUS["input"], placeholder_text="ej. exp(-x) - x")
        self.entry_f.insert(0, "exp(-x) - x")
        self.entry_f.grid(row=0, column=1, padx=(0, 8))
        self.campos_entry["f"] = self.entry_f

        # f'(x) (opcional: si se deja vacío usa derivada numérica)
        ctk.CTkLabel(grid, text="f'(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_df = ctk.CTkEntry(grid, width=140, corner_radius=RADIUS["input"], placeholder_text="(auto si vacío)")
        self.entry_df.insert(0, "-exp(-x) - 1")
        self.entry_df.grid(row=0, column=3, padx=(0, 8))
        self.campos_entry["df"] = self.entry_df

        # x0
        ctk.CTkLabel(grid, text="x₀ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_x0 = ctk.CTkEntry(grid, width=60, corner_radius=RADIUS["input"], placeholder_text="0")
        self.entry_x0.insert(0, "0")
        self.entry_x0.grid(row=0, column=5, padx=(0, 8))
        self.campos_entry["x0"] = self.entry_x0

        # Tolerancia
        ctk.CTkLabel(grid, text="Tol:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=6, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=85, corner_radius=RADIUS["input"], placeholder_text="1x10^-5")
        self.entry_tol.insert(0, "1x10^-5")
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

        for e in [self.entry_f, self.entry_df, self.entry_x0, self.entry_tol, self.entry_iter]:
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
                raise ValueError("La derivada f'(x) tiene un error de sintaxis (déjala vacía para usar derivada numérica).")
        else:
            df = None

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
        return {"f": f, "x0": x0, "df": df, "max_iter": max_iter, "tol": tol, "criterio_error": criterio}

    def _algoritmo(self, **kwargs):
        return newton_raphson(**kwargs)

    def _formatear_fila(self, r):
        i, xi, fx, dfx, xn, fn, ea, er = r
        return (i, f"{xi:.6f}", f"{fx:.4e}", f"{dfx:.4e}", f"{xn:.7f}", f"{fn:.4e}", f"{ea:.4e}", "—" if er is None else f"{er:.4f}%")

    def _dibujar_grafica(self, fig, datos, filas, raiz):
        ax1 = fig.add_subplot(211)
        ax2 = fig.add_subplot(212)

        f = datos["f"]
        x0 = datos["x0"]
        todos_x = [x for x in ([r[1] for r in filas] + [raiz]) if abs(x - x0) <= 50]
        if not todos_x:
            todos_x = [x0 - 3.0, x0 + 3.0]
        min_x, max_x = min(todos_x), max(todos_x)
        span = max(abs(max_x - min_x), 2.0)
        xs = np.linspace(min_x - span * 0.4, max_x + span * 0.4, 400)

        ys = []
        for x in xs:
            try:
                ys.append(f(float(x)))
            except Exception:
                ys.append(np.nan)

        line_f, = ax1.plot(xs, ys, color=self.accent_color[0], lw=2.2, label=r"$f(x)$")
        self.plot_panel.registrar_funcion(ax1, line_f, f)
        ax1.axhline(0, color="gray", lw=0.8, ls="--")

        # Dibujar rectas tangentes dentro de la ventana visible
        for r in filas[:3]:
            xi, fx, xn = r[1], r[2], r[4]
            if abs(xi - x0) <= 50 and abs(xn - x0) <= 50:
                ax1.plot([xi, xn], [fx, 0], "o--", alpha=0.65, label=f"Tangente {r[0]}")

        if abs(raiz - x0) <= 50:
            ax1.scatter([raiz], [f(raiz)], color="#EF4444", s=90, marker="*", zorder=5, label=f"Raíz ≈ {raiz:.5f}")
        ax1.set_title("Método de Newton-Raphson (Rectas Tangentes)")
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
