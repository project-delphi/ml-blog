"""Find the most probable coefficients by climbing the log posterior directly."""

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def posterior_mode(fit, l1):
    """Intercept and coefficients at the peak, from a start that knows nothing.

    `fit` supplies the standardised data and the penalty, read here only as a prior.
    Each coefficient is split into its positive and negative part, which makes the
    Laplace prior smooth. For a numeric target the noise variance is integrated out.
    """
    n, p = fit.Z.shape

    def cost(v):
        up, down = v[:p], v[p:-1]
        b = up - down
        eta = v[-1] + fit.Z @ b
        size, slope = ((up + down).sum(), 1.0) if l1 else (b @ b / 2, b)
        if fit.binary:
            value = np.logaddexp(0, eta).sum() - fit.z @ eta + fit.lam * size
            miss, lift = expit(eta) - fit.z, 1.0
        else:
            power = (n - 1) / 2 + (p if l1 else p / 2)
            inner = ((fit.z - eta) ** 2).sum() / 2 + fit.lam * size
            value, miss, lift = power * np.log(inner), eta - fit.z, power / inner
        g, pull = fit.Z.T @ miss, fit.lam * slope
        grad = np.concatenate([g + pull, -g + (pull if l1 else -pull), [miss.sum()]])
        return value, lift * grad

    best = minimize(
        cost, np.full(2 * p + 1, 0.01), jac=True, method="L-BFGS-B",
        bounds=[(0, None)] * (2 * p) + [(None, None)],
        options=dict(maxiter=50_000, maxfun=100_000, ftol=1e-15, gtol=1e-9, maxcor=50),
    ).x  # fmt: skip
    return best[-1], best[:p] - best[p:-1]
