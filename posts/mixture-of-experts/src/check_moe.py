"""Check moe.py: scikit-learn's own tests, and the maths behind the training loop.

.venv-ensembles/bin/python posts/mixture-of-experts/src/check_moe.py
"""

import warnings

import numpy as np
import pandas as pd
import torch
from moe import MixtureOfExpertsClassifier, MixtureOfExpertsRegressor
from run_benchmark import POST, misses_the_rules, two_rules
from sklearn.base import is_regressor
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.utils import all_estimators
from sklearn.utils.estimator_checks import check_estimator
from sklearn.utils.validation import has_fit_parameter


def scikit_learn_checks():
    """The tests that scikit-learn runs on its own models."""
    for model in (MixtureOfExpertsClassifier(), MixtureOfExpertsRegressor()):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            results = check_estimator(model, on_fail="raise", on_skip=None)
        passed = sum(r["status"] == "passed" for r in results)
        skipped = [r["check_name"] for r in results if r["status"] == "skipped"]
        print(f"{type(model).__name__}: {passed} checks passed, skipped {skipped}")


def finds_the_truth():
    """On rows made by two known experts and a known gate, it gets all three back."""
    X, y = two_rules(0, 4000)
    # An exact gate: with a rough one, the score may dip a little as training ends. The
    # imaginary rows still cost it a hair.
    gate = LogisticRegression(alpha=1e-4, solver="newton-cholesky", tol=1e-10)
    model = MixtureOfExpertsRegressor(Ridge(1e-6), gate, tol=1e-9, random_state=0)
    model.fit(X, y)
    a, b = np.argsort([e.coef_[1] for e in model.experts_])
    left, right = model.experts_[a], model.experts_[b]
    gate = model.gate_.coef_[0] * (1 if b == 1 else -1)
    print(f"left:  {left.intercept_:.2f}, {left.coef_.round(2)}; truth -1, [0, -2]")
    print(f"right: {right.intercept_:.2f}, {right.coef_.round(2)}; truth 2, [0, 3]")
    print(f"gate:  {gate.round(2)}; truth [4, 0]")
    print(f"noise: {model.noise_.round(3)}; truth 0.5")
    assert np.allclose(left.coef_, [0, -2], atol=0.05)
    assert np.allclose(right.coef_, [0, 3], atol=0.05)
    assert np.allclose(gate, [4, 0], atol=0.5)
    assert np.allclose(model.noise_, 0.5, atol=0.03)
    dips = np.diff(model.scores_).min()
    print(f"{model.n_iter_} rounds; the score never falls: smallest step {dips:.1e}")
    assert dips > -1e-6


def escapes_bad_starts():
    """A single start often misses the two rules; five seldom do."""
    missed = {n: sum(misses_the_rules(seed, n) for seed in range(20)) for n in (1, 5)}
    print("missed on this many of 20 made-up data sets, by number of starts:", missed)
    assert missed[5] <= 2 < missed[1]


def stops_when_done():
    """On labels, training can crawl. Where it stops, more patience gains little."""
    X, y = load_breast_cancer(return_X_y=True)
    X = StandardScaler().fit_transform(X)
    alone = MixtureOfExpertsClassifier(n_experts=1).fit(X, y).scores_[-1]
    rounds, shares = [], []
    for seed in range(8):
        start = {"n_init": 1, "random_state": seed}
        usual = MixtureOfExpertsClassifier(**start).fit(X, y)
        patient = MixtureOfExpertsClassifier(**start, tol=3e-5, max_iter=5000).fit(X, y)
        rounds.append((usual.n_iter_, patient.n_iter_))
        shares.append((usual.scores_[-1] - alone) / (patient.scores_[-1] - alone))
    print("rounds until it stops, as it comes and with more patience:", rounds)
    print("part of the patient run's gain:", np.round(shares, 2))
    assert min(shares) > 0.9


def stops_at_a_peak():
    """Written out by hand in PyTorch, the likelihood has slope 0 where training stops."""
    X, y = two_rules(1)
    regressor = MixtureOfExpertsRegressor(
        Ridge(1e-9),
        LogisticRegression(alpha=1e-9, max_iter=5000, tol=1e-10),
        n_experts=3,
        max_iter=3000,
        tol=1e-8,
        random_state=0,
    ).fit(X, y)
    label = (y > np.median(y)).astype(int)
    classifier = MixtureOfExpertsClassifier(
        LogisticRegression(alpha=1.0, max_iter=5000, tol=1e-10),
        LogisticRegression(alpha=1.0, max_iter=5000, tol=1e-10),
        max_iter=3000,
        tol=1e-8,
        random_state=0,
    ).fit(X, label)
    T, Y, L = torch.tensor(X), torch.tensor(y), torch.tensor(label)

    def leaf(*arrays):
        return [
            torch.tensor(np.asarray(a), dtype=torch.float64, requires_grad=True)
            for a in arrays
        ]

    # Regression: log of the sum over experts of (gate's weight) x (normal density).
    gate_w, gate_b, w, b, log_noise = leaf(
        regressor.gate_.coef_,
        regressor.gate_.intercept_,
        [e.coef_ for e in regressor.experts_],
        [e.intercept_ for e in regressor.experts_],
        np.log(regressor.noise_),
    )
    log_gate = torch.log_softmax(T @ gate_w.T + gate_b, 1)
    log_density = torch.distributions.Normal(T @ w.T + b, log_noise.exp()).log_prob(
        Y[:, None]
    )
    score = torch.logsumexp(log_gate + log_density, 1).mean()
    # Each expert's imaginary row, missed by a tenth of y's spread, counts as one more row.
    missed = torch.tensor(y.std() / 10)
    imaginary = torch.distributions.Normal(0, log_noise.exp()).log_prob(missed).sum()
    (score + imaginary / len(X)).backward()
    slope = max(p.grad.abs().max().item() for p in (gate_w, gate_b, w, b, log_noise))
    print(
        f"regressor: score {score.item():.6f} by hand, {regressor.scores_[-1]:.6f} in moe.py; steepest slope {slope:.1e}"
    )
    assert abs(score.item() - regressor.scores_[-1]) < 1e-6 and slope < 1e-3

    # Classification, two labels: the same sum, with each model's penalty taken off.
    gate_w, gate_b, w, b = leaf(
        classifier.gate_.coef_[0],
        classifier.gate_.intercept_[0],
        [e.coef_[0] for e in classifier.experts_],
        [e.intercept_[0] for e in classifier.experts_],
    )
    second = T @ gate_w + gate_b
    log_gate = torch.nn.functional.logsigmoid(torch.stack([-second, second], 1))
    side = (2 * L - 1)[:, None]
    log_chance = torch.nn.functional.logsigmoid(side * (T @ w.T + b))
    total = torch.logsumexp(log_gate + log_chance, 1).sum()
    (total - (gate_w**2).sum() / 2 - (w**2).sum() / 2).backward()
    slope = max(p.grad.abs().max().item() for p in (gate_w, gate_b, w, b)) / len(X)
    print(
        f"classifier: score {total.item() / len(X):.6f} by hand, {classifier.scores_[-1]:.6f} in moe.py; steepest slope {slope:.1e}"
    )
    assert abs(total.item() / len(X) - classifier.scores_[-1]) < 1e-6 and slope < 1e-3


def keeps_every_expert():
    """Repeated rows cost no expert, and a setting changed after training does nothing."""
    rng = np.random.default_rng(0)
    # Most rows are the same. The answers go down to 2 and up again, so one line won't do.
    X = rng.choice(5, size=400, p=[0.8, 0.05, 0.05, 0.05, 0.05]).astype(float)[:, None]
    y = 5 * np.abs(X[:, 0] - 2) + rng.normal(size=400)
    off = []
    for seed in range(20):
        model = MixtureOfExpertsRegressor(random_state=seed).fit(X, y)
        off.append(np.abs(model.predict(np.arange(5.0)[:, None]) - [10, 5, 0, 5, 10]))
    print(f"a V in repeated rows: 20 models are off by {np.max(off):.1f} at most")
    assert np.max(off) < 1
    answers = model.predict(X)
    assert np.allclose(model.set_params(n_experts=1).predict(X), answers)


def shakes_off_the_first_guess():
    """With few rows and many inputs, a gate could learn a firm first guess by heart."""
    rng = np.random.default_rng(0)
    slopes = rng.normal(size=(2, 30)) * (rng.random((2, 30)) < 0.3)
    X = rng.normal(size=(1300, 30))
    right = X[:, 0] + X[:, 1] > 0
    y = np.where(right, 2 + X @ slopes[0], X @ slopes[1] - 2) + rng.normal(0, 0.5, 1300)
    few, rest = slice(300), slice(300, None)
    alone = Ridge(0.01).fit(X[few], y[few])
    model = MixtureOfExpertsRegressor(random_state=0).fit(X[few], y[few])
    off = [np.abs(m.predict(X[rest]) - y[rest]).mean() for m in (alone, model)]
    print(f"300 rows, 30 inputs: one line is off by {off[0]:.2f}, two by {off[1]:.2f}")
    assert off[1] < off[0] / 2


def stays_off_the_spike():
    """No expert stakes everything on a few rows that it happens to fit exactly."""
    crash = pd.read_csv(POST / "cache" / "crash.csv")
    X, y = StandardScaler().fit_transform(crash[["times"]]), crash["accel"].to_numpy()
    least = [
        MixtureOfExpertsRegressor(n_experts=8, random_state=seed).fit(X, y).noise_.min()
        for seed in range(5)
    ]
    print("the crash, 8 experts: least noise in g", np.round(least, 1))
    assert min(least) > 0.02 * y.std()


def repeats_itself():
    """The same random_state gives the same model, even with experts that use chance."""
    X, y = two_rules(4, 300)
    forest = RandomForestRegressor(5, max_depth=3)
    gate = RandomForestClassifier(5, max_depth=3)
    settings = {"n_init": 1, "max_iter": 5, "random_state": 0}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        a, b = (
            MixtureOfExpertsRegressor(forest, gate, **settings).fit(X, y)
            for _ in range(2)
        )
        mine = forest.set_params(random_state=7)
        c = MixtureOfExpertsRegressor(mine, gate, **settings).fit(X, y)
    assert np.array_equal(a.predict(X), b.predict(X))
    assert a.experts_[0].random_state != a.experts_[1].random_state
    assert [expert.random_state for expert in c.experts_] == [7, 7]
    print("two trainings agree, and a seed that you set stays")


def refuses_nonsense():
    """A setting below 1 gets a clear error."""
    X, y = two_rules(5, 50)
    for setting in ("n_experts", "n_init", "max_iter"):
        try:
            MixtureOfExpertsRegressor(**{setting: 0}).fit(X, y)
        except ValueError as error:
            print(error)
            assert setting in str(error)
        else:
            raise AssertionError(f"{setting}=0 went through")


def takes_other_models():
    """Any scikit-learn model whose fit accepts sample_weight can be an expert or a gate."""
    X, y = two_rules(3, 300)
    # Some models refuse numbers below zero, and one refuses a second column.
    X, y = X[:, 1:] - X.min(), y - y.min() + 1
    label = (y > np.median(y)).astype(int)
    quick = {"n_init": 1, "max_iter": 3, "random_state": 0}
    tried = {"numbers": 0, "labels": 0, "gate": 0}
    for name, Model in all_estimators(type_filter=["regressor", "classifier"]):
        try:
            other = Model()
        except TypeError:  # it needs to be given another model first
            continue
        weighs_rows = has_fit_parameter(other, "sample_weight")
        if not weighs_rows or name.startswith("MultiTask"):
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            # Support vector machines fail unless each expert gets a copy of its credit.
            if is_regressor(other):
                MixtureOfExpertsRegressor(expert=other, **quick).fit(X, y).predict(X)
                tried["numbers"] += 1
            elif hasattr(other, "predict_proba"):
                MixtureOfExpertsClassifier(expert=other, **quick).fit(X, label)
                tried["labels"] += 1
                gated = MixtureOfExpertsRegressor(gate=other, **quick).fit(X, y)
                assert np.allclose(gated.gate_weights(X).sum(axis=1), 1)
                tried["gate"] += 1
    print("models that work, by what they were used for:", tried)
    assert min(tried.values()) > 15


def fits_in():
    """Pipelines, grid search, one expert, and experts of another kind."""
    X, y = two_rules(2, 600)
    model = make_pipeline(StandardScaler(), MixtureOfExpertsRegressor(random_state=0))
    search = GridSearchCV(
        model, {"mixtureofexpertsregressor__n_experts": [1, 2, 3]}
    ).fit(X, y)
    print("grid search picks", search.best_params_)
    one = MixtureOfExpertsRegressor(n_experts=1).fit(X, y)
    assert np.allclose(one.predict(X), Ridge(0.01).fit(X, y).predict(X))
    # Forests never stop trading credit, so cap their rounds.
    forest = RandomForestClassifier(20, max_depth=3, random_state=0)
    model = MixtureOfExpertsClassifier(forest, forest, max_iter=20, random_state=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        assert model.fit(X, y > 0).score(X, y > 0) > 0.9


if __name__ == "__main__":
    for check in (
        scikit_learn_checks,
        finds_the_truth,
        escapes_bad_starts,
        stops_when_done,
        stops_at_a_peak,
        keeps_every_expert,
        shakes_off_the_first_guess,
        stays_off_the_spike,
        repeats_itself,
        refuses_nonsense,
        takes_other_models,
        fits_in,
    ):
        print(f"\n{check.__doc__.splitlines()[0]}")
        check()
    print("\nall checks passed")
