"""Kernel Stein discrepancy: how far one cluster sits from a model of the other.

A Stein discrepancy needs the model only through its score, the gradient of its
log density, so the model's normalising constant never has to be computed. The
kernel is the inverse multiquadric ``(c^2 + |x - y|^2)^beta`` (Gorham & Mackey
2017), with ``c = 1`` and ``beta = -1/2`` on standardised features.
"""

import numpy as np


def _sq_dists(X, Y) -> np.ndarray:
    sq = (X**2).sum(1)[:, None] + (Y**2).sum(1)[None, :] - 2 * X @ Y.T
    return np.maximum(sq, 0.0)


def stein_kernel(X, S, Y=None, T=None, c: float = 1.0, beta: float = -0.5):
    """The Stein kernel ``k_p(x_i, y_j)`` for rows ``X`` and ``Y`` with model scores
    ``S`` and ``T`` (``Y`` and ``T`` default to ``X`` and ``S``).

    Its mean over a sample from the model is zero; its mean over any other
    sample is the squared kernel Stein discrepancy. Built from matrix products,
    so it costs O(n m d) time and O(n m) memory.
    """
    X, S = np.asarray(X, float), np.asarray(S, float)
    Y = X if Y is None else np.asarray(Y, float)
    T = S if T is None else np.asarray(T, float)
    r2 = _sq_dists(X, Y)
    base = c**2 + r2
    k = base**beta
    k1 = k / base  # base ** (beta - 1), without a second power
    g = 2 * beta * k1  # grad_x k = g (x - y); grad_y k = -g (x - y)
    s_dot_r = (S * X).sum(1)[:, None] - S @ Y.T  # s(x_i) . (x_i - y_j)
    r_dot_t = X @ T.T - (T * Y).sum(1)[None, :]  # (x_i - y_j) . t(y_j)
    d = X.shape[1]
    return (
        (S @ T.T) * k
        - g * s_dot_r
        + g * r_dot_t
        - 2 * beta * d * k1
        - 4 * beta * (beta - 1) * (k1 / base) * r2
    )


BLOCK = 1000  # rows per block, so a 10,000-row sample needs 10,000 x 1,000 at a time


def ksd(X, S, c: float = 1.0, beta: float = -0.5) -> float:
    """Squared kernel Stein discrepancy of sample ``X`` (V-statistic; never negative).

    Summed in blocks of rows, so memory grows with ``n``, not ``n^2``.
    """
    X, S = np.asarray(X, float), np.asarray(S, float)
    total = sum(
        stein_kernel(X[i : i + BLOCK], S[i : i + BLOCK], X, S, c=c, beta=beta).sum()
        for i in range(0, len(X), BLOCK)
    )
    return float(total / len(X) ** 2)


def scott_bandwidth(n: int, d: int) -> float:
    """Scott's rule for a kernel density estimate on standardised features."""
    return n ** (-1 / (d + 4))


def kde_score(points, data, h: float) -> np.ndarray:
    """Score of a Gaussian kernel density estimate of ``data``, at ``points``.

    The gradient of the log density is a weighted pull towards the data rows,
    with each row's weight its share of the density at the point.
    """
    points, data = np.asarray(points, float), np.asarray(data, float)
    out = np.empty_like(points)
    for i in range(0, len(points), BLOCK):
        logw = -_sq_dists(points[i : i + BLOCK], data) / (2 * h**2)
        w = np.exp(logw - logw.max(1, keepdims=True))
        w /= w.sum(1, keepdims=True)
        out[i : i + BLOCK] = (w @ data - points[i : i + BLOCK]) / h**2
    return out


def gaussian_score(points, data) -> np.ndarray:
    """Score of the normal distribution fitted to ``data`` (its mean and covariance).

    ``-(x - mu) Sigma^{-1}``: a straight-line pull towards the fitted mean.
    """
    points, data = np.asarray(points, float), np.asarray(data, float)
    mu, cov = data.mean(0), np.cov(data, rowvar=False)
    return -np.linalg.solve(cov, (points - mu).T).T


def model_score(points, data, model: str = "gaussian") -> np.ndarray:
    """Score at ``points`` of a model fitted to ``data``: ``"gaussian"`` or ``"kde"``."""
    if model == "gaussian":
        return gaussian_score(points, data)
    if model == "kde":
        data = np.asarray(data, float)
        return kde_score(points, data, scott_bandwidth(len(data), data.shape[1]))
    raise ValueError(f"unknown model {model!r}")


def ksd_to_model(A, B, model: str = "gaussian") -> float:
    """Squared KSD of cluster ``B`` from a model fitted to cluster ``A``."""
    B = np.asarray(B, float)
    return ksd(B, model_score(B, A, model))


def stein_witness(at, X, data, model: str = "gaussian") -> np.ndarray:
    """Where sample ``X`` departs from a model fitted to ``data``, at points ``at``.

    ``mean_j k_p(x_j, y)``: the Stein kernel averaged over the sample. Its mean
    under the model is zero and its mean over ``X`` is the squared KSD, so ``X``'s
    rows lean towards where it is positive. Unlike the MMD witness of Part 11 its
    sign is not a difference in mass: read it where ``X`` has rows.
    """
    X, at = np.asarray(X, float), np.asarray(at, float)
    SX, Sat = model_score(X, data, model), model_score(at, data, model)
    total = sum(
        stein_kernel(X[i : i + BLOCK], SX[i : i + BLOCK], at, Sat).sum(0)
        for i in range(0, len(X), BLOCK)
    )
    return total / len(X)


def standardise(A, B):
    """Centre and scale both clusters by the pooled mean and SD (permutation-invariant)."""
    X = np.vstack([A, B])
    mu, sd = X.mean(0), X.std(0)
    return (np.asarray(A) - mu) / sd, (np.asarray(B) - mu) / sd


def ksd_test(A, B, model: str = "gaussian", resamples: int = 199, seed: int = 0):
    """Permutation test of the KSD of ``B`` from a model fitted to ``A``.

    Features are standardised on the pooled rows. Every permutation refits the
    model on its pseudo-``A``, so the null includes the error of fitting it. The
    test asks whether ``B`` fits ``A``'s model, which is not symmetric in the two
    clusters. Returns ``statistic`` and ``p``.
    """
    A, B = standardise(A, B)
    pooled, na = np.vstack([A, B]), len(A)
    observed = ksd_to_model(A, B, model)
    rng = np.random.default_rng(seed)
    null = np.empty(resamples)
    for r in range(resamples):
        order = rng.permutation(len(pooled))
        null[r] = ksd_to_model(pooled[order[:na]], pooled[order[na:]], model)
    p = (1 + np.sum(null >= observed)) / (1 + resamples)
    return {"statistic": float(observed), "p": float(p)}
