"""Input encoders, each fitted on training rows only.

Every encoder has ``fit(df, y=None)`` and ``transform(df)``; ``transform``
returns ``(matrix, column_names)``. Nothing here looks at validation or test
rows, so the scores the posts report never see an encoding fitted on them.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class IntegerCode:
    """One column per variable: each level replaced by an integer.

    ``order`` maps a column name to its levels in a chosen order. Any other
    column is numbered by ``by``: ``"alphabet"`` (scikit-learn's
    ``OrdinalEncoder``, R's ``factor``, recipes' ``step_integer``) or
    ``"frequency"``, most common level first (Keras's ``StringLookup``).
    Unseen levels get -1 before scaling. The integers are standardised with
    training statistics, so a comparison with one-hot is about order, not
    about the size of the numbers (Part 4 is about size). Standardising also
    erases the difference between codes that start at 0 and codes that start
    at 1.
    """

    def __init__(
        self,
        columns,
        order: dict | None = None,
        by: str = "alphabet",
        scale: bool = True,
    ):
        self.columns = list(columns)
        self.order = order or {}
        self.by = by
        self.scale = scale

    def fit(self, df: pd.DataFrame, y=None):
        self.maps = {}
        for c in self.columns:
            if c in self.order:
                levels = self.order[c]
            elif self.by == "frequency":
                counts = df[c].value_counts()
                levels = sorted(counts.index, key=lambda v: (-counts[v], v))
            else:
                levels = sorted(df[c].unique())
            self.maps[c] = {v: i for i, v in enumerate(levels)}
        raw = self._codes(df)
        self.mean = raw.mean(axis=0) if self.scale else 0.0
        sd = raw.std(axis=0) if self.scale else 1.0
        # A column with one level in the training rows has sd 0: leave it unscaled.
        self.sd = np.where(np.asarray(sd) > 0, sd, 1.0) if self.scale else 1.0
        return self

    def _codes(self, df):
        return np.column_stack(
            [df[c].map(self.maps[c]).fillna(-1).to_numpy(float) for c in self.columns]
        )

    def transform(self, df):
        return (self._codes(df) - self.mean) / self.sd, list(self.columns)


class OneHot:
    """One 0/1 column per level; ``drop_first`` gives dummy (treatment) coding."""

    def __init__(self, columns, drop_first: bool = False):
        self.columns = list(columns)
        self.drop_first = drop_first

    def fit(self, df: pd.DataFrame, y=None):
        self.levels = {}
        for c in self.columns:
            levels = sorted(df[c].unique())
            self.levels[c] = levels[1:] if self.drop_first else levels
        return self

    def transform(self, df):
        blocks, names = [], []
        for c in self.columns:
            v = df[c].to_numpy()
            for level in self.levels[c]:
                blocks.append((v == level).astype(float))
                names.append(f"{c}={level}")
        if not blocks:  # e.g. dummy coding of a column with one training level
            return np.zeros((len(df), 0)), names
        return np.column_stack(blocks), names


class Numeric:
    """Numeric columns passed through one transform, fitted on training rows.

    ``kind`` is ``raw``, ``standard``, ``minmax``, ``log`` (log1p, then
    standardised), ``bins`` (quantile bins, one-hot) or ``spline`` (cubic
    B-splines with quantile knots).
    """

    def __init__(self, columns, kind: str = "standard", n_bins: int = 8):
        self.columns = list(columns)
        self.kind = kind
        self.n_bins = n_bins

    def fit(self, df: pd.DataFrame, y=None):
        X = df[self.columns].to_numpy(float)
        if self.kind == "log":
            X = np.log1p(np.clip(X, 0, None))
        if self.kind in {"standard", "log"}:
            self.mean, self.sd = X.mean(axis=0), X.std(axis=0)
        elif self.kind == "minmax":
            self.lo, self.hi = X.min(axis=0), X.max(axis=0)
        elif self.kind == "bins":
            from sklearn.preprocessing import KBinsDiscretizer

            self.model = KBinsDiscretizer(
                n_bins=self.n_bins,
                encode="onehot-dense",
                strategy="quantile",
                quantile_method="averaged_inverted_cdf",
            ).fit(X)
        elif self.kind == "spline":
            from sklearn.preprocessing import SplineTransformer

            self.model = SplineTransformer(
                n_knots=self.n_bins - 2, degree=3, knots="quantile"
            ).fit(X)
        return self

    def transform(self, df):
        X = df[self.columns].to_numpy(float)
        if self.kind == "raw":
            return X, list(self.columns)
        if self.kind == "log":
            X = np.log1p(np.clip(X, 0, None))
        if self.kind in {"standard", "log"}:
            return (X - self.mean) / np.where(self.sd > 0, self.sd, 1), list(
                self.columns
            )
        if self.kind == "minmax":
            span = np.where(self.hi > self.lo, self.hi - self.lo, 1)
            return (X - self.lo) / span, list(self.columns)
        M = self.model.transform(X)
        names = [f"{self.kind}{j}" for j in range(M.shape[1])]
        return M, names


class Combined:
    """Column blocks side by side, each from its own encoder."""

    def __init__(self, *parts):
        self.parts = parts

    def fit(self, df, y=None):
        for p in self.parts:
            p.fit(df, y)
        return self

    def transform(self, df):
        mats, names = zip(*(p.transform(df) for p in self.parts))
        return np.column_stack(mats), [n for block in names for n in block]
