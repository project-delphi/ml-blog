source(testthat::test_path("..", "..", "kelly.R"))

test_that("the coin's Kelly fraction is p - q and its growth log 2 - H(p)", {
  for (p in seq(0.51, 0.95, length.out = 12)) {
    s <- solve_kelly(c(p, 1 - p), payout_matrix(list(1, 2), c(2, 2), 2))
    expect_equal(s$lambda[1] - s$lambda[2], coin_kelly(p), tolerance = 1e-9)
    expect_equal(s$growth, coin_growth_star(p), tolerance = 1e-12)
  }
})

test_that("a partition is bet in proportion to its probabilities (Prop. 2)", {
  set.seed(1961)
  for (rep in 1:30) {
    s <- sample(3:8, 1)
    r <- sample(2:s, 1)
    labels <- sample(c(1:r, sample(1:r, s - r, replace = TRUE)))
    sets <- lapply(1:r, function(j) which(labels == j))
    p <- rgamma(s, 1)
    p <- p / sum(p)
    sol <- solve_kelly(p, payout_matrix(sets, runif(r, 1.05, 12), s))
    expect_equal(sol$lambda, sapply(sets, function(A) sum(p[A])), tolerance = 1e-9)
  }
})

test_that("growth is zero at the critical fraction, about twice Kelly for a small edge", {
  for (p in c(0.505, 0.55, 0.6, 0.75, 0.9)) {
    lc <- coin_critical(p)
    expect_gt(lc, coin_kelly(p))
    expect_equal(coin_growth(lc, p), 0, tolerance = 1e-12)
  }
  expect_equal(coin_critical(0.51) / coin_kelly(0.51), 2, tolerance = 0.01)
})
