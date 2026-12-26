"""Score the forecasts in `data/runs/` and write the small tables in `cache/`.

../../.venv-going-bayesian-images/bin/python src/collect.py

scores.csv    every rule on every run, averaged over the test images
gaps.csv      Bayes, with and without a temperature, less each rival, with a 95% interval
tuning.csv    held-out log loss at each penalty
examples.csv  the pictures the post shows, with a digit reader's forecasts of them
"""

import itertools

import fetch_data
import numpy as np
import pandas as pd
from run_benchmark import DRAG, DRAWS, NETS, OTHER, RULES, Run, jobs
from scipy.special import log_softmax, logsumexp
from scipy.stats import t as student

CACHE = fetch_data.DATA.parent / "cache"
MISTAKE = 10  # a wrong label costs this, when asking a person costs 1
SURE = 1 - 1 / MISTAKE  # so read an image yourself when the top chance is at least this


PICTURES = (  # name, test set, `test` or `other` in the run, image
    ("a plain digit", "digits", "test", 0),
    ("an odd digit", "digits", "test", 1790),
    ("not a digit", "clothes", "other", 2370),
)


def average(logs):
    return logsumexp(logs, 0) - np.log(len(logs))


def rules_of(run, place):
    """Every rule's log chances, as (networks, images, 10): most rules make one forecast."""
    logs = {}
    for rule in RULES:
        with np.load(run.file(rule)) as saved:
            logs[rule] = saved[place].astype(float)
            if rule == "bayes":
                visit = saved[f"{place}/visit"].astype(float)[None]
    walks = logs["bayes"]
    plain = {
        "one": logs["one"],
        "vote": logs["vote"][None],
        "bayes": average(walks)[None],
    }
    warm = {
        f"{k}, scaled": log_softmax(v / run.temperature(k), -1)
        for k, v in plain.items()
    }
    return plain | warm | {"one walk": walks, "one visit": visit}


def per_image(logs, y, mistake=MISTAKE):
    """What each test image costs a rule, averaged over the rule's networks."""
    wrong = logs.argmax(-1) != y
    sure = np.exp(logs.max(-1)) >= 1 - 1 / mistake
    return {
        "error": wrong.mean(0),
        "log_loss": -np.take_along_axis(logs, y[None, :, None], -1)[..., 0].mean(0),
        "cost": np.where(sure, mistake * wrong, 1).mean(0),
        "asked": (~sure).mean(0),
        "misread": (sure & wrong).mean(0),
    }


def interval(gap, level=0.95):
    """Mean of a (draws, images) table of differences, allowing for the luck of both.

    The variance adds what another set of test images would change to what another draw of
    training images would change, with Satterthwaite's degrees of freedom.
    """
    draws, images = gap.shape
    parts = np.array(
        [gap.mean(0).var(ddof=1) / images, gap.mean(1).var(ddof=1) / draws]
    )
    if parts.sum() == 0:  # the same forecasts
        return gap.mean(), gap.mean(), gap.mean()
    freedom = parts.sum() ** 2 / (parts**2 / [images - 1, draws - 1]).sum()
    half = student.ppf(0.5 + level / 2, freedom) * np.sqrt(parts.sum())
    return gap.mean(), gap.mean() - half, gap.mean() + half


def examples():
    """Pictures picked by hand, as pixels, the first network's forecast and Bayes's."""
    rows, run = [], Run("digits", "conv", 60_000, 0)
    logs = {place: rules_of(run, place) for place in ("test", "other")}
    for name, data, place, i in PICTURES:
        raw = fetch_data.load(data)
        about = {"name": name, "data": data, "image": i, "label": raw["test_y"][i]}
        for rule in ("one", "bayes"):
            chances = np.exp(log_softmax(logs[place][rule][0, i]))
            rows.append(
                {**about, "rule": rule}
                | {f"p{k}": p for k, p in enumerate(chances)}
                | {"pixels": raw["test_x"][i].tobytes().hex()}
            )
    return pd.DataFrame(rows)


def main():
    missing = [
        run.key
        for run in (Run(*job) for job in jobs())
        if not all(map(run.done, RULES))
    ]
    if missing:
        raise SystemExit(f"run src/run_benchmark.py first: no forecasts for {missing}")
    scores, gaps, tuning = [], [], []
    for data, net, n in itertools.product(OTHER, NETS, DRAWS):
        y, losses = fetch_data.load(data)["test_y"], {}
        where = {"data": data, "net": net, "n": n}
        for draw in range(DRAWS[n]):
            run = Run(data, net, n, draw)
            for lam, row in run.note["tuning"].items():
                tuning.append({**where, "draw": draw, "lam": float(lam), **row})
            with np.load(run.file("bayes")) as saved:
                heat = float(saved["heat"]) * (1 - DRAG / 2)
            other = rules_of(run, "other")
            for rule, logs in rules_of(run, "test").items():
                loss = per_image(logs, y)
                loss |= {f"cost{k}": per_image(logs, y, k)["cost"] for k in (3, 30)}
                loss["fooled"] = (np.exp(other[rule].max(-1)) >= SURE).mean(0)
                losses.setdefault(rule, []).append(loss)
                about = {**where, "draw": draw, "rule": rule, "heat": heat}
                side = rule.split(",")[0]
                if side in RULES:
                    about |= {
                        "lam": run.pick[side],
                        "temperature": run.temperature(side),
                    }
                scores.append(about | {k: v.mean() for k, v in loss.items()})
        for rule, rival, score in itertools.product(
            ("bayes", "bayes, scaled"), losses, losses["one"][0]
        ):
            if rule != rival:
                pairs = zip(losses[rule], losses[rival], strict=True)
                mean, lo, hi = interval(
                    np.array([b[score] - r[score] for b, r in pairs])
                )
                about = {**where, "rule": rule, "rival": rival, "score": score}
                gaps.append({**about, "gap": mean, "lo": lo, "hi": hi})
    CACHE.mkdir(exist_ok=True)
    tables = {"scores": scores, "gaps": gaps, "tuning": tuning, "examples": examples()}
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(
            CACHE / f"{name}.csv", index=False, float_format="%.6g"
        )


if __name__ == "__main__":
    main()
