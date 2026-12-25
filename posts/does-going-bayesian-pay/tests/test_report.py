"""The paired comparison must line up splits, whatever order the rows arrive in."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from bayespay import evaluate, report  # noqa: E402


def test_compare_pairs_by_split():
    rng = np.random.default_rng(0)
    rows, want = [], {}
    for n, full in ((50, False), (353, True)):
        base, gain = rng.normal(10, 3, 50), rng.normal(-1, 0.5, 50)
        want[full] = evaluate.paired(gain)
        for k in range(50):
            key = dict(data="diabetes", family="L1", repeat=k // 5, fold=k % 5)
            size = n + (k % 5 == 0) * full  # full training sets differ by a row
            for side, v in (("penalised", base[k]), ("bayes", base[k] + gain[k])):
                rows.append(key | dict(n=size, full=full, side=side, score=v))
    cells = pd.DataFrame(rows).sample(frac=1, random_state=1)
    out = report.compare(cells, "score")
    assert len(out) == 2 and (out.splits == 50).all()
    for full, r in zip(out.full, out.itertuples()):
        np.testing.assert_allclose([r.diff, r.lo, r.hi], want[full])
        assert r.verdict == "win"
