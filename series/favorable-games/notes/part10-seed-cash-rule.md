# Seed for Part 10: overlapping bets, cash, and the rule behind the solver

**Notation predates progress.md decision 9 (2026-12-17).** Before reuse: W becomes μ (μ(**λ**), μ^*), the split λ̄ becomes bold **λ**, Proposition 1's a_i ≠ b_i becomes a_i ≠ a'_i, and the letters c (here the cash fraction; in Part 1 the Market's cut) and b (here the cash bar) need new names, since Part 1 now uses c for the cut and o for odds. The R field is sol$growth, not sol$W.

Cut from Part 1's draft on 2026-12-16 after two student-review rounds: both reviewers found
it a fourth idea with its own worked example (STYLE.md's concept budget), and Part 10 already
solves (2.4) for stock, options and T-bills. Reuse it there as the warm-up: a house cut sinks
betting everything, cash rescues it, and the best split backs horse 2 (returns 0.952 per
dollar) because the rule is w_j = max(P_j o_j, b). Numbers are checked by the Part 1 prose
check in the session scratchpad; re-derive them with favgames.kelly.solve before reuse.

The draft text, verbatim:

Add cash to the menu, and the best split stops being unique. Holding a fraction $c$ in cash is the same as staking $c\, m_j$ on every horse, because those stakes return $c\, m_j \times 1/m_j = c$ whichever horse wins. So you can trade part of your bets for cash in that pattern and the payouts stay where they were, for any $c$ up to 0.909, where the stake on the favourite runs out:

```{python}
#| label: tbl-cash
#| tbl-cap: "Three best splits against the Market's fair odds. Holding c in cash replaces the stakes c·m on the horses, so the stakes change while the payout in every outcome stays put, as Proposition 1 says it must."
rows = []
for c in (0.0, 0.5, 0.9):
    stakes = P - c * m
    payout = stakes * fair + c
    rows.append(
        [f"{c:.1f}", *(f"{s:.3f}" for s in stakes), *(f"{v:.3f}" for v in payout)]
    )
cols = ["cash", "on horse 1", "on horse 2", "on horse 3"]
cols += ["fortune if 1 wins", "if 2 wins", "if 3 wins"]
Markdown(R.md_table_text(pd.DataFrame(rows, columns=cols)))
```

Breiman's Proposition 1 says this is no accident: there can be several best splits, but they all pay the same amount in every outcome. So the fortune of $\Lambda^*$ is the same whichever best split you use, and later parts can compare other strategies with it.

::: {.callout-note collapse="true"}
## Proposition 1: every best split pays the same in every outcome

Suppose $\bar\lambda^{(1)}$ and $\bar\lambda^{(2)}$ both reach the maximum $W^*$ but pay different amounts $a_i \ne b_i$ in some outcome $i$ with $p_i > 0$. Their average $\bar\lambda = \tfrac12(\bar\lambda^{(1)} + \bar\lambda^{(2)})$ is also a split, and it pays $\tfrac12(a_i + b_i)$ in outcome $i$. Because $\log$ curves strictly downward, $\log \tfrac12(a + b) \ge \tfrac12 \log a + \tfrac12 \log b$, with strict inequality when $a \ne b$. Averaging over outcomes,

$$
W(\bar\lambda) > \tfrac12 W(\bar\lambda^{(1)}) + \tfrac12 W(\bar\lambda^{(2)}) = W^*,
$$

which is impossible, since $W^*$ is the maximum. So $a_i = b_i$ for every outcome that can happen. This is Breiman's proof, equation (2.5).
:::

## A house cut can make betting everything a losing game, and cash rescues it

Real markets take a cut. Say the Market pays only $1/1.05$ of its fair odds, so the odds become $o_j = 1/(1.05\, m_j)$, about $(1.73, 3.17, 6.35)$. Proposition 2 still says to stake 50%, 30% and 20%, since the odds have no say in the split. But every payout is divided by 1.05, so the growth rate drops by $\log 1.05 = 0.0488$, to $0.0099 - 0.0488 = -0.0389$ per race. If you must bet everything, this race is a losing game.

Cash changes that, because you no longer have to bet everything. With cash on the menu the bets overlap, Proposition 2 no longer applies, and there is no general formula, so we solve (2.4) numerically. The [series code](https://github.com/project-delphi/ml-blog/tree/main/series/favorable-games) does it in both languages. The Python package `favgames` walks toward the peak with Thomas Cover's multiplicative update [@cover1984], which scales each stake by how much an extra dollar on it would add to the growth rate, then polishes the answer with a general-purpose optimiser from SciPy; the R version uses Cover's update alone.

::: {.panel-tabset}
### Python

```{python}
#| code-fold: false
p_true = np.array([0.5, 0.3, 0.2])  # the true chances, which you know
m_market = np.array([0.55, 0.30, 0.15])  # the Market's
o = 1 / (1.05 * m_market)  # its odds after a 5% cut
# One row per possible winner, one column per bet: a dollar on horse 1, 2 or 3,
# or a dollar kept in cash. Each entry is what that dollar is worth if that horse wins.
M = np.array(
    [
        [o[0], 0, 0, 1],
        [0, o[1], 0, 1],
        [0, 0, o[2], 1],
    ]
)
lam, W = K.solve(p_true, M)  # the split that maximises sum_i p_i log((M @ lam)_i)
print("stakes on horses 1-3, then cash:", np.round(lam, 4))
print(f"growth per race: {W:.4f}")
```

### R

```{python}
#| echo: false
#| output: asis
r_race = rbridge.show("""
source("R/kelly.R")
p <- c(0.5, 0.3, 0.2)          # the true chances, which you know
m <- c(0.55, 0.30, 0.15)       # the Market's
o <- 1 / (1.05 * m)            # its odds after a 5% cut
# One row per possible winner, one column per bet: horse 1, 2, 3, then cash
M <- rbind(c(o[1], 0, 0, 1),
           c(0, o[2], 0, 1),
           c(0, 0, o[3], 1))
sol <- solve_kelly(p, M)       # Cover's multiplicative update
cat("stakes on horses 1-3, then cash:", round(sol$lambda, 4), "\\n")
cat(sprintf("growth per race: %.4f\\n", sol$W))
""")
```
:::

Keep `{python} R.pct(lam_cut[3], 1)` of the fortune in cash, put `{python} R.pct(lam_cut[2], 2)` on the outsider and `{python} R.pct(lam_cut[1], 2)` on horse 2, and the growth rate climbs back above zero, to `{python} R.f(W_cut, 4)` per race. The bet on the outsider makes sense: it returns $0.2 \times 6.35 = 1.27$ per dollar on average. The bet on horse 2 is the surprise, because on its own it returns only $0.3 \times 3.17 = 0.95$ per dollar and loses money. The solver backs it anyway because of *when* it pays: if horse 2 wins, the outsider has lost and you are left with little more than your cash, and the log scale counts an extra dollar for more when you have fewer of them. The exact rule, proved in the box below, is short: a horse gets a stake when its return per dollar beats the cash you would otherwise be left with, here 0.948. Horse 2's 0.952 just clears that bar; horse 1's 0.866 does not. Breiman saw this coming: the best strategy "is also, in general, a policy of diversification involving the placing of bets on many of the $A_j$ rather than the single one with the largest expected return".

::: {.callout-note collapse="true"}
## Why the rule holds: back a horse while it beats your cash

Write $b$ for the fraction kept in cash and $w_i$ for what the whole fortune, 1 at the start, becomes if horse $i$ wins. At the best split,

$$
w_j = \max(P_j o_j,\; b) \quad\text{for every horse } j .
$$

$P_j o_j$ is what a dollar on horse $j$ returns on average, so both sides are amounts per dollar of starting fortune. A horse gets a stake exactly when $P_j o_j$ beats the cash, and the stake lifts the fortune in that result up to $P_j o_j$ and no further.

Here is why. Every bet that holds money must add the same amount to the growth rate per extra dollar, or moving a little money from the weaker bet to the stronger one would raise it. Call that amount $\nu$. Now imagine adding $\varepsilon$ to the whole fortune, spread over the bets in proportion to their size. Every result's fortune grows by the factor $1 + \varepsilon$, so the growth rate rises by $\log(1 + \varepsilon) \approx \varepsilon$; counted bet by bet, it rises by $\nu\varepsilon$. So $\nu = 1$.

Cash holds money, so an extra dollar of cash adds 1 to the growth rate. That dollar raises every $w_i$ by 1, and the slope of $\log w$ is $1/w$, so this says $\sum_i P_i / w_i = 1$. Now move $\varepsilon$ from cash onto horse $j$. The fortune rises by $\varepsilon(o_j - 1)$ if $j$ wins and falls by $\varepsilon$ otherwise, so the growth rate changes by about

$$
\varepsilon\Bigl(\frac{P_j(o_j - 1)}{w_j} - \sum_{i \ne j} \frac{P_i}{w_i}\Bigr) = \varepsilon\Bigl(\frac{P_j o_j}{w_j} - \sum_i \frac{P_i}{w_i}\Bigr) = \varepsilon\Bigl(\frac{P_j o_j}{w_j} - 1\Bigr).
$$

If horse $j$ holds money, this must be zero, so $w_j = P_j o_j$, and $P_j o_j \ge b$ because the fortune in that result includes the cash. If horse $j$ holds none, only the cash pays when it wins, so $w_j = b$, and the move must not help: $P_j o_j \le b$. Either way $w_j = \max(P_j o_j, b)$.

To use the rule, guess which horses get a stake, solve $\sum_i P_i / w_i = 1$ for $b$, and check the guess. Guess horses 2 and 3: then $0.5/b + 0.3/0.9524 + 0.2/1.2698 = 1$ gives $b = 0.9479$, and indeed horse 1's 0.8658 falls below it while 0.9524 and 1.2698 clear it. The stakes follow: $(0.9524 - 0.9479)/3.175 = 0.0014$ on horse 2 and $(1.2698 - 0.9479)/6.349 = 0.0507$ on the outsider, the solver's answer.
:::
