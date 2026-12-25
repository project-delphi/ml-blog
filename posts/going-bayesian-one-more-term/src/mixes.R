# The R side: brms with and without the offset per mix, and lme4's version of it.
#
#   Rscript src/mixes.R <folder> [lmer | pooled | mix | none]
#
# mixes.py writes train.csv, new.csv and lam.csv into the folder, standardised. The
# predictions go back as raw doubles and the rest as r.json. STAN_CACHE names a folder
# for compiled models. The second argument picks one model, for timing. The post prints
# the lines between `# [name]` and `# [end]`, less those after `# [quiet]`.

suppressMessages({
  library(brms)
  library(lme4)
})
options(
  brms.backend = "cmdstanr",
  mc.cores = 1,
  cmdstanr_write_stan_file_dir = Sys.getenv("STAN_CACHE", tempdir())
)

args <- commandArgs(trailingOnly = TRUE)
work <- args[1]
wanted <- if (length(args) > 1) args[2] else c("lmer", "pooled", "mix")
d <- read.csv(file.path(work, "train.csv"))
d_new <- read.csv(file.path(work, "new.csv"))
lam <- read.csv(file.path(work, "lam.csv"))$lam
d$mix <- factor(d$mix)
d_new$mix <- factor(d_new$mix)
out <- list()

save_doubles <- function(x, name) {
  writeBin(as.vector(x), file.path(work, paste0(name, ".bin")), endian = "little")
}

save_forecast <- function(fit, name) {
  new <- list(fit, d_new, allow_new_levels = TRUE, sample_new_levels = "gaussian")
  set.seed(2026)
  save_doubles(colMeans(do.call(posterior_epred, new)), paste0("brms_", name, "_mean"))
  save_doubles(do.call(posterior_predict, new), paste0("brms_", name, "_draws"))
  divergent <- subset(nuts_params(fit), Parameter == "divergent__")$Value
  list(rhat = max(rhat(fit), na.rm = TRUE), divergent = sum(divergent))
}

if ("lmer" %in% wanted) {
  # [lmer]
  fit <- lmer(y ~ . - mix + (1 | mix), data = d)
  # [end]
  save_doubles(predict(fit, d_new, allow.new.levels = TRUE), "lmer_mean")
  tau <- attr(VarCorr(fit)$mix, "stddev")[[1]]
  out$lmer <- list(tau = tau, sigma = sigma(fit), lam_mix = (sigma(fit) / tau)^2)
}

if ("pooled" %in% wanted) {
  fit <- brm(
    y ~ . - mix,
    data = d, seed = 2026, refresh = 0, silent = 2,
    prior = prior(normal(0, sigma / sqrt(lambda)), class = "b"),
    stanvars = stanvar(lam, name = "lambda")
  )
  out$pooled <- save_forecast(fit, "pooled")
}

if ("mix" %in% wanted) {
  # [brms]
  fit <- brm(
    y ~ . - mix + (1 | mix),
    data = d,
    # [quiet]
    seed = 2026, refresh = 0, silent = 2,
    # [brms]
    prior = prior(normal(0, sigma / sqrt(lambda)), class = "b"),
    stanvars = stanvar(lam, name = "lambda")
  )
  # [end]
  s <- as.data.frame(fit, variable = c("sd_mix__Intercept", "sigma"))
  tau <- s[[1]]
  out$mix <- c(
    save_forecast(fit, "mix"),
    list(tau = mean(tau), sigma = mean(s$sigma), lam_mix = median((s$sigma / tau)^2))
  )
}

jsonlite::write_json(out, file.path(work, "r.json"), auto_unbox = TRUE, digits = NA)
