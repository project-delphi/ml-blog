# Favorable Games: series progress log

> **What remains, in order, is in `next-steps.md`** (written 2026-12-17). This file is the log.


Read this first in any new session. The approved plan lives at
`~/.claude/plans/swift-plotting-clock-of-395c51ed-e6c4-4a9a-a668-e0a873921d1e.md`.
Branch: `post/favorable-games`. Nothing is merged; nothing is committed yet unless
`git log` says otherwise.

## Decisions (Ravi, 2026-12-16)

1. **Register A** for all nine parts (claim headings, narrative spine, warm-ups; shared
   STYLE.md rules kept).
2. **Nine parts**, not the brief's seven: Post 2 split into Fatou (Part 2) and
   martingales (Part 3); Post 4 split into the race / (5.18) conjecture (Part 5) and the
   sawtooth (Part 6). Section 4 (Part 4) comes before Section 3 (Part 5).
3. **Drafts first**: `draft: true`, `parts.yml status: draft`; un-draft in a later PR.
4. **Widgets may carry derived daily series** (log excess returns, forecasts, option
   mid/IV per contract). Raw Yahoo prices and raw option rows stay git-ignored.
5. **Part 7's Market is a time-series model** (Ravi, at checkpoint A: "use some time
   series type model on log of returns, or the volatility of it; could be neural
   network or whatever"). Chosen: AR-GARCH(1,1) with Student-t errors and intraday
   Fourier terms, on log(nswprice + 0.01), fitted walk-forward. It quotes
   P(UP_t) = 1 − F_t(c_t), where c_t = log(m_t + ε) − log(p_{t−1} + ε) and m_t is the
   mean of the previous 48 prices: UP_t ⟺ r_t > c_t exactly (checked: 100%).
   The bettors are LightGBM and CatBoost (raw / isotonic / Platt), with a commission (vig).
   **Amended after Ravi asked about enriching it (same day):** the Market's mean equation
   also takes lagged NSW demand (level, half-hour and daily change), the VIC–NSW price
   spread and interconnector transfer (zeroed while ELEC2 carries them as a constant fill:
   rows < 17,424), weekday dummies and the gap c_t; and returns are scaled by a
   per-half-hour RMS fitted on the past. Spike ladder (27,263 test rows, one run each):
   base 0.3575 → + exogenous 0.3498 → + volatility profile **0.3451**. GJR alone 0.3493,
   skew-t alone 0.3495, all three volatility upgrades together 0.4012 (2 of 18 fits did not
   converge): not used. An MLP on the bettor's own features 0.3528 and a Bayes mixture of
   the Markets 0.3534 (it collapses onto one model): not used, too many concepts for no
   gain. LightGBM bettor 0.297 → edge ≈ 0.048 nats/bet.
   **Bootstrapping (Ravi's suggestion, same day):** week-block bootstrap intervals are now
   standard for every edge Part 7 quotes (upgrade gain 0.0124 [0.0103, 0.0145]; edge vs
   the chosen Market 0.048 [0.040, 0.057]). Averaging the Market over 30 parameter draws
   (Laplace-approximate posterior predictive) does nothing (0.3455) and keeps its tail
   overconfidence (quotes < .1 average 0.025, UP frequency 0.049): misspecification, not
   parameter noise. Averaging LightGBM seeds helps a little (0.2969 → 0.2958): Phase 3
   averages seeds. Predictions saved in the scratchpad `spikes/ladder_preds.npz`.
   **Stacking (Ravi's suggestion, same day): the shape was the problem.**
   - Tweaks within the Student-t family do nothing: skewed-t gains +0.0002 nats/row and
     GJR +0.0004, and both CIs touch 0.
   - Filtered historical simulation (FHS) gains 0.0078 [0.0052, 0.0103]. FHS keeps the
     fit's mean and volatility and replaces the t with the empirical law of the fit's
     past standardized residuals.
   - A linear pool of FHS and CLIM gains 0.0102 [0.0071, 0.0133], giving log-loss
     **0.3349**.
     - CLIM is the per-half-hour law of past raw returns.
     - The weights are refitted each fold on all past out-of-sample rows to maximize the
       mixture's log score. That is Breiman's (2.4) with past rows as outcomes and models
       as bets, solved by `kelly.solve`.
     - Weights come out at about 0.75 FHS and 0.25 CLIM; T and skewed-t get 0.
     - The pool beats FHS alone by 0.0024 [0.0012, 0.0036].
     - A logistic blend ties it (+0.0002 [−0.0016, +0.0023]).
   - Calibration improves: ECE goes from 0.0256 to 0.0096. Quotes under .1 now average
     0.039 against an UP frequency of 0.037.
   - Unlike the Bayes mixture, it does not collapse onto one model. BMA weights by total
     likelihood, which picks one winner; stacking maximizes the mixture's own score.
   - The bettor's edge falls from 0.049 [0.041, 0.058] to 0.039 [0.033, 0.046] nats/bet.
   - **Adopted as Part 7's Market (Ravi, same day).** The Market choosing its blend the
     Kelly way is a callback to Part 1, not a new concept.
   - **Part 8 should reuse the approach:** an FHS-and-stacked law for the P-model, since
     Kelly needs the whole law of the return.
   - Script `spikes/elec_stack.py`; predictions `spikes/stack_preds.npz`.
6. **Clarity is the bar** (Ravi: "super wonderful to read and goes down easy … delicious in
   its clarity. No need for fancy words. Clarity and logic that flows so well."). Plain
   words, one idea at a time, each step earning the next, the smallest worked number after
   every formula, derivations folded away. Prefer the model that explains in one sentence.
7. **Part 1 stays one part** (Ravi, at an early look before checkpoint B). Reviewers' "two
   lectures in one" is answered by smoothing the seam between the coin and the general
   game, not by splitting the series to 10 parts.
8. **Part 1's lab zooms per p** (Ravi, same day). The lower panel's axis fits the range
   where growth is positive for the chosen p, so at p = 0.51 the curve fills the panel.
9. **Every symbol defined, no dropped subscripts** (Ravi, 2026-12-16: "explain all of the
   variables in the first post, define what S, S_n, etc are … can we not drop subscripts,
   like should W_A be W_A(n) … define the compound growth of S_n/S_0 … wonderful
   clarity"). Conventions, stated in Part 1 and binding on every part: on S, V and Ŵ a
   subscript counts plays and a superscript names a bettor or strategy (S^A_n, W^A, S^*_n,
   W^*); a hat marks a number measured from the plays so far (Ŵ_n = (1/n) log(S_n/S_0),
   random); one-play factors always carry their play index (V_n/V^*_n, never V/V^*).
   Part 1 defines S_0, S_n, V_k, the compound growth S_n/S_0, Ŵ_n and W in order, and has
   a collapsed one-table summary of its symbols. Parts 2 and 3 were brought into line
   (V_n, V^*_n in the per-play bound and (4.2); Part 2's proof-local V renamed Z).
   **Amended the same day** (Ravi: "This is bad notation: Ŵ_n ⟶ W = E W_1 with
   probability 1"): the series does not use Breiman's W_k = log V_k. Logs are written out
   as log V_k, so the letter W is only ever a growth rate: a fixed number W = E log V_1,
   or a function W(f), W(λ̄). A definition gets its own display, and a limit is written
   separately with "as n → ∞" ("with probability 1, Ŵ_n → W as n → ∞"); never chain a
   limit arrow and a definition. Part 1 says once, in a footnote at (2.3), that Breiman
   writes W_k. Part 4 writes (4.1)'s summand as W^* − E(log V_k | R_{k−1}).
   **Superseded 2026-12-17** (Ravi: "W the growth rate E log V_1, where Ŵ_n settles. It
   isn't consistent notation, we shouldn't use same symbol or font with expected value and
   the subscript missing isn't good either. Can we use μ_[log(V_i)] or something like
   that … check for similar slips throughout. Do consider the general case, with lambdas_js
   and o_js. Consistency helps understanding a lot", then "The V_i can have different but
   independent distributions"). The series no longer uses W or Ŵ at all. The binding scheme:
   - **Random**: S_n, V_k = S_k/S_{k−1}, log V_k. A subscript on S or V counts plays, a
     superscript names a bettor or strategy (S^A_n, S^*_n, V^*_k). A *play* is one round (a
     toss, a race), counted by k or n; j numbers the bets on the menu, i the outcomes. Never
     write "bet k".
   - **Means are μ, with what they average as the subscript, play index included**:
     μ_{log V_k} = 𝔼 log V_k. Greek because it is a fixed number; the index stays because the
     V_k are independent but need not share a distribution (the stake can change).
   - **The growth rate of a bet is μ with the bet as its argument**: μ(f) on the coin, μ(λ̄)
     in general ((2.4); Breiman's W(λ̄)); μ_{log V_k} = μ(λ̄) when play k uses λ̄. The
     largest is μ^* = μ(f^*) = μ(λ̄^*) (Breiman's W); the star marks the best, as on f^*,
     λ̄^*, Λ^*. The growth per play so far is written out, (1/n) log(S_n/S_0): no symbol
     (the bar is Breiman's mark for a list, λ̄; a hat marks an estimate, \hat P_j, \hat p_n).
   - **The law of large numbers in general form**: (1/n) Σ_k (log V_k − μ_{log V_k}) → 0
     with probability 1, for independent logs with bounded variances (Kolmogorov, cited to
     Williams ch. 12); for a repeated bet, (1/n) log(S_n/S_0) → μ(f).
   - **Odds count the stake everywhere, as Breiman's do**: o on the coin (even money o = 2,
     two to one o = 3), o_j in general. f^*(p, o) = (po − 1)/(o − 1), break-even 1/o, a cut
     c divides the odds by 1 + c. The coin at odds o is the menu {heads at o, cash at 1}
     with split (f, 1 − f); at even money also {heads, tails} at 2 with ((1+f)/2, (1−f)/2).
   - **Operators**: 𝔼 and ℙ, both blackboard. P_j = Σ_{i∈A_j} p_i, the chance bet j wins,
     is a number and never an operator. A strategy is Λ = (λ̄_1, λ̄_2, …), split λ̄_k at
     play k; Λ^* = (λ̄^*, λ̄^*, …).
   - Definitions get their own display; limits are written apart with "as n → ∞". Breiman's
     letters are mapped where they arise: W_k at (2.3), W(λ̄) and W at (2.4).
   - Part 4 writes (4.1)'s summand as μ^* − 𝔼(log V_k | R_{k−1}).
   - Same-day audit fixes: the coin-as-menu paragraph evaluates (2.2) as
     λ_1 o_1 + λ_2 o_2 on heads and λ_2 o_2 on tails; Part 2's ratio starts both fortunes
     from a common S_0, not 1; the lab note writes (1 + f(p − q))^500, not (2p − 1).
   **Amended again 2026-12-17** (Ravi: "I do like having a W in the notation too, but can
   we have it consistent throughout. Use good statistical naming and clarity"). The binding
   scheme is now the statistician's: a capital Latin letter is random, a Greek letter fixed,
   a bar an average over plays, a star the best, a hat an estimate, bold a list.
   - **Random**: S_n, V_k, and W_k = log V_k, play k's *log factor* (Breiman's own letter at
     (2.3)); W̄_n = (W_1 + ⋯ + W_n)/n = (1/n) log(S_n/S_0), the growth per play so far, so
     S_n = S_0 e^{n W̄_n}. A subscript on S, V or W counts plays; a superscript names a
     bettor (W̄^A_n, W̄^*_n).
   - **Fixed**: μ_k = 𝔼W_k, σ_k² = 𝔼(W_k − μ_k)², μ̄_n = (μ_1 + ⋯ + μ_n)/n. The growth rate
     of a bet is μ with the bet as argument: μ(f; p, o) (the semicolon splits the choice from
     the game; μ(f) when the game is fixed), μ(**λ**) in general (Breiman's W(λ̄)), and μ^*
     the largest (Breiman's W).
   - **Lists are bold**: the split **λ** = (λ_1, …, λ_r) (Breiman's λ̄; the bar now means an
     average), Λ = (**λ**_1, **λ**_2, …), **λ**^*. Footnoted once in Part 1.
   - **Laws of large numbers**: iid, W̄_n → μ(f) a.s. (Part 1); independent with bounded
     variances, W̄_n − μ̄_n → 0 a.s. (Kolmogorov, Williams ch. 12; Part 2).
   - Part 5 writes (4.1)'s summand as μ^* − 𝔼(W_k | R_{k−1}). The Fatou part's (4.4) keeps
     log V, since it takes the log of a mixture of factors, not a log factor.
   - **p and q** (Ravi: "should we have p and q or better to have p and (1-p)?"): keep both,
     as Breiman and Feller do. Define q = 1 − p once per part and use q after it: the edge
     p − q reads as the chance of winning minus the chance of losing, p log p + q log q stays
     symmetric, and in the general game the coin is p_1 = p, p_2 = q. Never mix the two forms
     in one expression; widget notes restate "q = 1 − p".
10. **The Kelly fraction is a function of the chance and the odds** (Ravi, 2026-12-16:
   "note somewhere that f is a function of payout and probabilities f(p,q) or such", then
   "a chart of f as function of payout, prob, maybe even cut. Three.js would be nice").
   Part 1 gained a section between the lab and the general game, "At any payout, the best
   fraction is the edge divided by the payout, or nothing": payout b = profit on a winning dollar,
   f*(p, b) = p − q/b, break-even chance 1/(1 + b), a cut c that pays 1/(1 + c) of what
   is owed (the race's 1/1.05 is c = 5%), and a three.js surface (widget-kit/stage.js)
   of f* over p and b with a cut slider and four tiles. Proposition 1's a_i, b_i became
   a_i, a'_i so b means only the payout. Node checks in check_part1.mjs cover the prose
   numbers and all 189,280 slider settings. Not yet through the student-review loop.
   **2026-12-17**: payout b became odds o (= 1 + b) to match Breiman's o_j, per decision 9:
   the section is now "At any odds, the best fraction is the edge divided by the profit on
   a win, or nothing", f*(p, o) = (po − 1)/(o − 1), and the surface's second axis runs over
   o from 1 to 5. The slider grid keeps 189,280 settings.
   **2026-12-17, moved to the new Part 2** (decision 11), which adds the critical fraction
   as a translucent sheet over the surface, with amber cross-sections at the grid's odds and
   a fifth tile: f_c(p, o) by bisection on u = log(1 − f) (favkit.criticalAtOdds,
   kelly.coin_critical_at_odds). The surface checks moved from check_part1.mjs to
   check_part2.mjs, which also sweeps f_c over all 189,280 settings.
11. **A new Part 2 for the three fractions** (Ravi, 2026-12-17: "make a specific section for
   f, f* and f_c to be explained clearly for iid game and with V_i changing distributions …
   how to optimize f in both cases and the limit f_c too … Maybe it needs to be an
   additional post, you decide"). A new post, `favorable-games-fractions`, "The Bet, the
   Best and the Brink", is Part 2, and the series is ten parts. A post rather than a
   section: Part 1 already ran to about 7,000 prose words against the plan's 6,000, and this
   is a fourth concept. Contents: the log factor, its mean and variance; for a repeated bet,
   the shape of μ(f; p, o), f^*(p, o) by calculus, f_c(p, o) by bisection (Python and R tabs,
   asserted equal), the parabola rule f_c ≈ 2f^*, a table of what each stake does, and the
   surface; for independent plays that differ, Kolmogorov with μ̄_n, Kelly at every play is
   best, f_c becomes a budget (alternating 20% and 45% grows; 20,000 simulated gamblers), steady
   stakes beat shaky ones (Jensen on μ), and a changing game takes each play's own Kelly
   fraction (a 60% and a 45% coin in turn). Part 1 lost its odds section and hands off to
   Part 2; Part 2's ending sets up the Fatou part. Renumbered: Fatou 2→3, martingales 3→4,
   magnitude 4→5, race 5→6, sawtooth 6→7, boosted trees 7→8, S&P 500 8→9, SPY LEAPS 9→10,
   in parts.yml, the posts, the landing page, the edition's markers, favkit.js,
   R/environment.yml and the notes (part4-design.md → part5-design.md,
   part9-seed-cash-rule.md → part10-seed-cash-rule.md; check_part2/3.mjs →
   check_part3/4.mjs). Entries above this one keep the numbering they were written in.
   **Student review, round 1** (2026-12-17): quiz 13/13; ratings (understanding/ease/want
   Part 3) 8/7/8. Fixed:
   - the summary's "the steadiest stakes grow fastest" dropped "with the same average" and
     was false without it (a steady 5% loses to alternating 15% and 25%);
   - "no algebra pulls f out" was too strong: at p = 0.6 and even money, μ = 0 reduces to a
     quartic. It now says "in general";
   - the naming rule now excepts S_0 and covers small letters for the game and the bet, in
     Part 1 too;
   - the on-ramp's trader (a forecast built from past prices breaks the independence this
     part needs) is cut;
   - the general slope μ'(f), which lived only in the collapsed note, is now in the main text,
     with "using p + q = 1";
   - the parabola paragraph now gives the peak (po − 1)/(p(o − 1)² + q);
   - the cut is defined where the widget uses it: "a payout that used to cost a dollar costs
     1 + c" (a 20% cut keeps a sixth of the payout, not a fifth);
   - "drift", "0.0201/2" rounding, and the Theorem 3 sentence (now with shortfalls of 1/k);
   - the restated code output, the doubling-time sentence and the first half of the widget
     walk-through are cut; the 10^{-12} caution is now a footnote; fig-band's caption says the
     dotted line is capped at 1.
   **Round 2**: 13/13; 8/6/6, and ease fell after round 1's additions, as before. Two errors
   fixed:
   - the 45% coin can be backed on tails (Kelly 10%, growth 0.0050) unless the Market takes
     heads only, which the two-coin example now says;
   - "f_c ≈ 2f* when the edge is small" needs f* small, not the edge: p = 0.93, o = 1.1 has
     edge 0.023 but f* = 0.23 and f_c 8% short of 2f*.

   Also in round 2:
   - The section 3 heading, "The critical fraction becomes a budget", is now "Past the
     critical fraction, a stake spends growth that other plays must earn": the budget is
     the banked growth, not f_c.
   - The changing-game section now shows the lesson turning over at the same average stake:
     a steady 10% sits just past the 52.5% coin's f_c of 0.0998.
   - Cut: the Theorem 3 aside (left to Part 5), the iterated-logarithm sentence and the
     duplicate slope formula.
   - The cut's wording is back to Part 1's.
   - The default view is now az −72, el 26, where the sheet reads as lying above the
     surface.
   - Fig-games lost its unlabelled open circle.

   **Round 3**: 13/13; 8/7/7. It caught that the exact parabola peak, f*/(1 + (o − 2)f*),
   read as a refinement, though twice it guesses f_c worse than 2f* at every off-even-money
   example (0.182 against 0.204 for the 40% coin at odds 3). It now sits in a footnote with
   that caveat and with the even-money reason: the dropped terms pair up, each pair negative
   at 2f*, leading with −(4/3)f*⁴.

   Also fixed in round 3:
   - "bets more after a win" now reads "stakes a larger fraction" (every fixed-fraction
     gambler bets more dollars after a win);
   - the Kolmogorov caps' wording;
   - "two logarithms of f";
   - the doubled plan in the opening;
   - the walkthrough's third reading of the code's numbers;
   - "the three fractions" in fig-band's caption.

   The loop stops at three rounds on 8/7/7 with every quiz answer right.

   Open for Ravi:
   - the cut c and the c in f_c (critical) sit side by side in the widget;
   - all three reviewers found the first section's recap of Part 1's notation redundant.
     It stays, because it is where the notation scheme is laid out.

12. **Part 1 gets the toss's indicator, the moments and the fortune's distribution**
    (Ravi, 2026-12-17: "random variable V_i, expected value of V_i and W_i as a binary
    variable with Bernoulli indicator p, somewhere early on … The second moment and
    variance of V_i and W_i, and also what this means for S_t. How would one go about
    getting the distribution of each S_t, both with monte carlo and if stein's method/LLN
    has something to say about it"; then "V_i moves with probability p_i in the general
    case"). His V_i and S_t are the series' V_k and S_n (plays are k, time is n).
    - The coin paragraph now writes toss k as H_k = 1 or 0, a Bernoulli variable with
      chance p_k (q_k = 1 − p_k), which Part 2's changing game already wrote as p_k. Our
      coin has p_k = p. V_k and W_k are binary variables picked by H_k; E V_k = 1 + f(p_k −
      q_k) and μ_k = p_k log(1 + f) + q_k log(1 − f) come first, then μ(f).
    - H_k: H already means heads in Part 4's histories (roman H). Lowercase h is Part 4's
      history, so the count of heads is ℓ (a dummy). **Parts 5 and 7 must not write
      entropy as H(·)** (part5-design.md has H(Bin(n, p)); the plan has θ(a) = H(a) −
      log 2): pick another name there. Also avoided: ε (Breiman's overshoot, Part 6), ξ
      (his target, Parts 6–7), Z (Part 3's proofs), φ (his φ_n, Part 7), j for a second
      play (bets), m (the Market).
    - New section "Luck spreads the log of the fortune like the square root of the
      plays": Var = E(·)² − (E·)²; H_k² = H_k; V_k and W_k are straight lines in H_k, so
      each variance is its gap squared times p_k q_k (@tbl-moments, general p_k);
      σ(f) = √(pq) log((1 + f)/(1 − f)), Part 2's σ(f; p, 2). E S_n and E S_n² are
      products, so sd/mean = √((1.12/1.0816)^n − 1): 5.6 at n = 100, 6,100 at 500. log S_n
      has mean Σμ_k and variance Σσ_k²; level at n = (σ/μ)² = 97 (60% coin) and 10,000
      (51%).
    - New section "The log of the fortune is close to normal, centred where the growth
      rate puts it", with three steps:
      - **Exact.** Binomial: P(300 heads) = 0.036, and P(behind) = 0.0130 (275 heads or
        fewer).
      - **Monte Carlo.** A Python/R tab with 100,000 gamblers, seed 1961: 0.0125 and
        0.0126 ± 0.0004. DKW margin 0.0043 at 95% (Massart 1990). Half the mean comes
        from 346 heads or more (1 in 80,000); the simulated means fall short; it takes
        3.8 billion gamblers to reach 10%.
      - **LLN, CLT, Stein.** Φ(−2.27) = 0.0117. The standardized log factor is
        (H_k − p)/√(pq) at every f (de Moivre–Laplace). Berry–Esseen C ≤ 0.4748
        (Shevtsova 2011): 0.504/√n, 0.050 at 100, 0.023 at 500. The actual gap is 0.019,
        of which 0.018 is half the 0.036 lattice jump. Stein's method proves it too
        (Chen–Goldstein–Shao 2011); Stein 1972 is at the Sixth Berkeley Symposium. The
        link goes to the blog's Stein's method Part 2.
    - A collapsed callout covers p_k changing:
      - the Poisson-binomial recursion (0.22, 0.51, 0.27 for 0.6 then 0.45);
      - non-identical Berry–Esseen C ≤ 0.5600 (Shevtsova 2010), at most
        0.56/√(Σ p_k q_k), so the CLT holds when Σ p_k q_k → ∞;
      - Part 2's two coins: 0.026 at n = 500.
    - New figure fig-spread: exact bars, simulated dots, the normal curve, and the
      CDF-gap panel with the Berry–Esseen band. The symbol table grows to 25 rows (p_k,
      q_k, H_k, 𝔼/ℙ, Var, σ_k/σ(f), Φ).
    - Part 2's notation section now says "As in Part 1" for the mean, variance,
      standard deviation and pq(a − b)².
    - Prose checker: 176/176.
    - Part 1 is now about 7,400 words of prose, over the 6,000 target; Ravi asked for the
      material in Part 1.
13. **The distribution material leaves the series for its own post** (Ravi, 2026-12-17,
    after a student review rated Part 1's ease 4/10: "Let's put this stein stuff and
    simulation comparison etc into it's own post, independent of the series", quoting the
    review's list: Stein, Berry–Esseen, DKW, Shevtsova, de Moivre, Berkeley, and the
    changing-coin note). Decision 12's second section and its callout are now
    `posts/gamblers-fortune-three-ways/` ("The Distribution of a Gambler's Fortune, Three
    Ways").
    - **The new post** is outside the series: no `order:`, no series nav, its own
      `references.bib`. It is Register B, the house default for a new technical post,
      and a draft. It reuses the series kernel `favorable-games-blog` for the plot style,
      the number formatting and the R bridge. The reader sees only numpy, scipy and R.
    - **Fixes made in the move:**
      - The heading no longer credits Stein's method with the Berry–Esseen bound. 0.4748
        comes from Fourier methods (Shevtsova 2011), and Stein's method proves the
        theorem with a larger constant. Stein's method gets its own bound: Goldstein
        (2010, zero-bias coupling) puts the Wasserstein distance at most ρ/√n = 0.047 at
        n = 500, against an exact 0.023. That 0.023 is almost all lattice:
        1/(4√(npq)) = 0.0228.
      - "Typically off by 6,100/√N … 4 billion gamblers" was wrong. That standard
        deviation is carried by 386+ heads (half of E S²; chance 3e-16), which no
        simulation draws. Over 4,000 multinomial repeats (seeds 2026, 1, 2, 3):
        - at N = 1e5 the median average is 0.64–0.66 of the truth, and 79–80% come in
          low;
        - at 1e9, 94–95% land within 10%.
      - The Berry–Esseen bound is stated for chances of ending at or below a level; a
        range can be off by twice it.
      - The lognormal mean overstates E S_500 by 38%.
    - **Part 1 keeps** H_k and the moments section, which now ends with a link to the new
      post ("puts that chance at 1.3%") and "Luck fades, and the growth rate is what is
      left". Other review fixes:
      - W̄_n is defined as a log rate, not "compounded";
      - "the odds" before odds are defined became "the even-money payout";
      - 0.0002 is the growth rate, not "the edge";
      - the 51% paragraph's √n argument now lives in the moments section;
      - the sd/mean step is shown;
      - log² became a square;
      - the coin's outcomes are no longer written p_1 and p_2, which clashed with p_k;
      - the Φ and ℙ symbols are gone from the symbol table.
      - Tags: the three moved tags went with the material.
    - **Widget bug the review found:** labSummary ranked gamblers by summed logs, so six
      gamblers tied at 300 heads swapped as f moved (#72 at f = 0.2, #59 at 0.39). The
      bold line was not "the same median gambler at every f". It now ranks by heads,
      ties by index. check_part1.mjs adds 2,522 checks: 18,300/18,300.
    - Checkers: Part 1 134/134; the new post 94/94 (check_three_ways_prose.py in the
      scratchpad). Prose: Part 1 6,400 words, the new post 2,200.
    - **Open, not acted on:** the review notes that P_j (the chance bet j wins), A_j and
      \hat P_j are capital letters for fixed things, against the stated
      capital-is-random rule. A_j is a set; P_j could become π_j. That is Ravi's call.
14. **The three-ways post takes a general bet and optimizes the stake** (Ravi, 2026-12-17:
    "The payoff is lose your stake f_i or get a payout o_i proportional to your fractional
    investment f_i. We should also optimize f_i."). His i is the post's k.
    - Setup now has per-toss p_k, o_k, f_k: V_k = 1 + o_k f_k or 1 - f_k, with the gap
      delta_k = log((1 + o_k f_k)/(1 - f_k)). New section 2 derives f_k^* = p_k - q_k/o_k from
      the slope of mu_k and gives the best growth as KL(p_k || pi_k), pi_k = 1/(1 + o_k). The
      running example is unchanged (o = 1), and the code now computes f from (p, o).
    - Section 8 is now two bets that alternate, each at its own Kelly stake (60% at even money,
      40% at 2 to 1). Exact by counting heads per bet, a grid bracket for counting with many
      bets, simulation, and non-identical Berry-Esseen with delta_k weights.
    - Ravi asked whether the exact calculation is practical at n = 100, 500 and 1,000: under
      1 ms for one bet; with every bet different, a grid bracket takes seconds.
    - Checker 123/123. Naming clash settled in decision 15.
15. **Notation, settled by me at Ravi's request** (2026-12-17: "use consistent notation, which
    you think works best").
    - Odds are Breiman's everywhere: a winning dollar comes back as o dollars, so even money
      is o = 2 (Parts 1 and 2 already did this; the three-ways post switched from "o to 1").
      Edge p o - 1, Kelly f* = (p o - 1)/(o - 1), break-even chance m = 1/o.
    - m_k / m_j: the chance the odds imply (Part 1's Market probabilities, the post's break-even
      chance). pi_j: the true chance that bet j wins (Part 1's P_j, renamed: 39 places, with
      \hat pi_j for a belief). Greek for fixed, as the series rule says.
    - The three-ways post: g = number of simulated gamblers (N clashed with n, and capitals
      are for random things); h = Stein's test function; P(E) for a generic chance; delta_k =
      the gap between a toss's two log factors (Part 8 should use epsilon for estimation
      error); C stays the Berry-Esseen constant, as in the literature.
    - Method names, one each: exact count, grid, simulation, normal approximation. The
      post's Comparison table became section 9, In practice, built on a new table: the
      chance of ending behind at n = 100, 500, 1,000 by each way, against the bound.
    - Checkers: the three-ways post 131/131, Part 1 134/134.
16. **Part 5 written: "When Shortfalls Add Up"** (2026-12-17). Ravi's "There's a plan on the
    breiman posts, let's follow through" was taken as the go-ahead that `next-steps.md`
    waited on, for the WIP commit (`aa134107`, local) and for Part 5. Ravi can overrule.
    - **Title:** the design's "Every Shortfall Adds Up" read as a claim that the two-coin
      learner contradicts, since its shortfalls add up to log 2.
    - **Scope:**
      - Theorem 3, with the 30% stake and two learners as the three rivals.
      - The plug-in learner: lead = (n + 1) P(h heads), so it falls behind without limit.
      - The two-coin learner: lead ≤ 2.
      - The proof: the bounded-step dichotomy and conditional Borel–Cantelli, both from
        Part 4's settling theorem, then the threshold split and the capped strategy
        (Breiman's Λ_M), (4.7)–(4.11).
      - The (4.9) slip, erratum 13, confirmed by test.
      - Corollary 1 is one sentence in a footnote: four reviewers in a row asked to cut it.
      - The arena simulation (`sim.py`) was not needed. Both learners' leads have closed
        forms, so the lab's medians and averages are exact sums over the head count.
    - **favkit:**
      - `learnerLab` draws the exact median lead as the thick curves.
      - The tiles' read tosses join the grid, so the curves pass through the tiles.
      - New: `learnerTiles`, `fmtLead`, `LEARNER_PS` (0.51–0.90), `READ_TOSSES` and
        `twoCoinShortfalls`.
    - **Notation:**
      - D_k is the shortfall (random, so capital); the gap is W*_k − W_k.
      - h and t count the heads and tails of a given sequence, so they are lower case.
        Part 4 uses h for a node, a cross-part clash left for Checkpoint B.
      - η is Breiman's M; M_n of (4.7) is Breiman's U_n; C_n is the Borel–Cantelli martingale.
      - Breiman's letters are gathered in two footnotes.
    - **Checks:**
      - `checks/part5_prose.py`: 100/100.
      - `widgets/check_part5.mjs`: 6,057/6,057.
      - Headless Chrome: 225 formulas with no errors; the tiles read as quoted at all six
        settings; nothing wider than the column; console clean.
    - **Review:** the student loop ran all 5 rounds, with the quiz at 13/13 each time.
      Ratings (understanding/ease/want Part 6) went 8/6/8 → 8/7/8 → 8/6/8 → 7/6/7 → 7/6/7.
      That is a plateau, so round 5's fixes went in without a sixth round. The rounds fixed:
      - **Average fortune:** "grows its fortune more slowly, on average" was false (the 30%
        rival's average factor is 1.06, against Kelly's 1.04). It now speaks of growth
        rates.
      - **Averages against paths:** the close applied Theorem 3 to averages. It now argues
        each path:
        - the two-coin learner's sum has a finite average and no negative terms;
        - the plug-in learner's lead grows without limit (LIL footnote), and Theorem 3
          gives the infinite sum.
      - **A heading against its section:** "still add up" became "still add up to
        infinity", since the two-coin learner's shortfalls add up to log 2.
      - **The theorem's condition** had been dropped from its heading, subtitle and
        description.
      - **Median against average:** "a median of e^{5.39}" taught that the median lead is
        e to the average log lead, which fails for the plug-in learner (29 against 22).
      - **Words:** "lead" no longer also means tails leading; "edge" is gone from a
        gambling post; "ruinous" was false.
      - **Structure:** Λ^(η) became "the capped strategy"; both facts' proofs moved into
        collapsed boxes; Figure 1 moved ahead of the proof.
      - **The closer:** "Learners. Never. Catch. Up." was false for the two-coin learner,
        which leads Kelly for a while in most runs. It is now "Learning. From. Scratch.
        Never. Stops. Costing."
    - **For Ravi at B:**
      - The proof half is the slowest read: ease about 5 by every reviewer.
      - Every reviewer read the closer as a glitch.
      - The title change.
      - Corollary 1 is a footnote only.
      - The h clash with Part 4.
      - The p = 0.51 plug-in tile shows 29 from a median of 28.503, close to a rounding
        edge.

17. **Part 6 written: the race to $1,000,000** (2026-12-18, `favorable-games-race`).
    - **Scope:** the race as a climb in logs; distance over speed; (3.7), with every
      shortfall added to the distance; the floor; Theorem 1 for far goals; the bus-stop
      argument for the overshoot; coins whose fortune climbs a ladder; Hayes's
      counterexample to (5.18); an even-money counterexample on the golden coin; the 60%
      coin by computer.
    - **Corrections made in review:**
      - (3.7)'s derivation needs the race time to have a finite average. "Reaches the goal
        with probability 1" is not enough: a stake of 38.9% has growth rate zero.
      - Theorem 1 needs "almost every coin": on a ladder coin the delay never settles.
      - Breiman's guess is about even money, and Hayes's game pays 2 to 1, so Hayes alone
        does not refute it. The golden coin does (`notes/pdf-fidelity.md`).
    - **Code:** `race.py` gains the golden-coin section. `runs/race_best.py` finds the fastest
      strategy on the 60% coin by policy iteration at two grid sizes, tries every threshold,
      and checks the gap with 30 million simulated pairs. Its output is
      `cache/race-best.json`.
    - **Checks:** `checks/part6_prose.py` 167/167; `widgets/check_part6.mjs` 6,329/6,329;
      headless Chrome clean, with the tiles as quoted at eight settings.
    - **Review:** two rounds, 8/7/8 both times, quiz right. Both said it gets harder from the
      golden coin on. Decision 18 replaces the rest of the loop.
18. **Clarity comes before new parts** (Ravi, 2026-12-18: "There are real clarity issues,
    remember the audience is a second year cs student at a middle rank university. Some of
    the concepts have been rushed and are unclear. I think this applies to the whole
    series", then "The concepts should be painstakingly clear").
    - Parts 1–6 are rewritten in reading order before Part 7 is started.
    - The review loop did not catch this. Simulated students answered every quiz question
      and rated the parts 7 to 8 out of 10. The new test is a prerequisite audit (every
      term, symbol and step the reader has not been given) plus tasks on new cases.
    - The reader knows Python, sums, one calculus course and a first probability course.
    - **Part 1 (done 2026-12-18).** Ravi on the result: "looks decent, keep going in this
      style". It teaches three ideas: judge a plan by the gambler in the middle, measure a
      stake by its growth rate, and stake your edge but never past the brink. The horse race,
      Propositions 1 to 3, the general game, Jensen's inequality and the Kullback–Leibler
      reading moved to `notes/part8-seed-race.md`, for Part 8 to open with.
    - The audit listed 66 places where this reader stumbles, one of them serious, and found
      four false statements that every earlier check had passed. Three were about the lab:
      one gambler in the hundred does beat the mean at a 20% stake, the bold line at 39%
      climbs to thousands before it falls back, and the p slider does change the tosses.
      `check_part1.mjs` now tests each of them.
    - Words kept apart from here on: an *average* comes from results that happened, a *mean*
      from results that could happen; the *stake* is the fraction f, the *bet* is the dollars.
    - **Part 2 (done 2026-12-18).** It teaches three ideas: stake your edge divided by the
      profit on a winning dollar, twice the best stake is about the brink because the cost of
      the swings is a square, and bets that change each get their own best stake. Dropped: the
      expansion in the stake, the concave envelope and the general game. "Why twice?" is now
      shown on two coins in one table (gain, growth rate, cost), and the lab names its dots.
    - The audit listed 63 places and 15 errors, again past every earlier check. The worst:
      "works best when the best stake is small" (it needs a small edge *and* a small stake:
      a strong favourite's brink comes at 1.5 times its best stake), a cut described as a
      share kept, and a closing claim that the stakes "may not depend" on earlier tosses.
    - **Part 3 (done 2026-12-18), new title "When the Mean and the Long Run Disagree".** It
      teaches three ideas with Part 1's crowd: a mean can escape into fewer and fewer hands;
      when nobody can borrow, a ceiling on the means still holds in the long run (Fatou's
      lemma, proved with a cap in a closed box); and dividing by Kelly's money turns the coin
      into a fair one, so a big lead over Kelly is always unlikely (Markov). The measure
      theory is out: `notes/part3-seed-fatou-from-the-axioms.md` keeps it as the seed of a
      standalone post. A new lab, "Watch the mean escape".
    - Two review rounds (clarity 6, then 8). They found 28 statements that were wrong or too
      strong, again past every number check. The worst: "never larger" for a long run whose
      means may be rising, and "every bet is worse than fair" for a coin that is exactly fair.
      My own test then broke a third: why `chase` leads Kelly more often than `ride`.
    - **Part 4 (done 2026-12-18), new title "Buy Low, Sell High".** One fact from Part 3
      carries all of it: every strategy's mean ratio to Kelly is at most 1. A strategy is a
      function, so a trick is a function that takes a strategy and returns a strategy. *Fold*
      the tree: a recursive function returns the ratio that it was given. *Freeze* a lead: the
      chance of ever being r times as rich as Kelly is at most 1/r (Ville). *Buy low, sell
      high*: m climbs from a to b have a chance of at most (a/b)^m (Dubins). No upcrossing
      inequality, no stopping theorem, and Breiman's Theorem 2 is proved in full for a coin.
      A new lab, "Buy low, sell high".
    - Two review rounds. They found 21 sentences that were wrong or too strong, and no wrong
      number. The worst: "cannot" for things that only have chance 0, swings that get "smaller
      and smaller" (that does not make them settle), and a proof that stopped for 150 lines
      before its last link, which sat in a closed box. Now each trick has its program right
      behind it, and the table, the lab and the exercises come after the theorem.
    - **Part 5 (done 2026-12-18), title kept, "When Shortfalls Add Up".** The thread: a toss
      costs you a *shortfall* (best growth rate minus yours); half the error costs a quarter;
      add the shortfalls up; a finite sum means that Kelly's lead settles, an infinite one that it
      has no limit. The *splitter* (one of two coins) pays a fixed price, the *learner* (Laplace's
      rule) pays about 1/(2n) on toss n for ever. The proof of the infinite half is now one small
      table: a helper who stakes halfway between you and Kelly shows that every toss adds 0.27%
      *interest* to Kelly's lead, the same after a head and after a tail. The finite half is in a
      closed box with numbers.
    - Two review rounds (7/6/7 both times, before the fixes). No wrong number. Round 2 found
      half of the proof compressed into "from this it follows", numbers that fell from the sky, and
      two ways to turn the sum into a lead that did not agree. I rewrote the proof so that it
      stays with Kelly's lead and never turns it upside down, let the learner play one game toss
      by toss, and cut everything else back: 5,600 words in the open, still the longest part.
      The slip in Breiman's (4.9) is now only in `notes/pdf-fidelity.md` (erratum 13).
    - **Part 6 (done 2026-12-18), title kept, "The Race to $1,000,000".** The thread: the time is the
      distance divided by the speed. A race by hand (the *doubling game*), the *overshoot*, then
      the *bill of a race*: the way to the goal, the way past it, the shortfalls. The argument
      follows a crowd through one toss, not one gambler through all tosses. So nobody beats
      Kelly by more than a few tosses, and a rival's delay is the sum of their shortfalls. The last
      third tests Breiman's guess with whole dollars (Hayes) and then by computer on the 60% coin,
      where 1/1.2 and 1/1.44 of the goal are the stepping stones that explain the bends.
      What was cut, and why: `notes/part6-design.md`.
    - Review (7/7/8 before the fixes): All numbers were right, but about 20 statements around them were wrong or misleading: the guess was called wrong before the coin had been tested, the goal must be known only from half of it on, and the bold rule held only for exact landings. All are fixed.
    - "Stake" is the fraction and "bet" is the dollars in every part now, as Part 1 defines them.
    - **Part 7 (done 2026-12-18), title kept, "The Sawtooth Triangle Mystery".** One question
      carries it: you hold $500, you need $1,000, and there is time for three more tosses. Money is a
      number of lottery tickets on sequences of tosses, and the best strategy owns the likeliest ones.
      The bet is the money on the tickets that begin with a head minus the money on the others. The
      *stepping stones* say the same in fewer words, and drawn for every amount they are Breiman's
      triangles. The mystery (why the picture is the same for every coin) is solved by two facts:
      the odds fix the price of a ticket, and the number of tails fixes their order. The last third
      plays the same $500 with 100 and 1,000 tosses, where Kelly allows nearly as many tails as the
      best strategy. Theorem 4 comes first in words, then in a table, and its proof is in a box.
    - Review (7/7/8 before the fixes; 8 to 9 for the first two thirds, 5 for the long game): the last
      third had a new example, a new goal and a new way to count in every paragraph, and its closing
      advice failed on the post's own 51% coin. It was written again around the $500 game, with a
      section that says how far away "far away" is.
    - `dp.sup_gap` is computed in logarithms now. The old one returned a wrong gap for 100,000
      tosses, and for the 90% coin with 3,000.
    - **Landing page and `parts.yml`** are in plain words, with no name or symbol that the reader of
      Part 1 has not met.
    - **The series round (2026-12-18).** One fresh reviewer read Parts 1–7 in order. Every number was
      right. Clarity 9, 9, 8, 7, 6, 7, 8 and ease 8, 8, 7, 6, 4, 6, 7 for the seven parts. What changed:
      - *One claim, one sentence.* "No way of betting has more than a small chance of ending up far
        ahead of the Kelly gambler" stands on the landing page, in Part 1 and in Part 7. The old "no
        way of betting beats it" was too strong: a small lead is for sale.
      - *Told once.* The gambler who looks back, with the tree picture, is now in Part 3 only, and
        Breiman's theorem about the ratio is quoted in Part 4 only.
      - *Part 5 has a new middle.* It opens with the gambler who sits out tosses 1, 2, 4, 8 and still falls
        behind without end. "Kelly's lead" became *the gap*, because a lead below 1 made no sense. A new
        open section says why good luck can't save you (a fixed interest on every toss), and the two
        halves of the proof are in closed boxes. From the learner on, everybody may bet on tails.
      - *Part 6* says why a mean may judge a race, its program is plain Python, and the computer's search
        for the fastest strategy is in a box. "Doubling game" became *two-thirds game*, and "climb"
        became *distance covered*.
      - *Part 7* says openly that Kelly never stops at the goal, and that 91.2% is the fair comparison. The
        table behind the last theorem is in a box.
      - *Part 2*: the second half of the growth rate is the *drag* (it was "cost", a word that Part 5 needs).
      - In exercises a *classmate* bets, and a *friend* only takes the bets.
    - **Part 8 (done 2026-12-18), `favorable-games-boosted-trees`.** Design in `notes/part8-design.md`. One
      review (7/6/7), then large parts were written again. It opens with the horse race, as announced
      to Ravi. Its one rule: *your average step is the Market's log-loss minus your log-loss*. The Market
      of the electricity bets is our own small program, and the post says so.
    - **Part 9 (done 2026-12-18), `favorable-games-sp500`, "Testing Breiman Against Wall Street".** 34
      years as a bag of days. The past is a bad teacher of the edge and a good teacher of the risk. *If you
      can't see the top of the hill, stay on its left side. If you don't know your edge, don't borrow.* One
      review (7/8). Its worst finding: a gambler of the test could not be rebuilt from the page. Yahoo's
      prices stay out of git; the post reads a derived daily series. The GARCH Market of the plan is gone: a
      mean over the last 21 days does the same job and fits into three lines.
    - **Part 10 (done 2026-12-18), `favorable-games-spy-leaps`, "Asymmetric Bets With SPY LEAPS".** Design in
      `notes/part10-design.md`.
      - *Left out of the plan:* the SVI fits and the Breeden–Litzenberger densities. A closed box reads the
        Market's chances from the difference of two neighbouring prices.
      - *Changed claim:* the plan said that options are for people who want more stocks than they can pay
        for. Real years refuted it as a general rule. The post says: *buy an option only if you need its
        loan, or if its insurance is cheap*, and it shows what each mistake costs.
      - *First review (7/8):* the first half was clear, the way to the answer wasn't. The answer had rested on
        "there is a loan in every option", against the post's own result that 20% in options and 100% in
        stocks are the same bet, and it had forgotten the option's price. The last third was written again.
      - *The option prices* come from a public file whose origin nobody documents. The post says so, and
        only the 216 derived rows are committed.

## Scope moves (my calls while drafting Part 3; Ravi can overrule at B)

- Part 3 teaches three concepts, as STYLE.md allows: conditional averages and
  martingales as a loop invariant; optional stopping (bounded proof, the doubling
  system's failure, a credit limit, Fatou for a floor at 0); upcrossings and
  supermartingale convergence. That pays Part 2's two IOUs: the ratio settles, and
  E R_n ≤ 1 for adaptive bets.
- **Wald's identity moves to Part 5**, where the race uses it with the overshoot.
- **The bounded-increment dichotomy and conditional Borel–Cantelli move to Part 4**,
  where Theorem 3 (stay away from Kelly and fall infinitely behind) uses them.

## Checkpoint A findings (spikes, single seed: do not quote in posts)

- ELEC2 (OpenML 151, licence Public): label = nswprice_t > mean(nswprice_{t−48..t−1})
  (100% match); persistence accuracy 0.8533; 29 prices are exactly 0 (min-max scaled).
- Walk-forward LightGBM on lagged features: 13% of p̂ in [0.30, 0.65]; the brief's
  "30–65% cluster" does not exist.
- GARCH Market: acc 0.860, log-loss 0.363, overconfident at the extremes (0.968 quoted
  vs 0.925 observed in the top bin).
- LightGBM with lagged returns/volatility features vs the GARCH Market: log-loss
  ≈ 0.311 vs 0.3575 → edge ≈ 0.045 nats/bet; full-Kelly growth per bet equals the
  log-loss gap (0.0443 vs 0.0443); κ = 1.5 is ruined within tens of bets (stakes > 100%);
  isotonic (2,000-row calibration windows) hurts, Platt helps slightly; max drawdowns
  > 99% for κ ≥ 0.5 over ~27k bets.
- Yahoo (SPY 1993–, ^VIX, ^IRX, ^SKEW, ^VIX3M) works; FRED times out from this machine
  → US Treasury daily par yield curve CSV (3-month CMT, public domain, 1990–).
- lambdaclass `data-v1` SPY_options.parquet: 24.7M rows, 50 row groups sorted by date;
  LEAPS calls (250 ≤ DTE ≤ 730) ≈ 2.9M rows 2008–2025; duckdb filtered range read 3.2 s.
  Columns: contract_id, symbol, expiration, strike, type, last, mark, bid, bid_size,
  ask, ask_size, volume, open_interest, date, implied_volatility, delta, gamma, theta,
  vega, rho, in_the_money.
- yfinance live chains: 7 SPY expiries 270–730 days out on 2026-12-16.
- OJS on Quarto 1.6.40: `import {…} from "../../series/<s>/widgets/kit.js"` works
  (the landing page's `resources:` copies the kit), as do FileAttachment and Inputs.
- Errata: see `notes/pdf-fidelity.md` ((5.2) refuted; (5.8), Fig. 2 caption and the
  "I^(m)" sentence are candidates for the DP tests).
- Hayes (arXiv:1112.0829): p = 2/3 at 2:1, Kelly bets 1/2; T(1/2^k) = 3k (Lemma 3.1,
  optional stopping on Y_t = 3 log2 x_t − t); T(2/3) = 2, T(7/9) = 5/3; every threshold
  strategy gives T(7/18) = 14/3; betting 5/36 first gives ≤ 13/3.

## Phase 1 findings (exact or deterministic; safe to build prose on)

- Hayes, by policy iteration on the grid i/4608 (Kelly forced below 1/64, which is exact
  on his lattice): the optimal first stake at 7/18 is 5/36 and T* = 13/3, found without
  being told. The best threshold strategy *for each start* still loses across (1/3, 1):
  0.33 plays at 7/18, 0.25 at 3/8, 0.083 at 7/12 (a loss from 7/12 lands on 3/8).
- Theorem 4 is slow: sup_x [φ_n − φ*_n] at p = 0.6 is 0.60 (n = 10), 0.37 (100),
  0.16 (1600); gap·√n / log n stays ≈ 0.8–0.9, the O(log n)/√n of (5.16)–(5.17).
  p = 2/3: 0.53 → 0.12; p = 0.8: 0.46 → 0.08 over the same n.
- SLSQP alone reported success at W = 0.7805 where the optimum is 0.7932 (a set with
  probability 0.006). The solver now warm-starts with Cover's multiplicative update,
  which solves any partition exactly in one step, and keeps the better answer.

## Environments

- `.venv-favorable-games` (kernel `favorable-games-blog`): numpy, scipy, pandas,
  pyarrow, matplotlib, tabulate, pytest + Quarto stack + `favgames` editable.
- `.venv-favorable-games-pipeline` (no kernel): + lightgbm 4.7, catboost 1.2.10,
  scikit-learn, arch, statsmodels, yfinance, duckdb, requests.
- `.renv-favorable-games`: R 4.5.3, rugarch 1.5.6 (CRAN source via `R/install.R`),
  arrow, lightgbm, jsonlite, testthat.

## Phase status

| Phase | State |
|---|---|
| 0. Infrastructure + spikes | done 2026-12-16; checkpoint A answered (decision 5) |
| 1. Math core + tests | kelly, dp, race, favkit.js, R/kelly.R + 64 tests green (65 with the widget-claims test); errata 7, 9, 10 confirmed by test; arena (sim.py) and the even-money value iteration wait for Parts 4–5 |
| 2. Parts 1–6 | **Part 1 done pending checkpoint B.** Rendered with `make render-post`. 77/77 hand-written numbers recomputed by a scratch script. Widget claims are asserted by `check_part1.mjs` in pytest: 14,800 checks, every claim the prose makes, including that the median gambler threw 300 heads at every f. A headless-Chrome sweep of all 2,496 slider settings is clean (bounds, label overlap, NaN), and light and dark are checked. Quotes checked against pp. 65–68. The Dubins–Savage date was checked against Breiman's reference [1] ("to be published"): he read the manuscript. The cover is written by the post's last cell. The student-review loop ran all 5 rounds, with the hidden-key quiz at 13/13 each time. Ratings (understanding/ease/want Part 2) went 7/6/5 → 8/6/6 → 7/6/6 → 8/7/6 → 8/7/6. Round 2 judged the cash rule too dense, so the cash rule and the horse-2 surprise moved to `notes/part9-seed-cash-rule.md` for Part 9. The widget tiles now show two significant figures times a power of ten; a bare 10⁹ for 3.3 × 10⁸ misled. **Ravi's early look (2026-12-16) settled the three B items:** (1) "two lectures in one": Part 1 stays one part (decision 7); a bridge paragraph now closes the coin half ("stake your edge") and opens the general game from the Market's menu of many outcomes, and the race section says the growth rate carries over unchanged. (2) The one-word closer stays. (3) The lab's lower panel zooms per p (decision 8): `favkit.growthAxes` fits x to 1.5 times the critical fraction, rounded up to a tick, so the positive stretch fills 55–67% of the panel (p = 0.51: axis 0 to 0.06, f_c two-thirds across); an f past the right edge gets a corner arrow, honest because the curve there is always below the panel too (asserted for every setting). The prose now tells the reader to read the rescaled axes at p = 0.51. `check_part1.mjs` 15,778/15,778; Chrome sweep of 2,496 settings clean, now also counting exactly one f-marker per setting; prose numbers 77/77. **Part 2 written and rendered, in review.** Prose checker 45,230/45,230; widget checker 18,441/18,441. Student review, quiz 13/13 every round; ratings (understanding/ease/want Part 3) 7/6/7, 8/7/7, 7/7/7, 7/6/7. Round 4 found four misleading statements, all fixed: the section 4 heading tied the floor to losing average (a rising sequence cannot lose; the floor stops it gaining); the section 5 heading and "this one has teeth" implied Kelly ends ahead on most paths (all-in on toss 1, then Kelly, ends 5/3 of Kelly with chance 0.6, and the post now says so); two "first"s contradicted each other; "Breiman's averages will not be known to settle" had no referent. Round 5, the cap: 13/13, ratings 7/6/7 again, so the loop stops at a plateau of 7. It found two more inaccuracies, both fixed without a sixth round: the round-4 opening overstated Fatou ("never rise above the averages along the way" fails for X_1 = 0, X_n = 1; it now says "the level the averages settle at"), and the grid sentence hid that the table's rows are right only because each n divides 10,000 (n = 7,000 gives 0.7, n = 15,000 gives 1.5; the post now says so). Also from round 5: the ratio-of-averages aside, the first stumble two rounds running, is cut; the slope at each outcome and y = -eps are now shown; the long-run low's role in (4.6) is said outright; Breiman's "as large as" is reconciled with the 5/3 counterexample; three of five deferrals to Part 3 are gone. **For Ravi at B:** the stretch from fact 3 through the two boxes is still the heaviest (ease 6 in rounds 4 and 5), and the closer was again read as a glitch. **Edition:** Ravi asked for a modern Quarto edition of the paper; it is transcribed in `series/favorable-games/edition/` (`draft: true`), rendered with the pinned Quarto, and linked from the series page.
  - The edition has 66 equation tags, (2.1)–(5.18), which match the scan. The words match `pdftotext` up to OCR noise.
  - The confirmed errata are corrected, each with a "1961 printing" footnote, and #6 is left as printed. That now includes #11, the missing parentheses in (4.6), which I read off the page.
  - Candidate #12 (p. 66, "that" for "as") is kept as printed.
  - The scan prints #7's subscript as I_{2n}, and α has a fourth meaning. Both are noted in `pdf-fidelity.md`.
  - Chrome: 528 formulas with no errors, no stray TeX, no broken anchors, 12 footnotes, both figures load.
  - Uncertain readings were kept as the child typeset them: a comma (or semicolon) after "Fatou's lemma" on p. 73, the hyphen in "semi-martingale", and the funding footnote attached at the p. 65 marker. The 1961 volume shows no copyright renewal in the renewals filed 1988–90 (NYPL `cce-renewals` TSVs: no Berkeley Symposium volume, Neyman, Breiman, or any UC Press claimant at all), so it is likely US public domain; Ravi confirms before it publishes. **Part 3 written and rendered, in review.** Three concepts (see Scope moves). Prose checker 7,259/7,259: every hand-written number recomputed, quotes checked against the scan and against Mansuy (2009) for the word's history. Widget checker `check_part3.mjs` 272,214/272,214, in pytest: an exact DP over (heads, switch) gives the average number of upcrossings, and it is checked against brute force over all 4,096 histories of 12 tosses, against Monte Carlo, and against the bound a/(b − a) for every stake and band. A headless-Chrome sweep of 1,232 slider settings is clean, light and dark checked. The open holding stretch is drawn pale, with the thin path line stopped under it: dashes vanished on a jagged path, and a faded stroke over the line read as the boldest mark on the chart. Student review, quiz 13/13 every round; ratings (understanding/ease/want Part 4) 7/5/7, 7/6/7, 8/7/8, 8/6/7, 7/6/7, so the loop stops at the cap on a plateau of 7. What the rounds fixed: the lab now says why most rivals sink while the ratio averages 1 (rare paths far above the panel carry it; exact check: over 90% of the average sits above the panel's top), that the trader buys at once on the 2-to-4 band, and why its 0.43 exceeds Ville's 1/4 (at most a quarter cross, so those who do cross at least 1.7 times; exact 23.9% and 1.80). Also fixed: "can only lower" (a supermartingale cannot raise), "the 60% coin is fair for every strategy" (every game is fair or worse), the loop invariant now holds on entry, Figure 1 rounds 25/16 to 1.563, the section 3 heading now says "if it has a deadline", the stopping time is τ (T meant tails) and the trader's switch is C (H meant heads), "settles" now allows infinity until Fatou rules it out, and the close says only a rule with no deadline that borrows without limit can tilt a fair game. Cut: the Doob history sentence, the R_n aside, the second worked node, the repeated doubling arithmetic, the bold unbounded-stopping theorem (now one paragraph in words), the duplicate closing paragraph; the band-listing detail and Breiman's p. 73 aside went to footnotes. **For Ravi at B:** every reviewer read the one-word closer as a glitch (the words are now "Fair. Games. Keep. Averages. …"; its existence is Ravi's call); the settling paragraph (bands with fraction ends, the third axiom) and the general-game step lean on Part 2 and stay the slowest reads; two reviewers would drop the 2,000-rival simulation as a repeat of the lab. **Part 4** designed (`notes/part4-design.md`). Its favkit functions match the exact reference numbers. For the plug-in learner these are the expected log lead and the median and maximum lead at n = 10 to 10^5. The two-coin learner's expected log lead and median lead match too. The leads on HT, HH and TTH are right. The summed shortfalls equal the expected log lead (3.0956 at 2,000) and tend to ln 2 for the two-coin learner. The prose is not started. Parts 5–6 not started. **(Ten-part numbering, 2026-12-17: that Part 4 is now Part 5, written and rendered and in review; see decision 16.)** |
| 3. Pipelines + Parts 7–9 | not started |
| 4. Ship (render, checks, PR) | not started |
