"""Give Bayes the temperature that the standard rules already get.

    caffeinate -i ../../.venv-going-bayesian-images/bin/python src/run_sharpen.py

Repeats the tuning step of each run at the penalty Bayes chose, and writes the temperature
that suits its forecasts for the held-out fifth to `data/runs/sharpen.json`.
"""

import json

import fetch_data
import images as im
import numpy as np
import run_benchmark as rb
import torch

FILE = rb.RUNS / "sharpen.json"


def temperature(data, name, n, draw):
    net, raw = im.NETWORKS[name], fetch_data.load(data)
    with np.load(rb.RUNS / f"{data}-{name}-{n}-{draw}.npz") as run:
        lam = json.loads(str(run["note"]))["pick"]["bayes"]
    seed = 1000 * draw + 10 * rb.SIZES.index(n)
    rows = np.random.default_rng(draw).permutation(60_000)[:n]
    x, y = (
        im.to_pixels(raw["train_x"][rows]),
        torch.tensor(raw["train_y"][rows]).to(im.DEVICE),
    )
    cut, batch = n // 5, rb.BATCH[n]
    w = rb.trained(net, x[cut:], y[cut:], lam, rb.TUNING_NETS, seed, batch)
    visits, _ = rb.sampled(net, w, x[cut:], y[cut:], lam, seed, batch, shorter=2)
    logs = im.average(rb.by_walk(net, visits, x[:cut]))
    return float(rb.best_temperature(logs[None], y[:cut])[0])


if __name__ == "__main__":
    done = json.loads(FILE.read_text()) if FILE.exists() else {}
    for job in rb.jobs():
        key = "{}-{}-{}-{}".format(*job)
        if key not in done:
            done[key] = temperature(*job)
            FILE.write_text(json.dumps(done, indent=1))
            print(key, round(done[key], 3), flush=True)
