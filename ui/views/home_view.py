import customtkinter as ctk
from ui.theme import THEME, FONTS
from ui.components.method_card import MethodCard

# ==============================================================================
# CONFIGURACIÓN DE TAMAÑO DE LA CUADRÍCULA (Ajusta aquí fácilmente)
# ==============================================================================
ANCHO_MAXIMO_GRID = 860      # Ancho total de la cuadrícula de tarjetas (en px)
ESPACIADO_GRID_X = 14        # Separación horizontal entre tarjetas
ESPACIADO_GRID_Y = 12        # Separación vertical entre tarjetas
# ==============================================================================


class HomeView(ctk.CTkFrame):
    """Pantalla de Inicio con dimensiones compactas y equilibradas."""
    def __init__(self, master, on_select_method, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.on_select_method = on_select_method

        # Contenedor central (acotado y centrado vertical/horizontalmente)
        wrapper = ctk.CTkFrame(self, fg_color="transparent")
        wrapper.pack(expand=True, pady=18)

        # Hero Header compacto
        lbl_badge = ctk.CTkLabel(
            wrapper,
            text="MÉTODOS NUMÉRICOS & SOLUCIÓN DE ECUACIONES",
            font=ctk.CTkFont(family=FONTS["badge"][0], size=9, weight="bold"),
            text_color=THEME["accent_primary"]
        )
        lbl_badge.pack(pady=(4, 2))

        lbl_title = ctk.CTkLabel(
            wrapper,
            text="Laboratorio Interactivo",
            font=ctk.CTkFont(family=FONTS["hero_title"][0], size=22, weight="bold"),
            text_color=THEME["text_main"]
        )
        lbl_title.pack(pady=(0, 4))

        lbl_sub = ctk.CTkLabel(
            wrapper,
            text="Elige un método para explorar sus cálculos y análisis de errores paso a paso,\n"
                 "o usa el comparador para ver cuál método converge más rápido con tus mismos datos.",
            font=ctk.CTkFont(family=FONTS["subtitle"][0], size=11),
            text_color=THEME["text_muted"],
            justify="center"
        )
        lbl_sub.pack(pady=(0, 18))

        # Cuadrícula acotada a ANCHO_MAXIMO_GRID
        grid_frame = ctk.CTkFrame(wrapper, fg_color="transparent", width=ANCHO_MAXIMO_GRID)
        grid_frame.pack()

        grid_frame.columnconfigure(0, weight=1, minsize=400)
        grid_frame.columnconfigure(1, weight=1, minsize=400)

        tarjetas = [
            {
                "id": "biseccion",
                "icon": "◤",
                "title": "Método de Bisección",
                "cat": "Método Cerrado • División a la mitad",
                "desc": "Divide a la mitad el intervalo que contiene la raíz. Seguro e infalible siempre que exista cambio de signo f(a)·f(b) < 0.",
                "accent": THEME["accent_biseccion"],
                "row": 0, "col": 0
            },
            {
                "id": "falsa_posicion",
                "icon": "◇",
                "title": "Falsa Posición (Regula Falsi)",
                "cat": "Método Cerrado • Interpolación lineal",
                "desc": "Une f(x_l) y f(x_u) con una secante buscando el corte con x. Aprovecha la inclinación conservando el corchete de signo cerrado.",
                "accent": THEME["accent_falsa_posicion"],
                "row": 0, "col": 1
            },
            {
                "id": "secante",
                "icon": "≈",
                "title": "Método de la Secante",
                "cat": "Método Abierto • Dos aproximaciones",
                "desc": "Aplica la secante entre los dos puntos más recientes sin importar el signo. No requiere encierro y converge a gran velocidad.",
                "accent": THEME["accent_secante"],
                "row": 1, "col": 0
            },
            {
                "id": "comparacion",
                "icon": "⚡",
                "title": "Comparativa de Eficiencia",
                "cat": "Análisis • Bisección vs Falsa Posición vs Secante",
                "desc": "Prueba los tres métodos en paralelo con la misma función y tolerancia para comparar cuál da la raíz en menos iteraciones.",
                "accent": THEME["accent_comparar"],
                "row": 1, "col": 1
            },
        ]

        for t in tarjetas:
            card = MethodCard(
                master=grid_frame,
                icon=t["icon"],
                title=t["title"],
                category=t["cat"],
                description=t["desc"],
                accent_color=t["accent"],
                on_click=lambda m=t["id"]: self.on_select_method(m)
            )
            card.grid(
                row=t["row"],
                column=t["col"],
                padx=ESPACIADO_GRID_X,
                pady=ESPACIADO_GRID_Y,
                sticky="nsew"
            )
