def secante_modificado(f, x0, delta=0.01, max_iter=100, tol=0.0, criterio_error="absoluto"):
    """
    Método de la Secante Modificado.
    Estima la derivada usando una perturbación fraccionaria delta:
    x_{i+1} = x_i - [ delta * x_i * f(x_i) ] / [ f(x_i + delta * x_i) - f(x_i) ]
    (Si x_i == 0, usa perturbación directa delta para evitar división por cero).
    Retorna (filas, raiz, motivo), cada fila:
    (i, x_i, f(x_i), f(x_i + dx), x_{i+1}, f(x_{i+1}), err_abs, err_rel_pct)
    """
    if delta == 0:
        raise ValueError("El factor de perturbación δ (delta) debe ser distinto de cero.")

    filas = []
    x_curr = float(x0)
    motivo = "Máx. iteraciones"

    for i in range(1, max_iter + 1):
        fx = f(x_curr)
        dx = delta * x_curr if x_curr != 0 else delta
        fx_pert = f(x_curr + dx)
        denominador = fx_pert - fx

        if abs(denominador) < 1e-15:
            motivo = f"División por cero (it. {i})"
            break

        x_next = x_curr - (dx * fx) / denominador
        f_next = f(x_next)
        err_abs = abs(x_next - x_curr)
        err_rel_pct = (err_abs / abs(x_next) * 100.0) if x_next != 0 else None

        filas.append((i, x_curr, fx, fx_pert, x_next, f_next, err_abs, err_rel_pct))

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
