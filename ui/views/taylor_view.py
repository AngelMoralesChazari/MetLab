import csv
from tkinter import filedialog
import customtkinter as ctk
import numpy as np

from ui.theme import THEME, FONTS, RADIUS
from ui.components.card import Card
from ui.components.stat_card import StatCard
from ui.components.toast import Toast
from ui.components.iter_table import IterTable
from ui.components.plot_panel import PlotPanel
from core.comun import parsear_tolerancia
from core.taylor import calcular_serie_taylor


class TaylorView(ctk.CTkFrame):
    """Vista integrada de Serie de Taylor con análisis de error y gráficas en MetLab."""
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.accent_color = THEME["accent_taylor"]
        self.campos_entry = {}
        self.datos_taylor = None

        self._crear_interfaz()

    def _crear_interfaz(self):
        self.toast = Toast(self)

        # Encabezado
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(12, 8))

        ctk.CTkLabel(
            hdr,
            text="APROXIMACIÓN POLINOMIAL • SERIE DE TAYLOR",
            font=ctk.CTkFont(family=FONTS["badge"][0], size=10, weight="bold"),
            text_color=self.accent_color
        ).pack(anchor="w")

        ctk.CTkLabel(
            hdr,
            text="Serie de Taylor y Análisis de Error",
            font=ctk.CTkFont(family=FONTS["view_title"][0], size=20, weight="bold"),
            text_color=THEME["text_main"]
        ).pack(anchor="w")

        # Tarjeta de parámetros
        card_params = Card(self)
        card_params.pack(fill="x", padx=24, pady=(0, 12))

        frame_inputs = ctk.CTkFrame(card_params, fg_color="transparent")
        frame_inputs.pack(fill="x", padx=16, pady=12)

        grid = ctk.CTkFrame(frame_inputs, fg_color="transparent")
        grid.pack(fill="x")

        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=180, corner_radius=RADIUS["input"], placeholder_text="ej. ln(x) o sin(x)")
        self.entry_f.insert(0, "ln(x)")
        self.entry_f.grid(row=0, column=1, padx=(0, 10))
        self.campos_entry["f"] = self.entry_f

        ctk.CTkLabel(grid, text="x₀ (expansión) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_x0 = ctk.CTkEntry(grid, width=65, corner_radius=RADIUS["input"], placeholder_text="1")
        self.entry_x0.insert(0, "1")
        self.entry_x0.grid(row=0, column=3, padx=(0, 10))
        self.campos_entry["x0"] = self.entry_x0

        ctk.CTkLabel(grid, text="x (evaluar) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_xeval = ctk.CTkEntry(grid, width=65, corner_radius=RADIUS["input"], placeholder_text="1.25")
        self.entry_xeval.insert(0, "1.25")
        self.entry_xeval.grid(row=0, column=5, padx=(0, 10))
        self.campos_entry["xeval"] = self.entry_xeval

        ctk.CTkLabel(grid, text="Orden máx (n) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=6, padx=(0, 4), sticky="e")
        self.entry_orden = ctk.CTkEntry(grid, width=55, corner_radius=RADIUS["input"], placeholder_text="5")
        self.entry_orden.insert(0, "5")
        self.entry_orden.grid(row=0, column=7, padx=(0, 10))
        self.campos_entry["orden"] = self.entry_orden

        ctk.CTkLabel(grid, text="Tol:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=8, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=85, corner_radius=RADIUS["input"], placeholder_text="1x10^-3")
        self.entry_tol.insert(0, "1x10^-3")
        self.entry_tol.grid(row=0, column=9, padx=(0, 10))
        self.campos_entry["tol"] = self.entry_tol

        ctk.CTkButton(
            grid, text="Calcular", width=85, height=32, corner_radius=RADIUS["button"],
            fg_color=self.accent_color, hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.ejecutar_calculo
        ).grid(row=0, column=10, padx=4)

        ctk.CTkButton(
            grid, text="Limpiar", width=70, height=32, corner_radius=RADIUS["button"],
            fg_color="transparent", border_color=THEME["border"], border_width=1,
            hover_color=THEME["bg_surface_subtle"], text_color=THEME["text_main"],
            font=ctk.CTkFont(family=FONTS["body"][0], size=12),
            command=self.limpiar
        ).grid(row=0, column=11, padx=(4, 0))

        self.lbl_polinomio = ctk.CTkLabel(
            frame_inputs,
            text="Polinomio de Taylor Pₙ(x): Presiona Calcular para generar la expansión simbólica.",
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            text_color=self.accent_color,
            anchor="w"
        )
        self.lbl_polinomio.pack(fill="x", pady=(8, 0))

        for e in [self.entry_f, self.entry_x0, self.entry_xeval, self.entry_orden, self.entry_tol]:
            e.bind("<Return>", lambda _ev: self.ejecutar_calculo())

        # Stat Cards
        frame_stats = ctk.CTkFrame(self, fg_color="transparent")
        frame_stats.pack(fill="x", padx=24, pady=(0, 12))

        self.stat_exacto = StatCard(frame_stats, label="Valor Exacto f(x)", value="—", accent_color=THEME["text_main"])
        self.stat_exacto.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.stat_aprox = StatCard(frame_stats, label="Aproximación Pₙ(x)", value="—", accent_color=self.accent_color)
        self.stat_aprox.pack(side="left", fill="x", expand=True, padx=4)

        self.stat_orden = StatCard(frame_stats, label="Orden Alcanzado", value="—", accent_color=THEME["text_main"])
        self.stat_orden.pack(side="left", fill="x", expand=True, padx=4)

        self.stat_error = StatCard(frame_stats, label="Error Real |f−Pₙ|", value="—", accent_color=self.accent_color)
        self.stat_error.pack(side="left", fill="x", expand=True, padx=4)

        self.stat_paro = StatCard(frame_stats, label="Estado / Criterio", value="En espera", accent_color=THEME["text_muted"])
        self.stat_paro.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # Split Pane: Tabla + Gráfica
        split = ctk.CTkFrame(self, fg_color="transparent")
        split.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        split.columnconfigure(0, weight=3)
        split.columnconfigure(1, weight=3)
        split.rowconfigure(0, weight=1)

        card_tabla = Card(split)
        card_tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        top_t = ctk.CTkFrame(card_tabla, fg_color="transparent")
        top_t.pack(fill="x", padx=14, pady=(10, 6))
        ctk.CTkLabel(top_t, text="Tabla de Términos y Errores", font=ctk.CTkFont(family=FONTS["section_title"][0], size=13, weight="bold"), text_color=THEME["text_main"]).pack(side="left")
        ctk.CTkButton(
            top_t, text="📥 Exportar CSV", width=100, height=26, font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=THEME["bg_surface_subtle"], hover_color=THEME["border"], text_color=THEME["text_main"],
            command=self.exportar_csv
        ).pack(side="right")

        cols = ("k", "dfk", "ck", "pk", "delta", "err", "errrel")
        heads = ("Orden k", "f⁽ᵏ⁾(x₀)", "Coef. cₖ", "Pₖ(x)", "Término |Δₖ|", "Error Real", "Error Rel. %")
        widths = {"k": 55, "dfk": 80, "ck": 80, "pk": 95, "delta": 85, "err": 90, "errrel": 85}
        self.tabla = IterTable(card_tabla, columns=cols, headings=heads, widths=widths)
        self.tabla.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.plot_panel = PlotPanel(split)
        self.plot_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

    def ejecutar_calculo(self):
        self.toast.ocultar()
        for entry in self.campos_entry.values():
            entry.configure(border_color=THEME["border"])

        try:
            expr_f = self.entry_f.get().strip()
            if not expr_f:
                self.entry_f.configure(border_color=THEME["error"])
                raise ValueError("Debes ingresar la función f(x).")

            try:
                x0 = float(self.entry_x0.get())
            except ValueError:
                self.entry_x0.configure(border_color=THEME["error"])
                raise ValueError("El punto de expansión x₀ debe ser un número válido.")

            try:
                x_eval = float(self.entry_xeval.get())
            except ValueError:
                self.entry_xeval.configure(border_color=THEME["error"])
                raise ValueError("El punto a evaluar x debe ser un número válido.")

            try:
                max_order = int(self.entry_orden.get())
                if not (0 <= max_order <= 15):
                    raise ValueError()
            except ValueError:
                self.entry_orden.configure(border_color=THEME["error"])
                raise ValueError("El orden máximo debe ser un entero entre 0 y 15.")

            try:
                tol = parsear_tolerancia(self.entry_tol.get())
            except ValueError:
                self.entry_tol.configure(border_color=THEME["error"])
                raise ValueError("La tolerancia ingresada no es válida.")

            res = calcular_serie_taylor(expr_f, x0, x_eval, max_order, tol)
            self.datos_taylor = res

            # Mostrar polinomio expandido legible
            poly_txt = str(res["series_result"].poly_expanded).replace("**", "^")
            if len(poly_txt) > 95:
                poly_txt = poly_txt[:92] + "..."
            self.lbl_polinomio.configure(text=f"Polinomio Pₙ(x) = {poly_txt}")

            # Stat cards
            f_val = res["f_val"]
            p_fin = res["p_final"]
            err_fin = res["err_final"]
            self.stat_exacto.set_value(f"{f_val:.7f}" if np.isfinite(f_val) else "Indef.")
            self.stat_aprox.set_value(f"{p_fin:.7f}" if np.isfinite(p_fin) else "Indef.")
            self.stat_orden.set_value(f"k = {res['orden_final']}")
            self.stat_error.set_value(f"{err_fin:.2e}" if np.isfinite(err_fin) else "—")
            self.stat_paro.set_value(res["motivo"])

            # Tabla
            self.tabla.limpiar()
            for idx, (k, dfk, ck, pk, delta, ea, er) in enumerate(res["filas"]):
                self.tabla.insertar_fila((
                    k,
                    f"{dfk:.4g}",
                    f"{ck:.4g}",
                    f"{pk:.7f}" if np.isfinite(pk) else "—",
                    f"{delta:.3e}" if np.isfinite(delta) else "—",
                    f"{ea:.3e}" if np.isfinite(ea) else "—",
                    "—" if er is None else f"{er:.4f}%"
                ), is_even=(idx % 2 == 0))

            self.plot_panel.redibujar(self._dibujar_grafica)

        except Exception as ex:
            self.toast.mostrar(str(ex))

    def _dibujar_grafica(self, fig):
        res = self.datos_taylor
        sr = res["series_result"]
        filas = res["filas"]
        x0 = sr.x0
        x_eval = res["eval_data"]["x_eval"]

        ax1 = fig.add_subplot(211)
        ax2 = fig.add_subplot(212)

        xs = np.linspace(res["x_min"], res["x_max"], 400)
        with np.errstate(all="ignore"):
            ys_true = np.asarray(sr.func_eval(xs), dtype=float)
            ys_true = np.where(np.isfinite(ys_true), ys_true, np.nan)

            # Limitar rango Y para evitar asíntotas extremas
            valid_y = ys_true[np.isfinite(ys_true)]
            if len(valid_y) > 0:
                y_span = max(float(np.max(valid_y) - np.min(valid_y)), 2.0)
                y_lo = float(np.min(valid_y)) - y_span * 0.25
                y_hi = float(np.max(valid_y)) + y_span * 0.25
            else:
                y_lo, y_hi = -10.0, 10.0

            ax1.plot(xs, ys_true, color="#0F172A" if ctk.get_appearance_mode().lower() == "light" else "#E6EDF7", lw=2.3, label=r"$f(x)$ exacta")

            # Dibujar polinomio final (y uno intermedio si hay más de 2 pasos)
            orden_final = res["orden_final"]
            step_final = sr.get_step(orden_final)
            if orden_final >= 2:
                step_mid = sr.get_step(max(1, orden_final // 2))
                ys_mid = np.asarray(step_mid.eval_func(xs), dtype=float)
                ys_mid = np.where(np.isfinite(ys_mid), ys_mid, np.nan)
                ax1.plot(xs, ys_mid, "--", color="#94A3B8", lw=1.4, label=rf"$P_{{{step_mid.order}}}(x)$")

            ys_poly = np.asarray(step_final.eval_func(xs), dtype=float)
            ys_poly = np.where(np.isfinite(ys_poly), ys_poly, np.nan)
            ax1.plot(xs, ys_poly, color=self.accent_color[0], lw=2.2, label=rf"$P_{{{orden_final}}}(x)$ Taylor")

            ax1.set_ylim(y_lo, y_hi)

        # Marcar x0 y punto evaluado
        ax1.axvline(x0, color="gray", ls=":", lw=1.0)
        if np.isfinite(res["f_val"]):
            ax1.scatter([x_eval], [res["f_val"]], color="#16A34A", s=70, zorder=5, label=rf"$f({x_eval:g})$")
        if np.isfinite(res["p_final"]):
            ax1.scatter([x_eval], [res["p_final"]], color="#EF4444", s=85, marker="*", zorder=6, label=rf"$P_{{{orden_final}}}({x_eval:g})$")

        ax1.set_title(rf"Aproximación de Taylor centrada en $x_0 = {x0:g}$")
        ax1.set_xlabel(r"$x$")
        ax1.set_ylabel(r"$y$")
        ax1.legend(loc="best")

        # Gráfica de error por orden
        ks = [r[0] for r in filas if np.isfinite(r[5])]
        errs = [max(r[5], 1e-16) for r in filas if np.isfinite(r[5])]
        if ks:
            diverge = len(errs) >= 2 and errs[-1] > errs[0] * 1.05
            color_err = "#DC2626" if diverge else self.accent_color[0]
            titulo_err = "Divergencia del Error Real" if diverge else "Convergencia del Error Real por Orden"
            ax2.plot(ks, errs, "o-", color=color_err, lw=1.8, ms=5)
            ax2.fill_between(ks, errs, color=color_err, alpha=0.15)
            ax2.set_yscale("log")
            ax2.set_title(titulo_err)
            ax2.set_xlabel("Orden del Polinomio (k)")
            ax2.set_ylabel("Error Real (log)")

    def limpiar(self):
        self.toast.ocultar()
        self.tabla.limpiar()
        self.stat_exacto.set_value("—")
        self.stat_aprox.set_value("—")
        self.stat_orden.set_value("—")
        self.stat_error.set_value("—")
        self.stat_paro.set_value("En espera")
        self.lbl_polinomio.configure(text="Polinomio de Taylor Pₙ(x): Presiona Calcular para generar la expansión simbólica.")
        self.plot_panel.fig.clear()
        self.plot_panel.canvas.draw()

    def exportar_csv(self):
        filas = self.tabla.get_todas_filas()
        if not filas:
            self.toast.mostrar("No hay datos en la tabla para exportar.")
            return
        archivo = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if archivo:
            heads = ("Orden k", "f^(k)(x0)", "Coef. c_k", "P_k(x)", "Termino |Delta_k|", "Error Real", "Error Rel. %")
            with open(archivo, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(heads)
                writer.writerows(filas)

    def actualizar_estilo_modo(self, modo):
        self.tabla.actualizar_estilo(modo)
        if self.datos_taylor:
            self.plot_panel.redibujar()
