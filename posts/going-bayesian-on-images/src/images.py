"""Penalised and Bayesian image classifiers that differ in one line: the noise.

Both sides have the same network, the same likelihood and the same prior. A weight's prior is
Normal(0, 1 / lam), so minus the log posterior is the penalised loss that training minimises:

    loss(w) = sum over images of -log p(label | image, w)  +  lam / 2 * sum of w^2

`walk` moves many networks at once, in a tensor of shape (networks, weights). Without noise
it is gradient descent with momentum, and stops at a peak of the posterior. With noise it is
stochastic gradient Hamiltonian Monte Carlo (Chen, Fox and Guestrin, 2014), and visits networks
in proportion to their posterior probability.
"""

import math
from dataclasses import dataclass

import numpy as np
import torch
import torch.nn.functional as F

DEVICE = (
    "mps"
    if torch.backends.mps.is_available()
    else "cuda"
    if torch.cuda.is_available()
    else "cpu"
)
CLASSES = 10


# ---- networks ---------------------------------------------------------------
class Linear:
    """Softmax regression: 7,850 weights."""

    shapes = ((784, CLASSES), (1, CLASSES))

    @staticmethod
    def scores(parts, x):  # x: (images, networks, 28, 28)
        w, b = parts
        return torch.baddbmm(b, x.flatten(2).transpose(0, 1), w)


class Conv:
    """Two convolutions and a linear layer: 20,490 weights."""

    shapes = (
        (16, 1, 3, 3),
        (16,),
        (32, 16, 3, 3),
        (32,),
        (32 * 49, CLASSES),
        (1, CLASSES),
    )

    @staticmethod
    def scores(parts, x):
        w1, b1, w2, b2, w3, b3 = parts
        rows, nets = x.shape[:2]
        h = F.conv2d(
            x, w1.flatten(0, 1), b1.flatten(), stride=2, padding=1, groups=nets
        )
        h = F.conv2d(
            F.silu(h), w2.flatten(0, 1), b2.flatten(), stride=2, padding=1, groups=nets
        )
        return torch.baddbmm(b3, F.silu(h).reshape(rows, nets, -1).transpose(0, 1), w3)


NETWORKS = {"linear": Linear, "conv": Conv}


def size(net):
    return sum(math.prod(s) for s in net.shapes)


def unpack(net, w):
    parts, at = [], 0
    for shape in net.shapes:
        n = math.prod(shape)
        parts.append(w[:, at : at + n].reshape(len(w), *shape))
        at += n
    return parts


def start(net, nets, seed):
    """Small random weights, scaled by the inputs each unit adds up; zero offsets."""
    gen = torch.Generator().manual_seed(seed)
    parts = []
    for shape in net.shapes:
        if len(shape) == 1 or shape[0] == 1:
            parts.append(torch.zeros(nets, math.prod(shape)))
            continue
        inputs = shape[0] if len(shape) == 2 else math.prod(shape[1:])
        parts.append(torch.randn(nets, math.prod(shape), generator=gen) / inputs**0.5)
    return torch.cat(parts, 1).to(DEVICE)


# ---- data -------------------------------------------------------------------
def to_pixels(images):
    """Bytes to numbers from 0 to 1, centred on the training mean of both sets, about 0.2."""
    return (torch.tensor(np.asarray(images), dtype=torch.float32) / 255 - 0.2).to(
        DEVICE
    )


@dataclass
class Batches:
    """Images on the GPU. Every network draws batches of its own."""

    x: torch.Tensor
    y: torch.Tensor
    batch: int
    seed: int

    def __post_init__(self):
        self.n = len(self.y)
        self.gen = torch.Generator().manual_seed(self.seed)
        self.queue = None

    def next(self, nets):
        if self.batch >= self.n:
            return (
                self.x[:, None].expand(-1, nets, -1, -1),
                self.y[:, None].expand(-1, nets),
                1.0,
            )
        if self.queue is None or len(self.queue) < self.batch:
            order = torch.rand(self.n, nets, generator=self.gen).argsort(0)
            self.queue = order[: self.n - self.n % self.batch].to(DEVICE)
        rows, self.queue = self.queue[: self.batch], self.queue[self.batch :]
        return self.x[rows], self.y[rows], self.n / self.batch


def slope(net, w, data, lam):
    """Gradient of the penalised loss, one row per network; a batch stands in for all rows."""
    x, y, scale = data.next(len(w))
    w = w.detach().requires_grad_()
    s = net.scores(unpack(net, w), x)
    loss = F.cross_entropy(
        s.transpose(0, 1).flatten(0, 1), y.flatten(), reduction="sum"
    )
    return scale * torch.autograd.grad(loss, w)[0] + lam * w.detach()


# ---- the walk ---------------------------------------------------------------
def walk(net, w, data, lam, step, steps, drag=0.1, noise=False, keep=0, cool=False):
    """Move every network downhill on the penalised loss, with or without noise.

    Returns the last weights, `keep` evenly spaced ones, and the mean squared speed over the
    step size. That is 1 / (1 - drag / 2) at the right temperature, and more when the slopes
    of small batches add noise of their own.
    """
    v = math.sqrt(step) * torch.randn_like(w) if noise else torch.zeros_like(w)
    kept, heat = [], []
    for t in range(steps):
        rate = step
        if cool:  # warm up over 100 steps, then slow down to a stop
            rate *= min(1, (t + 1) / 100) * (0.5 + 0.5 * math.cos(math.pi * t / steps))
        # [step]
        v = (1 - drag) * v - rate * slope(net, w, data, lam)
        if noise:
            v = v + math.sqrt(2 * drag * rate) * torch.randn_like(w)
        w = w + v
        # [end]
        if keep and (t + 1) % (steps // keep) == 0:
            kept.append(w.clone())
            heat.append((v**2).mean() / step)
    return w, kept, float(torch.stack(heat).mean()) if heat else float("nan")


# ---- forecasts --------------------------------------------------------------
@torch.no_grad()
def log_chances(net, w, x, rows=1000):
    """Return log p(class | image, w), as (networks, images, classes)."""
    parts = unpack(net, w)
    out = [
        F.log_softmax(net.scores(parts, b[:, None].expand(-1, len(w), -1, -1)), -1)
        for b in x.split(rows)
    ]
    return torch.cat(out, 1)


def average(logs):
    """The mean of the networks' chances, kept as logs."""
    return torch.logsumexp(logs, 0) - math.log(len(logs))


def log_loss(logs, y):
    return -logs.gather(-1, y.expand(logs.shape[:-1])[..., None])[..., 0].mean(-1)
