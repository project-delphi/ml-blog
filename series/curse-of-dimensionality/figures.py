"""Draw the static reading of each lab. Fit with scripts/make_cover.py."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from common import folder, read
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter

INK = "#23283f"
BLUE = "#4841a3"
TEAL = "#00776c"
ORANGE = "#bc502b"
GREY = "#c6cbd6"
plt.rcParams.update(
    {
        "font.size": 13,
        "axes.titlesize": 15,
        "axes.titleweight": 700,
        "axes.titlepad": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": GREY,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.labelcolor": INK,
        "axes.labelpad": 9,
        "legend.frameon": False,
        "axes.axisbelow": True,
    }
)


def panels(n: int = 2):
    fig, ax = plt.subplots(1, n, figsize=(10, 5.25), dpi=140, squeeze=False)
    fig.subplots_adjust(left=0.095, right=0.965, bottom=0.18, top=0.84, wspace=0.36)
    for a in ax[0]:
        a.grid(axis="y", color="#e7e9f0")
    return fig, ax[0]


def finish(i: int, fig: plt.Figure) -> None:
    fig.savefig(folder(i) / "figure.png")
    plt.close(fig)


def boxes() -> None:
    data = read(1)
    fig, axes = panels()
    for ax, d in zip(axes, [2, 100], strict=True):
        z = np.array(data["xy"])[:500]
        s = 0.01 ** (1 / d)
        inside = np.array(data["radii"][str(d)])[:500] <= s
        project = np.array(data["radii"]["2"])[:500] <= s
        ax.set_aspect("equal")
        ax.add_patch(
            plt.Rectangle(
                ((1 - s) / 2,) * 2, s, s, facecolor="#eeebfc", edgecolor=BLUE, lw=2
            )
        )
        for ix, c, sz in [
            (~project, GREY, 14),
            (project & ~inside, BLUE, 14),
            (inside, ORANGE, 76),
        ]:
            ax.scatter(*z[ix].T, s=sz, color=c, edgecolors="white", lw=0.45, zorder=3)
        ax.set(
            xlim=(0, 1),
            ylim=(0, 1),
            xlabel="First coordinate",
            xticks=[0, 0.5, 1],
            yticks=[0, 0.5, 1],
        )
        ax.set_title(f"{d} dimensions  ·  {inside.sum()} hits", color=ORANGE)
    axes[0].set_ylabel("Second coordinate")
    finish(1, fig)


def pairs() -> None:
    fig, axes = panels()
    for ax, d in zip(axes, [4, 256], strict=True):
        r = read(2)["grid"][f"Gaussian/{d}"]
        width = r["right"] / r["scale"] / 32
        ax.bar(
            np.arange(32) * width,
            np.array(r["counts"]) / 4096,
            width=width * 0.96,
            align="edge",
            color=BLUE,
        )
        for val in r["extremes"]["128"]:
            ax.axvline(val / r["scale"], ls="--", lw=2, color=ORANGE)
        ax.set(title=f"Gaussian  ·  d = {d}", xlabel="D / √(2d)", xlim=(0, 2.35))
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axes[0].set_ylabel("Share of independent pairs")
    finish(2, fig)


def spectra() -> None:
    fig, axes = panels()
    for ax, key, c in zip(axes, ["Raw", "Standardised"], [BLUE, TEAL], strict=True):
        r = read(3)["grid"]["Digits/" + key]
        ax.bar(np.arange(1, 65), r["spectrum"], width=0.84, color=c)
        ax.set(
            title=f"{key}  ·  effective {r['dim']:.1f}",
            xlabel="Principal axis",
            ylim=(0, 0.16),
            xlim=(0, 65),
        )
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axes[0].set_ylabel("Share of pixel variance")
    finish(3, fig)


def tails() -> None:
    fig, (ax,) = panels(1)
    fig.subplots_adjust(left=0.17, right=0.94)
    r = read(4)
    for i, (name, k) in enumerate(r["kurtosis"].items()):
        vals = r["grid"][f"{name}/16/1024"]
        ax.scatter(
            vals, i + np.linspace(-0.19, 0.19, len(vals)), color=BLUE, s=32, alpha=0.72
        )
        if k is not None:
            ax.plot(np.sqrt((4 + k) / 32), i, marker="|", color=ORANGE, ms=28, mew=3)
    ax.set(
        yticks=range(6),
        yticklabels=r["kurtosis"].keys(),
        xlabel="CV of D²  ·  16 coordinates, 1,024 pairs per run",
    )
    ax.invert_yaxis()
    ax.set_title("Sixteen runs per law   /   theory in orange")
    finish(4, fig)


def scales() -> None:
    fig, axes = panels()
    for ax, r, title, c in zip(
        axes,
        read(5)["grid"]["0.6/512/0"],
        ["One scale per row", "One scale per feature"],
        [ORANGE, TEAL],
        strict=True,
    ):
        ax.bar(
            (np.arange(60) + 0.5) / 24,
            np.array(r["counts"]) / 6000,
            width=0.04,
            color=c,
        )
        ax.set(
            xlim=(0, 2.5),
            ylim=(0, 0.28),
            title=title,
            xlabel="D² / (2d)",
            xticks=[0, 0.4, 1, 1.6, 2.5],
        )
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axes[0].set_ylabel("Share of 6,000 pairs")
    finish(5, fig)


def votes() -> None:
    fig, axes = plt.subplots(2, 6, figsize=(10, 5.25), dpi=140)
    fig.subplots_adjust(
        left=0.04, right=0.96, bottom=0.12, top=0.86, wspace=0.15, hspace=0.6
    )
    data = read(6)
    cm = LinearSegmentedColormap.from_list("ink", ["#f0eef9", BLUE, INK])
    for row, q in zip(axes, ["42", "1"], strict=True):
        r = data["grid"]["2048/5"]["cases"][q]
        for j, (ax, idx, label) in enumerate(
            zip(row, [q, *r["ids"]], [r["truth"], *r["labels"]], strict=True)
        ):
            ax.imshow(
                np.array(data["images"][str(idx)]).reshape(8, 8),
                vmin=0,
                vmax=16,
                cmap=cm,
            )
            ax.axis("off")
            ax.set_title(
                f"Query {q}" if j == 0 else str(label),
                color=TEAL if label == r["truth"] else ORANGE,
            )
            ax.text(
                0.5,
                -0.19,
                f"Vote {r['pred']}" if j == 0 else f"{r['distance'][j - 1]:.2f}",
                ha="center",
                transform=ax.transAxes,
            )
    finish(6, fig)


def kernels() -> None:
    fig, axes = panels()
    r = read(7)
    cm = LinearSegmentedColormap.from_list(
        "similarity", ["#f8f6ee", "#86c8c5", BLUE, INK]
    )
    for ax, m in zip(axes, ["0", "1024"], strict=True):
        ax.grid(False)
        im = ax.imshow(
            np.exp(-np.array(r["grid"][m]["matrix"])),
            vmin=0,
            vmax=1,
            cmap=cm,
            interpolation="nearest",
        )
        ax.set(
            title=f"{m} noise columns",
            xlabel="Training class",
            xticks=[17, 56, 91],
            yticks=[17, 56, 91],
            xticklabels=list("ABC"),
            yticklabels=list("ABC"),
        )
    fig.colorbar(im, ax=axes, shrink=0.78, pad=0.035, label="Similarity")
    finish(7, fig)


def centres() -> None:
    fig, axes = panels()
    runs = read(8)["grid"]["Digits/8/0/Uniform"]
    for ax, key, title in zip(
        axes,
        ["distortion", "accuracy"],
        ["Training distortion", "Validation accuracy"],
        strict=True,
    ):
        for i, pair in enumerate(runs):
            ax.plot(
                [0, 1],
                [r[key] for r in pair],
                color=ORANGE if i == 0 else BLUE,
                alpha=1 if i == 0 else 0.6,
                lw=3 if i == 0 else 1.7,
                marker="o",
                zorder=10 if i == 0 else 2,
            )
        ax.set(
            xticks=[0, 1],
            xticklabels=["Seed", "Fitted"],
            xlim=(-0.25, 1.25),
            title=title,
        )
    axes[0].set_ylabel("Mean nearest D²")
    axes[1].yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    finish(8, fig)


def remedies() -> None:
    fig, (ax,) = panels(1)
    fig.subplots_adjust(left=0.21)
    r = read(9)
    for i, method in enumerate(r["methods"]):
        scores = [a["accuracy"][0] for a in r["grid"][f"Digits/128/{method}"]]
        ax.plot([min(scores), max(scores)], [i, i], lw=4, color=GREY)
        ax.scatter(
            scores,
            np.full(3, i),
            s=74,
            c=TEAL if method == "Select" else BLUE,
            ec="white",
            zorder=3,
        )
    ax.set(
        yticks=range(6),
        yticklabels=r["methods"],
        xlabel="Five-neighbour validation accuracy",
        title="Digits with 128 noise columns  ·  three splits",
    )
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.invert_yaxis()
    finish(9, fig)


if __name__ == "__main__":
    for draw in (
        boxes,
        pairs,
        spectra,
        tails,
        scales,
        votes,
        kernels,
        centres,
        remedies,
    ):
        draw()
