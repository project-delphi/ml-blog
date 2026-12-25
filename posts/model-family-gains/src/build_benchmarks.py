"""Build data/arena.csv, data/talent.csv and data/tabzilla.csv from published results.

No model is trained here: the script reads files that the benchmarks' authors published
and keeps one row per dataset, model family and configuration.

    uv run --no-project --with pandas==2.3.3 python src/build_benchmarks.py \
        --tabarena DIR --beyondarena DIR --meta DIR --talent DIR --tabzilla DIR

How to get the inputs (fetched 2026-12-25):

- TabArena and BeyondArena: https://github.com/autogluon/tabarena at commit 149be1ed.
  Install packages/tabarena[plot], then
      TabArenaContext().compare(output_dir=DIR, plot=False)
      BeyondArenaContext().compare(output_dir=DIR, plot=False, subset=["core2k"])
  Each writes DIR/results_per_split.csv. `--meta` holds ta_meta.csv and ba_meta.csv, the
  two contexts' `task_metadata_collection.to_dataframe()`.
- TALENT: comparison.json and datasets.json from dist/data/ of
  https://huggingface.co/spaces/LAMDA-Tabular/TALENT-leaderboard (manifest generated
  2026-12-24).
- TabZilla: metadataset_clean.csv and metafeatures_clean.csv from the Google Drive folder
  linked in TabZilla/tutorials/analyze_metadataset.ipynb of
  https://github.com/naszilla/tabzilla.
"""

import argparse
import json
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "data"

ARENA = {  # (family, configuration) -> method name in TabArena / BeyondArena
    ("linear", "default"): ("LR (default)", "LR (default)"),
    ("linear", "tuned"): ("LR (tuned)", "LR (tuned)"),
    ("random forest", "default"): ("RF (default)", "RF (default)"),
    ("random forest", "tuned"): ("RF (tuned)", "RF (tuned)"),
    ("XGBoost", "default"): ("XGB (default)", "XGB (default)"),
    ("XGBoost", "tuned"): ("XGB (tuned)", "XGB (tuned)"),
    ("LightGBM", "default"): ("GBM (default)", "GBM (default)"),
    ("LightGBM", "tuned"): ("GBM (tuned)", "GBM (tuned)"),
    ("CatBoost", "default"): ("CAT (default)", "CAT (default)"),
    ("CatBoost", "tuned"): ("CAT (tuned)", "CAT (tuned)"),
    ("MLP", "default"): ("NN_TORCH (default)", None),
    ("MLP", "tuned"): ("NN_TORCH (tuned)", None),
    ("TabM", "default"): ("TA-TABM (default)", "TA-TABM (default)"),
    ("TabM", "tuned"): ("TA-TABM (tuned)", "TA-TABM (tuned)"),
    ("TabPFN-3.5", "default"): ("TA-TABPFN-3.5 (default)", "TA-TABPFN-3.5 (default)"),
}
TALENT = {
    "LogReg": "linear",
    "LinearRegression": "linear",
    "RandomForest": "random forest",
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
    "catboost": "CatBoost",
    "mlp": "MLP",
    "tabm": "TabM",
    "tabpfn_v3_5_ens_default": "TabPFN-3.5",
    "dummy": "dummy",
}
TABZILLA = {
    "LinearModel": "linear",
    "RandomForest": "random forest",
    "XGBoost": "XGBoost",
    "LightGBM": "LightGBM",
    "CatBoost": "CatBoost",
    "rtdl_MLP": "MLP",
}


def arena(ta, ba, meta):
    parts = []
    for bench, folder, mfile, col in [
        ("TabArena", ta, "ta_meta.csv", 0),
        ("BeyondArena", ba, "ba_meta.csv", 1),
    ]:
        d = pd.read_csv(folder / "results_per_split.csv")
        names = {v[col]: k for k, v in ARENA.items() if v[col]}
        d = d[d.method.isin(names)]
        assert not d.imputed.any(), "an imputed result is not a result of that method"
        d["family"] = d.method.map(lambda m: names[m][0])
        d["config"] = d.method.map(lambda m: names[m][1])
        n_splits = d.groupby(["dataset", "method"]).fold.nunique().unstack()
        assert (n_splits.nunique(axis=1) == 1).all(), "every method on the same splits"
        g = (
            d.groupby(
                ["dataset", "problem_type", "metric", "family", "config"],
                as_index=False,
            )
            .agg(error=("metric_error", "mean"), n_splits=("fold", "nunique"))
            .assign(benchmark=bench)
        )
        m = pd.read_csv(meta / mfile, low_memory=False)
        key = "tabarena_task_name" if bench == "BeyondArena" else "dataset_name"
        m = m.groupby(key).agg(
            name=("dataset_name", "first"),
            split_type=("task_type", "first"),
            n_rows=("num_instances", "first"),
            n_features=("num_features", "first"),
            n_train=("num_instances_train", "max"),
        )
        g = g.join(m, on="dataset")
        assert g.n_rows.notna().all(), "every dataset has metadata"
        parts.append(g)
    out = pd.concat(parts)
    out["dataset"] = out.pop("name")
    out["metric"] = out.metric.replace({"roc_auc": "1 - AUC"})
    cols = (
        "benchmark dataset split_type problem_type n_rows n_features n_train n_splits"
    )
    return out[cols.split() + ["metric", "family", "config", "error"]]


def talent(folder):
    src = json.loads((folder / "comparison.json").read_text())["sources"][0]
    ds = pd.DataFrame(json.loads((folder / "datasets.json").read_text())["datasets"])
    ds = ds.set_index("id")
    frames = [pd.DataFrame(src["rows"], columns=["dataset", "model", "value"])]
    frames[0]["metric"] = [
        "rmse" if ds.task[d] == "regression" else "accuracy" for d in frames[0].dataset
    ]
    for name, rows in src["metric_rows"].items():
        frames.append(
            pd.DataFrame(rows, columns=["dataset", "model", "value"]).assign(
                metric=name
            )
        )
    d = pd.concat(frames)
    d = d[d.model.isin(TALENT)]
    d["family"] = d.model.map(TALENT)
    w = d.pivot(index=["dataset", "family"], columns="metric", values="value")
    w = w.reset_index().join(ds[["task", "n_samples", "n_classes"]], on="dataset")
    return w.rename(columns={"n_samples": "n_rows"})


def tabzilla(folder):
    cols = {
        "dataset_fold_id": "fold",
        "dataset_name": "dataset",
        "alg_name": "alg",
        "hparam_source": "hp",
        "Log Loss__val": "val",
        "Log Loss__test": "log_loss",
        "AUC__test": "auc",
        "Accuracy__test": "accuracy",
    }
    z = pd.read_csv(folder / "metadataset_clean.csv", usecols=list(cols)).rename(
        columns=cols
    )
    z = z[z.alg.isin(TABZILLA)]
    z["family"] = z.alg.map(TABZILLA)
    # some settings were run more than once: average the repeats
    num = ["val", "log_loss", "auc", "accuracy"]
    z = z.groupby(["dataset", "fold", "family", "hp"], as_index=False)[num].mean()
    default = z[z.hp == "default"].assign(config="default")
    # tuned: on each fold, the setting with the lowest validation log loss
    best = z.dropna(subset=["val"]).groupby(["dataset", "fold", "family"]).val.idxmin()
    tuned = z.loc[best].assign(config="tuned")
    d = pd.concat([default, tuned])
    g = d.groupby(["dataset", "family", "config"], as_index=False).agg(
        log_loss=("log_loss", "mean"),
        auc=("auc", "mean"),
        accuracy=("accuracy", "mean"),
        n_folds=("fold", "nunique"),
        n_bad=("log_loss", lambda x: int(x.isna().sum())),
    )
    g = g[(g.n_folds == 10) & (g.n_bad == 0)].drop(columns=["n_folds", "n_bad"])
    p = "f__pymfe.general."
    m = pd.read_csv(
        folder / "metafeatures_clean.csv",
        usecols=["dataset_name", p + "nr_cat", p + "nr_inst", p + "nr_class"],
    )
    m = m.groupby("dataset_name").first()
    m.columns = [c.removeprefix(p) for c in m.columns]
    # metafeatures were computed on a training fold, which is 80% of the rows
    m["n_rows"] = (m.pop("nr_inst") / 0.8).round().astype(int)
    m = m.rename(columns={"nr_cat": "n_categorical", "nr_class": "n_classes"})
    return g.join(m[["n_rows", "n_classes", "n_categorical"]], on="dataset")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for a in ["tabarena", "beyondarena", "meta", "talent", "tabzilla"]:
        ap.add_argument(f"--{a}", type=Path, required=True)
    a = ap.parse_args()
    for name, d in [
        ("arena", arena(a.tabarena, a.beyondarena, a.meta)),
        ("talent", talent(a.talent)),
        ("tabzilla", tabzilla(a.tabzilla)),
    ]:
        d.to_csv(OUT / f"{name}.csv", index=False, float_format="%.6g")
        print(name, d.shape, d.dataset.nunique(), "datasets")
