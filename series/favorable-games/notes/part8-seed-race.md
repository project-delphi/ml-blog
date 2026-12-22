# Seed for Part 8: races, splits, and staking the probabilities

Cut from Part 1 on 2026-12-18 in the clarity pass (`progress.md` decision 18). Part 1 now
teaches the even-money coin only. It had been teaching about ten ideas, against the two or
three that `STYLE.md` allows.

**Where it goes.** The race belongs where the series first needs many bets at once, just
before the data. Part 8 bets on two outcomes (the price goes up or down) against a Market
that quotes a probability, so its first step is "stake the probabilities", and its second is
"you grow by being closer to the truth than the Market". Part 10 needs the whole menu, with
cash and bets that overlap. Teach it slowly there. Ravi decided on 2026-12-16 (decision 7)
that Part 1 is not to be split into two parts, so whether the race gets a part of its own is
Ravi's call at Checkpoint B.

**What is here, verbatim from the earlier draft** (also at `git show
0f729b8b:posts/favorable-games-wealthy-friend/index.qmd`):

1. Breiman's general game: outcomes, bets, odds, splits, (2.4).
2. Proposition 1: every best split pays the same in every outcome.
3. Proposition 2: when the bets do not overlap, stake the probabilities.
4. The Market's probabilities, the Kullback–Leibler divergence, the three-horse race, the cut.
5. Proposition 3: a game is favourable exactly when its best growth rate is positive.
6. Two pieces from the old coin half: Jensen's inequality, and two bettors compared.

Every number in it is still recomputed by `checks/seed_race.py`.

---

## In Breiman's general game a strategy splits the whole fortune over the bets on offer

Picture one such menu, a horse race: three horses, which win with probabilities 0.5, 0.3 and 0.2, and a bookmaker who takes bets on each at its own odds. Breiman's general game covers coins, races and markets at once. The growth rate carries over unchanged, since the fortune still multiplies from one race to the next, and the coin's answer turns out to be a special case of a rule that is easy to remember.

In Breiman's notation the possible outcomes of a play are numbered $1, \dots, s$, and outcome $i$ has probability $p_i$; every play is a fresh run of the same game, independent of the others. In the race, $s = 3$ and $(p_1, p_2, p_3) = (0.5, 0.3, 0.2)$.

There are $r$ bets on offer at every play, and bet $j$ pays if the outcome lands in its set of outcomes $A_j$. In a plain race $A_j = \{j\}$, "horse $j$ wins", though a bookmaker could also offer "horse 1 or horse 2" as one bet. A dollar on bet $j$ returns $o_j$ dollars, stake included, if the outcome lands in $A_j$, and nothing otherwise. These are the bet's **odds**: even money, as on the coin, is odds of 2, and at odds of 1.82 on horse 1, a dollar on it comes back as \$1.82 if it wins. (Bookmakers call these decimal odds; they are not the statistician's odds $p/(1 - p)$.) Breiman assumes the sets together cover every outcome, so spreading your money over all of them keeps some of it alive whatever happens.

At each play you split your *whole* fortune over the bets, in fractions $\boldsymbol\lambda = (\lambda_1, \dots, \lambda_r)$, bold because it is a list,^[Breiman writes $\bar\lambda$. This series keeps the bar for an average over plays.] with every $\lambda_j \ge 0$ and $\lambda_1 + \cdots + \lambda_r = 1$. If the game lets you hold money back, that is one more bet: Breiman models cash as the set of all outcomes at odds 1, a bet that always hands your stake back. A strategy chooses a split for every play, and may choose it in the light of what has happened so far. Breiman writes $\Lambda = (\boldsymbol\lambda_1, \boldsymbol\lambda_2, \dots)$ for the strategy that uses the split $\boldsymbol\lambda_k$ at play $k$: a subscript on a whole split counts plays, as on $S$, $V$ and $W$, while the subscript on a single stake $\lambda_j$ numbers its bet.

Suppose play $k$ uses the split $\boldsymbol\lambda = (\lambda_1, \dots, \lambda_r)$. If its outcome is $i$, every bet whose set contains $i$ pays out, so the play's factor is $V_k = \sum_{j:\, i \in A_j} \lambda_j o_j$, Breiman's (2.2). Once the game is fixed, the mean $\mu_k = \mathbb{E}W_k$ depends on nothing but the split, and it is the growth rate of the split:^[Breiman writes $W(\bar\lambda)$ for this growth rate, and $W$ for its largest value, our $\mu^*$. This series keeps $W$ for the random log factor.]

$$
\mu(\boldsymbol\lambda) = \sum_{i=1}^{s} p_i \log\Bigl(\sum_{j:\, i \in A_j} \lambda_j o_j\Bigr). \tag{2.4}
$$

A strategy that uses the same split $\boldsymbol\lambda$ at every play grows at the rate $\mu(\boldsymbol\lambda)$, just as a coin bettor who stakes $f$ at every toss grows at $\mu(f)$.

The coin fits in two ways. Number heads and tails as outcomes 1 and 2, with chances $p$ and $q$, and offer two bets: heads, $A_1 = \{\text{heads}\}$ at even money, $o_1 = 2$, and cash, $A_2 = \{\text{heads}, \text{tails}\}$ at odds $o_2 = 1$. Staking $f$ on heads is the split $\boldsymbol\lambda = (f, 1 - f)$. Heads lies in both sets, so on heads both bets pay and the factor is $\lambda_1 o_1 + \lambda_2 o_2 = 2f + (1 - f) = 1 + f$; on tails only cash pays, $\lambda_2 o_2 = 1 - f$. So (2.4) gives back the coin's $\mu(f)$, and Part 2 does the same at any odds. At even money the coin can also do without cash. Take $A_1 = \{\text{heads}\}$ and $A_2 = \{\text{tails}\}$, both at odds 2, and split the whole fortune, $\tfrac{1+f}{2}$ on heads and $\tfrac{1-f}{2}$ on tails: on heads the fortune becomes $2 \cdot \tfrac{1+f}{2} = 1 + f$, and on tails $2 \cdot \tfrac{1-f}{2} = 1 - f$, exactly as before. (Equal stakes of $\tfrac{1-f}{2}$ on both sides return $1 - f$ whichever way the coin lands, so they act as cash.)

Breiman's strategy $\Lambda^* = (\boldsymbol\lambda^*, \boldsymbol\lambda^*, \dots)$ uses at every play a split $\boldsymbol\lambda^*$ that makes (2.4) as large as possible, so it grows at the largest rate, $\mu^* = \mu(\boldsymbol\lambda^*)$; on the coin that is $\mu(f^*)$, as before. Write $S^*_n$ for the fortune of $\Lambda^*$ after $n$ plays and $V^*_k$ for its factor at play $k$: the star marks Breiman's best strategy, as a superscript names a bettor. There can be several best splits. Put cash on the coin's menu, and two different splits are both best: 0.6 on heads and 0.4 on tails, or 0.2 on heads and 0.8 in cash. They are the Kelly bet $f = 0.2$ written two ways, and each pays 1.2 on heads and 0.8 on tails. Breiman's Proposition 1 says this is the only way best splits can differ: they all pay the same amount in every outcome, so the fortune of $\Lambda^*$ is the same whichever one you use.

::: {.callout-note collapse="true"}
## Proposition 1: every best split pays the same in every outcome

Suppose $\boldsymbol\lambda^{(1)}$ and $\boldsymbol\lambda^{(2)}$ both reach the maximum $\mu^*$, and pay $a_i$ and $a'_i$ in outcome $i$, with $a_i \ne a'_i$ in some outcome that has $p_i > 0$. Their average $\boldsymbol\lambda = \tfrac12(\boldsymbol\lambda^{(1)} + \boldsymbol\lambda^{(2)})$ is also a split, and since what a split pays in an outcome is a sum of stakes times odds, it pays $\tfrac12(a_i + a'_i)$ in every outcome $i$. The log curve bends downward, so the log of the midpoint of two numbers is at least the midpoint of their logs: $\log \tfrac12(a_i + a'_i) \ge \tfrac12 \log a_i + \tfrac12 \log a'_i$ in every outcome, with equality only when $a_i = a'_i$. (This is Jensen's inequality again, for an even chance of $a_i$ or $a'_i$.) Weighting by $p_i$ and adding,

$$
\mu(\boldsymbol\lambda) > \tfrac12 \mu(\boldsymbol\lambda^{(1)}) + \tfrac12 \mu(\boldsymbol\lambda^{(2)}) = \mu^*,
$$

which is impossible, since $\mu^*$ is the maximum. So $a_i = a'_i$ for every outcome that can happen. This is Breiman's proof, equation (2.5).
:::

(Part 1's old symbol table stood here.)

## When the bets do not overlap, stake the probabilities

In general (2.4) has no formula for its answer. In one common case it does, and the answer is short enough to remember. Breiman's Proposition 2: if the sets $A_1, \dots, A_r$ are disjoint, so that every outcome falls in exactly one of them, then

$$
\lambda^*_j = \pi_j, \quad\text{where } \pi_j = \sum_{i \in A_j} p_i ,
$$

no matter what the odds $o_j$ are. $\pi_j$ is the chance that bet $j$ wins, so the rule is: stake on each bet its chance of winning, whatever it pays. (Cash overlaps every set, so the rule needs a menu without cash.) Breiman calls the proof "a simple computation" and leaves it out, so here it is. In a plain race $\pi_j$ is just $p_j$. When the sets are disjoint, an outcome in $A_j$ multiplies the fortune by $\lambda_j o_j$ alone, so grouping the outcomes of (2.4) by set gives

$$
\mu(\boldsymbol\lambda) = \sum_{j} \pi_j \log(\lambda_j o_j) = \sum_j \pi_j \log o_j \;+\; \sum_j \pi_j \log \lambda_j .
$$

The odds sit entirely in the first sum, which does not depend on $\boldsymbol\lambda$, so the best split is whatever makes the second sum largest. To see that $\lambda_j = \pi_j$ wins, compare any other split with it. Leave out the sets with $\pi_j = 0$, which add nothing to $\mu(\boldsymbol\lambda)$, and use $\log x \le x - 1$ (the line $x - 1$ touches $\log x$ at $x = 1$ with the same slope, and a curve that bends downward stays below its tangent lines):

$$
\sum_j \pi_j \log \lambda_j - \sum_j \pi_j \log \pi_j = \sum_j \pi_j \log\frac{\lambda_j}{\pi_j} \;\le\; \sum_j \pi_j\Bigl(\frac{\lambda_j}{\pi_j} - 1\Bigr) = \sum_j \lambda_j - \sum_j \pi_j \;\le\; 0 .
$$

The last step holds because the stakes on the remaining sets add up to at most 1, while their probabilities add up to exactly 1. Equality needs $\lambda_j = \pi_j$ for each of those sets, and then their stakes add up to exactly 1, which leaves nothing for a set that cannot happen. This step is known as Gibbs' inequality.

On the coin the rule says to stake $p$ on heads and $q$ on tails, a net bet of $p - q$ on heads: the Kelly fraction, reached by a second road. The odds still decide one thing, whether the game is worth playing, through the growth rate of the best split:

$$
\mu^* = \sum_j \pi_j \log(\pi_j o_j).
$$

## Against fair odds, you grow by being closer to the truth than the Market

Breiman assumes the bettor knows the true probabilities. Keep that assumption for a moment, and suppose the Market has its own probabilities $m_1, \dots, m_r$ for the disjoint sets $A_1, \dots, A_r$ and posts *fair* odds by them, $o_j = 1/m_j$: by the Market's reckoning every bet breaks even. Staking the true probabilities $\pi_j$, you collect $\pi_j/m_j$ times your fortune when the outcome lands in $A_j$, so the growth rate is

$$
\mu^* = \sum_j \pi_j \log\frac{\pi_j}{m_j},
$$

a standard measure of how far one set of probabilities is from another, which information theory calls the Kullback–Leibler divergence, or relative entropy [@cover2006]. Gibbs' inequality with $\lambda_j = m_j$ says $\sum_j \pi_j \log m_j \le \sum_j \pi_j \log \pi_j$, so it is zero when the Market is right and positive otherwise.

No real bettor knows the truth. If you stake your own beliefs $\hat \pi_j$ instead, the outcomes still arrive at the true rates $\pi_j$, so the growth rate becomes

$$
\sum_j \pi_j \log\frac{\hat \pi_j}{m_j} \;=\; \underbrace{\sum_j \pi_j \log\frac{\pi_j}{m_j}}_{\text{how far the Market is from the truth}} \;-\; \underbrace{\sum_j \pi_j \log\frac{\pi_j}{\hat \pi_j}}_{\text{how far you are}} .
$$

You grow exactly when your beliefs are closer to the truth than the Market's, measured this way. Disagreeing with the Market is not enough; you have to disagree in the right direction. Part 8 meets this formula again in machine-learning dress. A forecaster's log-loss is minus the log of the probability it gave to what actually happened, the score most classifiers are trained to lower, and the growth rate is the Market's average log-loss minus yours.

Back to the three-horse race. The Market's probabilities are $(m_1, m_2, m_3) = (0.55, 0.30, 0.15)$, so horse 1 is the favourite, horse 3 the outsider, and the fair odds are $(1.82, 3.33, 6.67)$. The true chances are still $(\pi_1, \pi_2, \pi_3) = (0.5, 0.3, 0.2)$, and you know them: the Market underrates the outsider. Proposition 2 says to stake 50%, 30% and 20%. If the favourite wins you collect $0.5 \times 1.82 = 0.91$ of your fortune, if horse 2 wins $0.3 \times 3.33 = 1.00$, and if the outsider wins $0.2 \times 6.67 = 1.33$. You *lose* money when the favourite wins, the most likely result, and gain when the outsider does. The growth rate is

$$
0.5 \log 0.909 + 0.3 \log 1 + 0.2 \log 1.333 = -0.04766 + 0 + 0.05754 = 0.00988,
$$

about 0.0099 per race. That is small, but it compounds: a hundred races multiply a typical fortune by about $e^{100 \times 0.0099} \approx 2.7$.

Now let the Market take a 5% cut: it pays only $1/1.05$ of what it owes, so it divides its fair odds by 1.05, to about $(1.73, 3.17, 6.35)$, and the menu is still just the three horses, with no cash. Proposition 2 says the best split does not change. A general solver for (2.4), which knows nothing of Proposition 2, agrees; the [series code](https://github.com/project-delphi/ml-blog/tree/main/series/favorable-games) has one in each language.

::: {.panel-tabset}
### Python

```{python}
#| code-fold: false
import numpy as np
from favgames import kelly as K

P = np.array([0.5, 0.3, 0.2])  # the true chances, which you know
m = np.array([0.55, 0.30, 0.15])  # the Market's probabilities
for cut in (1.00, 1.05):
    odds = 1 / (cut * m)  # the Market's odds, after its cut
    # One row per possible winner, one column per bet: an entry is what a dollar
    # on that bet is worth if that horse wins. Bets on single horses: a diagonal.
    M = np.diag(odds)
    lam, growth = K.solve(P, M)  # the split that makes (2.4) largest
    stakes = " ".join(f"{x:.4f}" for x in lam)
    print(f"cut {cut - 1:.0%}: stakes {stakes}, growth per race {growth:+.4f}")
```

### R

```{python}
#| echo: false
#| output: asis
r_race = rbridge.show("""
source("R/kelly.R")
P <- c(0.5, 0.3, 0.2)        # the true chances, which you know
m <- c(0.55, 0.30, 0.15)     # the Market's probabilities
for (cut in c(1.00, 1.05)) {
  odds <- 1 / (cut * m)      # the Market's odds, after its cut
  M <- diag(odds)            # one row per winner, one column per bet
  sol <- solve_kelly(P, M)   # the split that makes (2.4) largest
  stakes <- paste(sprintf("%.4f", sol$lambda), collapse = " ")
  cat(sprintf("cut %.0f%%: stakes %s, growth per race %+.4f\\n",
              100 * (cut - 1), stakes, sol$growth))
}
""")
```
:::

The split stays at 50%, 30% and 20%. The growth rate does not: dividing all the odds by 1.05 divides the race's factor $V_k$ by 1.05 whichever horse wins, which subtracts $\log 1.05 = 0.0488$ from the growth rate, leaving $0.0099 - 0.0488 = -0.0389$ per race. Since even the best split now shrinks the fortune, every split does. On a coin with cash on the menu, Part 2 finds that a cut only shrinks the bet, because money kept in your pocket pays no cut; this menu has no cash, so every dollar pays it.

## A game is favourable exactly when its best growth rate is positive

The same race grows your fortune at fair odds and shrinks it after the cut. Breiman makes the distinction exact. He calls a game *favourable* if some strategy makes the fortune tend to infinity with probability 1: not just reach new highs now and then, but in the end stay above any level you name. When every dollar must be bet, a positive expected payoff is not enough for that: after the cut, the outsider still returns $0.2 \times 6.35 = 1.27$ per dollar on average, yet no split of the whole fortune over the three horses grows it. Everything on the outsider is the all-in plan again, ruined the first time it loses, and any spread also backs horses that return only 0.87 and 0.95 per dollar. (With cash on the menu, a small stake on the outsider and the rest in cash would grow it; Part 10 finds the best split of that kind.) His Proposition 3 says

$$
\text{the game is favourable} \iff \mu^* > 0 .
$$

One direction is the law of large numbers again. If $\mu^* > 0$, then with probability 1 the growth per play so far of $\Lambda^*$, $\frac1n \log(S^*_n/S_0)$, settles at $\mu^* > 0$, so $\log(S^*_n/S_0)$ tends to infinity, and so does $S^*_n$.

The other direction is harder, because it is about *every* strategy, including ones that change their bets as they go. Breiman borrows a result from later in his paper, which Part 4 proves: whatever strategy you use, your fortune divided by the fortune of $\Lambda^*$, $S_n/S^*_n$, settles down to a finite limit, with probability 1. So if $\Lambda^*$'s fortune does not tend to infinity, no strategy's does. When $\mu^* < 0$, the fortune of $\Lambda^*$ goes to zero, by the law of large numbers once more. When $\mu^* = 0$, it either never moves (if the best split pays exactly 1 whatever happens) or keeps falling back below where it started, which takes one more tool to prove: the law of the iterated logarithm, a sharper cousin of the law of large numbers.

---

### From the coin half: Jensen's inequality

The same example shows why the expected value misleads. One toss multiplies the expected fortune by $\mathbb{E}V_k = 1 + f(p - q) = 1.02$, but the typical fortune grows by $e^{\mu(0.1)} = e^{0.015} \approx 1.015$ a toss. The typical growth is the smaller of the two, and it always is. Gaining 10% and then losing 10% leaves you at $1.1 \times 0.9 = 0.99$ of where you started, although the two moves average to zero: ups and downs cost you more than their average suggests. In symbols, $\mu_k = \mathbb{E}\log V_k \le \log \mathbb{E}V_k$, with equality only when $V_k$ never varies. This is Jensen's inequality, and it says the spread of the outcomes drags the growth you live through below the growth of the expected fortune.

::: {.callout-note collapse="true"}
## Why the average of the log is at most the log of the average

The slope of $\log x$ is $1/x$, which falls as $x$ grows, so the curve bends downward and lies below each of its tangent lines. The tangent at a point $x_0 > 0$ says that for every $x > 0$,

$$
\log x \le \log x_0 + \frac{x - x_0}{x_0}.
$$

To check it, the gap $d(x) = \log x_0 + (x - x_0)/x_0 - \log x$ has slope $1/x_0 - 1/x$, negative for $x < x_0$ and positive for $x > x_0$, so $d$ is smallest at $x = x_0$, where it is 0.

Put $x = V_k$ and $x_0 = \mathbb{E}V_k$ and take expected values:

$$
\mathbb{E}\log V_k \le \log \mathbb{E}V_k + \frac{\mathbb{E}V_k - \mathbb{E}V_k}{\mathbb{E}V_k} = \log \mathbb{E}V_k .
$$

Equality needs $\log V_k$ to sit on the tangent line with probability 1, which happens only when $V_k = \mathbb{E}V_k$ every time.
:::

### From the coin half: two bettors compared

Two bettors who start with the same fortune $S_0$ show why this number matters. Call them A and B, and let a superscript name the bettor: $S^A_n$ is A's fortune after $n$ plays, and $S^B_n$ is B's. Here and in later parts, a subscript on $S$, $V$ or $W$ counts plays, and a superscript names a bettor. Dividing the log of the ratio of their fortunes by $n$ gives the difference of their growths per play so far,

$$
\frac{1}{n}\log\frac{S^A_n}{S^B_n} = \bar W^A_n - \bar W^B_n .
$$

If each repeats one bet, the difference settles at the difference of their growth rates. If A's growth rate is the larger, the log of the ratio of their fortunes grows in proportion to $n$, without limit, and so does the ratio. Over many plays, the growth rate is the number that decides who ends up richer.
