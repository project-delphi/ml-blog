# Contrasting Clusters: series progress log

Read this first in any new session. Branch: `series/contrasting-clusters` (local only,
no upstream, never pushed). The brief is the 12-part plan pasted on 2026-12-06; its
phases stop at 🛑 checkpoints for approval.

## Status

| Phase | State |
|---|---|
| 0. Recon | done 2026-12-06, awaiting approval |
| 1. Infrastructure | not started |
| 2. Pilot posts (Parts 1–2) | not started |
| 3. Parts 3–12 (pauses after 6 and 9) | not started |

## Recon findings (Phase 0)

### Blog setup

- Quarto website, pinned Quarto 1.6.40 (`make quarto`; never the system 1.10). Output
  `docs/`, served from `main`. `freeze: auto` for every post (`posts/_metadata.yml`).
  `draft-mode: unlinked`: drafts render in full but stay out of listing, search, feed.
- Posts are flat folders `posts/<slug>/index.qmd`. The home listing globs
  `/posts/*/index.qmd`; `check_posts.py` iterates `posts/*/`; `_metadata.yml` loads
  `../../widget-kit/kit.js`. A nested `posts/contrasting-clusters/01-x/` breaks all three,
  and `posts/contrasting-clusters/index.qmd` would itself be listed as a post.
- Language: Python (82 Python posts, 2 R). Engine jupyter, one named kernel per venv.
- Series convention (Stein, When UMAP Lies, Deep Clustering, Two Cultures): flat slugs
  sharing a prefix, titles "Series, Part N: Subtitle", one venv `.venv-<series>` and
  kernel `<series>-blog`, shared package in Part 1's `src/`, data in Part 1's `data/`
  (with a `.gitignore` carve-out), caches in Part 1's `cache/`, an ENVIRONMENTS.md
  section, the kernel added to `make kernels-stub`. Part 1 lists the parts; later
  parts link by hand-maintained `../slug/` directory links.
- No post uses `bibliography:`, `_variables.yml`, or `{{< var >}}`. One post
  (`aav-immune-response`) uses `{{< include >}}` partials. References are hand-written
  bullet lists under `## References`.
- Categories are a closed list in `scripts/categories.txt`, Title Case
  ("Clustering", "Statistics"). A new one is added in the commit that first uses it.

### Existing post (assumed; brief left `<PATH_TO_EXISTING_POST>` blank)

`posts/cluster-interpretation/` — "Beyond the Scatter Plot: Rigorous Interpretation of
High-Dimensional Clusters", 2026-11-26, ~5,300 words, freeze-backed, kernel
`cluster-interpretation-blog`, OJS widget (`model.js`). The older
`features-importance-after-clustering` (2025, 405 words) is a legacy post that cannot
be edited at all.

Covers: double dipping on a 1,000-feature synthetic null; a Train → Dev → Test
protocol with an L1 surrogate, fidelity and prediction strength; ten-seed table; why
the split still inflates (labels are a function of Dev features); selective inference
and data fission/thinning; an in-browser widget of three tests; a methods-by-p table;
mRMR; CEM counterfactuals for k-means.

Mapping onto the 12 parts:

| Part | From the existing post |
|---|---|
| 1 | Opening scatter-plot hook only |
| 2 | Most of it: null simulation, p-value histograms, "what the split cannot license", fission/thinning. Strongest reuse |
| 3 | One table row (ANOVA/K-W + effect sizes) |
| 6 | L1 surrogate + one-SE rule; threshold-tree row (Dasgupta/Moshkovitz) |
| 7 | mRMR (redundancy among correlated features) |
| 12 | Methods-by-p table and Constraints list as seeds |
| 4, 5, 8–11 | Nothing |

Too heavy: five or six ideas in one post (STYLE allows two or three); a 40-line CEM
dual solver inline; ten-seed tables; the widget's four-step instructions.
Missing: effect sizes and FDR, multivariate two-sample tests, K > 2, SHAP/stability,
p ≫ n, sparse counts, everything on shape, dependence and multivariate shape, and any
real dataset. CEM and prediction strength have no home in the 12 parts.

Recommendation (not acted on): (a) + (b). Keep it as the linked long read, cited from
Parts 2 and 12; once the series is live, add a one-line pointer to the series at its
top via `make freeze-realign` (prose-only, no venv needed).

### Voice (sampled: what-is-representation-learning, supervised-learning-as-clustering,
deep-clustering-dec, cluster-interpretation)

- Sentences short to medium; one idea each. Plain words. "We" is house voice; "you" in
  on-ramps; no "I".
- Opening: purpose sentence, then an on-ramp from something the reader already does
  (spreadsheet column, estate agent, clustering your own table), then why it is strange.
- Two registers. Recent short technical posts: Register B, numbered topic headings
  (Definition, Toy dataset, Results, Constraints). Teaching series (Deep Clustering,
  AlphaTensor): Register A, claim headings, unnumbered, `## Caveat: …` sections.
- Math: one display equation, symbols defined in bold-term bullets right after.
- Callouts: rare (1 of 4 sampled posts). Caveats live in `## Constraints` or
  `## Caveat:` sections.
- Numbers: inline `{python}` expressions, multi-seed ranges, `assert`s guarding claims
  the prose states in words.
- Ending: a closing paragraph (A) or Constraints list (B), then the one-word closer
  line, then `## References` as linked bullets.

## Proposed decisions (pending approval at the Phase 0 checkpoint)

1. **Layout: flat slugs**, `posts/contrasting-clusters-<topic>/`, not nested folders.
2. **Shared assets in one neutral folder**, `series/contrasting-clusters/`: the Python
   package, `references.bib`, include partials, `series.yml` (the single source of part
   order, titles and paths), the landing page, and the cached data. Easiest to lift into
   a microsite or book.
3. **Navigation**: `series.yml` feeds both the landing page's Quarto listing (YAML
   `contents`, which also lists draft parts) and a small project shortcode in
   `_extensions/` that prints "Part N of 12" and previous/next from each post's
   `series-part:` field. Posts load it through `metadata-files:`. No `_quarto.yml` edit.
4. **Python**, one venv `.venv-contrasting-clusters`, kernel `contrasting-clusters-blog`,
   the package installed into it so posts write `import contrasting` with no path.
5. **Datasets**: Palmer penguins (4 numeric features, species/sex/island; Simpson's
   paradox in bill length vs depth for Part 10), PBMC 3k, 20 Newsgroups. Part 6 needs
   tens to hundreds of features, which penguins cannot give: use PBMC on its top 100–200
   variable genes there, or simulation.

## Open questions for the author

1. Is `posts/cluster-interpretation/` the existing post?
2. Audience (brief left `<EDIT ME>`).
3. Register: the brief's template (hook, core idea, worked example, caveat callout,
   takeaway bullets) vs STYLE.md. Recommendation: Register A as in Deep Clustering, with
   the template inside it, the one-word closer kept between takeaways and References.
4. Category name: `Contrasting Clusters` (house Title Case) rather than
   `contrasting-clusters`; it goes into `scripts/categories.txt`.
5. OK to add `_extensions/series-nav/` and a top-level `series/` folder (project-level,
   though not `_quarto.yml`)?
6. Selective inference (Gao et al.; Chen & Witten) and ClusterDE ship as R packages.
   Proposal: demonstrate count splitting and data fission in Python, cite the selective
   tests without running them. Porting them is a separate job.

## Reference watchlist (verify in Phase 1)

- Gao, Bien & Witten: published JASA 2024 (119:545), not 2022 as the seed list says.
- Dasgupta et al. 2020: ICML proceedings and arXiv list the authors in different orders.
- Neufeld et al. arXiv:2207.00554, Song et al. (ClusterDE), Irpino & Verde: published
  versions to locate.

## Phase 1 notes to carry

- LightGBM fails to import on this Mac (no libomp): use sklearn
  `HistGradientBoostingClassifier`; confirm SHAP's `TreeExplainer` accepts it.
- Library checks: `scipy.stats.anderson_ksamp`, `fligner`, `wasserstein_distance`;
  `diptest`; `dcor` (multivariate energy distance, distance correlation; scipy's
  `energy_distance` is 1-D only); scikit-bio `permanova`/`permdisp`; sklearn
  `NearestCentroid(shrink_threshold=…)`, `LedoitWolf`; `gglasso` for the joint
  graphical lasso. GAMLSS and scDD are R-only: cite, do not run.
- Word counter test target: `posts/cluster-interpretation/index.qmd`.

## Next

Await approval of the proposed decisions and answers to the open questions, then
Phase 1.
