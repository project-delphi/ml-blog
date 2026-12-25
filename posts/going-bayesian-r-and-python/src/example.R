# The post's worked example, R side. Called by example.py with the folder that holds the
# data. The post prints the lines between `# [name]` and `# [end]`, less those after
# `# [quiet]`.

work <- commandArgs(trailingOnly = TRUE)[1]
d <- read.csv(file.path(work, "data.csv"))
fold <- d$fold
d$fold <- NULL
X <- as.matrix(d[names(d) != "y"])
y <- d$y
n <- nrow(X)
grid <- read.csv(file.path(work, "grid.csv"))$grid
options(brms.backend = "cmdstanr", mc.cores = 4)

# [glmnet]
library(glmnet)

fit <- cv.glmnet(X, y, lambda = grid / n, foldid = fold)
lam <- n * fit$lambda.min # lambda counts per row
beta <- coef(fit, s = "lambda.min") # the default is "lambda.1se"
# [end]
lasso <- as.vector(beta)[-1]
tuned <- list(min = fit$lambda.min, se1 = fit$lambda.1se) # per row, as glmnet counts

suppressMessages({
  # [brms]
  library(brms)

  fit <- brm(
    y ~ .,
    data = d,
    # [quiet]
    seed = 1, refresh = 0,
    # [brms]
    prior = prior(double_exponential(0, square(sigma) / lambda), class = "b"),
    stanvars = stanvar(lam, name = "lambda")
  )
  # [end]
})

# what brms wrote, for PyStan to run
writeLines(stancode(fit), file.path(work, "brms.stan"))
cmdstanr::write_stan_json(standata(fit), file.path(work, "brms.json"))

b <- fixef(fit, probs = c(0.05, 0.95))[-1, ]
write.csv(
  rbind(
    data.frame(name = colnames(X), tool = "glmnet", value = lasso, lo = NA, hi = NA),
    data.frame(name = colnames(X), tool = "brms", value = b[, 1], lo = b[, 3], hi = b[, 4])
  ),
  file.path(work, "r.csv"),
  row.names = FALSE
)
jsonlite::write_json(tuned, file.path(work, "r.json"), auto_unbox = TRUE, digits = NA)
