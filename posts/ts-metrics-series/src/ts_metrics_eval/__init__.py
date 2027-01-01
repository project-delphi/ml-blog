"""Evaluate time-series forecasts: splits, baselines, metrics and diagnostics.

The code behind the series in ``posts/ts-metrics-series``. Every experiment is a
function in ``ts_metrics_eval.experiments`` that writes a small file to
``artifacts/``, and the pages only read those files.
"""

from pathlib import Path

__version__ = "1.0.0"

# The series folder: src/ts_metrics_eval/__init__.py is two levels below it.
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"
ARTIFACTS = ROOT / "artifacts"
FIGS = ROOT / "figs"
