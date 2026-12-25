"""Score the mixture of experts against simpler and stronger rivals on six data sets.

    cd posts/mixture-of-experts
    ../../.venv-ensembles/bin/python src/fetch_data.py
    caffeinate -i ../../.venv-ensembles/bin/python src/run_benchmark.py

Every score is on rows that the model never saw, in five folds. The two big data sets go
through them once, and the others three times, with new folds each time. Three more folds
inside each training part choose the number of experts, 1, 2, 4 or 8. It takes two hours or
so on eight cores.
Finished jobs stay in data/parts/ (ignored by git), so a stopped run picks up where it
left off. The results go to cache/:

- scores.csv: one row per data set, model and test fold.
- found.npz: which expert has the weight where, in five runs on bikes and five on houses.
- starts.csv: whether one start, and five, found the rules in 200 made-up data sets.
- timing.csv: the seconds that each model takes on one fold of bikes, running alone. The
  seconds in scores.csv come from a full machine, and are several times as long.
"""

import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")  # one core per job

import time  # noqa: E402
import warnings  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from moe import (  # noqa: E402
    LIGHT,
    MixtureOfExpertsClassifier,
    MixtureOfExpertsRegressor,
)
from sklearn.cluster import KMeans  # noqa: E402
from sklearn.compose import make_column_transformer  # noqa: E402
from sklearn.datasets import load_breast_cancer, load_digits  # noqa: E402
from sklearn.ensemble import (  # noqa: E402
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
)
from sklearn.linear_model import LogisticRegression, Ridge  # noqa: E402
from sklearn.metrics import log_loss  # noqa: E402
from sklearn.model_selection import (  # noqa: E402
    GridSearchCV,
    GroupKFold,
    KFold,
    StratifiedKFold,
)
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import (  # noqa: E402
    FunctionTransformer,
    OneHotEncoder,
    StandardScaler,
)

POST = Path(__file__).resolve().parents[1]
PARTS = POST / "data" / "parts"
NAMES = ("crash", "bikes", "houses", "forest", "digits", "tumours")
FOLDS = 5
BIG = ("bikes", "houses")  # these go through the folds once, the others three times
SEEDS = range(5)  # runs that look for groups in all the bikes, and in all the houses


def load(name):
    """The inputs, the answers, how to scale the inputs, and rows that must stay together."""
    scale, groups = StandardScaler(), None
    if name == "crash":
        d = pd.read_csv(POST / "data" / "crash.csv")
        X, y = d[["times"]], d["accel"]
    elif name == "bikes":
        d = pd.read_csv(POST / "data" / "bikes.csv")
        names = ["hr", "mnth", "weathersit"]
        numbers = ["yr", "workingday", "temp", "atemp", "hum", "windspeed"]
        X, y = d[names + numbers], d["cnt"]
        one_hot = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
        scale = make_column_transformer((one_hot, names), (StandardScaler(), numbers))
        # Hours of one week share their weather, so a week is never split over two folds.
        groups = (pd.to_datetime(d["dteday"]) - pd.Timestamp("2011-01-01")).dt.days // 7
    elif name == "houses":
        d = pd.read_csv(POST / "data" / "houses.csv")
        # The census cut every price off at $500,000. That is not a price that a line can
        # follow, and an expert would happily spend itself on it, so those rows go.
        d = d[d["MedHouseVal"] < 5]
        X, y = d.drop(columns="MedHouseVal"), 100 * d["MedHouseVal"]  # thousands of $
        # A few districts average hundreds of people per home; logs keep them in reach.
        skewed = ["AveRooms", "AveBedrms", "Population", "AveOccup"]
        logs = make_column_transformer(
            (FunctionTransformer(np.log), skewed), remainder="passthrough"
        )
        scale = make_pipeline(logs, StandardScaler())
    elif name == "forest":
        d = pd.read_csv(POST / "data" / "forest.csv")
        X, y = d.drop(columns="Cover_Type"), d["Cover_Type"]
    else:
        X, y = (load_digits if name == "digits" else load_breast_cancer)(
            return_X_y=True
        )
        X = pd.DataFrame(X)
    return X, y.to_numpy() if hasattr(y, "to_numpy") else y, scale, groups


def is_number(name):
    return name in ("crash", "bikes", "houses")


class Shuffled:
    """Four models of one kind, each trained on a random quarter with the same mix."""

    def __init__(self, model, folds):
        self.model, self.folds = model, folds

    def fit(self, X, y):
        self.members = [
            type(self.model)(**self.model.get_params()).fit(X[rows], y[rows])
            for _, rows in self.folds.split(X, y)
        ]
        self.classes_ = getattr(self.members[0], "classes_", None)
        return self

    def predict_proba(self, X):
        return np.mean([m.predict_proba(X) for m in self.members], axis=0)

    def predict(self, X):
        if self.classes_ is None:
            return np.mean([m.predict(X) for m in self.members], axis=0)
        return self.classes_[self.predict_proba(X).argmax(axis=1)]


class FixedGroups:
    """K-means finds the groups, one model learns each, and that is that: one round."""

    def _first_groups(self, X, rng):
        return KMeans(self.n_experts, n_init=10, random_state=0).fit_predict(X)


class GroupedRegressor(FixedGroups, MixtureOfExpertsRegressor):
    pass


class GroupedClassifier(FixedGroups, MixtureOfExpertsClassifier):
    pass


def contenders(number, inner):
    """Every model by name. The inner folds choose the number of groups or experts."""
    alone = Ridge(LIGHT) if number else LogisticRegression(max_iter=1000)
    quarters = (KFold if number else StratifiedKFold)(4, shuffle=True, random_state=0)
    Grouped = GroupedRegressor if number else GroupedClassifier
    Mixture = MixtureOfExpertsRegressor if number else MixtureOfExpertsClassifier
    Trees = HistGradientBoostingRegressor if number else HistGradientBoostingClassifier
    sizes = {"n_experts": [1, 2, 4, 8]}
    return {
        "one model": alone,
        "same mix": Shuffled(alone, quarters),
        "groups": GridSearchCV(Grouped(n_init=1, max_iter=1), sizes, cv=inner),
        "mixture": GridSearchCV(Mixture(random_state=0), sizes, cv=inner),
        # Many small steps. In 100 larger ones, the default, the trees come apart on the
        # forest's rarest labels, and these settings do as well or better on the big sets.
        "boosted trees": Trees(learning_rate=0.03, max_iter=1000, random_state=0),
    }


def job(name, repeat, fold):
    """Train every contender on four folds and score it on the fifth."""
    warnings.simplefilter("ignore")
    X, y, scale, weeks = load(name)
    number = is_number(name)
    if weeks is not None:
        outer = GroupKFold(FOLDS, shuffle=True, random_state=repeat)
    else:
        folds = KFold if number else StratifiedKFold
        outer = folds(FOLDS, shuffle=True, random_state=repeat)
    train, test = list(outer.split(X, y, weeks))[fold]
    # Every model sees the same scaled inputs, scaled by what the training part shows.
    A, B = scale.fit_transform(X.iloc[train]), scale.transform(X.iloc[test])
    if weeks is not None:
        inner = list(GroupKFold(3).split(A, y[train], weeks.iloc[train]))
    else:
        inner = folds(3, shuffle=True, random_state=0)
    rows = []
    for label, model in contenders(number, inner).items():
        start = time.time()
        model.fit(A, y[train])
        seconds = round(time.time() - start, 2)
        chosen = [*getattr(model, "best_params_", {}).values()] or [None]
        row = {"model": label, "seconds": seconds, "chosen": chosen[0]}
        rows.append(row | scores(model, B, y[test], number))
    if name == "bikes":
        # Split by hand: one line for working days, and one for days off.
        answer = np.zeros(len(test))
        a, b = (X["workingday"].iloc[part].to_numpy() for part in (train, test))
        for day in (0, 1):
            line = Ridge(LIGHT).fit(A[a == day], y[train][a == day])
            answer[b == day] = line.predict(B[b == day])
        rows.append({"model": "by hand"} | misses(y[test], answer))
    return pd.DataFrame(rows).assign(data=name, repeat=repeat, fold=fold)


def misses(truth, answer):
    miss = answer - truth
    return {"error": np.abs(miss).mean(), "other": np.sqrt((miss**2).mean())}


def scores(model, X, y, number):
    """`error` is what the post reports; `other` checks that a second score agrees."""
    if number:
        return misses(y, model.predict(X))
    wrong = 100 * (model.predict(X) != y).mean()
    return {"error": wrong, "other": log_loss(y, model.predict_proba(X))}


def piece(name, repeat, fold):
    path = PARTS / f"{name}_{repeat}_{fold}.csv"
    if not path.exists():
        unfinished = path.with_suffix(".unfinished")
        job(name, repeat, fold).to_csv(unfinished, index=False)
        unfinished.replace(path)  # only a whole file gets the final name
    return path


def found(name, seed):
    """Four experts on all the bikes, or all the houses: who has the weight where?"""
    path = PARTS / f"found_{name}_{seed}.npz"
    if not path.exists():
        X, y, scale, _ = load(name)
        A = scale.fit_transform(X)
        model = MixtureOfExpertsRegressor(n_experts=4, random_state=seed).fit(A, y)
        np.savez(path, score=model.scores_[-1], weights=model.gate_weights(A))
    return path


def for_the_figure():
    """What the figure draws from those runs, with the best run first."""
    runs = {}
    for name in BIG:
        loaded = [np.load(found(name, seed)) for seed in SEEDS]
        loaded.sort(key=lambda run: -run["score"])
        runs[name] = [run["weights"] for run in loaded]

    bikes, rentals, _, _ = load("bikes")
    when = [bikes["workingday"].to_numpy(), bikes["hr"].to_numpy()]

    def by_hour(table):
        """One row per kind of day and hour: 0:00 to 23:00 on days off, then the rest."""
        return pd.DataFrame(table).groupby(when).mean().to_numpy()

    houses, prices, _, _ = load("houses")
    return {
        "bikes/weights": [by_hour(weights) for weights in runs["bikes"]],
        "bikes/rentals": by_hour(rentals).ravel(),
        "houses/leader": [w.argmax(axis=1).astype(np.uint8) for w in runs["houses"]],
        "houses/place": houses[["Longitude", "Latitude"]].to_numpy(np.float32),
        "houses/price": prices.astype(np.float32),
    }


def two_rules(seed, n=1500):
    """Made-up rows: one line holds for them on the left, and another on the right."""
    rng = np.random.default_rng(seed)
    X = rng.uniform(-3, 3, (n, 2))
    right = rng.random(n) < 1 / (1 + np.exp(-4 * X[:, 0]))  # the true gate: slope 4
    y = np.where(right, 2 + 3 * X[:, 1], -1 - 2 * X[:, 1]) + rng.normal(0, 0.5, n)
    return X, y


def misses_the_rules(seed, n_init):
    """The true noise is 0.5: an expert much further off has not found its rule."""
    model = MixtureOfExpertsRegressor(n_init=n_init, random_state=seed)
    return model.fit(*two_rules(seed)).noise_.max() > 0.6


def starts():
    """How often do one start and five starts miss two rules that are known to be there?"""
    path = PARTS / "starts.csv"
    if not path.exists():
        rows = [
            {"seed": s, "starts": n, "missed": misses_the_rules(s, n)}
            for s in range(200)
            for n in (1, 5)
        ]
        pd.DataFrame(rows).to_csv(path, index=False)
    return path


def timing():
    """One fold of bikes with nothing else running, for times that mean something."""
    path = PARTS / "timing.csv"
    if not path.exists():
        job("bikes", 0, 0)[["model", "seconds"]].dropna().to_csv(path, index=False)
    return path


def main():
    PARTS.mkdir(parents=True, exist_ok=True)
    (POST / "cache").mkdir(exist_ok=True)
    # The slow data sets first, so that they do not hold up the end.
    order = [*BIG, *(name for name in NAMES if name not in BIG)]
    passes = {name: 1 if name in BIG else 3 for name in NAMES}
    todo = [(n, r, f) for n in order for r in range(passes[n]) for f in range(FOLDS)]
    with ProcessPoolExecutor(8) as pool:
        waiting = {
            pool.submit(found, n, s): ("found", n, s) for n in BIG for s in SEEDS
        }
        waiting |= {pool.submit(piece, *task): task for task in todo}
        waiting[pool.submit(starts)] = ("starts",)
        for i, done in enumerate(as_completed(waiting), 1):
            done.result()
            print(f"{i}/{len(waiting)}", *waiting[done], flush=True)
    table = pd.concat([pd.read_csv(piece(*task)) for task in sorted(todo)])
    table.round(4).to_csv(POST / "cache" / "scores.csv", index=False)
    pd.read_csv(starts()).to_csv(POST / "cache" / "starts.csv", index=False)
    pd.read_csv(timing()).to_csv(POST / "cache" / "timing.csv", index=False)
    np.savez_compressed(POST / "cache" / "found.npz", **for_the_figure())


if __name__ == "__main__":
    main()
