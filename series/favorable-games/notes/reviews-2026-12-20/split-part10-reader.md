# Part 10 after the split: a reader's review of pages 10.1 to 10.8

Reviewed on 2026-12-20, branch `post/favorable-games`, sources only. Nothing under `docs/` or `_freeze/` was read, nothing was rendered, and no post was edited. Every Python cell of every page was run in order from its own folder, with Matplotlib's Agg backend and `plt.show` and `fp.save_cover` pointed at the scratch folder `review10/`. No figure was written into `posts/`.

The reader I played: a second-year CS student with average marks in mathematics, one probability course, no finance, who has read Parts 1 to 9.

Pages, in reading order:

- 10.1 `posts/favorable-games-spy-leaps/index.qmd`
- 10.2 `posts/favorable-games-the-ceiling/index.qmd`
- 10.3 `posts/favorable-games-hidden-loan/index.qmd`
- 10.4 `posts/favorable-games-how-wild/index.qmd`
- 10.5 `posts/favorable-games-several-bets/index.qmd`
- 10.6 `posts/favorable-games-worth-its-price/index.qmd`
- 10.7 `posts/favorable-games-options-test/index.qmd`
- 10.8 `posts/favorable-games-press-play-10/index.qmd`

## Verdict per page

Words from `scripts/wordcount.py`: body / captions / boxes / total.

- **10.1: yes.** 1,360 / 24 / 485 / 1,869. One table, one figure, the cover as a second figure, four exercises. About 20 to 25 minutes. Every number is right. Most useful change: finding 9, the sentence that points at a title the page doesn't have.
- **10.2: yes.** 1,376 / 24 / 1,051 / 2,451. One figure, one table, a proof box, four exercises. About 30 minutes, 35 with the proof box. The proof box drags: it needs 8.1's horse race to finish, and a reader who opens it loses the thread of the long shots. Every number is right. Most useful change: finding 13, the heading "whatever the prize", which the body itself limits to large prizes.
- **10.3: yes.** 1,306 / 0 / 648 / 1,954. Three tables, four exercises. About 25 minutes. It is the clearest page of the part. Every number is right.
- **10.4: yes, after one fix to the title.** 1,119 / 0 / 1,021 / 2,140. Three tables, the closed box on the Market's chances, four exercises. About 25 minutes, 35 with the box (exercise 4 needs it). Every number is right. The title promises more than the page and more than 10.6 allows (finding 6).
- **10.5: yes, after the summaries are scoped.** 1,033 / 0 / 963 / 1,996 and a program in two languages. About 30 minutes. Every number is right, and both tabs print the same five lines. Its subtitle, three sentences, description and cover state as a general rule what is true only in its small world, and what 10.6 and 10.7 refute on real years (finding 4).
- **10.6: yes, but it is too long for one sitting.** 1,699 / 0 / 694 / 2,393, a program in two languages, three tables, four exercises. About 40 to 45 minutes for this reader. It rushes from "In wilder years" to the end: three tables in a row, each with a new bag or a new split. It carries four new ideas: a bag of overlapping years with the interest taken out, a right price worked out from a bag, a wilder bag, and the cost of each mistake. The wilder bag is never defined on the page (finding 7). Every number is right except one rounding in an answer (finding 3).
- **10.7: yes.** 1,062 / 0 / 1,192 / 2,254. One table, a long closed box, four exercises. About 30 minutes. Every number in the table and the prose is right. One cross-reference is wrong (finding 2), and the "one cent" can't be rebuilt from what the page tells (finding 8).
- **10.8: yes as a lab page, no as the end of the part.** 1,281 / 0 / 1,655 / 2,936, two labs, the table of random variables, the eight lines, the ten sentences, the letters. About 35 to 40 minutes. The table drags: six rows with four columns of formulas, then five bullets, before the second lab. Every cell of the table is right, and both labs pass their checks. But the page never states the conclusion of Part 10 (finding 5), and its line for 10.5 states the rule that the part refuted (finding 1).

## How the numbers were checked

- **The pages' own cells.** `scratchpad/review10/runpage.py` runs each page's Python cells in document order from the post's folder. All cells ran without an error. The R tabs of 10.5 and 10.6 ran through `rbridge`, and both pages' asserts (both tabs print the same lines) passed. There are no inline `{python}` expressions on any of the eight pages.
- **Data.** `cache/leaps-bets.csv` for the 18 Januaries, the four games, the three strikes and the lab, and `cache/sp500-days.csv.gz` for the bag of years. I rebuilt the bag (8,264 slips), the edge, the right price, the wilder bag (with `favgames.leaps.wilder` and `times_for_price`), every best split, every growth rate and every decomposition from these files, at the page's edge of 0.047 and at the exact half edge 0.046838.
- **What only `cache/leaps.json` holds.** The option chain of January 2, 2013 (the Market's chances), the lever (6.03 and 6.68), the dividends and the interest, the years of single days, the past edges, and the splits that the believer and the doubter chose in the test. These need the raw option file and `duckdb`, which the review venv doesn't have. Where the CSV can test the JSON, it agrees: the four games of @tbl-test come out of the stored splits and `leaps-bets.csv` to the cent, the bootstrap of 10.2 gives 9%, 49% and 81% with the seeds 10, 11 and 12, and the 2000 believer of the box on 10.7 (with the program of 10.5) gives 55%, 40%, 15% and \$0.149.
- **Arithmetic** in prose, boxes, tables, answers: recomputed in scratch scripts with `.venv-favorable-games/bin/python`.
- **Labs.** `node series/favorable-games/widgets/check_part10.mjs`: 10,976/10,976, exit 0. `node series/favorable-games/widgets/check_play.mjs`: 5,138/5,138, exit 0. For Part 10 the play check covers the first four years (fall, fall, rise, stay), the factors 0.725, 1.325 and 0.90, the top at 14% and the zero at 40% with \$70 in stocks, the top at 25% and the zero at 50% without stocks, and $0.375/1.5$. The first lab's check covers the opening tiles (48%, \$23.68, 5 of 18, +0.176), 20 cents at 90%, broke at 100%, the hill with stocks (higher and further left), 43% and \$57.26 at a strike of 110%, the one year above eight times, and April.
- **The prose checker.** `checks/part10_prose.py`: 661/661 passed.
- **Figures and covers.** I looked at all of them, and cropped two to check labels against lines.
- **Links.** Every relative link on the eight pages resolves to an existing `posts/<slug>/index.qmd`, the edition link to `series/favorable-games/edition/index.qmd`, and every anchor used (`#letters` on nine lab pages, `#play-lab` on 1.5, `#fig-hole`, `#tbl-insurance`, `#tbl-split`, `#tbl-same`) exists in its target.
- **Breiman, page 65.** The paper's setup is bets on sets $A_j$ that pay $o_j$ or nothing, as the footnote of 10.5 says.

## Numbers recomputed and found correct

Every number not named in a finding came out as printed.

- **10.1.** 2013: fund \$146.06, strike \$146, end \$184.69, \$38.69, 4.29 times. 2008: \$14.45, strike \$145, end \$90.24. \$9.01/\$146.06 = \$6.17 a \$100. The 18 options cost \$7.99 a \$100 on average ("\$8"). @tbl-payoff, all 24 cells. 16%, 32%, 8%. Five zeros, in 2008, 2011, 2015, 2018, 2022. 2011 and 2015 ended 1.2% and 0.8% below their first day ("about 1%"). All 13 others above \$1 (lowest 1.20). Best 4.29 (2013). Mean 1.7497 ("\$1.75"). Stocks 1.126 ("\$1.13"), savings 1.0136 ("\$1.01"). Answers: 2.40, \$105, \$0/\$1/\$3, 2008 a zero.
- **10.2.** 20% in 2013: 0.80045 + 0.85883 = 1.659 ("80 cents", "86 cents", "\$1.66"), and 0.811 in 2008. The top 48%, \$23.68, \$8.84 at 20%, \$0.1995 at 90% ("20 cents"), stocks \$6.58. @tbl-longshots: 1.0%, 5.26%, 9.09%, 9.91%, 9.99991%. $0.9/19 = 0.047$. $\log 2 = 0.693$, 0.069, $\log(0.9/0.8) = 0.118$, 0.106. 10% on the first row: $-0.0255$ a bet. 13 wins of 18, 72%. Bootstrap 9% and 81% (and 49% in the middle). Answers: 50%, $0.5/49 = 1.02\%$, 25.5, $-0.5752$; 2.50, 1.5, 0.167 twice; 0.0693, 0.0541, 0.0487, a lead of 0.0207; $0.3 - 0.7/19 = 0.263$.
- **10.3.** @tbl-build. $1.2p + 0.8q = 1 + 0.2(p - q)$ and $2p = 1 + (p - q)$. @tbl-lens, all eight cells. Two options for \$20, \$120 and \$80. 500%. The lever: 6.03 by regression, 6.68 as the median ratio ("6% or 7%"). Answers: three quarters, \$75, \$97.50, \$67.50, \$7.50; 10%, \$110/\$90, 50%; 1.08 and 1.40; a loss of a fifth.
- **10.4.** @tbl-swing, all nine cells, and the rule $a/2$ with $100/a$ = 10, 5, 2.5. \$5.45 in January 2018 (the cheapest January) and \$12.91 in January 2009 (the dearest). @tbl-insurance, all fifteen cells. \$12.55 and \$6.81, \$5.74, 57%. @tbl-market: 0.8945, 0.8215, 0.7185, 0.574, 0.387, 0.198, 0.0655. 2.9% above \$182.50 ("3%"). Answers: \$37.50, \$12.50, 4 times; −\$10/\$0/−\$10, \$25/\$30/−\$5; \$4, \$10, 40%.
- **10.5.** @tbl-split, all nine sums. 0.0533. The five program lines (both languages). The edges 0, 2.5, 5, 7.5, 10%. With stocks alone the best stake would be 50%, 100% and 150% at the edges 2.5, 5 and 7.5% (the page doesn't print these, see finding 22). @tbl-same: \$87.50, \$100, \$112.50, \$90, \$90, \$115, \$101.25 twice, 0.00627 and 0.00495. $0.45 \times 2.5 = 1.125$. The ceiling box: \$137.50, $0.55 \times 25/137.5 = 0.100$ exactly, and 90/10 satisfies the condition for stocks and options exactly (so it is the true best split, not only the best on the 5% grid). Answers: 0.675, 1.375, 0.0558; −0.0719, 0.1227, 0.0508; 0.818 and 0.90.
- **10.6.** 8,516 days, 8,264 slips. Edge 0.0937 ("9.4%"). The program's seven lines (both languages). 0.696 ("70 cents"), \$5.567 ("\$5.57"). 1.099 ("\$1.10"). A quarter of a cent (0.26). 30.9% ("31%"). 0.0337 → 0.0292 ("0.034 to 0.029"). At \$5.57: 70% savings, 30% options. Stretch 1.4724 ("about one and a half"). Worst year at an edge of 4.7%: 49.9% in the old bag ("half"), 65.1% in the wilder. Wilder at \$8: 80/0/20. 1.3969 ("\$1.397"), $12 \times 0.397 = 4.764$. @tbl-crash: \$34.89 ("\$35"), \$104.70, \$104.76, 0.0201, 0.0302, a lead of 0.0101. Bad years 11.2%, their lead 0.0410, the rest −0.0309. $\log(88/35) = 0.922$. @tbl-mistake, all six cells, and 0.0154 and 0.0378 ("more than twice"). Answers 1, 2 and 4: 5.57, 600, −0.0028, −0.0025, 31%.
- **10.7.** @tbl-test, all sixteen cells, rebuilt from the stored splits. 27% (26.9%) in options on average, five decisions above half. January 2018: 55% options, 0% stocks, factor 0.4589 ("lost 54%"), holder 0.9485 ("5%"). Doubter: 72 decisions, 40 without options, 32 with, 23 of them below \$8, 7.9% on average ("8%"), 22% above, level, 12% below, 26% above. Past edges 4.54% to 9.31%. 10.85% since 2008 ("11%"). 2000: edge 16.9%, 0.6% of the bag pays nothing, 90% in options. One cent (\$0.0111), holder \$0.651. 2009 and 2010 ended December 18 and 17. July 2010 at 90% ended March 31, 2011. Dividends 1.88% and 1.35% interest, 1.80% and 2.55% in the bag. 8,264/252 = 32.8 ("33"). 1.4724 ("1.47"). 1931 to 1932 with dividends: 62% (from the checker's Shiller values). \$901 and \$1,445. Answers: 0.180, 0.105, 0.459, 0.714, 29%, 0.857, 0.512.
- **10.8.** 216 options. The strike of 110% costs 41% of the strike of 100% on average ("less than half"), and one year paid 8.65 times. Every cell of @tbl-rv: 1.75, 1.80, 1.34; 0.66 to 1.32, 1.13, 0.030, 0.17; 1.075, 0.0444, 0.211; 1.375, 1.547, 1.244; 1.09, 0.0709, 0.266; −0.322, −0.105, 0.281, 0.0533, 0.0688, 0.262. $0.2 + 0.7 \times 1.075 + 0.1 \times 1.375 = 1.09$. Independent spread 0.1925 ("0.19"). $\sqrt{18} = 4.24$, $1.34/4.24 = 0.316$. Play lab: $0.725^2 \times 1.325 \times 0.90 = 0.627$. The top at 14% (13.9%), zero between 39% and 40%. Alone: 25%, zero between 49% and 50%. The cover's 0.053 and its 10 of 100 below \$1. The closer has ten words.

## What I could not check

- The option prices themselves. The raw file (`data/options/`) is read by `favgames.runs.leaps_years` through `duckdb`, which the review venv lacks. So the chain of January 2, 2013, the lever, the dividends taken from option prices, and the believer's and doubter's splits rest on `cache/leaps.json`. The CSV agrees with the JSON wherever it can test it.
- That LambdaClass published the file, and what the file's sources are (10.7's box says nobody knows).
- Robert Shiller's monthly prices and dividends for June 1931 to June 1932. They are typed into `checks/part10_prose.py`. From those values the loss is 65.6% in price and 62% with dividends.
- The historical remarks: Black, Scholes and Merton in 1973, Cox, Ross and Rubinstein in 1979, Breeden and Litzenberger in 1978, Carr and Wu on variance risk premiums, Cover in 1991, the three authors of Busseti et al., the meaning of LEAPS, and that some options cost "a few cents" and can pay "a hundred times" their price.
- That Breiman's proofs go through unchanged when a bet pays a different amount in each outcome (10.5's footnote). Page 65 sets up fixed-payout bets as the footnote says. I didn't check the proofs.
- The labs in a browser. Their numbers are covered by the two node checks.

## Findings, most serious first

| Page | WRONG | STUMBLE | SMALL |
|---|:-:|:-:|:-:|
| 10.1 | 0 | 0 | 4 |
| 10.2 | 0 | 0 | 4 |
| 10.3 | 0 | 0 | 2 |
| 10.4 | 0 | 1 | 3 |
| 10.5 | 0 | 1 | 4 |
| 10.6 | 1 | 1 | 3 |
| 10.7 | 1 | 1 | 7 |
| 10.8 | 1 | 1 | 4 |
| **All** | **3** | **5** | **31** |

### 1. 10.8, WRONG, LOST, severity 3: the part's summary states the rule that the part refuted

Line 233: "5. With several bets at the same time, add up for every outcome what all your bets bring, then take the log and the mean, and the option comes in only when you want more stocks than you can pay for."

This is the "you need its loan" rule, stated with no limit, as the lesson of 10.5. The part's own program refutes it. In @tbl-price on 10.6, at the right price the program puts 30% (old bag) or 20% (wilder bag) into options and 0% into stocks. In the test on 10.7 the believer held options with 0% in stocks in many Januaries, January 2018 among them (55% options, 45% savings). A reader who reads only the eight lines goes away with the wrong rule.

Replace with: "5. With several bets at the same time, add up for every outcome what all your bets bring, then take the log and the mean. In a small world with three outcomes, the option came in only when you wanted more stocks than you could pay for."

### 2. 10.7, WRONG, WORD, severity 1: the doubter is not on Part 9.4

Line 73: "(The doubter of [Part 9.4](../favorable-games-wrong-belief/) bet half. We saw there that this means to bet as if the edge were half as large.)"

Part 9.4 has no doubter (no "doubt" anywhere in its source). The doubter is introduced on 9.7 ("The *doubter* stakes half of what the program says", line 76 of `favorable-games-the-test`). 9.4 is where "bet half = bet as if the edge were half as large" lives. A reader who follows the link looks for a doubter and doesn't find one.

Replace with: "(The doubter of [Part 9.7](../favorable-games-the-test/) staked half of what the program said, and [Part 9.4](../favorable-games-wrong-belief/) showed that this means to bet as if the edge were half as large.)"

### 3. 10.6, WRONG, STEP, severity 1: an answer rounds from rounded numbers

Line 275, answer 3: "If they get wilder, they get 0.024 and not 0.035, so they give up 0.011."

The exact numbers are 0.0239 and 0.0355, so they give up 0.0116, which rounds to 0.012. The displayed subtraction holds, but the number does not round from the exact value. (The first half, 0.005, is 0.0045 exactly and rounds correctly. The body's 0.015 and 0.038 are 0.0154 and 0.0378, also correct.)

Replace with: "If they get wilder, they get 0.024 and not 0.035, so they give up about 0.012. (The table rounds: the exact numbers give 0.0045 and 0.0116.)"

### 4. 10.5 (and 10.6), STUMBLE, LOST, severity 3: the loan rule is stated without its small world, and 10.6 never says that it fails

- Line 3, subtitle: "The option comes in only when you want more stocks than you can pay for"
- Line 4, description: "A program finds the best split, and the option comes in only when you want more stocks than you can pay for."
- Line 230, three sentences 2: "A program that tries every split puts nothing into the option until you want more stocks than you can pay for, because the option is stocks with a loan in them."
- Line 281, the cover: "Options come in when you want more stocks than you can pay for"
- 10.6, line 175: "In our small world the options came in as soon as you wanted more stocks than you could pay for. Here they come in only at 6%. Why so late? Because they are too expensive."

All of this is true in the three-outcome world of 10.5, and the body says so (line 217, "in this small world"). But the subtitle, the cover, the description and the three sentences are what a reader keeps, and none of them carries the limit. The rule is the first of the two that the author's notes say the program refuted. 10.6 then explains the late arrival of the options by their price, which keeps the loan story alive. It shows the refutation in @tbl-price (options, no stocks) but never names it. The reader leaves 10.6 with two rules that don't fit together: "options only for the loan" (10.5) and "options for the insurance" (10.6). The three sentences 2 also clash with line 70 of the same page, which says that this option can't be built from stocks and a loan.

Replace:

- Subtitle: "Savings, stocks and an option at once: the game of Breiman's paper. For every outcome, add up what all your bets bring, then take the log and the mean. In a small world, the option comes in only when you want more stocks than you can pay for"
- Three sentences 2: "In this small world, a program that tries every split puts nothing into the option until you want more stocks than you can pay for. Then it buys the option for the loan inside it."
- Cover title: "In the small world, options come in when you want more stocks than you own"
- 10.6, after line 205, add: "So the rule of the small world doesn't hold here. There the option came in only for the loan inside it, when you wanted more stocks than you could pay for. Here, at its right price, the program takes the option and no stocks at all."

### 5. 10.8, STUMBLE, LOST, severity 3: the last page never states the conclusion of Part 10

The page shape in the notebook puts the conclusion of a part ("What to do") on its last page. 10.8 has none. The conclusion is on 10.7 (lines 106 to 115), so the part closes a page early. 10.8 has only its eight lines and the ten sentences, and neither states the rule that the part teaches (*don't ask whether an option is cheap, ask whether it costs more than its right price, for the years that you expect*).

- Line 234, eight lines 6: "In 8,264 real years the option is worth \$5.57 and costs \$8, in wilder years \$8 is the right price, and too many options is the costlier mistake." It has the numbers, but no rule.
- Line 235, eight lines 7: "... so buy no options, or very few." The advice follows from the believer of 2000 with "so", and it drops the conditions of 10.6's bold line ("At a price like \$8, if you don't know how deep the crashes will be").
- Line 276, ten sentences 10: "And this part: however large the prize is, the best stake is never larger than your chance of winning, and an option is only stocks with a loan and an insurance." The second half describes an option. It doesn't say what to do with one.

Add, before "Part 10 in eight lines":

> ## What to do with an option
>
> How much of your money belongs in an option? Part 10 has three answers, one after the other.
>
> - Never more than your chance that it pays anything at all. No prize lifts this ceiling ([Part 10.2](../favorable-games-the-ceiling/)).
> - Don't ask whether an option is cheap. Ask what it would cost at its right price, for the years that you expect, and compare that with what it costs ([Part 10.6](../favorable-games-worth-its-price/)).
> - Nobody knows how deep the next crash will be, and too many options is the costlier mistake. So at a price like \$8, buy no options, or very few ([Part 10.7](../favorable-games-options-test/)).

Eight lines 7: "With the real prices a believer won all four games of 18 years, but started in 2000 the same believer kept one cent: one history is one game."

Ten sentences 10: "And this part: however large the prize is, the best stake is never larger than your chance of winning, and an option is worth buying only if it costs no more than its right price for the years that you expect."

### 6. 10.4, STUMBLE, WORD, severity 2: the title claims more than its own heading, and 10.6 contradicts it

Line 2: "The Price Tells You How Wild the Year Will Be"

The heading at line 81 is careful: "The price tells you how wild the Market thinks the year will be". The title drops "the Market thinks". 10.6 then finds that the price of \$8 expects wilder years than came ("The Market is afraid of wilder years than the ones in our bag", line 179, with the footnote "the prices of options expect wilder times than those that come"). 10.4's own two examples don't test the title either: the cheapest January (2018) was followed by a year in which the option paid nothing and the fund fell 7%, and the dearest (2009) by a rise of 19%.

Replace the title (and `parts.yml`) with: "The Price Is the Market's Forecast of How Wild the Year Will Be"

### 7. 10.6, STUMBLE, STEP, severity 2: the wilder bag is never defined on the page

Line 193: "So we fill a second bag. We take all the slips of the old one, and we stretch their ups and downs until \$8 is the right price. For that they have to become about one and a half times as large."

"Stretch their ups and downs" can mean several things: the slips' distance from 1, from the mean, or in logs. The recipe (in logs, around the average log, times 1.47, then the mean put back) is only in the closed box of the *next* page (10.7, line 126). There is no code. So @tbl-price row 3, @tbl-crash and @tbl-mistake are the only numbers on the page that the reader can't rebuild. They carry the page's two bold rules. The reader who tries the obvious reading (multiply each slip's distance from the mean by 1.5) gets a different bag.

Replace with: "So we fill a second bag. We take the log of every slip of the old one, and move it 1.47 times as far from the average log as it was. Then we move all the slips together, so that their mean is what it was before. With 1.47, \$8 is the right price, and the ups and downs are about one and a half times as large. This is the *wilder bag*." Show the two lines of code (`np.exp(log.mean() + 1.47 * (log - log.mean()))` and the rescaling) in the panel-tabset or a closed box.

### 8. 10.7, STUMBLE, STEP, severity 2: the believer's one cent can't be rebuilt from the page

Lines 100 to 102: "So the program puts 90% of their money into options. ... In 2000, in 2001 and in 2002 ... all three options ended at nothing. In January 2003 the believer has one cent left of their dollar."

A reader who checks this keeps 10% a year: $0.1^3 = 0.001$, a tenth of a cent, or 0.11 cents with the interest. The page leaves out that the other 10% was in stocks and not in savings, and that the program bought less in the next two years (80% in 2001, 15% in 2002, with the rest in stocks). With those splits the cent comes out (\$0.0111). Exercise 3 then compares 5% and 20% with the rest in *savings* to "The believer kept one cent", which makes the reader's misreading more likely.

Replace with: "So the program puts 90% of their money into options and the other 10% into stocks. ... In 2001 the program put 80% into options and in 2002 15%, and the rest into stocks each time. In January 2003 the believer has one cent left of their dollar."

### 9. 10.1, SMALL, LOST, severity 2: "the title of this part" is not on the page

Line 104: "Options that run for about a year or longer are called *LEAPS*. ... That explains the title of this part."

The page title is "An Option Pays Many Times Its Price, or Nothing". The part's title, "Asymmetric Bets With SPY LEAPS", is printed only on the landing page (`parts.yml` `part-title`). `series-nav.lua` prints "Part 10 of 10 in Favorable Games, page 1 of 8" and no part title. The reader looks up and finds no LEAPS.

Replace with: "On the landing page of the series, Part 10 is called *Asymmetric Bets With SPY LEAPS*, and now you know both words." Or delete the sentence.

### 10. 10.1, SMALL, REPEAT, severity 1: two of the three items in the box are not used, and one is attributed to the wrong page

Lines 70 and 72. The page never uses "factor", and never uses \$30.47 or \$2.34. It does use the wealthy friend's \$1.20 on the 60% coin (line 52), which the box doesn't give. "In 2008 alone, stocks lost about a third of their value ([Part 9.1])": the number is right (0.657 in the data), but 9.1 never says it. 9.1 has "from October 2007 to March 2009 they lost 55%".

Replace the first item with "**The 60% coin.** The wealthy friend pays even money on a coin that lands heads 60% of the time, so a dollar bet on it becomes \$1.20 on average ([Part 1.1])". Replace the third with "**A fund that moves.** From October 2007 to March 2009 stocks lost 55% of their value ([Part 9.1])".

### 11. 10.1, SMALL, CROWDED, severity 1: four prices in one parenthesis

Line 79: "(The option of 2013 cost \$9.01 for a fund of \$146.06. For a fund of \$100 that makes \$6.17. Counted like this, our 18 options cost \$8 on average.)"

This is the only place where the reader learns that "\$8" is a price per \$100 of fund, and why. It is the round number of the whole part, and it hides in brackets in the middle of the first definition.

Move it after @tbl-payoff as its own paragraph: "Why \$8? Real options cost different amounts. The option of 2013 cost \$9.01 for a fund of \$146.06, which is \$6.17 for a fund of \$100. Counted like this, our 18 options cost \$8 on average."

### 12. 10.1, SMALL, WORD, severity 1: "many times its price" on the page's own numbers

Line 2. On the 18 real options, the best paid 4.29 times its price, and of the 13 that paid, three paid less than 1.5 times (1.20, 1.35, 1.43). "Many times" holds for @tbl-payoff's right end and for options in general ("there is no limit"), not for the page's data. The subtitle says it better: "four times your money, or nothing at all".

Keep the title if "many" is meant as "possibly many", or use "An Option Can Pay Several Times Its Price, or Nothing".

### 13. 10.2, SMALL, WORD, severity 2: a heading that the body limits to large prizes

Line 140: "## Twice the stake wins twice as much, whatever the prize"

The body (line 144) says "What they kept in their pockets doesn't count next to such a prize", so the doubling holds only for a huge prize. On the first row of @tbl-longshots ($o = 11$) the gambler with 20% has $0.8 + 2.2 = 3.0$ against $0.9 + 1.1 = 2.0$, which is 1.5 times as much. The argument still works, because the lead is never *more* than $\log 2$. That is the true claim, and it is the one the argument needs.

Replace the heading with "Twice the stake never wins more than twice as much", and line 147 with "Twice the stake wins at most twice as much, so the lead is at most $\log 2$, whether the prize is a thousand or a million."

### 14. 10.2, SMALL, CROWDED, severity 1: two labels in @fig-hole point at the wrong place

Line 95: the label "everything in the savings account" sits *below* the black zero line, while its line (amber, dashed) is at +0.013 above it. A reader matches the label to the nearest line, the zero line. Line 96: the arrow "the hole: at 100% you are broke" ends in the empty bottom right corner. The curve leaves the picture at about 95%.

Put the savings label above its line (`rates[0] + 0.008`), and end the arrow where the curve leaves the axes, or label the corner "at 100% the curve falls without end".

### 15. 10.2, SMALL, WHY, severity 1: "not even 11%"

Line 128: "And still Kelly doesn't put half of the money into it, and not even 11%."

The stake is 9.99991%, so "not even 10%" is true and is the point of the next sentence. 11% makes the reader wonder where 11 came from.

Replace with "and not even 10%."

### 16. 10.2, SMALL, WORD, severity 1: "either number"

Line 3, subtitle: "... and 18 slips are not enough to trust either number". The subtitle names 48% and 100%, but the 100% is a hole, not an estimate. Only the 48% is in doubt.

Replace with "and 18 slips are not enough to trust the 48%".

### 17. 10.3, SMALL, WHY, severity 1: why the price can't stay at \$8

Line 80: "And if somebody sold it for \$8, everybody would buy it there instead of building it, until it cost \$10 again."

"Until it cost \$10 again" asks the reader to trust a market reaction that the page doesn't explain. The simple reason is the seller's: building it costs \$10.

Replace with: "And nobody would sell it for \$8, because a seller has to build it to be able to pay, and that costs \$10. They would lose \$2 on every option."

### 18. 10.3, SMALL, WORD, severity 1: the edge is defined on Part 2.1, not 9.1

Line 59: "The edge of a bet is what a dollar in it brings on average, beyond the dollar itself. ... ([Part 9.1])". 9.1 defines the edge of stocks as the *extra* over the savings account, per day ("an edge of 0.037%"). The definition in the box is $po - 1$ of Part 2.1. It doesn't matter in 10.3's world without interest, but it matters on 10.6, which takes the interest out to make the two agree.

Cite [Part 2.1](../favorable-games-fractions/) for the definition. Add: "On the stock market, Part 9.1 counts it beyond the savings account."

### 19. 10.4, SMALL, CROWDED, severity 2: on the cover, the purple line runs through its own label

Line 181: the cover's label "a real option" at (156, 52) is crossed by the purple line through the end of "option" (checked on a crop). The cover also shows only the second half of the page (the insurance). The title's claim, the price that follows the swing, has no picture on the page.

Move the label above and to the left of the line, e.g. `ax.text(150, 57, "a real option", ha="right", va="bottom")`. There the line is at least 7 dollars below the text, and the text stays clear of "a jump: it pays more too".

### 20. 10.4, SMALL, WHY, severity 1: a compressed reason in brackets

Line 77: "(The good end gets better for you, and the bad end can't get worse than nothing.)"

This is the reason why a wilder fund makes the option dearer. It is the one idea of the paragraph, and it is in brackets, with no subject that says what it explains.

Replace with: "Why? If the fund can move further, the option gains more in the good case. In the bad case it can't lose more than nothing. So a wilder fund makes the option worth more."

### 21. 10.4, SMALL, STEP, severity 1: the box and exercise 4 use a rule that the "What you need" box doesn't give

Line 122: "By the rule of [Part 2.1], the break-even chance of such a bet is its price divided by its prize". The reader has met the break-even chance as $1/o$. That it is price over prize is one step that the page leaves out, and exercise 4 depends on it.

Add to the box: "**The break-even chance.** A bet that pays $o$ dollars for each dollar breaks even if it wins with chance $1/o$. For a bet that costs a price and pays a prize, that is the price divided by the prize ([Part 2.1])."

### 22. 10.5, SMALL, STEP, severity 1: why an edge of 7.5% wants more than 100% in stocks

Line 201: "With an edge of 7.5% or 10%, you would like to have more stocks than you can pay for."

The page asserts it. The reader can't see it, because the program never lets stocks go above 100%. With stocks alone the best stake is 50%, 100% and 150% at the edges of 2.5, 5 and 7.5%. That is the fact behind lines 199 to 201.

Add: "(With stocks alone, and a loan, the best stake would be 50%, 100% and 150% for these three beliefs.)"

### 23. 10.5, SMALL, WORD, severity 1: a heading that holds only in the small world

Line 203: "## Next to stocks that you can pay for, the option is the worse deal". Line 231, three sentences 3, says the same thing. On 10.6 the opposite is true for real years (@tbl-crash, 0.030 against 0.020). 10.6 says so at line 211, so this one is reconciled. But the heading is a general claim.

Replace with "## In this small world, the option is the worse deal next to stocks that you can pay for".

### 24. 10.5, SMALL, STEP, severity 1: the closed box skips the step that its rule rests on

Line 224: "It is like this at every best split: the share of a bet is the mean of the part that this bet makes up of your money at the end. (The reason is that one more dollar has to be worth the same on every bet that you hold.)"

From "worth the same" to "share = mean of the part" the reader needs two steps: what one more dollar on bet $j$ is worth ($\sum_i p_i\, o_{ij}/v_i$, as in 8.1's "the chance divided by the dollars on it"), and why that common worth is 1 (it is also the worth of one more dollar spread like all your money). Then multiply by $\lambda_j$. Exercise 3 checks the result, but the box doesn't show why.

Add after the bracket: "One more dollar on bet $j$ brings, in outcome $i$, $o_{ij}$ on top of your factor $v_i$, so it is worth $\sum_i p_i\, o_{ij}/v_i$. Spread like all your money, one more dollar is worth exactly 1. So at the best split every bet that you hold is worth 1, and multiplying by $\lambda_j$ gives $\lambda_j = \sum_i p_i\, \lambda_j o_{ij}/v_i$."

### 25. 10.5, SMALL, REPEAT, severity 1: the box gives a formula that the page doesn't use and leaves out a word that it does use

Line 62 gives $f^* = p - q/(o - 1)$, which 10.5 never uses. Line 198 uses "the price of the option is just right", and "right price" (10.3) isn't in the box.

Drop the formula from "The ceiling". Add "**The right price** of an option is the price at which it pays back on average what it costs, as long as stocks have no edge ([Part 10.3])."

### 26. 10.6, SMALL, WORD, severity 1: "8,264 real years"

Lines 3, 106 and 257, and 10.8 line 234. The 8,264 slips are overlapping windows of 34 years, and 10.7's box says they are worth about 33 separate years. "In 8,264 real years" in a subtitle and a heading invites the reader to think of 8,000 years of history.

Use "a bag of 8,264 years cut from 34 real ones" in the subtitle, and "## The program of Part 10.5 meets a bag of 8,264 years" in the heading.

### 27. 10.6, SMALL, WORD, severity 1: two names for the gambler with half the edge

Line 183: "The row with 4.7% is the one for a careful gambler. It is half of the edge of the past." Line 181: "## At \$8 even a careful gambler buys none". On 10.7 the same gambler is "the doubter" (line 73). In Part 9 the "careful doubter" is a different gambler (half the stake *and* following the risk, 9.7 line 77). So the reader has three names for two people.

Replace "careful gambler" with "doubter" on 10.6 (heading and line 183): "The row with 4.7% is the one for the doubter of [Part 9.7](../favorable-games-the-test/), who believes in half of the edge of the past."

### 28. 10.6, SMALL, WORD, severity 1: an exercise without a classmate

Line 266, exercise 3: "Somebody puts 5% into options and 95% into stocks." The house rule is "a classmate bets or makes a claim".

Replace "Somebody" with "A classmate".

### 29. 10.7, SMALL, WORD, severity 1: an exercise without a classmate

Line 149, exercise 4: "Somebody wants to sell you an option: 'You can't lose more than its price, and there is no limit to what you can win!'"

Replace with "A classmate wants to sell you an option: ..." or "A classmate is told by a seller: ...".

### 30. 10.7, SMALL, WORD, severity 1: two of the "four gamblers" never buy an option

Line 2: "Four Gamblers Buy Options at the Real Prices". The saver and the holder never buy one.

Replace with "Four Gamblers Meet the Real Prices of Options".

### 31. 10.7, SMALL, WORD, severity 1: "in one January loses 54%"

Line 3, subtitle. The loss is over the year that starts in January 2018, not in January.

Replace with "and in one year loses 54%".

### 32. 10.7, SMALL, WORD, severity 1: the heading drops the condition of its own last bullet

Line 106: "## Below the ceiling, buy no options, or very few". The second bullet of the section says "If it costs about that much or less, it can have a place in your split", and 10.6's bold line limits the advice to "a price like \$8, if you don't know how deep the crashes will be".

Replace with "## Below the ceiling, compare the price with the right price, and if you can't, buy very few".

### 33. 10.7, SMALL, STEP, severity 1: the believer's program is not the one the reader has

Line 72: "They fill the bag with all the years *so far*, they look up what the option costs today, and they take the best split." The reader assumes the program of 10.6. The program of the test also knows the interest and the dividends of the day (closed box, line 132), so @tbl-test can't be rebuilt with the program on 10.6.

Add: "(Their program is the one of [Part 10.6], with the interest and the dividends of the day. The closed box below says how.)"

### 34. 10.7, SMALL, WORD, severity 1: "about \$7.40" for \$7.36

Line 128: "The right price for them is about \$7.40". The exact value is 0.07364 a \$1, so \$7.36. At two decimals it should be \$7.36, and at one, "about \$7.4".

Replace with "about \$7.36".

### 35. 10.7, SMALL, REPEAT, severity 1: the box carries a formula that is not used, and misses one image that is

Line 59 gives $f^* = p - q/(o - 1)$, which 10.7 never uses. Line 98 uses "a magnifying glass" (10.3), which the box doesn't recall.

Drop the formula. Either add "**The magnifying glass.** At its right price an option magnifies the edge of the stocks ([Part 10.3])" or cut the last sentence of line 98.

### 36. 10.8, SMALL, SYMBOL, severity 2: $D_{\text{stocks}}$ and $D_{\text{option}}$ each name two random variables

@tbl-rv rows 1 and 2 (the bag of 18 Januaries, means 1.75 and 1.13) and rows 3 and 4 (the small world, means 1.375 and 1.075) use the same symbols. Line 193 then writes $\mathbb{E}[D_{\text{stocks}}]$ and means the small world's. Line 195 is about the bag's. The letters table (line 260) gives one meaning for each. (Part 9.8 reuses $Y_k$ in the same way, but there each row says "after one of the quietest months".)

Write the small world's two as $D_{\text{stocks}}^{\text{small}}$ and $D_{\text{option}}^{\text{small}}$ in rows 3 to 5 and in line 193, or at least add "in the small world" to line 193 and give both meanings in the letters table.

### 37. 10.8, SMALL, STEP, severity 1: "the rule of Part 1 would give 0.19"

Line 193: "If stocks and options were independent, the rule of Part 1 would give 0.19." The reader has to put together two rules of 1.4 (variances add, a stretch multiplies the SD) and three numbers from the table. One line shows it.

Add: "$\sqrt{0.7^2 \times 0.044 + 0.1^2 \times 1.55} = 0.19$."

### 38. 10.8, SMALL, WORD, severity 1: 34 years here, 33 on the page before

Line 196: "Together they hold about 34 years of days." 10.7, line 126: "So they don't tell you more than 33 separate years would." Both are right (33.8 years of days, 32.8 non-overlapping years), but the reader sees two numbers for "how much the bag knows".

Replace with: "Together they hold 34 years of days, and they tell you no more than 33 separate years would."

### 39. 10.8, SMALL, WORD, severity 1: a heading that labels the rows wrongly

Line 162: "## Six random variables of an option, side by side". Two of the six rows are options. The others are stocks, your factor and its log.

Replace with "## The six random variables of Part 10, side by side".

## Stand-alone check page by page

- **10.1.** Opens on a real January with a real price, ties to 9.1's fund, and asks one question. The box gives three facts, of which the page uses one (finding 10). The three sentences say what the page taught. The cover is the line with a bend, which the last section reads. The closing pointer ("There is a ceiling, and no prize can lift it") is the opening of 10.2. Stands alone.
- **10.2.** Ties to 10.1 by its two numbers (\$1.75, five zeros). Every box item is used, the split by the chances only in the proof box. The three sentences match. The cover shows the ceiling for 10% and 25%, as the title says. The closing pointer matches 10.3's opening. Stands alone.
- **10.3.** Ties to 10.2 ("the option depends on the fund"). Every box item is used. Keeps 10.1's promise ("How can they dare?"). The cover shows the magnifying glass. The closing pointer matches 10.4. Stands alone, and it is the clearest page.
- **10.4.** Ties to 10.3. Box used. The closed box needs Part 2.1's break-even chance as price over prize, which neither box gives (finding 21), and exercise 4 needs the closed box (it says so). The cover shows the insurance but not the title's claim (finding 19). Promises 10.6 the question "Is it worth its price?", and 10.6 answers it. The closing pointer matches 10.5.
- **10.5.** Ties to 10.3 and 10.4. Uses "right price" without the box (finding 25). The three sentences and the cover overreach (finding 4). The closing pointer ("In the small world the option lost to the stocks. Is it worth its price in real years?") matches 10.6's opening.
- **10.6.** Ties to 10.5. Every box item is used. The wilder bag can't be rebuilt from the page (finding 7). It is the one page that needs more than 30 minutes. The cover shows @tbl-mistake, as the title of its last section says. The closing pointer matches 10.7.
- **10.7.** Ties to 10.6 ("a bag is not a history"). The box is used apart from the formula (finding 35). Keeps 10.1's promise of a box about the file. The believer from 2000 can't be rebuilt (finding 8). It closes the part (lines 106 to 115), which belongs on 10.8 (finding 5). The closing pointer matches 10.8.
- **10.8.** Ties to all seven pages in its first paragraph. The table's rows say where each came from, and rows 3 to 6 link the letters of 10.5's formula box. Both labs pass their checks, and every lab step says what the lab shows. The page lacks the part's conclusion (finding 5) and has one wrong line (finding 1).

## Sequence check

- **10.1's list of questions.** Line 56 names 10.2 for the ceiling, line 57 names 10.3 (hidden loan) and 10.4 (what the price can and can't tell), line 58 names 10.5 (several bets), line 59 names 10.6 (worth against price), and line 61 names 10.7 (the test) and 10.8 (the lab). Each page answers what it is named for. The question itself ("is it 5%, or 20%, or 50%?") is answered on 10.7, not on 10.8 (finding 5).
- **Promises.** 10.1's seller question → 10.3 line 91 and 10.4 line 107. 10.1's box about the file → 10.7's closed box. 10.2's footnote → 10.5's closed box. 10.3's "a real fund can end at other prices" → 10.4. 10.4's "is it worth its price?" → 10.6. 10.7's July 2010 option → the lab data. All kept.
- **The right price.** Defined on 10.3 (line 125), recalled on 10.4's box, used without definition on 10.5 (line 198), worked out from a bag on 10.6 (line 179), and named in 10.7's second bullet. It is missing from 10.8's eight lines and ten sentences, so the part's rule never reaches the summary (finding 5).
- **The two refuted rules.** "You need its loan": stated unscoped on 10.5 (finding 4) and on 10.8 (finding 1). Refuted in numbers by 10.6's @tbl-price and 10.7's test, but never in words. 10.7's "Don't buy it for the loan" is the only sentence that turns against it. "Its insurance is cheap": no page states it. 10.6's bold line ("An insurance can be worth more than it pays back on average, if it saves you from a rare but very deep loss") and 10.7's January 2018 ("A low price is no bargain") both work against it.
- **The series in ten sentences.** Each links the first page of its part (1.1, 2.1, 3.1, 4.1, 5.1, 6.1, 7.1, 8.1, 9.1), and each linked page exists. Sentence 4 is the series' main claim word for word ("no way of betting has more than a small chance of ending up far ahead of the Kelly gambler"), and nothing in Part 10 contradicts it. Sentence 10 lacks the part's rule (finding 5).
- **Links.** All resolve (see "How the numbers were checked").

## House rules

- **Semicolons and dashes.** None in the prose of the eight pages (only `\;` spacing in display maths, and the minus in $p - q/(o - 1)$).
- **Headings.** No heading has maths. A dollar sign appears only as currency (10.3, 10.6). The headings state claims, except the box titles, the lab headings and two that are labels: 10.8's "Six random variables of an option, side by side" (finding 39) and 10.4's box "The Market's chances, strike by strike". Three headings claim more than their sections hold (findings 13, 23, 32).
- **Letters.** Capitals for random variables ($D$, $V$), small for values and statistics ($d_i$, $\overline{d}$, $s$, $v_i$), Greek for fixed numbers ($\lambda_j$, $\mu$). $p$, $q$, $p_i$ and $o_{ij}$ are fixed and Latin, as everywhere in the series. Averages use `\overline`. One symbol has two meanings (finding 36).
- **Stake and bet.** *Stake* is the fraction (10.2 defines "the same share of your money ... This is your stake"). The lab's "share in options" is the same thing, in 10.2's words. *Bet* is used for the wager, and never for a fraction.
- **Exercises.** Claims are a classmate's, except two (findings 28 and 29).
- **No dollar sign in title, subtitle or description.** Holds on all eight pages ("9.01 dollars", "40 dollars", "5.57 dollars").
- **The closer.** "Bet. What. You. Know. Keep. Enough. To. Play. Again. Tomorrow." Ten words.
- **Spelling.** British "favour", "favours" in 10.8, *favorable* only as the defined word.
