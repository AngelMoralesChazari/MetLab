from core.comun import derivada_numerica


def newton_raphson(f, x0, df=None, max_iter=100, tol=0.0, criterio_error="absoluto"):
    """
    Método de Newton-Raphson para una ecuación no lineal.
    x_{i+1} = x_i - f(x_i) / f'(x_i)
    Si df es None, aproxima f'(x_i) numéricamente.
    Retorna (filas, raiz, motivo), cada fila:
    (i, x_i, f(x_i), f'(x_i), x_{i+1}, f(x_{i+1}), err_abs, err_rel_pct)
    """
    filas = []
    x_curr = float(x0)
    motivo = "Máx. iteraciones"

    for i in range(1, max_iter + 1):
        fx = f(x_curr)
        dfx = df(x_curr) if df is not None else derivada_numerica(f, x_curr)

        if abs(dfx) < 1e-14:
            motivo = f"Derivada nula (it. {i})"
            break

        x_next = x_curr - fx / dfx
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
