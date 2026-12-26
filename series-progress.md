# Contrasting Clusters: series progress log

Read this first in any new session. The series merged as drafts in PR #328 and was
un-drafted on `feat/contrasting-clusters-publish`; check `gh pr list` before acting. The brief is the 12-part plan pasted on 2026-12-06; its
phases stop at 🛑 checkpoints for approval.

## Status

| Phase | State |
|---|---|
| 0. Recon | done 2026-12-06, approved ("yes, use R and Python") |
| 1. Infrastructure | done 2026-12-06, approved ("yes": install KmeansInference + ClusterDE, start Phase 2) |
| 2. Pilot posts (Parts 1–2) | done 2026-12-06, approved ("yes") |
| 3. Parts 3–12 (pauses after 6 and 9) | Parts 3–6 approved ("Yes, keep going"); Parts 7–9 done; Part 9 pause approved ("yes, continue"); Parts 10–12 done; all twelve drafted, awaiting review |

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

1. **ClusterDE** needs Cairo and textshaping (graphics libraries) through CellMixS →
   scater → ggrastr/ragg; both failed to compile from source. Next try: conda-forge
   binaries `r-cairo r-textshaping r-ragg`, then ClusterDE with required
   dependencies only (`dependencies=TRUE` pulled in arrow and ran 40+ minutes).
   Parts 1–2 only cite ClusterDE, so this does not block Phase 2.
2. Audience (decision 9) is an assumption.

## R environment notes (2026-12-06)

- Miniconda here is x86_64; an x86_64 R cannot compile against the arm64 Command
  Line Tools. The env is built with `CONDA_SUBDIR=osx-arm64` plus `compilers`, and
  installs run with its `bin/` first on `PATH` (recipe in `R/environment.yml`).
- A conda env cannot be moved with `mv`: R hard-codes its prefix. Rebuild instead.
- Quarto walks the project folder during a render, including `.renv-*`, so a render
  fails if an R install is writing there at the same moment. Do not overlap them.
- Installed and working: clusterpval 1.0.1, KmeansInference 0.1.0 (CADET's sibling,
  all-features test), CADET 0.1.0 (per-feature test; installed after "yes, with
  CADET"), vegan 2.7.5, energy 1.7.12.
- Render time: a single-post render costs about 55 s before any cell runs (Quarto
  1.6.40 indexing the project), so a part has about 60 s of computation to spend.
  Part 2 renders in 116 s; its CADET calls are 44 s of that.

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

## Phase 2: pilot posts (2026-12-06)

| Part | Words (body + captions + callouts) | Render |
|---|---|---|
| 1. What does it mean to differ? | 881 (727 + 44 + 110) | ~63 s |
| 2. The double-dipping trap | 793 (714 + 27 + 52) | ~116 s |

- Part 1: penguins, k-means k = 3 (stable over 10 seeds; ARI 0.80 against species).
  Clusters B and C have the same mean bill length but different dependence
  (r = 0.09 vs 0.65) and B's spread is wider. Cover: the dependence scatter.
- Part 2: 200 null blobs (n = 100, q = 5) through CADET. Naive 70% rejections,
  selective 5.5%; CV logistic AUC ≥ 0.988 on every null dataset; the two halves of
  one blob skew in opposite directions (1.08, −0.86). Power at a 3 SD shift 98%, at
  1.5 SD 37% (naive 100%). Cover: the p-value histograms.
- Caught by the posts' own asserts: Part 2's first draft said conditioning "does not
  throw the signal away"; at 1.5 SD the selective test finds 37%. The sentence now
  states the cost, checked against an independent seed sweep (1 SD 9%, 1.5 SD 35%,
  2 SD 79%, 3 SD 97%).
- Part 1's earlier draft said B is wide "because B mixes two kinds of bird"; B holds
  three groups (Chinstrap females and males, Adélie males), so the claim became a
  measured SD comparison.
- Cut for length: Part 2 gives the alternatives to selective inference (count
  splitting, data thinning, data fission, ClusterDE) one sentence each, with no
  worked example. An exploratory dip test on cluster B's bill length (p = 0.04)
  was left out of Part 1; it belongs to Part 9.

## Phase 3: Parts 3–12

| Part | Words | Render | Data |
|---|---|---|---|
| 3. One feature at a time | 998 (813 + 57 + 128) | ~67 s | PBMC 3k, CD8 vs CD4 T cells |
| 4. All features at once | 755 (626 + 63 + 66) | ~78 s | simulated, 4 kinds × 1,000 studies |
| 5. From two clusters to K | 704 (527 + 53 + 124) | ~69 s | PBMC 3k, all 8 clusters |
| 6. Tens to hundreds of features | 727 (574 + 24 + 129) | ~85 s | PBMC 3k, CD14+ vs FCGR3A+ monocytes, 200 genes |
| 7. Thousands of features | 724 (572 + 32 + 120) | ~71 s | PBMC 3k, 40 monocytes × 20 draws, real and random labels |
| 8. Millions of features | 738 (631 + 41 + 66) | ~72 s | 20 Newsgroups, sci.* vs rec.*, 1.49M n-grams |
| 9. Shape, one feature | 961 (705 + 89 + 167) | ~61 s | Penguin clusters B vs C (Part 1), plus 3 × 1,000 simulated studies |
| 10. Dependence | 673 (494 + 54 + 125) | ~79 s | Penguin clusters, bill length vs depth; 200 k-means splits of a normal cloud |
| 11. Multivariate shape | 794 (588 + 78 + 128) | ~90 s | Penguin clusters A vs B, 4 features; 4 × 1,000 simulated studies |
| 12. In practice | ~860 | ~79 s (125 s once under an unrelated cache-cleanup load) | Penguin clusters B vs C, every layer; 100 bootstrap refits |

- Part 3: 8,991 genes, 710 at q < 0.05, 578 of them |d| < 0.5. New helper
  `effects.per_feature` (vectorised d, AUC, detection, level where detected, BH q;
  untestable constant features get NaN). CD8B is a pure detection difference
  (38% vs 16% detected, same level where detected). Cover: the volcano plot.
- Caught before render: the first draft's hook said a p-value-sorted list puts
  overlapping genes beside separating ones. Within one comparison every gene shares
  n, so the two orders nearly agree (Spearman 0.97, 47 of the top 50 shared). The
  post now says the sample size moves the cut-off and the meaning of p between
  comparisons, shown by ten draws of 30 cells per cluster (4–26 genes pass; large
  effects keep their d, r ≥ 0.93).

- Part 4: new module `contrasting.twosample` (Bonferroni min-t, Hotelling with D,
  energy test, classifier two-sample test). The energy test is our own vectorised
  permutation (27× faster than dcor's; statistic equal to `dcor.energy_distance`,
  p within 0.03 of dcor's in the test). No test wins everywhere: Hotelling 100% on
  the thin-direction shift where per-feature 24% and energy 30%; energy and
  classifier 100% on flipped correlation where the mean tests are at the null rate;
  per-feature 88% with one shifted feature of 30, classifier 8%.
- Caught by the asserts: at 200 replicates the null row read 9.5–11% (Hotelling is
  exact, so a seed run of bad luck: over 2,000 seeds it is 4.8%). Raised to 1,000
  replicates, made possible by the faster energy test, rather than choosing seeds.
  Null row now 5.5–6.0%, classifier 2.3% (conservative; the prose says so).

- Part 5: NK cells' top 8 genes against the rest (d 3.1–6.0) shrink to a median
  40% against CD8 T cells, their nearest cluster; TYROBP, FCER1G, FCGR3A and CD3D
  enter the top 8 only against CD8 T. Pairwise map: genes with |d| ≥ 1 for all 28
  pairs; CD4–CD8 T is the closest (14). New helper `effects.cohens_d_columns`.
  Cover: the marker dot plot.

- Part 6: S100A8 and S100A9 (r 0.83, |d| 2.2 and 1.7) are kept by lasso stability
  selection in 94% and 6% of half-samples; the elastic net keeps both; grouped by
  correlation (average |r| ≥ 0.5) their group is kept in 100%. Top-10 agreement with
  |d|: SHAP 6, elastic net 5, stability 7. New module `contrasting.select`
  (correlation groups, stability selection) with a test. Cover: the rank heatmap.
- Caught by the asserts: the depth-2 tree also splits on LYZ and on FCGR3A again,
  so "splits only on FCGR3A" became "its predictions rest on one gene" (asserted
  equal to a one-split tree). scikit-learn 1.9 deprecates `penalty=`; the posts use
  `l1_ratio=` (checked: identical coefficients, no warnings).

- Part 7: training accuracy 1 for real and random labels alike; screening 50 genes
  on all rows gives 97% held-out accuracy on random labels; screening inside, module
  score and shrunken centroids give 48–49% on random and 92–95% on real labels (all
  genes unscreened 86%). Reference added: ambroise2002 (Ambroise & McLachlan, PNAS
  99(10):6562–6566, 2002, doi 10.1073/pnas.102102699; checked against PMC124442).
  New module `contrasting.highdim` (ModuleScore, shrunken_genes) with a test; the
  test's first planted effect (2 SD, n = 20 a side) lost to noise by chance, raised
  to 3 SD. sklearn's NearestCentroid shrinkage read from source: Tibshirani et al.'s
  standardisation m_k (s_j + s_0), s_0 the median, then soft threshold.

- Part 8: 1,486,813 word 1–3-grams over 7,931 posts; 84% in one post. Fisher's
  smallest attainable p needs support ≥ 5, so 96% of features can never reach
  p < 0.05 (helper `text.min_attainable_p`, tested equal to `fisher_exact`). Lasso on
  all vs filtered: 718 each, 712 shared, the unfiltered fit spends 4 on features in
  2–3 posts; same 88% held-out accuracy at a tenth of the time.
- Caught by the figure, not the asserts: a Dirichlet prior proportional to the two
  clusters' own counts (my first choice, α0 = 1000) gives every feature seen in only
  one cluster the same δ (7.79 for 1 or 100 occurrences), so it shrinks nothing. The
  post now uses a flat prior (one pseudo-count each; 0.49 vs 4.41) and says an
  informative prior needs an independent background. `text.log_odds_dirichlet` takes
  `prior=` explicitly; a test pins the pitfall. Prior strength matters: top 50 at
  α = 1 share 46 with α = 0.1 and 24 with α = 10 (stated in the callout).
- The clusters here are the newsgroup hierarchy, fixed in advance, so the
  double-dipping include is replaced by a sentence pointing to Part 2.

- Part 9: B vs C bill length, means 47.7/47.6, Welch p = 0.853, Levene 0.002,
  KS 0.108, AD (9,999 permutations) 0.041 (0.040–0.046 over seeds). Shift function:
  deciles 10–20% 1.3/1.7 mm below, 60–90% 1.1–1.3 above; the same three deciles
  (10th, 70th, 80th) miss zero over ten bootstrap seeds. Wasserstein split on
  standardised features: bill length 1% location, 58% size, 41% shape; the others
  ≥ 99% location. B = 63 Chinstraps + 22 male Adélies; dip p 0.038 (C 0.643): the
  Part 1 reservation, now used and labelled a hint.
- Power at n = 60, matched mean and SD (1,000 studies, stable within ±1 point over
  two seeds): two peaks → KS 23%, AD 14%, Levene 14%; heavy tails → Levene 32%,
  AD 16%, KS 14%; t ≈ 4% throughout. The post says no test sees every departure
  and does not crown Anderson–Darling.
- New `contrasting.shape` (wasserstein_parts, shift_function, beyond_the_mean),
  3 tests; the AD table's cap/floor warning is filtered inside the helper.
- Synthesis guardrail: the post says ranking features by each Wasserstein part is
  the series' own suggestion, and carries `_synthesis.qmd`.

- Part 10: pooled r(bill length, depth) −0.23; species 0.39–0.65; clusters A/B/C
  0.14/0.09/0.65. B = 63 Chinstraps (r 0.58) + 22 male Adélies (shorter, deeper
  bills), so the between-species step cancels the within trend: Pearson p 0.427,
  distance correlation 0.31, permutation p 0.010 (9,999 resamples; 0.009–0.010 over
  seeds; 999 resamples gave 0.006–0.011, so the assert is p < 0.05). All six pairs
  weaker in B on r and on ρ; bill length–body mass changes sign. Caveat: k-means
  halves of a r = 0.6 normal cloud have r 0.07–0.30 (90% of 200 splits).
- New `contrasting.dependence` (pseudo_observations, fisher_z_test,
  differential_correlation), 3 tests.

- Part 11: own vectorised PERMANOVA and PERMDISP (centroid), F equal to scikit-bio's
  (tested). Equal centroids, 4-D, 1,000 studies, 99 permutations: PERMANOVA 5% / 5%
  for equal sizes (equal or double SD), 33% when the 20-row cluster has double SD,
  0% when the 80-row one does; dispersion test 100% whenever spreads differ (Anderson
  & Walsh 2013 reproduced). A vs B: pseudo-F 167, p < 0.001; dispersion p 0.002,
  spread 1.07 vs 0.91.
- Caught by the figure: my first draft said the contrastive direction "ignores sex"
  (overall sex AUC 0.53). That was composition: B's Adélies are all male. Within
  Chinstraps it separates sex better than PC1 (0.88 vs 0.77). Rewritten: cPC is
  almost pure bill length (|loading| 0.95; B's SD 1.7× A's, the largest ratio) and
  puts B's species 3.1 SD apart against 2.6 along PC1; holds for α 1–5.
- Witness (Gaussian, median bandwidth) r −0.95 with bill length; densest for A at
  its female Adélies, for B at its male Chinstraps; B's male Adélies −0.06.
- New `contrasting.multivariate` (permanova, permdisp, contrastive_directions,
  mmd_witness), 3 tests.

- Part 12: practice by field (single-cell, ecology, text, interpretable clustering,
  neuroscience), each claim sourced. Pullin & McCarthy wording checked against the
  abstract: 59 methods; Wilcoxon, t-test and logistic regression singled out. Six-step
  default workflow labelled the series' own assembly plus `_synthesis.qmd`. Bootstrap
  ARI for k = 3: 5th percentile 0.85 over 100 refits. B vs C layers: bill length
  58% size / 41% shape; the three largest Spearman gaps all involve bill length
  (max 0.85). Open problems: inference beyond the mean, one scale across layers,
  power, choosing the contrast.

## Pedagogy pass (newcomers to clustering)

Asked for after Part 12 ("do a check for pedagogy, particularly for those new to
clustering"). Two fresh readers read all twelve rendered parts in order: an analyst
who knows t-tests and regression, and a biology PhD student with one stats course.
Neither had clustered. Clarity scores (analyst / student): 7/7, 6/4, 6/6, 6/5, 7/7,
5/4, 7/6, 5/4, 6/5, 5/4, 3/3, 7/7. Both flagged the same defects:

- Real bugs: `np.int64(63)` printed in Parts 9 and 10 (inline counts not cast to
  int); Part 4's "a direction in which the features seldom disagree" read as the
  opposite of the figure; Part 6's "by 1.7 and 2.2" listed S100A9 before S100A8;
  Part 12's caption said "standard deviations" where Part 9 says squared.
- Never-defined terms, now glossed in one line where first used: k-means (Part 1,
  which every later part leans on), adjusted Rand index (Parts 1, 12), AUC (named
  in Part 1), q-value (Part 3), permutation test and kernel (Part 4), principal
  component (Parts 5, 11), lasso and boosting (Part 6), cross-validation (Parts 2,
  7), pseudo-count and Fisher's exact test (Part 8), quantile, bootstrap and
  Wasserstein (Part 9), PERMANOVA and centroid (Part 11). Part 10's Sklar paragraph
  replaced by its practical point (ranks strip each feature's own shape). Part 1
  gains a one-sentence roadmap. Part 2 says why null p-values come out flat and what
  count splitting does.
- Not acted on: the one-word closers (readers found them odd; kept, as on
  roc-and-auc); Part 5's "why is d larger against CD8 than the rest" (needs a
  checked answer, not a guess).
- False alarm from my own tooling: text cut at "<" came from my markdown cleaner's
  tag-stripping regex, not the pages.
- Parts 3 and 9 trimmed back to 999 words to fit the glosses.

## Review of PR #328 (code-review, medium)

- Important, fixed: `text.min_attainable_p` put every document in the larger
  cluster; the smallest p puts them in the smaller one. Part 8's threshold is 5
  either way (3,952 vs 3,979 posts), so no published number moved. Test now checks
  both directions against `fisher_exact`.
- Nits fixed: `min_feature_test` ignores features constant in both groups (was
  returning p = 1); `pos_mean` counts only positive values; `ModuleScore` refuses
  k > n_features / 2; `wordcount.py` strips comments and display maths outside code
  fences only, and honours `--limit 0` (two new tests). Word counts unchanged.
- Nit not acted on: `make test` does not run the series package tests (they run with
  `.venv-contrasting-clusters/bin/python -m pytest series/contrasting-clusters/python/tests`).
  Adding them to `make check` is a Makefile change; asked first per the brief.

## Next

Published 2026-12-06: `draft: true` removed from all twelve parts and the landing
page, `parts.yml` statuses set to `published`, each part re-executed (the freeze
cannot be realigned: inline values are spliced into it), then a project render to
put them in the listing, search, sitemap and feed. Open items: ClusterDE install;
`make test` skipping the series package tests (Makefile, ask first); two word-count
edge cases (multi-line YAML captions, comments wrapping a fence).

## Parts 13-16: pairs of features (2026-12-06)

Asked for: four posts, at most 1,000 words each excluding code and references, on how
traditional tests, copulas, Stein's method, and copulas with Stein's method help
contrast two clusters on a pair of features.

| Part | Words | Compute (cells) | What it shows |
|---|---|---|---|
| 13. Pairs, the traditional way | 808 | ~20 s | Hotelling, Box's M, Fisher z, 2-D KS, energy: 3-10% power on a copula-only difference |
| 14. Pairs through copulas | 858 | ~30 s | Cramér-von Mises copula test: 94%; 5% when only the spreads differ |
| 15. Pairs through Stein's method | 902 | ~80 s | KSD of B against A's fitted normal: 28%; 100% on spread; 2% swapped |
| 16. Copulas and Stein together | 839 | ~200 s | KSD on normal scores: 99%; 5% on spread; 0% swapped |

- One synthetic design for all four (`simulate.pair_clusters`): 500 rows a cluster,
  normal marginals, A a Gaussian copula (r = 0.7), B a Clayton copula with the same
  Kendall's tau (theta 1.95). Kinds `none`, `spread` (B 1.5x wide), `copula`,
  `swapped`. Worked pair at `cc.SEED`; studies at `cc.SEED + 1000 + 2i`, 200 each,
  99 permutations, through `simulate.rejection_rates`, so the four posts' tables
  agree cell for cell.
- n chosen on power, before looking at draws: at n = 300 the copula test had 65% power
  and missed on the worked draw (p = 0.12); at 500 it has 94%.
- New modules `contrasting.copula` (normal scores, empirical copula, CvM statistic,
  rank-and-re-rank permutation test, tail dependence, corner counts) and
  `contrasting.stein` (IMQ Stein kernel from matrix products, Gaussian and KDE scores,
  KSD permutation test that refits the model per shuffle, Stein witness); Box's M and
  the 2-D KS test added to `twosample`. Stein kernel checked against the 3-D reference
  to 1e-14; KDE score against finite differences; 5 new tests (38 pass).
- Found while building, now in the posts: the Stein test is one-sided (B against a
  Gaussian copula fitted to a Clayton A: 0%, the copula test 94%). On raw values its
  power goes to marginal noise: normal scores from the pooled rows (bounded, marginals
  free) give 30.5%, per-cluster normal scores 99%, so the gain is identical marginals,
  not bounded values. Re-ranking inside each permutation matters: without it the
  per-cluster normal-score test is conservative (1.5% power at n = 300).
- Caught by looking at figures: the first Part 15 figure was a Stein variational
  gradient field described as "arrows point outward from the corner"; they did not,
  and a mean shift dominated it. Replaced by the scalar Stein witness. Its raw-value
  split across the diagonal was checked: matching B's mean and covariance to A's
  shrinks it below a third (asserted in the post). Part 14's grid caption first
  called the corner cell the only large change; one off-diagonal cell moves more
  (-17), and the prose now says so. Part 13's heading "Every test passes the pair"
  sat above an energy p of 0.039 (6.5% power, so luck); reworded.
- References added and verified (Crossref, PMLR): box1949, fasano1987,
  remillard2009, genest2009, liu2016ksd, chwialkowski2016, gorham2017. PMLR gives
  Liu, Lee and Jordan without middle initials; the bib follows it.

### Rewritten on real data (2026-12-06, same day)

Asked for, in turn: real stock pairs and KDD Cup 99 http/smtp; at most 1,300 words;
at least 10,000 points per example; then no synthetic data at all. All four posts now
use two real datasets and no simulation.

| Part | Words | Compute (cells) | What it shows |
|---|---|---|---|
| 13 | 1,100 | ~90 s | All classical tests reject web vs mail; Box's M and Fisher z also reject 22-69% of same-service draws |
| 14 | ~920 | ~45 s | Copula test calibrated; 65% at 200 each, 92% at 400; mail's dependence is one corner (upper tail 0.76 at q = 0.02) |
| 15 | ~1,090 | ~270 s | Raw Stein: mail fails web's normal in every draw (location); turbulent days do not fail calm's normal (p 1.0, 0.76) because calm days misfit it more |
| 16 | ~1,030 | ~250 s | Stein on normal scores: rejects both stock directions; on KDD 76% vs CvM 65% at 200 each; maps show mail's top-right corner, turbulent days' diagonal |

- KDD: `data.kdd_connections()` caches every normal http and smtp connection from the
  full data (565,287 web, 95,126 mail) as Parquet; the first load takes ~4 min and
  6 GB. `data.break_ties` nudges by at most 1e-6 so ranks exist. k-means on the three
  features recovers the service at ARI 0.86. Mail's top-right group: 2,031
  connections (2.1%), ~12 kB sent, ~1.4 kB back; without it r falls from 0.51 to 0.11.
- Stocks: Meta and Amazon histories give fewer than 10,000 days, so the pairs are
  Apple-Microsoft and Walmart-Target, 1986-03-14 to 2026-11-30, 10,236 labelled days
  (7,670 calm, 2,566 turbulent in 243 runs). Yahoo chart API, cached locally, never
  committed. k-means regimes from the S&P 500's past 21 days; 10 seeds agree to
  ARI >= 0.99.
- Detection rates are measured by drawing m rows from each real cluster 200 times
  (`contrasting.resample.rejection_rates`); drawing both samples from one cluster
  gives the false-rejection rate. `simulate.pair_clusters` and the synthetic
  `simulate.rejection_rates` were removed; `copula_pair` and `clayton_matching`
  stay, used by the package tests.
- Real-data findings that replaced synthetic ones: the synthetic "swapped" one-sided
  failure did not appear on real data; Part 15's one-sidedness is now shown by the
  stock directions (turbulent | calm p = 1.0, calm | turbulent p = 0.01). The
  pooled-rank control was dropped; Part 16 instead shows the Gaussian copula fits
  (43% within one Mahalanobis unit vs 39% for a normal; 57% on raw returns).
