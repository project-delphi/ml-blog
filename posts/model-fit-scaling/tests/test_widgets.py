"""The numbers inside the widgets agree with the Python code."""

import json
import re
import shutil
import subprocess

import pytest
from conftest import HOME
from fit_scaling import theory
from fit_scaling.oracle import best_binary

LAB = HOME / "widgets" / "lab.js"
VARIANCE = 1.8  # of the true log-odds in the lab

needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")


def preset(name):
    """One preset of the lab, read from its source."""
    line = re.search(rf"^  {name}: \{{(.*)\}},$", LAB.read_text(), re.M).group(1)
    return {key: float(v) for key, v in re.findall(r"(\w+): (-?[\d.]+)", line)}


def from_widget(folder, expression, names="measure, PRESETS", file=LAB):
    """The value of a JavaScript expression that may use some names of a widget's file."""
    # Older versions of Node.js need to be told that these files are modules.
    (folder / "package.json").write_text('{"type": "module"}')
    for source in LAB.parent.glob("*.js"):
        shutil.copy(source, folder)
    script = f"""
    import {{{names}}} from {json.dumps((folder / file.name).as_uri())};
    console.log(JSON.stringify({expression}));
    """
    done = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(done.stdout)


def test_lab_noise_preset_is_what_theory_gives():
    """200 features on 1,000 rows, 10 of them real."""
    found = theory.logistic_theory(0.2, VARIANCE, 0.0)
    chosen = preset("noisy")
    assert chosen["scale"] == pytest.approx(found["scale"], abs=0.006)
    assert chosen["noise"] == pytest.approx(found["noise_sd"], abs=0.006)
    assert f"Math.sqrt({VARIANCE})" in LAB.read_text()


@needs_node
def test_lab_arithmetic(tmp_path):
    """The lab's integrals match quadrature for the optimal and a spoiled forecast."""
    got = from_widget(
        tmp_path,
        "Object.fromEntries(Object.entries(PRESETS).map(([k, at]) => [k, measure(at)]))",
    )
    best = best_binary(VARIANCE, 0.0)
    for name in ("log_loss", "brier", "auc", "accuracy"):
        assert got["optimal"][name] == pytest.approx(best[name], abs=3e-4), name
    assert got["optimal"]["beta"] == pytest.approx(1, abs=1e-6)
    assert got["optimal"]["ece"] == pytest.approx(0, abs=1e-9)
    found = theory.logistic_theory(0.2, VARIANCE, 0.0)
    for name, key in (("log_loss", "log_loss"), ("brier", "brier"), ("auc", "auc")):
        assert got["noisy"][name] == pytest.approx(found[key], abs=1.5e-3), name
    assert got["noisy"]["beta"] == pytest.approx(found["slope"], abs=1.5e-3)


@needs_node
def test_lab_presets_do_what_the_overview_says(tmp_path):
    """Overconfidence costs only reliability. Noise features also cost ranking and resolution."""
    got = from_widget(
        tmp_path,
        "Object.fromEntries(Object.entries(PRESETS).map(([k, at]) => [k, measure(at)]))",
    )
    best, extreme, noisy = got["optimal"], got["overconfident"], got["noisy"]

    def resolution(one):  # as the lab draws it, with the leftover inside the bins
        return one["uncertainty"] + one["reliability"] - one["brier"]

    for name in ("log_loss", "brier", "ece", "reliability"):
        assert extreme[name] > best[name] + 0.01, name
        assert noisy[name] > extreme[name], name
    for name in ("auc", "accuracy"):
        assert extreme[name] == pytest.approx(best[name], abs=1e-9), name
        assert noisy[name] < best[name] - 0.05, name
    assert extreme["beta"] == pytest.approx(0.5, abs=1e-6)
    assert resolution(extreme) == pytest.approx(resolution(best), abs=1e-3)
    assert resolution(noisy) < 0.6 * resolution(best)


@needs_node
def test_lab_recalibrates_at_every_slider_position(tmp_path):
    """Newton's steps used to run away at extreme forecasts, and the tiles said "none"."""
    got = from_widget(
        tmp_path,
        "[0.3, 1, 1.65, 2.5, 3].flatMap((scale) => [0, 0.5, 1.9, 3].flatMap((noise) =>"
        " [-2, 0, 2].map((shift) => ({scale, noise, shift, ...measure({scale, noise, shift})}))))",
    )
    assert len(got) == 60
    for at in got:
        assert at["alpha"] is not None and at["beta"] is not None, at
        if at["noise"] == 0:
            assert at["beta"] == pytest.approx(1 / at["scale"], abs=1e-6)
            assert at["alpha"] == pytest.approx(-at["shift"] / at["scale"], abs=1e-6)


@needs_node
def test_the_gap_tile_says_which_way_it_goes(tmp_path):
    """Leaky folds can score below the training loss, and then the tile says "less"."""
    explorer = LAB.with_name("explorer.js")
    got = from_widget(
        tmp_path,
        "[[0.9, 0.7], [0.689, 0.7], [0.6930, 0.6933], [null, 0.7]].map((d) => gapWords(...d))",
        "gapWords",
        explorer,
    )
    assert got == [
        ["0.200", "more than the training loss, 0.700"],
        ["0.011", "less than the training loss, 0.700"],
        ["0.000", "away from the training loss, 0.693"],
        ["none", "gap to the training loss"],
    ]
