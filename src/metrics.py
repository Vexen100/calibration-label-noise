"""Probability validation, clipping and logarithmic loss."""
import math
import numpy as np
from .nominal import require

EPS = 1e-6

def labels(y, minimum=1):
    y = np.asarray(y)
    require(y.ndim == 1 and y.dtype.kind in 'iub' and np.isin(y, (0, 1)).all(), 'LABEL_LITERAL_INVALID')
    require(len(y) > 0 and np.bincount(y.astype(int), minlength=2).min() >= minimum, 'LABEL_CLASS_SUPPORT')
    return y.astype(np.int8)


def clip(values):
    raw = np.asarray(values, dtype=np.float64)
    require(raw.ndim == 1 and bool(len(raw)) and np.isfinite(raw).all() and
            not ((raw < 0) | (raw > 1)).any(), 'PROBABILITY_INVALID')
    return np.clip(raw, EPS, 1-EPS), {
        'n': len(raw), 'low': int((raw < EPS).sum()), 'high': int((raw > 1-EPS).sum())}


def nll_from_clipped(y, q):
    y = np.asarray(y)
    q = np.asarray(q)
    require(y.ndim == q.ndim == 1 and y.shape == q.shape and y.size > 0,
            'SCORE_LENGTH_INVALID')
    require(y.dtype.kind in 'biuf' and np.isin(y, (0, 1)).all(), 'LABEL_LITERAL_INVALID')
    require(q.dtype.kind in 'iuf' and np.isfinite(q).all() and
            ((q >= EPS) & (q <= 1-EPS)).all(), 'PROBABILITY_INVALID')
    # A score is defined even for a one-class test vector (unlike a fit contract).
    loss = float(-np.mean(y * np.log(q) + (1 - y) * np.log1p(-q)))
    require(math.isfinite(loss) and loss >= 0, 'NLL_INVALID')
    return loss


def positive_p(estimator, frame):
    require(np.array_equal(estimator.classes_, [0, 1]), 'ESTIMATOR_CLASS_ORDER')
    probabilities = np.asarray(estimator.predict_proba(frame), dtype=np.float64)
    require(probabilities.shape == (len(frame), 2) and np.isfinite(probabilities).all() and
            not ((probabilities < 0) | (probabilities > 1)).any() and
            np.allclose(probabilities.sum(axis=1), 1., atol=1e-12, rtol=0), 'PROBABILITY_MATRIX_INVALID')
    return probabilities[:, 1]
