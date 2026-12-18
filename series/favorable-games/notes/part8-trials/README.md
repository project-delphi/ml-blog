# Trial scripts for Part 8

Quick experiments from 2026-12-16 that led to decision 5 in `../../progress.md`: which model
quotes the odds on the electricity price, and how a boosted tree does against it. They used
one seed and wrote to a temporary folder, so **don't quote their numbers in a post**. They are
kept as a starting point for the real pipeline, which belongs in `python/favgames/runs/`.

| Script | What it tried |
|---|---|
| `elec_fetch.py` | download the ELEC2 data set (OpenML 151) |
| `elec_spike.py` | a walk-forward LightGBM on lagged features |
| `elec_garch.py`, `elec_market.py`, `market_spike.py` | a time-series model that quotes the odds |
| `elec_vs_garch.py` | the boosted tree against that Market |
| `elec_market_ladder.py` (`ladder.out.txt`, `ladder_diag.out.txt`) | which additions improve the Market |
| `elec_bootstrap.py` (`bootstrap.out.txt`) | week-block bootstrap intervals for the edge |
| `elec_stack.py` (`stack.out.txt`) | the Market that was adopted: past residuals, stacked |
| `options_spike.py`, `options_spike2.py` | reading the SPY option data for Part 10 |

They run in `.venv-favorable-games-pipeline`.
