"""Feature hashing and learned entity embeddings."""

from __future__ import annotations

import zlib

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler


def _digest(value: str, salt: str = "") -> int:
    return zlib.crc32(f"{salt}:{value}".encode())


def hash_bucket(value: str, m: int, salt: str = "") -> tuple[int, int]:
    """Signed hashing trick: returns (bucket, sign)."""
    bucket = _digest(value, salt) % m
    sign = 1 if _digest(value, salt + ":sign") % 2 == 0 else -1
    return bucket, sign


def hash_matrix(values, m: int, salt: str = "") -> np.ndarray:
    out = np.zeros((len(values), m))
    for i, v in enumerate(values):
        j, s = hash_bucket(str(v), m, salt)
        out[i, j] += s
    return out


def collision_table(values, m: int, salt: str = "") -> pd.DataFrame:
    buckets = [hash_bucket(str(v), m, salt)[0] for v in values]
    tab = pd.Series(buckets).value_counts().sort_index()
    return pd.DataFrame({"bucket": tab.index, "count": tab.to_numpy()})


def collision_summary(values, m: int, salt: str = "") -> dict:
    vals = pd.Series([str(v) for v in values]).drop_duplicates()
    buckets = np.array([hash_bucket(v, m, salt)[0] for v in vals])
    counts = np.bincount(buckets, minlength=m)
    pairs = len(vals) * (len(vals) - 1) / 2
    colliding = sum(c * (c - 1) / 2 for c in counts)
    return {
        "m": m,
        "distinct": len(vals),
        "occupied": int((counts > 0).sum()),
        "collision_pairs": float(colliding),
        "collision_rate": float(colliding / pairs) if pairs else 0.0,
        "max_bucket": int(counts.max()),
        "expected_pairs": float(pairs / m),
    }


def cv_auc_hash(
    df: pd.DataFrame,
    cat: str,
    num: list[str],
    y: str,
    m: int,
    folds: int = 5,
    seed: int = 0,
) -> float:
    parts = [hash_matrix(df[cat].astype(str), m)]
    if num:
        parts.append(StandardScaler().fit_transform(df[num]))
    X = np.column_stack(parts)
    yy = df[y].to_numpy()
    scores = []
    for tr, va in StratifiedKFold(folds, shuffle=True, random_state=seed).split(X, yy):
        model = LogisticRegression(max_iter=2000)
        model.fit(X[tr], yy[tr])
        scores.append(roc_auc_score(yy[va], model.predict_proba(X[va])[:, 1]))
    return float(np.mean(scores))


def cv_auc_onehot(
    df: pd.DataFrame, cat: str, num: list[str], y: str, folds: int = 5, seed: int = 0
) -> float:
    parts = [pd.get_dummies(df[cat], drop_first=True).to_numpy(float)]
    if num:
        parts.append(StandardScaler().fit_transform(df[num]))
    X = np.column_stack(parts)
    yy = df[y].to_numpy()
    scores = []
    for tr, va in StratifiedKFold(folds, shuffle=True, random_state=seed).split(X, yy):
        model = LogisticRegression(max_iter=2000)
        model.fit(X[tr], yy[tr])
        scores.append(roc_auc_score(yy[va], model.predict_proba(X[va])[:, 1]))
    return float(np.mean(scores))


def train_embeddings(
    df: pd.DataFrame,
    cats: list[str],
    nums: list[str],
    y: str,
    dims: dict[str, int] | None = None,
    epochs: int = 12,
    seed: int = 0,
    embed_lr: float = 0.02,
):
    """Train a small entity-embedding classifier and return it with history."""
    import torch
    from torch import nn

    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    dims = dims or {c: min(8, max(2, int(round(df[c].nunique() ** 0.5)))) for c in cats}
    levels = {c: sorted(df[c].astype(str).unique()) for c in cats}
    codes = {c: {v: i for i, v in enumerate(levels[c])} for c in cats}
    cat_idx = {
        c: torch.tensor(df[c].astype(str).map(codes[c]).to_numpy(), dtype=torch.long)
        for c in cats
    }
    Xn = StandardScaler().fit_transform(df[nums]).astype("float32")
    Xn = torch.tensor(Xn)
    yy = torch.tensor(df[y].to_numpy(), dtype=torch.float32)

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.embs = nn.ModuleDict(
                {c: nn.Embedding(len(levels[c]), dims[c]) for c in cats}
            )
            width = sum(dims.values()) + len(nums)
            self.mlp = nn.Sequential(nn.Linear(width, 32), nn.ReLU(), nn.Linear(32, 1))

        def forward(self):
            parts = [self.embs[c](cat_idx[c]) for c in cats] + [Xn]
            return self.mlp(torch.cat(parts, dim=1)).squeeze(1)

    model = Net()
    opt = torch.optim.Adam(model.parameters(), lr=embed_lr)
    loss_fn = nn.BCEWithLogitsLoss()
    idx = np.arange(len(df))
    history = []
    for epoch in range(epochs):
        rng.shuffle(idx)
        for start in range(0, len(idx), 512):
            batch = torch.tensor(idx[start : start + 512])
            opt.zero_grad()
            loss = loss_fn(model()[batch], yy[batch])
            loss.backward()
            opt.step()
        with torch.no_grad():
            p = torch.sigmoid(model())
            history.append(
                {
                    "epoch": epoch + 1,
                    "loss": float(loss_fn(model(), yy)),
                    "auc": float(roc_auc_score(yy.numpy(), p.numpy())),
                }
            )
    with torch.no_grad():
        emb = {c: model.embs[c].weight.detach().numpy().copy() for c in cats}
    return model, emb, history, levels


def embedding_projection(
    emb: np.ndarray, names: list[str], rate: pd.Series | None = None
):
    coords = PCA(n_components=2, random_state=0).fit_transform(emb)
    out = pd.DataFrame({"x": coords[:, 0], "y": coords[:, 1], "level": names})
    if rate is not None:
        out["rate"] = out["level"].map(rate).to_numpy()
    return out


def train_embeddings_split(
    df: pd.DataFrame,
    cats: list[str],
    nums: list[str],
    y: str,
    test_size: float = 0.2,
    epochs: int = 15,
    seed: int = 0,
    hidden: int = 64,
    lr: float = 0.01,
    batch: int = 512,
):
    """Train entity embeddings on a stratified holdout and report test AUC.

    Returns the embedding matrices, the level order, the per-epoch history and
    the held-out AUC.  The scaler is fit on the training rows only.
    """
    import torch
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler
    from torch import nn

    train, test = train_test_split(
        df, test_size=test_size, stratify=df[y], random_state=seed
    )
    levels = {c: sorted(df[c].astype(str).unique()) for c in cats}
    codes = {c: {v: i for i, v in enumerate(levels[c])} for c in cats}
    itr = {
        c: torch.tensor(train[c].astype(str).map(codes[c]).to_numpy(), dtype=torch.long)
        for c in cats
    }
    ite = {
        c: torch.tensor(test[c].astype(str).map(codes[c]).to_numpy(), dtype=torch.long)
        for c in cats
    }
    scaler = StandardScaler().fit(train[nums])
    xtr = torch.tensor(scaler.transform(train[nums]).astype("float32"))
    xte = torch.tensor(scaler.transform(test[nums]).astype("float32"))
    ytr = torch.tensor(train[y].to_numpy(), dtype=torch.float32)
    yte = torch.tensor(test[y].to_numpy(), dtype=torch.float32)
    dims = {c: min(8, max(2, int(round(len(levels[c]) ** 0.5)))) for c in cats}

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.embs = nn.ModuleDict(
                {c: nn.Embedding(len(levels[c]), dims[c]) for c in cats}
            )
            width = sum(dims.values()) + len(nums)
            self.mlp = nn.Sequential(
                nn.Linear(width, hidden), nn.ReLU(), nn.Linear(hidden, 1)
            )

        def forward(self, idx, x):
            parts = [self.embs[c](idx[c]) for c in cats] + [x]
            return self.mlp(torch.cat(parts, dim=1)).squeeze(1)

    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = Net()
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.BCEWithLogitsLoss()
    history = []
    for epoch in range(epochs):
        model.train()
        order = rng.permutation(len(train))
        for start in range(0, len(train), batch):
            b = order[start : start + batch]
            opt.zero_grad()
            loss = loss_fn(model({c: itr[c][b] for c in cats}, xtr[b]), ytr[b])
            loss.backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            ptr = torch.sigmoid(model(itr, xtr)).numpy()
            pte = torch.sigmoid(model(ite, xte)).numpy()
            history.append(
                {
                    "epoch": epoch + 1,
                    "train_auc": float(roc_auc_score(ytr.numpy(), ptr)),
                    "test_auc": float(roc_auc_score(yte.numpy(), pte)),
                    "test_loss": float(loss_fn(model(ite, xte), yte)),
                }
            )
    with torch.no_grad():
        emb = {c: model.embs[c].weight.detach().numpy().copy() for c in cats}
    return {
        "emb": emb,
        "levels": levels,
        "history": history,
        "test_auc": history[-1]["test_auc"],
        "train_auc": history[-1]["train_auc"],
        "n_train": len(train),
        "n_test": len(test),
    }
