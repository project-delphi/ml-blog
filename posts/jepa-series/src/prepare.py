"""Rebuild the illustrations, optionally refreshing both UCI archives first."""

import argparse
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
HASHES = {
    "optdigits": (
        "e1b683cc211604fe8fd8c4417e6a69f31380e0c61d4af22e93cc21e9257ffedd",
        "6ebb3d2fee246a4e99363262ddf8a00a3c41bee6014c373ed9d9216ba7f651b8",
    ),
    "pendigits": (
        "e2b9eb9f0d0467e2b64a4816a3420edf2b8043447576f4b84337aba44a9f97d3",
        "8bd03229c5c5291fefe43e45465dd948d2645bf23328b9d993e0b777666b2015",
    ),
}


def download():
    """Preserve every feature, label and row in each original writer split."""
    for name, hashes in HASHES.items():
        arrays = {}
        for key, ext, digest in zip(
            ("train", "test"), ("tra", "tes"), hashes, strict=True
        ):
            url = f"https://archive.ics.uci.edu/ml/machine-learning-databases/{name}/{name}.{ext}"
            with urlopen(url, timeout=30) as stream:
                raw = stream.read()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError(f"Unexpected file contents at {url}")
            arrays[key] = np.loadtxt(io.BytesIO(raw), delimiter=",", dtype=np.uint8)
        np.savez_compressed(ROOT / f"{name}.npz", **arrays)


PAPER, TILE, LINE = "#101c30", "#1a3047", "#476079"
TEAL, GOLD, INK = "#65dfcc", "#ffb761", "#f1f7ff"


def panels(titles):
    fig, axes = plt.subplots(
        1, len(titles), figsize=(10, 5.25), dpi=120, facecolor=PAPER
    )
    fig.subplots_adjust(left=0.045, right=0.955, wspace=0.12, bottom=0.04, top=0.9)
    for ax, title in zip(axes, titles, strict=True):
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.set_title(title, color=INK, fontsize=14, pad=17)
    return fig, axes


def scans():
    data = np.load(ROOT / "optdigits.npz")["train"]
    fig, axes = panels(["Handwritten 0", "Hidden centre", "Handwritten 8"])
    cm = LinearSegmentedColormap.from_list("ink", [TILE, TEAL, INK])
    for ax, i in zip(axes, [0, 281, 281], strict=True):
        ax.imshow(
            data[i, :64].reshape(8, 8),
            interpolation="nearest",
            cmap=cm,
            vmin=0,
            vmax=16,
        )
        for v in (1.5, 3.5, 5.5):
            ax.axvline(v, color=PAPER, lw=1.4)
            ax.axhline(v, color=PAPER, lw=1.4)
    for k in (5, 6, 9, 10):
        x, y = 2 * (k % 4) - 0.5, 2 * (k // 4) - 0.5
        axes[1].add_patch(
            plt.Rectangle((x, y), 2, 2, facecolor=GOLD, edgecolor=PAPER, lw=1.4)
        )
        axes[1].text(
            x + 1, y + 1, str(k), color=PAPER, ha="center", va="center", fontsize=15
        )
    fig.savefig(ROOT / "scans.png")


def linear():
    fig, axes = panels(["Correlation", "Squared error saved"])
    scales = np.linspace(0.5, 3, 100)
    for i, ax in enumerate(axes):
        ax.set(xlim=(0.3, 3.4), ylim=(-0.35, 2.5))
        x, y = (0.81, (scales / 2) ** 2) if i else (0.9, np.full_like(scales, 0.5))
        ax.plot([0.5, 3], [0, 0], color=LINE)
        ax.plot([0.5, 0.5], [0, 2.4], color=LINE)
        ax.plot(scales, np.full_like(scales, x), color=TEAL, lw=4)
        ax.plot(scales, y, color=GOLD, lw=4)
        for label, value, colour in [("u", x, TEAL), ("v", y[-1], GOLD)]:
            ax.text(3.1, value, label, color=colour, va="center", fontsize=17)
        ax.text(1.75, -0.25, "Scale of sensor 2", color=INK, ha="center", fontsize=13)
        if i:
            ax.plot([1.8, 1.8], [0, 0.81], color=INK, ls="--")
            ax.scatter(1.8, 0.81, s=110, zorder=3, color=INK)
            ax.text(1.65, 1.04, "s = 1.8", color=INK, ha="right", fontsize=13)
    fig.savefig(ROOT / "linear.png")


def network():
    fig, ax = plt.subplots(figsize=(10, 5.25), dpi=120, facecolor=PAPER)
    ax.set(xlim=(0, 10), ylim=(0, 5.25))
    ax.set_axis_off()
    fig.subplots_adjust(left=0, bottom=0, top=1, right=1)
    for y, name, bits, colour in [
        (3.65, "Visible", (1, 0), TEAL),
        (1.55, "Hidden", (1, 1), GOLD),
    ]:
        ax.text(1.37, y + 0.63, name, ha="center", color=colour, fontsize=14)
        for x, bit in zip([0.65, 1.4], bits, strict=True):
            ax.add_patch(
                plt.Rectangle((x, y - 0.35), 0.7, 0.7, color=INK if bit else TILE)
            )
            ax.text(
                x + 0.35,
                y,
                bit,
                color=PAPER if bit else INK,
                ha="center",
                va="center",
                fontsize=16,
            )
        for x in [2.2, 5.5] if y > 2 else [2.2]:
            ax.annotate(
                "",
                (x + 0.88, y),
                (x, y),
                arrowprops={"color": colour, "arrowstyle": "->", "lw": 2},
            )
    for x, y, name, value, colour in [
        (4.3, 3.65, "Context", "(1, 1)", TEAL),
        (4.3, 1.55, "Teacher", "(0, 2)", GOLD),
        (7.6, 3.65, "Prediction", "(1, 1)", TEAL),
    ]:
        ax.add_patch(
            plt.Rectangle(
                (x - 1.1, y - 0.62), 2.2, 1.24, facecolor=TILE, edgecolor=colour
            )
        )
        ax.text(x, y + 0.15, name, color=INK, ha="center", fontsize=13)
        ax.text(x, y - 0.33, value, color=colour, ha="center", fontsize=17)
    for start, end, colour in [
        ((7.6, 2.95), (7.6, 2), TEAL),
        ((5.5, 1.55), (6.45, 1.55), GOLD),
    ]:
        ax.annotate(
            "", end, start, arrowprops={"color": colour, "arrowstyle": "->", "lw": 2}
        )
    ax.text(7.6, 1.55, "Loss = 1", ha="center", va="center", color=INK, fontsize=18)
    fig.savefig(ROOT / "network.png")


def collapse():
    fig, axes = panels(["Two directions", "One direction", "No variation"])
    a = np.sqrt(3) / 2
    for ax, (s, r) in zip(axes, [(1, 0), (1, 1), (0, 0)], strict=True):
        ax.set(xlim=(-1.35, 1.35), ylim=(-1.35, 1.35))
        for i in [-1, 0, 1]:
            ax.axhline(i, color=LINE if i == 0 else TILE)
            ax.axvline(i, color=LINE if i == 0 else TILE)
        x, y = np.array([[-1, -1, 1, 1], [-1, 1, -1, 1]]) * a * s
        points = np.stack([x, r * x + np.sqrt(1 - r**2) * y], axis=1)
        unique, counts = np.unique(points, axis=0, return_counts=True)
        for (u, v), count in zip(unique, counts, strict=True):
            ax.scatter(u, v, s=700, color=GOLD if count > 1 else TEAL, zorder=3)
            ax.text(
                u,
                v,
                count,
                color=PAPER,
                ha="center",
                va="center",
                fontsize=14,
                zorder=4,
            )
    fig.savefig(ROOT / "collapse.png")


def traces():
    data = np.load(ROOT / "pendigits.npz")["test"]
    fig, axes = panels(["Six points seen", "Ending A", "Ending B"])
    pts = np.rint(data[0, :16].reshape(8, 2) * 0.07)
    for ax, order in zip(axes, [[], [6, 7], [7, 6]], strict=True):
        ax.set(xlim=(-0.65, 7.65), ylim=(-0.65, 7.65))
        grid = np.indices((8, 8))
        ax.scatter(*grid, color=LINE, s=12)
        ax.plot(*pts[:6].T, "o-", color=TEAL, ms=11, lw=2.7)
        if order:
            ax.plot(*pts[[5, *order]].T, color=GOLD, lw=2.7, ls="--")
            ax.scatter(*pts[order].T, s=265, color=GOLD, zorder=4)
            for t, j in enumerate(order, 7):
                ax.text(
                    *pts[j], str(t), ha="center", va="center", color=PAPER, zorder=5
                )
    fig.savefig(ROOT / "traces.png")


def rooms():
    fig, axes = panels(["One move ahead", "A route through the door"])
    for n, ax in enumerate(axes):
        ax.set(xlim=(-0.6, 7.6), ylim=(5.6, -0.6))
        for y, x in np.ndindex(6, 8):
            ax.add_patch(plt.Rectangle((x - 0.47, y - 0.47), 0.94, 0.94, color=TILE))
        for bottom, top in ((-0.5, 0.5), (1.5, 5.5)):
            ax.plot([3.5, 3.5], [bottom, top], lw=5, color=INK, solid_capstyle="butt")
        path = np.array([(1, 4), (3, 4), (3, 1), (6, 1), (6, 4)])
        ax.plot(*path[: 5 if n else 2].T, color=GOLD, lw=3, ls="--")
        ax.scatter(1, 4, s=310, color=GOLD, zorder=3)
        ax.scatter(6, 4, s=285, color=TEAL, marker="D", zorder=3)
    fig.savefig(ROOT / "rooms.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download", action="store_true", help="Fetch and verify the four UCI files"
    )
    if parser.parse_args().download:
        download()
    scans()
    linear()
    network()
    collapse()
    traces()
    rooms()
