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


def preset(name):
    """One preset of the lab, read from its source."""
    line = re.search(rf"^  {name}: \{{(.*)\}},$", LAB.read_text(), re.M).group(1)
    return {key: float(v) for key, v in re.findall(r"(\w+): (-?[\d.]+)", line)}


def test_lab_noise_preset_is_what_theory_gives():
    """200 features on 1,000 rows, 10 of them real."""
    found = theory.logistic_theory(0.2, VARIANCE, 0.0)
    chosen = preset("noisy")
    assert chosen["scale"] == pytest.approx(found["scale"], abs=0.006)
    assert chosen["noise"] == pytest.approx(found["noise_sd"], abs=0.006)
    assert f"Math.sqrt({VARIANCE})" in LAB.read_text()


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_lab_arithmetic(tmp_path):
    """The lab's integrals match quadrature for the optimal and a spoiled forecast."""
    # Older versions of Node.js need to be told that these files are modules.
    (tmp_path / "package.json").write_text('{"type": "module"}')
    for source in LAB.parent.glob("*.js"):
        shutil.copy(source, tmp_path)
    script = f"""
    import {{measure, PRESETS}} from {json.dumps((tmp_path / LAB.name).as_uri())};
    console.log(JSON.stringify({{optimal: measure(PRESETS.optimal), noisy: measure(PRESETS.noisy)}}));
    """
    done = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    got = json.loads(done.stdout)
    best = best_binary(VARIANCE, 0.0)
    for name in ("log_loss", "brier", "auc", "accuracy"):
        assert got["optimal"][name] == pytest.approx(best[name], abs=3e-4), name
    assert got["optimal"]["beta"] == pytest.approx(1, abs=1e-6)
    assert got["optimal"]["ece"] == pytest.approx(0, abs=1e-9)
    found = theory.logistic_theory(0.2, VARIANCE, 0.0)
    for name, key in (("log_loss", "log_loss"), ("brier", "brier"), ("auc", "auc")):
        assert got["noisy"][name] == pytest.approx(found[key], abs=1.5e-3), name
    assert got["noisy"]["beta"] == pytest.approx(found["slope"], abs=1.5e-3)
