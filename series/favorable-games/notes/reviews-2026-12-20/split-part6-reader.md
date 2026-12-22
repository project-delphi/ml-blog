# Part 6 after the split: a reader's review of pages 6.1 to 6.6

Reviewed on 2026-12-20, branch `post/favorable-games`, sources only. Nothing under `docs/` or `_freeze/` was read, nothing was rendered, and no post was edited. Figures and covers were drawn from the pages' own cells into a scratch folder, not into `posts/`.

Pages, in reading order:

- 6.1 `posts/favorable-games-race/index.qmd`
- 6.2 `posts/favorable-games-the-bill/index.qmd`
- 6.3 `posts/favorable-games-the-floor/index.qmd`
- 6.4 `posts/favorable-games-bet-to-the-goal/index.qmd`
- 6.5 `posts/favorable-games-nearly-right/index.qmd`
- 6.6 `posts/favorable-games-press-play-6/index.qmd`

(The brief says that the table of random variables on 6.6 is included from `series/favorable-games/tables/`. That folder does not exist. The table is written into 6.6 itself, lines 77 to 85, and `{{< include ../../series/favorable-games/_rv-table.qmd >}}` only brings in the table's CSS. I reviewed the table where it is.)

## Verdict per page

Words from `scripts/wordcount.py` (body, then the total with captions and boxes).

- **6.1: yes.** 1,570 / 2,311 words, one figure, a recursion worked by hand, four exercises. About 25 to 30 minutes. Most useful change: finding 5, the paragraph that says why the overshoot counts.
- **6.2: yes.** 1,241 / 2,251 words and a program in two languages. About 30 minutes. Most useful change: finding 11, the first heading, which a rival's toss contradicts one section later.
- **6.3: yes, if its two closed boxes stay closed.** 1,214 / 2,731 words: the heaviest page of the part, with two closed boxes (Breiman's theorem, the bus stop), a lab with three steps and five exercises. Opened, the boxes take it to 40 minutes. Most useful change: finding 4, the line from Part 5.2 that the splitter's 0.693 rests on.
- **6.4: yes.** 1,413 / 2,232 words, two tables, one new figure. About 30 minutes, most of it with a pencil. Every number of the hand calculation is right. Most useful change: finding 8, exercise 3.
- **6.5: yes.** 1,165 / 2,378 words. About 25 minutes, 35 with the golden coin's box. Most useful change: finding 1 with finding 9, the section on stepping stones, whose heading, example and one sentence do not quite match the computer's numbers.
- **6.6: yes,** as a lab page for a reader who has done 6.1 to 6.5. 533 / 2,013 words and the play lab. About 25 minutes. Most useful change: finding 14.

## How the numbers were checked

- Arithmetic in the prose, boxes, tables, captions, exercises and answers: recomputed with `.venv-favorable-games/bin/python`, from the formulas on the page.
- The race times: `favgames.race.race` (exact, toss by toss over the number of heads) for Kelly, the splitter, the learner and steady stakes of 10%, 19%, 25% and 30% on the 60% coin, for Kelly on the 70% coin, and for Kelly and the splitter on the 75% coin.
- The distribution of Kelly's race to \$1,000,000: my own exact count over (toss, heads), giving the median, the 10% and 90% points, the chance of more than 1,000 and of 3,000 or more tosses, the 500-toss crowd, and the mean share of heads in a finished race.
- The race program of 6.2: the Python tab rerun as written, and a copy of the R tab run with `Rscript`. Both print 690.27, 818.76 and 944.80, each equal to its count.
- The two-thirds game: exact fractions with `hayes_threshold_T` and `hayes_first_bet_T` (thresholds \$13 to \$40, every first bet from \$0.50 to \$13.50 in steps of \$0.50), and `hayes_policy_iteration` on a grid of 1/32 of a dollar for the fastest strategy from \$14, \$20 and \$22.
- The 60% coin's search: `cache/race-best.json` read as the pages read it (not rerun at 8,000 amounts). I reran the 4,000-amount grid myself for the claim "less than a hundredth of a toss". It reproduces the cache's 686.1935 and 686.2859 from \$1.
- The golden coin: `golden_threshold_T` over 400 thresholds and the formulas of the box.
- Figures and covers: every Python cell of each page run in order, with `plt.show` and the cover writer pointed at a scratch folder. I looked at each picture.
- Labs: `node series/favorable-games/widgets/check_part6.mjs` passes (15250/15250). It covers the bill lab's 686.1, 1,372.3, 4.1, 34.4, 81.5, the crossing at \$300, 254.5, 49.4 and 1.6. `node series/favorable-games/widgets/check_play.mjs` passes (5138/5138). It covers the play lab's two halvings, play 9, 65 and 21, 10, 84, 58 and 26.8, and 12.5 and 50.
- Breiman's paper: Theorem 1 was read on page 68 of `paper/breiman-1961.pdf`, and the quotation is exact (including the stars on $W_1^*, W_2^*$ and "independent of $\Lambda$ and $x$"). "A result very close to Wald's identity" is on page 69, "becomes less than that under any other strategy" on page 66, and the conjecture (5.18) on page 78, word for word.

## Numbers recomputed and found correct

Every number not named in a finding came out as printed. In particular:

- **6.1.** $(p\,o - 1)/(o - 1) = 1/2$; $m = 3$; 30 plays; 13.8155 and 9.2103; $\mu^* = 0.0201355$; 686.13; 690.27 (exact 690.2710); 4.14; \$964,440 × 1.2 = \$1,157,328 and 0.1461 (the figure's purple race, the one that takes 637 tosses); 0.0835 (0.08345); 13.8990; the races of 483, 637 and 1,006 tosses; the median 643 (the chance of 643 or fewer is 0.5005); about 12 in 100 above 1,000 (11.66 in 100). Answers: $m = 2$, speed 1/2, 20 plays; \$64, 18 plays, $\log_2 50 = 5.644$, 16.9, 0.356 and 1.07; $\mu^* = 0.08228$ on the 70% coin, 167.9, overshoot 0.15873, 169.8 (exact 169.83); 4.35 and 0.23 (the true chance of 3,000 tosses or more is $3.7 \times 10^{-6}$).
- **6.2.** 60.7% (0.60696) of the tosses in a finished race are heads on average, while all the crowd's tosses together are 60.000% heads; about 760 still racing at toss 500 (757); $0.0201 - 0.0054 = 0.0147$; the four bills to the last digit (splitter 4.138 + 34.424, learner 4.490 + 128.142, 30%: 5.904 + 252.765 = 944.795); $944.80 \times 0.005387 = 5.09$ and 252.8; 695.2 in the closed box. Answers: 0.0050936, 921.43, 4.693, 233.09 and 2.21 (exact: 2.210); $\log 1.1 = 0.0953$; 0.001322, 0.06566, 691.14, 739.71 (exact 739.708, overshoot item 5.008) and 48.57; 0.0150, three quarters, a third longer.
- **6.3.** 9.05 (9.0547); 34.4 (34.424); the learner 82, 128 and 145 tosses later (81.52, 128.49, 145.39); 156, 114 and 42 per zero (41.77); 505 at \$1 trillion (505.16); the splitter's delay is between 34.34 and 34.49 at all 111 goals of the lab, from \$10 to \$1 trillion; the mean overshoot settles at 0.0830 (0.08301); the lab's numbers. Answers on the 75% coin: $\mu^* = 0.1308$, 52.8, 3.1, 5.3 (the exact delay of the splitter at \$1,000 is 5.28); the fast gambler's 0.16103 and 8.0; 153.1, 114.4 and 38.7.
- **6.4.** All five rows of the table of race times (3, 6, 2, 5/3, 11); 14/3 for the bet to the goal at once; 28/9 and 14/3 for the stake of half first; all five rows of the table of threshold rules (exact for thresholds \$13 to \$40: 14/3 up to \$24, 5 above \$24 up to \$28, 6 above \$28); 13/3 for the bet of \$5, and \$5 is also the fastest first bet from \$14 that the policy iteration finds. From \$22 the bet to the goal takes 2.33 plays, and a bet that lands a loss on \$18 takes 3.06. Answers: 8/3 against 3 from \$20; \$50, \$25, \$12.50; 13/3 for \$10 from \$28 to \$72; \$190,000, \$760,000, \$900,000.
- **6.5.** 1/(2p) = 83.3%; bets to the goal from 77.825%; the threshold 77.3%; a stake of 28% at 78% and 30% at 77%; stakes between 16.1% and 23.4% below 78%; 23.2% at 64%, and 79% after a head; the footnote's 0.047, 0.029, 0.216 and 0.137; 0.002 between the grids (0.00146); the worst delay 0.1289 at 64.4% of the goal (0.1289 on both grids, and $0.1247 \pm 0.0031$ in the cache's 30 million races with unrounded fortunes); 686.19 and 686.28; four tosses in 690; hearing the goal at half of it costs 0.0065 of a toss from \$1 (my rerun on 4,000 amounts). The golden coin: 0.809, 0.618, 1.618, 0.382 = $1/1.618^2$, $m_{\text{step}} = 2.3416$, 0.5225, 0.045 (six steps up from it give exactly $p$, and five give exactly 0.5), 0.845 and 0.691, and 3.96, 3.70, 3.79, 4.68 and 3.51, which are also the only four values that 400 thresholds produce. Answers: 833,333, 694,444, 578,704; 28.2% and 25%; 12.6 and 12.8; 690.27 and 686.19.
- **6.6.** Every cell of the table: 1/3, 8/9, 0.943; 0.667, 0.148, 0.066, 0.037; 3, 24, 4.9; 30, 240, 15.5; at least 76 tosses; 405, 643 and 1,035 (chances 0.102, 0.500, 0.901); 690.27; variance 67,160 and SD 259 (exact); the overshoot's 0.1823, 0.0835, 0.00263 and 0.0513. Also 0.199, 5.2 and 260, $4.9^2 = 24$ and $\sqrt{240} = 15.5$. The cover's 203, 1,353 and 11.

## What I could not check

- The pages as rendered: I drew every figure and cover from its cell, but did not see the labs in a browser. Their numbers are covered by the two node checks.
- Hayes (2011) itself. The pages credit him with showing that every threshold rule can be beaten in the two-thirds game. I confirmed that this is true from \$14 with a goal of \$36, but did not read his paper.
- The 8,000-amount search and the 30-million-race simulation behind 0.13 were read from the cache, not rerun. The 4,000-amount search I did rerun agrees with the cache.
- The historical remark about Wald (6.3, line 159) and the forward claim about Part 7 (6.6, line 125).

## The points that were asked about

1. **The two-thirds game on 6.4.** All right, to the fraction. One thing the page does not claim, but a student may infer: \$5 is not the only first bet that beats every threshold rule. Followed by the threshold rule at \$20, first bets of \$3, \$3.50 and \$4 take 4.62, 4.61 and 4.58 plays, all below 14/3 = 4.67. \$5 is the best of them, and the fastest strategy's own first bet. This matters for exercise 3 (finding 8).
2. **The bills on 6.2.** All right. Each item agrees with the exact race to the last printed digit, and the caption's "off by 0.01" is the 30% row's rounding (944.795).
3. **The delays on 6.3.** All right: 34, 82 / 128 / 145, 42 per zero and 505. One comparing sentence fails narrowly (finding 2).
4. **The exercise answers.** All right on every page. Two answers answer a question that is not quite the one asked (finding 8 on 6.4, and finding 26 on 6.5, a question whose answer the body already gave).
5. **The titles.**
   - *"Nobody Beats Kelly by Ten Tosses"* holds for the 60% coin and on average, which is the page's coin. Kelly is less than $\log 1.2/\mu^* = 9.05$ tosses above the floor for every goal, and nobody gets below the floor. The best that any strategy on these pages actually saves is 4.08 tosses (\$1,000,000). The title would fail on a coin near one half: at $p = 0.51$ the same bound is about 99 tosses. The body says "on the 60% coin", so the title is fine in its series.
   - *"A Guess That Is Nearly Right"* and "at most 0.13 of a toss slower than the fastest strategy found by a computer search" hold as stated. The worst start is 64.4% of the goal, where the best threshold rule is 0.1289 tosses slower on the grid of 8,000 and on the grid of 4,000, and $0.125 \pm 0.003$ in races with unrounded money. From \$1 the difference is 0.09 (686.28 against 686.19). Rounding 0.1289 up to 0.13 is the safe direction. Two limits are on the page and should stay there. The computer's fastest strategy plays Kelly below 5% of the goal and bets in steps of 1/8,000 of the goal, so it is an upper bound on the truly fastest time. And "wherever you start" (line 75) covers starts below 5% only because both strategies play Kelly there and then meet the starts above 5%. Line 75 also uses "the best threshold rule" twenty lines before it is defined (finding 22).
6. **Figures.** fig-race, fig-delays, fig-stones and fig-best each draw what the sentence pointing at them says, with the right axes, direction and labels. The quoted numbers can be read off them. Three covers have a defect: the arithmetic on 6.1's cover (finding 3), the band "nobody is here" on 6.3's cover (finding 16), and two labels that touch on 6.4's cover (finding 17).
7. **The argument across pages.** See "Sequence check" below. It holds together.

## Findings, most serious first

Counts: 3 WRONG, 11 STUMBLE, 13 SMALL.

| Page | Wrong | Stumble | Small |
|---|---|---|---|
| 6.1 | 1 | 1 | 0 |
| 6.2 | 0 | 1 | 1 |
| 6.3 | 1 | 3 | 1 |
| 6.4 | 0 | 2 | 4 |
| 6.5 | 1 | 3 | 4 |
| 6.6 | 0 | 1 | 3 |

### 1. Page 6.5, WRONG. "The places between them are worse" (line 126)

> "One stepping stone is at 83.3% of the goal, one head away from it. Another one is at 69.4%, two heads away. These are good places to stand, and the places between them are worse."

The computer's own race times say otherwise for some places. Measured as the footnote measures them, in tosses above the floor from that place ($T(y) - \log(1/y)/\mu^*$, from `race-best.json`):

| Place | Above its floor |
|---|---|
| 69.4% (the stone, grid point 69.5%) | 0.047 |
| 70.6% (between the stones) | 0.041 |
| 77% | 0.216 |
| 83.3% (the stone, 83.375%) | 0.029 |
| 84.4% (between the stone and the goal) | 0.026 |

70.6% and 84.4% are better than the stone next to them, and the grids agree to 0.0015, so this is not rounding. What is true is that *some* places between the stones are much worse, and 77% is the example.

Proposed replacement:

> These are good places to stand. Some places between them are much worse, and 77% is one of them.

### 2. Page 6.3, WRONG (narrowly). "Less than two tosses" fails for the lab's own gambler (line 97)

> "The two overshoots are not the same, but for the rivals on this page the difference is worth less than two tosses."

For the three rivals of @fig-delays it holds at every goal on the lab's slider (111 goals from \$10 to \$1 trillion): the largest difference is 1.88 tosses (always 30%, at \$40), then 1.51 (the learner, at \$10) and 0.09 (the splitter). But the lab on the same page lets the reader's gambler stake 10%, and at \$200 that gambler's way past the goal is 2.02 tosses shorter than Kelly's.

Proposed replacement:

> The two overshoots are not the same, but for the three rivals of @fig-delays the difference is worth less than two tosses, whatever the goal.

### 3. Page 6.1, WRONG. The cover's division does not come out (line 255)

> "Kelly's speed: 0.0201 a toss. The distance is $\log 1{,}000{,}000 = 13.8$. 13.8 / 0.0201 = 686 tosses"

$13.8/0.0201 = 686.57$, which rounds to 687. The notebook's rule is that displayed arithmetic holds to the last printed digit.

Proposed: "Kelly's speed: 0.02014 a toss. The distance is $\log 1{,}000{,}000 = 13.82$. 13.82 / 0.02014 = 686 tosses" ($13.82/0.02014 = 686.20$).

### 4. Page 6.3, STUMBLE. The splitter's 0.693 needs a fact that the box leaves out (lines 64 and 105)

> Line 105: "**The splitter's** shortfalls add up to $\log 2 = 0.693$ on average, and no more than that, however long they play. (Half of their money is with the right gambler. So Kelly never gets more than twice as rich as the splitter, and $\log 2$ is the log of that 2.)"

The step from "Kelly is never twice as rich" to "the shortfalls add up to $\log 2$ on average" is Part 5.2's bold line: *on average, the log of the gap is the sum of all your shortfalls so far.* The box item "Sums of shortfalls" (line 64) gives only the two outcomes, settle or grow, so a reader who has only this page cannot make the step. The number is right: in the race to \$1,000,000 the splitter's shortfalls add up to 0.69315 on average.

Proposed box item:

> - **Sums of shortfalls.** Add up the shortfalls of a game, toss by toss. On average, the log of the gap is that sum, and the gap is Kelly's money divided by yours. If the shortfalls add up to a finite number, the gap settles. If they add up to infinity, the gap grows without limit ([Part 5.2](../favorable-games-shortfalls-add-up/)).

And the bracket at line 105:

> (Half of their money is with the right gambler, so Kelly never gets to be twice as rich as the splitter, and the log of the gap stays below $\log 2$. On average, the log of the gap is the sum of the shortfalls.)

### 5. Page 6.1, STUMBLE. The paragraph on the overshoot argues for page 6.4 and then asserts the point (lines 187 to 189)

> "Going too far costs tosses. To land on the goal, this gambler could have bet much less. With a head it makes no difference, because the race is over either way. But the toss could have been a tail. Then they would have lost more than necessary, and they would have had farther to go. Such tails happen in other races, so on average the overshoot has its price.
>
> It counts like any other piece of the way."

The first paragraph explains why a *different* strategy, one that bets less near the goal, would be faster. That is the idea of page 6.4 (the bet to the goal). It does not explain why Kelly's time is the distance *plus the overshoot* divided by the speed, which is what the next sentence asserts and the next formula uses. The student is left to bridge "a smaller bet would lose less after a tail" and "0.0835 counts like 0.0835 of distance".

Proposed replacement for both paragraphs, up to "on average":

> Why does that matter? On average, every toss takes the log of the money up by the speed, and the last toss is no exception. In this race the tosses together climbed $13.8155 + 0.1461$, and not 13.8155. So on average a race takes the whole climb divided by the speed, and the overshoot counts like any other piece of the way. [Part 6.2](../favorable-games-the-bill/) checks this with a crowd of gamblers.
>
> The overshoot is different in every race, and for Kelly it is 0.0835 on average.

### 6. Page 6.5, STUMBLE. The golden coin's box names $m_{\text{step}}$ and then writes $m$ (lines 141 to 159)

> "Call this number $m_{\text{step}}$. … So $m_{\text{step}} = 1 + 0.191 \times 3\,m_{\text{step}}$, and this gives $m_{\text{step}} = 2.34$."
>
> Then: "$1 + 0.191 \times (6m + 1 + 0.191\,m) = 3.96$", "$m + 1 + 0.191 \times (1 + 0.191 \times 2m) = 3.70$", … "and $m = 1 + 3/\sqrt5$."

From line 147 on, every formula writes $m$. On 6.1 and in the table of letters on 6.6, $m$ is the mean number of plays for one doubling, which is 3. A student who plugs in 3 gets 4.57 for the first line, not 3.96. Proposed: write $m_{\text{step}}$ in all six formulas and in the last sentence.

### 7. Page 6.5, STUMBLE. "So the strategy gets better with every round" skips its reason (line 92)

> "Step 2 only changes a bet if that makes the race shorter. So the strategy gets better with every round."

Step 2 judges a new bet with the race times of the *old* strategy (step 1). That the whole new strategy is faster is a further step, and it is the one that makes the method work. A student who reads carefully will ask it.

Proposed addition after the first sentence:

> It is shorter if you make the new bet once and then play the old strategy. Make it again the next time you come back to that amount, and you save again. So the new strategy, which makes the new bet every time, is at least as fast as the old one from every amount, and faster wherever a bet changed.

### 8. Page 6.4, STUMBLE. Exercise 3 has several right answers, and it is the worked case doubled (lines 213 and 222)

> "The goal is \$72, and you hold \$28. Which first bet beats every threshold rule, and how long does the race take with it?"

"Which" asks for one bet, but several do it. From \$14 with a goal of \$36, first bets of \$3, \$3.50 and \$4, followed by the threshold rule at \$20, take 4.62, 4.61 and 4.58 plays, all below 4.67. Doubled, \$6, \$7 and \$8 from \$28 beat every threshold rule as well as the answer's \$10. Also, the answer begins "Everything is twice as large as in the race from \$14 to \$36", so the exercise checks that the game scales, not a new case. (A truly new case that can be done by hand is hard to find. Landing a first loss on a stone and the next loss on the stone above it forces a start of 14/36 of the goal. Another start built the same way, 11/36 of the goal with the first loss on \$4.50, only ties the best threshold rule, at 16/3 plays.)

Proposed question:

> 3. The goal is \$72, and you hold \$28. Every amount is twice what it was in the race from \$14 to \$36. Find a first bet that beats every threshold rule, and say how long the race takes with it.

And begin the answer "A bet of \$10 does it."

### 9. Page 6.5, STUMBLE. The heading promises stepping stones, and the example lands elsewhere (line 122)

> "## The fastest strategy steers toward the stepping stones"

The section's one worked example (line 128) is the start at 64%: a stake of 23% takes a head to 79%, which is not a stepping stone (they are at 83.3% and 69.4%). What the example shows is that the strategy keeps *away* from a bad place, 77%. A student who reads the heading and then the example looks for the stone and does not find it.

Proposed heading:

> ## The fastest strategy keeps away from bad places

### 10. Page 6.3, STUMBLE. A steady stake's own speed is used, and the box does not have it (line 107)

> "At a steady stake of $f$, every extra zero on the goal adds $\log 10/\mu(f)$ tosses to the race, and $\log 10/\mu^*$ to Kelly's. At 30% that is $2.3026/0.014749 = 156$ tosses more"

This needs the fact that for a steady stake the bill solves to (way to the goal + overshoot)$/\mu(f)$, so that the stake's own growth rate is its speed. Page 6.2 said so in one clause ("We could call this number their speed, and divide by it") and in its exercise 3. The box of 6.3 lists the bill but not this. And 0.014749 appears nowhere in the box, which gives only the shortfall 0.0054. Exercise 5 depends on the same step.

Proposed new box item:

> - **A steady stake.** For a gambler who always stakes $f$, the bill gives the mean number of tosses as (way to the goal + mean overshoot)$/\mu(f)$. Their own growth rate is their speed. On the 60% coin $\mu(0.3) = 0.014749$ ([Part 6.2](../favorable-games-the-bill/)).

### 11. Page 6.2, STUMBLE. The first heading says "anybody", and the next section says otherwise (line 71)

> "## On average, every toss that anybody makes is worth the growth rate"

In its section, "anybody" means anybody in a crowd of *Kelly* gamblers. The next heading (line 97) is "A rival's toss is worth the growth rate minus its shortfall". Read in a row, as a student skimming the table of contents does, the two headings contradict each other.

Proposed:

> ## On average, every toss of a Kelly gambler is worth the growth rate, even in a race

### 12. Page 6.3, STUMBLE. "A farther goal costs Kelly … nothing more" (line 192)

> "## A farther goal costs Kelly and the splitter nothing more"

A farther goal costs Kelly a lot more: the first lab step says that the floor goes from 686.1 to 1,372.3 tosses. The heading means "nothing more above the floor", which is what the bars show.

Proposed:

> ## Above the floor, a farther goal costs Kelly and the splitter nothing more

### 13. Page 6.4, STUMBLE. One row of the table of threshold rules comes without its reason (line 130)

> "| above \$24, up to \$28 | 5 plays. |"

Every other row says what the rule does. This one gives only the number, and it is the only number on the page that a student cannot get from @tbl-times. It is right (5 exactly).

Proposed cell:

> 5 plays. A win takes you to \$28, where you bet to the goal. A loss of that bet leaves \$24, which is below the threshold, so from \$24 you stake half, and that takes 3 plays. So \$28 takes 2 plays and \$14 takes 5.

### 14. Page 6.6, STUMBLE. "The second column writes every distribution as equations" (line 75)

> "The second column writes every distribution as equations."

Rows 1 and 2 do. Row 3 writes $T(1{,}024)$ as a sum of ten random variables, row 4 gives a smallest value and three approximate chances, and row 5 gives a bound. A student who looks for the equation of each distribution in rows 3 to 5 does not find it. (The Part 4 review found the same sentence on 4.5.)

Proposed replacement:

> The second column gives each distribution as far as it has a short form: as equations in the first two rows, as a sum of ten independent copies in the third, and in the last two rows as a smallest value, a few chances and a bound.

### 15. Page 6.2, SMALL. One number printed two ways in one answer (line 274)

> "Divided by Kelly's speed that is $4.693/0.0201355 = 233.1$ tosses. … $921.43 - 686.13 - 233.09 = 2.21$ tosses."

Print 233.09 in both places.

### 16. Page 6.3, SMALL. The cover's band "nobody is here" starts at 0 (line 326)

The band runs from 0 down to −45 tosses, and the label sits at −22. But strategies that look at the goal *are* just below 0: the fastest one arrives 4.08 tosses before Kelly at \$1,000,000. A reader of the cover alone may take it as "nobody arrives before Kelly". Proposed: draw a dashed line at $-\log 1.2/\mu^* = -9.05$ and put the label below that line.

### 17. Page 6.4, SMALL. Two labels touch on the cover (lines 166, 179 and 180)

On the cover (fontsize 12.5) the row "bet \$5" reads "\$9: 6 more\$24: 2 more", with no gap. On the page's figure (fontsize 10) they are apart. Proposed: on the cover, put the win label of that row above the arrow's head (`ha="center"` at 24), or shorten it to "\$24: 2".

### 18. Page 6.4, SMALL. "All the amounts that we need are whole dollars" (line 93)

> "With \$36 all the amounts that we need are whole dollars."

\$4.50 is a stepping stone in the next section and in @fig-stones, and \$12.50 is in answer 2. Proposed: "With \$36, every amount in the calculation is a whole number of dollars."

### 19. Page 6.4, SMALL. "\$12 or less" covers rules that cannot bet at all (line 127)

> "| \$12 or less | No end. The rule bets everything at \$12, and a loss there ends the race for ever. |"

With a threshold of \$6 or less, the rule must bet to the goal at amounts where that bet is more than you have (from \$6 it is \$15). Proposed: "No end, or no rule at all: at \$12 the bet to the goal is all you have, and below \$12 it is more than you have."

### 20. Page 6.4, SMALL. What a threshold rule asks (line 198)

> "A threshold rule only asks whether a *win* takes you to the goal."

A threshold rule asks whether your money is above the threshold. Proposed: "A threshold rule only makes sure that a *win* takes you to the goal."

### 21. Page 6.5, SMALL. "Above its floor" for a place, not a race from \$1 (footnote, line 128)

> "Measure each place by how many tosses the race takes from there, on average, above its floor."

The floor was defined as $\log x/\mu^*$ for a race from \$1. From a share $y$ of the goal it is $\log(1/y)/\mu^*$. Proposed: "…above its floor, which from a share $y$ of the goal is $\log(1/y)/\mu^*$."

### 22. Page 6.5, SMALL. "The best threshold rule" before it is defined (line 75)

> "Wherever you start, the best threshold rule is never more than 0.13 of a toss slower than the fastest strategy."

"Best" is defined at line 94 (the rule whose largest delay is smallest). Proposed: add "(the one whose worst start costs least, as the next section explains)".

### 23. Page 6.5, SMALL. What the fastest strategy pays for (line 169)

> "| the fastest strategy | 686.19 | The stakes near the goal that are not 20%. It never overshoots. |"

@fig-best shows its stake leaving 20% from about 44% of the goal. Proposed: "The stakes that are not 20%, from about 44% of the goal on. It never overshoots."

### 24. Page 6.6, SMALL. Two names for one number in one row (line 83)

The overshoot's row writes $\log(1 + f^*)$ in the second column and $\log 2p$ in the third. They are the same number, but the student has to stop and check. Proposed: write $\log 2p$ in both cells, so that "$\log(1 + f^*) = \log 1.2 = 0.1823$" becomes "$\log 2p = \log 1.2 = 0.1823$".

### 25. Page 6.6, SMALL. "Even the fastest strategy of all" (line 123)

> "even the fastest strategy of all saves only four tosses in 690"

Page 6.5 is careful: the fastest strategy that a computer found. Proposed: "even the fastest strategy that the computer found saves only four tosses in 690".

### 26. Page 6.5, SMALL. Exercise 1 asks for what the body already gave (line 193)

> "1. Where are the three highest stepping stones, in dollars?"

Lines 73 and 126 give 83.3% and 69.4%, so only the third stone and the change to dollars are new. Proposed: ask for the stepping stones of a goal of \$500,000 on the 70% coin, where Kelly's factor is 1.4 (answers \$357,143, \$255,102, \$182,216).

### 27. Page 6.6, SMALL. The variance cell mixes a formula with "about" and an exact number (line 82)

> "about $\dfrac{pq\,[\log(p/q)]^2}{\mu^{*2}} \times \mathbb{E}[T(x)]$ … 67,160"

The formula gives 67,176. 67,160 is the exact variance. Proposed: "… 67,160 exactly (the formula gives 67,176)".

## Stand-alone check, page by page

- **6.1.** The box has every fact the page uses (Kelly's factors, the growth rate, odds and the best stake for them, the lucky gamblers of Part 1.1, Markov's inequality). Nothing in it is unused. The forward link to 6.2's closed box for "m is finite" is the only fact taken from a later page, and the footnote says so.
- **6.2.** Complete. Distance and speed, the overshoot, the shortfall, the splitter, the learner with Laplace's rule, and a strategy as a function are all used.
- **6.3.** Missing: Part 5.2's "on average, the log of the gap is the sum of the shortfalls" (finding 4) and a steady stake's own speed (finding 10). "Toss $n$ costs about $1/(2n)$" is listed and never used in so many words. It is what "more and more slowly" rests on, so I would keep it.
- **6.4.** Complete. All five items are used, the shortfall in the remark that a stepping stone has no shortfall.
- **6.5.** Complete. All five items are used.
- **6.6.** No box, as on the other lab pages. The list "this is where it came from" does the job.

Every box title names fewer parts than the box cites: each opens with Part 1.3's coin and Kelly gambler, 6.2 cites Part 3.3, and 6.4 cites Part 5.1. That is the series' pattern ("The coin is still Part 1's"), so I do not count it as a finding.

## Sequence check

- 6.1 lists five questions and names the page for each. Every one is answered where it says: the mean length on 6.1, the lucky stop and the bill on 6.2, the floor and the delays (the learner included) on 6.3, the threshold rule and where it fails on 6.4, the 60% coin on 6.5. Part 6.6 is the lab, as announced.
- Every closing pointer matches the next opening: 6.1 to 6.2 (a race stops at a lucky moment), 6.2 to 6.3 (read the bill like somebody who wants to beat Kelly), 6.3 to 6.4 (4.14 tosses above the floor), 6.4 to 6.5 (the guess for a coin at even money), 6.5 to 6.6 (the table and races of your own), and 6.6 to Part 7 (the best chance in three tosses).
- "Part 6 in six lines" on 6.6 agrees with the pages. Each line states its page's bold takeaway, and the numbers are the ones on the pages (0.13, four tosses in 690, $\log(2p)/\mu^*$).
- Every "Part 6.k in three sentences" matches its page, numbers included.
- Every link points at a page that exists, and every anchor (`#letters` on 1.5, 2.4, 3.5, 4.5, 5.7 and 6.6, `#play-lab` on 1.5) is there. The closed boxes that other pages name are where they say: "Is it safe to add up endlessly many tosses?" on 6.2, the golden coin on 6.5, the order of heads and tails on Part 5.5.
- Nothing is promised and not delivered. The two-thirds game is set up on 6.1 and used on 6.4, and the stepping stones of 6.4 come back on 6.5. The overshoot is explained twice, on 6.1 (by hand) and in 6.3's bus-stop box (why it settles), which is a deliberate second look and not a repeat.

## House rules

- No semicolons and no dash punctuation in the prose. No maths in headings. "On average" throughout, never "in the mean". Every "can't" is about something impossible, not about something with chance 0.
- Capital letters for random variables ($T(x)$, $V_k$, $S_{T(x)}$) and small letters for fixed numbers ($x$, $m$, $m_{14}$, $t$, $d$). One clash: $m$ in the golden coin's box (finding 6).
- A classmate makes every claim in the exercises, and the friend only takes the bets (6.1, line 51).
- Displayed arithmetic holds to the last printed digit everywhere except the cover of 6.1 (finding 3). I checked $83.3\% \times 1.2 = 100\%$ (99.96%), $4.9^2 = 24$ (24.01), $0.199 \times \sqrt{690} = 5.2$, the six formulas of the golden box with $q = 0.191$ and $m_{\text{step}} = 2.34$ as printed, and $3 \times 0.356 = 1.07$.
- Headings state claims, apart from findings 9, 11 and 12, where the claim says more than its section shows.
