"""The stored results have the promised shape, belong to this code, and obey their own laws."""

import copy
import io
import json
import re
import tomllib

import jsonschema
import numpy as np
import pandas as pd
import pytest
from conftest import HOME
from fit_scaling import (
    artifacts,
    data,
    diagnostics,
    draws,
    experiments,
    run_sweeps,
    theory,
)
from fit_scaling.sweeps import Piece, grow

SCHEMAS = sorted((HOME / "artifacts" / "schemas").glob("*.schema.json"))
WIDGET_FILES = sorted((HOME / "artifacts" / "explorer").glob("*.json"))
DATASETS = [name for name in experiments.TITLES if name in artifacts.recorded()]
KNOWN = {"synth-logit": 0.005, "synth-rbf": 0.01}


def smoke(dataset):
    return artifacts.recorded()[dataset]["smoke"]


# ---- schemas ----------------------------------------------------------------------------------


@pytest.mark.parametrize("path", SCHEMAS, ids=lambda p: p.stem)
def test_schemas_are_schemas(path):
    jsonschema.Draft202012Validator.check_schema(json.loads(path.read_text()))


def test_manifest_and_run_record_match_their_schemas():
    manifest = json.loads((HOME / "data" / "manifest.json").read_text())
    artifacts.check(manifest, "manifest")
    artifacts.check(artifacts.recorded(), "run")


@pytest.mark.parametrize("path", WIDGET_FILES, ids=lambda p: p.stem)
def test_widget_files_match_their_schema(path):
    content = json.loads(path.read_text())
    artifacts.check(content, "explorer")
    for sweep in content["sweeps"]:
        size = len(sweep["p"])
        assert [
            r + m for r, m in zip(sweep["real"], sweep["noise"], strict=True)
        ] == sweep["p"]
        for family in sweep["families"].values():
            assert family["perfect"] in (None, *sweep["p"])
            for scores in family["splits"].values():
                assert scores.pop("peak") in (None, *sweep["p"])
                assert {len(values) for values in scores.values()} == {size}
                for curve in filter(None, scores["curve"]):
                    assert len(curve) % 3 == 0
                    assert sum(curve[2::3]) == pytest.approx(1000, abs=6)


def spoil(document, change):
    out = copy.deepcopy(document)
    change(out)
    return out


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d.pop("task"),
        lambda d: d.update(task="guessing"),
        lambda d: d.update(n="many"),
        lambda d: d["sweeps"][0]["p"].append(-3),
        lambda d: d["sweeps"][0].pop("families"),
        lambda d: d.update(sweeps=[]),
    ],
)
def test_the_schema_refuses_a_broken_widget_file(change):
    good = json.loads(WIDGET_FILES[0].read_text())
    with pytest.raises(jsonschema.ValidationError):
        artifacts.check(spoil(good, change), "explorer")


def test_the_markers_find_a_double_descent():
    p = [10, 100, 1000, 2000, 4000]
    assert artifacts._peak(p, pd.Series([1.2, 1.4, 60.0, 5.0, 2.4])) == 1000
    # A curve that only rises, or that barely falls after its top, has no peak.
    assert artifacts._peak(p, pd.Series([1.0, 1.1, 1.2, 1.3, 1.4])) is None
    assert artifacts._peak(p, pd.Series([1.0, 1.1, 1.2, 1.19, 1.18])) is None
    assert diagnostics.first_perfect(p, [0.6, 0.9, 1.0, 1.0, 1.0]) == 1000
    assert np.isnan(diagnostics.first_perfect(p, [0.6, 0.7, 0.8, 0.9, 0.99]))


# ---- where the results come from -----------------------------------------------------------------


def test_results_belong_to_this_code():
    states = artifacts.state([*experiments.TITLES, "ff-zoo"])
    wrong = {name: state for name, state in states.items() if not state.endswith("run")}
    assert not wrong


@pytest.mark.parametrize("key", ["fingerprint", "plan", "recalibration"])
def test_a_change_to_any_part_of_the_record_marks_the_results(key, monkeypatch):
    """The sweep, the list of its pieces, and the recalibration that follows it."""
    record = artifacts.recorded()
    old = {**record["adult"], key: "0" * 16}
    monkeypatch.setattr(artifacts, "recorded", lambda: {**record, "adult": old})
    states = artifacts.state(["adult", "housing"])
    assert states["adult"].startswith("out of date")
    assert states["housing"].endswith("run")


def test_the_recalibration_is_recorded_where_there_is_one():
    record = artifacts.recorded()
    marked = {name for name, entry in record.items() if "recalibration" in entry}
    assert marked == set(experiments.RECALIBRATED)


@pytest.mark.parametrize("dataset", theory.DATASETS)
def test_stored_theory_is_what_the_code_gives(dataset):
    """On the sizes up to 200, which is where the formulas take little time."""
    stored = artifacts.load(dataset, "theory")
    n = experiments.pieces(dataset, smoke(dataset))[0].n
    for path, rows in stored[stored["p"] <= min(200, n // 5)].groupby("path"):
        base = None if path == "signal" else 10
        ps = [int(p) for p in rows["p"]]
        fresh = theory.along_path(draws.world(dataset), ps, n, base)
        for name in rows.columns.drop(["path", "p"]):
            np.testing.assert_allclose(rows[name], fresh[name], rtol=1e-3)


def test_a_smoke_run_does_not_replace_full_results_unasked(monkeypatch, capsys):
    """The toy numbers would take the place of the ones that the pages quote."""
    record = {"adult": {"smoke": False}, "mnist": {"smoke": True}}
    monkeypatch.setattr(artifacts, "recorded", lambda: record)
    done = []
    monkeypatch.setattr(run_sweeps, "sweep", lambda name, *rest: done.append(name))

    def run(*words):
        monkeypatch.setattr("sys.argv", ["run_sweeps", *words])
        run_sweeps.main()

    with pytest.raises(SystemExit):
        run("--smoke", "--dataset", "mnist", "adult")
    assert not done
    assert "full results of adult." in capsys.readouterr().err
    run("--smoke", "--dataset", "mnist", "housing")
    run("--smoke", "--replace", "--dataset", "adult")
    run("--dataset", "ff-zoo")
    assert done == ["mnist", "housing", "adult", "ff-zoo"]


def test_new_data_never_overwrite_a_file(monkeypatch, tmp_path):
    """Once the old file has been moved away, ``accept`` takes the revised one."""
    served = {"body": b"first"}
    monkeypatch.setattr(data, "DATA", tmp_path)
    monkeypatch.setattr(data, "MANIFEST", tmp_path / "manifest.json")
    source = {"files": {"rows.csv": "https://example.org/rows.csv"}, "about": "a test"}
    monkeypatch.setattr(data, "SOURCES", {"toy": source})
    monkeypatch.setattr(
        data.urllib.request, "urlopen", lambda *_, **__: io.BytesIO(served["body"])
    )

    def known():
        return data.read_manifest()["files"]["toy/rows.csv"]["sha256"]

    path = data.fetch("toy")["rows.csv"]
    served["body"], before = b"revised", known()
    for accept in (False, True):
        data.fetch("toy", accept)
        assert (path.read_bytes(), known()) == (b"first", before)
    path.rename(tmp_path / "old.csv")
    with pytest.raises(data.ChangedData):
        data.fetch("toy")
    data.fetch("toy", accept=True)
    assert path.read_bytes() == b"revised"
    assert known() == data.file_hash(path) != before


@pytest.mark.parametrize("dataset", DATASETS)
def test_tables_hold_the_planned_sizes(dataset):
    """Every seed and every size of the plan is there, except sizes beyond the real columns."""
    keys = ["labels", "path", "order", "kind", "seed"]
    stored = artifacts.load(dataset, "designs").groupby(keys)["p"].apply(tuple)
    pieces = experiments.pieces(dataset, smoke(dataset))
    assert len(stored) == len(pieces)
    for piece in pieces:
        got = stored[tuple(piece.key[name] for name in keys)]
        assert got == tuple(p for p in piece.ps if p <= max(got))


def test_pins_agree():
    project = tomllib.loads((HOME / "pyproject.toml").read_text())["project"]
    extras = project["optional-dependencies"]
    direct = {*project["dependencies"], *extras["pages"], *extras["test"]}
    pinned = set((HOME / "requirements.txt").read_text().split())
    assert {re.sub(r"\s", "", pin).lower() for pin in direct} <= {
        p.lower() for p in pinned
    }


@pytest.mark.parametrize("dataset", ["synth-logit", "synth-linear"])
def test_a_piece_computed_twice_is_the_same(dataset):
    piece = Piece(
        dataset, 3, (4, 40), path="interleaved", n=120, size=experiments.SMALL
    )
    once, again = (grow(piece, draws.make_draw(piece, test_rows=80)) for _ in range(2))
    for name in ("scores", "curves", "fits", "designs"):
        pd.testing.assert_frame_equal(
            pd.DataFrame(getattr(once, name)), pd.DataFrame(getattr(again, name))
        )


# ---- laws that the numbers must obey ----------------------------------------------------------------


@pytest.mark.parametrize("dataset", DATASETS)
def test_the_split_of_the_squared_score_adds_up(dataset):
    scores = artifacts.load(dataset, "scores")
    total = scores["mse"] if "mse" in scores else scores["brier"]
    parts = (
        scores["reliability"]
        - scores["resolution"]
        + scores["uncertainty"]
        + scores["within"]
    )
    size = scores[["reliability", "resolution", "uncertainty"]].abs().max(axis=1)
    # Four significant digits are stored, so the sum can be off by a few units of the last.
    assert ((parts - total).abs() <= 3e-3 * size + 1e-9).all()


@pytest.mark.parametrize("dataset", DATASETS)
def test_metrics_stay_in_their_ranges(dataset):
    scores = artifacts.load(dataset, "scores")
    for name in ("auc", "pr_auc", "accuracy", "ece_width", "ece_count", "coverage80"):
        if name in scores:
            assert scores[name].dropna().between(0, 1).all(), name
    for name in ("log_loss", "brier", "crps", "rmse", "reliability", "resolution"):
        if name in scores:
            assert (scores[name].dropna() >= 0).all(), name


@pytest.mark.parametrize("dataset", [name for name in KNOWN if name in DATASETS])
def test_nobody_beats_the_best_possible_forecast(dataset):
    """Judged by the true chances and averaged over the seeds, no model gets below the floor."""
    keys = ["path", "kind", "p"]
    scores = artifacts.load(dataset, "scores", split="test")
    floor = artifacts.load(dataset, "designs").groupby(keys)["best_log_loss"].mean()
    mean = scores.groupby([*keys, "family"])["log_loss_exact"].mean().reset_index()
    best = mean.set_index(keys).index.map(floor).to_numpy()
    known = np.isfinite(best)
    slack = KNOWN[dataset] * (6 if smoke(dataset) else 1)
    assert (mean["log_loss_exact"].to_numpy()[known] >= best[known] - slack).all()


def test_no_walk_forward_split_sees_the_future(returns):
    """The splits that the finance sweeps used, not a toy example."""
    piece = experiments.pieces("ff-annual")[0]
    draw, horizon = returns.make_draw(piece), returns.horizon("ff-annual")
    assert len(draw.y[0]) == 737  # the pages draw the splits for this many months
    for name in ("expanding", "rolling"):
        for split in draw.schemes[name]:
            assert split.train.max() + horizon <= split.test.min()
