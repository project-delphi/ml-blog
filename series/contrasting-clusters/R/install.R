# Packages the conda environment does not carry. Run once after creating it
# (see environment.yml). Pinned to the commit tested on 2026-12-06.
options(repos = c(CRAN = "https://cloud.r-project.org"))
remotes::install_github("lucylgao/clusterpval", upgrade = "never")  # 1.0.1

# Pending author approval (see series-progress.md): KmeansInference (Chen and
# Witten 2023) is no longer on CRAN for R 4.5, and ClusterDE (Song et al. 2025)
# is GitHub-only. Neither is installed yet.
for (p in c("jsonlite", "clusterpval", "vegan", "energy")) {
  cat(sprintf("%-12s %s\n", p, as.character(packageVersion(p))))
}
