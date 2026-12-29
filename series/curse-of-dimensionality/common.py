"""Common split, experiment settings and data exchange with the nine labs."""

import json
from pathlib import Path

import numpy as np
import yaml
from scipy.spatial.distance import pdist
from sklearn.datasets import load_digits, load_iris, load_wine
from sklearn.model_selection import train_test_split

HERE = Path(__file__).resolve().parent
PARTS = yaml.safe_load((HERE / "parts.yml").read_text())
SPLITS = (17, 29, 43)
HOLDOUT = 71
NOISE = 991
STARTS = (0, 1, 2, 3, 4, 5, 6, 7)
SIZE = (8, 32)
LEVELS = (0, 64, 512, 2048, 4096)
NEIGHBOURS = (1, 3, 5, 9)
DIMS = (4, 16, 64, 256)
SEED = 20261229
REAL = {"Digits": load_digits, "Wine": load_wine, "Iris": load_iris}


def folder(part: int) -> Path:
    return HERE.parents[1] / "posts" / PARTS[part - 1]["slug"]


def save(part: int, data: dict) -> None:
    """Supply one source for the widget, printed readings and static figure."""

    def native(x):
        if isinstance(x, np.ndarray):
            return x.tolist()
        return x.item()

    payload = json.dumps(
        {"lab": data}, default=native, separators=(",", ":"), allow_nan=False
    )
    (folder(part) / "widget-data/data.js").write_text(
        "window.WK_DATA = " + payload + ";\n"
    )


def read(part: int) -> dict:
    text = (folder(part) / "widget-data/data.js").read_text()
    return json.loads(text.split("=", 1)[1].strip()[:-1])["lab"]


def rows(name: str) -> tuple[np.ndarray, np.ndarray]:
    """Use the archive row order for all IDs, including ties."""
    if name == "Weak signal":
        rng = np.random.default_rng(SEED)
        y = rng.integers(2, size=800)
        return np.column_stack((rng.normal(size=(800, 8)), 0.03 * (2 * y - 1))), y
    return REAL[name](return_X_y=True)


def split(y: np.ndarray, seed: int = SPLITS[0], *, final: bool = False) -> tuple:
    """Reserve the same fifth before drawing any development splits."""
    dev, test = train_test_split(
        np.arange(len(y)), test_size=0.2, random_state=HOLDOUT, stratify=y
    )
    if final:
        return np.sort(dev), np.sort(test)
    t, v = train_test_split(dev, test_size=0.25, random_state=seed, stratify=y[dev])
    return np.sort(t), np.sort(v)


def noise(n: int, m: int) -> np.ndarray:
    """Draw columns first so prefixes match across all perturbations."""
    return np.random.default_rng(NOISE).normal(size=(m, n)).T


def cv(values: np.ndarray) -> float:
    return float(values.std() / values.mean())


def geometry(x: np.ndarray) -> tuple[float, float]:
    """Participation ratio and CV of distinct-pair squared distances."""
    z = x - x.mean(axis=0)
    cov = z.T @ z / len(x)
    return np.trace(cov) ** 2 / np.sum(cov**2), cv(pdist(x, "sqeuclidean"))


def unit(x: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.where(norm == 0, 1, norm)
