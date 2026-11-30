def secante(f, x_prev, x_curr, max_iter=100, tol=0.0, criterio_error="absoluto"):
    """
    Método de la Secante (Método Abierto).
    Requiere dos aproximaciones x_{i-1} y x_i (no requiere cambio de signo).
    """
    filas = []
    motivo = "Se alcanzó el número máximo de iteraciones"

    for i in range(1, max_iter + 1):
        f_prev = f(x_prev)
        f_curr = f(x_curr)

        denominador = f_curr - f_prev
        if denominador == 0:
            motivo = f"División por cero en iteración {i} (f(x_{{i}}) == f(x_{{i-1}}))."
            break

        x_next = x_curr - (f_curr * (x_curr - x_prev)) / denominador
        f_next = f(x_next)

        err_abs = abs(x_next - x_curr)
        err_rel_frac = (abs(x_next - x_curr) / abs(x_next)) if x_next != 0 else 0.0
        err_rel_pct = err_rel_frac * 100.0 if x_next != 0 else None

        filas.append((i, x_prev, x_curr, x_next, f_prev, f_curr, f_next, err_abs, err_rel_pct))

        if f_next == 0:
            motivo = "Se encontró la raíz exacta (f(x) = 0)"
            break

        if tol > 0:
            if criterio_error == "porcentual" and (err_rel_pct is not None and err_rel_pct <= tol):
                motivo = f"Se alcanzó la tolerancia en Error Relativo ({err_rel_pct:.4f}% <= {tol:g}%)"
                break
            elif criterio_error == "absoluto" and err_abs <= tol:
                motivo = f"Se alcanzó la tolerancia en Error Absoluto (|x_{{i+1}} - x_i| <= {tol:g})"
                break

        x_prev = x_curr
        x_curr = x_next

    raiz = filas[-1][3] if filas else x_curr
    return filas, raiz, motivo
