# The R side: brms on the counts of films and of flights.
#
#   Rscript src/pool.R <folder> <films | flights>
#
# run_stan.py writes films.csv and flights.csv into the folder, one row per distinct pair of
# counts with its number of copies, and reads the result back from <name>-brms.csv. The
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
  fit <- brm(
    liked | trials(ratings) + weights(copies) ~ 1,
    # [quiet]
    seed = 2026, refresh = 0, silent = 2,
    # [films]
    family = beta_binomial(), data = films
  )
  # [end]
}

if (wanted == "flights") {
  flights <- read.csv(file.path(work, "flights.csv"))
  flights$hour <- factor(flights$hour)
  # [flights]
  fit <- brm(
    late | trials(trips) + weights(copies) ~ hour,
    # [quiet]
    seed = 2026, refresh = 0, silent = 2,
    # [flights]
    family = beta_binomial(), data = flights
  )
  # [end]
}

if (wanted != "none") {
  draws <- as.matrix(fit)
  b <- draws[, grepl("^b_", colnames(draws)), drop = FALSE]
  at <- cbind(b[, 1], b[, 1] + b[, -1, drop = FALSE]) # the log-odds of each hour
  out <- data.frame(
    what = c("k", paste0("rate", seq_len(ncol(at)))),
    mean = c(mean(draws[, "phi"]), colMeans(plogis(at))),
    sd = c(sd(draws[, "phi"]), apply(plogis(at), 2, sd)),
    rhat = max(rhat(fit), na.rm = TRUE),
    divergent = sum(subset(nuts_params(fit), Parameter == "divergent__")$Value)
  )
  write.csv(out, file.path(work, paste0(wanted, "-brms.csv")), row.names = FALSE)
}
