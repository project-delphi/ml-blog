"""Autoencoder pretraining, DEC (Xie et al. 2016) and IDEC (Guo et al. 2017).

DEC and IDEC share one code path: IDEC is DEC with the decoder kept and its
reconstruction loss added, weighted by ``gamma``. ``gamma = 0`` is DEC.
"""

from __future__ import annotations

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.cluster import KMeans
from torch import nn

from . import metrics


def device() -> torch.device:
    return torch.device("mps" if torch.backends.mps.is_available() else "cpu")


def seed_all(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


def mlp(dims: list[int], last_linear: bool = True) -> nn.Sequential:
    layers: list[nn.Module] = []
    for i, (a, b) in enumerate(zip(dims[:-1], dims[1:])):
        layers.append(nn.Linear(a, b))
        if i < len(dims) - 2 or not last_linear:
            layers.append(nn.ReLU())
    return nn.Sequential(*layers)


class AutoEncoder(nn.Module):
    """The d-500-500-2000-10 stack of the DEC paper, mirrored for the decoder."""

    def __init__(self, d_in: int, d_z: int = 10, hidden=(500, 500, 2000)):
        super().__init__()
        self.encoder = mlp([d_in, *hidden, d_z])
        self.decoder = mlp([d_z, *reversed(hidden), d_in])

    def forward(self, x):
        z = self.encoder(x)
        return z, self.decoder(z)


def recon_loss(logits_or_xhat, x, kind: str) -> torch.Tensor:
    """Per-sample reconstruction loss, summed over features, averaged over the batch.

    ``bernoulli`` (images): the decoder outputs logits and pixels in [0, 1] are
    Bernoulli means. ``gaussian`` (standardised embeddings): squared error.
    """
    if kind == "bernoulli":
        per = F.binary_cross_entropy_with_logits(logits_or_xhat, x, reduction="none")
    else:
        per = 0.5 * (logits_or_xhat - x) ** 2
    return per.sum(dim=1).mean()


@torch.no_grad()
def encode(model: nn.Module, X: torch.Tensor, bs: int = 4096) -> torch.Tensor:
    model.eval()
    return torch.cat([model.encoder(X[i : i + bs]) for i in range(0, len(X), bs)])


def pretrain_ae(
    X: torch.Tensor, kind: str, seed: int, epochs: int = 100, bs: int = 256, log=None
) -> tuple[AutoEncoder, list[float]]:
    seed_all(seed)
    dev = X.device
    ae = AutoEncoder(X.shape[1]).to(dev)
    opt = torch.optim.Adam(ae.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.StepLR(
        opt, step_size=max(epochs // 3, 1), gamma=0.3
    )
    n, hist = len(X), []
    g = torch.Generator().manual_seed(seed)
    for ep in range(epochs):
        ae.train()
        perm = torch.randperm(n, generator=g).to(dev)
        tot = 0.0
        for i in range(0, n, bs):
            xb = X[perm[i : i + bs]]
            _, out = ae(xb)
            loss = recon_loss(out, xb, kind)
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += loss.item() * len(xb)
        sched.step()
        hist.append(tot / n)
        if log and (ep % 10 == 0 or ep == epochs - 1):
            log(f"  ae epoch {ep:3d}  recon {hist[-1]:.4f}")
    return ae, hist


def soft_assign(z: torch.Tensor, mu: torch.Tensor, alpha: float = 1.0) -> torch.Tensor:
    """DEC's q_ij: a Student's t kernel between z_i and centroid mu_j, row-normalised."""
    d2 = torch.cdist(z, mu).pow(2)
    q = (1.0 + d2 / alpha).pow(-(alpha + 1.0) / 2.0)
    return q / q.sum(dim=1, keepdim=True)


def target_distribution(q: torch.Tensor) -> torch.Tensor:
    """DEC's p_ij = (q_ij^2 / f_j) / sum_j'(...), with f_j = sum_i q_ij."""
    w = q.pow(2) / q.sum(dim=0)
    return w / w.sum(dim=1, keepdim=True)


def run_dec(
    X: torch.Tensor,
    y: np.ndarray,
    ae: AutoEncoder,
    k: int,
    seed: int,
    kind: str,
    gamma: float = 0.0,
    optimizer: str = "sgd",
    bs: int = 256,
    update_interval: int = 140,
    tol: float = 0.001,
    max_iter: int = 20000,
    snap_idx: np.ndarray | None = None,
    X_ref_knn: np.ndarray | None = None,
    log=None,
) -> dict:
    """DEC (gamma = 0) or IDEC (gamma > 0), starting from a pretrained ``ae``.

    Every ``update_interval`` iterations the target P is recomputed on the full
    data set, the run is scored, and (for ``snap_idx``) the latent codes and
    centroids are recorded for the widget. Stops when fewer than ``tol`` of the
    points change cluster between two target updates.
    """
    seed_all(seed)
    dev = X.device
    Z0 = encode(ae, X).cpu().numpy()
    km = KMeans(k, n_init=20, random_state=seed).fit(Z0)
    mu = nn.Parameter(
        torch.tensor(km.cluster_centers_, dtype=torch.float32, device=dev)
    )
    params = list(ae.encoder.parameters()) + [mu]
    if gamma > 0:
        params += list(ae.decoder.parameters())
    # DEC paper: SGD(0.01, momentum 0.9). IDEC paper: Adam(1e-3). Under SGD the
    # gamma = 0.1 clustering term barely moves IDEC before the 0.1% stopping rule fires.
    if optimizer == "sgd":
        opt = torch.optim.SGD(params, lr=0.01, momentum=0.9)
    else:
        opt = torch.optim.Adam(params, lr=1e-3)

    n = len(X)
    g = torch.Generator().manual_seed(seed)
    pred_last = km.labels_.copy()
    history, snaps = [], []

    def checkpoint(it: int, P_full=None) -> tuple[np.ndarray, torch.Tensor]:
        with torch.no_grad():
            ae.eval()
            Z = encode(ae, X)
            q = soft_assign(Z, mu)
            pred = q.argmax(1).cpu().numpy()
            xr = torch.cat([ae.decoder(Z[i : i + 4096]) for i in range(0, n, 4096)])
            rec = recon_loss(xr, X, kind).item()
        row = {
            "iter": it,
            **metrics.scores(y, pred),
            "recon": rec,
            "kl": None
            if P_full is None
            else float(
                (P_full * (P_full.clamp_min(1e-12) / q.clamp_min(1e-12)).log())
                .sum(1)
                .mean()
            ),
        }
        if X_ref_knn is not None:
            sub = snap_idx if snap_idx is not None else np.arange(min(n, 3000))
            row["knn_overlap"] = metrics.neighbour_overlap(
                X_ref_knn, Z.cpu().numpy()[sub], k=10
            )
        history.append(row)
        if snap_idx is not None:
            snaps.append(
                {
                    "iter": it,
                    "z": Z.cpu().numpy()[snap_idx].astype(np.float32),
                    "mu": mu.detach().cpu().numpy().copy(),
                    "pred": pred[snap_idx].copy(),
                }
            )
        if log:
            log(
                f"  iter {it:5d}  acc {row['acc']:.3f} nmi {row['nmi']:.3f} recon {rec:.2f}"
            )
        return pred, q

    pred, q = checkpoint(0)
    P = target_distribution(q).detach()
    it, stop_reason = 0, "max_iter"
    perm = torch.randperm(n, generator=g).to(dev)
    pos = 0
    while it < max_iter:
        if it > 0 and it % update_interval == 0:
            pred, q = checkpoint(it, P)
            P = target_distribution(q).detach()
            delta = float((pred != pred_last).mean())
            pred_last = pred
            if delta < tol:
                stop_reason = f"delta {delta:.5f} < tol"
                break
        if pos >= n:
            perm, pos = torch.randperm(n, generator=g).to(dev), 0
        idx = perm[pos : pos + bs]
        pos += bs
        ae.train()
        xb = X[idx]
        z = ae.encoder(xb)
        qb = soft_assign(z, mu)
        loss = F.kl_div(qb.clamp_min(1e-12).log(), P[idx], reduction="batchmean")
        if gamma > 0:
            # IDEC weighs the clustering loss against a per-feature mean reconstruction.
            loss = gamma * loss + recon_loss(ae.decoder(z), xb, kind) / xb.shape[1]
        opt.zero_grad()
        loss.backward()
        opt.step()
        it += 1
    if history[-1]["iter"] != it:
        pred, q = checkpoint(it, P)
    return {
        "history": history,
        "final": {k_: history[-1][k_] for k_ in ("acc", "nmi", "ari")},
        "iters": it,
        "stop": stop_reason,
        "kmeans_init": metrics.scores(y, km.labels_),
        "snaps": snaps,
        "pred": pred,
    }
