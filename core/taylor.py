import os
import sys
import numpy as np

# Asegurar acceso a los módulos de SerieTaylor tanto en desarrollo como en PyInstaller
_BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_TAYLOR_DIR = os.path.join(_BASE_DIR, "SerieTaylor")
if os.path.isdir(_TAYLOR_DIR) and _TAYLOR_DIR not in sys.path:
    sys.path.append(_TAYLOR_DIR)

from taylor_engine import TaylorEngine


def calcular_serie_taylor(expr_f, x0, x_eval, max_order=5, tol=0.0):
    """
    Calcula la Serie de Taylor de f(x) centrada en x0 hasta orden max_order
    y evalúa la aproximación en x_eval.
    Retorna un diccionario con el resultado simbólico, evaluación y filas para tabla.
    """
    x0 = float(x0)
    x_eval = float(x_eval)
    max_order = int(max_order)

    span = max(abs(x_eval - x0) * 1.8, 2.5)
    x_min = min(x0, x_eval) - span * 0.6
    x_max = max(x0, x_eval) + span * 0.6

    engine = TaylorEngine()
    series_res = engine.compute_series(
        func_expr=expr_f,
        x0=x0,
        max_order=max_order,
        x_min=x_min,
        x_max=x_max,
    )

    tol_val = tol if (tol is not None and tol > 0) else None
    eval_data = series_res.evaluate_point_iterations(x_eval, tolerance=tol_val)

    f_val = eval_data["f_val"]
    iters_map = {it["order"]: it for it in eval_data["iterations"]}

    filas = []
    for step in series_res.steps:
        k = step.order
        deriv_x0 = step.derivative_at_x0_val
        try:
            coeff_val = float(step.coeff_sym.evalf())
        except Exception:
            coeff_val = float(deriv_x0) / float(step.factorial_k)

        if k == 0:
            try:
                p_val = float(step.eval_func(x_eval))
            except Exception:
                p_val = float("nan")
            delta = abs(p_val) if np.isfinite(p_val) else float("nan")
            err_abs = abs(f_val - p_val) if (np.isfinite(f_val) and np.isfinite(p_val)) else float("nan")
        else:
            it = iters_map[k]
            p_val = it["p_val"]
            delta = it["abs_diff"]
            err_abs = it["err_abs"]

        err_rel_pct = (err_abs / abs(f_val) * 100.0) if (np.isfinite(err_abs) and np.isfinite(f_val) and f_val != 0) else None
        filas.append((k, deriv_x0, coeff_val, p_val, delta, err_abs, err_rel_pct))

        if tol_val is not None and k > 0 and iters_map[k]["meets_tolerance"]:
            break

    best_order = eval_data.get("best_order")
    if tol_val is not None and best_order is not None:
        motivo = f"Tol. alcanzada (orden {best_order})"
    else:
        motivo = f"Orden máx. (n = {max_order})"

    return {
        "series_result": series_res,
        "eval_data": eval_data,
        "filas": filas,
        "f_val": f_val,
        "p_final": filas[-1][3],
        "orden_final": filas[-1][0],
        "err_final": filas[-1][5],
        "motivo": motivo,
        "x_min": x_min,
        "x_max": x_max,
    }
