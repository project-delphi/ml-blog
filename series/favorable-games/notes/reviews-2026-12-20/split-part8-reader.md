# Part 8 after the split: a reader's review of pages 8.1 to 8.7

Reviewed on 2026-12-20, branch `post/favorable-games`, sources only. Nothing under `docs/` or `_freeze/` was read, nothing was rendered, and no post was edited. Figures and covers were drawn from the pages' own cells into a scratch folder, not into `posts/`.

Pages, in reading order:

- 8.1 `posts/favorable-games-boosted-trees/index.qmd`
- 8.2 `posts/favorable-games-log-loss/index.qmd`
- 8.3 `posts/favorable-games-electricity/index.qmd`
- 8.4 `posts/favorable-games-too-sure/index.qmd`
- 8.5 `posts/favorable-games-check-the-chances/index.qmd` (new)
- 8.6 `posts/favorable-games-bet-half/index.qmd`
- 8.7 `posts/favorable-games-press-play-8/index.qmd`

(As the brief says, the table of random variables is written into 8.7 itself, lines 78 to 88. `{{< include ../../series/favorable-games/_rv-table.qmd >}}` only brings in its CSS. I reviewed the table where it is.)

## Verdict per page

Words from `scripts/wordcount.py` (body, then the total with captions and boxes).

- **8.1: yes.** 2,035 / 2,949 words, a table, a proof box, four exercises. About 30 to 35 minutes. Every number is right. Most useful change: finding 7, the one sentence that asks the reader to treat a log as a percent without saying why.
- **8.2: yes.** 1,740 / 2,346 words and a program in two languages. About 30 minutes. Every number is right, every comparison holds, and I found nothing to change. It is the cleanest page of the part.
- **8.3: yes.** 1,256 / 2,324 words, two figures, the Market's closed box. About 25 minutes, 35 with the box opened. Most useful change: finding 8, two log-losses for the same forecaster (0.4071 in the table, 0.4068 in answer 1).
- **8.4: yes.** 1,622 / 2,249 words, one figure, three tables. About 25 to 30 minutes. Every number is right, and the title holds on the page's own numbers (see "The points that were asked about", item 8).
- **8.5: yes, after one fix to its last section.** 1,839 / 2,772 words, one figure with six panels, three tables, four exercises. It is the heaviest page of the part: four new ideas (the plot, the give-or-take of a dot, the calibration error, the Brier score) and an exercise with algebra. About 35 to 40 minutes. Every number is right. The argument of the last section is not: the page's reason for preferring the log-loss holds for the Brier score too, on the page's own table (finding 1), and the heading says every score is blind while the log-loss gets no blind spot (finding 2).
- **8.6: yes.** 1,531 / 2,724 words, one figure, the lab, two closed boxes. About 30 minutes, 40 with both boxes. Every number is right. Most useful change: finding 4, the box that leaves out the rule which the page's central number rests on.
- **8.7: yes,** as a lab page for a reader who has done 8.1 to 8.6. 497 / 1,982 words and the play lab. About 25 minutes. Every cell of the table is right. Most useful change: finding 5, the closing section, which is a bridge to Part 9 and leaves out what Part 8 concluded.

## How the numbers were checked

- Arithmetic in the prose, boxes, tables, captions, exercises and answers: recomputed with `.venv-favorable-games/bin/python`, from the formulas on the page, in scripts in the session scratchpad.
- The electricity numbers: recomputed from `cache/elec-bets.csv.gz` (27,263 bets, with the Market's, 100 trees' and 1,000 trees' chance of UP) and from `data/elec2.parquet` through `favgames.elec.load` (for the label rule, the persistence forecaster and the dates). Every number about the Market, 100 trees and 1,000 trees that the CSV can give, I recomputed from the CSV rather than read from `elec-bets.json`.
- Numbers that only `elec-bets.json` holds (10 to 3,000 trees, the log-losses on the old half-hours, the Market's two halves and its weights, the share hills, the shares chosen from the past, Platt and isotonic, the cuts): read from the JSON, as the pages read them. Where the CSV can test the JSON, it agrees: the share hills of 100 and 1,000 trees match to $5 \times 10^{-8}$ at all 21 shares, and "68 of 81 weeks" comes out of the CSV as well.
- The R tab of 8.2: I ran the page's cells with the series' R bridge, and the page's own assert (both tabs print the same three lines) passed.
- Figures and covers: every Python cell of each page run in order, with `plt.show` and the cover writer pointed at a scratch folder and matplotlib's Agg backend. I looked at each picture.
- Labs: `node series/favorable-games/widgets/check_play.mjs` passes (5138/5138). For Part 8 it covers the five winners, the factors 0.8, 1.0 and 1.2, the mean 5.03 and SD 3.15 of $L_{500}$, yours 5.70 and about \$300, 4 below, the Ada sweep (top at 50%, above 0 from 45% to 55%) and −0.0204. `node series/favorable-games/widgets/check_part8.mjs` passes (2700/2700).
- Breiman's paper: Proposition 2 is on page 68 of `paper/breiman-1961.pdf` and says what the footnote of 8.1 says ("no matter what the odds $o_i$ are, $\lambda^* = P\{X \in A_i\}$"). The Part 7.4 sentence that 8.1 relies on ("Every ticket gets a share of the money that is equal to its chance") is at line 88 of `posts/favorable-games-kelly-catches-up/index.qmd`.

## Numbers recomputed and found correct

Every number not named in a finding came out as printed. In particular:

- **8.1.** The table of splits: −0.087 (−0.0869), −0.059 (−0.0589), +0.010 = 0.0101 (0.01007), and $0.0547 - 0.0446 = 0.0101$. \$1.20, \$1 and 80 cents a dollar. The two heaps (\$80 that come back as \$80, and \$20). 0.005 with \$10 in the pocket (0.00496). 2%, 3.33% and 5%, each worth 1%. 3%, worth 1.5% on Ada and 0.6% on Cobol. Break-even chances ½, ¼, ¼. The coin: \$60/\$40, a heap of \$80, a bet of \$20. Answers: \$80/60/40/20, \$320/240/160/80, 0.1064; \$20 a horse, \$60 of pocket money, 0.203 − 0.032 − 0.102 = 0.069 (0.0690); 2.5%, 1.25%, 0.75%, 1%, −0.1116 + 0.1410 − 0.0446 = −0.0152; \$70/\$30, \$60, \$40 = 40%. The cover's asserts.
- **8.2.** The five bets: 1.167, 1.200, 1.125, 0.667, 1.200 and \$116.67, \$140.00, \$157.50, \$105.00, \$126.00. All fifteen penalties and log factors of @tbl-penalties, the averages 0.584, 0.538 and 0.046, and the remark that bet 5 is off by one (0.288 − 0.105 = 0.183 against 0.182). 0.0462, 0.231, $e^{0.231} = 1.26$. The four example penalties. The program prints 126.00, 0.0462 and 0.0462 in both languages. The 55% model: 0.598, 0.799, 0.678 (0.6784 from the rounded penalties, 0.6781 exact), 0.015. All eighteen cells of @tbl-closer, and the remark that the 70% column is off by one (exact −0.00245). "Three quarters" (0.746). Answers: 1.25 and 0.833; 1.2, 0.8, 1.2, \$115.20, 0.511, 0.916, 0.646, 0.047, $\log 1.152 = 0.1415$; 4 and \$5,460 (5,459.8); 0.632, 0.639, 0.611, 0.061, 0.054, 0.082 and about three quarters (0.737); a Market at 0.28 gives an average step of −0.02. The cover's asserts.
- **8.3.** 45,312 half-hours. The label of the data set is exactly "above the average of the 48 prices before it" on every row, so @fig-days colours what the data call UP. June 6, 1997 is a Friday, and the data's day column says 5 there. "The same as the last time" is right in 85.882% of the bets. 0.152, 1.959 and 0.407. Odds 1.25 and 5. The Market's box: weights 17.6% to 25.5% ("between 18% and 26%"), log-losses 0.358, 0.337 and 0.335. At three in the morning UP comes in 4.0% of the half-hours. The first bet is row 18,049, May 18, 1997. 2,000 half-hours are 5.95 weeks. @tbl-score: 86.4% / 0.3348, 87.5% / 0.3038, 85.9% / 0.4071. $0.3348 - 0.3038 = 0.0310$ (exact 0.031013). $e^{0.0310} = 1.031$. 367.05 powers of ten at the end. $10^{14}$ dollars after 1,040 half-hours, 21.7 days. 68 of 81 weeks. Answers: 0.0513, 2.9957, 0.4665, 0.2877, 1.3863, 0.4426 (all with 0.859 and 0.141); 22.4 half-hours, 11 hours; 1.214, 0.357, 0.163, 0.194, 1.204, 1.897, −0.693; 40.5, 4.5, 27.5 and 6.1 give-or-takes.
- **8.4.** All twelve cells of @tbl-long, and the remark on the last line (0.3348 − 0.5146 = −0.1798 against −0.1797). 265 × 0.0347 = 9.2 (9.1955), $e^{9.2} = 9{,}900$, one cent after 265.4 bets, 5.5 days. The best number of trees on the grid is 70 (0.3014, against 0.3029 at 50 and 0.3038 at 100). 500 trees still gain 0.0008, 700 lose 0.0132, and 10 and 20 trees lose. The ten bets: 1.24875, 4.995, 0.005, \$591, \$2,954, \$14.77, 99.5%, 1.61 and 6.91. @tbl-confidence: 87.4% / 87.5% and 92.1% / 86.7%. @tbl-sure: 2,689, 0.56%, 15 (15.05), 14 and 11,802, 0.24%, 28 (27.97), 337. "Four times as many" (4.39) and "twelve times as often" (12.0). The bet of June 25, 1997 at 16:30, a Wednesday: 0.606%, 19.7%, UP, factor 0.031. 508 bets with a loss above 90%. 99.2% right on the old half-hours. The footnote: the lowest point is on July 24, 1998, fourteen months after the first bet, and the model then learns from 38,000 rows against 18,000 at the start. The money ends at $10^{-411}$ of a dollar and touches $10^{-515}$. Answers: \$3,967.19, 0.325, 0.693; \$101.48, 0.6917, \$1.48; \$10.23; 20 against 60.
- **8.5.** The group from 10% to 20% for 1,000 trees: 1,251 bets, 14.5% said, 181 expected, 345 came, 27.6%, 1.9 times. The ten groups of each forecaster and the asserts under the figure (the largest miss is 2.9 points for the Market, 2.7 for 100 trees, 13.1 for 1,000 trees, which lie above the diagonal in the first six groups and below it in the last four). The lowest dot: 1.54%, 6.14%, 4.6 points, 3.99 times. The end groups: 74.9% of the bets of 1,000 trees, 53.2% of the Market's. $\sqrt{0.145 \times 0.855/1{,}251} = 0.010$ and 13.2 give-or-takes. $\sqrt{0.25/600} = 0.020$. The calibration error: 0.94, 0.86 and 5.56 points. Always 41.6%: 41.55% UP, 58.4% right, log-loss 0.6788, Brier 0.2429, average step −0.344. All ten cells of @tbl-two-penalties and the step of 2.30. The ten bets: Brier 0.16 and 0.0998, log-loss 0.692 and 0.500. All sixteen cells of @tbl-scores. The 337 sure mistakes: Brier 0.99 (0.992) against 0.75 (0.747), log 6.1 (6.12) against 2.4 (2.43). The other 26,926 bets: 1,000 trees are better by 0.0029 a bet in Brier and 0.0110 in log-loss. In total the Brier score charges the 337 mistakes 82.8 more than the Market and gives back 77.2 on the other bets (1.07 times, "about as much"). The log-loss charges 1,241 and gives back 295 (4.2 times, "four times as much"). Answers: 0.023, 37.5%, 7.5 points, 3.3 give-or-takes (3.27), and a binomial tail of 0.0008 for 150 or more ("fewer than one in a thousand"); $pq + (g - p)^2$, 0.24 and 0.2425; 22, 22, 0.22, 21, 0.21.
- **8.6.** 1.124 (1.124375), 2.998 (2.9975), 0.503 (0.5025), \$255, \$766, \$385. 0.65/0.60 and 0.35/0.40. \$30 and \$20 paying \$50 each. 0.1005 ("about 10%"). @tbl-repair: +0.0302, +0.0252, +0.0180 (I recomputed the first two from the CSV). The log-loss of the average, 0.3096 (0.30959). The tops of the hills: 80% for 100 trees (0.0341), 50% for 1,000 (0.0252), 40% for 3,000 (0.0198), 10% for 10 trees. Shares from the past: 0.0241 and 0.0338. 8,000 half-hours before the first bet. The lab steps: money first shrinks at 700 trees, 10 trees never say more than 83%. The recalibration table (all eight cells) and "more than twice as much" (2.3 to 2.4 times). The cut: 1.587, 1.667, 2.381, 2.5, \$95.24, 63%, 42%, 58%, 0.111, 0.587, 18.9% (18.92%), 25%, and all ten cells of its table. Answers: 0.84975, 1.0622, 0.39975, 1.99875, 0.75125, \$162, \$324, \$243; 40%, 1.333, 0.857.
- **8.7.** Every cell of @tbl-rv: $D_i$ 1.20, 3.36, 1.83; $V_k$ 1.02, 0.0196, 0.14; $W_k$ 0, +0.182, −0.223, 0.0101, 0.0198, 0.141; $Q_k$ 0.598, 0.799, 0.678, 0.0097, 0.098; $B_k$ 0.2025, 0.3025, 0.2425, 0.0024, 0.049. The formulas of every row, including $\operatorname{Var}[B_k] = pq(1 - 2g)^2$ (the two values are $|2g - 1|$ apart). The lab steps: 5.03 (5.034), 3.15 (3.149), $e^{5.70} = 299$; the hill of step 3 is above 0 at 45% (0.0020) and 55% (0.0002) and below it at 44% and 56%; −0.0204 at 60/20/20. The cover: 0.0101, and 7 of the hundred below \$1 with the seed 1961.

## What I could not check

- The forecasts themselves. I did not retrain LightGBM or refit the Market's GARCH model (`favgames/runs/elec_bets.py`). Everything on these pages that follows from the forecasts I recomputed from the cached forecasts. The numbers for tree counts other than 100 and 1,000 rest on the JSON alone.
- The labs in a browser. Their numbers are covered by the two node checks.
- The historical and outside remarks: that Kelly found the rule in 1956, that Brier proposed his score in 1950 (the bibliography entry is there, *Monthly Weather Review* 78), that weather forecasters have long checked their chances this way, that "all the money in the world" is roughly $10^{14}$ dollars, and the reading in 8.4's footnote that a larger past is "harder to learn by heart".
- 8.6's sentence "a translation changes how sure the model is, and nothing else". Platt and isotonic curves never go down, so they keep the order of the forecasts, which makes the sentence plausible, but I did not test it.

## The points that were asked about

1. **The horse race and its bets (8.1).** All right, to the last digit, including the hypothetical \$10 kept in the pocket (0.005) and all four answers.
2. **The log-loss numbers (8.2).** All right. The five bets, the penalties, the two remarks about a last digit off by one, the long-run table and the cover agree. The 0.0310 is on 8.3, as $0.3348 - 0.3038$, and it is the exact difference of the CSV's log-losses (0.031013).
3. **The electricity results (8.3).** All right. One forecaster has two log-losses on the page, 0.4071 and 0.4068, and both are right for their inputs (finding 8).
4. **The "too sure" losses (8.4).** All right, including the example bet, the 508 heavy losses and the footnote's fourteen months.
5. **The calibration page (8.5).** Every number is right: the dot positions, the counts, the give-or-takes, the calibration errors, the Brier scores 0.1024 against 0.1022, the 337 sure mistakes, the constant forecaster at 41.6%. What fails is two steps of the argument (findings 1 and 2), one sentence that the page's own test refutes for the Market (finding 3), and one heading (finding 6).
6. **The half bet and the averaged forecasts (8.6).** All right, both by hand (the ten bets, 70% and 60%, a third) and on the data.
7. **The exercise answers.** All right on every page. Two need a change: 8.6's first question has two answers but asks for one (finding 21), and 8.5's third exercise is the worked example of 8.2 and the $B_k$ row of 8.7 again (finding 17).
8. **The titles.**
   - *"On Every Horse, Bet Its Chance"* holds under the page's rule that you bet all your money with a bookmaker who takes no cut. The page says so in its footnote and its three sentences. Line 1 of "Part 8 in seven lines" drops the condition (finding 25).
   - *"The Market Is a Forecaster Too"* and *"Boosted Trees Bet on Electricity"* are descriptions and hold.
   - *"Right More Often Than the Market, and Broke"* holds. With 1,000 trees the model is right in 86.71% of the bets against the Market's 86.44%, and its log-loss of 0.3695 takes \$1 down to $10^{-411}$ dollars (and $10^{-515}$ at the lowest point). With 3,000 trees it is the same story (86.71% right, −0.1797 a half-hour). In the ten bets by hand you are right more often and lose 85% of your money, which the page does not call broke.
   - *"Do the Chances Come True?"* is a question, and the page answers it for all three forecasters.
   - *"Bet Half, and Average the Two Forecasts"* holds. Half is the best share for 1,000 trees, though not for 100 (80%) or 3,000 (40%), and the page says to let the past choose.
   - *"Press Play: Three Horses, and How You Split"* describes the page.
9. **Figures.** fig-days, fig-money, fig-trees, fig-calibration and fig-shares each draw what the sentence pointing at them says, with the right axes and direction, and the numbers quoted from them can be read off them. Small defects: fig-trees' caption names colours that the picture does not have (finding 13), fig-calibration's caption leaves out the short lines from the diagonal to each dot (finding 18), the cover of 8.1 puts "the real bet" beside the one bar that has no real bet (finding 12), and the cover of 8.7 stops its money axis at \$1,000 while the paths reach \$97,000 (finding 27). The covers of 8.2 to 8.6 are clean.
10. **The table of random variables on 8.7.** Every row gives the values and their chances as equations, the mean, the variance and the SD, with the formula first and the example under it. The variance equals the SD squared in the rows $D_i$, $V_k$ and $B_k$. In the rows $W_k$ and $Q_k$ the printed SD, squared, misses the printed variance in the last digit (finding 23).

## Findings, most serious first

Counts: 1 WRONG, 6 STUMBLE, 20 SMALL.

| Page | Wrong | Stumble | Small |
|---|---|---|---|
| 8.1 | 0 | 1 | 4 |
| 8.2 | 0 | 0 | 0 |
| 8.3 | 0 | 0 | 1 |
| 8.4 | 0 | 0 | 1 |
| 8.5 | 1 | 3 | 6 |
| 8.6 | 0 | 1 | 3 |
| 8.7 | 0 | 1 | 5 |

### 1. Page 8.5, WRONG (narrowly, as an argument). The log-loss's reason to be preferred holds for the Brier score too (lines 3 and 211)

> Line 211: "**The log-loss** rewards both, and it charges a sure mistake without limit. It ranks the four forecasters in the same order as your money does, because your average step is the Market's log-loss minus yours."
>
> Line 3 (subtitle): "Only the log-loss sees what your money sees."

The sentence at line 211 is true, but it is offered as what sets the log-loss apart, and on the page's own @tbl-scores the Brier score does the same. Brier ranks the four 0.0925 (100 trees) < 0.1022 (the Market) < 0.1024 (1,000 trees) < 0.2429 (always 41.6%). That is the log-loss's order (0.3038 < 0.3348 < 0.3695 < 0.6788) and the money's order. A student who reads the column after this bullet finds that "only" fails. What the log-loss has and the Brier score lacks is the size of the gaps: the Market's log-loss minus a forecaster's *is* the forecaster's average step (+0.0310, 0, −0.0347, −0.344), while the Brier score puts 1,000 trees 0.0002 behind the Market. The page says this well at line 198 ("The log-loss puts them far apart, and so does your money"), so the fix is to make the bullet say it too.

Proposed bullet:

> - **The log-loss** rewards both, and it charges a sure mistake without limit. Its gaps are the gaps in your money: the Market's log-loss minus a forecaster's is that forecaster's average step. (The Brier score puts the four in the same order, but it puts 1,000 trees only 0.0002 behind the Market, while your money falls by 0.0347 a half-hour.) What one number can't tell you is *where* the chances go wrong. That is what the calibration plot is for.

The last two sentences also fix finding 2.

### 2. Page 8.5, STUMBLE. "Every score is blind to something", and the log-loss gets no blind spot (lines 3, 204, 206 and 211)

> Line 204: "## Every score is blind to something"
>
> Line 206: "Each column of @tbl-scores is blind to something."
>
> Line 3: "Three numbers sum it up, and each is blind to something. Only the log-loss sees what your money sees."

The section names a blind spot for "right", the calibration error and the Brier score, and then describes the log-loss with only virtues. Read as written, the heading and the subtitle say the log-loss is blind to something, and the next sentence says it sees everything. The student is left to guess what the log-loss misses. The page's own last line (line 215: "look at its calibration plot, and score it with the log-loss") implies the answer: one number does not say at which chances a forecaster goes wrong. Say it in the bullet (finding 1's proposal), and let the subtitle match:

> Three numbers sum it up. Two of them miss what your money sees, and the third can't say where the chances go wrong, which is why you also look at the plot.

### 3. Page 8.5, STUMBLE. By the page's own test, the Market's two highest dots are not luck (lines 118 and 142)

> Line 118: "If a forecaster is calibrated, every dot sits on the diagonal, because what came is what it said. The dots of the Market and of 100 trees nearly do."
>
> Line 142: "**A dot that is off by many give-or-takes is not luck. There the forecaster's chances are wrong.**"

The page teaches the give-or-take of a dot and then says "That is why the bars matter: they tell you how far each dot may wobble" (line 140). A student who applies the new test to the other two panels finds that it fails for the Market:

| Forecaster, group | Bets | Said | Came | Give-or-take | Off by |
|---|---|---|---|---|---|
| the Market, 80% to 90% | 2,711 | 85.4% | 82.4% | 0.7 points | 4.3 give-or-takes |
| the Market, 90% to 100% | 5,383 | 95.7% | 94.5% | 0.3 points | 4.4 give-or-takes |
| 100 trees, 10% to 20% | 2,376 | 14.3% | 16.3% | 0.7 points | 2.8 give-or-takes |

(With the exact variance of each group, $\sum g(1 - g)/n^2$, the Market's two dots are 4.3 and 4.4 off as well.) So by the bold rule the Market's chances are wrong at the top, by 3 points. The page never says so, and "nearly do" suggests that the Market passes. The point is worth having on the page, since it shows the test working on a forecaster that looks perfect.

Proposed addition, before the bold line at 142:

> Try it on the Market. Its dot at 85% has 2,711 bets. It said 85.4%, and UP came 82.4%. The give-or-take is $\sqrt{0.854 \times 0.146/2{,}711} = 0.007$, so the miss of 3 points is four give-or-takes. Even the Market is a little too sure there, by 3 points. The model with 1,000 trees misses by up to 13.

### 4. Page 8.6, STUMBLE. The box leaves out the rule that the page's central number rests on (lines 55 to 68 and 130)

> Line 130: "Look at the log-losses behind the second row. The model alone has 0.3695, and the Market alone has 0.3348. Now average the two *forecasts* in every bet, and work out the penalties of these new forecasts. Their log-loss is 0.3096. That is better than *both*."

@tbl-repair gives average steps, and this paragraph gives log-losses. What ties them is the rule of Part 8 (average step = the Market's log-loss minus yours), and the box of 8.6 is the only box from 8.3 on that does not list it. The paragraph also never closes the loop: $0.3348 - 0.3096 = 0.0252$ is the number in the second row. A student who has the box and the page only sees three log-losses and a table of steps that are not connected.

Proposed box item, after "The penalty and the log-loss":

> - **The rule of Part 8.** Your average step is the Market's log-loss minus yours, exactly, for every list of bets ([Part 8.2](../favorable-games-log-loss/)).

And at line 130: "Their log-loss is 0.3096. That is better than *both*, and $0.3348 - 0.3096 = 0.0252$ is the average step in the second row."

### 5. Page 8.7, STUMBLE. The last page has no conclusion of Part 8, and its last heading is a claim that it only asserts (lines 125 to 127)

> "## A real market is much harder to beat
>
> The Market of this part was a program that we built ourselves. A real market is much harder to beat, because thousands of clever people work on its prices. In Part 9 you go to the stock market, …"

The notebook's page shape puts the conclusion of a part on its last page, and 6.6 ("A mean is not a promise") and 7.6 ("The paper is read, …") open their closing section with what the part found. Here the section is a bridge to Part 9. What Part 8 concluded (bet a share of what the model wants, which is to average it with the Market, and let the past choose the share) is the bold line of 8.6 (line 163) and line 6 of the seven lines, and nowhere else on 8.7. The closer, "Bet. What. You. Believe. But. Listen. To. The. Market.", needs that sentence before it. The heading's claim is asserted with one clause and not shown.

Proposed section:

> ## Bet what you believe, but listen to the Market
>
> Against a Market that takes no cut, a forecast is worth exactly what its log-loss beats the Market's by. To be right more often is not enough: a model that is too sure ruins you. So don't bet everything that a model tells you to. Bet a share of it, which is the same as averaging its forecast with the Market's, and let the past choose the share.
>
> The Market of this part was a program that we built ourselves. A real market is much harder to beat, … (the rest as it is)

### 6. Page 8.5, STUMBLE. "Hardly sees a sure mistake" is more than its section shows (line 152)

> "## The weather forecasters' score hardly sees a sure mistake"

The section shows that the Brier score charges a sure mistake at most 1 (0.998 at 0.1%), barely more than a careful mistake (0.64 at 20%). But it also shows that the score charges the 337 sure mistakes of 1,000 trees enough to cancel everything the model gains on the other 26,926 bets (82.8 against 77.2, line 200). That is seeing them, though not at their price. The section's own bold line says it exactly: "A sure mistake costs at most 1 in the Brier score."

Proposed heading:

> ## The weather forecasters' score charges a sure mistake at most 1

And a sentence that the ten bets already support, after "By the Brier score you are the better forecaster, by a wide margin" (line 185): "In the Brier score your one sure mistake, 0.998, costs less than the Market's two careful ones, $2 \times 0.64 = 1.28$. In your money it was the other way round."

### 7. Page 8.1, STUMBLE. A log is treated as a percent without the reason (line 155)

> "We count in percent, because your money is multiplied from race to race. (A small percent is a small step of the log, so here you may take averages.)"

The whole section rests on this step: the value of a dollar is measured as the mean percent it adds, while the growth rate is the mean of a log. The bracket asks the reader to accept that the two are the same for small changes, in words a second-year student will not decode ("a small step of the log", "here you may take averages").

Proposed:

> We count in percent, because your money is multiplied from race to race and the growth rate is the mean of a log. For a small change the two are nearly the same: 2% more money adds $\log 1.02 = 0.0198$ to the log. So one more dollar raises the growth rate by about the mean percent that it adds.

### 8. Page 8.3, SMALL. One forecaster, two log-losses (lines 174 and 233)

> Line 174: "| "the same as the last time", always with 85.9% | 85.9% | 0.4071 |"
>
> Line 233: "With 85.9% it is 0.4068, the smallest of the three."

The persistence forecaster is right in 85.882% of the bets. The table uses that share (0.4071), and the answer uses 0.859 and 0.141 (0.4068). Both are right, but a student who does exercise 1 and compares with the table sees two numbers for one thing. Proposed: "With 85.9% it is 0.4068 (the table's 0.4071 counts the exact share of right bets, 85.88%)."

### 9. Page 8.1, SMALL. "In a few minutes" is a page away (line 55)

> "You will work it out by hand in a few minutes, and for the moment you only need to know that small is good."

The hand calculation is on 8.2. Proposed: "You will work it out by hand on the next page, Part 8.2, and …"

### 10. Page 8.1, SMALL. "Stake" and "bet" swap places (lines 151 and 187)

> Line 151: "A stake is only the real bet."
>
> Line 187: "What is left is a bet of $p - q$ on heads, and that is the best stake $f^*$ of [Part 1.3]"

The series keeps *stake* for the fraction and *bet* for the dollars. Proposed: "A stake is only the real bet, as a share of your money." and "What is left is a stake of $p - q$ on heads, …"

### 11. Page 8.1, SMALL. "Only how fast you grow" against the body (line 196)

> "and the odds decide only how fast you grow, never how you split."

Line 151 says the odds also "decide how much of the split is pocket money, and how much is a real bet". Proposed: "and the odds decide how fast you grow and how much of the split is a real bet, but never the split itself."

### 12. Page 8.1, SMALL. The cover's "the real bet" sits beside the one bar without a real bet (line 239)

The label is at the right edge, level with Ada's purple block but beside Cobol's bar, which is all pocket money. Proposed: "the real bet:\n\$10 on Ada,\n\$10 on Byte" at the same place, so that it reads as a legend.

### 13. Page 8.4, SMALL. The caption names colours the picture does not have (line 92)

> "Your money grows where the area is green, and it shrinks where the area is orange."

The areas are `fp.TEAL` and `fp.AMBER` at 30%, which render grey-teal and beige. Proposed: "where the area is teal … where it is amber", the words the series uses for these colours.

### 14. Page 8.5, SMALL. "The distance of each dot from the diagonal" (line 146)

A second-year student measures the distance from a point to a line at a right angle, which is the gap divided by $\sqrt2$. The calibration error uses the vertical gap, and the figure draws it. Proposed: "takes the vertical gap between each dot and the diagonal, what came minus what was said, in points, …"

### 15. Page 8.5, SMALL. "Far more often" for 1.4 times (line 122)

> "the model names chances near 0% and 100% far more often than the Market."

In the two end bars it is 20,429 bets against 14,495, 1.4 times. Below 1% for one side it is 11,802 against 2,308, five times. Proposed: "… far more often than the Market: it gives one side less than 1% in 11,802 bets, the Market in 2,308."

### 16. Page 8.5, SMALL. Answer 2 quotes a chance that the student has no way to get (line 236)

> "By luck alone UP would come 150 times or more in fewer than one such group in a thousand."

It is right (the binomial tail is 0.0008), but no page of the series gives the student the chance of 3.3 give-or-takes. Proposed: "(An exact count with the binomial distribution gives 0.0008, fewer than one such group in a thousand.)"

### 17. Page 8.5, SMALL. Exercise 3 is the worked example again (lines 228 and 237)

> "Then work it out on the 60% coin, for $g = 0.6$ and for $g = 0.55$."

The 60% coin with a model that says 55% is 8.2's worked example, and its Brier mean 0.2425 is the $B_k$ row of 8.7. The part's exercise coin is the 70% coin (8.1 and 8.2, exercise 4). On it the exercise teaches something new: models A and B of 8.2's exercise 4, which say 60% and 80%, both have the Brier mean $0.21 + 0.01 = 0.22$, while their log-losses were 0.632 and 0.639. The Brier score cannot tell the two apart.

Proposed: "Then work it out on the 70% coin for the models A and B of Part 8.2's exercise 4, which say 60% and 80%. Which does the Brier score prefer?" Answer: "$0.21 + 0.1^2 = 0.22$ for both. The Brier score can't tell them apart. The log-loss gave A 0.632 and B 0.639." The answer's algebra also skips a step: "$p - 2pg + g^2$, which is $pq + (g - p)^2$" needs "because $p - p^2 = pq$".

### 18. Page 8.5, SMALL. The short lines in the figure are not explained (line 81)

`top.vlines(dots.said, dots.said, dots.came)` draws a line from the diagonal to each dot, which is plain in the panel of 1,000 trees. Proposed addition to the caption: "A short line joins each dot to the diagonal. Its length is the miss."

### 19. Page 8.5, SMALL. The chances in a group are not all $g$ (line 132)

> "Take a group of $n$ bets in which a forecaster gives UP the chance $g$."

In the group from 10% to 20% the chances run over the whole range, and the page puts in their average, 14.5%. A careful student will ask whether that is allowed. It is, on the safe side: with the chances spread out the true give-or-take is a little smaller. Proposed: "… gives UP the chance $g$ on average. (The chances in a group differ a little. That makes the true give-or-take a little smaller than the one below, so the test leans towards luck.)"

### 20. Page 8.6, SMALL. "The two forecasts of the introduction" (line 88)

On page 6 of 7 "the introduction" is unclear. The numbers come two sentences later. Proposed: "Go back to the two forecasts at the start of [Part 8.1](../favorable-games-boosted-trees/): your model says 70% and the Market says 60%."

### 21. Page 8.6, SMALL. Exercise 1 asks for one chance where there are two (lines 306 and 314)

> "As which chance of UP do you bet?"

In nine of the ten bets you said UP, and you bet as if UP had 0.84975. In the one where you said DOWN you bet as if UP had 0.60025. The answer handles that bet through DOWN's 0.39975, which is right, but the question reads as if there were one answer. Proposed: "As which chance of UP do you bet when your model says UP, and when it says DOWN?"

### 22. Page 8.6, SMALL. Two sentences in a row start with "So" (line 72)

> "So the cure for a stake that is too large is to bet less. So before every bet, give only half of your money to the model, …"

Proposed: drop the second "So".

### 23. Page 8.7, SMALL. Two SDs, squared, miss their variance in the last digit (lines 83 and 84)

$0.141^2 = 0.0199$, but the $W_k$ row prints the variance 0.0198. $0.098^2 = 0.0096$, but the $Q_k$ row prints 0.0097. The variances are the exact ones (0.01983 and 0.00966). Proposed: print the SDs as 0.1408 and 0.0983, so that both squares come out to the printed variance.

### 24. Page 8.7, SMALL. Step 3 says the lab shrinks Byte's share, but it shrinks both (line 121)

> "Past 68% on Ada too little is left for that, and the lab shrinks Byte's share as well."

`raceShares` multiplies both shares by $0.98/(a + b)$, so past 68% the slider no longer shows the share actually on Ada (at 80% on the slider, Ada has 71.3%). The step's own numbers are below 68% and unaffected. Proposed: "Past 68% on Ada too little is left for that, and the lab shrinks the shares on Ada and Byte together, so that Cobol keeps 2%."

### 25. Page 8.7, SMALL. Line 1 of the seven lines drops the condition (line 133)

> "If exactly one of several outcomes wins and you know their chances, bet on each the share that is its chance."

With a cut, 8.6's closed box shows that you keep pocket money and sometimes skip the bet. 8.1's own summary has the condition. Proposed: "If exactly one of several outcomes wins, you know their chances, and you must bet all your money, bet on each the share that is its chance."

### 26. Page 8.7, SMALL. The opening list of Part 8's topics leaves out 8.6 (line 51)

> "how to split your money when you know them, how to bet when nobody does, what a model's forecasts are worth against a Market, and how to check whether its chances come true."

Proposed: add ", and how much of a model's bet to make".

### 27. Page 8.7, SMALL. The cover's money axis stops at \$1,000, and its count differs from the lab's (lines 190 to 193)

The top paths reach $10^{4.99}$, about \$97,000, but the last tick is \$1,000, so the upper third of the picture has no scale. The cover says "7 of the hundred end below \$1", and step 2 says that in the lab "4 are below where they started", both after 500 races. They are two different draws, and the formulas expect about 5.5 ($\Phi(-5.03/3.15) = 0.055$), but a student who has just read step 2 will notice. Proposed: ticks up to \$100,000, and in step 2: "(The cover of this page draws another hundred, and there 7 end below \$1. About 5 in 100 is what the formulas expect.)"

## Stand-alone check, page by page

- **8.1.** The box has every fact the page uses (the growth rate, ruin with everything on one bet, odds and the break-even chance, Kelly's stake, Kelly's tickets of Part 7.4), and each is used. The average step and the log-loss in the opening are introduced on the spot, the second as a forward pointer.
- **8.2.** Complete. All six items are used: bet the chances, pocket money, the break-even chance, the average step, the learner's $g$, the brink.
- **8.3.** Complete. The give-or-take of a count is used in exercise 5 only, which is what it is there for.
- **8.4.** Complete. "Calibrated" and "overfitting" are introduced on the page.
- **8.5.** Complete. All seven items and the definition of "calibrated" are used.
- **8.6.** Missing the rule of Part 8 (finding 4). The closed box on the cut uses the best stake of Part 2.1, which is not in the box, but the box cites it.
- **8.7.** No box, as on the other lab pages. The list "this is where it came from" does the job, and it names the page of every row.

## Sequence check

- 8.1 lists six questions and names the page for each, and each is answered where it says: the horse race on 8.1, the rule with the log-loss on 8.2, real data on 8.3, right and broke on 8.4, checking the chances on 8.5, the repair on 8.6. Part 8.7 is the lab, as announced.
- Every closing pointer matches the next opening: 8.1 to 8.2 (the Market's odds become a forecast), 8.2 to 8.3 (27,263 bets on electricity), 8.3 to 8.4 (what happens with 1,000 trees), 8.4 to 8.5 (a picture and three scores before the second cure, and the cure on 8.6), 8.5 to 8.6 (the second cure), 8.6 to 8.7 (the table and three horses). 8.7 points to Part 9 in prose without a link, as 6.6 and 7.6 do.
- Promises kept: the closed box on the cut that 8.2 announces is on 8.6. "We need it again on Part 8.6" (8.2, line 82) is used at 8.6, line 104. "That becomes important on Part 8.4" (8.3, line 135) is 8.4's section on the old half-hours. The second cure promised at the end of 8.4 is 8.6.
- "Part 8 in seven lines" agrees with the pages, numbers included, apart from the dropped condition in line 1 (finding 25). Every "Part 8.k in three sentences" matches its page, numbers included. 8.1's second sentence says "only" where the body says a little more (finding 11).
- Every link points at a page that exists, and every anchor (`#letters` on 1.5 to 7.6 and on 8.7, `#play-lab` on 1.5) is there.

## House rules

- No semicolons and no dashes used as punctuation in the prose of any page. No maths in headings (the dollar signs in two headings of 8.1 and one of 8.2 are money).
- Capital letters for random variables ($I$, $D_i$, $V_k$, $W_k$, $\overline{W}_n$, $Q_k$, $B_k$, $U_k$), small letters for known values ($\overline{w}_n$, $g$, $u_k$, $n$), Greek for fixed numbers ($\lambda_i$). 8.2 says why the five bets get $\overline{w}_n$ (line 150), and 8.5's $u_k$ is small because the half-hours are over. No clash found.
- *Stake* and *bet*: two slips on 8.1 (finding 10). The rest of the part keeps them apart, and 8.6 says "a share of the bet" where a fraction of the bet is meant.
- A classmate makes every claim in the exercises (8.1 exercise 3, 8.2 exercise 5, 8.3 exercise 4). No friend appears.
- Displayed arithmetic holds to the last printed digit everywhere I checked, including $\frac12 \times 1.24875 + \frac12 = 1.124$, $0.6 \times 0.598 + 0.4 \times 0.799 = 0.678$, $0.859 \times 0.0513 + 0.141 \times 2.9957 = 0.4665$, $(9 \times 0.105 + 2.303)/10 = 0.325$, $265 \times 0.0347 = 9.2$, $0.70 \times 1.587 - 1 = 0.111$ and $7.5/2.3 = 3.3$. The three places where a table's last digit is off by one each say so. The table of random variables has two SDs whose squares miss by one (finding 23).
- Headings state claims, apart from findings 2, 5 and 6, where the claim says more than its section shows.
- The closer has nine words, inside the series' 8 to 12.
