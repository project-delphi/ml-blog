"""Train every model in the post five times on both data sets, and keep the answers.

    cd posts/bagging-blending-stacking-moe
    ../../.venv-ensembles/bin/python src/fetch_data.py
    caffeinate -i ../../.venv-ensembles/bin/python src/run_experiments.py

A little over an hour on ten cores. Each finished piece is kept in data/parts/ (ignored by
git), so a stopped run picks up where it left off; delete that folder to start over.
The last step gathers the pieces into the files a render reads:

- cache/predictions.npz: the label each method gives to each of the 10,000 test
  images, per data set and seed, and the true labels. The post counts mistakes itself.
- cache/examples.npz: test images that the gate sends to each expert, the share that each
  one gets, and the numbers behind the post's two worked examples, a digit and a boot.
- digit.png: that digit.
"""

import argparse
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib.image
import numpy as np
import torch
from ensembles import MixtureOfExperts, answers, bagging, blending, stacking, train
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.tree import DecisionTreeClassifier
from torch import nn

POST = Path(__file__).resolve().parents[1]
PARTS = POST / "data" / "parts"
DATASETS = ("mnist", "fashion")
SEEDS = range(5)
TREES = 50
EXPERTS = 4
MEMBERS = ("network", "forest", "neighbours")
DIGIT = 4425  # the test digit that the post works by hand
BOOT = 9193  # the test image in the mixture-of-experts diagram


def load(name):
    d = np.load(POST / "data" / f"{name}.npz")
    X, y = (d["X"] / 255).astype(np.float32), d["y"].astype(np.int64)
    return X[:60000], y[:60000], X[60000:], y[60000:]


def three_models(seed, jobs):
    return [
        MLPClassifier(128, max_iter=20, random_state=seed),
        RandomForestClassifier(100, random_state=seed, n_jobs=jobs),
        KNeighborsClassifier(5, n_jobs=jobs),
    ]


def trees(name, seed):
    """One tree on all the images, against 50 trees on redrawn images."""
    X, y, X_new, _ = load(name)
    one = DecisionTreeClassifier(random_state=seed).fit(X, y).predict_proba(X_new)
    model = DecisionTreeClassifier(random_state=seed)
    bag = bagging(model, X, y, X_new, TREES, np.random.default_rng(seed))
    return {"tree": one, "bagged trees": bag}


def combined(name, seed, jobs):
    """Three different models: alone, averaged, blended and stacked."""
    X, y, X_new, _ = load(name)
    models = three_models(seed, jobs)
    out = {}
    fifths, blend = blending(models, X, y, seed)
    out["blend"] = blend.predict_proba(answers(fifths, X_new))
    members, stack = stacking(models, X, y, seed)
    new = answers(members, X_new)
    out["stack"] = stack.predict_proba(new)
    alone = new.reshape(len(new), len(members), 10)
    out |= {member: alone[:, i] for i, member in enumerate(MEMBERS)}
    out["average"] = alone.mean(axis=1)
    # What the blend would score had its members trained on every image.
    out["blend, retrained"] = blend.predict_proba(new)
    # A combiner trained on images that the members had already learned from.
    seen = answers(members, X)
    out["leaky stack"] = (
        LogisticRegression(max_iter=1000).fit(seen, y).predict_proba(new)
    )
    own = seen.reshape(len(seen), len(members), 10).argmax(axis=2)
    out["own mistakes"] = (own != y[:, None]).mean(axis=0)
    return out


def torch_data(name):
    X, y, X_new, _ = load(name)
    return torch.tensor(X), torch.tensor(y), torch.tensor(X_new)


def gated(name, seed):
    """Logistic regressions: one, four averaged, and four behind a gate."""
    X, y, X_new = torch_data(name)
    out = {}
    torch.manual_seed(seed)
    out["logistic"] = predict(train(MixtureOfExperts(1), X, y), X_new)
    rng = np.random.default_rng(seed)
    copies = []
    for _ in range(EXPERTS):
        rows = torch.tensor(rng.integers(len(y), size=len(y)))
        copies.append(predict(train(MixtureOfExperts(1), X[rows], y[rows]), X_new))
    out["bagged logistic"] = np.mean(copies, axis=0)
    model = train(MixtureOfExperts(EXPERTS), X, y)
    out["experts"] = predict(model, X_new)
    with torch.no_grad():
        weights, chances = (part.numpy() for part in model.parts(X_new))
    out["gate"] = weights
    out["expert chances"] = chances
    out["top expert"] = chances[np.arange(len(chances)), weights.argmax(axis=1)]
    return out


def predict(model, X):
    with torch.no_grad():
        return model(X).numpy()


def convolutional(name, seed):
    """One small convolutional network, for scale."""
    X, y, X_new = torch_data(name)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    torch.manual_seed(seed)
    model = nn.Sequential(
        nn.Unflatten(1, (1, 28, 28)),
        nn.Conv2d(1, 32, 3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Conv2d(32, 64, 3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Flatten(),
        nn.Dropout(0.5),
        nn.Linear(64 * 7 * 7, 10),
        nn.Softmax(dim=1),
    ).to(device)
    # train() indexes with CPU batches, so hand it the data on the device in one piece.
    model = train(model, X.to(device), y.to(device), epochs=20).eval()
    with torch.no_grad():
        chances = [model(part.to(device)).cpu() for part in X_new.split(1000)]
    return {"convolutional": torch.cat(chances).numpy()}


def path_of(step, name, seed):
    return PARTS / f"{step.__name__}_{name}_{seed}.npz"


def piece(step, name, seed, *args):
    path = path_of(step, name, seed)
    if not path.exists():
        warnings.simplefilter("ignore", ConvergenceWarning)
        out = {k: v.astype(np.float32) for k, v in step(name, seed, *args).items()}
        # Renamed only once it is whole, so a run stopped mid-write leaves no broken piece.
        unfinished = path.with_suffix(".unfinished.npz")
        np.savez_compressed(unfinished, **out)
        unfinished.replace(path)
        print("done", path.stem, flush=True)


def gather():
    """Boil the pieces down to the small files that a render reads."""
    labels, examples = {}, {}
    for name in DATASETS:
        _, _, X_new, y_new = load(name)
        labels[f"{name}/truth"] = y_new.astype(np.uint8)
        runs = []
        for seed in SEEDS:
            run = {}
            for step in STEPS:
                run |= np.load(path_of(step, name, seed))
            # The same experts with the gate taken away: a plain average.
            run["experts, no gate"] = run["expert chances"].mean(axis=1)
            runs.append(run)
        for method in runs[0]:
            if method not in ("gate", "expert chances", "own mistakes"):
                given = np.array([run[method].argmax(axis=1) for run in runs])
                labels[f"{name}/{method}"] = given.astype(np.uint8)
        alone = np.array([run["expert chances"].argmax(axis=2).T for run in runs])
        labels[f"{name}/each expert"] = alone.astype(np.uint8)
        sent = np.array([run["gate"].argmax(axis=1) for run in runs])
        labels[f"{name}/sent to"] = sent.astype(np.uint8)
        labels[f"{name}/own mistakes"] = np.array([r["own mistakes"] for r in runs])
        labels[f"{name}/largest weight"] = np.array(
            [np.median(run["gate"].max(axis=1)) for run in runs]
        )
        # Seed 0: sixteen test images for each expert, drawn at random from those that
        # the gate sends to it, and the share of the 10,000 that it gets.
        sent = sent[0]
        rng = np.random.default_rng(0)
        rows = [rng.permutation(np.flatnonzero(sent == e))[:16] for e in range(EXPERTS)]
        examples[f"{name}/images"] = pixels(X_new[np.array(rows)])
        examples[f"{name}/share"] = np.bincount(sent, minlength=EXPERTS) / len(sent)
    digits, clothes = (load(name)[2] for name in DATASETS)
    big = np.kron(255 - pixels(digits[DIGIT]).reshape(28, 28), np.ones((10, 10)))
    matplotlib.image.imsave(POST / "digit.png", big, cmap="gray", vmin=0, vmax=255)
    run = np.load(path_of(combined, "mnist", 0))
    examples["digit chances"] = np.array([run[member][DIGIT] for member in MEMBERS])
    run = np.load(path_of(gated, "fashion", 0))
    examples["boot"] = pixels(clothes[BOOT])
    examples["boot weights"] = run["gate"][BOOT]
    examples["boot chances"] = run["expert chances"][BOOT]
    (POST / "cache").mkdir(exist_ok=True)
    np.savez_compressed(POST / "cache" / "predictions.npz", **labels)
    np.savez_compressed(POST / "cache" / "examples.npz", **examples)


def pixels(X):
    return (X * 255).round().astype(np.uint8)


STEPS = (trees, combined, gated, convolutional)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--only", choices=[step.__name__ for step in STEPS])
    args = parser.parse_args()
    PARTS.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(4)
    todo = [(name, seed) for seed in SEEDS for name in DATASETS]
    for step in (gated, convolutional):
        if args.only in (None, step.__name__):
            for name, seed in todo:
                piece(step, name, seed)
    if args.only in (None, "combined"):
        for name, seed in todo:
            piece(combined, name, seed, args.workers)
    if args.only in (None, "trees"):
        with ProcessPoolExecutor(args.workers) as pool:
            for job in [pool.submit(piece, trees, name, seed) for name, seed in todo]:
                job.result()
    missing = [
        job for job in todo for step in STEPS if not path_of(step, *job).exists()
    ]
    if missing:
        print(f"{len(missing)} pieces still to train, so cache/ is as it was")
    else:
        gather()
        print("cache/ and digit.png are up to date")


if __name__ == "__main__":
    main()
