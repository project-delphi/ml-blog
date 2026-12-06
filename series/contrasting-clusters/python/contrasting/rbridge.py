"""Run the series' R scripts from Python.

Some methods exist only in R (clusterpval's selective tests, vegan's PERMANOVA).
Each R step is a script in ``<series>/R/`` that reads one JSON file and writes
another, so a post calls R through one function and never through rpy2 or a
second kernel. :func:`run` raises if R or the script fails; the posts that use R
say so in their setup cell.
"""

import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from .paths import R_DIR, rscript


def available() -> bool:
    return rscript() is not None


def _jsonable(x):
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, np.generic):
        return x.item()
    raise TypeError(f"cannot send {type(x).__name__} to R")


def run(script: str, **payload) -> dict:
    """Run ``R/<script>`` on ``payload`` and return the JSON it writes."""
    exe = rscript()
    if exe is None:
        raise RuntimeError(
            "no Rscript found; see series/contrasting-clusters/README.md"
        )
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / "in.json", Path(tmp) / "out.json"
        src.write_text(json.dumps(payload, default=_jsonable))
        proc = subprocess.run(
            [str(exe), "--vanilla", str(R_DIR / script), str(src), str(dst)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"R/{script} failed:\n{proc.stderr[-2000:]}")
        return json.loads(dst.read_text())


def hier_selective_test(
    X, k: int, k1: int, k2: int, linkage: str = "average", sig=None
) -> dict:
    """Gao, Bien and Witten's selective test for two clusters of a hierarchical tree.

    Clusters ``X`` by hierarchical clustering on squared Euclidean distance, cuts
    the tree into ``k`` clusters, and tests whether clusters ``k1`` and ``k2``
    (numbered from 1, as R's ``cutree`` numbers them) have equal means.

    Returns:
        ``{"stat", "pval", "naive_pval", "labels"}``: the test statistic, the
        selective p-value, the Wald p-value that ignores the clustering, and
        the cluster label of every row.
    """
    return run(
        "hier_selective.R",
        X=np.asarray(X, float),
        k=k,
        k1=k1,
        k2=k2,
        linkage=linkage,
        sig=sig,
    )


def kmeans_feature_tests(
    reps, k: int = 2, cluster_1: int = 1, cluster_2: int = 2, sig=1.0, seed: int = 1
) -> list[dict]:
    """Chen and Gao's per-feature tests after k-means, for several datasets at once.

    Each array in ``reps`` (rows x features) is clustered by k-means inside R,
    and every feature is tested for a difference in means between clusters
    ``cluster_1`` and ``cluster_2`` (numbered from 1), twice: naively, as if
    the clusters were fixed in advance, and selectively, conditioning on the
    clustering. ``sig`` is the known noise standard deviation (None: estimate).

    Returns:
        One dict per array: ``clusters`` (labels from 1), ``p_naive`` and
        ``p_selective`` (one per feature), and ``test_stat`` (CADET's test
        statistic per feature, as ``kmeans_inference_1f`` returns it).
    """
    out = run(
        "kmeans_1f.R",
        reps=[np.asarray(X, float) for X in reps],
        k=k,
        cluster_1=cluster_1,
        cluster_2=cluster_2,
        sig=sig,
        seed=seed,
    )
    return [{key: np.asarray(val) for key, val in r.items()} for r in out]
