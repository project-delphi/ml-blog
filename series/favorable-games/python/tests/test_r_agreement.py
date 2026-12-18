"""The R tabs compute what the Python tabs compute."""

import json

import numpy as np
import pytest
from favgames import kelly as K
from favgames import rbridge

try:
    rbridge.rscript()
    HAVE_R = True
except FileNotFoundError:
    HAVE_R = False

pytestmark = pytest.mark.skipif(
    not HAVE_R, reason="the series R environment is not built"
)


def test_testthat_suite_passes():
    out = rbridge.run(
        'res <- as.data.frame(testthat::test_dir("R/tests/testthat", reporter = "silent",'
        " stop_on_failure = FALSE)); cat(sum(res$failed) + sum(res$error), sum(res$nb))"
    )
    failed, total = map(int, out.split()[-2:])
    assert failed == 0 and total > 0


def test_r_and_python_solve_the_same_programmes():
    rng = np.random.default_rng(5)
    problems = []
    for _ in range(12):
        s = 4
        sets = [
            sorted(rng.choice(s, int(rng.integers(1, s)), replace=False).tolist())
            for _ in range(4)
        ]
        sets.append(list(range(s)))  # cash
        odds = [*rng.uniform(1.5, 5.0, 4).tolist(), 1.0]
        p = rng.dirichlet(np.ones(s)).tolist()
        problems.append({"sets": sets, "odds": odds, "p": p})
    code = f"""
    source("R/kelly.R")
    probs <- jsonlite::fromJSON('{json.dumps(problems)}', simplifyVector = FALSE)
    out <- lapply(probs, function(q) {{
      M <- payout_matrix(lapply(q$sets, function(A) unlist(A) + 1), unlist(q$odds), 4)
      sol <- solve_kelly(unlist(q$p), M)
      list(growth = sol$growth, mult = as.vector(M %*% sol$lambda))
    }})
    cat(jsonlite::toJSON(out, digits = 17, auto_unbox = TRUE))
    """
    r_out = json.loads(rbridge.run(code))
    for q, r in zip(problems, r_out, strict=True):
        M = K.payout_matrix(q["sets"], q["odds"], 4)
        lam, W = K.solve(q["p"], M)
        assert r["growth"] == pytest.approx(W, abs=1e-7)
        assert np.allclose(r["mult"], M @ lam, atol=1e-4)


def test_r_critical_fraction_matches():
    out = rbridge.run(
        'source("R/kelly.R"); cat(sprintf("%.15f", sapply(c(0.55, 0.6, 0.75), coin_critical)))'
    )
    r_vals = [float(v) for v in out.split()]
    for p, v in zip((0.55, 0.6, 0.75), r_vals, strict=True):
        assert v == pytest.approx(K.coin_critical(p), abs=1e-12)
