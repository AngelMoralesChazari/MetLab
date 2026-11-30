# 🔬 MetLab - Laboratorio Interactivo de Métodos Numéricos

**MetLab** es una aplicación de escritorio moderna y profesional desarrollada en **Python** con **CustomTkinter** y **Matplotlib** para el cálculo, análisis de errores y visualización gráfica interactiva de métodos numéricos para la obtención de raíces de ecuaciones no lineales.

---

## ✨ Características Principales

- **Arquitectura Modular Limpia:** Separación estricta entre la capa matemática (`core/`) y la capa de interfaz de usuario (`ui/`).
- **Diseño Moderno Tipo SaaS:**
  - Componentes con bordes redondeados y estilo visual minimalista.
  - Soporte completo de **Modo Claro** y **Modo Oscuro** en tiempo real con persistencia de preferencia de usuario.
  - Barra lateral (*Sidebar*) colapsable mediante botón hamburguesa `☰` para maximizar el área de trabajo en pantallas de cualquier tamaño.
- **Métodos Numéricos Implementados:**
  - ◤ **Método de Bisección** *(Método Cerrado - División a la mitad)*
  - ◇ **Método de Falsa Posición / Regula Falsi** *(Método Cerrado - Interpolación lineal)*
  - ≈ **Método de la Secante** *(Método Abierto - Aproximación por dos puntos)*
  - ⚡ **Comparativa de Eficiencia** *(Ejecución simultánea de los tres métodos con gráfica comparativa de convergencia de errores)*
- **Análisis Detallado de Errores:**
  - Cálculo por iteración de **Error Absoluto** y **Error Relativo Porcentual**.
  - Criterio de paro configurable por tolerancia (admite notación científica como `1x10^-3`, `1e-3`, `0.001`, etc.).
- **Exportación:** Exporta la tabla de iteraciones a formato **CSV** con un solo clic.
- **Gráficas Integradas:** Curva de la función $f(x)$, secantes/cuerdas en tiempo real y curva semilogarítmica de evolución de error con controles para guardar en **PNG**.

---

## 📁 Estructura del Proyecto

```text
metlab/
├── main.py                     # Punto de entrada de la aplicación
├── core/                       # Algoritmos numéricos puros (Sin interfaz gráfica)
│   ├── comun.py                # Compilador de funciones algebraicas y parser de tolerancias
│   ├── biseccion.py            # Algoritmo de Bisección
│   ├── falsa_posicion.py       # Algoritmo de Regula Falsi
│   └── secante.py              # Algoritmo de la Secante
└── ui/                         # Capa de presentación visual (CustomTkinter)
    ├── theme.py                # Tokens de color (Claro/Oscuro), fuentes y radios
    ├── mpl_style.py            # Adaptador de estilos dinámicos para Matplotlib
    ├── app.py                  # Ventana principal, router de vistas y gestión de temas
    ├── components/             # Widgets y componentes visuales reutilizables
    │   ├── sidebar.py          # Barra lateral colapsable (Expandida: 220px / Colapsada: 68px)
    │   ├── card.py             # Tarjeta contenedor base
    │   ├── stat_card.py        # Tarjeta métrica de resumen numérico
    │   ├── method_card.py      # Tarjeta interactiva para el menú de inicio
    │   ├── toast.py            # Banner de validación y mensajes de error
    │   ├── iter_table.py       # Tabla Treeview estilizada con filas alternadas
    │   └── plot_panel.py       # Canvas de Matplotlib con barra de herramientas integrada
    └── views/                  # Vistas principales de la aplicación
        ├── home_view.py        # Dashboard de bienvenida y cuadrícula de métodos
        ├── base_method_view.py # Clase abstracta/base para vistas de métodos
        ├── biseccion_view.py   # Vista del método de Bisección
        ├── falsa_posicion_view.py # Vista del método de Falsa Posición
        ├── secante_view.py     # Vista del método de la Secante
        └── comparacion_view.py # Vista comparativa simultánea
```

---

## 🚀 Requisitos e Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/metlab.git
cd metlab
```

### 2. Instalar dependencias
Asegúrate de contar con Python 3.10 o superior:
```bash
pip install customtkinter matplotlib numpy pillow
```

### 3. Ejecutar la aplicación
```bash
python3 main.py
```

---

## ⚙️ Personalización de Dimensiones

Si deseas ajustar los tamaños de las tarjetas en la pantalla de inicio, puedes modificarlos de forma sencilla en:
- `metlab/ui/views/home_view.py`: constante `ANCHO_MAXIMO_GRID` (por defecto `860`).
- `metlab/ui/components/method_card.py`: constantes `PADDING_X_CARD`, `PADDING_Y_CARD` y `WRAP_DESC_CARD`.

---

## 📄 Licencia
Distribuido bajo la Licencia MIT. Consulta `LICENSE` para más información.
# MatLab
