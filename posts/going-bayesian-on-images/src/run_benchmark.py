"""Train, sample and score every rule on both sets of images.

From the post's folder, on a Mac or a machine with a GPU (hours; it resumes where it stopped):

    caffeinate -i ../../.venv-going-bayesian-images/bin/python src/run_benchmark.py

Then `src/collect.py` turns the forecasts into the small tables in `cache/` that the post
reads. A run is one draw of n training images. Its forecasts for the 10,000 test images go to
`data/runs/`, which git ignores.

Every rule sees the same n training images and gets the same tuning. A fifth of the n is held
out, a few networks are trained and sampled on the rest at each penalty, and each rule keeps
the penalty with the smallest log loss on the held-out fifth. That fifth also sets the
temperature. Then the networks start again on all n images. No choice looks at the test images.
"""

import itertools
import json
import math
import time

import fetch_data
import images as im
import numpy as np
import torch

RUNS = fetch_data.DATA / "runs"
OTHER = {"digits": "clothes", "clothes": "digits"}
DRAWS = {100: 5, 1_000: 5, 10_000: 3, 60_000: 3}  # training images: draws of them
SIZES = tuple(DRAWS)
BATCH = {100: 100, 1_000: 100, 10_000: 200, 60_000: 500}
PENALTIES = (1, 4, 16, 64)
NETS = {"conv": 10, "linear": 4}  # the linear posterior has one peak, so few walks do
TUNING_NETS = 3
TRAIN, SETTLE, SAMPLE, VISITS = 3_000, 2_000, 6_000, 40
DRAG = 0.05


def trained(net, x, y, lam, nets, seed, batch):
    for step in (0.1, 0.05, 0.025):  # smaller, if a network blows up
        data, w = im.Batches(x, y, batch, seed), im.start(net, nets, seed)
        w, _, _ = im.walk(net, w, data, lam, step / len(y), TRAIN, cool=True)
        if w.isfinite().all():
            return w
    raise ArithmeticError("a network blew up at every step size")


def sampled(net, w, x, y, lam, seed, batch, shorter=1):
    """The networks visited by noisy walks from `w`, after they settle."""
    torch.manual_seed(seed)
    data = im.Batches(x, y, batch, seed + 1)
    pace = {"step": 0.01 / len(y), "drag": DRAG, "noise": True}
    w, _, _ = im.walk(net, w, data, lam, steps=SETTLE // shorter, **pace)
    w, visits, heat = im.walk(
        net, w, data, lam, steps=SAMPLE // shorter, keep=VISITS, **pace
    )
    if not w.isfinite().all():
        raise ArithmeticError("a walk blew up")
    return visits, heat


def best_temperature(logs, y):
    """For each network, the number that divides its scores with the smallest log loss."""
    grid = torch.logspace(-0.7, 1.3, 201, device=logs.device)
    loss = torch.stack([im.log_loss(torch.log_softmax(logs / t, -1), y) for t in grid])
    return grid[loss.argmin(0)]


def by_walk(net, visits, x):
    """The average forecast of each walk."""
    logs = torch.stack([im.log_chances(net, v, x) for v in visits])
    return torch.logsumexp(logs, 0) - math.log(len(visits))


def tuned(net, x, y, seed, batch):
    """Held-out log loss of each rule at each penalty, and the temperatures."""
    cut, table = len(y) // 5, {}
    for lam in PENALTIES:
        w = trained(net, x[cut:], y[cut:], lam, TUNING_NETS, seed, batch)
        visits, _ = sampled(net, w, x[cut:], y[cut:], lam, seed, batch, shorter=2)
        one = im.log_chances(net, w, x[:cut])
        rules = {
            "one": one,
            "vote": im.average(one),
            "bayes": im.average(by_walk(net, visits, x[:cut])),
        }
        table[lam] = {
            k: float(im.log_loss(v, y[:cut]).mean()) for k, v in rules.items()
        }
        table[lam]["heat of one"] = float(
            best_temperature(one, y[:cut]).log().mean().exp()
        )
        table[lam]["heat of vote"] = float(
            best_temperature(rules["vote"][None], y[:cut])[0]
        )
    return table


def run(data, name, n, draw):
    began, net = time.time(), im.NETWORKS[name]
    raw, other = fetch_data.load(data), fetch_data.load(OTHER[data])
    seed = 1000 * draw + 10 * SIZES.index(n)
    rows = np.random.default_rng(draw).permutation(60_000)[:n]
    x, y = (
        im.to_pixels(raw["train_x"][rows]),
        torch.tensor(raw["train_y"][rows]).to(im.DEVICE),
    )
    table = tuned(net, x, y, seed, BATCH[n])
    pick = {
        k: min(table, key=lambda lam: table[lam][k]) for k in ("one", "vote", "bayes")
    }
    peaks = {
        lam: trained(net, x, y, lam, NETS[name], seed + 5, BATCH[n])
        for lam in set(pick.values())
    }
    lam = pick["bayes"]
    visits, heat = sampled(net, peaks[lam], x, y, lam, seed + 5, BATCH[n])
    out = {}
    for place, pictures in (("test", raw["test_x"]), ("other", other["test_x"])):
        z = im.to_pixels(pictures)
        out[f"{place}/one"] = im.log_chances(net, peaks[pick["one"]], z)
        out[f"{place}/vote"] = im.average(im.log_chances(net, peaks[pick["vote"]], z))
        out[f"{place}/walks"] = by_walk(net, visits, z)
        out[f"{place}/draw"] = im.log_chances(net, visits[-1], z)[0]
    note = {
        "tuning": table,
        "pick": pick,
        "heat": heat,
        "minutes": (time.time() - began) / 60,
    }
    path = RUNS / f"{data}-{name}-{n}-{draw}.npz"
    path.parent.mkdir(exist_ok=True)
    np.savez_compressed(
        path,
        note=json.dumps(note),
        **{k: v.half().cpu().numpy() for k, v in out.items()},
    )
    y_test = torch.tensor(raw["test_y"]).to(im.DEVICE)
    tell = {
        "one": out["test/one"],
        "vote": out["test/vote"][None],
        "bayes": im.average(out["test/walks"])[None],
    }
    tell = {
        k: f"{100 * (v.argmax(-1) != y_test).float().mean():.2f}% {im.log_loss(v, y_test).mean():.4f}"
        for k, v in tell.items()
    }
    print(
        path.stem,
        pick,
        f"heat {heat:.3f}",
        tell,
        f"{note['minutes']:.1f} min",
        flush=True,
    )


def jobs():
    for draw, n, name, data in itertools.product(range(5), SIZES, NETS, OTHER):
        if draw < DRAWS[n]:
            yield data, name, n, draw


if __name__ == "__main__":
    for job in jobs():
        if not (RUNS / "{}-{}-{}-{}.npz".format(*job)).exists():
            run(*job)
