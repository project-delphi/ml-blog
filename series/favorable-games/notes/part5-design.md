# Part 5 design (drafted 2026-12-16, before writing)

Slug `favorable-games-magnitude`. Working title "Every Shortfall Adds Up" (the plan's
"Crushing Every Rival Strategy Forever" overclaims: rivals with summable shortfalls are not
crushed, and some end ahead of Kelly). Update `parts.yml` Part 5 description: its current text
("no strategy beats Kelly by more than a bounded factor") is Theorem 2, done in Parts 3-4.

## Notation for the post (progress.md decision 9, 2026-12-17)

The Breiman quotes below keep his letters. The post translates them:

- Breiman's W (Kelly's growth rate) is μ^*; his W_k = log V_k is kept, as the series' log factor
  (decision 9's 2026-12-17 amendment), so E(W_k | R_{k-1}) is 𝔼(W_k | R_{k-1}). The per-play
  shortfall in (4.1) is μ^* − 𝔼(W_k | R_{k−1}). His λ̄ is bold λ.
- His amended strategy Λ_M gets a superscript, Λ^{(M)}, with fortune S^{(M)}_n and factors
  V^{(M)}_k, since a superscript names a strategy and a subscript counts plays.
- Part 4 already uses M_n (a generic martingale), N (a time bound) and U_n (the upcrossing
  count). Keep Breiman's M for the threshold, but his martingale (4.7) is also U_n: give it a
  letter no earlier part uses, and say once that Breiman calls it U_n.
- The plug-in learner's estimate is \hat p_n (after n tosses), as in Part 4; probabilities
  are ℙ, expectations 𝔼. Odds count the stake (o, o_j).

## Breiman section 4 (pp. 72-74), read from the page images

- Theorem 3: for a nonterminating strategy, a.s.
  sum_k [W - E(W_k | R_{k-1})] = infinity  <=>  lim S*_n / S_n = infinity.   (4.1)
  W = Kelly's growth rate; W_k = log of the strategy's multiplier on play k; the bracket is
  the per-play shortfall ("gap"), >= 0. Nonterminating: no outcome can zero the fortune.
- Proof, case A = {gap >= M i.o.}: p = min p_i; gap >= M => P(W*_n - W_n >= M | R_{n-1}) >= p;
  conditional Borel-Cantelli (Doob p. 324) => W*_n - W_n >= M i.o. => log(S*/S) cannot
  converge => (Theorem 2: S_n/S*_n converges finite) it goes to +infinity. Both sides hold on A.
- Case not-A: amended strategy Lambda_M (use Lambda when its gap < M, else Lambda*).
  U_n = log(S*_n / S^(M)_n) - sum [W - E(W^(M)_k | R_{k-1})] is a martingale (4.7)-(4.8) with
  bounded increments (4.9)-(4.10); Doob pp. 319-320 (bounded-increment dichotomy) => (4.11):
  lim S*_n/S^(M)_n < inf <=> sum of gaps of Lambda_M < inf. On not-A, Lambda_M = Lambda from
  some N on, so (4.1) transfers.
- Corollary 1 (approximate E = {lim S_n/S*_n = 0} by E_N in sigma(R_N); switch to Kelly on E_N).
- **Slip in (4.9):** Breiman bounds sup(W*_n - W^(M)_n) <= M/p, which needs W* >= W^(M) on
  every outcome. False: coin p = 0.6, rival stake 0.5 (lambda = (0.75, 0.25)): gap
  KL(0.6||0.75) = 0.05411 < M = 0.06, but on tails W* - W = log(0.8/0.5) = 0.4700 > M/p = 0.15.
  Correct: d_k <= (M + beta - alpha)/p (since d_i >= alpha - beta on every outcome); the
  proof only needs some finite bound, so it stands. Add to pdf-fidelity.md with a pytest.

## Shape (three concepts)

1. Shortfall per play = KL(truth || beliefs behind the bet) (Part 1's "how far you are"
   formula, coin: stake f = beliefs (1+f)/2). Log lead = sum of actual log differences;
   they scatter around the shortfalls. Theorem 3 statement. Fixed rival f = 0.3 (Part 4's):
   shortfall KL(0.6||0.65) = 0.005387/toss, lead ~ e^{0.0054 n}.
2. Learners who bet their beliefs: fortune = 2^n x (chance their beliefs gave the whole
   sequence) (chain rule), Kelly = 2^n x true chance, so lead = likelihood ratio.
   - Two-coin learner (knows 60:40, not which way; Bayes 50:50): learner's chance
     >= half the true chance, so lead = 2/(1 + (2/3)^(h-t)) <= 2 always, -> 2 a.s.;
     average summed shortfall -> ln 2 (one bit). K coins incl. the truth: lead <= K.
   - Plug-in learner (Laplace, now backing tails when tails looks likelier: splits p-hat /
     1 - p-hat): chance of a sequence = h! t!/(n+1)! (order-free telescoping), so
     lead = (n+1) x P(Bin(n,p) = h) <= (n+1) max_h b(h) ~ sqrt(n/(2 pi p q)) -> infinity;
     average log lead = log(n+1) - H(Bin(n,p)) ~ (1/2) ln(n/(2 pi e p q)); shortfall at toss
     k ~ 1/(2k), harmonic. a.s. divergence needs the LIL (Part 1 cites it) - footnote.
   - Smallest instance: HT: learner 2/3, Kelly 0.96, lead 1.44 = 3 x 2 x 0.24.
3. Proof: bounded-step dichotomy (stop at first drop below -K, Part 4's settling theorem,
   list K = 1, 2, ...; apply to -U), conditional Borel-Cantelli from it
   (Y_n = sum (1{B_k} - P_k), steps in [-1, 1]), then Breiman's two cases with Lambda_M.
   Collapsed callouts: the (4.9) slip; Corollary 1 (approximation lemma cited: Billingsley).

Widget: both learners on the same tosses, log-log axes to 10^5 tosses, thin paths, bold
exact average log lead (functions of the head count only, so exact via the binomial);
lower panel exact average shortfall per toss (1/(2k) line vs exponential plunge).
Opening on-ramp: "you don't know p; you learn it; do you catch up? No - ~20x behind at
2,000, ~150x at 100,000; the two-coin learner ends exactly 2x behind." All numbers to be
recomputed by a checker before quoting (median vs exp(mean log) differ: 29 vs 22 at 2,000).
Close: one-word closer line; hook Part 6 (time to a goal).
