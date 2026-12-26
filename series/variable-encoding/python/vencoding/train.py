"""Training loops that record what happens epoch by epoch.

The posts compare encodings by training the same model on each one and
watching three things: the loss curves, how many passes the model needs, and
the scorecard on held-out rows. ``fit_net`` trains a PyTorch model with Adam
and logs train and validation loss after every epoch; ``fit_gbdt`` does the
same for scikit-learn's histogram gradient boosting, one boosting round at a
time.
"""

from __future__ import annotations

import time

import numpy as np
import torch
from torch import nn

from . import metrics

torch.set_num_threads(4)


def split(n: int, y: np.ndarray, seed: int, fractions=(0.6, 0.2, 0.2)):
    """Stratified train/validation/test indices for one seed."""
    from sklearn.model_selection import train_test_split

    idx = np.arange(n)
    train, rest = train_test_split(
        idx, train_size=fractions[0], stratify=y, random_state=seed
    )
    val_share = fractions[1] / (fractions[1] + fractions[2])
    val, test = train_test_split(
        rest, train_size=val_share, stratify=y[rest], random_state=seed
    )
    return train, val, test


def logistic(d_in: int, d_out: int = 1) -> nn.Module:
    return nn.Linear(d_in, d_out)


def mlp(d_in: int, d_out: int = 1, hidden=(64, 32)) -> nn.Module:
    layers, d = [], d_in
    for h in hidden:
        layers += [nn.Linear(d, h), nn.ReLU()]
        d = h
    layers.append(nn.Linear(d, d_out))
    return nn.Sequential(*layers)


class EmbedNet(nn.Module):
    """Learned embeddings for the many-level columns, joined to the dense columns.

    Each many-level column gets a table of ``dim`` numbers per level
    (``nn.Embedding``), indexed by :class:`~vencoding.encoders.Codes`. Row 0 of
    each table stands for a level the training rows never had; no training row
    reaches it, so it is held at zeros (``padding_idx=0``) rather than left at
    its random start, and an unseen level adds nothing to the input. The looked-up
    rows are joined to the dense columns and fed to a linear layer
    (``hidden=()``, a logistic regression) or an MLP.
    """

    def __init__(self, sizes, dim: int, d_dense: int, hidden=()):
        super().__init__()
        self.tables = nn.ModuleList(nn.Embedding(k, dim, padding_idx=0) for k in sizes)
        self.head = mlp(dim * len(sizes) + d_dense, 1, hidden)

    def forward(self, codes, dense):
        parts = [t(codes[:, i]) for i, t in enumerate(self.tables)]
        return self.head(torch.cat(parts + [dense], dim=1))


def _batches(n, batch, gen):
    order = torch.randperm(n, generator=gen)
    for i in range(0, n, batch):
        yield order[i : i + batch]


def fit_net(
    model: nn.Module,
    Xtr,
    ytr,
    Xva,
    yva,
    *,
    loss: str = "bce",
    epochs: int = 30,
    lr: float = 1e-3,
    batch: int = 256,
    seed: int = 0,
    score=None,
    best: str | None = None,
):
    """Train with Adam; return (history, model).

    ``loss`` is ``bce`` (binary, one logit), ``ce`` (multiclass, one logit per
    class), or a callable ``f(logits, y) -> scalar``. ``score(y, out)`` turns
    validation outputs into a dict of metrics logged each epoch; ``out`` is
    the model's raw output as a NumPy array. ``best`` names one of those
    metrics where lower is better, a loss or an error such as ``val_rmse``:
    the model returned is then the one from the epoch where it was lowest,
    not the last one (early stopping, judged after the fact).
    """
    if best is not None and not best.endswith(("loss", "rmse", "mae")):
        raise ValueError(
            f"best={best!r}: name a loss or an error, where lower is better"
        )
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    for m in model.modules():
        if isinstance(m, (nn.Linear, nn.Embedding)):
            m.reset_parameters()
    Xtr_t = [torch.as_tensor(np.asarray(a), dtype=_dtype(a)) for a in _tup(Xtr)]
    Xva_t = [torch.as_tensor(np.asarray(a), dtype=_dtype(a)) for a in _tup(Xva)]
    if loss == "bce":
        ytr_t = torch.as_tensor(np.asarray(ytr), dtype=torch.float32)
        yva_t = torch.as_tensor(np.asarray(yva), dtype=torch.float32)
        crit = nn.BCEWithLogitsLoss()

        def loss_fn(o, t):
            return crit(o.squeeze(-1), t)
    elif loss == "ce":
        ytr_t = torch.as_tensor(np.asarray(ytr), dtype=torch.long)
        yva_t = torch.as_tensor(np.asarray(yva), dtype=torch.long)
        loss_fn = nn.CrossEntropyLoss()
    else:
        ytr_t = torch.as_tensor(np.asarray(ytr), dtype=torch.float32)
        yva_t = torch.as_tensor(np.asarray(yva), dtype=torch.float32)
        loss_fn = loss
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    n = len(ytr_t)
    history = []
    best_value, best_state = np.inf, None
    start = time.perf_counter()
    for epoch in range(epochs + 1):
        if epoch > 0:
            model.train()
            for b in _batches(n, batch, gen):
                opt.zero_grad()
                out = model(*[x[b] for x in Xtr_t])
                value = loss_fn(out, ytr_t[b])
                value.backward()
                opt.step()
        model.eval()
        with torch.no_grad():
            out_tr = model(*Xtr_t)
            out_va = model(*Xva_t)
            row = {
                "epoch": epoch,
                "train_loss": float(loss_fn(out_tr, ytr_t)),
                "val_loss": float(loss_fn(out_va, yva_t)),
                "seconds": time.perf_counter() - start,
            }
        if score is not None:
            row.update(score(np.asarray(yva), out_va.numpy()))
        history.append(row)
        if best is not None and row[best] < best_value:
            best_value = row[best]
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
    if best is not None and best_state is None:
        raise RuntimeError(f"best={best!r} was never finite: no epoch to restore")
    if best_state is not None:
        model.load_state_dict(best_state)
    return history, model


def predict(model: nn.Module, X) -> np.ndarray:
    model.eval()
    with torch.no_grad():
        Xt = [torch.as_tensor(np.asarray(a), dtype=_dtype(a)) for a in _tup(X)]
        return model(*Xt).numpy()


def fit_gbdt(Xtr, ytr, Xva, yva, *, rounds: int = 200, seed: int = 0, score=None):
    """Histogram gradient boosting; log loss and metrics after every round."""
    from sklearn.ensemble import HistGradientBoostingClassifier

    start = time.perf_counter()
    model = HistGradientBoostingClassifier(
        max_iter=rounds, learning_rate=0.1, early_stopping=False, random_state=seed
    ).fit(Xtr, ytr)
    elapsed = time.perf_counter() - start
    history = []
    stages = zip(model.staged_predict_proba(Xtr), model.staged_predict_proba(Xva))
    for r, (ptr, pva) in enumerate(stages, start=1):
        row = {
            "epoch": r,
            "train_loss": _logloss(ytr, ptr[:, 1]),
            "val_loss": _logloss(yva, pva[:, 1]),
            "seconds": elapsed * r / rounds,
        }
        if score is not None:
            row.update(score(np.asarray(yva), pva[:, 1]))
        history.append(row)
    return history, model


def binary_score_logits(y, out):
    """Per-epoch validation metrics for a network that outputs one logit."""
    return binary_score_probs(y, sigmoid(np.asarray(out).reshape(-1)))


def binary_score_probs(y, p):
    """Per-epoch validation metrics from probabilities of class 1."""
    s = metrics.binary(y, np.asarray(p).reshape(-1))
    return {k: s[k] for k in ("accuracy", "precision", "recall", "f1")}


def sigmoid(z):
    return 1 / (1 + np.exp(-np.asarray(z, float)))


def _logloss(y, p):
    p = np.clip(p, 1e-7, 1 - 1e-7)
    y = np.asarray(y)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def _tup(X):
    return X if isinstance(X, (tuple, list)) else (X,)


def _dtype(a):
    return (
        torch.long if np.issubdtype(np.asarray(a).dtype, np.integer) else torch.float32
    )
