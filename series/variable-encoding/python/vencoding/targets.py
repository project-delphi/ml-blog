"""Output-side encodings: softmax/one-hot, sigmoid/multilabel, smoothing."""

from __future__ import annotations

import numpy as np


def softmax(z: np.ndarray) -> np.ndarray:
    z = np.asarray(z, float)
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.asarray(z, float)))


def smooth_onehot(y: np.ndarray, eps: float = 0.0) -> np.ndarray:
    y = np.asarray(y, float)
    k = y.shape[-1]
    return (1 - eps) * y + eps / k


def softmax_ce(logits: np.ndarray, y: np.ndarray, eps: float = 0.0) -> float:
    p = softmax(logits)
    t = smooth_onehot(y, eps)
    return float(-np.sum(t * np.log(np.clip(p, 1e-12, None))))


def softmax_grad(logits: np.ndarray, y: np.ndarray, eps: float = 0.0) -> np.ndarray:
    return softmax(logits) - smooth_onehot(y, eps)


def binary_ce(logits: np.ndarray, y: np.ndarray) -> float:
    p = sigmoid(logits)
    return float(
        -np.sum(
            y * np.log(np.clip(p, 1e-12, None))
            + (1 - y) * np.log(np.clip(1 - p, 1e-12, None))
        )
    )


def binary_grad(logits: np.ndarray, y: np.ndarray) -> np.ndarray:
    return sigmoid(logits) - y


def multilabel_prevalence(Y) -> np.ndarray:
    return np.asarray(Y, float).mean(axis=0)


def label_cooccurrence(Y) -> np.ndarray:
    Y = np.asarray(Y, float)
    return (Y.T @ Y) / len(Y)
