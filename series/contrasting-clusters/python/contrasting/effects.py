"""Effect sizes for one feature between two groups, and the cluster profile table.

Each function takes the two groups' values as 1-D arrays, ``a`` and ``b``, and is
signed so that a positive value means ``a`` tends to be larger.
"""

import numpy as np
import pandas as pd
from scipy import stats


def cohens_d(a, b) -> float:
    """Mean difference over the pooled standard deviation."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    na, nb = len(a), len(b)
    pooled = ((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2)
    return float((a.mean() - b.mean()) / np.sqrt(pooled))


def auc(a, b) -> float:
    """P(A > B) + P(A = B) / 2: the probability a random ``a`` beats a random ``b``."""
    u = stats.mannwhitneyu(a, b, alternative="two-sided").statistic
    return float(u / (len(a) * len(b)))


def cliffs_delta(a, b) -> float:
    """P(A > B) - P(A < B), which equals ``2 * auc - 1``."""
    return 2 * auc(a, b) - 1


def detection_log_odds(a, b, threshold: float = 0.0, pseudo: float = 0.5) -> float:
    """Log odds ratio of a value exceeding ``threshold`` (e.g. a gene being detected).

    ``pseudo`` is added to every cell of the 2 x 2 table, so a feature detected
    in every member of one group still gets a finite value.
    """
    a, b = np.asarray(a) > threshold, np.asarray(b) > threshold
    pa, qa = a.sum() + pseudo, (~a).sum() + pseudo
    pb, qb = b.sum() + pseudo, (~b).sum() + pseudo
    return float(np.log(pa / qa) - np.log(pb / qb))


def profile_table(
    df: pd.DataFrame, labels, features, fmt: str = "{:.1f}"
) -> pd.DataFrame:
    """The standard cluster profile: mean (SD) of every feature, per cluster and overall.

    Rows are features; columns are clusters, then ``All``, then the size row.
    """
    labels = pd.Series(np.asarray(labels), index=df.index, name="cluster")
    groups = [
        (str(k), df.loc[labels == k, features]) for k in _ordered(labels.unique())
    ]
    groups.append(("All", df[features]))
    out = pd.DataFrame(
        {
            name: [
                f"{fmt.format(g[f].mean())} ({fmt.format(g[f].std())})"
                for f in features
            ]
            for name, g in groups
        },
        index=features,
    )
    out.loc["n"] = [str(len(g)) for _, g in groups]
    return out


def _ordered(levels):
    """Numbers in numeric order, then strings in text order (10 after 9, not 1)."""
    return sorted(
        levels,
        key=lambda v: (isinstance(v, str), str(v) if isinstance(v, str) else float(v)),
    )


def cohens_d_columns(A, B):
    """Cohen's d of every column of ``A`` against the same column of ``B``.

    NaN where both groups are constant in that column, at the same value or not.
    """
    A, B = np.asarray(A, float), np.asarray(B, float)
    na, nb = len(A), len(B)
    pooled = ((na - 1) * A.var(0, ddof=1) + (nb - 1) * B.var(0, ddof=1)) / (na + nb - 2)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = (A.mean(0) - B.mean(0)) / np.sqrt(pooled)
    return np.where(pooled > 0, d, np.nan)


def per_feature(A, B, names=None) -> pd.DataFrame:
    """Every feature's effect sizes, detection rates and tests, ``A`` against ``B``.

    ``A`` and ``B`` are (cells x features) arrays of the two groups. Returns one row
    per feature: ``d`` (Cohen's d) and ``auc``, both signed towards ``A``; ``detect_a``
    and ``detect_b``, the share of each group above zero; ``pos_mean_a`` and
    ``pos_mean_b``, the mean among those detected (NaN where none are); and the
    Mann-Whitney ``p`` with its Benjamini-Hochberg ``q``. A feature constant across
    both groups cannot be tested: its ``d``, ``p`` and ``q`` are NaN, and the
    correction counts only the features that can.
    """
    A, B = np.asarray(A, float), np.asarray(B, float)
    na, nb = len(A), len(B)
    d = cohens_d_columns(A, B)
    with np.errstate(invalid="ignore", divide="ignore"):
        u, p = stats.mannwhitneyu(A, B, axis=0)
    q = np.full_like(p, np.nan)
    ok = np.isfinite(p)
    q[ok] = stats.false_discovery_control(p[ok])

    def pos_mean(M):
        hits = (M > 0).sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(hits > 0, np.where(M > 0, M, 0).sum(0) / hits, np.nan)

    return pd.DataFrame(
        {
            "d": d,
            "auc": u / (na * nb),
            "detect_a": (A > 0).mean(0),
            "detect_b": (B > 0).mean(0),
            "pos_mean_a": pos_mean(A),
            "pos_mean_b": pos_mean(B),
            "p": p,
            "q": q,
        },
        index=names,
    )
