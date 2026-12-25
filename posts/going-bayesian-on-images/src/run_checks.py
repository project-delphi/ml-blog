"""Check the noisy walk against an exact sampler, and time each rule.

Run it alone, after the benchmark, since it times things:

    caffeinate -i ../../.venv-going-bayesian-images/bin/python src/run_checks.py

The walk takes its slope from batches and never rejects a move, so it samples a slightly
wrong posterior. Hamiltonian Monte Carlo uses every image and rejects moves that break the
energy balance, which makes it exact but slow. `cache/exact.csv` compares their forecasts on
1,000 training images, and `cache/timing.csv` holds seconds at full size.
"""

import json
import time

import collect
import fetch_data
import images as im
import numpy as np
import pandas as pd
import run_benchmark as rb
import torch
import torch.nn.functional as F

SETTLE, MOVES = 60, 240  # proposals per chain
LENGTH = 150  # steps per proposal


def energy(net, w, x, y, lam):
    s = net.scores(im.unpack(net, w), x[:, None].expand(-1, len(w), -1, -1))
    loss = F.cross_entropy(s.flatten(0, 1), y.repeat(len(w)), reduction="none")
    return loss.reshape(len(w), -1).sum(1) + lam / 2 * (w**2).sum(1)


def exact(net, w, x, y, lam, seed, step=None):
    """Hamiltonian Monte Carlo on all the images, one chain per row of `w`."""
    torch.manual_seed(seed)
    full = im.Batches(x, y, len(y), seed)
    size = torch.full((len(w), 1), step or 0.004, device=w.device)
    now, visits, took = energy(net, w, x, y, lam), [], []
    for move in range(SETTLE + MOVES):
        v = torch.randn_like(w)
        q, start = w, now + (v**2).sum(1) / 2
        jitter = size * (0.8 + 0.4 * torch.rand_like(size))
        v = v - jitter / 2 * im.slope(net, q, full, lam)
        for k in range(LENGTH):
            q = q + jitter * v
            v = v - jitter * (0.5 if k == LENGTH - 1 else 1) * im.slope(
                net, q, full, lam
            )
        new = energy(net, q, x, y, lam)
        chance = torch.exp((start - new - (v**2).sum(1) / 2).clamp(max=0)).nan_to_num(0)
        yes = torch.rand_like(chance) < chance
        w, now = torch.where(yes[:, None], q, w), torch.where(yes, new, now)
        if move < SETTLE:
            size = size * torch.exp(0.1 * (chance[:, None] - 0.8))
        else:
            took.append(chance.mean())
            if (move - SETTLE) % 3 == 0:
                visits.append(w.clone())
    return visits, float(torch.stack(took).mean())


def compare(data, name, n=1_000, draw=0, nets=5):
    net, raw = im.NETWORKS[name], fetch_data.load(data)
    with np.load(rb.RUNS / f"{data}-{name}-{n}-{draw}.npz") as run:
        lam = json.loads(str(run["note"]))["pick"]["bayes"]
        walks = run["test/walks"].astype(float)
    rows = np.random.default_rng(draw).permutation(60_000)[:n]
    x, y = (
        im.to_pixels(raw["train_x"][rows]),
        torch.tensor(raw["train_y"][rows]).to(im.DEVICE),
    )
    w = rb.trained(net, x, y, lam, nets, 77, rb.BATCH[n])
    visits, accepted = exact(net, w, x, y, lam, 77)
    chains = rb.by_walk(net, visits, im.to_pixels(raw["test_x"])).double().cpu().numpy()
    out = []
    for how, logs in (("walk", walks), ("exact", chains)):
        loss = collect.per_image(collect.average(logs)[None], raw["test_y"])
        out.append({"data": data, "net": name, "lam": lam, "how": how, "accepted": accepted}
                   | {k: v.mean() for k, v in loss.items()})  # fmt: skip
        print(out[-1], flush=True)
    return out


def seconds(data="clothes", name="conv", lam=16):
    """Wall-clock on the GPU at full size, for one tuned setting."""
    net, raw = im.NETWORKS[name], fetch_data.load(data)
    x, y = im.to_pixels(raw["train_x"]), torch.tensor(raw["train_y"]).to(im.DEVICE)
    out, w = {}, None
    for rule, nets in (("one", 1), ("vote", rb.NETS[name])):
        began = time.time()
        w = rb.trained(net, x, y, lam, nets, 5, rb.BATCH[60_000])
        w.sum().item()
        out[rule] = time.time() - began
    began = time.time()
    visits, _ = rb.sampled(net, w, x, y, lam, 5, rb.BATCH[60_000])
    visits[-1].sum().item()
    out["bayes"] = out["vote"] + time.time() - began
    test = im.to_pixels(raw["test_x"])
    for rule, call in (
        ("one", lambda: im.log_chances(net, w[:1], test)),
        ("vote", lambda: im.log_chances(net, w, test)),
        ("bayes", lambda: rb.by_walk(net, visits, test)),
    ):
        call().sum().item()
        began = time.time()
        call().sum().item()
        out[f"{rule}, 10,000 forecasts"] = time.time() - began
    return out


if __name__ == "__main__":
    took = seconds()
    print({k: round(v, 2) for k, v in took.items()}, flush=True)
    pd.Series(took, name="seconds").rename_axis("what").to_csv(
        collect.CACHE / "timing.csv"
    )
    rows = [r for d in rb.OTHER for net in rb.NETS for r in compare(d, net)]
    pd.DataFrame(rows).to_csv(
        collect.CACHE / "exact.csv", index=False, float_format="%.6g"
    )
