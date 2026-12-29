"""Run from this directory with the packages in requirements.txt."""

from pathlib import Path
from time import perf_counter
from urllib.request import urlretrieve
from zipfile import ZipFile

import numpy as np
import torch
from sklearn import (
    cluster,
    dummy,
    ensemble,
    linear_model,
    metrics,
    mixture,
    neighbors,
    svm,
    tree,
)
from threadpoolctl import threadpool_limits
from torch import nn

torch.set_num_threads(1)
torch.backends.mkldnn.enabled = False
limits = threadpool_limits(1)


def monthly(name):
    path = Path(name + ".zip")
    if not path.exists():
        urlretrieve(
            "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
            + name
            + "_CSV.zip",
            path,
        )
    rows = {}
    with ZipFile(path) as archive:
        for line in archive.read(archive.namelist()[0]).splitlines():
            date, *values = line.split(b",")
            if date == b"192607" or rows:
                rows[int(date)] = list(map(float, values))
                if date == b"202512":
                    break
    return rows


f = monthly("F-F_Research_Data_Factors")
p = monthly("25_Portfolios_5x5")
assert list(f) == list(p) and len(f) == 1194
f, p = (np.array(list(data.values())) for data in (f, p))
assert p.shape == (1194, 25) and min(f.min(), p.min()) > -99.99
y = (p.mean(1) - f[:, 3])[11:]
n = len(y) - 240
z = f[:, :3]
train = z[:-240]
z = (z - train.mean(0)) / train.std(0)
x = np.stack([z[i : i + 12] for i in range(len(y))]).reshape(len(y), -1)
X = torch.tensor(x, dtype=torch.float32).reshape(-1, 12, 3)


class Sequence(nn.Module):
    def __init__(self, name):
        super().__init__()
        self.name = name
        self.embed = nn.Linear(3, 16)
        self.out = nn.Linear(16, 1)
        if name in ("RNN", "LSTM"):
            self.layer = getattr(nn, name)(16, 16, batch_first=True)
        elif name == "Transformer":
            self.pos = nn.Parameter(torch.randn(12, 16) * 0.01)
            self.layer = nn.TransformerEncoderLayer(
                16, 2, 32, dropout=0, batch_first=True
            )
        elif name == "SSM":
            self.decay = nn.Parameter(torch.zeros(16))
        else:
            self.qkv = nn.Linear(16, 48)

    def forward(self, inputs):
        u = self.embed(inputs)
        if self.name in ("RNN", "LSTM"):
            h = self.layer(u)[0][:, -1]
        elif self.name == "Transformer":
            h = self.layer(u + self.pos)[:, -1]
        elif self.name == "SSM":
            h = 0
            for step in u.unbind(1):
                h = self.decay.sigmoid() * h + step
        else:
            q, k, v = self.qkv(u).chunk(3, -1)
            q, k = nn.functional.softplus(q[:, -1:]), nn.functional.softplus(k)
            kt = k.transpose(1, 2)
            h = ((q @ (kt @ v)) / (q @ kt.sum(-1, keepdim=True))).squeeze(1)
        return self.out(h)


def neural(name, binary, target):
    torch.manual_seed(7)
    if name == "MLP":
        model = nn.Sequential(
            nn.Flatten(), nn.Linear(36, 32), nn.ReLU(), nn.Linear(32, 1)
        )
    elif name == "CNN":
        model = nn.Sequential(
            nn.Unflatten(1, (1, 12)),
            nn.Conv2d(1, 8, (3, 3)),
            nn.ReLU(),
            nn.Flatten(),
            nn.Linear(80, 1),
        )
    else:
        model = Sequence(name)
    scale = 1 if binary else target.std()
    actual = torch.tensor(target / scale, dtype=torch.float32)
    opt = torch.optim.Adam(model.parameters(), lr=0.01)
    loss = nn.BCEWithLogitsLoss() if binary else nn.MSELoss()
    for _ in range(25):
        for idx in torch.randperm(n).split(64):
            opt.zero_grad()
            loss(model(X[idx]).flatten(), actual[idx]).backward()
            opt.step()
    model.eval()

    def predict(i):
        with torch.inference_mode():
            result = model(X[i:]).numpy().flatten() * scale
            return result > 0 if binary else result

    return predict


def measure(train_model, *args):
    start = perf_counter()
    predict = train_model(*args)
    ms = (perf_counter() - start) * 1000
    result = predict(n)
    predict(-1)
    times = []
    for _ in range(101):
        start = perf_counter()
        predict(-1)
        times.append((perf_counter() - start) * 1e6)
    return result, round(ms, 2), round(np.median(times), 1)


def classical(model, target):
    model.fit(x[:n], target)
    return lambda i: model.predict(x[i:])


def mape_percent(y_true, y_pred):
    return 100 * metrics.mean_absolute_percentage_error(y_true, y_pred)


def ward():
    labels = cluster.AgglomerativeClustering(n_clusters=4).fit_predict(x[:n])
    centers = np.stack([x[:n][labels == i].mean(0) for i in range(4)])
    return lambda i: np.linalg.norm(x[i:, None] - centers, axis=2).argmin(1)


def density():
    distances = (
        neighbors.NearestNeighbors(n_neighbors=5).fit(x[:n]).kneighbors(x[:n])[0]
    )
    radius = np.median(distances[:, -1])
    db = cluster.DBSCAN(eps=radius, min_samples=5).fit(x[:n])
    core = db.components_
    ids = db.labels_[db.core_sample_indices_]

    def predict(i):
        dist = np.linalg.norm(x[i:, None] - core, axis=2)
        return np.where(dist.min(1) <= radius, ids[dist.argmin(1)], -1)

    return predict


print("Method", "train_ms", "inference_us", "assigned", "group_sizes", "silhouette")
for method, run in [
    ("k-means", lambda: classical(cluster.KMeans(4, n_init=10, random_state=7), None)),
    (
        "Mixture",
        lambda: classical(
            mixture.GaussianMixture(
                4, covariance_type="diag", n_init=10, random_state=7
            ),
            None,
        ),
    ),
    ("Ward", ward),
    ("DBSCAN", density),
]:
    labels, ms, us = measure(run)
    keep = labels >= 0
    counts = np.unique(labels[keep], return_counts=True)[1]
    score = (
        metrics.silhouette_score(x[n:][keep], labels[keep])
        if 1 < len(counts) < keep.sum()
        else None
    )
    print(method, ms, us, keep.sum(), counts, score)

torch.optim.Adam(nn.Linear(1, 1).parameters())
for binary in (False, True):
    target = (y > 0) if binary else y
    models = {
        "Dummy": dummy.DummyClassifier(strategy="most_frequent")
        if binary
        else dummy.DummyRegressor(strategy="mean"),
        "Linear": linear_model.LogisticRegression()
        if binary
        else linear_model.LinearRegression(),
        "k-NN": (
            neighbors.KNeighborsClassifier if binary else neighbors.KNeighborsRegressor
        )(15, algorithm="brute"),
        "Tree": (tree.DecisionTreeClassifier if binary else tree.DecisionTreeRegressor)(
            max_depth=4, random_state=7
        ),
        "GBDT": (
            ensemble.GradientBoostingClassifier
            if binary
            else ensemble.GradientBoostingRegressor
        )(n_estimators=50, max_depth=2, random_state=7),
        "Forest": (
            ensemble.RandomForestClassifier
            if binary
            else ensemble.RandomForestRegressor
        )(n_estimators=50, random_state=7),
        "SVM": svm.SVC() if binary else svm.SVR(),
    }
    scores = (
        (
            metrics.accuracy_score,
            metrics.balanced_accuracy_score,
            metrics.precision_score,
            metrics.recall_score,
            metrics.f1_score,
        )
        if binary
        else (
            metrics.mean_absolute_error,
            metrics.root_mean_squared_error,
            mape_percent,
            metrics.r2_score,
        )
    )
    print("Model", *(score.__name__ for score in scores), "train_ms", "inference_us")
    for name in [
        *models,
        "MLP",
        "CNN",
        "RNN",
        "LSTM",
        "Transformer",
        "SSM",
        "Linear attention",
    ]:
        if name in models:
            pred, ms, us = measure(classical, models[name], target[:n])
        else:
            pred, ms, us = measure(neural, name, binary, target[:n])
        print(name, *(round(score(target[n:], pred), 4) for score in scores), ms, us)
