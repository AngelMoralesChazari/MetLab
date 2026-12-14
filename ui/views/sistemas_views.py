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
from ui.components.math_keyboard import MathKeyboard
from core.comun import crear_funcion_multivariable, parsear_tolerancia
from core.sistemas_no_lineales import punto_fijo_sistema, newton_raphson_sistema


class _BaseSistemaView(ctk.CTkFrame):
    """Clase base compartida para sistemas de ecuaciones no lineales (2x2 y 3x3)."""
    def __init__(self, master, title, category, modo_sistema="newton", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.title_text = title
        self.category_text = category
        self.modo_sistema = modo_sistema
        self.accent_color = THEME["accent_sistemas"]

        self.filas_resultado = []
        self.datos_ultimos = None
        self.sol_ultima = None
        self.num_vars = 2

        self._crear_interfaz()

    def _crear_interfaz(self):
        self.toast = Toast(self)

        # Encabezado
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(12, 8))

        ctk.CTkLabel(
            hdr, text=self.category_text.upper(),
            font=ctk.CTkFont(family=FONTS["badge"][0], size=10, weight="bold"),
            text_color=self.accent_color
        ).pack(anchor="w")

        ctk.CTkLabel(
            hdr, text=self.title_text,
            font=ctk.CTkFont(family=FONTS["view_title"][0], size=20, weight="bold"),
            text_color=THEME["text_main"]
        ).pack(anchor="w")

        # Tarjeta de parámetros
        self.card_params = Card(self)
        self.card_params.pack(fill="x", padx=24, pady=(0, 12))

        self.frame_inputs = ctk.CTkFrame(self.card_params, fg_color="transparent")
        self.frame_inputs.pack(fill="x", padx=16, pady=12)

        # Fila 0: Selector de dimensión + controles comunes
        top_row = ctk.CTkFrame(self.frame_inputs, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(top_row, text="Dimensión:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).pack(side="left", padx=(0, 6))
        self.opt_dim = ctk.CTkOptionMenu(
            top_row,
            values=["2 ecuaciones (x, y)", "3 ecuaciones (x, y, z)"],
            width=185,
            corner_radius=RADIUS["input"],
            fg_color=THEME["bg_surface_subtle"],
            button_color=THEME["border"],
            text_color=THEME["text_main"],
            command=self._cambiar_dimension
        )
        self.opt_dim.pack(side="left", padx=(0, 14))

        ctk.CTkLabel(top_row, text="Tol:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).pack(side="left", padx=(0, 4))
        self.entry_tol = ctk.CTkEntry(top_row, width=90, corner_radius=RADIUS["input"], placeholder_text="1x10^-4")
        self.entry_tol.insert(0, "1x10^-4")
        self.entry_tol.pack(side="left", padx=(0, 10))

        self.opt_criterio = ctk.CTkOptionMenu(
            top_row,
            values=["Error Absoluto", "Error Relativo %"],
            width=135,
            corner_radius=RADIUS["input"],
            fg_color=THEME["bg_surface_subtle"],
            button_color=THEME["border"],
            text_color=THEME["text_main"]
        )
        self.opt_criterio.pack(side="left", padx=(0, 10))

        ctk.CTkLabel(top_row, text="Iter:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).pack(side="left", padx=(0, 4))
        self.entry_iter = ctk.CTkEntry(top_row, width=55, corner_radius=RADIUS["input"], placeholder_text="50")
        self.entry_iter.insert(0, "50")
        self.entry_iter.pack(side="left", padx=(0, 14))

        ctk.CTkButton(
            top_row, text="Calcular", width=95, height=32, corner_radius=RADIUS["button"],
            fg_color=self.accent_color, hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.ejecutar_calculo
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            top_row, text="Limpiar", width=75, height=32, corner_radius=RADIUS["button"],
            fg_color="transparent", border_color=THEME["border"], border_width=1,
            hover_color=THEME["bg_surface_subtle"], text_color=THEME["text_main"],
            font=ctk.CTkFont(family=FONTS["body"][0], size=12),
            command=self.limpiar
        ).pack(side="left", padx=4)

        # Fila 1: Ecuaciones y valores iniciales
        eq_grid = ctk.CTkFrame(self.frame_inputs, fg_color="transparent")
        eq_grid.pack(fill="x")

        pref = "g" if self.modo_sistema == "punto_fijo" else "f"
        eq_defaults = (
            ["sqrt(10 - x*y)", "sqrt((57 - y)/(3*x))", "0.5*(x + y - 2)"]
            if self.modo_sistema == "punto_fijo"
            else ["x^2 + x*y - 10", "y + 3*x*y^2 - 57", "x + y + z - 6"]
        )
        init_defaults = ["1.5", "3.5", "1.0"]
        var_names = ["x", "y", "z"]

        self.eq_entries = []
        self.init_entries = []
        self.row_3_widgets = []

        sub_map = str.maketrans("123", "₁₂₃")
        for idx in range(3):
            idx_sub = str(idx + 1).translate(sub_map)
            lbl_eq = ctk.CTkLabel(
                eq_grid,
                text=f"{var_names[idx]} = {pref}{idx_sub}(...) =" if self.modo_sistema == "punto_fijo" else f"{pref}{idx_sub}(x,y{',z' if idx==2 else ''}) =",
                font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
                text_color=THEME["text_main"]
            )
            e_eq = ctk.CTkEntry(eq_grid, width=230, corner_radius=RADIUS["input"])
            e_eq.insert(0, eq_defaults[idx])
            e_eq.bind("<Return>", lambda _ev: self.ejecutar_calculo())

            lbl_x0 = ctk.CTkLabel(
                eq_grid,
                text=f"{var_names[idx]}₀ =",
                font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
                text_color=THEME["text_main"]
            )
            e_x0 = ctk.CTkEntry(eq_grid, width=70, corner_radius=RADIUS["input"])
            e_x0.insert(0, init_defaults[idx])
            e_x0.bind("<Return>", lambda _ev: self.ejecutar_calculo())

            # Colocar en 2 filas compactas (o 3)
            r, c_off = (0, 0) if idx == 0 else ((0, 4) if idx == 1 else (1, 0))
            lbl_eq.grid(row=r, column=c_off, padx=(0, 4), pady=3, sticky="e")
            e_eq.grid(row=r, column=c_off + 1, padx=(0, 10), pady=3)
            lbl_x0.grid(row=r, column=c_off + 2, padx=(0, 4), pady=3, sticky="e")
            e_x0.grid(row=r, column=c_off + 3, padx=(0, 16), pady=3)

            self.eq_entries.append(e_eq)
            self.init_entries.append(e_x0)
            if idx == 2:
                self.row_3_widgets = [lbl_eq, e_eq, lbl_x0, e_x0]

        # Ocultar 3ra ecuación inicialmente (modo 2x2)
        for w in self.row_3_widgets:
            w.grid_remove()

        # Stat Cards
        frame_stats = ctk.CTkFrame(self, fg_color="transparent")
        frame_stats.pack(fill="x", padx=24, pady=(0, 12))

        self.stat_sol = StatCard(frame_stats, label="Solución (X)", value="—", accent_color=self.accent_color)
        self.stat_sol.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.stat_iters = StatCard(frame_stats, label="Iteraciones", value="—", accent_color=THEME["text_main"])
        self.stat_iters.pack(side="left", fill="x", expand=True, padx=4)

        self.stat_error = StatCard(frame_stats, label="Error Máximo", value="—", accent_color=self.accent_color)
        self.stat_error.pack(side="left", fill="x", expand=True, padx=4)

        self.stat_paro = StatCard(frame_stats, label="Motivo de Paro", value="En espera", accent_color=THEME["text_muted"])
        self.stat_paro.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # Split Pane: Tabla y Gráfica
        split = ctk.CTkFrame(self, fg_color="transparent")
        split.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        split.columnconfigure(0, weight=3)
        split.columnconfigure(1, weight=3)
        split.rowconfigure(0, weight=1)

        card_tabla = Card(split)
        card_tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        top_t = ctk.CTkFrame(card_tabla, fg_color="transparent")
        top_t.pack(fill="x", padx=14, pady=(10, 6))
        ctk.CTkLabel(top_t, text="Tabla de Iteraciones", font=ctk.CTkFont(family=FONTS["section_title"][0], size=13, weight="bold"), text_color=THEME["text_main"]).pack(side="left")
        ctk.CTkButton(
            top_t, text="📥 Exportar CSV", width=100, height=26, font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=THEME["bg_surface_subtle"], hover_color=THEME["border"], text_color=THEME["text_main"],
            command=self.exportar_csv
        ).pack(side="right")

        self.tabla_container = ctk.CTkFrame(card_tabla, fg_color="transparent")
        self.tabla_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.tabla = None
        self._reconstruir_tabla()

        self.plot_panel = PlotPanel(split)
        self.plot_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # Teclado Matemático Virtual dentro del espacio de la Tabla de Iteraciones
        self.math_keyboard = MathKeyboard(card_tabla, on_confirm=self.ejecutar_calculo)
        for e_eq in self.eq_entries:
            e_eq.bind(
                "<FocusIn>",
                lambda _e, w=e_eq: self.math_keyboard.mostrar_para(
                    w, side="bottom", fill="x", padx=10, pady=(0, 10), before=self.tabla_container
                )
            )

    def _cambiar_dimension(self, seleccion):
        self.num_vars = 3 if "3" in seleccion else 2
        if self.num_vars == 3:
            for w in self.row_3_widgets:
                w.grid()
        else:
            for w in self.row_3_widgets:
                w.grid_remove()
        self._reconstruir_tabla()
        self.limpiar()

    def _get_cols(self):
        if self.modo_sistema == "newton":
            if self.num_vars == 2:
                return ("i", "x", "y", "detJ", "err", "errrel"), ("i", "x", "y", "det(J)", "Error Abs.", "Error Rel. %"), {"i": 35, "x": 95, "y": 95, "detJ": 95, "err": 95, "errrel": 85}
            return ("i", "x", "y", "z", "detJ", "err", "errrel"), ("i", "x", "y", "z", "det(J)", "Error Abs.", "Error Rel. %"), {"i": 35, "x": 80, "y": 80, "z": 80, "detJ": 85, "err": 90, "errrel": 80}
        else:
            if self.num_vars == 2:
                return ("i", "x", "y", "err", "errrel"), ("i", "xᵢ₊₁", "yᵢ₊₁", "Error Abs.", "Error Rel. %"), {"i": 40, "x": 115, "y": 115, "err": 110, "errrel": 95}
            return ("i", "x", "y", "z", "err", "errrel"), ("i", "xᵢ₊₁", "yᵢ₊₁", "zᵢ₊₁", "Error Abs.", "Error Rel. %"), {"i": 35, "x": 95, "y": 95, "z": 95, "err": 100, "errrel": 85}

    def _reconstruir_tabla(self):
        if self.tabla is not None:
            self.tabla.destroy()
        cols, heads, widths = self._get_cols()
        self.tabla = IterTable(self.tabla_container, columns=cols, headings=heads, widths=widths)
        self.tabla.pack(fill="both", expand=True)

    def ejecutar_calculo(self):
        self.toast.ocultar()
        self.math_keyboard.ocultar()
        for e in self.eq_entries + self.init_entries + [self.entry_tol, self.entry_iter]:
            e.configure(border_color=THEME["border"])

        try:
            variables = ("x", "y") if self.num_vars == 2 else ("x", "y", "z")
            funcs = []
            for idx in range(self.num_vars):
                try:
                    funcs.append(crear_funcion_multivariable(self.eq_entries[idx].get(), variables))
                except Exception:
                    self.eq_entries[idx].configure(border_color=THEME["error"])
                    raise ValueError(f"Error de sintaxis en la ecuación {idx + 1}.")

            x0_vec = []
            for idx in range(self.num_vars):
                try:
                    x0_vec.append(float(self.init_entries[idx].get()))
                except ValueError:
                    self.init_entries[idx].configure(border_color=THEME["error"])
                    raise ValueError(f"Valor inicial inválido para {variables[idx]}₀.")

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
                raise ValueError("Las iteraciones máximas deben ser >= 1.")

            criterio = "porcentual" if "Relativo" in self.opt_criterio.get() else "absoluto"

            if self.modo_sistema == "newton":
                filas, sol, motivo = newton_raphson_sistema(funcs, x0_vec, max_iter, tol, criterio)
            else:
                filas, sol, motivo = punto_fijo_sistema(funcs, x0_vec, max_iter, tol, criterio)

            self.filas_resultado = filas
            self.datos_ultimos = {"funcs": funcs, "x0": x0_vec}
            self.sol_ultima = sol

            # Stat cards
            sol_txt = ", ".join(
                f"{v:.2e}" if (abs(v) >= 1e5 or (0 < abs(v) < 1e-5)) else f"{v:.4f}"
                for v in sol
            )
            self.stat_sol.set_value(f"({sol_txt})")
            self.stat_iters.set_value(str(len(filas)))
            err_final = filas[-1][-2]
            self.stat_error.set_value(f"{err_final:.2e}")
            self.stat_paro.set_value(motivo)

            # Llenar tabla
            self.tabla.limpiar()
            for idx, r in enumerate(filas):
                if self.modo_sistema == "newton":
                    i, _, _, det_j, nxt, ea, er = r
                    vals = [i] + [f"{v:.6f}" for v in nxt] + [f"{det_j:.3e}", f"{ea:.3e}", "—" if er is None else f"{er:.4f}%"]
                else:
                    i, _, nxt, ea, er = r
                    vals = [i] + [f"{v:.6f}" for v in nxt] + [f"{ea:.3e}", "—" if er is None else f"{er:.4f}%"]
                self.tabla.insertar_fila(tuple(vals), is_even=(idx % 2 == 0))

            self.plot_panel.redibujar(self._dibujar_grafica)

        except Exception as ex:
            self.toast.mostrar(str(ex))

    def _dibujar_grafica(self, fig):
        ax1 = fig.add_subplot(211)
        ax2 = fig.add_subplot(212)

        filas = self.filas_resultado
        sol = self.sol_ultima
        funcs = self.datos_ultimos["funcs"]
        x0 = self.datos_ultimos["x0"]

        if self.num_vars == 2:
            # Trayectoria (x_i, y_i) + curvas de nivel f1=0, f2=0 (o x=g1, y=g2)
            idx_nxt = 4 if self.modo_sistema == "newton" else 2
            xs_traj = [x0[0]] + [r[idx_nxt][0] for r in filas]
            ys_traj = [x0[1]] + [r[idx_nxt][1] for r in filas]

            min_x, max_x = min(xs_traj), max(xs_traj)
            min_y, max_y = min(ys_traj), max(ys_traj)
            sx = max(abs(max_x - min_x), 1.0)
            sy = max(abs(max_y - min_y), 1.0)

            gx = np.linspace(min_x - sx * 0.4, max_x + sx * 0.4, 80)
            gy = np.linspace(min_y - sy * 0.4, max_y + sy * 0.4, 80)
            X, Y = np.meshgrid(gx, gy)

            Z1 = np.zeros_like(X)
            Z2 = np.zeros_like(X)
            for row in range(X.shape[0]):
                for col in range(X.shape[1]):
                    try:
                        v1 = funcs[0](X[row, col], Y[row, col])
                        v2 = funcs[1](X[row, col], Y[row, col])
                        Z1[row, col] = v1 if self.modo_sistema == "newton" else (v1 - X[row, col])
                        Z2[row, col] = v2 if self.modo_sistema == "newton" else (v2 - Y[row, col])
                    except Exception:
                        Z1[row, col] = np.nan
                        Z2[row, col] = np.nan

            ax1.contour(X, Y, Z1, levels=[0], colors=["#3B82F6"], linewidths=1.8)
            ax1.contour(X, Y, Z2, levels=[0], colors=["#10B981"], linewidths=1.8)
            ax1.plot(xs_traj, ys_traj, "o--", color=self.accent_color[0], lw=1.6, ms=4, label="Trayectoria")
            ax1.scatter([sol[0]], [sol[1]], color="#EF4444", s=95, marker="*", zorder=5, label=f"Solución ({sol[0]:.3f}, {sol[1]:.3f})")
            ax1.set_title(r"Trayectoria en el Plano $(x, y)$ y Curvas $F(X) = 0$")
            ax1.set_xlabel(r"$x$")
            ax1.set_ylabel(r"$y$")
            ax1.legend(loc="best")
        else:
            # 3 variables: evolución de x, y, z por iteración
            idx_nxt = 4 if self.modo_sistema == "newton" else 2
            ns = [r[0] for r in filas]
            ax1.plot(ns, [r[idx_nxt][0] for r in filas], "o-", label="x")
            ax1.plot(ns, [r[idx_nxt][1] for r in filas], "s--", label="y")
            ax1.plot(ns, [r[idx_nxt][2] for r in filas], "^:", label="z")
            ax1.set_title("Evolución de Variables (x, y, z)")
            ax1.set_xlabel("Iteración")
            ax1.set_ylabel("Valor")
            ax1.legend(loc="best")

        ns = [r[0] for r in filas]
        errs = [max(r[-2], 1e-16) for r in filas]
        diverge = len(errs) >= 2 and errs[-1] > errs[0] * 1.05
        color_err = "#DC2626" if diverge else self.accent_color[0]
        titulo_err = "Divergencia del Error Máximo" if diverge else "Convergencia del Error Máximo"
        ax2.plot(ns, errs, "o-", color=color_err, lw=1.8, ms=4)
        ax2.fill_between(ns, errs, color=color_err, alpha=0.15)
        ax2.set_yscale("log")
        ax2.set_title(titulo_err)
        ax2.set_xlabel("Iteración (i)")
        ax2.set_ylabel("Error (log)")

    def limpiar(self):
        self.toast.ocultar()
        if self.tabla:
            self.tabla.limpiar()
        self.stat_sol.set_value("—")
        self.stat_iters.set_value("—")
        self.stat_error.set_value("—")
        self.stat_paro.set_value("En espera")
        self.plot_panel.fig.clear()
        self.plot_panel.canvas.draw()

    def exportar_csv(self):
        filas = self.tabla.get_todas_filas() if self.tabla else []
        if not filas:
            self.toast.mostrar("No hay datos en la tabla para exportar.")
            return
        archivo = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if archivo:
            _, heads, _ = self._get_cols()
            with open(archivo, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(heads)
                writer.writerows(filas)

    def actualizar_estilo_modo(self, modo):
        if self.tabla:
            self.tabla.actualizar_estilo(modo)
        if self.filas_resultado:
            self.plot_panel.redibujar()


class PuntoFijoSistemaView(_BaseSistemaView):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Punto Fijo para Sistemas No Lineales",
            category="Sistemas No Lineales • Sustitución Sucesiva X = G(X)",
            modo_sistema="punto_fijo",
            **kwargs
        )


class NewtonSistemaView(_BaseSistemaView):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            title="Newton-Raphson para Sistemas No Lineales",
            category="Sistemas No Lineales • Matriz Jacobiana y Taylor",
            modo_sistema="newton",
            **kwargs
        )
