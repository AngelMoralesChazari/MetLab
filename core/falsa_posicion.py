def falsa_posicion(f, xl, xu, max_iter=100, tol=0.0, criterio_error="absoluto"):
    """
    Método de Regula Falsi / Falsa Posición (Método Cerrado).
    Interpolación lineal manteniendo el corchete con cambio de signo.
    """
    fl, fu = f(xl), f(xu)
    if fl * fu > 0:
        raise ValueError(
            f"f(xl) y f(xu) tienen el mismo signo:\n"
            f"f({xl}) = {fl:.6g}\n"
            f"f({xu}) = {fu:.6g}\n"
            "El método de Falsa Posición requiere cambio de signo (f(xl) * f(xu) <= 0)."
        )

    filas = []
    xr_ant = None
    motivo = "Máx. iteraciones"

    for i in range(1, max_iter + 1):
        denominador = fl - fu
        if denominador == 0:
            motivo = f"División por cero (it. {i})"
            break

        xr = xu - (fu * (xl - xu)) / denominador
        fxr = f(xr)

        err_abs = abs(xr - xr_ant) if xr_ant is not None else abs(xu - xl)
        err_rel_pct = (abs((xr - xr_ant) / xr) * 100.0) if (xr_ant is not None and xr != 0) else None

        filas.append((i, xl, xu, xr, fl, fu, fxr, err_abs, err_rel_pct))

        if fxr == 0:
            motivo = "Raíz exacta (f(xᵣ) = 0)"
            break

        if tol > 0:
            if criterio_error == "absoluto" and err_abs <= tol:
                motivo = f"Tol. alcanzada (≤ {tol:g})"
                break
            elif criterio_error == "porcentual" and (err_rel_pct is not None and err_rel_pct <= tol):
                motivo = f"Tol. % alcanzada (≤ {tol:g}%)"
                break

        if fl * fxr < 0:
            xu, fu = xr, fxr
        else:
            xl, fl = xr, fxr
        xr_ant = xr

    raiz = filas[-1][3] if filas else xr
    return filas, raiz, motivo
