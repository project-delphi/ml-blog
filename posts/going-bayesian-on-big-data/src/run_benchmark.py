"""The three choices, the error behind them, and one named case of each.

From the post's folder, after src/fetch_data.py (about five minutes):

    caffeinate -i ../../.venv-going-bayesian/bin/python src/run_benchmark.py

Writes five files into `cache/`:

    picks.csv      what every rule promised and delivered, by round
    curve.csv      squared error of a group's average, with and without its neighbours, by
                   the number of rows behind it (random halves of all rows)
    quarters.csv   k for headlines, by quarter of the stories from few clicks to many
    route.csv      every flight on one route, with its record and its forecasts
    examples.csv   a named film and a named headline
"""

import choices
import numpy as np
import pandas as pd
import pool

CACHE = choices.DATA.parent / "cache"
EDGES = 2.0 ** np.arange(18)  # bins of n: under 1, 1, 2 to 3, 4 to 7 and so on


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
    by = frame.groupby(np.digitize(n, EDGES))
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
    part = m2 / np.bincount(story, m2)[story]  # the version's share of the views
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


def quarters(d):
    """The k of headlines, fitted on a quarter of the stories at a time.

    A story's total says nothing about how its clicks split, so sorting by it is fair.
    """
    story, yes, n = d.story.factorize()[0], d.yes.to_numpy(int), d.n.to_numpy(int)
    typical, share, _, _ = choices.by_story(story, yes, n)
    clicks = pd.Series(typical).groupby(story).first()
    quarter = pd.qcut(clicks, 4, labels=False).to_numpy()[story]
    for q in range(4):
        use = quarter == q
        k = pool.fit_split(yes[use], share[use], story[use])
        yield {"quarter": q + 1, "clicks": np.median(typical[use]), "k": k}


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
    """Two cases by rule, so that nobody picked them for their outcome.

    film        of the own average's picks in all years, among those that 50 people or more
                rated during the year, the one with the median share of likes
    outlier     in the first half of the views, the biggest promise of a story's winner, in
                a story with a typical number of clicks or more
    """
    picked = [
        case("film", r, i, r.names.title[i]) | {"round": year}
        for year, r in films.items()
        for i in choices.choose(r, r.own, choices.PICKS["films"])
        if r.later_n[i] >= 50
    ]
    yield sorted(picked, key=lambda c: c["later"])[len(picked) // 2]
    won = choices.choose(headline, headline.own, 1)
    clicks = headline.n[won]
    i = won[np.argmax(np.where(clicks >= np.median(clicks), headline.own[won], 0))]
    yield case("outlier", headline, i, headline.names.headline.iloc[i]) | {"round": 0}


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
    mean = errors_by_bin.groupby(["choice", "bin"]).mean(numeric_only=True)
    print(
        mean.assign(saved=1 - mean.pooled / mean.own, theory=1 / (1 + mean.x))
        .round(4)
        .to_string()
    )
    by_clicks = pd.DataFrame(quarters(data[2]))
    by_clicks.to_csv(CACHE / "quarters.csv", index=False, float_format="%.6g")
    print(by_clicks.round(2).to_string())


if __name__ == "__main__":
    main()
