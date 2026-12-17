# CRAN packages the conda environment does not carry for osx-arm64. Run once after
# creating it, with the environment's bin/ first on PATH (see environment.yml), so
# R CMD INSTALL uses the environment's compilers.
options(repos = c(CRAN = "https://cloud.r-project.org"), Ncpus = 4)

install.packages("rugarch", dependencies = c("Depends", "Imports", "LinkingTo"))

for (p in c("jsonlite", "arrow", "lightgbm", "testthat", "rugarch")) {
  v <- tryCatch(as.character(packageVersion(p)), error = function(e) "MISSING")
  cat(sprintf("%-10s %s\n", p, v))
}
