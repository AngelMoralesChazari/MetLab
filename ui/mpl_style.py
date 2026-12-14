"""
Estilos personalizados de Matplotlib para MetLab.
Garantiza que las gráficas armonicen perfectamente con el modo Claro y Oscuro.
"""
import matplotlib as mpl
from ui.theme import THEME


def aplicar_tema(modo="light"):
    """
    Ajusta rcParams de matplotlib según el modo ('light' o 'dark').
    """
    idx = 0 if modo.lower() == "light" else 1

    bg_surface = THEME["bg_surface"][idx]
    text_color = THEME["text_main"][idx]
    text_muted = THEME["text_muted"][idx]
    grid_color = THEME["border"][idx]

    mpl.rcParams.update({
        # Optimizaciones de rasterización de alta velocidad (fluidez en Windows)
        "path.simplify": True,
        "path.simplify_threshold": 1.0,
        "agg.path.chunksize": 20000,

        # Fondo
        "figure.facecolor": bg_surface,
        "axes.facecolor": bg_surface,
        "savefig.facecolor": bg_surface,

        # Textos y fuentes
        "font.family": "sans-serif",
        "font.sans-serif": ["Inter", "Segoe UI Variable", "Segoe UI", "DejaVu Sans", "Helvetica", "sans-serif"],
        "text.color": text_color,
        "axes.labelcolor": text_muted,
        "xtick.color": text_muted,
        "ytick.color": text_muted,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,

        # Líneas y bordes
        "lines.linewidth": 2.2,
        "axes.linewidth": 1.0,
        "axes.edgecolor": grid_color,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": True,
        "axes.spines.bottom": True,

        # Cuadrícula
        "axes.grid": True,
        "grid.color": grid_color,
        "grid.linestyle": "--",
        "grid.linewidth": 0.8,
        "grid.alpha": 0.5,

        # Leyenda moderna
        "legend.frameon": False,
        "legend.fontsize": 9,
        "legend.labelcolor": text_color,
    })
