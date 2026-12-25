# The R side: glmnet tunes the penalty, brms samples the matching posterior.
#
#   Rscript src/r_tools.R <split folder> [<split folder> ...]
#
# A split folder is written by shared.py: matrices as raw doubles, the rest in
# meta.json. Predictions for the held-out rows go back the same way. STAN_CACHE names a
# folder for compiled models, so that brms compiles each program once.

suppressMessages({
  library(brms)
  library(glmnet)
  library(jsonlite)
})
options(
  brms.backend = "cmdstanr",
  cmdstanr_write_stan_file_dir = Sys.getenv("STAN_CACHE", tempdir())
)

doubles <- function(folder, name, size) {
  readBin(file.path(folder, paste0(name, ".bin")), "double", size, endian = "little")
}

save_doubles <- function(x, folder, name) {
  writeBin(as.vector(x), file.path(folder, paste0(name, ".bin")), endian = "little")
}

# The penalty as a prior. A class has no noise level, so there sigma is 1.
prior_for <- function(family, binary) {
  switch(paste(family, binary),
    "L1 FALSE" = prior(double_exponential(0, square(sigma) / lambda), class = "b"),
    "L2 FALSE" = prior(normal(0, sigma / sqrt(lambda)), class = "b"),
    "L1 TRUE" = prior(double_exponential(0, 1 / lambda), class = "b"),
    "L2 TRUE" = prior(normal(0, 1 / sqrt(lambda)), class = "b")
  )
}

bayes <- function(d, d_new, folder, name, binary, ...) {
  fit <- brm(
    y ~ ., data = d, family = if (binary) bernoulli() else gaussian(), ...,
    cores = 1, seed = 2026, refresh = 0, silent = 2
  )
  save_doubles(colMeans(posterior_epred(fit, d_new)), folder, paste0(name, "_mean"))
  if (!binary) save_doubles(posterior_predict(fit, d_new), folder, paste0(name, "_draws"))
  list(
    rhat = max(rhat(fit), na.rm = TRUE),
    divergent = sum(subset(nuts_params(fit), Parameter == "divergent__")$Value)
  )
}

one_split <- function(folder) {
  meta <- fromJSON(file.path(folder, "meta.json"))
  X <- matrix(doubles(folder, "X", meta$n * meta$p), meta$n)
  X_new <- matrix(doubles(folder, "X_new", meta$m * meta$p), meta$m)
  y <- doubles(folder, "y", meta$n)
  folds <- doubles(folder, "folds", meta$n) + 1
  family <- if (meta$binary) "binomial" else "gaussian"
  colnames(X) <- colnames(X_new) <- paste0("x", seq_len(meta$p))
  d <- data.frame(y = y, X)
  d_new <- data.frame(X_new)

  out <- list()
  for (penalty in c("L1", "L2")) {
    cv <- cv.glmnet(
      X, y, family = family, alpha = as.numeric(penalty == "L1"), foldid = folds,
      lambda = sort(meta$grid[[penalty]], decreasing = TRUE) / meta$n,
      standardize = FALSE, thresh = 1e-12, maxit = 1e6
    )
    for (rule in c("lambda.min", "lambda.1se")) {
      p <- predict(cv, X_new, s = rule, type = "response")
      save_doubles(p, folder, paste("glmnet", penalty, rule, sep = "_"))
    }
    out[[paste0("glmnet_", penalty)]] <- list(
      min = cv$lambda.min * meta$n, se1 = cv$lambda.1se * meta$n
    )
    out[[paste0("brms_", penalty)]] <- bayes(
      d, d_new, folder, paste0("brms_", penalty), meta$binary,
      prior = prior_for(penalty, meta$binary),
      stanvars = stanvar(meta$lam[[penalty]], name = "lambda")
    )
  }
  out$brms_flat <- bayes(d, d_new, folder, "brms_flat", meta$binary)
  write_json(out, file.path(folder, "r.json"), auto_unbox = TRUE, digits = NA)
}

for (folder in commandArgs(trailingOnly = TRUE)) {
  start <- proc.time()[["elapsed"]]
  one_split(folder)
  cat(sprintf("R %s: %.0f s\n", basename(folder), proc.time()[["elapsed"]] - start))
}
