"""Three choices on real data, made from the rows known at the time and scored on later ones.

    films       recommend 100 films, from every rating before a year; scored on that year
    flights     book one flight on every route, from the three months before; scored on
                the next month
    headlines   run one version of every story, from a random half of its views; scored on
                the other half

Each choice comes in rounds. A round lists its groups with the forecasts of every rule, so
all rules see the same rows and choose from the same groups.
"""

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import pool
from scipy.special import expit

DATA = Path(__file__).resolve().parents[1] / "data"
CUTS = {"films": (5, 10, 20, 50, 100, 200), "flights": (5, 10, 20, 50)}
YEARS, MONTHS, HALVES = range(2014, 2024), range(4, 13), range(20)
PICKS = {"films": 100, "flights": 1, "headlines": 1}


@dataclass
class Round:
    """One entry per group, in every array."""

    names: pd.DataFrame
    n: np.ndarray  # rows known when choosing
    own: np.ndarray  # their average
    later: np.ndarray  # the average of the rows that came after
    later_n: np.ndarray
    block: np.ndarray  # the choice it belongs to, -1 if it was not on offer
    before: np.ndarray  # the weight of its choice when averaging promises
    after: np.ndarray  # and when averaging results
    best: int  # 1 to pick high forecasts, -1 to pick low ones
    rules: dict = field(default_factory=dict)  # the forecasts
    info: dict = field(default_factory=dict)  # what was learned or tuned


def load(name):
    return pd.read_csv(DATA / f"{name}.csv")


def rng(*key):
    return np.random.default_rng(np.random.SeedSequence([2026, *key]))


def add_models(r, yes, n, near, seed):
    """The two pooled forecasts of a yes-or-no outcome."""
    rate, k = pool.fit(yes, n, near)
    r.rules["bayes"] = pool.forecast(n, yes / n, rate[near], k)
    lam = pool.tune(yes, n, near, rng(1, *seed))
    r.rules["ridge"] = expit(pool.ridge(yes, n, near, lam)[0])
    r.info |= {"k": k, "lam": lam}
    return rate


def join(known, after):
    """The groups known before, with what came later where they turn up again."""
    after = after[["yes", "n"]].reindex(known.index).fillna(0)
    yes, n = (known[c].to_numpy(int) for c in ("yes", "n"))
    later = np.divide(after.yes, after.n, out=np.zeros(len(n)), where=after.n > 0)
    return yes, n, np.asarray(later, float), after.n.to_numpy(int)


def film_round(d, year):
    known = d[d.year < year].groupby("film")[["yes", "n"]].sum()
    yes, n, later, later_n = join(known, d[d.year == year].set_index("film"))
    names = d.drop_duplicates("film").set_index("film").title.loc[known.index]
    one = np.ones(len(n))
    block = np.where(later_n > 0, 0, -1)
    r = Round(names.reset_index(), n, yes / n, later, later_n, block, one, one, 1)
    rate = add_models(r, yes, n, np.zeros(len(n), int), (0, year))
    r.info["near"] = rate[0]
    return r


def flight_round(d, month):
    key = ["origin", "dest", "airline", "number"]
    known = d[d.month.between(month - 3, month - 1)]
    hour = known.sort_values("month").groupby(key).hour.last()  # its latest schedule
    known = known.groupby(key)[["yes", "n"]].sum()
    yes, n, later, later_n = join(known, d[d.month == month].set_index(key))
    route = known.index.droplevel(["airline", "number"]).factorize()[0]
    offered = later_n > 0
    choices = np.bincount(route, offered)[route]  # flights to choose from on the route
    block = np.where(offered & (choices > 1), route, -1)
    busy = np.bincount(route, later_n)[route].astype(float)  # the route's traffic
    names = known.index.to_frame(index=False)
    r = Round(names, n, yes / n, later, later_n, block, busy, busy, -1)
    near = hour.loc[known.index].to_numpy(int) - 5  # 5 am is 0
    rate = add_models(r, yes, n, near, (1, month))
    r.rules["neighbours"] = rate[near]
    whole, k = pool.fit(yes, n, np.zeros(len(n), int))
    r.rules["bayes, one average"] = pool.forecast(n, yes / n, whole[0], k)
    return r


def by_story(story, yes, n):
    """Clicks against the story's average: its typical clicks, share of views and lift."""
    versions, clicks, views = (np.bincount(story, x) for x in (None, yes, n))
    share = n / (views / versions)[story]  # views over the story's mean, about 1
    typical = (clicks / versions)[story]  # clicks of an average version
    ratio = np.divide(yes / np.maximum(share, 1e-9), typical, out=np.ones(len(n)),
                      where=(typical > 0) & (n > 0))  # fmt: skip
    return typical, share, ratio, (clicks / views)[story]


def split_views(d, half):
    story = d.story.factorize()[0]
    yes, n = d.yes.to_numpy(int), d.n.to_numpy(int)
    y, m = pool.thin(yes, n, 0.5, rng(2, half))
    return story, y, m, yes - y, n - m


def headline_round(d, half):
    """Averages here are lifts: click rate over the story's click rate, 1 for no lift."""
    story, y, m, y2, m2 = split_views(d, half)
    typical, share, own, before = by_story(story, y, m)
    _, _, later, after = by_story(story, y2, m2)
    scored = (np.minimum(typical, by_story(story, y2, m2)[0]) > 0) & (m > 0) & (m2 > 0)
    whole = np.bincount(story, ~scored)[story] == 0  # a story with all its versions
    block = np.where(whole, story, -1)
    r = Round(d[["headline"]], typical, own, later, m2, block, before, after, 1)
    k = pool.fit_split(y[whole], share[whole], story[whole])
    r.rules["bayes"] = pool.forecast(typical, own, 1.0, k)
    kept = np.unique(story[whole], return_inverse=True)[1]
    lam = pool.tune(y[whole], m[whole], kept, rng(1, 2, half))
    r.rules["ridge"] = np.ones(len(own))
    r.rules["ridge"][whole] = (
        expit(pool.ridge(y[whole], m[whole], kept, lam)[0]) / before[whole]
    )
    r.info |= {"k": k, "lam": lam, "yes": y, "views": m}
    return r


def choose(r, score, size, cut=0):
    """The best groups of each choice. Groups under the cut come last. Ties go to the
    group with more rows, then to chance.
    """
    luck = rng(3).random(len(score))
    score = np.round(r.best * score, 10)  # so that rounding errors break no ties
    order = np.lexsort((luck, -r.n, -score, r.n < cut, r.block))
    order = order[r.block[order] >= 0]
    first = np.r_[True, np.diff(r.block[order]) != 0]
    place = np.arange(len(order)) - np.flatnonzero(first)[np.cumsum(first) - 1]
    return order[place < size]


def results(name, r):
    """What every rule promised about its picks, and what they delivered.

    `gets` counts every film alike, and every route or story by its traffic. `by_row`
    counts every later row alike, so that a film with many later ratings weighs more.
    """
    size, on = PICKS[name], r.block >= 0
    options = np.bincount(r.block[on])[r.block[on]]
    rows = [
        {
            "rule": "random",
            "gets": np.average(r.later[on], weights=r.after[on] / options),
        }
    ]
    rules = {"own": (r.own, 0)} | {rule: (s, 0) for rule, s in r.rules.items()}
    rules |= {f"own, {m}+ rows": (r.own, m) for m in CUTS.get(name, ())}
    own = choose(r, r.own, size)
    for rule, (score, cut) in rules.items():
        p = choose(r, score, size, cut)
        rows.append(
            {
                "rule": rule,
                "says": np.average(score[p], weights=r.before[p]),
                "gets": np.average(r.later[p], weights=r.after[p]),
                "by_row": np.average(r.later[p], weights=r.later_n[p]),
                "rows": np.median(r.n[p]),
                "same": np.isin(p, own).mean(),  # share of picks the own average makes
            }
        )
    learned = {k: v for k, v in r.info.items() if np.isscalar(v)}
    ratio = (
        r.later_n[on].sum() / (r.info["views"] if name == "headlines" else r.n).sum()
    )
    return [row | learned | {"ratio": ratio, "groups": on.sum()} for row in rows]


def layover(r, missed=4):
    """A yes-or-no call on every flight that flew again: take a longer layover?

    It costs 1 on every trip and a missed connection costs 4, so the layover pays when the
    chance of being late is above a quarter. Returns the cost of 100 trips by rule.
    """
    on = r.later_n > 0
    trips, late = r.later_n[on], (r.later * r.later_n)[on]
    rows, own = [], r.own[on] > 1 / missed
    for rule, score in ({"own": r.own} | r.rules).items():
        take = score[on] > 1 / missed
        cost = np.where(take, trips, missed * late)
        same = trips[take == own].sum() / trips.sum()  # where the own average agrees
        rows.append(
            {"rule": rule, "gets": 100 * cost.sum() / trips.sum(), "same": same}
        )
    ratio = trips.sum() / r.n.sum()
    return [row | {"k": r.info["k"], "ratio": ratio} for row in rows]
