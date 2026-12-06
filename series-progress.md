# Contrasting Clusters: series progress log

Read this first in any new session. Branch: `series/contrasting-clusters` (local only,
no upstream, never pushed). The brief is the 12-part plan pasted on 2026-12-06; its
phases stop at 🛑 checkpoints for approval.

## Status

| Phase | State |
|---|---|
| 0. Recon | done 2026-12-06, approved ("yes, use R and Python") |
| 1. Infrastructure | done 2026-12-06, awaiting approval |
| 2. Pilot posts (Parts 1–2) | not started |
| 3. Parts 3–12 (pauses after 6 and 9) | not started |

## Decisions

Approved at the Phase 0 checkpoint (2026-12-06), with R added to Python:

1. **Flat slugs** `posts/contrasting-clusters-<topic>/` (nested folders break the home
   listing glob, `check_posts.py`, and the kit path in `posts/_metadata.yml`).
2. **Shared assets in `series/contrasting-clusters/`**: package, R scripts, bib,
   includes, `parts.yml`, landing page, data. Its `README.md` maps it.
3. **Navigation from one file**, `parts.yml`, read by the landing page's listing
   (custom `parts.ejs` template) and by the `_extensions/series-nav/` shortcodes
   (`series-nav top|bottom`, `series-link N`).
4. **Python and R.** One venv `.venv-contrasting-clusters`, kernel
   `contrasting-clusters-blog`, package installed editable. R 4.5 in an isolated
   conda env `.renv-contrasting-clusters`, called from Python through
   `contrasting.rbridge` (JSON in, JSON out); no second kernel.
5. **Datasets**: Palmer penguins (tabular), PBMC 3k (Parts 7, 11, and Part 6 on its
   top variable genes), 20 Newsgroups (Part 8). All three download here.
6. **Existing post** is `posts/cluster-interpretation/` (taken as confirmed). Untouched.
7. **Register**: Register A (as Deep Clustering), with the brief's template inside it,
   the one-word closer kept just before References.
8. **Category** `Contrasting Clusters` (added to `scripts/categories.txt`).
9. **Audience** (brief left it blank): the brief's own example, practising data
   scientists and applied statisticians who know basic stats and Python/R but are not
   specialists in post-selection inference. Change it here if wrong.

## Phase 1: what was built

| Piece | Where | Checked by |
|---|---|---|
| Package `contrasting` (paths, data, plot, effects, simulate, rbridge, report) | `series/contrasting-clusters/python/` | 9 pytest tests, incl. the R bridge |
| R bridge script: clusterpval's exact selective test + naive Wald | `series/contrasting-clusters/R/hier_selective.R` | test: naive p < 0.05 on a null, selective p larger |
| R environment recipe | `R/environment.yml`, `R/install.R` | built here: R 4.5.3, clusterpval 1.0.1, vegan 2.7.5, energy 1.7.12 |
| Data | `data/penguins.csv` (committed, 15 kB); PBMC 3k, 20NG cached by `python -m contrasting.data` (20 s) | `fetch_all()` |
| Bibliography, 43 entries | `references.bib` | every entry against Crossref/doi.org, arXiv API, or venue page |
| Word counter | `scripts/wordcount.py`, `make wordcount` | 11 tests; Pandoc cross-check within 0.4% |
| Navigation | `parts.yml`, `parts.ejs`, `index.qmd`, `_extensions/series-nav/` | rendered: top note, bottom prev/next, landing list |
| Shared callouts | `includes/_double-dipping.qmd`, `_synthesis.qmd`, `_companion-code.qmd` | rendered in the stub |
| Stub Part 1 | `posts/contrasting-clusters-what-differs/` (draft) | rendered in 72 s; `make check-posts` OK |
| Repo wiring | kernel in `make kernels-stub`; `.gitignore` carve-out; ENVIRONMENTS.md section | `make check-posts`, `make test` (72 passed) |

Word counts: existing post `cluster-interpretation` = **2,633** prose words (2,597 body
+ 36 captions; raw file 5,304). The two shared callouts cost **110 words** of every
part's 1,000 that includes both.

Verified on the rendered stub: no draft leak into the home listing, search or sitemap;
no `docs/site_libs/` churn; citations resolve; a planned part renders as plain text,
not a dead link.

## Open items for the author

1. **KmeansInference** (Chen & Witten 2023, needed for Part 2's k-means selective
   test) is no longer on CRAN for R 4.5. Installing it from GitHub
   (`yiqunchen/KmeansInference`) was blocked by the permission layer; it needs your
   OK. clusterpval (hierarchical clustering) installed fine from GitHub.
2. **ClusterDE** (Song et al. 2025) is likewise GitHub/Bioconductor-only and not yet
   installed. Same question.
3. Audience (decision 9) is an assumption.

## Reference verification log (2026-12-06)

Corrections to the seed list, all from primary records:

- Gao, Bien & Witten: JASA **2024** 119(545):332–342 (seed said 2022; that is the
  online-first year).
- Chen & Gao (arXiv:2311.16375): published, *Biostatistics* 26(1), 2025, kxae046.
- Neufeld et al. count splitting (arXiv:2207.00554): published, *Biostatistics*
  25(1):270–287, 2024.
- "Dasgupta et al. 2020": PMLR lists **Moshkovitz, Dasgupta, Rashtchian, Frost**;
  arXiv lists Dasgupta, Frost, Moshkovitz, Rashtchian. Keyed `moshkovitz2020`, cited
  in PMLR order.
- Irpino & Verde: published *Advances in Data Analysis and Classification* 9(2):143–175,
  2015 (arXiv:1110.2295's title differs: "probabilistic … novel").
- Hu et al. survey (arXiv:2409.00743): published *ACM Computing Surveys* 58(8), 2026.
- ClusterDE: the seed's title is a 2023 Research Square preprint whose authors are
  Li, Song, Li, Ge (seed said Song, Li, Ge, Li). The method's published version is
  Song, Chen, Lee, Li, Ge & Li (2025), RECOMB, LNCS, pp. 400–404; the software paper
  is Lee, Song, Chen & Li (2026), *J. Comput. Biol.* 33(1):36–42. Both in the bib.
- Korthauer et al. has seven authors (Kendziorski last).
- Lopez-Paz & Oquab: ICLR 2017 confirmed on iclr.cc's 2017 poster list (OpenReview's
  API needs a browser challenge).
- Added, verified, for reuse: Leiner et al. 2025 (data fission), Neufeld et al. 2024
  (data thinning), Tibshirani & Walther 2005, Gorman et al. 2014 and Horst et al. 2020
  (penguins), Lang 1995 (20NG), Wolf et al. 2018 (Scanpy), Lee et al. 2026.

Nothing unverifiable: no entry was left out.

## Notes for later phases

- Penguins: 333 complete rows of 344. Species are labels, not clusters; parts cluster
  the measurements and use species as the known answer. Bill length vs depth shows
  Simpson's paradox (Part 10).
- LightGBM fails to import on this Mac: use sklearn `HistGradientBoostingClassifier`;
  confirm SHAP's `TreeExplainer` accepts it before Part 6.
- Installed for later parts: scipy (`anderson_ksamp`, `fligner`), `diptest`, `dcor`
  (multivariate energy distance, distance correlation), scikit-bio and vegan
  (PERMANOVA/PERMDISP), `gglasso` (joint graphical lasso), sklearn `NearestCentroid`,
  `LedoitWolf`. GAMLSS and scDD are R; install only if a part runs them.
- Read every API from the installed docs before using it (brief's guardrail).
- Posts never write a number that code did not produce; alt text included.
- Single-post renders rewrite `docs/index.html` and `docs/listings.json`; the final
  ship needs a project render (AGENTS.md).

## Next

Await approval of Phase 1, then Phase 2: write Parts 1 and 2 in full, render, count,
check figures, and report.
