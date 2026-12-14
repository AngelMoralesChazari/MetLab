from core.comun import derivada_numerica, segunda_derivada_numerica


def newton_multiplicidad(f, x0, m=2, df=None, max_iter=100, tol=0.0, criterio_error="absoluto"):
    """
    Newton-Raphson modificado por multiplicidad m de la raíz:
    x_{i+1} = x_i - m * [ f(x_i) / f'(x_i) ]
    Retorna (filas, raiz, motivo), cada fila:
    (i, x_i, f(x_i), f'(x_i), x_{i+1}, f(x_{i+1}), err_abs, err_rel_pct)
    """
    if m <= 0:
        raise ValueError("La multiplicidad m debe ser mayor que cero.")

    filas = []
    x_curr = float(x0)
    motivo = "Máx. iteraciones"

    for i in range(1, max_iter + 1):
        fx = f(x_curr)
        dfx = df(x_curr) if df is not None else derivada_numerica(f, x_curr)

        if abs(dfx) < 1e-14:
            motivo = f"Derivada nula (it. {i})"
            break

        x_next = x_curr - m * (fx / dfx)
        f_next = f(x_next)
        err_abs = abs(x_next - x_curr)
        err_rel_pct = (err_abs / abs(x_next) * 100.0) if x_next != 0 else None

        filas.append((i, x_curr, fx, dfx, x_next, f_next, err_abs, err_rel_pct))

        if f_next == 0:
            motivo = "Raíz exacta (f(x) = 0)"
            break

        if tol > 0:
            if criterio_error == "porcentual" and (err_rel_pct is not None and err_rel_pct <= tol):
                motivo = f"Tol. % alcanzada (≤ {tol:g}%)"
                break
            elif criterio_error == "absoluto" and err_abs <= tol:
                motivo = f"Tol. alcanzada (≤ {tol:g})"
                break

        x_curr = x_next

    raiz = filas[-1][4] if filas else x_curr
    return filas, raiz, motivo


def newton_auxiliar_u(f, x0, df=None, d2f=None, max_iter=100, tol=0.0, criterio_error="absoluto"):
    """
    Newton-Raphson modificado con función auxiliar u(x) = f(x) / f'(x):
    x_{i+1} = x_i - [ f(x_i) * f'(x_i) ] / [ (f'(x_i))^2 - f(x_i) * f''(x_i) ]
    Restaura convergencia cuadrática sin conocer la multiplicidad m.
    Retorna (filas, raiz, motivo), cada fila:
    (i, x_i, f(x_i), u(x_i), x_{i+1}, f(x_{i+1}), err_abs, err_rel_pct)
    """
    filas = []
    x_curr = float(x0)
    motivo = "Se alcanzó el número máximo de iteraciones"

    for i in range(1, max_iter + 1):
        fx = f(x_curr)
        dfx = df(x_curr) if df is not None else derivada_numerica(f, x_curr)
        d2fx = d2f(x_curr) if d2f is not None else segunda_derivada_numerica(f, x_curr)

        if abs(dfx) < 1e-14:
            ux = 0.0
        else:
            ux = fx / dfx

        denominador = (dfx ** 2) - (fx * d2fx)
        if abs(denominador) < 1e-15:
            motivo = f"Denominador nulo (it. {i})"
            break

        x_next = x_curr - (fx * dfx) / denominador
        f_next = f(x_next)
        err_abs = abs(x_next - x_curr)
        err_rel_pct = (err_abs / abs(x_next) * 100.0) if x_next != 0 else None

        filas.append((i, x_curr, fx, ux, x_next, f_next, err_abs, err_rel_pct))

        if f_next == 0:
            motivo = "Raíz exacta (f(x) = 0)"
            break

        if tol > 0:
            if criterio_error == "porcentual" and (err_rel_pct is not None and err_rel_pct <= tol):
                motivo = f"Tol. % alcanzada (≤ {tol:g}%)"
                break
            elif criterio_error == "absoluto" and err_abs <= tol:
                motivo = f"Tol. alcanzada (≤ {tol:g})"
                break

        x_curr = x_next

    raiz = filas[-1][4] if filas else x_curr
    return filas, raiz, motivo


def secante_raices_multiples(f, x_prev, x_curr, df=None, max_iter=100, tol=0.0, criterio_error="absoluto"):
    """
    Método de la Secante para raíces múltiples usando u(x) = f(x) / f'(x):
    x_{i+1} = x_i - [ u(x_i) * (x_i - x_{i-1}) ] / [ u(x_i) - u(x_{i-1}) ]
    Retorna (filas, raiz, motivo), cada fila:
    (i, x_{i-1}, x_i, x_{i+1}, u(x_{i-1}), u(x_i), f(x_{i+1}), err_abs, err_rel_pct)
    """
    def calc_u(x):
        fx = f(x)
        dfx = df(x) if df is not None else derivada_numerica(f, x)
        if abs(dfx) < 1e-14:
            raise ValueError(f"Derivada f'({x:.6g}) ≈ 0 al evaluar u(x) = f(x)/f'(x).")
        return fx / dfx

    filas = []
    motivo = "Se alcanzó el número máximo de iteraciones"

    for i in range(1, max_iter + 1):
        u_prev = calc_u(x_prev)
        u_curr = calc_u(x_curr)

        denominador = u_curr - u_prev
        if abs(denominador) < 1e-15:
            motivo = f"División por cero (it. {i})"
            break

        x_next = x_curr - (u_curr * (x_curr - x_prev)) / denominador
        f_next = f(x_next)
        err_abs = abs(x_next - x_curr)
        err_rel_pct = (err_abs / abs(x_next) * 100.0) if x_next != 0 else None

        filas.append((i, x_prev, x_curr, x_next, u_prev, u_curr, f_next, err_abs, err_rel_pct))

        if f_next == 0:
            motivo = "Raíz exacta (f(x) = 0)"
            break

        if tol > 0:
            if criterio_error == "porcentual" and (err_rel_pct is not None and err_rel_pct <= tol):
                motivo = f"Tol. % alcanzada (≤ {tol:g}%)"
                break
            elif criterio_error == "absoluto" and err_abs <= tol:
                motivo = f"Tol. alcanzada (≤ {tol:g})"
                break

        x_prev = x_curr
        x_curr = x_next

    raiz = filas[-1][3] if filas else x_curr
    return filas, raiz, motivo
