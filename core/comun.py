import math
import re

def preparar_expresion(texto):
    """Convierte expresiones algebraicas típicas en sintaxis válida de Python."""
    t = texto.strip().replace("^", "**")
    # Manejar notación científica como 1e-2 o 1x10^-2 antes de reemplazar variables
    t = re.sub(r"(\d)\s*[xX]\s*10\*{2}\(?([+-]?\d+)\)?", r"\1e\2", t)
    t = re.sub(r"(\d)\s*(?!e[-+]?\d)(?=[a-zA-Z(])", r"\1*", t)  # 3x -> 3*x, 2y -> 2*y
    t = re.sub(r"(\))\s*(?=[a-zA-Z0-9(])", r"\1*", t)           # )x -> )*x
    t = re.sub(r"\b([xyz])\s*(?=\()", r"\1*", t)                 # x( -> x*(, y( -> y*(
    return t

def parsear_tolerancia(texto):
    """Parsea tolerancia en formatos como '0.001', '1e-3', '1x10^-3', '1x10⁻²', etc."""
    t = str(texto).strip()
    if not t or t == "0":
        return 0.0

    superindices = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
    t = t.translate(superindices)

    match = re.match(r"^([+-]?\d*(?:\.\d+)?)\s*[xX*]\s*10\^?([+-]?\d+)$", t)
    if match:
        coef_str = match.group(1)
        coef = float(coef_str) if coef_str not in ("", "+", "-") else float(coef_str + "1")
        exp = float(match.group(2))
        return coef * (10 ** exp)

    return float(t)

def _entorno_math():
    permitidos = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    permitidos.update({
        "abs": abs,
        "ln": math.log,
        "E": math.e,
        "cbrt": lambda v: (v ** (1.0 / 3.0)) if v >= 0 else -((-v) ** (1.0 / 3.0)),
        "root": lambda v, n=3: (v ** (1.0 / n)) if (v >= 0 or n % 2 == 0) else -((-v) ** (1.0 / n)),
    })
    return permitidos

def crear_funcion(texto):
    expr = preparar_expresion(texto)
    permitidos = _entorno_math()
    codigo = compile(expr, "<f(x)>", "eval")

    def f(x):
        return eval(codigo, {"__builtins__": {}}, {**permitidos, "x": float(x)})

    f(1.0)  # Prueba rápida para detectar errores de sintaxis
    return f

def crear_funcion_multivariable(texto, variables=("x", "y")):
    """Crea una función f(x, y, ...) a partir de una expresión algebraica."""
    expr = preparar_expresion(texto)
    permitidos = _entorno_math()
    codigo = compile(expr, "<f(vars)>", "eval")

    def f(*valores):
        env = {**permitidos}
        for var, val in zip(variables, valores):
            env[var] = float(val)
        return float(eval(codigo, {"__builtins__": {}}, env))

    # Prueba rápida
    f(*([1.0] * len(variables)))
    return f

def derivada_numerica(f, x, h=1e-6):
    """Aproxima f'(x) mediante diferencia finita centrada."""
    return (f(x + h) - f(x - h)) / (2.0 * h)

def segunda_derivada_numerica(f, x, h=1e-5):
    """Aproxima f''(x) mediante diferencia finita centrada."""
    return (f(x + h) - 2.0 * f(x) + f(x - h)) / (h ** 2)
