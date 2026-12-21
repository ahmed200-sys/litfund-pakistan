"""Analytic Hierarchy Process (AHP) for deriving LFRS factor weights from expert judgements.

Method (Saaty):
- Each expert compares every pair of factors on the 1-9 scale. a_ij = how many times more
  important factor i is than factor j (a_ji = 1 / a_ij).
- Weights = normalised row geometric means of the matrix.
- Consistency Ratio CR = CI / RI, with CI = (lambda_max - n) / (n - 1). CR < 0.10 is acceptable.
- Several experts are combined by the element-wise geometric mean of their matrices (AIJ).
"""
import numpy as np

# Saaty's random index, indexed by matrix size n.
RI = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}


def slider_to_ratio(v):
    """Map a slider value (-8..8) to a Saaty ratio.

    0 -> equal (1). Positive v: left factor is (v+1) times more important.
    Negative v: right factor is (-v+1) times more important (ratio = 1 / (-v+1)).
    """
    v = int(v)
    return float(v + 1) if v >= 0 else 1.0 / float(-v + 1)


def build_matrix(n, ratios):
    """ratios: dict {(i, j): a_ij} for i < j. Returns the full reciprocal n x n matrix."""
    A = np.ones((n, n))
    for (i, j), r in ratios.items():
        r = float(r)
        if r <= 0:
            raise ValueError("ratios must be positive")
        A[i, j] = r
        A[j, i] = 1.0 / r
    return A


def weights(A):
    """Normalised geometric-mean priority vector."""
    A = np.asarray(A, dtype=float)
    gm = np.prod(A, axis=1) ** (1.0 / A.shape[0])
    return gm / gm.sum()


def consistency(A, w=None):
    """Return (lambda_max, CI, CR). CR is 0 for n <= 2."""
    A = np.asarray(A, dtype=float)
    n = A.shape[0]
    if w is None:
        w = weights(A)
    lam = float(np.mean((A @ w) / w))
    if n <= 2:
        return lam, 0.0, 0.0
    ci = (lam - n) / (n - 1)
    ri = RI.get(n, 1.49)
    return lam, float(ci), float(ci / ri) if ri else 0.0


def aggregate(matrices):
    """Combine several experts' matrices by the element-wise geometric mean."""
    mats = [np.asarray(m, dtype=float) for m in matrices]
    if not mats:
        raise ValueError("no matrices to aggregate")
    return np.exp(np.mean([np.log(m) for m in mats], axis=0))


def all_pairs(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]
