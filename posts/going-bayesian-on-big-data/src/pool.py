"""Averages for many small groups: one formula, two ways to find its `k`, and a rival.

A group is a film, a flight or one version of a story. `yes` of its `n` rows were hits,
and `near` numbers its neighbourhood, whose average it is pulled towards:

    forecast = (n x own average + k x neighbours' average) / (n + k)

`k` is how many rows the neighbours are worth. Stan learns it with a posterior (`program`
here, src/pool.R for brms). `fit` and `fit_split` find the likeliest value in a moment,
and with this many groups that is the same number; src/run_stan.py checks it. The post
prints the lines between `# [name]` and `# [end]`.
"""

import numpy as np
import pandas as pd
from scipy.optimize import minimize, minimize_scalar
from scipy.special import betaln, digamma, expit, gammaln, logit
from scipy.stats import betabinom

# [stan]
program = """
data {
  int J, H;                              // distinct rows, hours
  array[J] int yes, n, copies;           // liked or late, out of n
  array[J] int<lower=1, upper=H> hour;   // all 1 for the films
}
parameters {
  vector<lower=0, upper=1>[H] rate;      // the neighbours' average
  real<lower=0> k;                       // the rows it is worth
}
model {
  k ~ lognormal(2, 1);
  for (j in 1:J) {
    real a = rate[hour[j]] * k;
    target += copies[j] * beta_binomial_lpmf(yes[j] | n[j], a, k - a);
  }
}
"""
# [end]

# How a story's clicks split among its versions, given their total. `share` is a
# version's views over the story's mean, always close to 1.
split_program = """
data {
  int S, V;
  array[S] int versions;
  array[V] int yes;
  vector[V] share;
}
parameters { real<lower=0> k; }
model {
  int at = 1;
  k ~ lognormal(2, 1);
  for (s in 1:S) {
    segment(yes, at, versions[s]) ~
      dirichlet_multinomial(k * segment(share, at, versions[s]));
    at += versions[s];
  }
}
"""


def forecast(n, own, near, k):
    return (n * own + k * near) / (n + k)


def tally(yes, n, near):
    """Groups with the same counts are one row and a number of copies."""
    t = pd.DataFrame({"yes": yes, "n": n, "near": near})
    return t.value_counts(sort=False).rename("copies").reset_index()


def fit(yes, n, near):
    """The likeliest average of each neighbourhood, and k (beta-binomial)."""
    t = tally(yes, n, near)
    y, m, c = (t[name].to_numpy(float) for name in ("yes", "n", "copies"))
    g, size = t.near.to_numpy(int), t.near.max() + 1

    def loss(v):
        rate, k = expit(v[:size]), np.exp(v[size])
        a, b = rate[g] * k, (1 - rate[g]) * k
        value = c @ (betaln(y + a, m - y + b) - betaln(a, b))
        same = digamma(k) - digamma(m + k)
        da = c * (digamma(y + a) - digamma(a) + same)
        db = c * (digamma(m - y + b) - digamma(b) + same)
        slope = np.bincount(g, (da - db) * k * (rate * (1 - rate))[g], size)
        return -value, -np.r_[slope, da @ a + db @ b]

    start = np.r_[np.full(size, logit(c @ y / (c @ m))), 2.0]
    v = minimize(loss, start, jac=True, method="L-BFGS-B", tol=1e-10).x
    return expit(v[:size]), np.exp(v[size])


def fit_films(liked, ratings, copies):
    """`fit` for a single neighbourhood, short enough to print."""

    # [quick]
    # v holds the log-odds of the average film and the log of k
    def loss(v):
        rate, k = expit(v[0]), np.exp(v[1])
        return -copies @ betabinom.logpmf(liked, ratings, rate * k, (1 - rate) * k)

    v = minimize(loss, [0, 2], method="L-BFGS-B").x
    rate, k = expit(v[0]), np.exp(v[1])
    forecast = (liked + k * rate) / (ratings + k)
    # [end]
    return rate, k, forecast


def fit_split(yes, share, story):
    """The likeliest k for clicks split among a story's versions (Dirichlet-multinomial)."""
    story = np.unique(story, return_inverse=True)[1]  # no gaps, so no empty story
    versions, total = np.bincount(story), np.bincount(story, yes)

    def loss(v):
        k = np.exp(v)
        whole = gammaln(k * versions) - gammaln(k * versions + total)
        return -whole.sum() - (gammaln(yes + k * share) - gammaln(k * share)).sum()

    return np.exp(minimize_scalar(loss, bounds=(0, 8), method="bounded").x)


# ---- the penalised rival ------------------------------------------------------

LAMBDAS = np.geomspace(0.1, 300, 21)
# The log-odds of a neighbourhood without a single hit, which has no best fit.
FLOOR = -12.0


def ridge(yes, n, near, lam, start=None):
    """L2 logistic regression with a penalised column per group.

    Each neighbourhood has a free intercept. Newton's method on both at once, which is
    cheap because a group's column touches no other group. Returns the log-odds and the
    solution to start the next fit from.
    """
    size = near.max() + 1
    a, b = start or (np.zeros(size), np.zeros(len(n)))
    for _ in range(100):
        p = expit(a[near] + b)
        w, left = n * p * (1 - p), yes - n * p
        slope = left - lam * b
        up = np.bincount(near, left - w * slope / (w + lam), size)
        step = up / np.maximum(np.bincount(near, w * lam / (w + lam), size), 1e-12)
        step = np.maximum(a + np.clip(step, -1, 1), FLOOR) - a
        move = np.clip((slope - w * step[near]) / (w + lam), -2, 2)
        a, b = a + step, b + move
        if max(np.abs(step).max(), np.abs(move).max()) < 1e-6:
            break
    return a[near] + b, (a, b)


def thin(yes, n, chance, rng):
    """Move each row to a second pile with this chance. Returns the pile's yes and n."""
    m = rng.binomial(n, chance)
    return rng.hypergeometric(yes, n - yes, m), m


def tune(yes, n, near, rng, folds=5):
    """The penalty with the smallest log loss on held-out rows, over five folds."""
    left, loss = (yes, n), np.zeros(len(LAMBDAS))
    for i in range(folds):
        y, m = thin(*left, 1 / (folds - i), rng)
        left, start = (left[0] - y, left[1] - m), None
        for j, lam in enumerate(LAMBDAS[::-1]):
            eta, start = ridge(yes - y, n - m, near, lam, start)
            loss[-1 - j] += (m * np.logaddexp(0, eta) - y * eta).sum()
    return LAMBDAS[loss.argmin()]
