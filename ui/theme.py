"""
Tokens de diseño para MetLab.
Define la paleta de colores para modo claro y oscuro, fuentes, radios y espaciados.
"""

# Tupla (Modo Claro, Modo Oscuro) compatible con CustomTkinter
THEME = {
    # Fondos y superficies
    "bg_app": ("#F6F8FB", "#0B1220"),
    "bg_surface": ("#FFFFFF", "#111A2E"),
    "bg_surface_subtle": ("#F1F5F9", "#162036"),
    "border": ("#E3E8EF", "#1F2A44"),
    "border_focus": ("#2563EB", "#3B82F6"),

    # Tipografía
    "text_main": ("#0F172A", "#E6EDF7"),
    "text_muted": ("#64748B", "#94A3B8"),
    "text_inverse": ("#FFFFFF", "#0F172A"),

    # Acentos principales
    "accent_primary": ("#2563EB", "#3B82F6"),
    "accent_hover": ("#1D4ED8", "#2563EB"),

    # Acentos por método numérico
    "accent_biseccion": ("#F59E0B", "#F59E0B"),      # Ámbar
    "accent_falsa_posicion": ("#10B981", "#10B981"), # Esmeralda
    "accent_punto_fijo": ("#06B6D4", "#22D3EE"),     # Cian
    "accent_newton": ("#3B82F6", "#60A5FA"),         # Azul
    "accent_secante": ("#8B5CF6", "#A78BFA"),        # Violeta
    "accent_secante_mod": ("#6366F1", "#818CF8"),    # Índigo
    "accent_multiples": ("#EC4899", "#F472B6"),      # Rosa / Magenta (Raíces Múltiples)
    "accent_sistemas": ("#EA580C", "#FB923C"),       # Naranja (Sistemas No Lineales)
    "accent_taylor": ("#0D9488", "#2DD4BF"),         # Turquesa (Serie de Taylor)
    "accent_comparar": ("#0284C7", "#38BDF8"),       # Celeste

    # Estados semánticos
    "success": ("#16A34A", "#22C55E"),
    "error": ("#DC2626", "#EF4444"),
    "error_bg": ("#FEE2E2", "#3B141E"),
    "warning": ("#D97706", "#F59E0B"),

    # Tablas (Treeview)
    "table_header_bg": ("#F1F5F9", "#162036"),
    "table_header_fg": ("#0F172A", "#E6EDF7"),
    "table_row_even": ("#FFFFFF", "#111A2E"),
    "table_row_odd": ("#F8FAFC", "#152038"),
    "table_select_bg": ("#DBEAFE", "#1E3A8A"),
    "table_select_fg": ("#1E40AF", "#93C5FD"),
}

FONTS = {
    "hero_title": ("Inter", 26, "bold"),
    "view_title": ("Inter", 20, "bold"),
    "subtitle": ("Inter", 13),
    "section_title": ("Inter", 14, "bold"),
    "body_bold": ("Inter", 12, "bold"),
    "body": ("Inter", 12),
    "caption": ("Inter", 11),
    "badge": ("Inter", 10, "bold"),
    "stat_number": ("Inter", 20, "bold"),
    "stat_label": ("Inter", 10, "bold"),
    "mono": ("JetBrains Mono", 11),
    "mono_sm": ("JetBrains Mono", 10),
}

RADIUS = {
    "card": 12,
    "button": 10,
    "input": 8,
    "badge": 6,
    "toast": 10,
}

SPACING = {
    "xs": 4,
    "sm": 8,
    "md": 16,
    "lg": 24,
    "xl": 32,
}
