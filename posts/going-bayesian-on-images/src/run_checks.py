"""Check the noisy walk against an exact sampler, and time each rule.

Run it alone, after the benchmark, since it times things:

    caffeinate -i ../../.venv-going-bayesian-images/bin/python src/run_checks.py

The walk takes its slope from batches and never rejects a move, so it samples a slightly
wrong posterior. Hamiltonian Monte Carlo uses every image and rejects moves that break the
energy balance, which makes it exact but slow. `cache/exact.csv` compares their forecasts on
1,000 training images, `cache/longer.csv` tries longer walks on 60,000, and
`cache/timing.csv` holds seconds at full size. Delete a table to compute it again.
"""

import time
from functools import partial
from itertools import combinations

import collect
import fetch_data
import images as im
import numpy as np
import pandas as pd
import run_benchmark as rb
import torch
import torch.nn.functional as F

SETTLE, MOVES = 60, 180  # proposals per chain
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
        if im.DEVICE == "mps":  # finish the queue, or it fills the memory
            torch.mps.synchronize()
            torch.mps.empty_cache()
        if move < SETTLE:
            size = size * torch.exp(0.1 * (chance[:, None] - 0.8))
        else:
            took.append(chance.mean())
            if (move - SETTLE) % 3 == 0:
                visits.append(w.clone())
    return visits, float(torch.stack(took).mean())


def score(data, logs):
    """What a set of walks costs on the test images, and how many strangers it reads."""
    y = fetch_data.load(data)["test_y"]
    loss = collect.per_image(collect.average(logs["test"])[None], y)
    loss["fooled"] = np.exp(collect.average(logs["other"]).max(-1)) >= collect.SURE
    return {k: v.mean() for k, v in loss.items()}


def saved(run):
    with np.load(run.file("bayes")) as f:
        return {place: f[place].astype(float) for place in ("test", "other")}


def forecasts(run, visits):
    pictures = {"test": run.data, "other": rb.OTHER[run.data]}
    return {
        place: rb.by_walk(run.net, visits, im.to_pixels(fetch_data.load(d)["test_x"]))
        .cpu()
        .double()
        .numpy()
        for place, d in pictures.items()
    }


def teams(data, logs, size):
    """The average score of every team of `size` walks, and the spread of strangers read.

    An average of fewer walks reads more strangers, so compare averages of equal size.
    """
    rows = pd.DataFrame(
        score(data, {place: v[list(team)] for place, v in logs.items()})
        for team in combinations(range(len(logs["test"])), size)
    )
    return {**rows.mean(), "least": rows.fooled.min(), "most": rows.fooled.max()}


def compare(data, net="conv", n=1_000, nets=5):
    """The exact sampler against as many noisy walks, on the first draw of n images."""
    run = rb.Run(data, net, n, 0)
    lam, (x, y) = run.pick["bayes"], run.images()
    w = rb.trained(run.net, x, y, lam, nets, 77, run.batch)
    visits, accepted = exact(run.net, w, x, y, lam, 77)
    where = {"data": data, "lam": lam, "chains": nets}
    return [
        {**where, "how": "walk", **teams(data, saved(run), nets)},
        {
            **where,
            "how": "exact",
            "accepted": accepted,
            **score(data, forecasts(run, visits)),
        },
    ]


def stretch(data, longer=6, n=60_000):
    """The first full-size run again, with walks `longer` times as long.

    With many images the steps are small, so a walk needs far more of them to forget where it
    started. This shows how much the forecasts still move.
    """
    run = rb.Run(data, "conv", n, 0)
    lam, (x, y) = run.pick["bayes"], run.images()
    seed = run.seed + 5
    w = rb.trained(run.net, x, y, lam, run.nets, seed, run.batch)
    visits, _ = rb.sampled(run.net, w, x, y, lam, seed, run.batch, longer=longer)
    return [
        {"data": data, "lam": lam, "longer": 1, **score(data, saved(run))},
        {
            "data": data,
            "lam": lam,
            "longer": longer,
            **score(data, forecasts(run, visits)),
        },
    ]


def table(name, work):
    """Fill a table piece by piece, so that a stopped run loses only one piece."""
    path, rows = collect.CACHE / name, []
    if path.exists():
        rows = pd.read_csv(path).to_dict("records")
    for call in work:
        fresh = call.keywords
        if any(all(row[k] == v for k, v in fresh.items()) for row in rows):
            continue
        rows += call()
        print(rows[-2:], flush=True)
        pd.DataFrame(rows).to_csv(path, index=False, float_format="%.6g")


def seconds(data="clothes", name="conv", lam=16):
    """Wall-clock on the GPU at full size, for one tuned setting."""
    net, raw = im.NETWORKS[name], fetch_data.load(data)
    x, y = im.to_pixels(raw["train_x"]), torch.tensor(raw["train_y"]).to(im.DEVICE)
    out, w = {}, None
    small = (
        x[:1_000],
        y[:1_000],
    )  # the first call also starts the GPU up, so don't time it
    rb.trained(net, *small, lam, 1, 5, rb.BATCH[1_000]).sum().item()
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
    if not (collect.CACHE / "timing.csv").exists():
        pd.Series(seconds(), name="seconds").rename_axis("what").to_csv(
            collect.CACHE / "timing.csv"
        )
    table("longer.csv", [partial(stretch, data=data) for data in rb.OTHER])
    table("exact.csv", [partial(compare, data=data) for data in rb.OTHER])
