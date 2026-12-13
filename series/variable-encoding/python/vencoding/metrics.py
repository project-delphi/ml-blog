"""The scorecard every part reports: confusion matrix, accuracy, precision, recall, F1."""

from __future__ import annotations

import numpy as np


def binary(y: np.ndarray, p: np.ndarray, threshold: float = 0.5) -> dict:
    """Scorecard for a binary target from predicted probabilities of class 1."""
    y = np.asarray(y).astype(int)
    p = np.clip(np.asarray(p, float), 1e-7, 1 - 1e-7)
    yhat = (p >= threshold).astype(int)
    tp = int(((yhat == 1) & (y == 1)).sum())
    fp = int(((yhat == 1) & (y == 0)).sum())
    fn = int(((yhat == 0) & (y == 1)).sum())
    tn = int(((yhat == 0) & (y == 0)).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "accuracy": (tp + tn) / len(y),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "log_loss": float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))),
        "auc": auc(y, p),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
    }


def auc(y: np.ndarray, p: np.ndarray) -> float:
    """Area under the ROC curve via the rank-sum identity, ties averaged."""
    from scipy.stats import rankdata

    y = np.asarray(y).astype(int)
    r = rankdata(p)
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def multiclass(y: np.ndarray, yhat: np.ndarray, labels) -> dict:
    """Accuracy, macro scores, per-class precision/recall/F1 and the confusion matrix."""
    labels = list(labels)
    idx = {k: i for i, k in enumerate(labels)}
    cm = np.zeros((len(labels), len(labels)), dtype=int)
    for a, b in zip(y, yhat):
        cm[idx[a], idx[b]] += 1
    tp = np.diag(cm).astype(float)
    pred = cm.sum(axis=0).astype(float)
    true = cm.sum(axis=1).astype(float)
    precision = np.divide(tp, pred, out=np.zeros_like(tp), where=pred > 0)
    recall = np.divide(tp, true, out=np.zeros_like(tp), where=true > 0)
    denom = precision + recall
    f1 = np.divide(
        2 * precision * recall, denom, out=np.zeros_like(tp), where=denom > 0
    )
    present = true > 0
    return {
        "accuracy": float(tp.sum() / cm.sum()),
        "macro_precision": float(precision[present].mean()),
        "macro_recall": float(recall[present].mean()),
        "macro_f1": float(f1[present].mean()),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "confusion": cm,
    }


def multilabel(Y: np.ndarray, Yhat: np.ndarray) -> dict:
    """Micro and macro precision, recall and F1 for a 0/1 label matrix."""
    Y = np.asarray(Y).astype(int)
    Yhat = np.asarray(Yhat).astype(int)
    tp = (Y & Yhat).sum(axis=0).astype(float)
    fp = ((1 - Y) & Yhat).sum(axis=0).astype(float)
    fn = (Y & (1 - Yhat)).sum(axis=0).astype(float)

    def prf(tp, fp, fn):
        p = np.divide(tp, tp + fp, out=np.zeros_like(tp), where=(tp + fp) > 0)
        r = np.divide(tp, tp + fn, out=np.zeros_like(tp), where=(tp + fn) > 0)
        f = np.divide(2 * p * r, p + r, out=np.zeros_like(tp), where=(p + r) > 0)
        return p, r, f

    p, r, f = prf(tp, fp, fn)
    mp, mr, mf = prf(np.array([tp.sum()]), np.array([fp.sum()]), np.array([fn.sum()]))
    # Macro averages over labels with at least one true example, as multiclass()
    # averages over the classes present.
    present = (tp + fn) > 0
    return {
        "micro_precision": float(mp[0]),
        "micro_recall": float(mr[0]),
        "micro_f1": float(mf[0]),
        "macro_precision": float(p[present].mean()),
        "macro_recall": float(r[present].mean()),
        "macro_f1": float(f[present].mean()),
        "labels_per_row": float(Yhat.sum(axis=1).mean()),
        "precision": p,
        "recall": r,
        "f1": f,
    }
