"""The synthetic 2-D data behind the triangle-code widget.

400 points from `make_moons(noise=0.1, random_state=0)`, standardized, and a
k-means codebook for every K in 2..16 fitted on those same points with
`n_init=10, random_state=0`. The widget needs nothing else: the distances, the
thresholds and every code are computed in `model.js` from these centroids, so
the picture the reader drags is the same function the sweep measures. One
simplification: the widget's Gaussian bandwidth comes from the 400 fitted
points, where the sweep uses held-out validation rows.

Writes widget-data/data.js as `window.WK_DATA["triangles"]` (a `fetch()` of
JSON fails from `file://`, so the data ships as a script).

    .venv-replearn/bin/python posts/kmeans-triangle-codes/src/make_widget_data.py
"""

import json
from pathlib import Path

from sklearn.cluster import KMeans
from sklearn.datasets import make_moons
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "widget-data" / "data.js"
N = 400
KS = list(range(2, 17))


def main():
    X, y = make_moons(n_samples=N, noise=0.1, random_state=0)
    X = StandardScaler().fit_transform(X)
    points = [[round(float(a), 4), round(float(b), 4)] for a, b in X]
    centroids = {}
    for K in KS:
        km = KMeans(n_clusters=K, n_init=10, random_state=0).fit(X)
        centroids[str(K)] = [
            [round(float(a), 4), round(float(b), 4)] for a, b in km.cluster_centers_
        ]
    # Bounds with a margin, shared by the widget and src/check_model.js so the
    # grid the prose quotes is the grid the picture draws.
    lo = X.min(axis=0)
    hi = X.max(axis=0)
    pad = 0.08 * float((hi - lo).max())
    bounds = [
        round(float(lo[0] - pad), 4),
        round(float(hi[0] + pad), 4),
        round(float(lo[1] - pad), 4),
        round(float(hi[1] + pad), 4),
    ]

    data = {
        "points": points,
        "labels": [int(v) for v in y],
        "centroids": centroids,
        "bounds": bounds,
        "ks": KS,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(data, separators=(",", ":"))
    OUT.write_text(
        "window.WK_DATA = window.WK_DATA || {};\n"
        'window.WK_DATA["triangles"] = ' + body + ";\n"
    )
    print(
        f"wrote {OUT} ({OUT.stat().st_size / 1024:.1f} kB): "
        f"{len(points)} points, K = {KS[0]}..{KS[-1]}, bounds {bounds}"
    )


if __name__ == "__main__":
    main()
