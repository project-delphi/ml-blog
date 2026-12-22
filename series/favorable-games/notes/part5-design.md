# Part 5 design, "When Shortfalls Add Up"

Slug `favorable-games-magnitude`. Redesigned on 2026-12-18 for the clarity pass (decision 18).
The first version (2026-12-16) is in git at `af5e1e2a`.

Question: you bet more and more like Kelly. Do you stop falling behind? Answer: only when
what you lose adds up to a finite number.

## The order

1. **Kelly's lead** is S*_n / S_n, the ratio turned upside down. *Sitting out:* a gambler who
   plays like Kelly but misses some tosses. The lead is what Kelly makes of $1 on the missed
   tosses alone. Finitely many misses: it stops. Tosses 1, 2, 4, 8, ... (20 in the first
   million): it still grows without limit.
2. **Shortfall** of a stake: best growth rate minus its own growth rate. 0%: .0201; 10%: .0051;
   15%: .0013; 19%: .00005; 30%: .0054; 50%: .0541. Near the best stake it goes with the square
   of the distance, distance^2 / 1.92 (1.92 = 8pq).
3. **Add them up.** Two planned gamblers: 20% + 40%/sqrt(k) (*slow*; sums .10 .28 .47 .67 .86
   1.24 at 1, 10, 100, 1,000, 10^4, 10^6) and 20% + 40%/k (*fast*; never above .161). Harmonic
   sum against the sum of 1/k^2. Then Theorem 3. The exception: the all-in-once gambler.
4. **What learning costs.**
   - *The splitter* (two candidates): half the money to a gambler for the 60% coin, half to one
     for the 40% coin. Kelly's lead never reaches 2. K candidates: never above K.
   - *The learner* (no list): Laplace's rule (h + 1)/(k + 2). Error of the estimate ~ 1/sqrt(k),
     shortfall ~ its square ~ 1/(2k), sum ~ half of ln n, lead ~ sqrt(n). Median lead 2.2, 6.7,
     20.9, 64.8, 205.5 at n = 10 ... 100,000.
   - The program is a third "strategy out of strategies": `split(strategies)`. Splitting over
     the 101 coins 0%, 1%, ..., 100% gives Laplace's stake to three decimals.
5. **Why the sum decides**, two more strategies built out of strategies:
   - *Halfway strategy* (infinite sum): take square roots of the rival's two ratio factors and
     divide by their mean C. The result has mean 1, so it is a real stake (30% -> 25.07%).
     Rival's ratio = (halfway ratio)^2 x product of C^2. The first part settles (Part 4). The
     second is a sure leak: .99733 per toss at 30%. Leak >= .33 x min(shortfall, 1) on the 60%
     coin. Idea: Kakutani 1948; Williams 1991, section 14.12.
   - *Cautious version* (finite sum): play like the rival while the shortfalls, the next one
     included, total at most a cap. Mean log lead <= cap, its negative part has mean <= 1, so by
     Markov the chance of a log lead >= y is at most (cap + 1)/y. Caps 1, 2, 3, ... cover all.

Letters already taken: a, b (levels), m (climbs), r, x, c (friend's cut). New here: D_k for the
shortfall of toss k, g for the learner's guess. A stake below 0 is a bet on tails (program only).

Lab: the two learners, with the *added-up* shortfalls in the lower panel.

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
