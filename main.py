#!/usr/bin/env python3
"""
MetLab - Laboratorio de Métodos Numéricos
Punto de entrada principal de la aplicación.
Soporta el parámetro '--taylor' para lanzar el sistema completo de Serie de Taylor (PySide6).
"""
import sys
import os
import platform
import traceback

# Soporte de alta resolución (DPI awareness) en Windows
if platform.system() == "Windows":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def _cerrar_splash():
    try:
        import pyi_splash
        pyi_splash.close()
    except Exception:
        pass


def _mostrar_error_fatal(err_texto):
    _cerrar_splash()
    try:
        log_path = os.path.join(os.path.dirname(sys.executable if getattr(sys, "frozen", False) else __file__), "metlab_error.log")
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(err_texto)
    except Exception:
        pass
    if platform.system() == "Windows":
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, err_texto[:1000], "Error al iniciar MetLab", 0x10)
        except Exception:
            pass
    else:
        print(err_texto, file=sys.stderr)


def _run_serie_taylor():
    """Inicia la aplicación completa de Serie de Taylor en su propio proceso."""
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    taylor_dir = os.path.join(base_dir, "SerieTaylor")
    if taylor_dir not in sys.path:
        sys.path.insert(0, taylor_dir)

    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import Qt

    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    qt_app = QApplication(sys.argv)
    qt_app.setApplicationName("Serie de Taylor - Calculadora y Análisis Visual")
    qt_app.setOrganizationName("MetodosNumericos")
    qt_app.setApplicationVersion("1.0.0")

    from ui.main_window import MainWindow
    window = MainWindow()
    _cerrar_splash()
    window.show()
    sys.exit(qt_app.exec())


def main():
    try:
        if "--taylor" in sys.argv:
            _run_serie_taylor()
            return

        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        if base_dir not in sys.path:
            sys.path.insert(0, base_dir)

        from ui.app import MetLabApp

        app = MetLabApp()
        _cerrar_splash()
        app.mainloop()
    except Exception:
        _mostrar_error_fatal(traceback.format_exc())


if __name__ == "__main__":
    main()
