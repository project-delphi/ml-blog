# The R side: brms on the counts of films and of flights.
#
#   Rscript src/pool.R <folder> <films | flights>
#
# run_stan.py writes films.csv and flights.csv into the folder, one row per distinct pair of
# counts with its number of copies, and reads every draw back from <name>-brms.csv. The
# post prints the lines between `# [name]` and `# [end]`, less those after `# [quiet]`.

suppressMessages(library(brms))
options(
  brms.backend = "cmdstanr",
  mc.cores = 4,
  cmdstanr_write_stan_file_dir = Sys.getenv("STAN_CACHE", tempdir())
)

args <- commandArgs(trailingOnly = TRUE)
work <- args[1]
wanted <- args[2]

if (wanted == "films") {
  films <- read.csv(file.path(work, "films.csv"))
  # [films]
  # ~ 1 gives all films one average; for flights, ~ hour gives every hour its own
  fit <- brm(
    liked | trials(ratings) + weights(copies) ~ 1,
    # [quiet]
    seed = 2026, refresh = 0, silent = 2,
    # [films]
    family = beta_binomial(), data = films
  )
  draws <- as_draws_df(fit)
  rate <- mean(plogis(draws$b_Intercept))
  k <- mean(draws$phi)
  # not fitted(fit), which gives every film the same rate
  films$forecast <- (films$liked + k * rate) / (films$ratings + k)
  # [end]
}

if (wanted == "flights") {
  flights <- read.csv(file.path(work, "flights.csv"))
  flights$hour <- factor(flights$hour)
  fit <- brm(
    late | trials(trips) + weights(copies) ~ hour,
    seed = 2026, refresh = 0, silent = 2,
    family = beta_binomial(), data = flights
  )
}

if (wanted != "none") {
  draws <- as.matrix(fit)
  b <- draws[, grepl("^b_", colnames(draws)), drop = FALSE]
  at <- cbind(b[, 1], b[, 1] + b[, -1, drop = FALSE]) # the log-odds of each hour
  out <- data.frame(
    k = draws[, "phi"],
    rate = plogis(at),
    rhat = max(rhat(fit), na.rm = TRUE),
    divergent = sum(subset(nuts_params(fit), Parameter == "divergent__")$Value)
  )
  write.csv(out, file.path(work, paste0(wanted, "-brms.csv")), row.names = FALSE)
}
