# Seed for a standalone post: Fatou's lemma from the axioms of probability

Cut from Part 3 on 2026-12-18 in the clarity pass (`progress.md` decision 18). Part 3 used to
prove Fatou's lemma the textbook way: long-run lows, averages built from staircases, growing
events, the monotone convergence theorem, then the lemma. That is a second post. The series
reader needs three ideas from Part 3: a mean can escape, it cannot come from nowhere when
there is a floor, and every bet is fair when it is measured against Kelly.

**What Part 3 does now.** It shows the escape on the crowd of all-in gamblers from Part 1, and
the gain on the doubling system. It proves the lemma in a box with a cap (about 300 words),
for quantities that settle down. That is all that Theorem 2 needs.

**Where this could go.** A standalone post, "Fatou's lemma from the axioms", linked from Part 3.
The old text is at `git show 0f729b8b:posts/favorable-games-fatou/index.qmd`, with the old lab
(escaping bump, sliding block, bump below zero). Its widget functions `blockStep`, `seqValue`,
`seqPath` and `fatouTiles` are in `widgets/favkit.js` at the same commit, and their checks are
in `widgets/check_part3.mjs` there.

**What later parts used from here, and what they use now:**

- the chance of a growing sequence of events (Part 4's Ville bound): Part 4 says it in place;
- the monotone convergence theorem (Part 4's count of swings, Part 6's race time): each says in
  a sentence what it needs, "a quantity that only climbs loses nothing on the way";
- the general game's bound on one play (Part 4): Breiman's (4.4) to (4.6) below. The series
  needs only a bet that is won or lost, at any odds, and Part 3 does that in four lines.

**What is here, verbatim from the earlier draft:**

1. The escaping bump on the interval (0, 1), and the grid that cannot see it.
2. The long-run low and high of a sequence, and Fatou's lemma in full.
3. The proof: averages from the axioms, growing events, monotone convergence.
4. Breiman's proof that one play of a general game multiplies the ratio by at most 1 on average.

---

## The average can escape on ever rarer events

The all-in ratio keeps its average at 1 by piling more and more value onto less and less probability: $(5/3)^n$ on a chance of $0.6^n$. Strip away the coin and the same trick fits in one line.

Pick a point $u$ at random from the numbers strictly between 0 and 1, every point equally likely, so that the chance $u$ lands in a stretch of the interval is the length of the stretch. A random quantity is then a rule that turns $u$ into a number, and its average is the area under its graph. Now define, for each step $n = 1, 2, 3, \dots$,

$$
X_n(u) = \begin{cases} n & \text{if } u < 1/n, \\ 0 & \text{otherwise.} \end{cases}
$$

$X_n$ is a bump of height $n$ over the stretch from 0 to $1/n$, so its average is $n \times 1/n = 1$ at every step. Now fix a point $u$ and follow it. Once $n$ reaches $1/u$, the bump lies entirely to the left of $u$, and $X_n(u) = 0$ from then on. At $u = 0.3$ the values are 1, 2, 3, and then 0 for ever after. Every point ends at 0, so the limit is 0 everywhere and its average is 0, while the averages along the way are all 1 (@fig-bump).

```{python}
#| label: fig-bump
#| fig-cap: "The escaping bump $X_n$ at steps 1, 2, 4, 8 and 16. Every rectangle has area 1."
fig, ax = plt.subplots(figsize=(7, 3.2))
for n, col in zip((1, 2, 4, 8, 16), fp.SERIES):
    ax.fill_between([0, 1 / n], 0, n, color=col, alpha=0.10, lw=0)
    ax.plot([0, 1 / n, 1 / n, 1], [n, n, 0, 0], color=col, lw=1.8)
    left = (
        n == 4
    )  # this label sits left of its corner, clear of the dotted line at u = 0.3
    ax.annotate(
        f"$n = {n}$",
        (1 / n, n),
        xytext=(-5 if left else 5, -2),
        textcoords="offset points",
        ha="right" if left else "left",
        va="top",
        color=col,
    )
ax.axvline(0.3, color=fp.MUTED, lw=1, ls=":")
ax.text(
    0.31, 9, "at $u = 0.3$ the bump\nhas passed by $n = 4$", color=fp.MUTED, va="center"
)
ax.set_xlim(0, 1)
ax.set_ylim(0, 17)
ax.set_xlabel("the random point $u$")
ax.set_ylabel("$X_n(u)$")
fig.tight_layout()
plt.show()
```

Where did the average go? It rides on the stretch from 0 to $1/n$, which shrinks toward the left end while the bump grows taller. Every point is left behind sooner or later, so none of the average survives into the limit.

The all-in ratio is a bump of the same kind. Read the coin tosses off $u$ by cutting the interval 60:40 again and again. The first toss is heads if $u < 0.6$. The second cuts whichever piece $u$ landed in, 60:40 again, so the first two tosses are HH, HT, TH or TT as $u$ falls below 0.36, between 0.36 and 0.6, between 0.6 and 0.84, or above 0.84. Each toss lands heads with chance 0.6 whatever came before, just as the real coin does, and the first $n$ tosses are all heads exactly when $u < 0.6^n$. So the ratio is $(5/3)^n$ over the stretch from 0 to $0.6^n$ and 0 elsewhere: a bump of area 1 that narrows and climbs faster than $X_n$.

Escaping averages are easy to miss on a computer. Average $X_n$ over 10,000 evenly spaced points:

::: {.panel-tabset}
### Python

```{python}
#| code-fold: false
import numpy as np

N = 10_000
u = (np.arange(N) + 0.5) / N  # evenly spaced points in (0, 1)
for n in (10, 100, 1_000, 10_000, 100_000, 1_000_000):
    X = np.where(u < 1 / n, n, 0)  # the escaping bump at step n
    inside = np.count_nonzero(X)  # grid points under the bump
    print(f"n = {n:>9,}: average {X.mean():.3f}, points under the bump {inside:>5}")
```

### R

```{python}
#| echo: false
#| output: asis
r_grid = rbridge.show("""
N <- 10000
u <- (seq_len(N) - 0.5) / N  # evenly spaced points in (0, 1)
for (n in c(10, 100, 1000, 10000, 1e5, 1e6)) {
  X <- ifelse(u < 1 / n, n, 0)  # the escaping bump at step n
  inside <- sum(X > 0)          # grid points under the bump
  cat(sprintf("n = %9s: average %.3f, points under the bump %5d\\n",
              formatC(n, format = "d", big.mark = ","), mean(X), inside))
}
""")
```
:::

The first four rows come out right only because each $n$ divides 10,000. At $n = 7{,}000$ the grid reports 0.7, and at $n = 15{,}000$ it reports 1.5. From $n = 100{,}000$ on, the bump is narrower than the gap between 0 and the first grid point, so it slips through: the grid average drops to 0 while the true average stays 1. A simulation of any fixed number of gamblers has the same blind spot.

## A sequence with no limit still has a long-run low and a long-run high

Some sequences never settle: 1, −1, 1, −1, … hops for ever. Yet even a hopping sequence keeps returning toward a floor and a ceiling, and those two levels always exist, once $+\infty$ and $-\infty$ count as levels. They are the language Fatou's lemma is stated in.

Take a sequence of numbers $x_1, x_2, x_3, \dots$. For each step $n$, look at the *tail* $x_n, x_{n+1}, x_{n+2}, \dots$ and record its low: the highest floor under the tail, that is, the largest number that every term of the tail is at or above. The tail need not reach its low: $1, \tfrac12, \tfrac13, \dots$ has low 0 from every step, a value no term takes. A tail with no floor at all, such as $-1, -2, -3, \dots$, has low $-\infty$.

Moving from step $n$ to step $n + 1$ drops a term from the tail, and dropping a term can only raise the low or leave it alone. So the lows only rise, and a sequence that only rises always settles, if we allow $+\infty$ and $-\infty$ as values. That limit is the **long-run low**. In the same way the tail highs only fall, and their limit is the **long-run high**. Writing $\inf$ and $\sup$ for the low and the high of a set of numbers, the two are written $\liminf$ and $\limsup$:

$$
\liminf_{n} x_n = \lim_{n\to\infty} \Bigl(\inf_{k \ge n} x_k\Bigr), \qquad \limsup_{n} x_n = \lim_{n\to\infty} \Bigl(\sup_{k \ge n} x_k\Bigr).
$$

@fig-liminf shows both for a sequence that hops between positive and negative values.

```{python}
#| label: fig-liminf
#| fig-cap: "The sequence $x_n = (-1)^n(1 + 3/n)$ hops between positive and negative values, so it has no limit. The highest value from step $n$ on falls toward 1 and the lowest rises toward −1: the long-run high is 1 and the long-run low is −1."
K = 40
k = np.arange(1, K + 1)
x = (-1.0) ** k * (1 + 3 / k)
# The low of the tail from step n is its first odd-numbered term, -(1 + 3/j), and the
# high is its first even-numbered term, 1 + 3/j: the terms of each sign close in on 1.
first_odd = np.where(k % 2 == 1, k, k + 1)
first_even = np.where(k % 2 == 0, k, k + 1)
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.axhline(1, color=fp.PURPLE, lw=1, ls="--")
ax.axhline(-1, color=fp.AMBER, lw=1, ls="--")
ax.step(
    k,
    1 + 3 / first_even,
    where="post",
    color=fp.PURPLE,
    lw=2,
    label="highest value from step $n$ on",
)
ax.step(
    k,
    -(1 + 3 / first_odd),
    where="post",
    color=fp.AMBER,
    lw=2,
    label="lowest value from step $n$ on",
)
ax.plot(k, x, color=fp.INK, lw=0.6, alpha=0.35)  # the hops between signs
ax.plot(k, x, "o", color=fp.INK, ms=3.5, label="the sequence $x_n$")
halo = dict(
    facecolor="white", edgecolor="none", pad=1.5
)  # keeps the labels clear of the hop lines
ax.text(K, 0.85, "long-run high, 1", va="top", ha="right", color=fp.PURPLE, bbox=halo)
ax.text(
    K, -0.85, "long-run low, −1", va="bottom", ha="right", color=fp.AMBER, bbox=halo
)
ax.set_xlim(0, K + 1)
ax.set_xlabel("step $n$")
ax.legend(loc="upper right", ncol=3, bbox_to_anchor=(1, 1.14))
fig.tight_layout()
plt.show()
```

A sequence settles at a limit exactly when its long-run low and long-run high agree.^[If it settles at $x$, then for any margin you choose, every term from some step on lies within that margin of $x$, and so do the tail lows and highs from that step on, so both long-run values are $x$. Conversely, each term $x_n$ lies between the low and the high of its own tail, so when those two close in on one value, $x_n$ is squeezed to it.] The hopping sequence has low −1 and high 1, so it has no limit.

For a sequence of random quantities $X_1, X_2, \dots$, take the long-run low separately at each point $u$. The result, $\liminf_n X_n$, is a random quantity in its own right, and it exists at every point, whether or not the sequence settles there. For the escaping bump it is 0 everywhere. Fatou's lemma compares its average with the long-run low of the averages $\mathbb{E}X_n$.

## When nothing goes negative, a limit can lose average but never gain it

With long-run lows in hand, the rule takes one line. **Fatou's lemma**: if $X_n \ge 0$ at every point and every step, then

$$
\mathbb{E}\Bigl[\liminf_{n} X_n\Bigr] \;\le\; \liminf_{n}\, \mathbb{E} X_n .
$$

The left side takes the long-run low at each point and then averages; the right side averages at each step and then takes the long-run low. When the $X_n$ settle to a limit $X$, the left side is just $\mathbb{E}X$, and the lemma says the limit's average is at most the long-run low of the averages along the way. The escaping bump makes the inequality strict, 0 against 1.

The proof of Fatou's lemma replaces each $X_n$ by the low of its tail, $Y_n = \inf_{k \ge n} X_k$, taken point by point. Three facts finish it.

1. The $Y_n$ only rise, and they rise to $\liminf_n X_n$: that is the definition of the long-run low.
2. $Y_n \le X_k$ for every $k \ge n$, so $\mathbb{E}Y_n \le \mathbb{E}X_k$ for every $k \ge n$, since a smaller quantity has a smaller average. A number at or below every $\mathbb{E}X_k$ with $k \ge n$ is at or below their low, so $\mathbb{E}Y_n \le \inf_{k \ge n} \mathbb{E}X_k$.
3. The $Y_n$ are $\ge 0$ and only rise, so their averages rise to the average of their limit: $\mathbb{E}Y_n \to \mathbb{E}[\liminf_n X_n]$.

Now let $n$ grow in the inequality of fact 2. By fact 3 the left side tends to $\mathbb{E}[\liminf_n X_n]$, and the right side tends to $\liminf_n \mathbb{E}X_n$ by the definition of the long-run low, which proves the lemma.

Fact 3 is the step that needs $X_n \ge 0$, and its proof reaches down to the axioms of probability.

## When a sequence rises from a floor at 0, its limit neither loses nor gains average

Fact 3 asks for a sequence that only rises. Such a sequence cannot play the escaping bump's trick of climbing at a point and then dropping to 0: it never drops below a value it has reached, so its limit cannot lose average. Without a floor, its limit can still gain average. The tail lows of the bump below zero rise to 0 at every point, yet each of them has average $-\infty$: near 0 the lowest value still to come at $u$ is about $-1/u$ (at $u = 0.01$ it is $-99$, reached at step 99), and the area under $1/u$ near 0 is infinite. Add a floor at 0 and the limit can neither lose nor gain, which is the **monotone convergence theorem**: if $0 \le X_1 \le X_2 \le \cdots$ at every point, and $X$ is their limit, then $\mathbb{E}X_n$ rises to $\mathbb{E}X$.

Its proof needs a definition of average that works for limits, and the areas of calculus do not: a rising sequence of quantities with areas can rise to one without an area, such as the rule that is 1 at every fraction $a/b$ and 0 elsewhere. Probability builds its averages from its axioms instead. They agree with areas wherever calculus finds one, and the theorem follows from them.

::: {.callout-note collapse="true"}
## What an average is, built from the axioms

**The axioms.** The axioms of probability say three things about the chance $\mathbb{P}(A)$ of an event $A$: it is at least 0; the chance that something happens is 1; and the chances of a sequence of events, no two of which can happen together, add up, even when the sequence is infinite:

$$
\mathbb{P}(A_1 \text{ or } A_2 \text{ or } \cdots) = \mathbb{P}(A_1) + \mathbb{P}(A_2) + \cdots .
$$

On the interval, the third axiom says that the lengths of a sequence of stretches that do not overlap add up, even an infinite sequence. Only sequences count, and that matters. Every single point has length 0, so if the axiom applied to all the points of an interval at once, the interval's length would add up to 0. It does not apply, because those points are too many to list as a sequence (Cantor's diagonal argument). The fractions can be listed, so together they have length 0.

**Averages.** For a quantity with finitely many values the average is the familiar weighted sum,

$$
\mathbb{E}X = \sum_v v\, \mathbb{P}(X = v).
$$

Calculus measures other averages on the interval as areas, with thin upright strips standing on the $u$-axis. But strips fail on some limits. List the fractions between 0 and 1 one after another, and let $F_n$ be 1 at the first $n$ of them and 0 elsewhere. Each $F_n$ has area 0, and they rise to the rule $F$ that is 1 at every fraction and 0 elsewhere. Strips cannot measure $F$: every strip, however thin, contains points of both kinds, so the strip method gives no single answer. Probability slices the other axis instead, the values. For a quantity $X \ge 0$ and each $k = 1, 2, 3, \dots$, round $X$ down to a multiple of $1/2^k$ and cap it at $k$:

$$
s_k(X) = \min\Bigl(k,\; \frac{\lfloor 2^k X \rfloor}{2^k}\Bigr).
$$

This *staircase* takes finitely many values, so its average is a finite weighted sum.^[A careful course adds one condition here: a random quantity must be *measurable*, a rule tame enough that events such as "$X \ge c$" have probabilities. Tail lows, limits and staircases of measurable rules are measurable, so the proofs in this part go through unchanged; @williams1991 sets out the bookkeeping in full.] Going from $k$ to $k + 1$ halves the step and raises the cap, which can only raise the staircase, and at every point the staircases climb to $X$. So their averages rise, and the average of $X$ is defined as their limit:

$$
\mathbb{E}X = \lim_{k\to\infty} \mathbb{E}\,s_k(X),
$$

which may be $+\infty$. @fig-staircase fills $X(u) = -\log u$, whose area is 1, this way. The rule $F$ is its own staircase, and its average is 0, because the fractions form a sequence of single points, each of length 0. A quantity that can go negative is split into its parts above and below zero, and its average is the difference of their averages, when they are not both infinite.

```{python}
#| label: fig-staircase
#| fig-cap: "The first three staircases under $X(u) = -\\log u$, whose area, and so whose average, is 1. Each staircase contains the one before it. Their areas, 0.49, 0.76 and 0.89, climb toward 1; the next three are 0.95, 0.98 and 0.99."
def staircase(xv, kk):
    return np.minimum(kk, np.floor(2**kk * xv) / 2**kk)


def staircase_area(kk):
    # P(X >= c) = exp(-c), so the average of s_k is the sum of 2^-k exp(-j / 2^k) over its steps
    j = np.arange(1, kk * 2**kk + 1)
    return float(np.sum(2.0**-kk * np.exp(-j / 2**kk)))


u = np.concatenate([np.geomspace(1e-6, 0.05, 4000), np.linspace(0.05, 1, 8000)[1:]])
X = -np.log(u)
fig, ax = plt.subplots(figsize=(7, 3.4))
below = np.zeros_like(u)
for kk, alpha in ((1, 0.45), (2, 0.28), (3, 0.14)):
    s = staircase(X, kk)
    ax.fill_between(u, below, s, color=fp.PURPLE, alpha=alpha, lw=0)
    ax.plot(u, s, color=fp.PURPLE, lw=1, alpha=0.8)
    ax.plot(
        [],
        [],
        color=fp.PURPLE,
        alpha=alpha + 0.2,
        lw=8,
        label=f"staircase $k = {kk}$: area {staircase_area(kk):.2f}",
    )
    below = s
ax.plot(u, X, color=fp.INK, lw=2, label=r"$X(u) = -\log u$: area 1")
ax.set_xlim(0, 1)
ax.set_ylim(0, 4.2)
ax.set_xlabel("the random point $u$")
ax.legend(loc="upper right")
fig.tight_layout()
plt.show()
```
:::

::: {.callout-note collapse="true"}
## The monotone convergence theorem, proved

**Growing events.** If each of the events $A_1, A_2, \dots$ contains the one before, and $A$ is the event that at least one of them happens, then $\mathbb{P}(A_n) \to \mathbb{P}(A)$. To see it, split $A$ into pieces that do not overlap: $A_1$, then $A_2$ without $A_1$, then $A_3$ without $A_2$, and so on. The third axiom says $\mathbb{P}(A)$ is the sum of the chances of the pieces, and the first $n$ pieces make up $A_n$, so the partial sums of that series are the $\mathbb{P}(A_n)$, and they tend to $\mathbb{P}(A)$.

**Two facts about averages.** (a) A smaller quantity has a smaller average. If $U \le Z$ and both take finitely many values, split by pairs of values: on the event "$U = a$ and $Z = b$" we have $a \le b$, so

$$
\mathbb{E}U = \sum_{a,b} a\,\mathbb{P}(U = a, Z = b) \;\le\; \sum_{a,b} b\,\mathbb{P}(U = a, Z = b) = \mathbb{E}Z .
$$

If $X \le Y$ in general, then $s_k(X) \le s_k(Y)$ at every point, so $\mathbb{E}s_k(X) \le \mathbb{E}s_k(Y)$, and letting $k$ grow gives $\mathbb{E}X \le \mathbb{E}Y$. (b) The two definitions agree: if $U$ takes finitely many values $v$, the staircase definition gives back the weighted sum: $\mathbb{E}s_k(U) = \sum_v s_k(v)\,\mathbb{P}(U = v)$, and each of the finitely many $s_k(v)$ tends to $v$.

**The theorem.** Suppose $0 \le X_1 \le X_2 \le \cdots$ rise to $X$. By (a) the averages $\mathbb{E}X_n$ rise and never pass $\mathbb{E}X$, so they settle at some $L \le \mathbb{E}X$. For the reverse inequality, the plan is to show that $X_n$ eventually covers almost all of each staircase under $X$. "Almost" matters: where $X$ sits exactly on a step, $X_n$ may climb toward it without ever reaching it, so we aim a little lower. Fix $k$ and a number $c < 1$, and write $U = s_k(X)$, which takes finitely many values $v_1, \dots, v_m$. Let $A_n$ be the event $X_n \ge cU$. These events grow with $n$, because $X_n$ rises, and at every point one of them happens: where $U = 0$, already $A_1$; where $U > 0$, $X \ge U > cU$, and $X_n$ climbs to $X$, so it passes $cU$ at some step. On $A_n$, $X_n \ge cU$, and off $A_n$, $X_n \ge 0$. So $X_n$ is at least the quantity that equals $cU$ on $A_n$ and 0 elsewhere. That quantity takes finitely many values, $cv_j$ on the event "$U = v_j$ and $A_n$" and 0 elsewhere, so by (a) and (b)

$$
\mathbb{E}X_n \;\ge\; c \sum_{j=1}^{m} v_j\, \mathbb{P}(U = v_j \text{ and } A_n).
$$

For each $j$ the events "$U = v_j$ and $A_n$" grow with $n$, and one of them happens at every point where $U = v_j$, so by the rule for growing events their chances tend to $\mathbb{P}(U = v_j)$. As $n$ grows, the right side therefore tends to $c\sum_j v_j \mathbb{P}(U = v_j) = c\,\mathbb{E}s_k(X)$. Hence $L \ge c\,\mathbb{E}s_k(X)$ for every $c < 1$ and every $k$. Letting $c$ rise to 1 gives $L \ge \mathbb{E}s_k(X)$ for every $k$, and letting $k$ grow gives $L \ge \mathbb{E}X$.

The key use of $X_n \ge 0$ is where the proof throws away the part of $X_n$ off $A_n$. If $X_n$ could be negative there, throwing that part away could raise the average instead, and the tail lows of the bump below zero show that the theorem then fails.
:::

In a general game, with many outcomes and many bets, the average factor is at most 1, and Breiman proves it with calculus. Picture a gambler who follows $\Lambda^*$ but moves a small fraction $\varepsilon$ of their fortune onto your bets. Their fortune is now two pots: the share $1 - \varepsilon$, bet as $\Lambda^*$ bets, which play $n$ multiplies by $V^*_n$, and the share $\varepsilon$, bet as you bet, which it multiplies by $V_n$. So play $n$ multiplies their whole fortune by $(1-\varepsilon)V^*_n + \varepsilon V_n$. Since $\Lambda^*$ has the largest growth rate, the move cannot raise it, which in Breiman's numbering is

$$
\mathbb{E}\bigl[\log\bigl((1-\varepsilon)V^*_n + \varepsilon V_n\bigr) - \log V^*_n\bigr] \le 0. \tag{4.4}
$$

Divide by $\varepsilon$ and the left side becomes the average of a difference quotient, so the slope of the growth rate at $\varepsilon = 0$ is at most 0. At each outcome, the slope of $\log\bigl((1-\varepsilon)V^*_n + \varepsilon V_n\bigr)$ at $\varepsilon = 0$ is $(V_n - V^*_n)/V^*_n$. If the slope and the average could be swapped, the slope of the growth rate would be the average of these:

$$
\mathbb{E}\,\frac{V_n - V^*_n}{V^*_n} = \mathbb{E}\,\frac{V_n}{V^*_n} - 1,
$$

and $\mathbb{E}[V_n/V^*_n] \le 1$ would follow at once. But a slope is a limit, and moving a limit through an average is the step this part has shown can fail. Fatou's lemma can make the move, one way, for a quantity that cannot go negative, and the difference quotient goes negative wherever $V_n < V^*_n$. So Breiman factors $(1-\varepsilon)V^*_n$ out of the mixture, which splits the difference quotient into a plain number, not a random one, plus a quantity that cannot go negative:

$$
\begin{aligned}
\frac{\log\bigl((1-\varepsilon)V^*_n + \varepsilon V_n\bigr) - \log V^*_n}{\varepsilon} &= \frac{\log(1-\varepsilon)}{\varepsilon} + G_\varepsilon, \\
G_\varepsilon &= \frac1\varepsilon \log\Bigl(1 + \frac{\varepsilon}{1-\varepsilon}\,\frac{V_n}{V^*_n}\Bigr) \;\ge\; 0 .
\end{aligned}
$$

With the plain number moved to the right, (4.4) becomes

$$
\mathbb{E}\,G_\varepsilon \le \frac1\varepsilon\log\frac{1}{1-\varepsilon}. \tag{4.5}
$$

As $\varepsilon$ shrinks to 0, $G_\varepsilon$ tends to $V_n/V^*_n$ and the right side tends to 1, both because $\log(1 + y)/y \to 1$ as $y \to 0$. (Where $V_n > 0$, take $y = \frac{\varepsilon}{1-\varepsilon}\frac{V_n}{V^*_n}$, so that $G_\varepsilon = \frac{V_n/V^*_n}{1-\varepsilon} \cdot \frac{\log(1+y)}{y}$; where $V_n = 0$, $G_\varepsilon$ is 0 already. The right side is $\log(1 + y)/y$ with $y = -\varepsilon$.) So take any sequence $\varepsilon_1, \varepsilon_2, \dots$ shrinking to 0, and Fatou's lemma moves the limit out of the average, at the price of an inequality:^[Breiman lets $\varepsilon$ shrink to 0 directly, and writes $\liminf$ as $\lim$ with a bar under it, an older notation. He also takes every average given the plays so far, since a strategy may change its bets as it goes; the steps do not change.]

$$
\mathbb{E}\,\frac{V_n}{V^*_n} = \mathbb{E}\Bigl[\lim_{k} G_{\varepsilon_k}\Bigr] \;\le\; \liminf_{k}\, \mathbb{E}\,G_{\varepsilon_k} \;\le\; \lim_{k}\, \frac{1}{\varepsilon_k}\log\frac{1}{1-\varepsilon_k} = 1. \tag{4.6}
$$

The long-run low earns its place here. Nothing says the averages $\mathbb{E}\,G_{\varepsilon_k}$ settle, only that each stays under its bound, and the bounds fall to 1.
