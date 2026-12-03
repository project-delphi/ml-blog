"""Variational Deep Embedding (Jiang et al. 2017): a VAE whose prior is a Gaussian mixture.

Generative story: pick a cluster c ~ Cat(pi), draw z ~ N(mu_c, diag(var_c)), then
x ~ p(x | z) through the decoder. The encoder gives q(z | x) = N(m(x), diag(s(x)^2)),
and q(c | x) is approximated by the mixture posterior p(c | z), so the cluster
assignment needs no network of its own.
"""

from __future__ import annotations

import math

import numpy as np
import torch
from sklearn.mixture import GaussianMixture
from torch import nn

from . import metrics
from .dec import AutoEncoder, encode, recon_loss, seed_all

LOG2PI = math.log(2 * math.pi)


class VaDE(nn.Module):
    def __init__(self, ae: AutoEncoder, k: int, d_z: int = 10):
        super().__init__()
        enc = list(ae.encoder.children())
        self.body = nn.Sequential(*enc[:-1])  # d -> 2000, ReLU
        self.mu = enc[-1]  # 2000 -> d_z, from the pretrained encoder
        self.logvar = nn.Linear(self.mu.in_features, d_z)
        nn.init.zeros_(self.logvar.weight)
        nn.init.constant_(self.logvar.bias, -4.0)
        self.decoder = ae.decoder
        self.pi_logit = nn.Parameter(torch.zeros(k))
        self.mu_c = nn.Parameter(torch.zeros(k, d_z))
        self.logvar_c = nn.Parameter(torch.zeros(k, d_z))

    def encode(self, x):
        h = self.body(x)
        return self.mu(h), self.logvar(h)

    def log_pz_c(self, z):
        """Log pi_c + log N(z | mu_c, var_c), shape (n, k)."""
        var = self.logvar_c.exp()
        ll = -0.5 * (
            LOG2PI + self.logvar_c + (z[:, None, :] - self.mu_c) ** 2 / var
        ).sum(-1)
        return torch.log_softmax(self.pi_logit, 0) + ll

    def gamma(self, z):
        return torch.softmax(self.log_pz_c(z), dim=1)

    def elbo_terms(self, x, kind: str):
        """(reconstruction NLL, KL part) per batch; -ELBO is their sum."""
        m, lv = self.encode(x)
        z = m + torch.randn_like(m) * (0.5 * lv).exp()
        rec = recon_loss(self.decoder(z), x, kind)
        g = self.gamma(z)
        var_c = self.logvar_c.exp()
        # E_q[log p(z|c)] under q(z|x), averaged over q(c|x) = gamma
        e_log_pzc = -0.5 * (
            LOG2PI
            + self.logvar_c
            + (lv.exp()[:, None, :] + (m[:, None, :] - self.mu_c) ** 2) / var_c
        ).sum(-1)
        log_pi = torch.log_softmax(self.pi_logit, 0)
        kl = (
            -(g * e_log_pzc).sum(1)
            - (g * log_pi).sum(1)
            + (g * g.clamp_min(1e-10).log()).sum(1)
            - 0.5 * (1 + LOG2PI + lv).sum(1)
        )
        return rec, kl.mean()


def run_vade(
    X: torch.Tensor,
    y: np.ndarray,
    ae: AutoEncoder,
    k: int,
    seed: int,
    kind: str,
    epochs: int = 100,
    bs: int = 256,
    snap_idx: np.ndarray | None = None,
    snap_epochs=(0, 1, 2, 3, 5, 8, 12, 20, 30, 40, 50),
    log=None,
) -> dict:
    seed_all(seed)
    dev = X.device
    Z0 = encode(ae, X).cpu().numpy()
    gmm = GaussianMixture(k, covariance_type="diag", n_init=3, random_state=seed).fit(
        Z0
    )
    model = VaDE(ae, k).to(dev)
    with torch.no_grad():
        model.mu_c.copy_(torch.tensor(gmm.means_, dtype=torch.float32))
        model.logvar_c.copy_(
            torch.tensor(np.log(gmm.covariances_), dtype=torch.float32)
        )
        model.pi_logit.copy_(torch.tensor(np.log(gmm.weights_), dtype=torch.float32))
    opt = torch.optim.Adam(model.parameters(), lr=2e-3)
    sched = torch.optim.lr_scheduler.StepLR(opt, step_size=10, gamma=0.9)
    n = len(X)
    g = torch.Generator().manual_seed(seed)
    history, snaps = [], []

    @torch.no_grad()
    def checkpoint(ep: int, rec: float | None, kl: float | None):
        model.eval()
        M = torch.cat([model.encode(X[i : i + 4096])[0] for i in range(0, n, 4096)])
        pred = torch.cat(
            [model.gamma(M[i : i + 4096]).argmax(1) for i in range(0, n, 4096)]
        )
        pred = pred.cpu().numpy()
        row = {
            "epoch": ep,
            **metrics.scores(y, pred),
            "recon": rec,
            "kl": kl,
            "elbo": None if rec is None else -(rec + kl),
            "pi_min": float(torch.softmax(model.pi_logit, 0).min()),
        }
        history.append(row)
        if snap_idx is not None and ep in snap_epochs:
            snaps.append(
                {
                    "epoch": ep,
                    "z": M.cpu().numpy()[snap_idx].astype(np.float32),
                    "pred": pred[snap_idx].copy(),
                    "pi": torch.softmax(model.pi_logit, 0).cpu().numpy(),
                    "mu_c": model.mu_c.cpu().numpy().copy(),
                    "var_c": model.logvar_c.exp().cpu().numpy(),
                }
            )
        if log and (ep % 10 == 0 or ep == epochs):
            log(f"  vade epoch {ep:3d}  acc {row['acc']:.3f}  elbo {row['elbo']}")
        return pred

    checkpoint(0, None, None)
    for ep in range(1, epochs + 1):
        model.train()
        perm = torch.randperm(n, generator=g).to(dev)
        tr, tk = 0.0, 0.0
        for i in range(0, n, bs):
            xb = X[perm[i : i + bs]]
            rec, kl = model.elbo_terms(xb, kind)
            loss = rec + kl
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 10.0)
            opt.step()
            tr += rec.item() * len(xb)
            tk += kl.item() * len(xb)
        sched.step()
        pred = checkpoint(ep, tr / n, tk / n)
    return {
        "history": history,
        "final": {k_: history[-1][k_] for k_ in ("acc", "nmi", "ari")},
        "gmm_init": metrics.scores(y, gmm.predict(Z0)),
        "snaps": snaps,
        "pred": pred,
    }
