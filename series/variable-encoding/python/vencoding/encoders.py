"""Input encoders, each fitted on training rows only.

Every encoder has ``fit(df, y=None)`` and ``transform(df)``; ``transform``
returns ``(matrix, column_names)``. Nothing here looks at validation or test
rows, so the scores the posts report never see an encoding fitted on them.
Encode the training rows with :func:`fit_transform`, which lets a cross-fitted
target encoder treat them differently from new rows.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def fit_transform(enc, df: pd.DataFrame, y=None):
    """Fit on the training rows and encode them.

    Most encoders encode their own training rows the same way as new rows. A
    cross-fitted target encoder does not: it encodes each training row with
    statistics from the other folds, so it supplies its own ``fit_transform``.
    """
    if hasattr(enc, "fit_transform"):
        return enc.fit_transform(df, y)
    return enc.fit(df, y).transform(df)


class IntegerCode:
    """One column per variable: each level replaced by an integer.

    ``order`` maps a column name to its levels in a chosen order. Any other
    column is numbered by ``by``: ``"alphabet"`` (scikit-learn's
    ``OrdinalEncoder``, R's ``factor``, recipes' ``step_integer``) or
    ``"frequency"``, most common level first (Keras's ``StringLookup``).
    A level the training rows never had gets -1 before scaling, as with
    scikit-learn's ``OrdinalEncoder(handle_unknown="use_encoded_value",
    unknown_value=-1)``; after standardising it sits just below the first
    level, so callers should check for unseen levels (Part 2's splits have
    none). The integers are standardised with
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
    """One 0/1 column per level; ``drop_first`` gives dummy (treatment) coding.

    With ``min_count``, levels with fewer training rows than that share one
    ``other`` column, which also catches levels the training rows never had:
    scikit-learn's ``OneHotEncoder(min_frequency=...,
    handle_unknown="infrequent_if_exist")``, recipes' ``step_other``.
    """

    def __init__(self, columns, drop_first: bool = False, min_count: int = 0):
        self.columns = list(columns)
        self.drop_first = drop_first
        self.min_count = min_count

    def fit(self, df: pd.DataFrame, y=None):
        self.levels, self.kept = {}, {}
        for c in self.columns:
            counts = df[c].value_counts()
            counts = counts[counts > 0]  # a categorical dtype lists unused levels
            levels = sorted(counts.index[counts >= self.min_count])
            self.kept[c] = levels
            self.levels[c] = levels[1:] if self.drop_first else levels
        return self

    def transform(self, df):
        blocks, names = [], []
        for c in self.columns:
            v = df[c].to_numpy()
            for level in self.levels[c]:
                blocks.append((v == level).astype(float))
                names.append(f"{c}={level}")
            if self.min_count:
                # against every kept level, so a dropped reference level isn't other
                blocks.append((~np.isin(v, self.kept[c])).astype(float))
                names.append(f"{c}=other")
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

    def fit_transform(self, df, y=None):
        mats, names = zip(*(fit_transform(p, df, y) for p in self.parts))
        return np.column_stack(mats), [n for block in names for n in block]


class TargetMean:
    """Each level replaced by the share of positive labels among its training rows.

    ``smooth`` pulls a rare level's share toward the overall share: ``0.0``
    means none, ``"auto"`` is scikit-learn's empirical-Bayes default.
    ``crossfit=False`` encodes the training rows with shares computed from all
    of them, so each training row's own label is inside its own feature.
    ``crossfit=True`` is scikit-learn's ``TargetEncoder.fit_transform``: each
    training row is encoded with shares from the other four folds. New rows,
    and levels the training rows never had, always get the shares from all
    the training rows (an unseen level gets the overall share).
    """

    def __init__(self, columns, smooth=0.0, crossfit: bool = False, seed: int = 0):
        self.columns = list(columns)
        self.smooth = smooth
        self.crossfit = crossfit
        self.seed = seed

    def _model(self):
        from sklearn.model_selection import StratifiedKFold
        from sklearn.preprocessing import TargetEncoder

        # TargetEncoder's own default shuffles its folds without a seed, so
        # fit_transform changes from run to run; a seeded splitter fixes them.
        # (Its random_state argument does the same but is deprecated in 1.9.)
        folds = StratifiedKFold(5, shuffle=True, random_state=self.seed)
        return TargetEncoder(target_type="binary", smooth=self.smooth, cv=folds)

    def fit(self, df: pd.DataFrame, y):
        self.model = self._model().fit(df[self.columns], y)
        return self

    def fit_transform(self, df: pd.DataFrame, y):
        if not self.crossfit:
            return self.fit(df, y).transform(df)
        self.model = self._model()
        return self.model.fit_transform(df[self.columns], y), self.names()

    def transform(self, df):
        return self.model.transform(df[self.columns]), self.names()

    def names(self):
        return [f"{c}=share" for c in self.columns]


class Hashed:
    """Signed feature hashing (scikit-learn's ``FeatureHasher``).

    Every ``column=level`` string lands in one of ``n`` columns with a +1 or
    a -1, decided by a hash of the string. Nothing is learned from the data,
    so a level the training rows never had still gets a column, and two
    levels that hash to the same column are added together for good.
    """

    def __init__(self, columns, n: int = 64):
        self.columns = list(columns)
        self.n = n

    def fit(self, df: pd.DataFrame, y=None):
        from sklearn.feature_extraction import FeatureHasher

        self.hasher = FeatureHasher(
            n_features=self.n, input_type="string", alternate_sign=True
        )
        return self

    def tokens(self, df):
        return [
            [f"{c}={v}" for c, v in zip(self.columns, row)]
            for row in df[self.columns].astype(str).itertuples(index=False)
        ]

    def transform(self, df):
        X = self.hasher.transform(self.tokens(df)).toarray()
        return X, [f"hash{j}" for j in range(self.n)]


class Codes:
    """Integer codes that index an embedding table.

    Levels are numbered 1 to K by frequency in the training rows; 0 is kept
    for a level the training rows never had, as Keras's ``StringLookup``
    keeps 0 for ``[UNK]``. Training never updates that row, so
    :class:`~vencoding.train.EmbedNet` holds it at zeros.
    """

    def __init__(self, columns):
        self.columns = list(columns)

    def fit(self, df: pd.DataFrame, y=None):
        self.maps = {}
        for c in self.columns:
            counts = df[c].value_counts()
            levels = sorted(counts.index, key=lambda v: (-counts[v], v))
            self.maps[c] = {v: i + 1 for i, v in enumerate(levels)}
        return self

    @property
    def sizes(self) -> list[int]:
        """Rows each embedding table needs: every level plus the unseen slot."""
        return [len(self.maps[c]) + 1 for c in self.columns]

    def transform(self, df):
        X = np.column_stack(
            [df[c].map(self.maps[c]).fillna(0).to_numpy(np.int64) for c in self.columns]
        )
        return X, [f"{c}=code" for c in self.columns]
