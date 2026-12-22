# Breiman (1961): page map and errata

Source: L. Breiman, "Optimal Gambling Systems for Favorable Games", *Proceedings of the
Fourth Berkeley Symposium on Mathematical Statistics and Probability*, Vol. 1,
University of California Press, 1961, pp. 65–78. Checked against the scan in
`../paper/breiman-1961.pdf` (git-ignored; UC Press copyright), with every disputed
line re-rendered at 300 dpi. The posts link to the Project Euclid copy.

## Where each result lives

| Pages | Section | Content |
|---|---|---|
| 65–67 | 1. Introduction | X on I = {1,…,s}, P{X = i} = p_i; betting sets 𝒞 = {A_1,…,A_r}, ∪A_j = I; odds o_j; payout Σ_{j: i∈A_j} β_j o_j; reserve as A_1 = I, o_1 = 1; favorable = some strategy has S_n → ∞ a.s.; Dubins–Savage critical fraction |
| 67–68 | 2. The nature of Λ* | (2.1) Σ_j λ_j^(n+1) = 1; (2.2) V_n; (2.3) log S_n = W_n + … + W_1; (2.4) W(λ̄) = Σ_i p_i log(Σ_{i∈A_j} λ_j o_j); W = max over 𝔉; Prop 1 (uniqueness of outcome multipliers, proof by concavity, (2.5)); Prop 2 (disjoint sets: λ*_j = P{X ∈ A_j}, proof omitted); Prop 3 (favorable ⟺ W > 0; (2.6); SLLN, Section 4, LIL) |
| 68–72 | 3. The asymptotic time minimization problem | (3.1) T(x); Theorem 1 ((3.2) lim[ET(x) − ET*(x)] = (1/W) Σ (W − EW_n); (3.3) ET*(x) − ET(x) ≤ α); nonlattice remark; Prop 4 (overshoot limit, renewal theorem [5], Blackwell's ladder device [6]); (3.5) N(y); (3.6); Prop 5 ((3.7), proof via Λ_J, (3.8)–(3.16)); (3.17); (3.18); Prop 6 ((3.19)–(3.23)); Prop 7 ((3.24)–(3.25)); Prop 8 ((3.26)–(3.31)) |
| 72–74 | 4. Asymptotic magnitude problem (printed "3.") | Theorem 2; Definition (nonterminating); Theorem 3 ((4.1)); proofs (4.2)–(4.6) (Fatou at (4.6)); event A, conditional Borel–Cantelli; Λ_M, (4.7)–(4.11); Corollary 1 |
| 74–78 | 5. Problems with finite goals in coin tossing | (5.1) rescaling; (5.2)–(5.3) φ_n, φ_0; (5.4) recursion; (5.5) φ̂_n; (5.6)–(5.7) optimal strategy; (5.8) staircase; Figure 1 (φ_3); binomial intervals I_k^(n) of length 2^{−n} C(n,k); Figure 2 (z_3); Theorem 4 and proof (5.9)–(5.17); (5.18) T(ξ) and the conjecture |

## Errata

Status: **confirmed** (read off the page image), **confirmed by test** (a pytest in
`python/tests/` reproduces the inconsistency), **refuted** (the printing is right),
**candidate** (not yet tested). Only confirmed items appear in the posts.

| # | Page | Printed | Should read | Status |
|---|---|---|---|---|
| 1 | 72 | Section heading "3. Asymptotic magnitude problem" | "4. …" (its equations are (4.1)–(4.11)) | confirmed |
| 2 | 69 | "Doob's derivation [6] of Wald's identity" | [7] (Doob, *Stochastic Processes*); [6] is Blackwell | confirmed |
| 3 | 73 | "Doob ([6], pp. 323–324)" | [7] | confirmed |
| 4 | 75 | "the Dubins-Savage result [2]" | [1] (Dubins and Savage); [2] is Kelly | confirmed |
| 5 | 71 | (3.21): F_{x+u}(ξ − 2u) − P{ε ≥ u} ≤ D_y(ξ) ≤ D_y(ξ) ≤ … | H_{y+u}(ξ − 2u) − P{ε ≥ u} ≤ D_y(ξ) ≤ H_{y−u}(ξ + 2u) + P{ε ≥ u}, as the proof (3.23) and its use (3.29) show | confirmed |
| 6 | 75 | (5.2) second case "ξ ≥ 1" | — the printing is right (an outside list claimed "ξ ≤ 1") | refuted |
| 7 | 75 | intervals I_1, …, I_{2n} (the last subscript is printed 2n, its n on the baseline, where P_{2^n} two lines down has it raised) with I_k = [k/2^n, (k+1)/2^n], and (5.8) φ_n(ξ) = Σ_{j<k} P_j on I_k | I_k = [(k−1)/2^n, k/2^n) for k = 1, …, 2^n (as printed, φ_n = 0 on [1/2^n, 2/2^n), where Figure 1 shows p^n) | confirmed by test (`test_dp.py::test_erratum_5_8_intervals_are_off_by_one`); the proof of Theorem 4 on p. 77 uses the corrected reading ("if ξ = P{k|1/2} + 2^{−n}, … φ_n(ξ−) = P{k|p}") |
| 8 | 75 | "P_1 = p^n, p_{2^n} = q^n" | P_{2^n} (capital) | confirmed |
| 9 | 76 | Figure 2 caption "Graph of z_{n+1}(ξ) for the case n = 3" | the axis reads z_3(ξ) and the triangles stand on I^(2) (bases 1/4, 1/2, 1/4), so this is the case n = 2 | confirmed by test (`test_dp.py::test_erratum_figure_2_is_the_case_n_equals_2`: the drawn triangles are optimal with 3 plays left and not with 4) |
| 10 | 76 | "preferred positions with m plays remaining being the midpoints of the intervals I_k^(m)"; "if with n plays remaining we are at a midpoint of {I_k^(n)}" | with m plays remaining, the midpoints of I_k^(m−1) (= the endpoints of I_k^(m)), matching z_{n+1} on I^(n) | confirmed by test (`test_dp.py::test_erratum_preferred_positions`) |
| 11 | 73 | (4.6): E[lim (1/ε log 1 + ε/(1 − ε) · V_n/V*_n) \| R_{n−1}] | (1/ε) log(1 + ε/(1 − ε) · V_n/V*_n): (4.5) has the parentheses, and only with them does the expression tend to V_n/V*_n as ε → 0 | confirmed (found while transcribing the edition, 2026-12-16) |
| 12 | 66 | "We show, by an examination of the excess in Wald's formula, that the desired fortune x becomes infinite, that the expected time under Λ* …" | probably "as the desired fortune x becomes infinite" | candidate: the sentence does not parse as printed, but the fix is a guess, so the edition keeps the printed word |
| 13 | 74 | (4.9): sup(W*_n − W_n^(M)) ≤ M/p and U_n − U_{n−1} ≤ M/p, for Λ_M, whose shortfall E(W*_n − W_n^(M) \| R_{n−1}) is below M | sup(W*_n − W_n^(M)) < (M + β − α)/p, with α and β of (4.10). The printed bound would need every gap to be non-negative, and gaps can be negative: on the 60% coin with M = 0.06, a stake of 0.5 falls short by 0.0541 < M, yet a tail leaves it log(0.8/0.5) = 0.470 behind Kelly, past M/p = 0.15 (the largest such gap is 0.499). The proof needs only some bound on U_n's steps, so it stands. A mathematical slip, not a misprint, so the edition keeps the printed text; Part 5 explains it in a collapsed box | confirmed by test (`test_kelly.py::test_erratum_4_9_gap_bound_fails_when_gaps_go_negative`; found while writing Part 5, 2026-12-17) |

## Not an erratum, but worth saying

- (5.18)'s conjecture is false: T. P. Hayes, "How Not to Win a Million Dollars: A
  Counterexample to a Conjecture of L. Breiman", arXiv:1112.0829 (2011). His game pays
  2:1 (p = 2/3); at ξ = 7/18 every threshold strategy has T ≥ 14/3 and a first bet of
  5/36 gives T ≤ 13/3. Breiman stated the conjecture in his coin-tossing section, so
  the even-money coin is checked separately here (Part 6).
- The conjecture also fails at even money, the setting Breiman wrote it for. On the
  golden coin (heads with chance p = φ/2 = 0.809, φ the golden ratio) Kelly's fortune is
  always a power of φ, and a rung takes ρ = 1 + 3/√5 tosses on average. From
  ξ = (5√5 − 7)/8 = 0.5225 of the goal, staking 0.2865 first takes 3.512 tosses on average
  and the best threshold rule takes 3.703. The gap is q = 1 − p exactly. Worked out here
  (`race.golden_first_bet_T`, `race.golden_threshold_T`, tests/test_race.py); the post
  makes no claim that it is new.
- The symbol α means four things: the weight in Proposition 1's proof (p. 67, "α, β
  positive numbers such that α + β = 1"), the constant of (3.3), max_j log o_j in (3.10),
  and min_j log(Σ_{i∈A_j} λ*_j o_j) in (4.10).
- The standardized level's indices swap order: (5.9)–(5.10) write ξ_{t,n}, and
  (5.12)–(5.16) write ξ_{n,t}. The meaning is the same throughout, so the edition keeps
  both as printed.
- Theorem 2's "decreasing semi-martingale" is Doob's 1953 name for what is now called a
  supermartingale.
