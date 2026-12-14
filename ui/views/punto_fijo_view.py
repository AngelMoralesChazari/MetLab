import customtkinter as ctk
import numpy as np

from ui.theme import THEME, FONTS, RADIUS
from ui.views.base_method_view import BaseMethodView
from core.comun import crear_funcion, parsear_tolerancia
from core.punto_fijo import punto_fijo, auto_despejar_punto_fijo


class PuntoFijoView(BaseMethodView):
    """Vista moderna para Iteración Simple de Punto Fijo (soporta f(x)=0 con auto-despeje o g(x) directo)."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Iteración Simple de Punto Fijo",
            category="Método Abierto • Sustitución Sucesiva x = g(x)",
            accent_color=THEME["accent_punto_fijo"],
            **kwargs
        )

    def _construir_campos_entrada(self, parent):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x")

        # Selector de modo de entrada: f(x)=0 (auto-despejar) o g(x) directo
        self.opt_modo_eq = ctk.CTkOptionMenu(
            grid,
            values=["f(x) = 0 (auto-despejar)", "g(x) directo"],
            width=165,
            corner_radius=RADIUS["input"],
            fg_color=THEME["bg_surface_subtle"],
            button_color=THEME["border"],
            text_color=THEME["text_main"],
            command=self._on_cambio_modo_eq
        )
        self.opt_modo_eq.grid(row=0, column=0, padx=(0, 8))

        # Entrada de función
        self.lbl_eq = ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"])
        self.lbl_eq.grid(row=0, column=1, padx=(0, 4), sticky="e")
        self.entry_g = ctk.CTkEntry(grid, width=175, corner_radius=RADIUS["input"], placeholder_text="ej. 2x^3 + 3x^2 - 6x - 5")
        self.entry_g.insert(0, "2x^3 + 3x^2 - 6x - 5")
        self.entry_g.grid(row=0, column=2, padx=(0, 8))
        self.campos_entry["g"] = self.entry_g

        # x0
        ctk.CTkLabel(grid, text="x₀ =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=3, padx=(0, 4), sticky="e")
        self.entry_x0 = ctk.CTkEntry(grid, width=60, corner_radius=RADIUS["input"], placeholder_text="1")
        self.entry_x0.insert(0, "1")
        self.entry_x0.grid(row=0, column=4, padx=(0, 8))
        self.campos_entry["x0"] = self.entry_x0

        # Tolerancia
        ctk.CTkLabel(grid, text="Tol:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=5, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=85, corner_radius=RADIUS["input"], placeholder_text="1x10^-3")
        self.entry_tol.insert(0, "1x10^-3")
        self.entry_tol.grid(row=0, column=6, padx=(0, 8))
        self.campos_entry["tol"] = self.entry_tol

        # Criterio
        self.opt_criterio = ctk.CTkOptionMenu(
            grid,
            values=["Error Absoluto", "Error Relativo %"],
            width=125,
            corner_radius=RADIUS["input"],
            fg_color=THEME["bg_surface_subtle"],
            button_color=THEME["border"],
            text_color=THEME["text_main"]
        )
        self.opt_criterio.grid(row=0, column=7, padx=(0, 8))

        # Iter máx
        ctk.CTkLabel(grid, text="Iter:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=8, padx=(0, 4), sticky="e")
        self.entry_iter = ctk.CTkEntry(grid, width=50, corner_radius=RADIUS["input"], placeholder_text="50")
        self.entry_iter.insert(0, "50")
        self.entry_iter.grid(row=0, column=9, padx=(0, 8))
        self.campos_entry["iter"] = self.entry_iter

        # Botones
        ctk.CTkButton(
            grid, text="Calcular", width=85, height=32, corner_radius=RADIUS["button"],
            fg_color=self.accent_color, hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.ejecutar_calculo
        ).grid(row=0, column=10, padx=3)

        ctk.CTkButton(
            grid, text="Limpiar", width=70, height=32, corner_radius=RADIUS["button"],
            fg_color="transparent", border_color=THEME["border"], border_width=1,
            hover_color=THEME["bg_surface_subtle"], text_color=THEME["text_main"],
            font=ctk.CTkFont(family=FONTS["body"][0], size=12),
            command=self.limpiar
        ).grid(row=0, column=11, padx=(3, 0))

        # Etiqueta informativa destacada del despeje generado
        self.lbl_despeje_info = ctk.CTkLabel(
            parent,
            text="Modo auto-despejar: escribe f(x) = 0 y MetLab mostrará aquí la fórmula equivalente g(x) que se evalúa.",
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            text_color=self.accent_color,
            anchor="w"
        )
        self.lbl_despeje_info.pack(fill="x", pady=(8, 0))

        for e in [self.entry_g, self.entry_x0, self.entry_tol, self.entry_iter]:
            e.bind("<Return>", lambda _ev: self.ejecutar_calculo())

    def _on_cambio_modo_eq(self, modo):
        if "auto-despejar" in modo:
            self.lbl_eq.configure(text="f(x) =")
            self.lbl_despeje_info.configure(text="Modo auto-despejar: escribe f(x) = 0 y MetLab encontrará automáticamente un despeje x = g(x) convergente.")
        else:
            self.lbl_eq.configure(text="g(x) =")
            self.lbl_despeje_info.configure(text="Modo directo: escribe directamente la función despejada g(x) para evaluar xᵢ₊₁ = g(xᵢ).")

    def _get_columnas_tabla(self):
        cols = ("i", "xi", "xnext", "res", "err", "errrel")
        heads = ("i", "xᵢ", "xᵢ₊₁ = g(xᵢ)", "g(xᵢ) − xᵢ", "Error Abs.", "Error Rel. %")
        widths = {"i": 40, "xi": 95, "xnext": 115, "res": 100, "err": 105, "errrel": 95}
        return cols, heads, widths

    def validar_entradas(self):
        expr = self.entry_g.get().strip()
        if not expr:
            self.entry_g.configure(border_color=THEME["error"])
            raise ValueError("Debes ingresar una función.")

        try:
            x0 = float(self.entry_x0.get())
        except ValueError:
            self.entry_x0.configure(border_color=THEME["error"])
            raise ValueError("El valor inicial x₀ debe ser un número válido.")

        if "auto-despejar" in self.opt_modo_eq.get():
            try:
                f_orig = crear_funcion(expr)  # Validar sintaxis de f(x)
                txt_g, g = auto_despejar_punto_fijo(expr, x0)
                self.lbl_despeje_info.configure(text=f"Fórmula equivalente evaluada:  xᵢ₊₁ = g(xᵢ) = {txt_g}")
            except Exception as ex:
                self.entry_g.configure(border_color=THEME["error"])
                raise ValueError(f"No se pudo despejar f(x): {ex}")
        else:
            try:
                f_orig = None
                g = crear_funcion(expr)
                self.lbl_despeje_info.configure(text=f"Evaluando directamente:  xᵢ₊₁ = {expr}")
            except Exception:
                self.entry_g.configure(border_color=THEME["error"])
                raise ValueError("La función g(x) tiene un error de sintaxis.")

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
        return {"g": g, "f_orig": f_orig, "x0": x0, "max_iter": max_iter, "tol": tol, "criterio_error": criterio}

    def _algoritmo(self, **kwargs):
        kwargs_algo = {k: v for k, v in kwargs.items() if k != "f_orig"}
        return punto_fijo(**kwargs_algo)

    def _formatear_fila(self, r):
        i, xi, xn, res, ea, er = r
        return (i, f"{xi:.7f}", f"{xn:.7f}", f"{res:.4e}", f"{ea:.4e}", "—" if er is None else f"{er:.4f}%")

    def _dibujar_grafica(self, fig, datos, filas, raiz):
        ax1 = fig.add_subplot(211)
        ax2 = fig.add_subplot(212)

        g = datos["g"]
        f_orig = datos.get("f_orig")
        x0 = datos["x0"]
        xs_pts = [x for x in ([r[1] for r in filas] + [raiz]) if abs(x - x0) <= 50]
        if not xs_pts:
            xs_pts = [x0 - 3.0, x0 + 3.0]

        if f_orig is not None:
            # Mostrar la curva f(x) completa (incluyendo sus oscilaciones alrededor del origen/raíces)
            min_x = min(min(xs_pts), -3.5)
            max_x = max(max(xs_pts), 3.0)
            span = max(abs(max_x - min_x), 4.0)
            xs = np.linspace(min_x - span * 0.15, max_x + span * 0.15, 500)
            ys_f = []
            for x in xs:
                try:
                    ys_f.append(f_orig(float(x)))
                except Exception:
                    ys_f.append(np.nan)

            line_f, = ax1.plot(xs, ys_f, color=self.accent_color[0], lw=2.2, label=r"$f(x)$")
            self.plot_panel.registrar_funcion(ax1, line_f, f_orig)
            ax1.axhline(0, color="gray", ls="--", lw=0.9)

            # Puntos de iteración sobre f(x)
            pts_x = [r[1] for r in filas if abs(r[1] - x0) <= 50]
            pts_y = [f_orig(x) for x in pts_x]
            ax1.scatter(pts_x, pts_y, c=range(len(pts_x)), cmap="viridis", s=35, zorder=4, label="Iteraciones")

            if abs(raiz - x0) <= 50:
                ax1.scatter([raiz], [f_orig(raiz)], color="#EF4444", s=95, marker="*", zorder=5, label=rf"Raíz $\approx {raiz:.5f}$")
            else:
                ax1.scatter([x0], [f_orig(x0)], color="#DC2626", s=65, marker="x", zorder=5, label=rf"Inicio $x_0={x0:g}$")

            ax1.set_title(r"Gráfica de $f(x)$ y Oscilaciones")
            ax1.set_xlabel(r"$x$")
            ax1.set_ylabel(r"$f(x)$")
            ax1.legend(loc="best")
        else:
            min_x, max_x = min(xs_pts), max(xs_pts)
            span = max(abs(max_x - min_x), 2.0)
            xs = np.linspace(min_x - span * 0.4, max_x + span * 0.4, 400)

            ys_g = []
            for x in xs:
                try:
                    v = g(float(x))
                    ys_g.append(np.nan if isinstance(v, complex) else v)
                except Exception:
                    ys_g.append(np.nan)

            line_id, = ax1.plot(xs, xs, color="gray", ls="--", lw=1.4, label=r"$y = x$")
            line_g, = ax1.plot(xs, ys_g, color=self.accent_color[0], lw=2.2, label=r"$y = g(x)$")
            self.plot_panel.registrar_funcion(ax1, line_id, lambda x: x)
            self.plot_panel.registrar_funcion(ax1, line_g, g)

            # Diagrama de telaraña (cobweb) de las iteraciones dentro de la ventana visible
            for r in filas[:8]:
                xi, xn = r[1], r[2]
                if abs(xi - x0) <= 50 and abs(xn - x0) <= 50:
                    ax1.plot([xi, xi], [xi, xn], color=self.accent_color[0], alpha=0.45, lw=1.1)
                    ax1.plot([xi, xn], [xn, xn], color=self.accent_color[0], alpha=0.45, lw=1.1)

            if abs(raiz - x0) <= 50:
                ax1.scatter([raiz], [raiz], color="#EF4444", s=85, marker="*", zorder=5, label=rf"Punto fijo $\approx {raiz:.5f}$")
            else:
                ax1.scatter([x0], [g(x0)], color="#DC2626", s=65, marker="x", zorder=5, label=rf"Inicio $x_0={x0:g}$ (diverge)")
            ax1.set_title(r"Iteración de Punto Fijo ($y = x$ vs $y = g(x)$)")
            ax1.set_xlabel(r"$x$")
            ax1.set_ylabel(r"$y$")
            ax1.legend(loc="best")

        ns = [r[0] for r in filas]
        errs = [max(r[4], 1e-16) for r in filas]
        diverge = len(errs) >= 2 and errs[-1] > errs[0] * 1.05
        color_err = "#DC2626" if diverge else self.accent_color[0]
        titulo_err = "Divergencia del Error Absoluto" if diverge else "Convergencia del Error Absoluto"
        ax2.plot(ns, errs, "o-", color=color_err, lw=1.8, ms=4)
        ax2.fill_between(ns, errs, color=color_err, alpha=0.15)
        ax2.set_yscale("log")
        ax2.set_title(titulo_err)
        ax2.set_xlabel("Iteración (i)")
        ax2.set_ylabel("Error (log)")
