# Part 9 after the split: a reader's review of pages 9.1 to 9.8

Reviewed on 2026-12-20, branch `post/favorable-games`, sources only. Nothing under `docs/` or `_freeze/` was read, nothing was rendered, and no post was edited. Figures and covers were drawn from the pages' own cells into a scratch folder, not into `posts/`.

The reader: a second-year CS student with average marks in mathematics, one introductory probability course, Parts 1 to 8 read.

Pages, in reading order:

- 9.1 `posts/favorable-games-sp500/index.qmd`
- 9.2 `posts/favorable-games-best-stake/index.qmd`
- 9.3 `posts/favorable-games-six-tosses/index.qmd`
- 9.4 `posts/favorable-games-wrong-belief/index.qmd`
- 9.5 `posts/favorable-games-wild-days/index.qmd` (new material: the calibration plot of the month's usual move, the tail counts, the closed box with a Gaussian log penalty)
- 9.6 `posts/favorable-games-follow-the-risk/index.qmd`
- 9.7 `posts/favorable-games-the-test/index.qmd`
- 9.8 `posts/favorable-games-press-play-9/index.qmd`

## Verdict per page

Words from `.venv/bin/python scripts/wordcount.py`: body / total with captions and boxes. Minutes are for this reader, with the exercises, boxes open.

- **9.1: yes, after one fix in the answers.** 1,551 / 2,135 words, one figure, one table, four exercises. About 25 to 30 minutes. Every number in prose, table and figure is right. The one wrong number is the answer \$45.70 to exercise 1 (finding 2). The opening scene (630%, \$148, 89 cents) is the best on-ramp of the part.
  - Exercises, solved before reading the answers: 1. \$79.50, $100 - 265 \times 0.205 = 45.675$, so \$45.68, and $1/0.205 = 4.88$, so 488%. The answer prints \$45.70. 2. \$105.98 both ways, as printed. 3. $\log 30.47/33.8 = 0.101$ and $\log 2.34/33.8 = 0.025$, as printed. 4. As printed.
- **9.2: yes.** 1,066 / 1,929 words, a program in two languages, one figure, a closed box, four exercises. About 30 minutes. Every number is right. Exercise 4 is answered word for word in the closed box above it (finding 20). The cover labels 265% as "the edge divided by the variance", which on this page's own numbers is 270% (finding 12).
  - Exercises: 1. 100% and 50%. 2. 200%, and $0.0504/0.1587^2 = 2.00$. 3. 51%, 2%, 200%. 4. Only the interest is left, 0.025, at 530%. All as printed.
- **9.3: yes, after the subtitle is brought into line with the body.** 1,455 / 2,087 words, one figure, two tables, four exercises. About 30 to 35 minutes. It is dense with numbers, but each step is shown. Every number is right. The subtitle says luck alone gives four best stakes from 0% to 630%, but the page shows this only for the edges, and its own section on the usual move says the risk "really did change" (finding 5).
  - Exercises: 1. 100 tosses. 2. 63 tosses, 3.9 heads, 6.2 points, edge off by 12 points (62%), and 5.9 points (63%) for a decade. 3. 12%, give or take 8.9. 4. 3.2 points. All as printed.
- **9.4: yes.** 784 / 1,387 words, one table, four exercises. About 20 minutes, the shortest page of the part, so it has room for the one sentence it needs (finding 6). Every number is right. Exercise 2 sends the reader to the wrong section (finding 25).
  - Exercises: 1. 0.038 and 0.049. 2. $\frac{7}{32}$ left, $\frac{7}{16} = 44\%$. 3. 80%. 4. As printed. All right.
- **9.5: yes, after work on the closed box and on one give-or-take.** 1,240 / 2,183 words (92 in captions), two figures, two tables, a closed box with a formula, four exercises. About 35 to 40 minutes with the box, the heaviest page of the part: five new steps (a forecast of a size, a bootstrap of one group, regression to the middle, moves counted in units, a log penalty with a density). Every number is right. The box introduces a density and the bell curve's formula in one sentence, and then compares its result to Part 8.3's 0.0310 in a way that invites a false reading (finding 3). The give-or-take of a difference, 13, uses a rule the series never taught (finding 4).
  - Exercises: 1. 0.53%, and about 0.64%, which this reader cannot read off a log axis with ticks at 0.5% and 1% (finding 33). 2. One dot, on the diagonal (the 8,495 days have a usual move of 1.1695%). 3. 0.54 days, and $36/0.54 = 67$ times. The answer says "about 70" (finding 32). 4. $0.11/0.023 = 4.8$, almost five.
- **9.6: yes.** 1,391 / 2,372 words, a program in two languages, one figure, three tables, a closed box, five exercises. About 35 to 40 minutes. Long, but each section earns its place. Every number is right, and the decomposition in the box adds up to the last digit. One heading states as a fact what the page's last section says 34 years cannot tell (finding 7).
  - Exercises: 1. A third, and the same as before. 2. A quarter, a ninth. 3. 86% and 116%. 4. 32.5%, 3.5%, 14.4%. 5. As printed. All right.
- **9.7: yes, after the subtitle.** 1,598 / 2,209 words, one table, a footnote with a bell-curve argument, five exercises. About 30 minutes. Every number in the table and the prose is right. The subtitle says the believer "ends with almost nothing", and the table says \$1.05 (finding 1). The page uses two variances of a year, 0.035 and 0.0344, and gives the best stake at an edge of 3% as 85% in the prose and 86% in the answers (finding 8).
  - Exercises: 1. With the variance 0.0344 of exercise 4 and of Parts 9.2 and 9.4 the reader gets $0.03/0.0344 = 87\%$. The answer says 86%, and the prose above says 85%. Right side of the top in every case. 2. 143% (145% with 0.0344). Left side. 3. About 40 years. 4. 0.0746. 5. As printed.
- **9.8: yes,** as a lab page for a reader who has done 9.1 to 9.7. 851 / 2,744 words and two labs. About 35 to 40 minutes. Every cell of @tbl-rv is right. The first lab's four steps ask questions and never say what the reader should have seen (finding 13), and the cover's "14 of the hundred" sits beside a lab step that says 11 (finding 38).

## How the numbers were checked

- **Every Python cell of every page** was run in order from the post's folder with `.venv-favorable-games/bin/python`, matplotlib's Agg backend, `plt.show` and `fp.save_cover` redirected to `/private/tmp/claude-501/-Users-ravikalia-Code-github-com-ml-blog/2fd1ef8f-3a7e-4114-9679-deea79376bd8/scratchpad/review9/figs/` (runner: `.../scratchpad/review9/run_page.py`). Every cell ran, and every `assert` in the pages passed: the R tab of 9.2 printed the same four lines as Python, and the R tab of 9.6 the same two lines.
- **Every number** in prose, boxes, tables, captions, exercises and answers was recomputed from `cache/sp500-days.csv.gz` (8,516 rows) in `.../scratchpad/review9/verify.py`, `extra.py` and `extra2.py`, with `favgames.sp500` for the rules of the test (`learned`, `follow_so_far`, `play` with the loan and trade costs). Where the page's number comes from a seeded draw (the thousand decades, the thousand 34-year bags, the typical worst falls, the 63-day blocks), I reran the draw with the seed 1961 of `runs/sp500_days.py` and got the JSON's values exactly. I added two draws of my own: the best stake of 1,748 and of 2,520 days drawn from the bag (finding 5), and a bootstrap of every group of @fig-risk (finding 29).
- **Labs:** `node series/favorable-games/widgets/check_part9.mjs` passes, 14262/14262. `node series/favorable-games/widgets/check_play.mjs` passes, 5138/5138. Between them they cover all four steps under the first lab (\$161, 96%, 265%, 630% and \$48, less than \$0.0001 for 2000 to 2009, tops from 0% to more than 500%, the follower at 135% and 180%) and all three steps of the play lab (+0.07%, +0.27%, +1.45%, 0.00037, 0.000137, 0.51, 0.42, 0.97, \$2.64, 11 below, 265%, 555%, 250%, 570%). I recomputed step 4 in Python too: at 135% the fall goes from 68% to 49.5% and the growth rate from 0.120 to 0.111. At 180% with "less when it is wild" it is 0.132 and 61.5%. The hill of the follower has its top at 395%, "further to the right" as the step says.
- **Figures and covers:** I looked at all seven figures and eight covers (finding 16, 19, 34 for the defects).

## Numbers recomputed and found correct

Every number not named in a finding came out as printed. In particular:

- **9.1.** 1,748 days before 2000, best stake 630%, \$1 → \$48.24, \$1,000 → \$148.13 at the end of 2000 and \$0.886 on October 9, 2002 (99.91% lost). 8,516 days, 33.8 years. \$30.47 and \$2.34. Crashes −47.5% (48%) and −55.2%. Edge 0.0370% a day, 9.32% a year. Standard deviation 1.1688% (1.1687% with ddof 0, root mean square 1.1693%), so 1.17% whichever is meant. 79.2% of days move less than that ("four days out of five"). 31.6 times. @tbl-loan and the evening rebalancing. 1.99% both ways. Answers 2, 3 and 4.
- **9.2.** $0.037/1.17 = 0.0316$, $p = 0.5158$, $0.032 \times 1.17 = 0.0374$. $3.20/1.17 = 2.735$, and edge over variance 2.706 (2.704 with the root mean square), so \$270. $\sqrt{252} \times 1.17 = 18.57$, $0.093/0.186^2 = 2.69$. The bag: 265%, 0.0252, 0.1011, 0.1504, $e^{0.1011} = 1.106$, $e^{0.1504} = 1.162$. The hill meets the savings account between 525% (0.0274) and 530% (0.0224), and crosses 0 at 555%. At 630% it is −0.099. \$1 → \$161.46. Box: $0.025 + 0.093 - 0.0172 = 0.1008$, the year's variance 0.03443, and the $\frac38$ argument. Answers 1 to 4.
- **9.3.** All twenty cells of @tbl-decades (edges +15.89%, −1.22%, +13.14%, +12.41%. Standard deviations 15.45%, 22.44%, 14.70%, 20.12%. Best stakes 630%, 0%, 585%, 295%). The thousand decades: −3.16% to 20.53%, moves 17.4% to 20.0%. 39.06 and 39.98 days, \$1.48 and \$7.40. 43.7 tosses, $\sqrt{10.56} = 3.25$, 7.4%. The brink of the 60% coin, 38.94%. 49.2 and 7.03 points, 400 years, 212.8 tosses, 80% to 450% (with or without the interest in the program). Answers 1 to 4.
- **9.4.** All fifteen cells of @tbl-belief (best stakes 0%, 85%, 175%, 265%, 340%. For example −0.1217, +0.0095, +0.0428 at 3% and 6%). 0.744 ("three quarters"). The worst fall at 265%: 95.7%, from the high of March 24, 2000 to March 9, 2009. Typical worst falls 86.2% and 55.4% (and 43.8% at 100%). Answers 1 to 4 (0.1208 and 0.0302 for the drags).
- **9.5.** 8,495 days. All fifteen cells of @tbl-wild: bounds 0.569%, 0.735%, 0.961%, 1.303%. Next-day standard deviations 0.610%, 0.728%, 0.864%, 1.169%, 1.956% (0.86% is right for the standard deviation, the JSON's 0.865% is a root mean square). Edges 3.8 ± 3.7, 9.5 ± 4.5, 10.5 ± 5.3, 8.0 ± 7.1, 14.7 ± 12.0. The difference 10.96, give or take 12.5. 64.3 points for a month. All ten dots of @fig-risk: 0.407/0.579 at the quiet end, 2.368/2.342 at the wild end, ratio 4.05. The bootstrap of the quietest tenth: 0.0277, 6.2 to 6.4 give-or-takes. The second tenth: 0.526/0.640, give or take 0.0235, 4.8 to 4.9. @tbl-tails: 2,623 (30.9%), 589 (6.9%), 139 (1.64%), and 22.9 expected. 36 moves beyond four units and 0.538 expected. The box: −3.2066, −3.0268, −3.0292, difference 0.180. Quiet years: 2017 (6.7% a year) and 1995 (8.5%) are the two quietest.
- **9.6.** The program prints 0.118 / 67% and 0.110 / 49%, in both languages. 0.143 with today. The stake's low, 17.3% on October 29, 2008, and high, 477.9% on October 12, 2017. $4.78 \times 20.5\% = 98\%$. All fifteen cells of @tbl-crashes. 125% on February 19, 24.4% on March 16, 2020, when the extra was −10.94%: 2.7% and 14.5% lost. @tbl-follower: 1.5487%, 1.1435%, 179.4%, 0.1321. The box: 0.0252, 0.1234, 0.1014, 0.1373, 0.0302, 0.0165, and every row adds up to its growth rate. The block draw: slower in 21.55% of 4,000 pasts. The claim that the follower's shortfall comes from the days after wild months also holds: on the wildest fifth the follower gets 0.0230 a year less from the edge, on the two quietest fifths 0.0128 more, total 0.0221. Answers 1 to 5.
- **9.7.** All twenty cells of @tbl-test, recomputed with the costs: \$1.70, \$7.98, \$1.05, \$3.46, \$3.51 and \$1.52, \$12.78, \$28.55, \$11.90, \$9.15, with falls 0, 55, 98, 75, 64 and 0, 55, 80, 51, 32%. The believer's stakes 630%, 425%, 305%, 180% in January 2000 to 2003, and \$0.037 left in January 2003. Factor 27.2. 6,768 days, 169.1 tosses. 0.0493 and 0.3088 a year, 56.3%, 69.3%, 82.4%, 106.0 years, and the footnote's 0.31, 0.16, 56%. 0.1319 and 0.1332 at 165% and 365%. 60/40: 0.0749 and a fall of 36.1%. 504 tosses in 80 years. Answers 3 to 5.
- **9.8.** Every cell of @tbl-rv: −10.94% (March 16, 2020) to +14.52% (October 13, 2008). 0.037%, 0.000137, 1.17%. $4pq\,s^2 = 0.000137$, $2s\sqrt{pq} = 1.168\%$. 9.3%, 0.0344, 18.6%. $25.2\,s^2 = 0.00344$, $s\sqrt{25.2} = 5.87\%$. 0.0149%, 0.0000372, 0.61%. 0.0584%, 0.000383, 1.96%. 0.309, 0.069, 0.016, mean 0.039, variance 1.23, SD 1.11. 127 days beyond 3.51%, 23 expected. The costs box: top at 235%, 0.1339. $R_k$ from 0.216% to 5.95%. The cover's 0.101 and its 14 below \$1 with the seed 1961.

## What I could not check

- The data themselves. I did not rerun `runs/fetch_sp500.py`, so the CSV's returns and bill rates are taken as given (the S&P figures quoted from memory agree: −10.9% on March 16, 2020, +14.5% on October 13, 2008).
- October 19, 1987 (−20.5%) is before the CSV starts. It is the S&P 500's well-known fall of 20.47%, which I did not check against a source.
- The outside remarks: Merton 1969 and 1980, Thorp's use of the rule, Moreira and Muir's finding, Jorion and Goetzmann's 39 markets, that SPY is the oldest exchange-traded fund on the S&P 500, the 50% margin of American brokers, the age of the New York exchange, and that banks advise 60/40. All five cited works are in `references.bib`.
- The labs in a browser. Their numbers are covered by the two node checks.

## Findings, most serious first

| Page | WRONG | STUMBLE | SMALL |
|:--|:-:|:-:|:-:|
| 9.1 | 1 | 0 | 6 |
| 9.2 | 0 | 0 | 4 |
| 9.3 | 0 | 1 | 2 |
| 9.4 | 0 | 1 | 4 |
| 9.5 | 0 | 2 | 8 |
| 9.6 | 0 | 1 | 4 |
| 9.7 | 1 | 0 | 1 |
| 9.8 | 0 | 0 | 4 |
| **All** | **2** | **5** | **33** |

### WRONG

**1. 9.7, subtitle, line 3. WRONG, severity 2.**
"Start in 2000, and the believer ends with almost nothing."
@tbl-test, the heading at line 91 and line 93 all say the believer ends with \$1.05, five cents more than the dollar they started with. They were close to nothing in March 2009 (2.2 cents), not at the end. A reader who reads the subtitle first and then the table thinks one of them is a typo.
Replace with: "Five gamblers play fair for 27 years: only the past, and loans and trades that cost money. Start in 2000, and the believer falls 98% on the way and ends with \$1.05, less than the saver. Start three years later, and the believer wins by far"

**2. 9.1, answer 1, line 176. WRONG, severity 1.**
"With 265% you lose $2.65 \times 20.5\% = 54.3\%$, so \$45.70 are left."
$2.65 \times 20.5\% = 54.325\%$ exactly, so \$45.675, which is \$45.68 to the cent. The page rounds the loss and then prints cents. The reader who works exactly gets \$45.68 and thinks they slipped.
Replace with: "With 265% you lose $2.65 \times 20.5\% = 54.325\%$, so \$45.68 are left."

### STUMBLE

**3. 9.5, the closed box "A log-loss for a forecast of the risk", lines 194 to 202. LOST, severity 2.**
"A bell curve gives no chance to one exact move, but it gives a *density*. The penalty for a move $y$ is minus the log of the density at $y$: $\log r + \frac{y^2}{2r^2} + \frac12\log(2\pi)$" and "It is the same kind of number as the 0.0310 of Part 8.3: the difference of two log-losses."
Two problems. First, *density* is new to the series, and the formula of the bell curve has never been shown. Part 5.5 gave only that its top is 0.399 divided by the standard deviation. So the reader cannot see where the three terms come from. Second, on Part 8.3 the 0.0310 was the average step of the log of your money in a bet against the Market (line 186 there: "every half-hour adds 0.0310 to the log of your money"). "The same kind of number" invites the reader to read 0.18 as money: $e^{0.18} = 1.2$, 20% a day. Nobody bets here.
Replace the sentence about the density with: "A bell curve gives no chance to one exact move, but it gives a *density*, the height of the curve at that move. For a bell curve around 0 with the standard deviation $r$ the height at $y$ is $\frac{1}{r\sqrt{2\pi}}\,e^{-y^2/(2r^2)}$. At $y = 0$ that is $0.399/r$, the top of the curve from Part 5.5. The penalty for a move $y$ is minus the log of this height:"
Replace the last sentence with: "Like the 0.0310 of Part 8.3, it is the difference of two log-losses. But there it was what your money grew by in a bet against the Market. Here nobody bets on the size of a move, so 0.18 is a score, not money."

**4. 9.5, line 121. STEP, severity 2.**
"Compare the wildest months with the quietest ones: 15% against 4%. The difference is 11 points, give or take 13."
The table gives the two give-or-takes, 12 and 4. This reader adds them and gets 16, or takes the larger and gets 12. That the variances of independent numbers add (so $\sqrt{12^2 + 4^2} = 12.6$) is not on any page they have read. The number is right (12.5).
Replace with: "Compare the wildest months with the quietest ones: 15% against 4%. The difference is 11 points. Its give-or-take is not $12 + 4$: for two independent numbers the variances add, so it is $\sqrt{12^2 + 4^2} = 13$ points. So this table can't tell you whether the edge is larger after a wild month."

**5. 9.3, subtitle, line 3, and 9.8, line 3 of "Part 9 in eight lines", line 269. STUMBLE, severity 2.**
9.3: "Four decades of the same stock market give four best stakes, from 0% to 630%. Luck alone can do that". 9.8: "so luck alone can make the best stakes of four periods run from 0% to 630%."
The page shows luck at work only on the *edges* (@fig-decades, the heading at line 96). Its own section at line 130 says the usual move "really did change from decade to decade", and the best stake has the move squared in it. So the reader cannot tell from the page whether luck alone explains the best stakes, and the page half says it doesn't. The claim is in fact true, but nothing on the page shows it: in my draw of 1,748 days from the bag, 95% of the best stakes lie between 0% and 665%, and for 2,520 days between 0% and 600% (the JSON's `redrawn_ten_years` agrees). Two of the "decades" are seven years.
Either add after line 126: "Ask the program for the best stake of each of the thousand decades as well. 95% of its answers lie between 0% and 600%." and keep the subtitle with "Four periods" in place of "Four decades". Or change the subtitle to: "Four periods of the same stock market give four best stakes, from 0% to 630%. Their edges could differ that much by luck alone: for your edge, a year on the stock market tells you as much as six tosses of a coin", and line 3 of 9.8 to: "For your edge, a year on the stock market is worth about six tosses of a coin, so luck alone can make the edges of two decades as different as 16% and −1%."

**6. 9.4, line 103, line 109, and the subtitle, line 3. WHY, severity 2.**
"If you bet half, every move of your money is half as large, and your worst fall is typically about 55%." The three sentences: "Half the stake also halves every move of your money, so that your worst fall is typically about 55% and not 86%." The subtitle: "it halves the ride as well".
The reader halves 86% and expects 43%. The page then says 55%, with "so that" as if it followed. A fall is many days multiplied, so halving each day's move does not halve the fall. In logs, which this reader knows, 86% is a log of −1.97, half of that is −0.98, a fall of 62%, and the smaller drag of the half stake takes it to about 55%.
Replace line 103's last sentence with: "If you bet half, every move of your money is half as large, and your worst fall is typically about 55%. That is not half of 86%. A fall is many bad days multiplied together, and in logs half the stake roughly halves it: 86% is a log of −1.97, half of that is a fall of 62%, and the smaller drag takes it down to 55%."
Line 109: "Half the stake also halves every daily move of your money, and it makes the typical worst fall 55% and not 86%." Subtitle: "and it calms the ride as well".

**7. 9.6, heading, line 204. STUMBLE, severity 2.**
"## With the same ride, the follower grows faster"
Present tense, as a fact about the rule. Thirty lines later the bold claim at line 246 says "Whether it also makes you richer, 34 years can't tell you", and in more than one past in five the follower with the same ride grows more slowly. Read as a list, the headings contradict each other. The page's description says "grew".
Replace with: "## With the same ride, the follower grew faster"

### SMALL, severity 2

**8. 9.7, lines 130, 132, 159 and 160 against line 152. SMALL, severity 2.**
"The variance of a year is $0.186^2 = 0.035$. So if your edge is 3.5% a year, the best stake is $0.035/0.035 = 1$" and answer 1 "$0.03/0.035 = 0.86$, or 86%", against exercise 4 on the same page, "the variance 0.0344", and line 130 "With an edge of 3% the best stake is 85%".
One page, two variances of a year, and three best stakes at an edge of 3%: 85% (the bag, line 130 and Part 9.4), 86% (answer 1), and 87%, which is what the reader gets with the 0.0344 of exercise 4, of 9.2 and of 9.4. All three are defensible, but the reader is not told why they differ.
Use 0.0344 throughout. Line 132: "The variance of a year is 0.0344, as on Part 9.2. So if your edge is 3.4% a year, the best stake is $0.034/0.0344 = 1$, and that is 100%. With every edge above 3.4% the holder is on the left side." Answer 1: "On the right side. The best stake would be $0.03/0.0344 = 0.87$, or 87%. (The program on the bag of Part 9.4, which tries stakes in steps of 5%, says 85%.) But 100% is so close to the top that you lose next to nothing." Answer 2: "$0.05/0.0344 = 1.45$, or 145%."

**9. 9.1, line 156, and 9.2, line 63, against 9.8, line 204. SYMBOL, severity 2.**
9.1: "We write $Y_k$ for the extra of day $k$." 9.8: "The 8,516 extras that we have seen are known numbers, so they get small letters ... $Y_k$ is one slip that is still to be drawn from the bag."
On 9.1 and 9.2 the capital $Y_k$ is the extra of any day, including the 8,516 known ones, which breaks the house rule that 9.8 then states. The reader meets the rule seven pages after the letter.
9.1, line 156: "We write $Y_k$ for the extra of day $k$. Before the day it is a random number, which chance has still to decide, so it gets a capital letter, as every random number does in this series."

**10. 9.6, the closed box, line 225. WORD, severity 2.**
"For each day, take the stake of the day times the edge of the day, which is what stocks brought on it above the interest."
Everywhere else in Part 9 the *edge* is the average of the extras. Here it is one day's extra. The table and three sentences of the box rely on this sentence.
Replace with: "For each day, take the stake of the day times the extra of the day, which is what stocks brought on it above the interest."

**11. 9.5, line 125. STEP, severity 2.**
"After one month your guess for the edge of a year is usually about 64 points off, and it takes centuries until it is good."
No working is shown, and the box lists the square-root rule for this purpose. The number is right ($252 \times 1.17\%/\sqrt{21} = 64.3$).
Replace with: "After one month your guess for the edge of a year is usually about 64 points off: a month is a twelfth of a year, so by the rule of [Part 9.3](../favorable-games-six-tosses/) it is $18.6 \times \sqrt{12} = 64$ points off. It takes centuries until it is good."

**12. 9.2, the cover, line 274, and 9.8, line 268. SMALL, severity 2.**
The cover: "the best stake: 265% / the edge divided by the variance". 9.8: "On the stock market the best stake is the edge divided by the variance: 265% for the 34 years."
On 9.2 the edge divided by the variance is 270% (the coin) and the bag's top is 265%. The page is careful to tell the two apart. The cover and the summary line merge them.
Cover: `f"the best stake of the bag: {top:.0%}\nthe edge divided by the variance: 270%"`. 9.8 line 2: "On the stock market the best stake is the edge divided by the variance: 270% for the 34 years, and 265% for the program that uses the bag of all the days."

**13. 9.8, the four steps under the first lab, lines 178 to 183. SMALL, severity 2.**
"Do it, guess what you will see, and only then read on." Then step 1 ends "But look at your worst fall.", step 2 "What became of your dollar?", step 4 "What happens to your worst fall, and what to your growth rate?", and nothing follows. The play lab's steps say what the reader should see. These don't, so the reader can't check their guess.
Add: step 1 "... But look at your worst fall: 96%." Step 2 "... What became of your dollar? Less than a hundredth of a cent." Step 3 "The top jumps between 0% and more than 500%." Step 4 "Your worst fall shrinks from 68% to about 50%, and your growth rate drops a little, from 0.120 to 0.111. ... Now raise the stake to 180%. The growth rate is 0.132, more than with 135% on every day, and the worst fall, 61%, is still smaller." (Python on the CSV. `check_part9.mjs` asserts the directions.)

### SMALL, severity 1

**14. 9.1, line 117, against 9.2, line 106. WORD.**
9.1: "So a day is like the toss of a coin." 9.2: "But a day on the stock market is not a coin. It has more than two sides."
Replace 9.1's sentence with: "So a day is like a toss: chance decides it, and it comes again and again. (Unlike a coin, it has many sides. [Part 9.2](../favorable-games-best-stake/) deals with that.)"

**15. 9.1, line 81. WORD.**
"These payments, the *dividends*, are put back into the fund."
The fund pays them out. The data (Yahoo's adjusted close) count them as reinvested.
Replace with: "We count these payments, the *dividends*, as if they were put back into the fund."

**16. 9.1, @fig-history, caption line 89, and the cover. CROWDED.**
"The grey bands are four crashes."
The crash of 2020 lasted 33 days, and in the figure and on the cover it is a hairline that reads as a grid line. The reader counts three bands.
Caption: "The grey bands are four crashes. The one of 2020 lasted only a month, so it is a thin line." Or draw each band at least 60 days wide.

**17. 9.1, line 128. WORD.**
"So the edge is not a mistake that the Market has overlooked."
In Part 8 *the Market* with a capital M is one named forecaster. Here it means all investors.
Replace with: "So the edge is not a mistake that everybody else has overlooked."

**18. 9.1, the cover, lines 193 to 209. SMALL.**
The cover's title is the first section's claim, "Stocks won by far, but not quietly". The page's title claim, "A day on the stock market is a toss", is not on it. Either retitle the cover "34 years of tosses: stocks won by far, but not quietly", or draw the 8,516 extras as a histogram with the edge and the usual move marked.

**19. 9.2, the cover, line 276. CROWDED.**
`ax.text(0.15, rates[0] + 0.006, "the savings account", ...)`: the "th" of "the" sits on the purple hill where it starts at 0%. Move the label to `x=0.6` or above the line further right.

**20. 9.2, exercise 4, line 245. REPEAT.**
"With the hill as a formula (in the closed box above), say what is left of the growth rate at twice the best stake."
The box's last paragraph (line 230) says it word for word: "At twice the best stake, the gain has doubled and the drag is four times as large. Then the two are equal, and only the interest is left."
Replace with a new case that also prepares Part 9.7's fog: "4. With the hill as a formula, what share of the growth above the savings account is left at one and a half times the best stake? Compare it with half the best stake. Where does @fig-hill show the two?" Answer: "Count the gain at the top as 1. At 1.5 times the stake the gain is $\frac32$ and the drag $\frac94 \times \frac12 = \frac98$, so $\frac38$ is left, three quarters of the $\frac12$ at the top, the same as at half the stake. On @fig-hill the hill is 0.118 high both at 132.5% and at 400%." (On the bag, 0.1183 and 0.1185.)

**21. 9.2, description, line 4, and 9.8, line 227. WORD.**
"A program that draws from a bag of all 8,516 days finds 265%." and "This is why the program draws from the bag and not from the coin."
The program of 9.2 draws nothing. It takes the mean of the log factor over every slip. On 9.3 *drawing* means the bootstrap, so the word is taken.
9.2: "A program that averages over a bag of all 8,516 days finds 265%." 9.8: "This is why the program uses the bag and not the coin."

**22. 9.3, the cover title, line 228, and line 94. WORD.**
"The best stake, according to four decades of the stock market". Two of the four periods are seven years. Line 82 says so, the cover and the subtitle don't. Also, the cover shows the first section, not the page's title claim (six tosses), which is acceptable because line 94 points at it.
Replace with: "The best stake, according to four periods of the stock market".

**23. 9.3, lines 138 and 142 and @tbl-forty (line 146), and 9.2, lines 70 to 93. WORD.**
"The number that counts is the edge divided by the move." In Part 9 *move* means both one day's change (9.5: "the move of the day", "count every move in units") and its standard deviation (the *usual move*). 9.2 and 9.3 write the bare word for the second.
Write "the usual move" in 9.2's formulas ($p - q = \text{edge}/\text{usual move}$) and in 9.3's line 138 and the table's last header ("Edge divided by the usual move").

**24. 9.4, line 101. WORD (house rule: *stake* is the share, *bet* the dollars).**
"There is a second reason for the half bet, and that is the ride."
Replace with: "There is a second reason for the half stake, and that is the ride."

**25. 9.4, exercise 2, line 114. LOST.**
"(Count the gain at the top as 1, as in the section on three quarters.)"
That section (line 89) counts the gain as 4 and the drag as 2. The gain counted as 1 is in 9.2's closed box.
Replace with: "(Count the gain at the top as 1 and the drag as $\frac12$, as in the closed box on [Part 9.2](../favorable-games-best-stake/).)"

**26. 9.4, lines 83 and 89. REPEAT.**
The three quarters are explained three times in a row: line 83 ("at half of it the gain is half as large and the drag only a quarter"), the whole section at line 89 (4, 2, 0.5, 1.5), and before that 9.2's closed box ($\frac12$, $\frac18$, $\frac38$). Cut the last sentence of line 83 ("It is so for every best stake: ... as in Part 2.2.") and let the section say it.

**27. 9.4, heading, line 87, and line 83. WORD.**
"Half the stake keeps three quarters of the growth"
It keeps three quarters of the growth *above the savings account* (0.093 of 0.125). Of the growth rate itself, which is what @fig-hill on 9.2 shows, it keeps 79% (0.118 of 0.150). A reader who checks on the hill finds the wrong fraction.
Line 83: "The half stake still earns 0.093 more than the savings account. That is three quarters of what the full stake earns above it."

**28. 9.5, the box "What you need", lines 65 to 76. Joint.**
The page uses the bell curve three times (the 32%, 4.6% and 0.27% of line 177, @tbl-tails, and the density of the closed box) and does not list it. 9.7, which uses it once, in a footnote, does.
Add the item from 9.7's box: "**The bell curve.** A sum of many independent draws is spread like a bell curve around its mean, as the number of heads in a long game is. Its top is 0.399 divided by the standard deviation ([Part 5.5](../favorable-games-the-learner/))."

**29. 9.5, line 165. SMALL.**
"From the fourth group on, the dots lie close to the diagonal."
By the page's own test, the fourth group is not close. Its dot is 0.69% said and 0.75% came. A bootstrap of its 849 days, done as the page does it for the first group, gives a give-or-take of 0.022, so the dot is 2.6 give-or-takes above the diagonal. From the fifth group on, no dot is more than 1.9 give-or-takes off.
Replace with: "From the fifth group on, the dots lie close to the diagonal."

**30. 9.5, line 117 and the annotation of @fig-risk (line 146), and @tbl-wild's middle header (line 107). WORD.**
"After a quiet month the next day moves by 0.6%" (the quietest *fifth*, 0.61%) and the figure's "after the quietest months: the month said 0.41%, and 0.58% came" (the quietest *tenth*). The same words give two numbers on one page, and "three times" in one place becomes "four times" in another. Also, the header "The usual move of the next day" gives one day a usual move.
Line 117: "After the quietest fifth of the months the next day moves by 0.6%, and after the wildest fifth by 2%." Annotation: `"after the quietest tenth of the months:\n..."`. Header: "The usual move of the days that came next".

**31. 9.5, line 169. WHY.**
"A month lands in the quietest group partly because the market was calm, and partly because its 21 days happened to be calm by luck. The next day doesn't share that luck."
The reader asks at once why the same luck doesn't make the wildest group miss the other way. It doesn't (2.37% said, 2.34% came). The page should say why, or say that it doesn't know. (I did not test an explanation. Two candidates: the standard deviation of 21 days is skewed, so luck pushes it down more often than up, and wild stretches last longer than a month.)

**32. 9.5, answer 3, line 225. SMALL.**
"36 days are about 70 times as many."
$36/0.54 = 66.7$, and $36/0.538 = 66.9$. Replace with: "36 days are about 67 times as many."

**33. 9.5, exercise 1, line 214. STEP.**
"What does @fig-risk say that you should expect instead?"
The answer, 0.64%, cannot be read off a log axis that has ticks only at 0.5%, 1% and 2%. The number appears only in exercise 4.
Add to the exercise: "(The second dot from the left is the group of months that said about 0.53%.)" and to the answer: "In @fig-risk that dot is a little above 0.6%. Exercise 4 has the exact number, 0.64%."

**34. 9.5, the cover, line 254. CROWDED.**
"after quiet months, more risk came than the month said" crosses the y-axis line: the "f" of "after" and the "a" of "than" sit on the axis. Move it right, `x=0.0052`, or set `ha="left"` at `x=0.0034`.

**35. 9.6, the box "What you need", line 73, and the program's output, lines 116 to 119. Joint.**
"**The worst fall** ... At 265% it was 96% in these 34 years". The page never uses this item, and the program prints worst falls of 67% and 49% that the prose never mentions.
After the program, add: "The follower's worst fall in the 34 years is 49%, against 67% for the steady gambler and 96% for the full stake of 265%."

**36. 9.6, line 218. SMALL.**
"(The box below has the sums.)"
The box has the three-part accounts, not the sums that show the shortfall comes from the days after wild months. Those sums exist and support the claim.
Add to the box after "so they get only 0.101": "Split the days into fifths by the month before them, as on Part 9.5. On the wildest fifth the follower gets 0.023 a year less from the edge than the steady gambler, and on the next fifth 0.009 less. On the two quietest fifths their large stakes bring 0.013 more. Together that is the 0.022."

**37. 9.6, "Part 9.6 in three sentences", line 252. WORD.**
"in more than one past in five that is drawn from the bag, the follower grows more slowly."
The draw compared the follower with *larger stakes*, 179%. The plain follower (132.5%) grows more slowly in the real past already.
Replace with: "in more than one past in five that is drawn from the bag, the follower with the steady gambler's ride grows more slowly."

**38. 9.8, the cover, line 327, against step 2 of the play lab, line 255. SMALL.**
The cover: "14 of the hundred end below \$1". Step 2: "Of the hundred gamblers, 11 are below where they started, after five years." Same game, same page, two numbers, with no word that these are two different hundred.
Draw the cover's hundred with the lab's own draws, or label it "14 of these hundred end below \$1" and add to step 2: "(The hundred on the cover are another draw, and there 14 end below.)"

**39. 9.8, "Nobody can avoid one bet", lines 259 to 261. SMALL.**
The last section before the summary is a bridge to Part 10. What Part 9 concluded (don't borrow if you don't know your edge, stay left of the top) is in line 7 of the eight lines only.
Start the section with: "So Part 9 answers the question of January 2000: you don't know your edge, so stay on the left side of the hill, and don't borrow. Even that is a bet."

**40. 9.8, the table of letters, line 294, against 9.3, line 164, and 9.7, answer 3, line 161. SYMBOL.**
"$n$ — a number of days — 252 in a year". On 9.3 and 9.7 $n$ is a number of years ("After $n$ years you are usually $\sqrt{n} \times 18.6$ points off") and on 9.3 also a number of tosses.
Replace the row with: "$n$ — a number of days (252 in a year). On Parts 9.3 and 9.7 also a number of years or of tosses, as the sentence says."

## Stand-alone check page by page

- **9.1.** The box gives the stake and the factor, the growth rate and the standard deviation, and the page uses all three (the growth rate in exercise 3). It also mentions Breiman, the Kelly gambler and Parts 3 and 4 as context. Part 3.4's description agrees with what 9.1 says they proved. The opening scene is the hook for the whole part and stands alone. The three sentences say what the page taught. The cover shows a section's claim, not the title's (finding 18). The closing pointer ("How much would Kelly put into stocks?") matches 9.2's opening.
- **9.2.** All six items in the box are used. The closed box uses gain minus drag from Part 2.2, which is not in the "What you need" box but is restated inside the closed box. Fine. The box item "the brink ... back at 0" is about Part 2.2's coin, and the body correctly says "back where you would be with the savings account". The three sentences are right. The pointer to 9.3 matches.
- **9.3.** All six items used, and nothing used that they don't give. The page is self-contained. Pointer to 9.4 matches.
- **9.4.** All five items used. "The hill" is used weakly, only through the table's right side. Pointer to 9.5 matches.
- **9.5.** All six items used. The bell curve is used and not listed (finding 28). The closed box leans on Part 8.3's 0.0310 without saying what it was (finding 3). Answer 2 leans on Part 8.5's 41.6% forecaster, which is enough as a pointer. The three sentences are right. Pointer to 9.6 matches.
- **9.6.** Six of the seven items used. The worst fall at 265% is not (finding 35). Pointer to 9.7 matches.
- **9.7.** All seven items used: the bell curve in the footnote, the six tosses in "169 tosses". The page also uses 9.4's "85% at an edge of 3%" and 9.2's formula in exercise 4, which restates its numbers. Pointer to 9.8 matches.
- **9.8.** A lab page with a list of where each row of @tbl-rv came from instead of a box. Each pointer is right ("the extra of $n$ days added up" is on 9.2's "A day and a year give the same best stake"). $L_n$ in the play lab is Part 1's letter, which "the letters of Parts 1 to 8 keep their meaning" covers.

## Sequence check

- **9.1's list (lines 57 to 61) against the pages.** Each step names its pages, and each page answers what it is named for: 9.1 sets up the game, 9.2 finds the formula, 9.3 shows how little the past says about the edge, 9.4 what to do about it, 9.5 how much the last month says about the risk, 9.6 uses it, 9.7 is the fair test of 27 years with costs (26.9 years, January 3, 2000 to November 30, 2026), 9.8 is the lab. Every promise inside the pages is kept: 9.1's "In the test at the end it will cost more" (9.7, 1% a year), 9.3's "We come back to it after the edge" (9.5), 9.5's "That matters on Part 9.6" (9.6, line 186), 9.6's "in the test of Part 9.7 nobody may use it" (9.7's careful doubter takes the mean over the days so far). 9.6's "(The box below has the sums.)" is kept only in part (finding 36).
- **Openings and closing pointers.** Every closing pointer matches the next page's opening, 9.1 → 9.2 through 9.7 → 9.8.
- **"Part 9 in eight lines" against the pages.** Lines 1, 4, 5, 6, 7 and 8 agree with their pages. Line 2 calls 265% the edge divided by the variance (finding 12). Line 3 claims what 9.3 does not show (finding 5).
- **The same quantity across pages.** One value each everywhere, except the variance of a year (0.0344 on 9.2, 9.4, 9.7 exercise 4 and 9.8, 0.035 on 9.7 lines 132 and 159 to 160), the best stake at an edge of 3% (85% on 9.4 and 9.7 line 130, 86% in 9.7's answer 1), and the quiet end of 9.5 (0.61% for a fifth, 0.58% for a tenth). See findings 8 and 30.
- **The titles on their own numbers.** All eight hold. "A Day on the Stock Market Is a Toss" holds as a picture that 9.2 then refines. "The Best Stake Is the Edge Divided by the Variance": 270% by the formula, 265% on the bag, one grid step apart. "A Year ... Is Worth Six Tosses": $252/40 = 6.3$. "What a Wrong Belief Costs, and Why You Bet Half": @tbl-belief. "The Last Month Is a Good Teacher of the Risk": the wildest tenth said 2.37% and 2.34% came, with the quiet end and the tails as the stated exceptions. "Twice as Wild, Half the Stake": the rule of the page. "One History Is One Game": a factor of 27 between starts three years apart. "Thirty-Four Years of Wall Street": 33.8 years.
- **Comparisons and advice, tested on the pages' numbers.** All hold: the half stake beats the full one at an edge of 6% (0.049 against 0.037), 100% beats the half stake at 3% (0.013 against 0.009), the follower loses less than the steady gambler in all four crashes and less than the holder in all four (by 0.5 points in the first), the saver beats the believer from 2000, the doubter ends behind the holder both times, the careful doubter falls less than the doubter both times and ends richer once (\$3.51 against \$3.46) and poorer once, the growth rate is 0.13 both 100 points left and right of the top, and 60/40 falls 36% and grows at 0.075. The one advice the test contradicts, "don't borrow", loses to the believer from 2003 (\$28.55 against \$12.78), and the page says so ("One history is one game").

## House rules

- **No semicolons and no dashes as punctuation in prose:** clean on all eight pages. The only semicolon outside code is LaTeX spacing (`\;` in 9.2's formula, line 223). En dashes appear only in ranges of years.
- **Headings state claims and contain no maths:** no heading has maths. Every section heading of 9.1 to 9.7 states a claim. Not claims: the closed boxes "A log-loss for a forecast of the risk" (9.5, line 192) and "The follower's accounts: where the three growth rates come from" (9.6, line 221), and on the lab page "Choose the years and the stake, and watch the top wander", "Where the numbers come from, and what they leave out", "Seven random variables of the stock market, side by side" and "The same random variables, in a game that you can play", which follow the pattern of earlier lab pages. The 9.6 heading at line 204 states a claim that a later section undoes (finding 7).
- **Letters:** capital $Y_k$, $C_k$, $R_k$, $\overline{Y}_{2520}$ for random variables, small $y_i$, $s$, $r$, $p$, $q$ for known numbers, Greek $\mu$ for the fixed growth rate, averages drawn with `\overline`. Two breaks: $Y_k$ for the known past days on 9.1 and 9.2 (finding 9), and $n$ for days, years and tosses (finding 40).
- ***Stake* = the share, *bet* = the dollars:** kept, except "the half bet" on 9.4 (finding 24). "Bet half" as a verb is used throughout, as in the earlier parts.
- **Claims in exercises are made by "a classmate":** 9.1 exercise 4, 9.3 exercise 3, 9.4 exercise 4, 9.6 exercise 5 and 9.7 exercise 5. No exercise puts a claim in anyone else's mouth.
- **The one-line closer:** "If. You. Can't. See. The. Top. Keep. To. The. Left." Ten words, and it matches 9.7's bold claim.
