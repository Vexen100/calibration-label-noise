"""Archived engine helper and fit diagnostics, with imports adapted to this layout.
Not an executable reconstruction of the experiment; caller supplies prepared arrays.
"""
import warnings
import numpy as np
from . import modeling as upstream
from .nominal import require
from .metrics import labels, clip, positive_p

def checked_call(action, log, stage):
    error = None
    with warnings.catch_warnings(record=True) as bag:
        warnings.simplefilter('always')
        try:
            result = action()
        except Exception as exc:
            error = exc
    log(event='operation', stage=stage, warnings=[{'category': w.category.__name__, 'message': str(w.message)}
                                                  for w in bag], exception=type(error).__name__ if error else None)
    require(not bag, stage + '_WARNING')
    if error is not None:
        raise error
    return result


def lr_audit(model, unseen, log, stage):
    iterations = np.asarray(model.n_iter_)
    coef = np.asarray(model.coef_)
    intercept = np.asarray(model.intercept_)
    log(event='fit_diagnostics', stage=stage, n_iter=iterations.tolist(),
        iteration_limit=model.max_iter, finite_coef=bool(np.isfinite(coef).all()),
        finite_intercept=bool(np.isfinite(intercept).all()))
    require(iterations.size == 1 and 0 <= iterations[0] < model.max_iter, stage + '_ITERATION_LIMIT')
    require(coef.ndim == 2 and coef.shape[0] == 1 and intercept.shape == (1,) and
            np.isfinite(coef).all() and np.isfinite(intercept).all(), stage + '_COEFFICIENT_INVALID')
    require(np.all(coef[:, unseen] == 0.), stage + '_UNSEEN_NONZERO_COEFFICIENT')
    return float(coef[0, 0]), float(intercept[0])


def platt(zcal, y, ztest, log, stage):
    model = upstream.model_for('LR', None)
    y = labels(y)
    require(len(zcal) == len(y), 'CAL_LENGTH_INVALID')
    checked_call(lambda: model.fit(zcal, y), log, stage + '_FIT')
    coef, intercept = lr_audit(model, [], log, stage)
    p = checked_call(lambda: positive_p(model, ztest), log, stage + '_PREDICT')
    q, counts = clip(p)
    log(event='platt_result', stage=stage, q_preclip=counts, coef=coef, intercept=intercept)
    return q
