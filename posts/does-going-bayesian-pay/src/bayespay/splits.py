"""Splits shared by every method: outer folds, nested training sets, tuning folds."""

import numpy as np


def make_folds(y, groups, k, rng, binary):
    """Label each row with a fold.

    Whole groups go to one fold, in random order, each to the fold with the fewest
    rows so far; with one row per group that is an ordinary random split. Binary
    targets are dealt class by class, so every fold keeps the class balance.
    """
    fold = np.empty(len(y), int)
    if binary:
        start = 0
        for c in (0.0, 1.0):
            rows = rng.permutation(np.flatnonzero(y == c))
            fold[rows] = (start + np.arange(len(rows))) % k
            start += len(rows)
        return fold
    names, member = np.unique(groups, return_inverse=True)
    counts = np.bincount(member)
    load, where = np.zeros(k), np.empty(len(names), int)
    for g in rng.permutation(len(names)):
        lightest = np.flatnonzero(load == load.min())
        where[g] = rng.choice(lightest)
        load[where[g]] += counts[g]
    return where[member]


def nested_order(y, rows, rng, binary):
    """An order whose every prefix is a random training set with the class balance."""
    rows = rng.permutation(rows)
    if not binary:
        return rows
    rank = np.empty(len(rows))
    for c in (0.0, 1.0):
        pos = np.flatnonzero(y[rows] == c)
        rank[pos] = (np.arange(len(pos)) + rng.random()) / len(pos)
    return rows[np.argsort(rank, kind="stable")]


def outer_splits(data, repeats, folds, seed=2026):
    """Yield (repeat, fold, ordered training rows, test rows)."""
    for r in range(repeats):
        rng = np.random.default_rng([seed, r])
        label = make_folds(data.y, data.groups, folds, rng, data.binary)
        for f in range(folds):
            test = np.flatnonzero(label == f)
            train = nested_order(data.y, np.flatnonzero(label != f), rng, data.binary)
            yield r, f, train, test
