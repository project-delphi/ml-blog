# Packages the conda environment does not carry. Run once after creating it, with
# the environment's bin/ first on PATH (see environment.yml). Tested 2026-12-06.
options(repos = c(CRAN = "https://cloud.r-project.org"), Ncpus = 4)

install.packages("rdist") # compiled; a KmeansInference dependency
BiocManager::install(
  c("SummarizedExperiment", "SingleCellExperiment", "CellMixS"),
  ask = FALSE, update = FALSE
)
remotes::install_github("lucylgao/clusterpval", upgrade = "never") # Gao, Bien & Witten
remotes::install_github("yiqunchen/KmeansInference", upgrade = "never") # Chen & Witten
remotes::install_github("yiqunchen/CADET", upgrade = "never") # Chen & Gao
# ClusterDE needs Cairo and textshaping and does not install here yet (ENVIRONMENTS.md);
# no post runs it, so a failure must not stop the version table below.
tryCatch(
  remotes::install_github("SONGDONGYUAN1994/ClusterDE", upgrade = "never", dependencies = TRUE),
  error = function(e) message("ClusterDE not installed: ", conditionMessage(e))
)

for (p in c("jsonlite", "clusterpval", "KmeansInference", "CADET", "ClusterDE", "vegan", "energy")) {
  v <- tryCatch(as.character(packageVersion(p)), error = function(e) "MISSING")
  cat(sprintf("%-16s %s\n", p, v))
}
