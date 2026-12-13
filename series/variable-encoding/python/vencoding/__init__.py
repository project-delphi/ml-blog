"""vencoding: shared code for the Variable Encoding series.

``data`` loads the committed datasets, ``encoders`` fits input encodings on
training rows, ``train`` trains a model while logging every epoch, ``metrics``
computes the scorecard, ``runs`` holds the experiment scripts that fill
``cache/``, ``report`` reads the cache back, ``rbridge`` runs R code, and
``plot`` holds the figure defaults.
"""

from . import data, encoders, metrics, plot, rbridge, report

__all__ = ["data", "encoders", "metrics", "plot", "rbridge", "report"]
