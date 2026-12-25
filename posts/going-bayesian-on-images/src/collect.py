"""Score the forecasts in `data/runs/` and write the small tables in `cache/`.

../../.venv-going-bayesian-images/bin/python src/collect.py

scores.csv    every rule on every run, averaged over the test images
gaps.csv      Bayes, with and without a temperature, less each rival, with a 95% interval
tuning.csv    held-out log loss at each penalty
examples.csv  the pictures the post shows, with a digit reader's forecasts of them
"""

import itertools
import json

import fetch_data
import numpy as np
import pandas as pd
from run_benchmark import DRAG, DRAWS, NETS, OTHER, RUNS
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


def rules_of(run, note, place, sharpen):
    """Every rule's log chances, as (networks, images, 10): most rules make one forecast."""
    one = run[f"{place}/one"].astype(float)
    vote = run[f"{place}/vote"].astype(float)
    walks = run[f"{place}/walks"].astype(float)
    pick, tuning = note["pick"], note["tuning"]
    warm = tuning[str(pick["one"])]["heat of one"]
    warm_vote = tuning[str(pick["vote"])]["heat of vote"]
    return {
        "one": one,
        "one, scaled": log_softmax(one / warm, -1),
        "vote": vote[None],
        "vote, scaled": log_softmax(vote / warm_vote, -1)[None],
        "bayes": average(walks)[None],
        "bayes, scaled": log_softmax(average(walks) / sharpen, -1)[None],
        "one walk": walks,
        "one visit": run[f"{place}/draw"].astype(float)[None],
    }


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
    rows = []
    with np.load(RUNS / "digits-conv-60000-0.npz") as run:
        for name, data, place, i in PICTURES:
            raw = fetch_data.load(data)
            for rule, logs in (
                ("one", run[f"{place}/one"][0, i].astype(float)),
                ("bayes", average(run[f"{place}/walks"][:, i].astype(float))),
            ):
                chances = np.exp(log_softmax(logs))
                rows.append(
                    {
                        "name": name,
                        "data": data,
                        "image": i,
                        "label": raw["test_y"][i],
                        "rule": rule,
                    }
                    | {f"p{k}": p for k, p in enumerate(chances)}
                    | {"pixels": raw["test_x"][i].tobytes().hex()}
                )
    return pd.DataFrame(rows)


def main():
    scores, gaps, tuning = [], [], []
    warmth = json.loads((RUNS / "sharpen.json").read_text())
    for data, net, n in itertools.product(OTHER, NETS, DRAWS):
        y, losses = fetch_data.load(data)["test_y"], {}
        where = {"data": data, "net": net, "n": n}
        for draw in range(DRAWS[n]):
            path = RUNS / f"{data}-{net}-{n}-{draw}.npz"
            if not path.exists():
                continue
            with np.load(path) as run:
                note = json.loads(str(run["note"]))
                known, other = (
                    rules_of(run, note, p, warmth[path.stem]) for p in ("test", "other")
                )
            for lam, row in note["tuning"].items():
                tuning.append({**where, "draw": draw, "lam": int(lam), **row})
            for rule, logs in known.items():
                loss = per_image(logs, y)
                loss |= {f"cost{k}": per_image(logs, y, k)["cost"] for k in (3, 30)}
                loss["fooled"] = (np.exp(other[rule].max(-1)) >= SURE).mean(0)
                losses.setdefault(rule, []).append(loss)
                scores.append(
                    {
                        **where,
                        "draw": draw,
                        "rule": rule,
                        "sharpen": warmth[path.stem],
                        "heat": note["heat"] * (1 - DRAG / 2),
                    }
                    | {k: v.mean() for k, v in loss.items()}
                )
        pairs = itertools.product(
            ("bayes", "bayes, scaled"), losses, losses.get("one", [{}])[0]
        )
        for rule, rival, score in pairs:
            if rule == rival:
                continue
            gap = np.array(
                [b[score] - r[score] for b, r in zip(losses[rule], losses[rival])]
            )
            if len(gap) > 1:
                mean, lo, hi = interval(gap)
                gaps.append(
                    {
                        **where,
                        "rule": rule,
                        "rival": rival,
                        "score": score,
                        "gap": mean,
                        "lo": lo,
                        "hi": hi,
                    }
                )
    CACHE.mkdir(exist_ok=True)
    for name, rows in (("scores", scores), ("gaps", gaps), ("tuning", tuning)):
        pd.DataFrame(rows).to_csv(
            CACHE / f"{name}.csv", index=False, float_format="%.6g"
        )
    examples().to_csv(CACHE / "examples.csv", index=False, float_format="%.6g")


if __name__ == "__main__":
    main()
