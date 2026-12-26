"""Shared plumbing for the Contrasting Clusters series.

Data loaders, the figure theme, effect sizes, null simulators, the R bridge and
number formatting. Code that teaches a post's idea stays in the post.
"""

from . import (
    copula,
    data,
    dependence,
    effects,
    highdim,
    multivariate,
    paths,
    plot,
    rbridge,
    report,
    resample,
    select,
    shape,
    simulate,
    stein,
    text,
    twosample,
)

SEED = 20261206  # the series' default seed; a post states any other it uses

__all__ = [
    "SEED",
    "copula",
    "data",
    "dependence",
    "effects",
    "highdim",
    "multivariate",
    "paths",
    "plot",
    "rbridge",
    "report",
    "resample",
    "select",
    "shape",
    "simulate",
    "stein",
    "text",
    "twosample",
]
