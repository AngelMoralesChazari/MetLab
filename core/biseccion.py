def biseccion(f, a, b, max_iter=100, tol=0.0, criterio_error="absoluto"):
    """
    Método de Bisección (Método Cerrado).
    Garantiza una raíz en [a, b] si f(a) * f(b) <= 0.
    """
    fa, fb = f(a), f(b)
    if fa * fb > 0:
        raise ValueError(
            f"f(a) y f(b) tienen el mismo signo:\n"
            f"f({a}) = {fa:.6g}\n"
            f"f({b}) = {fb:.6g}\n"
            "El método de Bisección requiere cambio de signo (f(a) * f(b) <= 0)."
        )

    filas = []
    c_ant = None
    motivo = "Se alcanzó el número máximo de iteraciones"

    for n in range(1, max_iter + 1):
        c = (a + b) / 2.0
        fc = f(c)

        err_abs = abs(b - a) / 2.0
        err_rel_pct = (abs((c - c_ant) / c) * 100.0) if (c_ant is not None and c != 0) else None

        filas.append((n, a, b, c, fa, fb, fc, err_abs, err_rel_pct))

        if fc == 0:
            motivo = "Se encontró la raíz exacta (f(c) = 0)"
            break

        if tol > 0:
            if criterio_error == "absoluto" and err_abs <= tol:
                motivo = f"Se alcanzó la tolerancia en Error Absoluto (|b - a|/2 <= {tol:g})"
                break
            elif criterio_error == "porcentual" and (err_rel_pct is not None and err_rel_pct <= tol):
                motivo = f"Se alcanzó la tolerancia en Error Relativo ({err_rel_pct:.4f}% <= {tol:g}%)"
                break

        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
        c_ant = c

    raiz = filas[-1][3] if filas else (a + b) / 2.0
    return filas, raiz, motivo
