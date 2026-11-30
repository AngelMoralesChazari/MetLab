#!/usr/bin/env python3
"""
MetLab - Laboratorio de Métodos Numéricos
Punto de entrada principal de la aplicación.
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

# Asegurar que el directorio raíz de metlab esté en el PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import MetLabApp


def main():
    app = MetLabApp()
    app.mainloop()


if __name__ == "__main__":
    main()
