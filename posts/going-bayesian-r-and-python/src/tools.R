# The R tools behind src/tools.py's comparison: Rscript tools.R <tool> <stage> <folder>

args <- commandArgs(trailingOnly = TRUE)
tool <- args[1]
stage <- args[2]
work <- args[3]
meta <- jsonlite::fromJSON(file.path(work, "meta.json"))
doubles <- function(name, size) readBin(file.path(work, name), "double", size)
X <- matrix(doubles("X.bin", meta$n * meta$p), meta$n)
colnames(X) <- paste0("x", seq_len(meta$p))
y <- doubles("y.bin", meta$n)
fold <- doubles("folds.bin", meta$n) + 1
d <- data.frame(y = y, X)
lam <- meta$lam$L1

stop_unless <- function(wanted) if (stage == wanted) quit(status = 0)

# chains x draws x coefficients, as raw doubles for run_tools.py
save_draws <- function(fit) {
  b <- posterior::as_draws_array(as.array(fit))
  keep <- grep("^(b_)?x[0-9]+$", posterior::variables(b))
  b <- aperm(unclass(b)[, , keep, drop = FALSE], c(2, 1, 3))
  writeBin(as.vector(b), file.path(work, paste0(tool, ".bin")))
}

if (tool == "glmnet") {
  library(glmnet)
  stop_unless("load")
  stop_unless("compile")
  fit <- cv.glmnet(
    X, y,
    family = "binomial", foldid = fold, standardize = FALSE,
    lambda = sort(meta$grid$L1, decreasing = TRUE) / meta$n
  )
}

if (tool == "brms") {
  suppressMessages(library(brms))
  options(brms.backend = "cmdstanr", cmdstanr_write_stan_file_dir = tempdir())
  stop_unless("load")
  code <- function(chains, ...) {
    brm(
      y ~ .,
      data = d, family = bernoulli(), chains = chains,
      prior = prior(double_exponential(0, 1 / lambda), class = "b"),
      stanvars = stanvar(lam, name = "lambda"),
      refresh = 0, silent = 2, seed = 1, ...
    )
  }
  empty <- code(chains = 0)
  stop_unless("compile")
  save_draws(update(empty, chains = 4, recompile = FALSE, refresh = 0, silent = 2, seed = 1))
}

if (tool == "rstanarm") {
  suppressMessages(library(rstanarm))
  stop_unless("load")
  stop_unless("compile") # its programs were compiled when the package was built
  # [rstanarm]
  fit <- stan_glm(
    y ~ .,
    data = d, family = binomial(),
    prior = laplace(0, 1 / lam)
  )
  # [end]
  save_draws(fit)
}
