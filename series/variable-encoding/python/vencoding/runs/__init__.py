"""Experiment scripts: each trains every configuration a part reports, over
several seeds, and writes the results to ``series/variable-encoding/cache/``.

Run one with ``.venv-variable-encoding/bin/python -m vencoding.runs.<name>``.
The posts read the cache; they never train anything at render time.
"""
