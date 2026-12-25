"""Repack three CC BY 4.0 UCI datasets for the JEPA limits lab.

The post credits the creators and gives the DOIs. Preserve the source row
order, move the wine label last and code sonar R/M as 0/1. Keep the two
Landsat partitions separate. No runtime downloads are needed to render.
"""

import hashlib
import io
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "109/wine": "2bae62c4481220623579d4c4fb36b55652b6b75e06e49fa1981b8198362dfdab",
    "151/connectionist+bench+sonar+mines+vs+rocks": "088b0b6813fb5ab84736bc2a1e3d6bb886e317520d2f2c04152e2ed65af7a18d",
    "146/statlog+landsat+satellite": "7c54e0e11c872a1b0b647da370d596dcb06746159cce4121d92ccd70b7d7ce3c",
}


def download():
    data = {}
    for slug, digest in SOURCES.items():
        with urlopen(
            f"https://archive.ics.uci.edu/static/public/{slug}.zip", timeout=30
        ) as stream:
            content = stream.read()
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f"Unexpected archive for {slug}")
        with ZipFile(io.BytesIO(content)) as archive:
            if slug == "109/wine":
                rows = np.loadtxt(archive.open("wine.data"), delimiter=",")
                data["wine"] = np.roll(rows, -1, axis=1)
            elif slug.startswith("151/"):
                data["sonar"] = np.loadtxt(
                    archive.open("sonar.all-data"),
                    delimiter=",",
                    converters={60: {"R": 0, "M": 1}.__getitem__},
                    encoding="ascii",
                )
            else:
                for key, ext in [("train", "trn"), ("test", "tst")]:
                    data[key] = np.loadtxt(archive.open("sat." + ext), dtype=np.uint8)
    expected = {
        "wine": (178, 14),
        "sonar": (208, 61),
        "train": (4435, 37),
        "test": (2000, 37),
    }
    if {k: v.shape for k, v in data.items()} != expected:
        raise ValueError("Unexpected UCI data shapes")
    np.savez_compressed(ROOT / "limits.npz", **data)


def limits_figure(scores):
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.25), dpi=120, facecolor="#101c30")
    fig.subplots_adjust(left=0.12, right=0.97, wspace=0.35, bottom=0.22, top=0.81)
    for ax, title, col in zip(axes, ["Prediction error ↓", "Labels correct ↑"], [5, 2]):
        ax.set_facecolor("#101c30")
        ax.set_title(title, color="#f1f7ff", pad=20, fontsize=17)
        ax.spines[:].set_visible(False)
        ax.set_ylim(-0.55, 2.55)
        ax.set_yticks([2, 1, 0], ["Wine", "Sonar", "Landsat"])
        ax.tick_params(axis="both", colors="#f1f7ff", length=0, labelsize=12, pad=7)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#334966", ls=":")
        ax.set_xlim(-0.025, 0.5) if col == 5 else ax.set_xlim(0, 1)
        if col == 2:
            ax.set_xticks([0, 0.25, 0.50, 0.75, 1], ["0", "25", "50", "75", "100%"])
        for j in range(3):
            rows = [scores[6 * j + k]["scores"][0] for k in [0, 2]]
            vals = [r[col] if col == 5 else r[col] / r[0] for r in rows]
            ax.plot(vals, [2 - j] * 2, color="#738aa8", lw=3)
            for v, m, c in zip(vals, ["o", "D"], ["#65dfcc", "#ffb761"]):
                ax.scatter(v, 2 - j, marker=m, color=c, s=135, zorder=4)
    handles = [
        Line2D([0], [0], ls="", marker=m, color=c, markersize=11)
        for m, c in zip(["o", "D"], ["#65dfcc", "#ffb761"])
    ]
    fig.legend(
        handles,
        ["Measurements only", "Shared random tag"],
        loc="lower center",
        frameon=False,
        labelcolor="#f1f7ff",
        fontsize=14,
        ncol=2,
        bbox_to_anchor=(0.5, 0.025),
    )
    fig.savefig(ROOT / "limits.png")
    plt.close(fig)


if __name__ == "__main__":
    download()
