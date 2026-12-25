"""The Bayesian side of the linear models: same likelihood, penalty read as a prior.

With `lam` given, the prior is the one whose posterior mode is the penalised fit:

- lasso:     b_j ~ Laplace(rate lam / sigma^2)
- ridge:     b_j ~ Normal(0, sigma^2 / lam)
- logistic:  b_j ~ Laplace(rate lam), or b_j ~ Normal(0, 1 / lam)

Putting sigma^2 in the first two priors makes the mode of b the same at every noise
level, so the match does not lean on a noise estimate. The `learned` versions draw the
prior scale t as well: b_j ~ Laplace(0, t sigma) or Normal(0, t^2 sigma^2) with
t ~ half-Cauchy(0, 1), and sigma = 1 for logistic models.

p(sigma^2) is proportional to 1 / sigma^2, and intercepts are flat, like the
unpenalised ones they mirror. The logistic model that learns t is the exception: when a
plane separates the classes, the data cannot bound t, and a flat intercept with a
half-Cauchy t has no finite integral. It takes t ~ half-Normal(0, 2.5^2) and an
intercept ~ Normal(0, 10^2) instead.

Ridge has a closed form. The others are Gibbs samplers: Park and Casella (2008) for
the Laplace scale mixture, Polson, Scott and Windle (2013) for the logistic part.
"""

from dataclasses import dataclass

import numpy as np
from numba import njit
from polyagamma import random_polyagamma
from scipy.linalg.lapack import dpotrf, dtrtrs
from scipy.special import expit
from scipy.stats import t as student

CHAINS, BURN, KEEP = 4, 500, 2000


class Predictive:
    def interval(self, level):
        return self.quantile(0.5 - level / 2), self.quantile(0.5 + level / 2)


@dataclass
class Chance:
    """A binary forecast: the chance is the whole distribution."""

    mean: np.ndarray
    rhat: float = np.nan


@dataclass
class Draws(Predictive):
    """A predictive distribution held as draws, one row per posterior draw."""

    mean: np.ndarray
    draws: np.ndarray
    rhat: float = np.nan

    def quantile(self, q):
        return np.quantile(self.draws, q, axis=0)


@dataclass
class StudentT(Predictive):
    """The exact predictive distribution of a conjugate linear model."""

    mean: np.ndarray
    scale: np.ndarray
    df: float

    def quantile(self, q):
        return self.mean + self.scale * student.ppf(q, self.df)


# ---- Gaussian prior, numeric target: exact ----------------------------------


def ridge_matched(fit, X_new):
    """Closed form: the mean is the ridge prediction itself."""
    Z, z, n = fit.Z, fit.z, len(fit.z)
    Zn = fit.prep(X_new)
    A = Z.T @ Z + fit.lam * np.eye(Z.shape[1])
    b = np.linalg.solve(A, Z.T @ z)
    s2 = (z @ z - z @ Z @ b) / (n - 1)
    spread = 1 + 1 / n + np.einsum("ij,ij->i", Zn, np.linalg.solve(A, Zn.T).T)
    return StudentT(
        fit.centre + fit.scale * (Zn @ b), fit.scale * np.sqrt(s2 * spread), n - 1
    )


def ridge_learned(fit, X_new, seed, draws=CHAINS * KEEP):
    """Independent draws: the prior scale from its exact marginal, then the rest."""
    rng = np.random.default_rng(seed)
    Z, z, n = fit.Z, fit.z, len(fit.z)
    e, V = np.linalg.eigh(Z.T @ Z)
    e = np.clip(e, 0, None)
    c, Zn = V.T @ (Z.T @ z), fit.prep(X_new) @ V
    logt = np.linspace(np.log(1e-4), np.log(1e3), 1200)
    prec = np.exp(-2 * logt)[:, None]
    ss = z @ z - (c**2 / (e + prec)).sum(1)
    logp = (
        -0.5 * np.log1p(e / prec).sum(1)
        - 0.5 * (n - 1) * np.log(ss)
        + logt
        - np.log1p(np.exp(2 * logt))
    )
    w = np.exp(logp - logp.max())
    w /= w.sum()
    mean = (w[:, None] * (c / (e + prec))).sum(0) @ Zn.T
    k = rng.choice(len(w), size=draws, p=w)
    s2 = 0.5 * ss[k] / rng.standard_gamma(0.5 * (n - 1), draws)
    A = e + prec[k]
    b = c / A + np.sqrt(s2[:, None] / A) * rng.standard_normal(A.shape)
    noise = np.sqrt(s2 * (1 + 1 / n))[:, None] * rng.standard_normal((draws, len(Zn)))
    return Draws(
        fit.centre + fit.scale * mean, fit.centre + fit.scale * (b @ Zn.T + noise)
    )


# ---- Laplace prior, numeric target: Gibbs -----------------------------------


@njit(cache=True)
def _inverse_gauss(mean, shape):
    """One inverse-Gaussian draw, in a form that survives a huge mean."""
    r = mean * np.random.standard_normal() ** 2 / (2 * shape)
    x = mean / (1 + r + np.sqrt(r * (r + 2)))
    return x if np.random.random() * (mean + x) <= mean else mean * (mean / x)


@njit(cache=True)
def _solve_draw(A, rhs, sd):
    """Draw from Normal(A^-1 rhs, sd^2 A^-1)."""
    p = rhs.size
    L = np.linalg.cholesky(A)
    u = np.empty(p)
    for i in range(p):
        s = rhs[i]
        for k in range(i):
            s -= L[i, k] * u[k]
        u[i] = s / L[i, i]
    for i in range(p):
        u[i] += sd * np.random.standard_normal()
    for i in range(p - 1, -1, -1):
        s = u[i]
        for k in range(i + 1, p):
            s -= L[k, i] * u[k]
        u[i] = s / L[i, i]
    return u


@njit(cache=True)
def _lasso_chain(G, c, yy, n, lam, start, burn, keep, seed):
    """Bayesian lasso; `lam > 0` fixes the penalty, `lam = 0` learns the scale."""
    np.random.seed(seed)
    p = c.size
    b = start.copy()
    s2, t = 1.0, 1.0
    prec = np.ones(p)  # one over the prior variance of each b, without sigma^2
    out, noise = np.empty((keep, p)), np.empty(keep)
    for it in range(burn + keep):
        rss = max(yy - 2 * b @ c + b @ G @ b, 1e-12)
        size = np.abs(b).sum()
        if lam > 0:
            # noise given b, with the prior variances integrated out, then those
            s2 = (0.5 * rss + lam * size) / np.random.standard_gamma(0.5 * (n - 1) + p)
            rate = lam / s2
            for j in range(p):
                prec[j] = s2 * _inverse_gauss(rate / max(abs(b[j]), 1e-10), rate**2)
        else:
            # u = 1 / t given b and sigma, by rejection from a gamma distribution
            while True:
                u = np.random.standard_gamma(p - 1.0) * np.sqrt(s2) / max(size, 1e-10)
                if np.random.random() * (1 + u * u) <= u * u:
                    break
            t = 1 / u
            q = 0.0
            for j in range(p):
                m = t * np.sqrt(s2) / max(abs(b[j]), 1e-10)
                prec[j] = _inverse_gauss(m, 1.0) / t**2
                q += prec[j] * b[j] ** 2
            s2 = 0.5 * (rss + q) / np.random.standard_gamma(0.5 * (n - 1 + p))
        A = G.copy()
        for j in range(p):
            A[j, j] += prec[j]
        b = _solve_draw(A, c, np.sqrt(s2))
        if it >= burn:
            out[it - burn], noise[it - burn] = b, s2
    return out, noise


def lasso_posterior(fit, learned, seed, chains=CHAINS, burn=BURN, keep=KEEP):
    """Draws of (b, sigma^2) on the standardised scale, chain by chain."""
    Z, z = fit.Z, fit.z
    seeds = np.random.SeedSequence(seed).generate_state(chains)
    rng = np.random.default_rng(seed)
    G, c = Z.T @ Z, Z.T @ z
    runs = [
        _lasso_chain(
            G, c, z @ z, len(z), 0.0 if learned else fit.lam,
            fit.coef + rng.normal(0, 0.1, len(c)), burn, keep, int(s),
        )
        for s in seeds
    ]  # fmt: skip
    return np.array([r[0] for r in runs]), np.array([r[1] for r in runs])


def lasso(fit, X_new, learned, seed, check=False):
    b, s2 = lasso_posterior(fit, learned, seed)
    rng = np.random.default_rng([seed, 1])
    mu = b @ fit.prep(X_new).T
    rhat = split_rhat(mu).max() if check else np.nan
    mu = mu.reshape(-1, len(X_new))
    sd = np.sqrt(s2.ravel() * (1 + 1 / len(fit.z)))
    y = mu + sd[:, None] * rng.standard_normal(mu.shape)
    return Draws(fit.centre + fit.scale * mu.mean(0), fit.centre + fit.scale * y, rhat)


# ---- logistic likelihood: Pólya-Gamma Gibbs ---------------------------------


def _wald(rng, mean, shape):
    """Vectorised twin of `_inverse_gauss`."""
    r = mean * rng.standard_normal(mean.shape) ** 2 / (2 * shape)
    x = mean / (1 + r + np.sqrt(r * (r + 2)))
    return np.where(rng.random(mean.shape) * (mean + x) <= mean, x, mean * (mean / x))


# the logistic prior scale is drawn from its density on this grid
LOG_T = np.arange(-9.0, 4.0, 0.01)
T_PRIOR = LOG_T - np.exp(2 * LOG_T) / (2 * 2.5**2)  # half-Normal, times dt / dlog t


def _draw_scale(rng, size, p, l1):
    """Draw the scale t given the coefficients: `size` is |b|_1, or |b|^2 / 2 for a Gaussian prior."""
    logp = T_PRIOR - p * LOG_T - size * np.exp(-LOG_T * (1 if l1 else 2))
    mass = np.cumsum(np.exp(logp - logp.max()))
    k = np.searchsorted(mass, rng.random() * mass[-1])
    return np.exp(LOG_T[k] + 0.01 * (rng.random() - 0.5))


def _draw_omega(rng, eta, out):
    """Pólya-Gamma(1, eta) draws, written into `out`.

    The method is named because polyagamma 2.0.2's default returns draws dozens of
    times too large once |eta| passes about 170, which separable classes reach. Every
    chain is then wrong in the same way, so R-hat stays near 1.
    """
    random_polyagamma(
        1.0, eta, out=out, method="alternate", disable_checks=True, random_state=rng
    )


def _rescale(rng, b, eta, z, t, lam, l1, learned):
    """Try multiplying every coefficient by one factor (a Metropolis step).

    When a plane nearly separates the classes, the overall size of the coefficients is
    the direction in which the Gibbs steps crawl. A learned prior scale moves along.
    """
    now = z @ eta - np.logaddexp(0, eta).sum()
    for step in (0.05, 0.2, 0.6):
        c = np.exp(step * rng.standard_normal())
        new = c * (z @ eta) - np.logaddexp(0, c * eta).sum()
        if learned:  # c^(p+2) from the volume change, c^-p from the prior on b
            prior = 2 * np.log(c) - (c * c - 1) * (t * t / 12.5 + b[0] ** 2 / 200)
        elif l1:
            prior = len(b) * np.log(c) - lam * (c - 1) * np.abs(b[1:]).sum()
        else:
            prior = len(b) * np.log(c) - lam * (c * c - 1) * (b[1:] @ b[1:]) / 2
        if np.log(rng.random()) < new - now + prior:
            b, eta, t, now = c * b, c * eta, c * t, new
    return b, eta, t


def logistic_posterior(fit, l1, learned, seed, chains=CHAINS, burn=BURN, keep=KEEP):
    """Draws of (intercept, b), chain by chain."""
    Z = np.column_stack([np.ones(len(fit.z)), fit.Z])
    n, q = Z.shape
    p, Zt = q - 1, np.asfortranarray(Z.T)
    rhs = Z.T @ (fit.z - 0.5)
    out, omega = np.empty((chains, keep, q)), np.empty(n)
    diag = np.arange(1, q)
    for ch in range(chains):
        rng = np.random.default_rng([seed, ch])
        b = np.append(fit.intercept, fit.coef) + rng.normal(0, 0.1, q)
        lam, t = fit.lam, 1.0
        for it in range(burn + keep):
            b, eta, t = _rescale(rng, b, Z @ b, fit.z, t, lam, l1, learned)
            _draw_omega(rng, eta, omega)
            w = np.maximum(np.abs(b[1:]), 1e-10)
            if learned:  # a prior scale t is a penalty of 1 / t, or 1 / t^2
                t = _draw_scale(rng, w.sum() if l1 else w @ w / 2, p, l1)
                lam = 1 / t if l1 else 1 / t**2
            prec = _wald(rng, lam / w, lam**2) if l1 else lam
            A = (Zt * omega) @ Z
            A[diag, diag] += prec
            A[0, 0] += 0.01 if learned else 0.0
            L, bad = dpotrf(A, lower=1)
            if bad:
                raise FloatingPointError("singular posterior precision")
            half = dtrtrs(L, rhs, lower=1)[0] + rng.standard_normal(q)
            b = dtrtrs(L, half, lower=1, trans=1)[0]
            if it >= burn:
                out[ch, it - burn] = b
    return out


def logistic(fit, X_new, l1, learned, seed, check=False):
    """The posterior mean chance: the sigmoid averaged over draws, not at the mean."""
    b = logistic_posterior(fit, l1, learned, seed)
    eta = b[..., :1] + b[..., 1:] @ fit.prep(X_new).T
    rhat = split_rhat(eta).max() if check else np.nan
    return Chance(expit(eta).mean((0, 1)), rhat)


def split_rhat(x):
    """Split R-hat (Gelman et al., BDA3) for an array (chains, draws, ...)."""
    half = x.shape[1] // 2
    x = np.concatenate([x[:, :half], x[:, half : 2 * half]])
    within = x.var(1, ddof=1).mean(0)
    between = half * x.mean(1).var(0, ddof=1)
    return np.sqrt((half - 1) / half + between / (half * np.maximum(within, 1e-300)))
