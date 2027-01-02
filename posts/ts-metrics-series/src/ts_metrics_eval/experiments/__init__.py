"""The experiments behind the parts. Each module builds the artifacts of one part.

A module has a ``build()`` that returns ``{artifact name: payload}``. The runner
saves them under ``artifacts/``. A module may name, in ``DIGITS``, an artifact that
needs more significant digits than the usual five:

    python -m ts_metrics_eval.experiments            # every part
    python -m ts_metrics_eval.experiments part01     # one part
"""

from __future__ import annotations

import importlib
import time

from .. import artifacts

PARTS = [f"part{i:02d}" for i in range(1, 12)]


def run(names: list[str] | None = None) -> None:
    """Build and save the artifacts of the named parts (default: all of them)."""
    for name in names or PARTS:
        started = time.perf_counter()
        module = importlib.import_module(f"{__name__}.{name}")
        digits = getattr(module, "DIGITS", {})
        for artifact, payload in module.build().items():
            path = artifacts.save(
                artifact, payload, digits.get(artifact, artifacts.DIGITS)
            )
            size = path.stat().st_size / 1000
            print(
                f"{name}: wrote {path.relative_to(artifacts.ARTIFACTS)} ({size:.0f} kB)"
            )
        print(f"{name}: {time.perf_counter() - started:.0f} s")
