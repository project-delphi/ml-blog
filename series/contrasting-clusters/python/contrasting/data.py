"""The series' three real datasets, each downloaded once and cached.

- :func:`penguins`: Palmer penguins (Gorman, Williams and Fraser 2014), a small
  table with four numeric measurements and three species. Committed with the
  series, because it is 14 kB.
- :func:`pbmc3k` / :func:`pbmc3k_processed`: 10x Genomics' 2,700 peripheral blood
  mononuclear cells, through Scanpy's dataset helpers.
- :func:`newsgroups`: 20 Newsgroups (Lang 1995), through scikit-learn.

The two downloads go to the git-ignored ``data/`` folder (see :mod:`paths`).
Every call reads from disk and returns a fresh object, because Scanpy's
preprocessing works in place and a shared object would leak one post cell's
normalisation into the next.
``python -m contrasting.data`` fetches them ahead of a render.
"""

import pandas as pd

from .paths import data_dir

PENGUIN_FEATURES = [
    "bill_length_mm",
    "bill_depth_mm",
    "flipper_length_mm",
    "body_mass_g",
]


def penguins(complete: bool = True) -> pd.DataFrame:
    """Palmer penguins: one row per bird, 4 numeric features and 4 labels.

    Args:
        complete: drop the birds missing any numeric measurement or sex.
    """
    df = pd.read_csv(data_dir() / "penguins.csv")
    for col in ("species", "island", "sex"):
        df[col] = df[col].astype("category")
    if complete:
        df = df.dropna(subset=[*PENGUIN_FEATURES, "sex"]).reset_index(drop=True)
    return df


def _scanpy_dataset(name: str):
    import scanpy as sc

    sc.settings.datasetdir = data_dir() / "scanpy"
    return getattr(sc.datasets, name)()


def pbmc3k():
    """Raw UMI counts for 2,700 cells by 32,738 genes, as an AnnData object."""
    return _scanpy_dataset("pbmc3k")


def pbmc3k_processed():
    """Scanpy's tutorial output: 2,638 filtered cells with Louvain cell-type labels."""
    return _scanpy_dataset("pbmc3k_processed")


def newsgroups(subset: str = "all", categories=None):
    """20 Newsgroups posts with headers, signatures and quoted replies removed.

    Removing them keeps the classifier from separating groups by email address
    or by the quoted text of the post being answered.
    """
    from sklearn.datasets import fetch_20newsgroups

    return fetch_20newsgroups(
        data_home=data_dir() / "sklearn",
        subset=subset,
        categories=categories,
        remove=("headers", "footers", "quotes"),
    )


def fetch_all() -> None:
    """Download and cache every dataset, printing a line for each."""
    df = penguins(complete=False)
    print(f"penguins: {len(df)} rows")
    raw = pbmc3k()
    print(f"pbmc3k: {raw.n_obs} cells x {raw.n_vars} genes")
    proc = pbmc3k_processed()
    print(
        f"pbmc3k_processed: {proc.n_obs} cells, {proc.obs['louvain'].nunique()} labels"
    )
    news = newsgroups()
    print(f"newsgroups: {len(news.data)} posts in {len(news.target_names)} groups")


if __name__ == "__main__":
    fetch_all()
