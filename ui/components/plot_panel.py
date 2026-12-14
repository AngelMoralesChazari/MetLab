import math
from tkinter import filedialog
import numpy as np
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from ui.theme import THEME, FONTS, RADIUS
from ui.mpl_style import aplicar_tema


class PlotPanel(ctk.CTkFrame):
    """
    Panel de gráficas interactivo de alta fluidez (~60 FPS, basado en SerieTaylor):
    - Zoom fluido centrado en el cursor con rueda del ratón / trackpad o Ctrl + (+ / -).
    - Desplazamiento (Pan) arrastrando con el ratón o con teclas de flecha.
    - Re-muestreo dinámico de funciones registradas para que NUNCA se corten al mover/alejar.
    - Soporte automático para ejes lineales y escala logarítmica.
    """
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_surface"],
            border_color=THEME["border"],
            border_width=1,
            corner_radius=RADIUS["card"],
            **kwargs
        )
        self.pack_propagate(True)

        # Barra de herramientas superior
        self.toolbar_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.toolbar_frame.pack(fill="x", padx=12, pady=(10, 4))

        self.lbl_title = ctk.CTkLabel(
            self.toolbar_frame,
            text="Visualización Gráfica",
            font=ctk.CTkFont(family=FONTS["section_title"][0], size=FONTS["section_title"][1], weight="bold"),
            text_color=THEME["text_main"]
        )
        self.lbl_title.pack(side="left")

        # Botones de acción
        self.btn_save = ctk.CTkButton(
            self.toolbar_frame,
            text="📷 Guardar PNG",
            width=95,
            height=28,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=THEME["bg_surface_subtle"],
            hover_color=THEME["border"],
            text_color=THEME["text_main"],
            command=self.guardar_grafica
        )
        self.btn_save.pack(side="right", padx=(4, 0))

        self.btn_home = ctk.CTkButton(
            self.toolbar_frame,
            text="⟲ Reset Zoom",
            width=85,
            height=28,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=THEME["bg_surface_subtle"],
            hover_color=THEME["border"],
            text_color=THEME["text_main"],
            command=self.reset_zoom
        )
        self.btn_home.pack(side="right", padx=4)

        self.btn_zoom_out = ctk.CTkButton(
            self.toolbar_frame,
            text="−",
            width=28,
            height=28,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=THEME["bg_surface_subtle"],
            hover_color=THEME["border"],
            text_color=THEME["text_main"],
            command=lambda: self.zoom_centro(1.22)
        )
        self.btn_zoom_out.pack(side="right", padx=2)

        self.btn_zoom_in = ctk.CTkButton(
            self.toolbar_frame,
            text="+",
            width=28,
            height=28,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=THEME["bg_surface_subtle"],
            hover_color=THEME["border"],
            text_color=THEME["text_main"],
            command=lambda: self.zoom_centro(0.82)
        )
        self.btn_zoom_in.pack(side="right", padx=2)

        # Canvas Matplotlib
        self.fig = Figure(figsize=(5.5, 5.0), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.canvas_widget.configure(cursor="hand2")

        self.current_draw_callback = None

        # Registro de funciones continuas [(ax, line, func)] para re-muestreo infinito
        self._dynamic_funcs = []

        # Estado de interacción fluida (Paced Frame Rendering estilo SerieTaylor)
        self._pan_active = False
        self._pan_ax = None
        self._pan_start_px = (0.0, 0.0)
        self._pan_start_xlim = (0.0, 1.0)
        self._pan_start_ylim = (0.0, 1.0)
        self._last_ax = None

        self._target_ax = None
        self._target_xlim = None
        self._target_ylim = None
        self._render_after_id = None
        self._wheel_after_id = None

        # Eventos de Matplotlib
        self.canvas.mpl_connect("button_press_event", self._on_press)
        self.canvas.mpl_connect("motion_notify_event", self._on_motion)
        self.canvas.mpl_connect("button_release_event", self._on_release)
        self.canvas.mpl_connect("scroll_event", self._on_scroll)

        # Atajos de teclado
        self.canvas_widget.bind("<Control-plus>", lambda _e: self.zoom_centro(0.82))
        self.canvas_widget.bind("<Control-equal>", lambda _e: self.zoom_centro(0.82))
        self.canvas_widget.bind("<Control-KP_Add>", lambda _e: self.zoom_centro(0.82))
        self.canvas_widget.bind("<Control-minus>", lambda _e: self.zoom_centro(1.22))
        self.canvas_widget.bind("<Control-KP_Subtract>", lambda _e: self.zoom_centro(1.22))
        self.canvas_widget.bind("<Left>", lambda _e: self._pan_step(-0.12, 0.0))
        self.canvas_widget.bind("<Right>", lambda _e: self._pan_step(0.12, 0.0))
        self.canvas_widget.bind("<Up>", lambda _e: self._pan_step(0.0, 0.12))
        self.canvas_widget.bind("<Down>", lambda _e: self._pan_step(0.0, -0.12))

    def registrar_funcion(self, ax, line, func):
        """Registra una curva (ax, Line2D, f(x)) para que se re-muestree al mover/alejar."""
        self._dynamic_funcs.append((ax, line, func))

    def _refrescar_curvas(self, ax_only=None, num_pts=400):
        for ax, line, func in self._dynamic_funcs:
            if ax_only is not None and ax is not ax_only:
                continue
            x0, x1 = ax.get_xlim()
            span = max(abs(x1 - x0), 1e-6)
            xs = np.linspace(x0 - span * 0.25, x1 + span * 0.25, num_pts)
            ys = []
            for x in xs:
                try:
                    v = func(float(x))
                    ys.append(np.nan if isinstance(v, complex) else v)
                except Exception:
                    ys.append(np.nan)
            line.set_data(xs, ys)

    def _schedule_render(self):
        if self._render_after_id is None:
            self._render_after_id = self.after(16, self._do_render_frame)

    def _do_render_frame(self):
        self._render_after_id = None
        if self._target_ax is not None and self._target_xlim is not None and self._target_ylim is not None:
            self._target_ax.set_xlim(self._target_xlim)
            self._target_ax.set_ylim(self._target_ylim)
            self._refrescar_curvas(self._target_ax, num_pts=240)
            self.canvas.draw()

    def _on_wheel_stopped(self):
        self._wheel_after_id = None
        if self._render_after_id is not None:
            self.after_cancel(self._render_after_id)
            self._render_after_id = None
        if self._target_ax is not None and self._target_xlim is not None and self._target_ylim is not None:
            self._target_ax.set_xlim(self._target_xlim)
            self._target_ax.set_ylim(self._target_ylim)
            self._refrescar_curvas(self._target_ax, num_pts=500)
            self.canvas.draw()

    def _get_target_ax(self):
        axes = self.fig.get_axes()
        if not axes:
            return None
        if self._last_ax in axes:
            return self._last_ax
        return axes[0]

    def _aplicar_zoom_en_ax(self, ax, cx, cy, scale):
        if ax is None:
            return

        if self._target_ax is ax and self._target_xlim is not None:
            x0, x1 = self._target_xlim
            y0, y1 = self._target_ylim
        else:
            x0, x1 = ax.get_xlim()
            y0, y1 = ax.get_ylim()

        # Eje X
        if ax.get_xscale() == "log" and x0 > 0 and x1 > 0 and cx > 0:
            lx0, lx1, lcx = math.log10(x0), math.log10(x1), math.log10(cx)
            nx0 = 10 ** (lcx - (lcx - lx0) * scale)
            nx1 = 10 ** (lcx + (lx1 - lcx) * scale)
        else:
            nx0 = cx - (cx - x0) * scale
            nx1 = cx + (x1 - cx) * scale

        # Eje Y
        if ax.get_yscale() == "log" and y0 > 0 and y1 > 0 and cy > 0:
            ly0, ly1, lcy = math.log10(y0), math.log10(y1), math.log10(cy)
            ny0 = 10 ** (lcy - (lcy - ly0) * scale)
            ny1 = 10 ** (lcy + (ly1 - lcy) * scale)
        else:
            ny0 = cy - (cy - y0) * scale
            ny1 = cy + (y1 - cy) * scale

        if abs(nx1 - nx0) > 1e-12 and abs(ny1 - ny0) > 1e-15:
            self._target_ax = ax
            self._target_xlim = [nx0, nx1]
            self._target_ylim = [ny0, ny1]
            self._schedule_render()

            if self._wheel_after_id is not None:
                self.after_cancel(self._wheel_after_id)
            self._wheel_after_id = self.after(120, self._on_wheel_stopped)

    def zoom_centro(self, scale):
        ax = self._get_target_ax()
        if ax is None:
            return
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        cx = (10 ** ((math.log10(x0) + math.log10(x1)) / 2)) if (ax.get_xscale() == "log" and x0 > 0 and x1 > 0) else (x0 + x1) / 2.0
        cy = (10 ** ((math.log10(y0) + math.log10(y1)) / 2)) if (ax.get_yscale() == "log" and y0 > 0 and y1 > 0) else (y0 + y1) / 2.0
        self._aplicar_zoom_en_ax(ax, cx, cy, scale)

    def _pan_step(self, frac_x, frac_y):
        ax = self._get_target_ax()
        if ax is None:
            return
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        dx = (x1 - x0) * frac_x
        nx0, nx1 = x0 + dx, x1 + dx
        if ax.get_yscale() == "log" and y0 > 0 and y1 > 0:
            ly0, ly1 = math.log10(y0), math.log10(y1)
            dy = (ly1 - ly0) * frac_y
            ny0, ny1 = 10 ** (ly0 + dy), 10 ** (ly1 + dy)
        else:
            dy = (y1 - y0) * frac_y
            ny0, ny1 = y0 + dy, y1 + dy

        self._target_ax = ax
        self._target_xlim = [nx0, nx1]
        self._target_ylim = [ny0, ny1]
        self._on_wheel_stopped()

    def _on_scroll(self, event):
        ax = event.inaxes
        if ax is None or event.xdata is None or event.ydata is None:
            return
        self._last_ax = ax
        scale = 0.85 if event.button == "up" else 1.18
        self._aplicar_zoom_en_ax(ax, event.xdata, event.ydata, scale)

    def _on_press(self, event):
        if event.button in (1, 2, 3) and event.inaxes is not None:
            self.canvas_widget.focus_set()
            self._pan_active = True
            self._pan_ax = event.inaxes
            self._last_ax = event.inaxes
            self._pan_start_px = (event.x, event.y)
            self._pan_start_xlim = event.inaxes.get_xlim()
            self._pan_start_ylim = event.inaxes.get_ylim()
            self._target_ax = event.inaxes
            self._target_xlim = list(self._pan_start_xlim)
            self._target_ylim = list(self._pan_start_ylim)
            self.canvas_widget.configure(cursor="fleur")

    def _on_motion(self, event):
        if event.inaxes is not None:
            self._last_ax = event.inaxes
        if not self._pan_active or self._pan_ax is None:
            return
        if event.x is None or event.y is None:
            return

        ax = self._pan_ax
        bbox = ax.bbox
        dx_px = event.x - self._pan_start_px[0]
        dy_px = event.y - self._pan_start_px[1]

        x0, x1 = self._pan_start_xlim
        dx_data = dx_px * ((x1 - x0) / max(bbox.width, 1.0))
        self._target_xlim = [x0 - dx_data, x1 - dx_data]

        y0, y1 = self._pan_start_ylim
        if ax.get_yscale() == "log" and y0 > 0 and y1 > 0:
            ly0, ly1 = math.log10(y0), math.log10(y1)
            dly = dy_px * ((ly1 - ly0) / max(bbox.height, 1.0))
            self._target_ylim = [10 ** (ly0 - dly), 10 ** (ly1 - dly)]
        else:
            dy_data = dy_px * ((y1 - y0) / max(bbox.height, 1.0))
            self._target_ylim = [y0 - dy_data, y1 - dy_data]

        self._schedule_render()

    def _on_release(self, _event):
        if self._pan_active:
            self._pan_active = False
            self.canvas_widget.configure(cursor="hand2")
            self._on_wheel_stopped()
            self._pan_ax = None

    def reset_zoom(self):
        if self.current_draw_callback:
            self.redibujar()

    def guardar_grafica(self):
        archivo = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("Imagen PNG", "*.png"), ("Todos los archivos", "*.*")],
            title="Guardar gráfica como PNG"
        )
        if archivo:
            self.fig.savefig(archivo, dpi=200, bbox_inches="tight")

    def redibujar(self, draw_func=None):
        if draw_func:
            self.current_draw_callback = draw_func
        if self.current_draw_callback:
            modo = ctk.get_appearance_mode()
            aplicar_tema(modo)
            self.fig.clear()
            self._dynamic_funcs.clear()
            self._last_ax = None
            self._target_ax = None
            self._target_xlim = None
            self._target_ylim = None
            self.current_draw_callback(self.fig)
            self.fig.tight_layout()
            self.canvas.draw()
            self.canvas_widget.update_idletasks()
