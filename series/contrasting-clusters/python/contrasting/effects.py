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
        (str(k), df.loc[labels == k, features])
        for k in sorted(labels.unique(), key=str)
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
