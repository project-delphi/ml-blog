# Breiman's program (2.4) in R: the same maths as python/favgames/kelly.py.
#
# Outcomes i = 1..s have probabilities p[i]. A bet on the set A_j at odds o_j returns
# o_j per unit staked when the outcome is in A_j. A strategy splits the whole fortune,
# lambda_j >= 0 summing to 1, so one play multiplies the fortune by (M %*% lambda)[i], and
# mu(lambda) = sum_i p[i] log (M %*% lambda)[i] is the growth rate, the mean log factor per play.

payout_matrix <- function(sets, odds, n_outcomes) {
  M <- matrix(0, n_outcomes, length(sets))
  for (j in seq_along(sets)) M[sets[[j]], j] <- odds[j]
  M
}

growth <- function(lambda, p, M) {
  w <- as.vector(M %*% lambda)
  if (any(w[p > 0] <= 0)) return(-Inf)
  sum(p[p > 0] * log(w[p > 0]))
}

# Cover's multiplicative update: scale each stake by dmu/dlambda_j, the payoff it brings
# per unit. It stays on the simplex, never lowers mu, and needs no step size.
solve_kelly <- function(p, M, iters = 50000, tol = 1e-15) {
  lambda <- rep(1 / ncol(M), ncol(M))
  for (i in seq_len(iters)) {
    g <- as.vector(t(M) %*% (p / as.vector(M %*% lambda)))
    new <- lambda * g / sum(lambda * g)
    done <- max(abs(new - lambda)) < tol
    lambda <- new
    if (done) break
  }
  list(lambda = lambda, growth = growth(lambda, p, M))
}

# The even-money coin: stake the fraction lam on heads.
coin_growth <- function(lam, p) p * log1p(lam) + (1 - p) * log1p(-lam)
coin_kelly <- function(p) 2 * p - 1
coin_growth_star <- function(p) log(2) + p * log(p) + (1 - p) * log(1 - p)

# The fraction above Kelly at which growth falls to zero, solved on u = log(1 - lam).
coin_critical <- function(p) {
  q <- 1 - p
  f <- function(u) p * log(2 - exp(u)) + q * u
  u <- uniroot(f, c(-(p * log(2)) / q - 1, log(2 * q)), tol = 1e-15)$root
  -expm1(u)
}
