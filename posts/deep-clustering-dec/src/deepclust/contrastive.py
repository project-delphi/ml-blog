"""Contrastive clustering: SimCLR, SCAN (Van Gansbeke et al. 2020), CC (Li et al. 2021).

Images are 28x28 greyscale, so the backbone is a small CNN, not the ResNet-18/34 of
the papers, and augmentations run batched on the GPU: a random affine (zoom, shift,
rotation, shear) standing in for random-resized-crop, a horizontal flip for
Fashion-MNIST only (a flipped digit is a different glyph), brightness/contrast
jitter, and a random erased square.
"""

from __future__ import annotations

import math

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

from . import metrics
from .dec import seed_all


# --------------------------------------------------------------- augmentation
def augment(
    x: torch.Tensor, flip: bool, gen: torch.Generator | None = None
) -> torch.Tensor:
    """x: (n, 1, 28, 28) in [0, 1]. Each image gets its own random transform."""
    n, dev = x.shape[0], x.device

    def U(lo, hi, size=(n,)):
        return torch.rand(size, generator=gen).to(dev) * (hi - lo) + lo

    s = U(0.75, 1.25)
    ang = U(-20, 20) * math.pi / 180
    sh = U(-0.2, 0.2)
    tx, ty = U(-0.15, 0.15), U(-0.15, 0.15)
    cos, sin = torch.cos(ang), torch.sin(ang)
    sx = torch.where(U(0, 1) < 0.5, -1.0, 1.0) if flip else torch.ones(n, device=dev)
    theta = torch.zeros(n, 2, 3, device=dev)
    theta[:, 0, 0] = cos / s * sx
    theta[:, 0, 1] = (-sin + sh) / s
    theta[:, 1, 0] = sin / s * sx
    theta[:, 1, 1] = cos / s
    theta[:, 0, 2], theta[:, 1, 2] = tx, ty
    grid = F.affine_grid(theta, x.shape, align_corners=False)
    out = F.grid_sample(x, grid, align_corners=False, padding_mode="zeros")
    a, b = U(0.6, 1.4), U(-0.2, 0.2)
    jit = U(0, 1) < 0.8
    out = torch.where(
        jit[:, None, None, None],
        (a[:, None, None, None] * out + b[:, None, None, None]),
        out,
    )
    # tx, ty are in affine_grid's [-1, 1] coordinates: 0.15 shifts 7.5% of the width.
    # random erase with probability 0.5: an odd square of side 7-13 px (2 * (side // 2) + 1)
    side = torch.randint(6, 13, (n,), generator=gen).to(dev)
    cx = torch.randint(0, 28, (n,), generator=gen).to(dev)
    cy = torch.randint(0, 28, (n,), generator=gen).to(dev)
    ar = torch.arange(28, device=dev)
    mx = (ar[None] - cx[:, None]).abs() <= side[:, None] // 2
    my = (ar[None] - cy[:, None]).abs() <= side[:, None] // 2
    er = (my[:, :, None] & mx[:, None, :]) & (U(0, 1) < 0.5)[:, None, None]
    out = out.masked_fill(er[:, None], 0.0)
    return out.clamp(0, 1)


# ------------------------------------------------------------------ networks
def conv(a, b):
    return nn.Sequential(
        nn.Conv2d(a, b, 3, padding=1, bias=False),
        nn.BatchNorm2d(b),
        nn.ReLU(inplace=True),
    )


class Backbone(nn.Module):
    """Five 3x3 conv layers, 28 -> 14 -> 7 -> global pool, 256 features."""

    out_dim = 256

    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            conv(1, 32),
            conv(32, 32),
            nn.MaxPool2d(2),
            conv(32, 64),
            conv(64, 64),
            nn.MaxPool2d(2),
            conv(64, 256),
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
        )

    def forward(self, x):
        return self.net(x)


def head(d_in, d_out, hidden=256):
    return nn.Sequential(
        nn.Linear(d_in, hidden), nn.ReLU(inplace=True), nn.Linear(hidden, d_out)
    )


def nt_xent(a: torch.Tensor, b: torch.Tensor, tau: float) -> torch.Tensor:
    """SimCLR's loss: row i of ``a`` and row i of ``b`` are a positive pair; every
    other row of either matrix is a negative. Rows are L2-normalised here.
    """
    n = a.shape[0]
    z = F.normalize(torch.cat([a, b]).float(), dim=1)
    sim = z @ z.T / tau
    sim.fill_diagonal_(float("-inf"))
    target = torch.cat([torch.arange(n, 2 * n), torch.arange(0, n)]).to(a.device)
    return F.cross_entropy(sim, target)


def entropy(p: torch.Tensor) -> torch.Tensor:
    return -(p * p.clamp_min(1e-12).log()).sum()


# ------------------------------------------------------------------ training
def _batches(n, bs, gen, dev):
    perm = torch.randperm(n, generator=gen).to(dev)
    for i in range(0, n - bs + 1, bs):  # drop the ragged last batch
        yield perm[i : i + bs]


@torch.no_grad()
def features(backbone: nn.Module, X: torch.Tensor, bs: int = 2048) -> torch.Tensor:
    backbone.eval()
    return torch.cat([backbone(X[i : i + bs]) for i in range(0, len(X), bs)])


def train_simclr(
    X, flip: bool, seed: int, epochs: int, bs: int = 512, tau: float = 0.5, log=None
):
    """Instance discrimination only: the first stage of SCAN."""
    seed_all(seed)
    dev = X.device
    bb, proj = Backbone().to(dev), head(Backbone.out_dim, 128).to(dev)
    opt = torch.optim.Adam(list(bb.parameters()) + list(proj.parameters()), lr=3e-4)
    gen = torch.Generator().manual_seed(seed)
    hist = []
    for ep in range(epochs):
        bb.train(), proj.train()
        tot, cnt = 0.0, 0
        for idx in _batches(len(X), bs, gen, dev):
            x = X[idx]
            loss = nt_xent(
                proj(bb(augment(x, flip, gen))), proj(bb(augment(x, flip, gen))), tau
            )
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot, cnt = tot + loss.item(), cnt + 1
        hist.append(tot / cnt)
        if log:
            log(f"  simclr epoch {ep:3d}  loss {hist[-1]:.4f}")
    return bb, hist


def mine_neighbours(F_: torch.Tensor, k: int = 20) -> torch.Tensor:
    """Indices of each point's k nearest neighbours by cosine similarity."""
    Fn = F.normalize(F_, dim=1)
    out = []
    for i in range(0, len(Fn), 2048):
        sim = Fn[i : i + 2048] @ Fn.T
        out.append(sim.topk(k + 1, dim=1).indices[:, 1:])
    return torch.cat(out)


def train_scan(
    X,
    y,
    bb,
    flip: bool,
    k: int,
    seed: int,
    epochs: int,
    n_neighbours: int = 20,
    n_heads: int = 5,
    entropy_weight: float = 5.0,
    bs: int = 512,
    log=None,
):
    """SCAN's clustering step: make each image and a mined neighbour agree on a
    cluster, while keeping the batch's average assignment spread over all clusters.
    Several heads train at once and the one with the lowest loss is kept, a choice
    that uses no labels.
    """
    seed_all(seed)
    dev = X.device
    nbrs = mine_neighbours(features(bb, X), n_neighbours)
    purity = float(
        (torch.tensor(y, device=dev)[nbrs] == torch.tensor(y, device=dev)[:, None])
        .float()
        .mean()
    )
    heads = nn.ModuleList([nn.Linear(Backbone.out_dim, k) for _ in range(n_heads)]).to(
        dev
    )
    opt = torch.optim.Adam(
        [
            {"params": bb.parameters(), "lr": 1e-4},
            {"params": heads.parameters(), "lr": 1e-4},
        ],
        weight_decay=1e-4,
    )
    gen = torch.Generator().manual_seed(seed)
    hist = []
    for ep in range(epochs):
        bb.train()
        tot = torch.zeros(n_heads)
        cnt = 0
        for idx in _batches(len(X), bs, gen, dev):
            pick = torch.randint(0, n_neighbours, (len(idx),), generator=gen).to(dev)
            nb = nbrs[idx, pick]
            fa = bb(augment(X[idx], flip, gen))
            fn = bb(augment(X[nb], flip, gen))
            loss = 0.0
            for h_i, h in enumerate(heads):
                pa, pn = torch.softmax(h(fa), 1), torch.softmax(h(fn), 1)
                cons = -torch.log((pa * pn).sum(1).clamp_min(1e-7)).mean()
                ent = entropy(pa.mean(0))
                l_h = cons - entropy_weight * ent
                tot[h_i] += l_h.item()
                loss = loss + l_h
            opt.zero_grad()
            loss.backward()
            opt.step()
            cnt += 1
        hist.append((tot / cnt).tolist())
        if log:
            log(f"  scan epoch {ep:3d}  best-head loss {min(hist[-1]):.4f}")
    best = int(np.argmin(hist[-1]))
    with torch.no_grad():
        Fx = features(bb, X)
        pred = heads[best](Fx).argmax(1).cpu().numpy()
    return {
        "pred": pred,
        "final": metrics.scores(y, pred),
        "history": hist,
        "best_head": best,
        "neighbour_purity": purity,
    }


class CCNet(nn.Module):
    def __init__(self, k: int):
        super().__init__()
        self.backbone = Backbone()
        self.instance = head(Backbone.out_dim, 128)
        self.cluster = nn.Sequential(head(Backbone.out_dim, k), nn.Softmax(dim=1))

    def forward(self, x):
        h = self.backbone(x)
        return self.instance(h), self.cluster(h)


def cc_loss(za, zb, ca, cb, tau_i=0.5, tau_c=1.0):
    """CC: instance-level NT-Xent on the rows of the projection, cluster-level
    NT-Xent on the *columns* of the soft-assignment matrix, minus the entropy of
    the cluster-size distribution so no column empties.
    """
    li = nt_xent(za, zb, tau_i)
    lc = nt_xent(ca.T, cb.T, tau_c)
    pa, pb = ca.sum(0) / ca.sum(), cb.sum(0) / cb.sum()
    h = math.log(ca.shape[1]) - entropy(pa) + math.log(cb.shape[1]) - entropy(pb)
    return li, lc + h


def train_cc(
    X,
    y,
    flip: bool,
    k: int,
    seed: int,
    epochs: int,
    bs: int = 512,
    probe_idx: np.ndarray | None = None,
    snap_epochs=(0, 1, 2, 3, 5, 8, 12, 20, 30, 40, 50),
    log=None,
):
    seed_all(seed)
    dev = X.device
    net = CCNet(k).to(dev)
    opt = torch.optim.Adam(net.parameters(), lr=3e-4)
    gen = torch.Generator().manual_seed(seed)
    hist, snaps = [], []
    if probe_idx is not None:
        pg = torch.Generator().manual_seed(1234)
        xp = X[torch.as_tensor(probe_idx, device=dev)]
        va, vb = augment(xp, flip, pg), augment(xp, flip, pg)

    @torch.no_grad()
    def snap(ep):
        net.eval()
        za, ca = net(va)
        zb, cb = net(vb)
        za, zb = F.normalize(za, dim=1), F.normalize(zb, dim=1)
        can, cbn = F.normalize(ca.T, dim=1), F.normalize(cb.T, dim=1)
        snaps.append(
            {
                "epoch": ep,
                "ca": ca.cpu().numpy(),
                "cb": cb.cpu().numpy(),
                "inst_sim": (za @ zb.T).cpu().numpy(),
                "clus_sim": (can @ cbn.T).cpu().numpy(),
            }
        )

    @torch.no_grad()
    def evaluate():
        net.eval()
        pred = torch.cat(
            [net(X[i : i + 2048])[1].argmax(1) for i in range(0, len(X), 2048)]
        )
        return pred.cpu().numpy()

    if probe_idx is not None and 0 in snap_epochs:
        snap(0)
    for ep in range(1, epochs + 1):
        net.train()
        ti, tc, cnt = 0.0, 0.0, 0
        for idx in _batches(len(X), bs, gen, dev):
            x = X[idx]
            za, ca = net(augment(x, flip, gen))
            zb, cb = net(augment(x, flip, gen))
            li, lc = cc_loss(za, zb, ca, cb)
            opt.zero_grad()
            (li + lc).backward()
            opt.step()
            ti, tc, cnt = ti + li.item(), tc + lc.item(), cnt + 1
        row = {"epoch": ep, "inst_loss": ti / cnt, "clus_loss": tc / cnt}
        if ep % 10 == 0 or ep == epochs or ep in snap_epochs:
            row.update(metrics.scores(y, evaluate()))
        hist.append(row)
        if probe_idx is not None and ep in snap_epochs:
            snap(ep)
        if log:
            log(
                f"  cc epoch {ep:3d}  inst {row['inst_loss']:.3f} clus {row['clus_loss']:.3f}"
                + (f"  acc {row['acc']:.3f}" if "acc" in row else "")
            )
    pred = evaluate()
    return {
        "pred": pred,
        "final": metrics.scores(y, pred),
        "history": hist,
        "snaps": snaps,
        "net": net,
    }
