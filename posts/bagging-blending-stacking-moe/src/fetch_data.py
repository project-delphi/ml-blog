"""Download MNIST and Fashion-MNIST into data/, which git ignores.

Both come from OpenML's Parquet mirror (ids 554 and 40996). OpenML keeps the
published order, so the first 60,000 rows are the training images and the last
10,000 the test images. Only run_experiments.py reads these files; a render does not.

    .venv-ensembles/bin/python posts/bagging-blending-stacking-moe/src/fetch_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
SOURCES = {
    "mnist": "https://data.openml.org/datasets/0000/0554/dataset_554.pq",
    "fashion": "https://data.openml.org/datasets/0004/40996/dataset_40996.pq",
}


def main():
    DATA.mkdir(exist_ok=True)
    for name, url in SOURCES.items():
        table = pd.read_parquet(url)
        y = table.pop("class").astype(int).to_numpy(np.uint8)
        X = table.to_numpy(np.uint8)
        assert X.shape == (70000, 784) and X.max() == 255
        assert np.bincount(y).tolist() and np.unique(y).tolist() == list(range(10))
        np.savez_compressed(DATA / f"{name}.npz", X=X, y=y)
        print(name, X.shape, np.bincount(y[60000:]).tolist())


if __name__ == "__main__":
    main()
