import math
import re

def preparar_expresion(texto):
    """Convierte expresiones algebraicas típicas en sintaxis válida de Python."""
    t = texto.strip().replace("^", "**")
    # Manejar notación científica como 1e-2 o 1x10^-2 antes de reemplazar variables
    t = re.sub(r"(\d)\s*[xX]\s*10\*{2}\(?([+-]?\d+)\)?", r"\1e\2", t)
    t = re.sub(r"(\d)\s*(?!e[-+]?\d)(?=[a-zA-Z(])", r"\1*", t)  # 3x -> 3*x
    t = re.sub(r"(\))\s*(?=[a-zA-Z0-9(])", r"\1*", t)           # )x -> )*x
    t = re.sub(r"\bx\s*(?=\()", "x*", t)                          # x( -> x*(
    return t

def parsear_tolerancia(texto):
    """Parsea tolerancia en formatos como '0.001', '1e-3', '1x10^-3', '1x10⁻²', etc."""
    t = str(texto).strip()
    if not t or t == "0":
        return 0.0

    # Reemplazar superíndices comunes
    superindices = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
    t = t.translate(superindices)
    
    match = re.match(r"^([+-]?\d*(?:\.\d+)?)\s*[xX*]\s*10\^?([+-]?\d+)$", t)
    if match:
        coef_str = match.group(1)
        coef = float(coef_str) if coef_str not in ("", "+", "-") else float(coef_str + "1")
        exp = float(match.group(2))
        return coef * (10 ** exp)
    
    return float(t)

def crear_funcion(texto):
    expr = preparar_expresion(texto)
    permitidos = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    permitidos.update({"abs": abs, "ln": math.log})
    codigo = compile(expr, "<f(x)>", "eval")

    def f(x):
        return eval(codigo, {"__builtins__": {}}, {**permitidos, "x": float(x)})

    f(1.0)  # Prueba rápida para detectar errores de sintaxis
    return f
