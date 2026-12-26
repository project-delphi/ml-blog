"""Every number a post quotes from its widget is what the widget shows.

Each part with a widget has a ``widgets/check_part<N>.mjs`` that calls favkit.js
exactly as the widget does, asserts the sentences the prose writes about it, and sweeps
every setting of its controls for NaN or Infinity.
"""

import shutil
import subprocess

import pytest
from favgames.paths import WIDGETS

NODE = shutil.which("node")
CHECKS = sorted(WIDGETS.glob("check_part*.mjs"))


@pytest.mark.skipif(NODE is None, reason="node is not installed")
@pytest.mark.parametrize("script", CHECKS, ids=[c.stem for c in CHECKS])
def test_widget_claims(script):
    run = subprocess.run(
        [NODE, str(script)], capture_output=True, text=True, timeout=600
    )
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-2000:]
