import customtkinter as ctk
from ui.theme import THEME, FONTS, RADIUS
from ui.components.method_card import MethodCard

# ==============================================================================
# CONFIGURACIÓN DE TAMAÑO DE LA CUADRÍCULA (Ajusta aquí fácilmente)
# ==============================================================================
ANCHO_MAXIMO_GRID = 980      # Ancho total de la cuadrícula de tarjetas (en px)
COLUMNAS_GRID = 3            # Número de columnas en la cuadrícula (2 o 3)
ESPACIADO_GRID_X = 10        # Separación horizontal entre tarjetas
ESPACIADO_GRID_Y = 10        # Separación vertical entre tarjetas
# ==============================================================================


class HomeView(ctk.CTkFrame):
    """Pantalla de Bienvenida adaptada con filtros por categoría y cuadrícula scrollable."""
    def __init__(self, master, on_select_method, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.on_select_method = on_select_method

        # Contenedor principal
        wrapper = ctk.CTkFrame(self, fg_color="transparent")
        wrapper.pack(fill="both", expand=True, padx=24, pady=16)

        # Hero Header compacto
        lbl_badge = ctk.CTkLabel(
            wrapper,
            text="MÉTODOS NUMÉRICOS • CERRADOS, ABIERTOS, RAÍCES MÚLTIPLES Y SISTEMAS",
            font=ctk.CTkFont(family=FONTS["badge"][0], size=9, weight="bold"),
            text_color=THEME["accent_primary"]
        )
        lbl_badge.pack(pady=(2, 2))

        lbl_title = ctk.CTkLabel(
            wrapper,
            text="Laboratorio Interactivo MetLab",
            font=ctk.CTkFont(family=FONTS["hero_title"][0], size=22, weight="bold"),
            text_color=THEME["text_main"]
        )
        lbl_title.pack(pady=(0, 4))

        lbl_sub = ctk.CTkLabel(
            wrapper,
            text="Selecciona una categoría o elige directamente un método numérico para calcular raíces, analizar errores y visualizar gráficas.",
            font=ctk.CTkFont(family=FONTS["subtitle"][0], size=12),
            text_color=THEME["text_muted"],
            justify="center"
        )
        lbl_sub.pack(pady=(0, 12))

        # Filtro por categorías
        self.filtro_var = ctk.StringVar(value="Todos")
        self.seg_filtro = ctk.CTkSegmentedButton(
            wrapper,
            values=["Todos", "Cerrados", "Abiertos", "Raíces Múltiples", "Sistemas", "Series"],
            variable=self.filtro_var,
            command=self._filtrar_tarjetas,
            font=ctk.CTkFont(family=FONTS["body_bold"][0], size=11, weight="bold"),
            corner_radius=RADIUS["button"],
            selected_color=THEME["accent_primary"],
            selected_hover_color=THEME["accent_hover"],
        )
        self.seg_filtro.pack(pady=(0, 14))

        # Área scrollable centrada para las tarjetas
        self.scroll_area = ctk.CTkScrollableFrame(
            wrapper,
            fg_color="transparent",
            width=ANCHO_MAXIMO_GRID
        )
        self.scroll_area.pack(fill="both", expand=True)

        self.grid_frame = ctk.CTkFrame(self.scroll_area, fg_color="transparent")
        self.grid_frame.pack(anchor="center")

        for c in range(COLUMNAS_GRID):
            self.grid_frame.columnconfigure(c, weight=1, minsize=300)

        self.tarjetas_data = [
            # --- Cerrados ---
            {
                "id": "biseccion",
                "grupo": "Cerrados",
                "icon": "◤",
                "title": "Bisección",
                "cat": "Cerrado • División a la mitad",
                "desc": "Divide el intervalo [a, b] a la mitad en cada iteración. Convergencia segura si f(a)·f(b) < 0.",
                "accent": THEME["accent_biseccion"],
            },
            {
                "id": "falsa_posicion",
                "grupo": "Cerrados",
                "icon": "◇",
                "title": "Falsa Posición",
                "cat": "Cerrado • Regula Falsi",
                "desc": "Interpolación lineal entre f(xₗ) y f(xᵤ) manteniendo siempre el intervalo cerrado con cambio de signo.",
                "accent": THEME["accent_falsa_posicion"],
            },
            # --- Abiertos (1 Ecuación) ---
            {
                "id": "punto_fijo",
                "grupo": "Abiertos",
                "icon": "↻",
                "title": "Punto Fijo",
                "cat": "Abierto • x = g(x)",
                "desc": "Sustitución sucesiva xᵢ₊₁ = g(xᵢ) obtenida al despejar la ecuación f(x) = 0.",
                "accent": THEME["accent_punto_fijo"],
            },
            {
                "id": "newton_raphson",
                "grupo": "Abiertos",
                "icon": "📐",
                "title": "Newton-Raphson",
                "cat": "Abierto • Derivada f'(x)",
                "desc": "Usa la recta tangente en xᵢ mediante f'(xᵢ) para alcanzar convergencia cuadrática.",
                "accent": THEME["accent_newton"],
            },
            {
                "id": "secante",
                "grupo": "Abiertos",
                "icon": "≈",
                "title": "Secante",
                "cat": "Abierto • Dos puntos",
                "desc": "Evita la derivada analítica aproximando la pendiente con los dos últimos puntos xᵢ₋₁ y xᵢ.",
                "accent": THEME["accent_secante"],
            },
            {
                "id": "secante_modificado",
                "grupo": "Abiertos",
                "icon": "δ",
                "title": "Secante Modificado",
                "cat": "Abierto • Perturbación δ",
                "desc": "Estima la derivada aplicando una pequeña perturbación fraccionaria δ sobre xᵢ.",
                "accent": THEME["accent_secante_mod"],
            },
            # --- Raíces Múltiples ---
            {
                "id": "nr_multiplicidad",
                "grupo": "Raíces Múltiples",
                "icon": "m×",
                "title": "N-R por Multiplicidad",
                "cat": "Raíces Múltiples • Factor m",
                "desc": "Incorpora el factor de multiplicidad m en Newton-Raphson para evitar pérdida de convergencia.",
                "accent": THEME["accent_multiples"],
            },
            {
                "id": "nr_auxiliar_u",
                "grupo": "Raíces Múltiples",
                "icon": "u(x)",
                "title": "N-R Función Auxiliar u(x)",
                "cat": "Raíces Múltiples • Sin conocer m",
                "desc": "Usa u(x) = f(x)/f'(x) para restaurar la convergencia cuadrática sin conocer m.",
                "accent": THEME["accent_multiples"],
            },
            {
                "id": "secante_multiples",
                "grupo": "Raíces Múltiples",
                "icon": "≈u",
                "title": "Secante Raíces Múltiples",
                "cat": "Raíces Múltiples • Secante en u(x)",
                "desc": "Aplica el esquema de la secante directamente sobre la función auxiliar u(x) = f(x)/f'(x).",
                "accent": THEME["accent_multiples"],
            },
            # --- Sistemas No Lineales ---
            {
                "id": "punto_fijo_sistema",
                "grupo": "Sistemas",
                "icon": "{G}",
                "title": "Punto Fijo (Sistemas)",
                "cat": "Sistemas • X = G(X)",
                "desc": "Extiende la sustitución sucesiva a 2 o 3 ecuaciones no lineales simultáneas.",
                "accent": THEME["accent_sistemas"],
            },
            {
                "id": "newton_sistema",
                "grupo": "Sistemas",
                "icon": "J(X)",
                "title": "Newton-Raphson (Sistemas)",
                "cat": "Sistemas • Matriz Jacobiana",
                "desc": "Resuelve sistemas no lineales usando series de Taylor multivariadas y el Jacobiano.",
                "accent": THEME["accent_sistemas"],
            },
            # --- Series ---
            {
                "id": "taylor",
                "grupo": "Series",
                "icon": "Σ",
                "title": "Serie de Taylor",
                "cat": "Series • Expansión Polinomial",
                "desc": "Calcula derivadas simbólicas, construye el polinomio Pₙ(x) alrededor de x₀ y analiza el error por orden.",
                "accent": THEME["accent_taylor"],
            },
            # --- Comparativa ---
            {
                "id": "comparacion",
                "grupo": "Cerrados",
                "icon": "⚡",
                "title": "Comparar Eficiencia",
                "cat": "Análisis • Bisección vs F.P. vs Secante",
                "desc": "Ejecuta en paralelo Bisección, Falsa Posición y Secante para comparar sus iteraciones y error.",
                "accent": THEME["accent_comparar"],
            },
        ]

        self.cards_widgets = []
        self._filtrar_tarjetas("Todos")

    def _filtrar_tarjetas(self, categoria):
        for w in self.cards_widgets:
            w.destroy()
        self.cards_widgets.clear()

        if categoria == "Todos":
            filtradas = self.tarjetas_data
        else:
            filtradas = [t for t in self.tarjetas_data if t["grupo"] == categoria or (categoria == "Abiertos" and t["id"] == "comparacion")]

        for idx, t in enumerate(filtradas):
            row = idx // COLUMNAS_GRID
            col = idx % COLUMNAS_GRID
            card = MethodCard(
                master=self.grid_frame,
                icon=t["icon"],
                title=t["title"],
                category=t["cat"],
                description=t["desc"],
                accent_color=t["accent"],
                on_click=lambda m=t["id"]: self.on_select_method(m)
            )
            card.grid(
                row=row,
                column=col,
                padx=ESPACIADO_GRID_X,
                pady=ESPACIADO_GRID_Y,
                sticky="nsew"
            )
            self.cards_widgets.append(card)
