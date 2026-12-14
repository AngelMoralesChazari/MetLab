import numpy as np


def punto_fijo_sistema(gs, x0_vec, max_iter=100, tol=0.0, criterio_error="absoluto", gauss_seidel=True):
    """
    Iteración de punto fijo para sistemas de ecuaciones no lineales.
    gs: lista de funciones [g1(x, y, ...), g2(x, y, ...), ...]
    x0_vec: lista de valores iniciales [x0, y0, ...]
    gauss_seidel: si True, usa los valores recién actualizados dentro de la misma iteración.
    Retorna (filas, sol_vec, motivo)
    Cada fila: (i, vec_actual, vec_siguiente, err_abs_max, err_rel_max_pct)
    """
    n = len(gs)
    curr = [float(v) for v in x0_vec]
    filas = []
    motivo = "Máx. iteraciones"

    for i in range(1, max_iter + 1):
        prev = list(curr)
        nxt = list(curr)

        for k in range(n):
            args = nxt if gauss_seidel else prev
            nxt[k] = gs[k](*args)

        diffs = [abs(nxt[k] - prev[k]) for k in range(n)]
        err_abs = max(diffs)

        rels = [
            (diffs[k] / abs(nxt[k]) * 100.0)
            for k in range(n) if nxt[k] != 0
        ]
        err_rel_pct = max(rels) if len(rels) == n else None

        filas.append((i, prev, nxt, err_abs, err_rel_pct))
        curr = nxt

        if any(abs(v) > 1e12 for v in curr):
            motivo = "Divergencia (|X| > 10¹²)"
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

    sol = filas[-1][2] if filas else curr
    return filas, sol, motivo


def newton_raphson_sistema(fs, x0_vec, max_iter=100, tol=0.0, criterio_error="absoluto", h=1e-6):
    """
    Newton-Raphson multivariable para sistemas de ecuaciones no lineales F(X) = 0.
    Calcula la matriz Jacobiana J(X) mediante diferencias finitas centradas y resuelve
    J(X_i) * ΔX = -F(X_i).
    Retorna (filas, sol_vec, motivo)
    Cada fila: (i, vec_actual, f_vals, det_j, vec_siguiente, err_abs_max, err_rel_max_pct)
    """
    n = len(fs)
    curr = np.array([float(v) for v in x0_vec], dtype=float)
    filas = []
    motivo = "Máx. iteraciones"

    for i in range(1, max_iter + 1):
        f_vals = np.array([f(*curr) for f in fs], dtype=float)

        # Construir Jacobiano n x n
        J = np.zeros((n, n), dtype=float)
        for col in range(n):
            x_plus = curr.copy()
            x_minus = curr.copy()
            x_plus[col] += h
            x_minus[col] -= h
            for row in range(n):
                J[row, col] = (fs[row](*x_plus) - fs[row](*x_minus)) / (2.0 * h)

        det_j = float(np.linalg.det(J))
        if abs(det_j) < 1e-14:
            motivo = f"Jacobiano singular (it. {i})"
            break

        delta = np.linalg.solve(J, -f_vals)
        nxt = curr + delta

        diffs = np.abs(nxt - curr)
        err_abs = float(np.max(diffs))

        if np.all(nxt != 0):
            err_rel_pct = float(np.max(diffs / np.abs(nxt)) * 100.0)
        else:
            err_rel_pct = None

        filas.append((i, curr.tolist(), f_vals.tolist(), det_j, nxt.tolist(), err_abs, err_rel_pct))
        curr = nxt

        f_next_norm = float(np.max(np.abs([f(*curr) for f in fs])))
        if f_next_norm == 0:
            motivo = "Solución exacta (F(X) = 0)"
            break

        if tol > 0:
            if criterio_error == "porcentual" and (err_rel_pct is not None and err_rel_pct <= tol):
                motivo = f"Tol. % alcanzada (≤ {tol:g}%)"
                break
            elif criterio_error == "absoluto" and err_abs <= tol:
                motivo = f"Tol. alcanzada (≤ {tol:g})"
                break

    sol = filas[-1][4] if filas else curr.tolist()
    return filas, sol, motivo
