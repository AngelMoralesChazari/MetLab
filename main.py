#!/usr/bin/env python3
"""
MetLab - Laboratorio de Métodos Numéricos
Punto de entrada principal de la aplicación.
Soporta el parámetro '--taylor' para lanzar el sistema completo de Serie de Taylor (PySide6).
"""
import sys
import os
import platform

# Soporte de alta resolución (DPI awareness) en Windows
if platform.system() == "Windows":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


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
    window.show()
    sys.exit(qt_app.exec())


def main():
    if "--taylor" in sys.argv:
        _run_serie_taylor()
        return

    # Asegurar que el directorio raíz de metlab esté en el PYTHONPATH
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ui.app import MetLabApp

    app = MetLabApp()
    app.mainloop()


if __name__ == "__main__":
    main()
