"""Tune, train, sample and save the forecasts of every rule on both sets of images.

From the post's folder, on a Mac or a machine with an NVIDIA GPU (hours, in this order):

    ../../.venv-going-bayesian-images/bin/python src/fetch_data.py
    caffeinate -i ../../.venv-going-bayesian-images/bin/python src/run_benchmark.py
    rm -f cache/{timing,longer,exact}.csv   # run_checks.py keeps any table it finds
    caffeinate -i ../../.venv-going-bayesian-images/bin/python src/run_checks.py
    ../../.venv-going-bayesian-images/bin/python src/collect.py

It resumes where it stopped. Everything goes to `data/runs/`, which git ignores: a JSON file
per run with the tuning, and a file per run and rule with its forecasts for the 10,000 test
images. `collect.py` turns them into the small tables in `cache/` that the post reads.

A run is one draw of n training images, and every rule gets the same treatment on them:

1. A fifth of the images is held out. At each penalty, three networks are trained and
   sampled on the others, and the rule keeps the penalty with the smallest held-out log loss.
2. At that penalty the rule is fitted again at its full size, still without the held-out
   fifth, which then sets its temperature.
3. The rule is fitted once more, on all n images.

No choice looks at the test images. At 60,000 every draw holds the same images, and only the
random starts, the batches and the held-out fifth differ.
"""

import itertools
import json
import math
import os
import time

import fetch_data
import images as im
import numpy as np
import torch

RUNS = fetch_data.DATA / "runs"
OTHER = {"digits": "clothes", "clothes": "digits"}
RULES = ("one", "vote", "bayes")
DRAWS = {100: 5, 1_000: 5, 10_000: 3, 60_000: 3}  # training images: draws of them
SIZES = tuple(DRAWS)
BATCH = {100: 100, 1_000: 100, 10_000: 200, 60_000: 500}
PENALTIES = (0.25, 1, 4, 16, 64, 256)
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


def sampled(net, w, x, y, lam, seed, batch, shorter=1, longer=1):
    """The networks visited by noisy walks from `w`, after they settle."""
    torch.manual_seed(seed)
    data = im.Batches(x, y, batch, seed + 1)
    pace = {"step": 0.01 / len(y), "drag": DRAG, "noise": True}
    w, _, _ = im.walk(net, w, data, lam, steps=SETTLE * longer // shorter, **pace)
    w, visits, heat = im.walk(
        net, w, data, lam, steps=SAMPLE * longer // shorter, keep=VISITS, **pace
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


def save(path, write):
    """Write beside the target and then rename, so a stopped run leaves no broken file."""
    draft = path.with_name("draft-" + path.name)
    write(draft)
    os.replace(draft, path)


class Run:
    """One draw of training images, with whatever has been computed for it so far."""

    def __init__(self, data, name, n, draw):
        self.data, self.name, self.n = data, name, n
        self.key = f"{data}-{name}-{n}-{draw}"
        self.seed = 1000 * draw + 10 * SIZES.index(n)
        self.rows = np.random.default_rng(draw).permutation(60_000)[:n]
        self.net, self.batch, self.nets = im.NETWORKS[name], BATCH[n], NETS[name]
        self.path = RUNS / f"{self.key}.json"
        self.note = {"tuning": {}, "temperature": {}}
        if self.path.exists():
            self.note = json.loads(self.path.read_text())

    def file(self, rule):
        return RUNS / f"{self.key}-{rule}.npz"

    def images(self):
        raw = fetch_data.load(self.data)
        y = torch.tensor(raw["train_y"][self.rows]).to(im.DEVICE)
        return im.to_pixels(raw["train_x"][self.rows]), y

    def keep(self):
        save(self.path, lambda p: p.write_text(json.dumps(self.note, indent=1)))

    @property
    def pick(self):
        table = self.note["tuning"]
        return {rule: float(min(table, key=lambda k: table[k][rule])) for rule in RULES}

    def temperature(self, rule):
        return self.note["temperature"].get(f"{rule} at {self.pick[rule]:g}")

    def tune(self, x, y):
        """Held-out log loss of each rule at each penalty."""
        cut = self.n // 5
        for lam in PENALTIES:
            if f"{lam:g}" in self.note["tuning"]:
                continue
            w = trained(
                self.net, x[cut:], y[cut:], lam, TUNING_NETS, self.seed, self.batch
            )
            visits, _ = sampled(
                self.net, w, x[cut:], y[cut:], lam, self.seed, self.batch, shorter=2
            )
            one = im.log_chances(self.net, w, x[:cut])
            walks = by_walk(self.net, visits, x[:cut])
            rules = {"one": one, "vote": im.average(one), "bayes": im.average(walks)}
            self.note["tuning"][f"{lam:g}"] = {
                k: float(im.log_loss(v, y[:cut]).mean()) for k, v in rules.items()
            }
            self.keep()

    def warm(self, x, y):
        """The temperature of each rule at its penalty and its full number of networks."""
        cut, pick, seed = self.n // 5, self.pick, self.seed + 2
        for lam in set(pick.values()):
            rules = [r for r in RULES if pick[r] == lam and self.temperature(r) is None]
            if not rules:
                continue
            w = trained(self.net, x[cut:], y[cut:], lam, self.nets, seed, self.batch)
            logs = im.log_chances(self.net, w, x[:cut])
            for rule in rules:
                if rule == "one":
                    t = best_temperature(logs, y[:cut]).log().mean().exp()
                elif rule == "vote":
                    t = best_temperature(im.average(logs)[None], y[:cut])[0]
                else:
                    visits, _ = sampled(
                        self.net, w, x[cut:], y[cut:], lam, seed, self.batch
                    )
                    walks = by_walk(self.net, visits, x[:cut])
                    t = best_temperature(im.average(walks)[None], y[:cut])[0]
                self.note["temperature"][f"{rule} at {lam:g}"] = float(t)
            self.keep()

    def done(self, rule):
        """Whether the forecasts of a rule are there, at the penalty it picks now."""
        if not self.file(rule).exists():
            return False
        with np.load(self.file(rule)) as saved:
            return float(saved["lam"]) == self.pick[rule]

    def forecast(self, x, y):
        """Forecasts for the test images and the strangers, after training on all n images."""
        pick, seed = self.pick, self.seed + 5
        pictures = {
            "test": im.to_pixels(fetch_data.load(self.data)["test_x"]),
            "other": im.to_pixels(fetch_data.load(OTHER[self.data])["test_x"]),
        }
        for lam in set(pick.values()):
            rules = [r for r in RULES if pick[r] == lam and not self.done(r)]
            if not rules:
                continue
            w = trained(self.net, x, y, lam, self.nets, seed, self.batch)
            for rule in rules:
                out = {"lam": lam}
                if rule == "bayes":
                    visits, out["heat"] = sampled(
                        self.net, w, x, y, lam, seed, self.batch
                    )
                for place, z in pictures.items():
                    if rule == "bayes":
                        logs = by_walk(self.net, visits, z)
                        out[f"{place}/visit"] = half(
                            im.log_chances(self.net, visits[-1], z)[0]
                        )
                    else:
                        logs = im.log_chances(self.net, w, z)
                        logs = im.average(logs) if rule == "vote" else logs
                    out[place] = half(logs)
                save(self.file(rule), lambda p, out=out: np.savez_compressed(p, **out))


def half(logs):
    return logs.half().cpu().numpy()


def jobs():
    for draw, n, name, data in itertools.product(range(5), SIZES, NETS, OTHER):
        if draw < DRAWS[n]:
            yield data, name, n, draw


if __name__ == "__main__":
    RUNS.mkdir(parents=True, exist_ok=True)
    print("running on", im.DEVICE, flush=True)
    for job in jobs():
        began, run = time.time(), Run(*job)
        x, y = run.images()
        run.tune(x, y)
        run.warm(x, y)
        run.forecast(x, y)
        warmth = {rule: round(run.temperature(rule), 2) for rule in RULES}
        print(
            run.key,
            run.pick,
            warmth,
            f"{(time.time() - began) / 60:.1f} min",
            flush=True,
        )
