import customtkinter as ctk

from ui.theme import THEME, FONTS, RADIUS
from ui.components.card import Card
from ui.components.stat_card import StatCard
from ui.components.toast import Toast
from ui.components.plot_panel import PlotPanel
from ui.components.math_keyboard import MathKeyboard
from core.comun import crear_funcion, parsear_tolerancia
from core.biseccion import biseccion
from core.falsa_posicion import falsa_posicion
from core.secante import secante
from core.punto_fijo import punto_fijo, auto_despejar_punto_fijo
from core.newton_raphson import newton_raphson
from core.secante_modificado import secante_modificado
from core.raices_multiples import (
    newton_multiplicidad,
    newton_auxiliar_u,
    secante_raices_multiples,
)


class ComparacionView(ctk.CTkFrame):
    """Vista para comparar libremente cualquier combinación de métodos numéricos."""
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.accent_color = THEME["accent_comparar"]
        self.resultados_grafica = []  # [(nombre, color, ls, marker, ns, errs)]

        self._crear_interfaz()

    def _crear_interfaz(self):
        self.toast = Toast(self)

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(12, 8))

        ctk.CTkLabel(
            hdr,
            text="ANÁLISIS COMPARATIVO DE CONVERGENCIA",
            font=ctk.CTkFont(family=FONTS["badge"][0], size=10, weight="bold"),
            text_color=self.accent_color
        ).pack(anchor="w")

        ctk.CTkLabel(
            hdr,
            text="Comparativa de Eficiencia",
            font=ctk.CTkFont(family=FONTS["view_title"][0], size=20, weight="bold"),
            text_color=THEME["text_main"]
        ).pack(anchor="w")

        # Tarjeta de parámetros + selector de métodos
        card_params = Card(self)
        card_params.pack(fill="x", padx=24, pady=(0, 12))

        inner_params = ctk.CTkFrame(card_params, fg_color="transparent")
        inner_params.pack(fill="x", padx=16, pady=12)

        # Fila 0: Entradas numéricas
        grid = ctk.CTkFrame(inner_params, fg_color="transparent")
        grid.pack(fill="x")

        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=200, corner_radius=RADIUS["input"])
        self.entry_f.insert(0, "-2x^2 + 3x + 3")
        self.entry_f.grid(row=0, column=1, padx=(0, 10))

        ctk.CTkLabel(grid, text="x₁ / x₀ / a =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_x1 = ctk.CTkEntry(grid, width=65, corner_radius=RADIUS["input"])
        self.entry_x1.insert(0, "2")
        self.entry_x1.grid(row=0, column=3, padx=(0, 10))

        ctk.CTkLabel(grid, text="x₂ / b =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_x2 = ctk.CTkEntry(grid, width=65, corner_radius=RADIUS["input"])
        self.entry_x2.insert(0, "3")
        self.entry_x2.grid(row=0, column=5, padx=(0, 10))

        ctk.CTkLabel(grid, text="Tol:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=6, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=90, corner_radius=RADIUS["input"])
        self.entry_tol.insert(0, "1x10^-4")
        self.entry_tol.grid(row=0, column=7, padx=(0, 10))

        ctk.CTkLabel(grid, text="Iter:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=8, padx=(0, 4), sticky="e")
        self.entry_iter = ctk.CTkEntry(grid, width=55, corner_radius=RADIUS["input"])
        self.entry_iter.insert(0, "50")
        self.entry_iter.grid(row=0, column=9, padx=(0, 12))

        self.btn_comp = ctk.CTkButton(
            grid,
            text="Comparar Seleccionados",
            width=165,
            height=32,
            corner_radius=RADIUS["button"],
            fg_color=self.accent_color,
            hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.comparar
        )
        self.btn_comp.grid(row=0, column=10)

        for e in [self.entry_f, self.entry_x1, self.entry_x2, self.entry_tol, self.entry_iter]:
            e.bind("<Return>", lambda _ev: self.comparar())

        # Fila 1: Checkboxes para elegir qué métodos comparar
        chk_bar = ctk.CTkFrame(inner_params, fg_color="transparent")
        chk_bar.pack(fill="x", pady=(10, 0))

        ctk.CTkLabel(
            chk_bar,
            text="Métodos:",
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=11, weight="bold"),
            text_color=THEME["text_muted"]
        ).pack(side="left", padx=(0, 8))

        self.metodos_config = [
            ("biseccion", "Bisección", THEME["accent_biseccion"], True),
            ("falsa_posicion", "Falsa Posición", THEME["accent_falsa_posicion"], True),
            ("punto_fijo", "Punto Fijo", THEME["accent_punto_fijo"], True),
            ("newton_raphson", "Newton-Raphson", THEME["accent_newton"], True),
            ("secante", "Secante", THEME["accent_secante"], True),
            ("secante_mod", "Secante Mod.", THEME["accent_secante_mod"], True),
            ("nr_mult", "N-R Multip. (m=2)", THEME["accent_multiples"], False),
            ("nr_u", "N-R u(x)", THEME["accent_multiples"], False),
            ("sec_u", "Secante u(x)", THEME["accent_multiples"], False),
        ]

        self.chk_vars = {}
        for clave, nombre, color, default_on in self.metodos_config:
            var = ctk.BooleanVar(value=default_on)
            chk = ctk.CTkCheckBox(
                chk_bar,
                text=nombre,
                variable=var,
                font=ctk.CTkFont(family=FONTS["body"][0], size=11),
                checkbox_width=18,
                checkbox_height=18,
                corner_radius=4,
                fg_color=color,
                hover_color=color,
                text_color=THEME["text_main"]
            )
            chk.pack(side="left", padx=(0, 10))
            self.chk_vars[clave] = var

        ctk.CTkButton(
            chk_bar,
            text="Todos",
            width=55,
            height=24,
            corner_radius=6,
            fg_color=THEME["bg_surface_subtle"],
            hover_color=THEME["border"],
            text_color=THEME["text_main"],
            font=ctk.CTkFont(size=10, weight="bold"),
            command=self._seleccionar_todos
        ).pack(side="right", padx=(4, 0))

        ctk.CTkButton(
            chk_bar,
            text="Ninguno",
            width=60,
            height=24,
            corner_radius=6,
            fg_color="transparent",
            border_color=THEME["border"],
            border_width=1,
            hover_color=THEME["bg_surface_subtle"],
            text_color=THEME["text_muted"],
            font=ctk.CTkFont(size=10, weight="bold"),
            command=self._deseleccionar_todos
        ).pack(side="right", padx=4)

        # Fila de stat cards resumen
        frame_stats = ctk.CTkFrame(self, fg_color="transparent")
        frame_stats.pack(fill="x", padx=24, pady=(0, 12))

        self.card_count = StatCard(frame_stats, label="Métodos Evaluados", value="—", accent_color=THEME["text_main"])
        self.card_count.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.card_win = StatCard(frame_stats, label="Método Más Rápido", value="—", accent_color=THEME["success"])
        self.card_win.pack(side="left", fill="x", expand=True, padx=4)

        self.card_raiz = StatCard(frame_stats, label="Raíz (Ganador)", value="—", accent_color=self.accent_color)
        self.card_raiz.pack(side="left", fill="x", expand=True, padx=4)

        self.card_err = StatCard(frame_stats, label="Menor Error Final", value="—", accent_color=self.accent_color)
        self.card_err.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # Gráfica comparativa a ancho completo
        self.plot_panel = PlotPanel(self)
        self.plot_panel.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        # Teclado Matemático Virtual
        self.math_keyboard = MathKeyboard(self, on_confirm=self.comparar)
        self.entry_f.bind(
            "<FocusIn>",
            lambda _e: self.math_keyboard.mostrar_para(
                self.entry_f, side="bottom", fill="x", padx=24, pady=(0, 12), before=self.plot_panel
            )
        )

    def _seleccionar_todos(self):
        for v in self.chk_vars.values():
            v.set(True)

    def _deseleccionar_todos(self):
        for v in self.chk_vars.values():
            v.set(False)

    def comparar(self):
        self.toast.ocultar()
        self.math_keyboard.ocultar()

        seleccionados = [clave for clave, _, _, _ in self.metodos_config if self.chk_vars[clave].get()]
        if not seleccionados:
            self.toast.mostrar("Selecciona al menos un método numérico para comparar.")
            return

        try:
            expr_f = self.entry_f.get().strip()
            f = crear_funcion(expr_f)
            x1 = float(self.entry_x1.get())
            x2 = float(self.entry_x2.get())
            tol = parsear_tolerancia(self.entry_tol.get())
            max_iter = int(self.entry_iter.get())
            if max_iter < 1:
                raise ValueError("Las iteraciones máximas deben ser >= 1.")
        except Exception as ex:
            self.toast.mostrar(str(ex))
            return

        estilos = {
            "biseccion": ("Bisección", THEME["accent_biseccion"][0], "-", "o"),
            "falsa_posicion": ("Falsa Posición", THEME["accent_falsa_posicion"][0], "--", "s"),
            "punto_fijo": ("Punto Fijo", THEME["accent_punto_fijo"][0], "-.", "D"),
            "newton_raphson": ("Newton-Raphson", THEME["accent_newton"][0], "-", "^"),
            "secante": ("Secante", THEME["accent_secante"][0], ":", "v"),
            "secante_mod": ("Secante Mod.", THEME["accent_secante_mod"][0], "--", "P"),
            "nr_mult": ("N-R Multip. (m=2)", THEME["accent_multiples"][0], "-.", "*"),
            "nr_u": ("N-R u(x)", "#F43F5E", ":", "X"),
            "sec_u": ("Secante u(x)", "#A855F7", "--", "d"),
        }

        self.resultados_grafica = []
        exitosos = []
        errores_metodos = []

        a, b = min(x1, x2), max(x1, x2)

        for clave in seleccionados:
            nombre, color, ls, marker = estilos[clave]
            try:
                if clave == "biseccion":
                    filas, raiz, motivo = biseccion(f, a, b, max_iter, tol)
                elif clave == "falsa_posicion":
                    filas, raiz, motivo = falsa_posicion(f, a, b, max_iter, tol)
                elif clave == "punto_fijo":
                    _, g = auto_despejar_punto_fijo(expr_f, x1)
                    filas, raiz, motivo = punto_fijo(g, x1, max_iter, tol)
                elif clave == "newton_raphson":
                    filas, raiz, motivo = newton_raphson(f, x1, df=None, max_iter=max_iter, tol=tol)
                elif clave == "secante":
                    filas, raiz, motivo = secante(f, x1, x2, max_iter, tol)
                elif clave == "secante_mod":
                    filas, raiz, motivo = secante_modificado(f, x1, delta=0.01, max_iter=max_iter, tol=tol)
                elif clave == "nr_mult":
                    filas, raiz, motivo = newton_multiplicidad(f, x1, m=2, df=None, max_iter=max_iter, tol=tol)
                elif clave == "nr_u":
                    filas, raiz, motivo = newton_auxiliar_u(f, x1, df=None, d2f=None, max_iter=max_iter, tol=tol)
                elif clave == "sec_u":
                    filas, raiz, motivo = secante_raices_multiples(f, x1, x2, df=None, max_iter=max_iter, tol=tol)
                else:
                    continue

                err_final = filas[-1][-2]
                ns = [r[0] for r in filas]
                errs = [max(r[-2], 1e-16) for r in filas]
                self.resultados_grafica.append((nombre, color, ls, marker, ns, errs))

                if "Divergencia" not in motivo and "nula" not in motivo and "singular" not in motivo:
                    exitosos.append((nombre, len(filas), raiz, err_final, estilos[clave][1]))

            except Exception:
                errores_metodos.append(nombre)

        if errores_metodos:
            self.toast.mostrar(f"No aplicaron para este intervalo/función: {', '.join(errores_metodos)}")

        self.card_count.set_value(f"{len(seleccionados)} sel. / {len(exitosos)} OK")

        if exitosos:
            ganador = min(exitosos, key=lambda x: (x[1], x[3]))
            mejor_err = min(exitosos, key=lambda x: x[3])
            self.card_win.set_value(f"🏆 {ganador[0]} ({ganador[1]})", color=ganador[4])
            raiz_g = f"{ganador[2]:.3e}" if abs(ganador[2]) >= 1e6 else f"{ganador[2]:.6f}"
            self.card_raiz.set_value(raiz_g)
            self.card_err.set_value(f"{mejor_err[3]:.2e}")
        else:
            self.card_win.set_value("Sin convergencia", color=THEME["error"])
            self.card_raiz.set_value("—")
            self.card_err.set_value("—")

        if self.resultados_grafica:
            self.plot_panel.redibujar(self._dibujar_comparativa)
        else:
            self.plot_panel.fig.clear()
            self.plot_panel.canvas.draw()

    def _dibujar_comparativa(self, fig):
        from matplotlib.ticker import MaxNLocator
        ax = fig.add_subplot(111)

        # Determinar límite X inteligente para que los métodos rápidos no queden aplastados
        convergentes_n = [len(ns) for _, _, _, _, ns, errs in self.resultados_grafica if errs[-1] <= errs[0] * 0.5]
        max_total_n = max(len(ns) for _, _, _, _, ns, _ in self.resultados_grafica)
        if convergentes_n and max_total_n > max(convergentes_n) * 2:
            x_lim_max = max(convergentes_n) + 2
        else:
            x_lim_max = max_total_n + 0.5

        for idx, (nombre, color, ls, marker, ns, errs) in enumerate(self.resultados_grafica):
            ax.plot(
                ns, errs,
                linestyle=ls,
                marker=marker,
                color=color,
                lw=2.2,
                ms=6,
                alpha=0.9,
                zorder=3 + (len(self.resultados_grafica) - idx),
                label=f"{nombre} ({len(ns)} it.)"
            )

        ax.set_xlim(0.7, x_lim_max)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_yscale("log")
        ax.set_title("Comparativa de Convergencia: Error Absoluto por Iteración")
        ax.set_xlabel("Número de Iteración")
        ax.set_ylabel("Error Absoluto (escala logarítmica)")
        ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0), borderaxespad=0, fontsize=9)

    def actualizar_estilo_modo(self, modo):
        if self.resultados_grafica:
            self.plot_panel.redibujar()
