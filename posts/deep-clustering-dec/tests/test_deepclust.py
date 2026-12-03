"""Tests for the losses and scores behind the deep-clustering series (CPU only).

.venv-deep-clustering/bin/python -m pytest posts/deep-clustering-dec/tests -q
"""

from __future__ import annotations

import math

import numpy as np
import torch
from deepclust import contrastive as C
from deepclust import metrics
from deepclust.dec import AutoEncoder, soft_assign, target_distribution
from deepclust.vade import VaDE


def test_acc_is_invariant_to_relabelling():
    y = np.array([0, 0, 1, 1, 2, 2])
    assert metrics.acc(y, np.array([2, 2, 0, 0, 1, 1])) == 1.0
    assert metrics.acc(y, np.array([0, 0, 0, 1, 2, 2])) == 5 / 6


def test_target_distribution_worked_example():
    # The three points of Part 1: sharpening, and the push towards the smaller cluster.
    p = target_distribution(torch.tensor([[0.9, 0.1], [0.6, 0.4], [0.5, 0.5]]))
    assert torch.allclose(p.sum(1), torch.ones(3))
    assert torch.allclose(p[:, 0], torch.tensor([0.9759, 0.5294, 0.3333]), atol=1e-3)


def test_student_t_kernel_worked_example():
    q = soft_assign(torch.tensor([[0.0, 0.0]]), torch.tensor([[1.0, 0.0], [3.0, 0.0]]))
    assert torch.allclose(q, torch.tensor([[5 / 6, 1 / 6]]), atol=1e-6)


def test_vade_kl_reduces_to_vae_kl_with_one_standard_component():
    torch.manual_seed(0)
    m = VaDE(AutoEncoder(6, d_z=3, hidden=(8, 8, 8)), k=1, d_z=3)
    x = torch.rand(5, 6)
    mu, lv = m.encode(x)
    _, kl = m.elbo_terms(x, "bernoulli")
    vae = 0.5 * (mu**2 + lv.exp() - 1 - lv).sum(1).mean()
    assert torch.allclose(kl, vae, atol=1e-5)


def test_nt_xent_prefers_matched_twins():
    torch.manual_seed(0)
    a = torch.randn(16, 8)
    assert C.nt_xent(a, a, 0.5) < C.nt_xent(a, torch.randn(16, 8), 0.5)


def test_cc_entropy_term_is_zero_for_balanced_clusters():
    z = torch.randn(4, 8)
    c = torch.full((4, 4), 0.25)
    li, lc = C.cc_loss(z, z, c, c)
    # columns identical and balanced: only the column contrast remains, no size penalty
    assert torch.isclose(lc, C.nt_xent(c.T, c.T, 1.0), atol=1e-6)
    assert math.isfinite(li.item())


def test_augment_keeps_shape_range_and_is_seeded():
    x = torch.rand(8, 1, 28, 28)
    a = C.augment(x, flip=True, gen=torch.Generator().manual_seed(1))
    b = C.augment(x, flip=True, gen=torch.Generator().manual_seed(1))
    assert a.shape == x.shape and a.min() >= 0 and a.max() <= 1
    assert torch.equal(a, b)
