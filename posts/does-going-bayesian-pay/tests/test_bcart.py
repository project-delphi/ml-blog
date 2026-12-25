"""The tree sampler against the exact posterior, found by listing every tree."""

import sys
from math import lgamma, log
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bayespay import bcart  # noqa: E402

NU, A, SIGMA_Q = 3.0, 0.25, 0.9


def cuts(codes_j, rows, m):
    """Every cut that leaves at least m rows on either side."""
    c = codes_j[rows]
    return [k for k in range(c.max()) if min((c <= k).sum(), (c > k).sum()) >= m]


def every_tree(codes, y, rows, d, m, ps, binary):
    """All trees below a node as (log prior, log leaf terms, residual sum, rules)."""
    rules = {j: cuts(codes[j], rows, m) for j in range(len(codes))}
    rules = {j: c for j, c in rules.items() if c}
    n, s = len(rows), y[rows].sum()
    if binary:
        ll, ss = lgamma(s + 1) + lgamma(n - s + 1) - lgamma(n + 2), 0.0
    else:
        mean = s / n
        ll = 0.5 * (log(A) - log(n + A))
        ss = ((y[rows] - mean) ** 2).sum() + n * A / (n + A) * mean**2
    out = [(log(1 - ps[d]) if rules else 0.0, ll, ss, ("leaf",))]
    for j, cs in rules.items():
        for c in cs:
            go = codes[j][rows] <= c
            base = log(ps[d]) - log(len(rules)) - log(len(cs))
            lefts = every_tree(codes, y, rows[go], d + 1, m, ps, binary)
            rights = every_tree(codes, y, rows[~go], d + 1, m, ps, binary)
            out += [
                (base + a[0] + b[0], a[1] + b[1], a[2] + b[2], (j, c, a[3], b[3]))
                for a in lefts
                for b in rights
            ]
    return out


def fingerprint(rules):
    """The sampler's own hash, for a tree written as nested rules."""
    var, cut, left, right = [], [], [], []

    def add(t):
        i = len(var)
        for arr in (var, cut, left, right):
            arr.append(-1)
        if t[0] != "leaf":
            var[i], cut[i] = t[0], t[1]
            left[i], right[i] = add(t[2]), add(t[3])
        return i

    add(rules)
    return bcart._hash_tree(*(np.array(v, np.int64) for v in (var, cut, left, right)))


def predict(rules, codes, y, rows, x, binary):
    while rules[0] != "leaf":
        go = codes[rules[0]][rows] <= rules[1]
        left = x[rules[0]] <= rules[1]
        rows, rules = (rows[go], rules[2]) if left else (rows[~go], rules[3])
    return (
        (y[rows].sum() + 1) / (len(rows) + 2)
        if binary
        else y[rows].sum() / (len(rows) + A)
    )


@pytest.mark.parametrize("binary", [False, True])
@pytest.mark.parametrize("beta", [0.5, 2.0])
def test_sampler_matches_enumeration(binary, beta):
    rng = np.random.default_rng(3)
    n, m = 11, 2
    # three predictors, one of them binary and one heavily tied
    x = np.column_stack(
        [rng.permutation(n) // 2, rng.integers(0, 2, n), rng.integers(0, 4, n) ** 2]
    ).astype(float)
    y = (
        (x[:, 0] + rng.normal(0, 1, n) > 2.5).astype(float)
        if binary
        else x[:, 0] / 2 + 2 * x[:, 1] + rng.normal(0, 0.7, n)
    )
    centre, scale = (0.0, 1.0) if binary else (y.mean(), y.std())
    z = (y - centre) / scale
    codes, test, _, _ = bcart.encode(x, x)
    ps = 0.95 * (1.0 + np.arange(20)) ** -beta
    trees = every_tree(codes, z, np.arange(n), 0, m, ps, binary)
    lam = chi2.ppf(1 - SIGMA_Q, NU) / NU
    logp = np.array([t[0] + t[1] for t in trees])
    if not binary:
        logp -= 0.5 * (n + NU) * np.log(NU * lam + np.array([t[2] for t in trees]))
    post = np.exp(logp - logp.max())
    post /= post.sum()
    exact = {}
    for t, w in zip(trees, post):
        h = fingerprint(t[3])
        exact[h] = exact.get(h, 0.0) + w
    assert len(exact) == len(trees) > 100

    fit = bcart.sample(
        x, y, x, binary, beta=beta, min_leaf=m, chains=8, burn=2000, keep=100_000,
        thin=10, seed=1,
    )  # fmt: skip
    seen, freq = np.unique(fit["prints"], return_counts=True)
    freq = dict(zip(seen.tolist(), freq / freq.sum()))
    assert set(freq) <= {int(h) for h in exact}  # never leaves the support
    tv = 0.5 * sum(abs(w - freq.get(int(h), 0.0)) for h, w in exact.items())
    assert tv < 0.02, tv

    want = [
        sum(
            w * predict(t[3], codes, z, np.arange(n), test[:, i], binary)
            for t, w in zip(trees, post)
        )
        for i in range(n)
    ]
    got = (fit["mean"] - centre) / scale
    np.testing.assert_allclose(got, want, atol=0.01)


def test_leaf_minimum_and_grid_midpoints():
    rng = np.random.default_rng(0)
    x, y = rng.normal(size=(60, 3)), rng.normal(size=60)
    train, test, ncodes, maxtie = bcart.encode(x, x)
    np.testing.assert_array_equal(train, test)  # a training row keeps its own code
    assert (ncodes == 60).all() and (maxtie == 1).all()
    fit = bcart.sample(x, y, x, False, min_leaf=5, chains=4, seed=0)
    assert fit["leaves"].max() <= 12
