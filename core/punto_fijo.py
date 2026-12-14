import re
from core.comun import crear_funcion, derivada_numerica, preparar_expresion


def _generar_candidatos_despeje(expr_f, x0):
    """
    Genera expresiones candidatas g(x) a partir de f(x) = 0.
    Devuelve lista de tuplas (texto_g, func_g).
    """
    candidatos = []

    # 1. Despeje trivial: x = x + f(x) (útil para exp(-x) - x -> exp(-x))
    #    o x = x - f(x)
    for signo, op in [(1, "+"), (-1, "-")]:
        txt = f"x {op} ({expr_f})"
        try:
            g = crear_funcion(txt)
            candidatos.append((txt, g))
        except Exception:
            pass

    # 2. Intentar detectar término lineal y término de grado n en polinomios simples
    #    Evaluamos f(x) como polinomio si es posible o buscamos término ax^k
    expr_py = preparar_expresion(expr_f).replace(" ", "")
    # Buscar términos tipo +ax^k o -ax^k o +ax o -ax
    terminos = re.findall(r"[+-]?[^+-]+", expr_py)
    if len(terminos) >= 2:
        for idx, term in enumerate(terminos):
            resto = "".join(t for j, t in enumerate(terminos) if j != idx)
            if not resto:
                continue
            # Caso término lineal: c*x o x o -x
            m_lin = re.fullmatch(r"([+-]?\d*(?:\.\d+)?)\*?x", term)
            if m_lin:
                coef_s = m_lin.group(1)
                coef = float(coef_s + "1") if coef_s in ("", "+", "-") else float(coef_s)
                if coef != 0:
                    # term + resto = 0 => coef*x = -(resto) => x = -(resto)/coef
                    txt = f"-({resto})/({coef:g})"
                    try:
                        g = crear_funcion(txt)
                        candidatos.append((txt, g))
                    except Exception:
                        pass
                continue

            # Caso término potencia: c*x**k
            m_pow = re.fullmatch(r"([+-]?\d*(?:\.\d+)?)\*?x\*\*(\d+)", term)
            if m_pow:
                coef_s = m_pow.group(1)
                coef = float(coef_s + "1") if coef_s in ("", "+", "-") else float(coef_s)
                exp = int(m_pow.group(2))
                if coef != 0 and exp >= 2:
                    # coef*x**exp = -(resto) => x = (-(resto)/coef)**(1/exp)
                    # Para exponentes impares en reales usamos raíz cúbica/impar con signo
                    if exp % 2 == 1:
                        txt = f"(lambda v: (v**(1/{exp}) if v >= 0 else -((-v)**(1/{exp}))))(-({resto})/({coef:g}))"
                        # Formato legible para mostrar al usuario:
                        txt_display = f"(-({resto})/({coef:g}))^(1/{exp})"
                        try:
                            # Crear función segura con soporte de signo negativo en raíz impar
                            g_base = crear_funcion(f"-({resto})/({coef:g})")
                            def g_odd(x, gb=g_base, e=exp):
                                v = gb(x)
                                return (v ** (1.0 / e)) if v >= 0 else -((-v) ** (1.0 / e))
                            g_odd(x0)
                            candidatos.append((txt_display, g_odd))
                        except Exception:
                            pass
                    else:
                        txt = f"(-({resto})/({coef:g}))^(1/{exp})"
                        try:
                            g = crear_funcion(txt)
                            v = g(x0)
                            if isinstance(v, (int, float)) and not isinstance(v, complex):
                                candidatos.append((txt, g))
                        except Exception:
                            pass

    # 3. Respaldo universal garantizado: g(x) = x - f(x) / f'(x0)
    #    Aquí g'(x0) = 0 < 1 siempre que f'(x0) != 0
    try:
        f = crear_funcion(expr_f)
        df_x0 = derivada_numerica(f, x0)
        if abs(df_x0) > 1e-12:
            txt = f"x - ({expr_f}) / ({df_x0:.6g})"
            g = crear_funcion(txt)
            candidatos.append((txt, g))
    except Exception:
        pass

    return candidatos


def _formatear_expr_legible(txt):
    """Limpia sintaxis Python para mostrarla de forma legible al usuario."""
    t = txt.replace("**", "^").replace("*", "")
    t = t.replace("(+", "(").replace("-(-", "(")
    return t


def auto_despejar_punto_fijo(expr_f, x0):
    """
    A partir de una ecuación f(x) = 0 y un punto inicial x0, selecciona
    automáticamente un despeje x = g(x) que cumpla |g'(x0)| < 1 (criterio de convergencia).
    Retorna (texto_g_legible, func_g).
    """
    candidatos = _generar_candidatos_despeje(expr_f, float(x0))
    if not candidatos:
        raise ValueError("No se pudo generar un despeje válido para f(x) = 0.")

    mejor = None
    mejor_deriv = float("inf")

    for txt, g in candidatos:
        try:
            dg = abs(derivada_numerica(g, float(x0)))
            # Verificar también que no diverja en el primer paso
            x1 = g(float(x0))
            if isinstance(x1, complex) or abs(x1) > 1e8:
                continue
            if dg < mejor_deriv:
                mejor_deriv = dg
                mejor = (_formatear_expr_legible(txt), g)
        except Exception:
            continue

    if mejor is None:
        txt, g = candidatos[-1]
        return _formatear_expr_legible(txt), g
    return mejor


def punto_fijo(g, x0, max_iter=100, tol=0.0, criterio_error="absoluto"):
    """
    Iteración simple de punto fijo (sustitución sucesiva).
    Resuelve x = g(x) mediante x_{i+1} = g(x_i).
    Retorna (filas, raiz, motivo), cada fila:
    (i, x_i, x_{i+1}, g(x_i) - x_i, err_abs, err_rel_pct)
    """
    filas = []
    x_curr = float(x0)
    motivo = "Máx. iteraciones"

    for i in range(1, max_iter + 1):
        x_next = g(x_curr)
        if isinstance(x_next, complex):
            motivo = "Valor complejo generado"
            break
        residuo = x_next - x_curr
        err_abs = abs(x_next - x_curr)
        err_rel_pct = (err_abs / abs(x_next) * 100.0) if x_next != 0 else None

        filas.append((i, x_curr, x_next, residuo, err_abs, err_rel_pct))

        if abs(x_next) > 1e12:
            motivo = "Divergencia (|x| > 10¹²)"
            break

        if err_abs == 0:
            motivo = "Convergencia exacta"
            break

        if tol > 0:
            if criterio_error == "porcentual" and (err_rel_pct is not None and err_rel_pct <= tol):
                motivo = f"Tol. % alcanzada (≤ {tol:g}%)"
                break
            elif criterio_error == "absoluto" and err_abs <= tol:
                motivo = f"Tol. alcanzada (≤ {tol:g})"
                break

        x_curr = x_next

    raiz = filas[-1][2] if filas else x_curr
    return filas, raiz, motivo
