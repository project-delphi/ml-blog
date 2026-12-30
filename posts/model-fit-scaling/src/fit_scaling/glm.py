"""Linear and logistic models that work on both sides of p = n.

All the models here have an intercept that is never penalised, and a ridge penalty
``lam / 2 * |w|^2`` on the other coefficients, added to the *sum* of the losses. The same
penalty is a normal prior with precision ``lam``, which is how the Bayesian fits use it.

When there are more columns than rows, a ridge solution is a weighted sum of the rows, so
``RowSpace`` first turns the p columns into at most n. The fit is the same one, only cheaper.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.linalg import cho_factor, cho_solve, eigh, solve_triangular
from scipy.linalg.blas import dsyrk
from scipy.optimize import minimize
from scipy.special import expit, log_softmax, softmax

TINY = 1e-4  # the penalty of an "unpenalised" logistic fit: it only matters when the
# classes separate, where the maximum likelihood estimate does not exist
RIDGE_GRID = 10.0 ** np.arange(2, -4.01, -0.5)  # penalties per row, strongest first


class RowSpace:
    """Rotate centred columns into the space spanned by the training rows."""

    def __init__(self, x: np.ndarray):
        x = np.asarray(x, dtype=float)
        self.mean = x.mean(axis=0)
        x = x - self.mean
        n, p = x.shape
        self.map: np.ndarray | None = None
        if p <= n:
            self.train = x
            return
        values, vectors = eigh(x @ x.T)
        keep = values > values[-1] * 1e-10
        size = np.sqrt(values[keep])
        self.map = x.T @ (vectors[:, keep] / size)  # p x m, orthonormal columns
        self.train = vectors[:, keep] * size

    def rotate(self, x: np.ndarray) -> np.ndarray:
        """The same rotation for new rows."""
        x = np.asarray(x, dtype=float) - self.mean
        return x if self.map is None else x @ self.map

    def left_over(self, x: np.ndarray) -> np.ndarray:
        """Squared length of the part of each new row that no training row can explain."""
        x = np.asarray(x, dtype=float) - self.mean
        if self.map is None:
            return np.zeros(len(x))
        gap = (x**2).sum(axis=1) - ((x @ self.map) ** 2).sum(axis=1)
        return np.maximum(gap, 0)


def _gram(z: np.ndarray, w: np.ndarray) -> np.ndarray:
    """The full matrix z' diag(w) z."""
    half = dsyrk(1.0, z * np.sqrt(w)[:, None], trans=1, lower=1)
    return half + np.tril(half, -1).T


# ---- squared error --------------------------------------------------------------------


@dataclass
class LinearFit:
    """A ridge (or least-squares) fit, with everything the criteria need."""

    space: RowSpace
    weights: np.ndarray
    intercept: float
    lam: float
    rss: float
    d: float  # effective degrees of freedom of the mean, intercept included
    hat: np.ndarray  # diagonal of the smoother matrix
    fitted: np.ndarray = field(repr=False)  # on the training rows
    values: np.ndarray = field(repr=False)  # eigenvalues of X'X
    vectors: np.ndarray = field(repr=False)
    y: np.ndarray = field(repr=False)

    @property
    def left_out(self) -> float:
        """Exact leave-one-out squared error per row."""
        error = (self.y - self.fitted) / np.maximum(1 - self.hat, 1e-10)
        return float(np.mean(error**2))

    def predict(self, x: np.ndarray) -> np.ndarray:
        """Predicted values for new rows."""
        return self.intercept + self.space.rotate(x) @ self.weights

    def new_row_parameters(self, x: np.ndarray) -> float:
        """Effective parameters *in use at new rows*: n times the mean squared weight norm.

        Curth, Jeffares and van der Schaar (2023). For least squares on the training rows
        this is the usual trace; on new rows it peaks at p = n and falls again beyond.
        """
        r = self.space.rotate(x) @ self.vectors
        n = len(self.y)
        shrunk = self.values / (self.values + self.lam) ** 2
        return float(n * np.mean(1 / n + (r**2 * shrunk).sum(axis=1)))


def linear_path(
    x: np.ndarray, y: np.ndarray, lams: np.ndarray, space: RowSpace | None = None
) -> list[LinearFit]:
    """Ridge fits for every penalty in lams; 0 gives least squares of smallest norm.

    ``space`` is the row space of x, for callers that already have it.
    """
    space, y = space or RowSpace(x), np.asarray(y, dtype=float)
    r, n = space.train, len(y)
    centred = y - y.mean()
    values, vectors = eigh(r.T @ r)
    keep = values > values[-1] * 1e-10 if len(values) else values > 0
    values, vectors = values[keep], vectors[:, keep]
    u = r @ vectors / np.sqrt(values)  # n x m, orthonormal
    along = u.T @ centred
    fits = []
    for lam in lams:
        shrink = values / (values + lam)
        fitted = u @ (shrink * along)
        rss = float(((centred - fitted) ** 2).sum())
        weights = vectors @ (np.sqrt(values) / (values + lam) * along)
        hat = 1 / n + (u**2 @ shrink)
        fits.append(
            LinearFit(
                space=space,
                weights=weights,
                intercept=float(y.mean()),
                lam=float(lam),
                rss=rss,
                d=float(1 + shrink.sum()),
                hat=hat,
                fitted=y.mean() + fitted,
                values=values,
                vectors=vectors,
                y=y,
            )
        )
    return fits


def least_squares(
    x: np.ndarray, y: np.ndarray, space: RowSpace | None = None
) -> LinearFit:
    """Least squares; when many coefficients fit perfectly, the ones of smallest norm."""
    return linear_path(x, y, np.array([0.0]), space)[0]


def ridge(x: np.ndarray, y: np.ndarray, space: RowSpace | None = None) -> LinearFit:
    """Ridge with the penalty that has the best exact leave-one-out squared error."""
    return min(
        linear_path(x, y, RIDGE_GRID * len(y), space), key=lambda fit: fit.left_out
    )


@dataclass
class BayesLinearFit:
    """Bayesian linear regression with a normal prior whose width the data choose."""

    fit: LinearFit
    s2: float  # scale of the noise variance
    draws: np.ndarray = field(repr=False)  # S x n log-likelihoods

    def predict(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Mean and spread of the posterior predictive distribution of new outcomes."""
        fit, n = self.fit, len(self.fit.y)
        r = fit.space.rotate(x) @ fit.vectors
        spread = 1 + 1 / n + (r**2 / (fit.values + fit.lam)).sum(axis=1)
        # The directions no training row touches keep their prior variance.
        rotated = fit.space.rotate(x)
        inside = (rotated**2).sum(axis=1) - (r**2).sum(axis=1)
        spread += (np.maximum(inside, 0) + fit.space.left_over(x)) / fit.lam
        return fit.predict(x), np.sqrt(self.s2 * spread)


def bayes_linear(
    x: np.ndarray,
    y: np.ndarray,
    rng: np.random.Generator,
    draws: int = 1000,
    space: RowSpace | None = None,
) -> BayesLinearFit:
    """Conjugate posterior; the prior width maximises the marginal likelihood."""
    n = len(y)
    grid = n * 10.0 ** np.arange(1.5, -4.51, -0.25)
    fits = linear_path(x, y, grid, space)
    centred = np.asarray(y, dtype=float) - np.mean(y)

    def evidence(fit: LinearFit) -> float:
        quadratic = centred @ (centred - (fit.fitted - fit.intercept))
        logdet = np.log1p(fit.values / fit.lam).sum()
        return float(-0.5 * logdet - 0.5 * (n - 1) * np.log(quadratic))

    best = max(fits, key=evidence)
    s2 = float(centred @ (centred - (best.fitted - best.intercept)) / (n - 1))
    noise = s2 * (n - 1) / rng.chisquare(n - 1, draws)
    r = best.space.train @ best.vectors
    half = r / np.sqrt(best.values + best.lam)
    wiggle = rng.standard_normal((draws, half.shape[1])) @ half.T
    wiggle += rng.standard_normal((draws, 1)) / np.sqrt(n)  # the intercept
    centre = best.fitted + np.sqrt(noise)[:, None] * wiggle
    loglik = -0.5 * np.log(2 * np.pi * noise)[:, None]
    loglik = loglik - 0.5 * (y - centre) ** 2 / noise[:, None]
    return BayesLinearFit(best, s2, loglik)


# ---- two classes ------------------------------------------------------------------------


@dataclass
class LogisticFit:
    """A two-class ridge logistic fit found by Newton's method."""

    space: RowSpace
    beta: np.ndarray  # intercept first
    lam: float
    loss: float  # summed -log likelihood
    d: float
    left_out: float  # approximate leave-one-out log loss per row
    factor: tuple = field(repr=False)  # Cholesky factor of the Hessian
    steps: int = 0

    def scores(self, x: np.ndarray) -> np.ndarray:
        """Log-odds of class 1 for new rows."""
        return self.beta[0] + self.space.rotate(x) @ self.beta[1:]

    def predict(self, x: np.ndarray) -> np.ndarray:
        """Probability of class 1 for new rows."""
        return expit(self.scores(x))


def _newton(
    z: np.ndarray, y: np.ndarray, lam: float, start: np.ndarray, limit: int = 200
) -> tuple[np.ndarray, tuple, np.ndarray, int]:
    """Minimise the penalised loss; returns the solution, its Hessian factor and steps."""
    penalty = np.full(z.shape[1], lam)
    penalty[0] = 1e-9
    beta = start.copy()

    def value(eta: np.ndarray, b: np.ndarray) -> float:
        return float(np.logaddexp(0, eta).sum() - y @ eta + 0.5 * (penalty * b) @ b)

    eta = z @ beta
    now = value(eta, beta)
    for step_number in range(1, limit + 1):
        mu = expit(eta)
        gradient = z.T @ (mu - y) + penalty * beta
        hessian = _gram(z, np.maximum(mu * (1 - mu), 1e-14))
        hessian[np.diag_indices_from(hessian)] += penalty
        factor = cho_factor(hessian, lower=True)
        step = cho_solve(factor, gradient)
        size, slope = 1.0, gradient @ step
        moved = z @ step
        while True:
            new_beta, new_eta = beta - size * step, eta - size * moved
            new = value(new_eta, new_beta)
            if new <= now - 1e-4 * size * slope + 1e-12 * abs(now) or size < 1e-6:
                break
            size /= 2
        beta, eta, gain, now = new_beta, new_eta, now - new, new
        if gain < 1e-9 * (1 + abs(now)):
            break
    return beta, factor, eta, step_number


def logistic_path(
    x: np.ndarray, y: np.ndarray, lams: np.ndarray, space: RowSpace | None = None
) -> list[LogisticFit]:
    """Two-class ridge logistic fits for a list of penalties, strongest first."""
    space, y = space or RowSpace(x), np.asarray(y, dtype=float)
    z = np.column_stack([np.ones(len(y)), space.train])
    beta = np.zeros(z.shape[1])
    beta[0] = np.log(y.mean() / (1 - y.mean()))
    fits = []
    for lam in lams:
        beta, factor, eta, steps = _newton(z, y, float(lam), beta)
        mu = expit(eta)
        half = solve_triangular(factor[0], z.T, lower=True)
        leverage = (half**2).sum(axis=0)
        curve = mu * (1 - mu)
        # One Newton step from the full fit towards the fit without row i (Rad and Maleki
        # 2020): accurate, and the price of one matrix solve instead of n refits.
        nudged = eta + leverage / np.maximum(1 - curve * leverage, 1e-10) * (mu - y)
        fits.append(
            LogisticFit(
                space=space,
                beta=beta.copy(),
                lam=float(lam),
                loss=float(np.logaddexp(0, eta).sum() - y @ eta),
                d=float((curve * leverage).sum()),
                left_out=float(np.mean(np.logaddexp(0, nudged) - y * nudged)),
                factor=factor,
                steps=steps,
            )
        )
    return fits


def logistic(
    x: np.ndarray, y: np.ndarray, space: RowSpace | None = None
) -> LogisticFit:
    """Maximum likelihood, kept finite by a penalty of 1e-4 when the classes separate."""
    return logistic_path(x, y, np.array([TINY]), space)[0]


def logistic_ridge(
    x: np.ndarray, y: np.ndarray, space: RowSpace | None = None
) -> LogisticFit:
    """Ridge logistic with the best approximate leave-one-out log loss."""
    fits = logistic_path(x, y, RIDGE_GRID * len(y), space)
    return min(fits, key=lambda fit: fit.left_out)


@dataclass
class BayesLogisticFit:
    """Bayesian logistic regression: a normal approximation at the posterior's peak."""

    fit: LogisticFit
    sample: np.ndarray = field(repr=False)  # S draws of the coefficients
    draws: np.ndarray = field(repr=False)  # S x n log-likelihoods
    noise: np.ndarray = field(repr=False)  # S standard normals for unseen directions

    def predict(self, x: np.ndarray, chunk: int = 2000) -> np.ndarray:
        """Posterior mean of the probability of class 1."""
        out = []
        for start in range(0, len(x), chunk):
            part = x[start : start + chunk]
            scores = (
                self.sample[:, :1] + self.sample[:, 1:] @ self.fit.space.rotate(part).T
            )
            unseen = np.sqrt(self.fit.space.left_over(part) / self.fit.lam)
            out.append(expit(scores + self.noise[:, None] * unseen).mean(axis=0))
        return np.concatenate(out)


def bayes_logistic(
    x: np.ndarray,
    y: np.ndarray,
    rng: np.random.Generator,
    draws: int = 1000,
    space: RowSpace | None = None,
) -> BayesLogisticFit:
    """Laplace posterior; the prior width maximises the approximate evidence."""
    fits = logistic_path(x, y, RIDGE_GRID * len(y), space)

    def evidence(fit: LogisticFit) -> float:
        m = len(fit.beta) - 1
        logdet = 2 * np.log(np.diag(fit.factor[0])).sum()
        penalty = 0.5 * fit.lam * fit.beta[1:] @ fit.beta[1:]
        return float(-fit.loss - penalty + 0.5 * m * np.log(fit.lam) - 0.5 * logdet)

    best = max(fits, key=evidence)
    normal = rng.standard_normal((len(best.beta), draws))
    lower = np.tril(best.factor[0])
    sample = (
        best.beta[:, None] + solve_triangular(lower, normal, lower=True, trans=1)
    ).T
    eta = sample[:, :1] + sample[:, 1:] @ best.space.train.T
    loglik = np.asarray(y) * eta - np.logaddexp(0, eta)
    return BayesLogisticFit(best, sample, loglik, rng.standard_normal(draws))


# ---- many classes ------------------------------------------------------------------------


@dataclass
class SoftmaxFit:
    """A ridge logistic fit with K classes, one weight vector per class."""

    space: RowSpace
    weights: np.ndarray  # (m + 1) x K, intercepts first
    lam: float
    loss: float

    def scores(self, x: np.ndarray) -> np.ndarray:
        """One score per class for new rows."""
        return self.weights[0] + self.space.rotate(x) @ self.weights[1:]

    def predict(self, x: np.ndarray) -> np.ndarray:
        """Class probabilities for new rows."""
        return softmax(self.scores(x), axis=1)


def softmax_path(
    x: np.ndarray,
    y: np.ndarray,
    classes: int,
    lams: np.ndarray,
    space: RowSpace | None = None,
    tolerance: float = 1e-10,
) -> list[SoftmaxFit]:
    """K-class ridge logistic fits for a list of penalties, strongest first."""
    space = space or RowSpace(x)
    r, n = space.train, len(y)
    hot = np.eye(classes)[np.asarray(y, dtype=int)]
    rows, y = np.arange(n), np.asarray(y, dtype=int)
    m = r.shape[1]
    share = np.clip(hot.mean(axis=0), 1e-6, 1)
    start = np.zeros((m + 1, classes))
    start[0] = np.log(share) - np.log(share).mean()
    fits = []
    for lam in lams:

        def objective(flat: np.ndarray, lam: float = lam) -> tuple[float, np.ndarray]:
            w = flat.reshape(m + 1, classes)
            logp = log_softmax(w[0] + r @ w[1:], axis=1)
            gap = np.exp(logp) - hot
            gradient = np.empty_like(w)
            gradient[0] = gap.sum(axis=0) + 1e-6 * w[0]
            gradient[1:] = r.T @ gap + lam * w[1:]
            value = -logp[rows, y].sum() + 0.5 * lam * (w[1:] ** 2).sum()
            value += 0.5e-6 * (w[0] ** 2).sum()
            return value / n, gradient.ravel() / n

        found = minimize(
            objective,
            start.ravel(),
            jac=True,
            method="L-BFGS-B",
            options={
                "maxiter": 5000,
                "maxfun": 10000,
                "maxcor": 20,
                "ftol": tolerance,
                "gtol": np.sqrt(tolerance) / 10,
            },
        )
        start = found.x.reshape(m + 1, classes)
        logp = log_softmax(start[0] + r @ start[1:], axis=1)
        loss = float(-logp[rows, y].sum())
        fits.append(SoftmaxFit(space, start.copy(), float(lam), loss))
    return fits


def softmax_mle(
    x: np.ndarray, y: np.ndarray, classes: int, space: RowSpace | None = None
) -> SoftmaxFit:
    """Maximum likelihood, kept finite by a penalty of 1e-4 when the classes separate."""
    return softmax_path(x, y, classes, np.array([TINY]), space, tolerance=1e-14)[0]


def softmax_ridge(
    x: np.ndarray,
    y: np.ndarray,
    classes: int,
    folds: list[tuple[np.ndarray, np.ndarray]],
    space: RowSpace | None = None,
) -> SoftmaxFit:
    """Ridge with the best log loss over ``folds`` of the training rows."""
    y = np.asarray(y, dtype=int)
    total = np.zeros(len(RIDGE_GRID))
    for inside, outside in folds:
        path = softmax_path(x[inside], y[inside], classes, RIDGE_GRID * len(inside))
        for j, fit in enumerate(path):
            logp = log_softmax(fit.scores(x[outside]), axis=1)
            total[j] -= logp[np.arange(len(outside)), y[outside]].sum()
    best = int(total.argmin())
    # Walk down to the chosen penalty, so that every fit starts next to its solution.
    return softmax_path(x, y, classes, RIDGE_GRID[: best + 1] * len(y), space)[-1]


class _Curvature:
    """The second derivatives of a softmax loss plus its penalty, applied without storing.

    Blocks of directions have the shape (block, m + 1, K). Adding one number to all K
    weights of a feature changes no probability, so every block is kept free of that shift.
    """

    def __init__(self, fit: SoftmaxFit):
        self.r = fit.space.train
        self.f = softmax(fit.weights[0] + self.r @ fit.weights[1:], axis=1)
        self.penalty = np.full((len(fit.weights), 1), fit.lam)
        self.penalty[0] = 1e-6
        spread = (self.f * (1 - self.f)).mean(axis=1)
        size = np.append(spread.sum(), spread @ self.r**2)
        self.scale = 1 / (size[:, None] + self.penalty)

    def loss(self, v: np.ndarray) -> np.ndarray:
        """The curvature of the loss alone, times v."""
        eta = v[:, :1] + np.einsum("nm,bmk->bnk", self.r, v[:, 1:], optimize=True)
        return self.back(self.f * (eta - (self.f * eta).sum(axis=2, keepdims=True)))

    def back(self, change: np.ndarray) -> np.ndarray:
        """From one number per row and class to one per weight."""
        out = np.empty((len(change), len(self.penalty), change.shape[2]))
        out[:, 0] = change.sum(axis=1)
        out[:, 1:] = np.einsum("nm,bnk->bmk", self.r, change, optimize=True)
        return out

    def solve(self, target: np.ndarray, tolerance: float = 1e-4) -> np.ndarray:
        """Conjugate gradients for (curvature + penalty) x = target."""
        x, residual = np.zeros_like(target), target.copy()
        direction = self.scale * residual
        dot = (residual * direction).sum(axis=(1, 2))
        goal = tolerance**2 * dot
        for _ in range(1000):
            applied = self.loss(direction) + self.penalty * direction
            step = dot / np.maximum((direction * applied).sum(axis=(1, 2)), 1e-300)
            x += step[:, None, None] * direction
            residual -= step[:, None, None] * applied
            better = self.scale * residual
            new = (residual * better).sum(axis=(1, 2))
            if (new <= goal).all():
                break
            direction = better + (new / dot)[:, None, None] * direction
            dot = new
        return x


def _centred(v: np.ndarray) -> np.ndarray:
    """Remove the shift that is common to all the classes."""
    return v - v.mean(axis=2, keepdims=True)


def softmax_d(fit: SoftmaxFit, rng: np.random.Generator, probes: int = 64) -> float:
    """Effective degrees of freedom: the trace of (curvature + penalty)^-1 curvature.

    Hutchinson's estimate with random sign vectors, good to about one percent.
    """
    curvature = _Curvature(fit)
    signs = _centred(rng.choice([-1.0, 1.0], (probes, *fit.weights.shape)))
    along = curvature.solve(curvature.loss(signs))
    return float((signs * along).sum(axis=(1, 2)).mean())
