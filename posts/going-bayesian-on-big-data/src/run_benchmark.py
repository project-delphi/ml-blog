"""The three choices, the error behind them, and one named case of each.

From the post's folder, after src/fetch_data.py (about five minutes):

    caffeinate -i ../../.venv-going-bayesian/bin/python src/run_benchmark.py

Writes four files into `cache/`:

    picks.csv      what every rule promised and delivered, by round
    curve.csv      squared error of a group's average, with and without its neighbours, by
                   the number of rows behind it (random halves of all rows)
    route.csv      every flight on one route, with its record and its forecasts
    examples.csv   a named film and two named headlines
"""

import choices
import numpy as np
import pandas as pd
import pool

CACHE = choices.DATA.parent / "cache"
EDGES = 2.0 ** np.arange(-4, 15)  # bins of n / k


def errors(n, own, pooled, later, noise, k):
    """Mean squared errors against the other half, less that half's own noise."""
    frame = pd.DataFrame(
        {
            "x": n / k,
            "own": (own - later) ** 2 - noise,
            "pooled": (pooled - later) ** 2 - noise,
            "groups": 1,
        }
    )
    by = frame.groupby(np.digitize(frame.x, EDGES))
    out = by[["x", "own", "pooled"]].mean().assign(groups=by["groups"].sum(), k=k)
    return out.rename_axis("bin").reset_index()


def halve(yes, n, near, rng):
    y, m = pool.thin(yes, n, 0.5, rng)
    y2, m2 = yes - y, n - m
    rate, k = pool.fit(y[m > 0], m[m > 0], near[m > 0])
    use = (m > 0) & (m2 > 1)  # one row has no spread to measure its noise from
    y, m, y2, m2, near = (v[use] for v in (y, m, y2, m2, near))
    later = y2 / m2
    noise = later * (1 - later) / (m2 - 1)
    return errors(m, y / m, pool.forecast(m, y / m, rate[near], k), later, noise, k)


def halve_stories(d, half):
    """The same for lifts, whose noise includes that of the story's average."""
    r = choices.headline_round(d, half)
    story, _, _, y2, m2 = choices.split_views(d, half)
    use = (r.block >= 0) & (m2 > 1)
    rate = y2 / np.maximum(m2, 1)
    part = (
        m2 / np.bincount(story, m2)[story]
    )  # the version's share of the story's views
    var = np.where(m2 > 1, rate * (1 - rate) / np.maximum(m2 - 1, 1), 0)
    everyone = np.bincount(story, part**2 * var)[story]
    mine = (1 - r.later * part) ** 2 * var
    others = r.later**2 * (everyone - part**2 * var)
    noise = (mine + others) / np.maximum(r.after, 1e-9) ** 2
    pooled, k = r.rules["bayes"], r.info["k"]
    return errors(*(v[use] for v in (r.n, r.own, pooled, r.later, noise)), k)


def curve(films, flights, headlines):
    f = films.groupby("film")[["yes", "n"]].sum()
    one = np.zeros(len(f), int)
    key = ["origin", "dest", "airline", "number"]
    g = flights.sort_values("month").groupby(key)
    g = g.agg(yes=("yes", "sum"), n=("n", "sum"), hour=("hour", "last"))
    for half in range(10):
        rng = choices.rng(4, half)
        yield halve(f.yes.to_numpy(), f.n.to_numpy(), one, rng).assign(
            choice="films", half=half
        )
        yield halve(
            g.yes.to_numpy(), g.n.to_numpy(), g.hour.to_numpy() - 5, rng
        ).assign(choice="flights", half=half)
        yield halve_stories(headlines, half).assign(choice="headlines", half=half)


def one_route(r):
    """The flights on offer on the busiest route where the own average picked one with
    fewer than ten trips.
    """
    own = choices.choose(r, r.own, 1)
    busiest = own[np.argmax(np.where(r.n[own] < 10, r.after[own], 0))]
    on = r.block == r.block[busiest]
    table = r.names[on].assign(trips=r.n[on], own=r.own[on], later=r.later[on])
    table = table.assign(later_trips=r.later_n[on], k=r.info["k"])
    return table.assign(**{rule: score[on] for rule, score in r.rules.items()})


def examples(films, headline):
    """Cases by rule, so that nobody picked them for their outcome.

    film        of the perfect records of three ratings or more at the start of any of the
                years, the one rated most often during that year
    typical     in the first half of the views, the winner closest to the average one in its
                clicks and in its promise
    outlier     the biggest promise there, in a story with a typical number of clicks or more
    """
    best = None
    for year, r in films.items():
        perfect = np.flatnonzero((r.own == 1) & (r.n >= 3))
        row = perfect[np.argmax(r.later_n[perfect])]
        if best is None or r.later_n[row] > best["later_rows"]:
            best = case("film", r, row, r.names.title[row]) | {"round": year}
    yield best
    won = choices.choose(headline, headline.own, 1)
    clicks, promise = headline.n[won], headline.own[won]
    average = np.average(promise, weights=headline.before[won])
    far = np.abs(np.log(clicks / np.median(clicks))) + np.abs(np.log(promise / average))
    big = np.where(clicks >= np.median(clicks), promise, 0)
    for what, row in (
        ("typical", won[np.argmin(far)]),
        ("outlier", won[np.argmax(big)]),
    ):
        text = headline.names.headline.iloc[row]
        yes = headline.info["yes"][row]
        yield case(what, headline, row, text) | {"yes": yes, "round": 0}


def case(what, r, i, name):
    return {
        "case": what, "name": name, "rows": r.n[i], "own": r.own[i],
        "bayes": r.rules["bayes"][i], "later": r.later[i], "later_rows": r.later_n[i],
    }  # fmt: skip


def main():
    data = [choices.load(name) for name in ("films", "flights", "headlines")]
    makers = (choices.film_round, choices.flight_round, choices.headline_round)
    rows, kept = [], {}
    for name, d, make, rounds in zip(
        choices.PICKS, data, makers, (choices.YEARS, choices.MONTHS, choices.HALVES)
    ):
        for at in rounds:
            r = make(d, at)
            found = {name: choices.results(name, r)}
            if name == "flights":
                found["layover"] = choices.layover(r)
            rows += [
                {"choice": c, "round": at} | row for c in found for row in found[c]
            ]
            kept.setdefault(name, {})[at] = r
        print(name, "done", flush=True)
    picks = pd.DataFrame(rows)
    picks.to_csv(CACHE / "picks.csv", index=False, float_format="%.6g")
    show = ["says", "gets", "rows", "same", "k", "lam", "ratio"]
    print(
        picks.groupby(["choice", "rule"], sort=False)[show].mean().round(4).to_string()
    )
    named = pd.DataFrame(examples(kept["films"], kept["headlines"][0]))
    named.to_csv(CACHE / "examples.csv", index=False, float_format="%.6g")
    route = one_route(kept["flights"][choices.MONTHS[-1]]).sort_values("trips")
    route.to_csv(CACHE / "route.csv", index=False, float_format="%.6g")
    print(named.to_string(), route.round(3).to_string(), sep="\n")
    errors_by_bin = pd.concat(curve(*data))
    errors_by_bin.to_csv(CACHE / "curve.csv", index=False, float_format="%.6g")
    mean = errors_by_bin.groupby(
        ["choice", pd.cut(errors_by_bin.x, EDGES)], observed=True
    ).mean(numeric_only=True)
    print(
        mean.assign(saved=1 - mean.pooled / mean.own, theory=1 / (1 + mean.x))
        .round(4)
        .to_string()
    )


if __name__ == "__main__":
    main()
