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


class ComparacionView(ctk.CTkFrame):
    """Vista para comparar simultáneamente Bisección, Falsa Posición y Secante."""
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.accent_color = THEME["accent_comparar"]
        self.filas_b = []
        self.filas_fp = []
        self.filas_s = []

        self._crear_interfaz()

    def _crear_interfaz(self):
        self.toast = Toast(self)

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(12, 8))

        lbl_cat = ctk.CTkLabel(
            hdr,
            text="ANÁLISIS COMPARATIVO DE CONVERGENCIA",
            font=ctk.CTkFont(family=FONTS["badge"][0], size=10, weight="bold"),
            text_color=self.accent_color
        )
        lbl_cat.pack(anchor="w")

        lbl_t = ctk.CTkLabel(
            hdr,
            text="Comparativa de Eficiencia",
            font=ctk.CTkFont(family=FONTS["view_title"][0], size=20, weight="bold"),
            text_color=THEME["text_main"]
        )
        lbl_t.pack(anchor="w")

        # Tarjeta de parámetros
        card_params = Card(self)
        card_params.pack(fill="x", padx=24, pady=(0, 12))

        grid = ctk.CTkFrame(card_params, fg_color="transparent")
        grid.pack(fill="x", padx=16, pady=14)

        ctk.CTkLabel(grid, text="f(x) =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=0, padx=(0, 4), sticky="e")
        self.entry_f = ctk.CTkEntry(grid, width=210, corner_radius=RADIUS["input"])
        self.entry_f.insert(0, "-2x^2 + 3x + 3")
        self.entry_f.grid(row=0, column=1, padx=(0, 12))

        ctk.CTkLabel(grid, text="x₁ / a =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=2, padx=(0, 4), sticky="e")
        self.entry_x1 = ctk.CTkEntry(grid, width=75, corner_radius=RADIUS["input"])
        self.entry_x1.insert(0, "2")
        self.entry_x1.grid(row=0, column=3, padx=(0, 12))

        ctk.CTkLabel(grid, text="x₂ / b =", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=4, padx=(0, 4), sticky="e")
        self.entry_x2 = ctk.CTkEntry(grid, width=75, corner_radius=RADIUS["input"])
        self.entry_x2.insert(0, "3")
        self.entry_x2.grid(row=0, column=5, padx=(0, 12))

        ctk.CTkLabel(grid, text="Tolerancia:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=6, padx=(0, 4), sticky="e")
        self.entry_tol = ctk.CTkEntry(grid, width=105, corner_radius=RADIUS["input"])
        self.entry_tol.insert(0, "1x10^-4")
        self.entry_tol.grid(row=0, column=7, padx=(0, 12))

        ctk.CTkLabel(grid, text="Iter. máx:", font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"), text_color=THEME["text_main"]).grid(row=0, column=8, padx=(0, 4), sticky="e")
        self.entry_iter = ctk.CTkEntry(grid, width=65, corner_radius=RADIUS["input"])
        self.entry_iter.insert(0, "50")
        self.entry_iter.grid(row=0, column=9, padx=(0, 14))

        self.btn_comp = ctk.CTkButton(
            grid,
            text="Comparar Todos",
            width=130,
            height=32,
            corner_radius=RADIUS["button"],
            fg_color=self.accent_color,
            hover_color=THEME["accent_hover"],
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=12, weight="bold"),
            command=self.comparar
        )
        self.btn_comp.grid(row=0, column=10)

        # Fila de stat cards para los 3 métodos
        frame_stats = ctk.CTkFrame(self, fg_color="transparent")
        frame_stats.pack(fill="x", padx=24, pady=(0, 12))

        self.card_b = StatCard(frame_stats, label="Bisección (Iters)", value="—", accent_color=THEME["accent_biseccion"])
        self.card_b.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.card_fp = StatCard(frame_stats, label="Falsa Posición (Iters)", value="—", accent_color=THEME["accent_falsa_posicion"])
        self.card_fp.pack(side="left", fill="x", expand=True, padx=4)

        self.card_s = StatCard(frame_stats, label="Secante (Iters)", value="—", accent_color=THEME["accent_secante"])
        self.card_s.pack(side="left", fill="x", expand=True, padx=4)

        self.card_win = StatCard(frame_stats, label="Método Más Rápido", value="—", accent_color=THEME["success"])
        self.card_win.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # Gráfica única comparativa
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

    def comparar(self):
        self.toast.ocultar()
        self.math_keyboard.ocultar()
        try:
            f = crear_funcion(self.entry_f.get())
            x1 = float(self.entry_x1.get())
            x2 = float(self.entry_x2.get())
            tol = parsear_tolerancia(self.entry_tol.get())
            max_iter = int(self.entry_iter.get())

            fb, rb, mb = biseccion(f, min(x1, x2), max(x1, x2), max_iter, tol)
            ffp, rfp, mfp = falsa_posicion(f, min(x1, x2), max(x1, x2), max_iter, tol)
            fs, rs, ms = secante(f, x1, x2, max_iter, tol)

            self.filas_b = fb
            self.filas_fp = ffp
            self.filas_s = fs

            self.card_b.set_value(f"{len(fb)} iters")
            self.card_fp.set_value(f"{len(ffp)} iters")
            self.card_s.set_value(f"{len(fs)} iters")

            resultados = [("Secante", len(fs)), ("Falsa Posición", len(ffp)), ("Bisección", len(fb))]
            ganador = min(resultados, key=lambda x: x[1])
            self.card_win.set_value(f"🏆 {ganador[0]} ({ganador[1]} iters)")

            self.plot_panel.redibujar(self._dibujar_comparativa)

        except Exception as ex:
            self.toast.mostrar(str(ex))

    def _dibujar_comparativa(self, fig):
        ax = fig.add_subplot(111)

        ax.plot([r[0] for r in self.filas_b], [r[7] for r in self.filas_b], "o-", color=THEME["accent_biseccion"][0], lw=2.2, label=f"Bisección ({len(self.filas_b)} iters)")
        ax.plot([r[0] for r in self.filas_fp], [r[7] for r in self.filas_fp], "s--", color=THEME["accent_falsa_posicion"][0], lw=2.2, label=f"Falsa Posición ({len(self.filas_fp)} iters)")
        ax.plot([r[0] for r in self.filas_s], [r[7] for r in self.filas_s], "^:", color=THEME["accent_secante"][0], lw=2.5, label=f"Secante ({len(self.filas_s)} iters)")

        ax.set_yscale("log")
        ax.set_title("Comparativa de Convergencia: Error Absoluto por Iteración")
        ax.set_xlabel("Número de Iteración")
        ax.set_ylabel("Error Absoluto (escala logarítmica)")
        ax.legend(loc="upper right")

    def actualizar_estilo_modo(self, modo):
        if self.filas_b:
            self.plot_panel.redibujar()
