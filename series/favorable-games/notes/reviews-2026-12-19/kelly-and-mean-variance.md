# Review: "Kelly and Markowitz" (kelly-and-mean-variance)

Read: `page.md` whole, `cover.png`, `fig-parabola.png`, `tbl-rv.png`, `play-5.png`, `play-sweep.png`, `../sheet.md`.
Computed with `work/review2.py` and `work/extra.py` in the review folder. Every "I get" below comes from those two scripts.

Note on this file: an earlier report (written 17:18 the same day) stood at this path. This pass was done independently from the page, and then compared with it. Everything the earlier report found is kept here where I could confirm it by my own reading or computation. The findings marked **NEW** were not in it.

Reproduced, needs no change: the two log checks (0.0953, −0.1054), the footnote (0.04, 0.0016, 0.0384), every cell of @tbl-coins, @tbl-moments, @tbl-race and @tbl-bold, 0.14 ÷ 3.03 = 4.6%, the all-in mean 0.2 and variance 0.96, the three answers of "Try it yourself", rows 1 to 3 of @tbl-rv, 0.111 and 0.088 in the box, and the lab numbers that the screenshots show (+0.0201, +0.0200).

---

## Step 1. The reader's audit

| # | First words | Label | What is missing | Sev |
|---|---|---|---|:-:|
| A1 | "*This post belongs to the series [Favorable Games]" | WORD | The line names Part 1, Part 9 and Many Horses. The post also leans on Part 10 (the small world, the option, "two lines") and on the golf posts. A reader who stopped at Part 8 has read none of Part 9, Part 10 or Many Horses, and the line does not say "read them first". | 2 |
| A2 | "2. That is Markowitz's rule with one particular taste" | WORD | "return" (item 1), "taste for risk", "edge over variance" and "the losing bet of the race with a cut" come before any of them is explained. | 1 |
| A3 | "3. The two rules part when a bet is large" | WORD | "Small bet" and "large bet" are never defined. In section 1 "small" is a small return $x$. Here "large" is a large stake. In the last section a bet is "not small" "however small the stake". Three meanings. | 2 |
| A4 | "Take the 60% coin of Part 1 at even money" | SYMBOL | $X$ is fixed here as the gain per dollar *that you own*. Later ($X_i$ in the box, "A dollar on a golfer … earns $-1$ or $+250$") the same letter and word mean the gain per dollar *staked*. | 2 |
| A5 | "Kelly wants the mean of $\log(1 + X)$ to be large." | WORD | The fact $\log(1+x) \approx x - x^2/2$ is true only for the natural log. The page never says which log it is. This reader knows log base 2 best, tries $\log_2 1.1 = 0.1375$, and the "Try it" fails. How small "small" is, is not said either. | 2 |
| A6 | "Try it. With $x = 0.1$ the log is 0.0953" | STEP | "That amount is the reason why a gain of 10% does not repair a loss of 10%" is asserted. The check is missing: $1.1 \times 0.9 = 0.99$. | 1 |
| A7 | "The first term is the mean of your return." | CROWDED | Three ideas in one paragraph: naming the two terms, recalling the variance, swapping the mean of the square for the variance. The exact relation sits in a footnote. "If the mean of $X$ is small" is a second kind of smallness (small next to the spread), and the bold line drops it. | 2 |
| A8 | "**For small bets, the growth rate is the mean" | STEP | The bold rule says "half of its variance". The very next formula uses half the *mean of the square*. The switch is silent. See E1. | 2 |
| A9 | "For the coin, the return is $+f$ with chance 0.6" | STEP | The top of the parabola comes without its step (the slope $0.2 - f$ is 0 at $f = 0.2$). "Exactly" is not explained, and it holds for the mean square only. Numbers only, no letters (Step 5b). | 2 |
| A10 | "Up to a stake of 40% the two curves" | WORD | "Keep this picture for the last section" means a later section (and it is not the last one, "Where utility comes in" is). Five lines on, "Put this next to the last section" means the one before. | 1 |
| A11 | "as large as possible, and the number $\gamma$ (gamma)" | STEP | The words do not fit the formula. See E4. Also three names for one thing within ten lines: "dial", "risk aversion", "taste for risk". | 2 |
| A12 | "Put this next to the last section. Kelly's" | STEP | "The same expression" is true only after $\mathbb{E}[X^2]$ has been swapped for the variance, and only roughly. The sentence says neither. | 1 |
| A13 | "Three things in this series follow from that" | STEP | "Each took a whole part to find": edge over variance and half Kelly are both Part 9, and the third is a companion post, not a part. | 1 |
| A14 | "Take a single bet, and call what a" | CROWDED | Three jumps in one paragraph: why the variance goes with $f^2$ (a stretch by $f$), what "the variance of the bet" is (of what one dollar in it earns), where the top comes from (slope $\text{edge} - \gamma f \times \text{variance} = 0$). No check with numbers follows. The 60% coin would do: edge 0.2, variance 0.96, stake 20.83%. | 2 |
| A15 | "How good is it? The 8,516 days of" | LOST | "Usual move" is a Part 9 word, not explained (it is the standard deviation). The reader is not told to square it. Nobody says that 2.70 is a stake of 270%, with borrowed money. The printed inputs give 2.69 (E7). "Tries every stake on every day and takes logs" cannot be pictured. | 2 |
| A16 | "bets = [" (code of @tbl-coins) | WHY | The cell calls `coin(p, o)`, which the page never shows. It prints a table and computes nothing that the reader can see. Same for the other three cells (`cov_race`, `mean_race`, `k_race`, `m_race`, `growth`, `P`, `R`, `bold`, `k_world`, `PW`, `RW`). The two formulas that @tbl-coins compares are never written. The reader cannot rebuild one row. | 2 |
| A17 | "@tbl-coins tries it on bets with two outcomes." | STEP | Says why the formula stakes too little at long odds. Does not say why it stakes too *much* in the first two rows (+4%, +1%). "The reason is in the parabola" gives the reader nothing to use. See E1 and E2. | 2 |
| A18 | "So the careful gambler of Part 9 and" | STEP | "*is*" is stated as exact. It is exact for the stake "edge over variance", not for Kelly's stake. See E5. | 2 |
| A19 | "With several bets, a split has a stake" | CROWDED | Four new ideas in one paragraph: a stake for each bet, bets that move together, the covariance and its definition, its sign. No tiny case. "The mean of the product of their distances from their means" is never worked once, so the reader cannot rebuild −1.11. | 3 |
| A20 | "A mean–variance investor reads that as follows." | STEP | "It takes away a lot of variance" needs the rule for the variance of two bets together (the two variances plus twice the covariance, each with its stakes). The body never states it. Two new words in one sentence, and "diversification" is never used again. The "exactly" is wrong (E3). | 2 |
| A21 | "The two rules agree to within a percentage" | STEP | How Markowitz's split was found is not said. "No rule may bet against a horse" stands only in the caption. "A rule of the reserve and a closed box" is from a post this reader has not read, and "reserve" is not explained. | 2 |
| A22 | "The dial $\gamma$ can be turned below 1." | STEP | "Five times 20%" uses 20%. The post's own Markowitz stake for this coin is 20.83% (@tbl-coins), and five times that is 104%. | 1 |
| A23 | "The same happens with real choices. Part 10" | LOST | "Real choices" introduces an invented world. One paragraph brings three kinds of year, an option, borrowing and stakes above 100%. The reader of Parts 1 to 8 has met none of them. What 169% in stocks means, and that borrowing is free here, is not said. The limit on borrowing is misstated (E6). | 3 |
| A24 | "At a risk aversion of 1, Markowitz's split" | WHY | The options column is 0% in every row but one, then 20%. Nobody says why (the limit bites). "One bad year takes everything" cannot be checked from the page: 480% in stocks loses 120% of your money when stocks fall by 25%. | 1 |
| A25 | "**Kelly's rule is not one taste among many." | LOST | The heading two screens up says "Kelly is Markowitz with one taste for risk". Read together they contradict. The answer comes only in the last section. | 2 |
| A26 | "Part 2 found where that ends for the" | WORD | The sheet lists "the brink" under Part 1 (E9). | 1 |
| A27 | "The agreement of the two rules rested on" | LOST | Contradicts the definition of the return in section 1. See E2. | 3 |
| A28 | "We saw the effect in @tbl-coins: at long" | WORD | "The 43 golf tournaments of the other posts": which posts? Not read by this reader. | 1 |
| A29 | "For bets like these, use the log itself." | STEP | "A program does it in two lines, as in Part 10." The page never shows two such lines. | 2 |
| A30 | "And the dial $\gamma$ picks out a family" | LOST | "A family of curves that bend more or less than the log" and "what each curve looks like for small bets": no curve is named or drawn. **NEW:** "that is where the formula of Part 9 comes from" sits against "Part 9 found it with a coin that looks like the stock market". | 2 |
| A31 | "3. Two bets each earn 5 cents on" | STEP | The answer uses $f^2 \times (1 + 1 + 2 \times (-0.5))$. That rule is nowhere in the body. | 2 |
| A32 | "As in Part 1, a distribution lists the" | SYMBOL | $f_i$ (your stake on horse $i$) is used in row 4 and defined nowhere. The stakes of "Markowitz's split" (4.8%, 6.4%) are not repeated in the box. | 1 |
| A33 | "\| $W$ \| the log of the factor \|" | SYMBOL | The table of letters leaves out $p$, $q$, $x$, $\mu(f)$, $\operatorname{SD}$, $X_i$, $p_i$, $o_i$, $f_i$ and "edge", and does not say that log is the natural log. | 1 |

The section "Where utility comes in" (four paragraphs) is the only one that this reader does not need for anything that follows. WHY, severity 1. Its last paragraph is the best one of the post. The third is the one to cut.

---

## Step 2. The table of random variables

**Row 1, $X$.** Symbol and words agree with the body. Chances add up to 1 ($p + q$). I get mean 0.04, variance 0.0384, SD 0.19596. All reproduce. $0.196^2 = 0.0384$. Agrees with the footnote.

**Row 2, $W = \log(1 + X)$.** The body never writes the letter $W$. It writes $\log(1 + X)$ and "the growth rate". The series' letter is $W_k$. Values 0.1823 and −0.2231 reproduce. Mean 0.02014, variance 0.03946, SD 0.19864: all reproduce. $0.199^2 = 0.0396$ against the printed 0.0395, which is rounding. Faults:
- The mean cell is only "$\mu(f)$". The formula in letters: $p \log(1 + f) + q \log(1 - f)$.
- The variance and SD cells are sentences, not formulas: $pq\,\bigl[\log\frac{1+f}{1-f}\bigr]^2$ and $\sqrt{pq}\,\log\frac{1+f}{1-f}$.
- "$pq$ times the squared distance between its two values" is a rule that this page never states. It also gives row 1 ($4pq f^2 = pq \times (2f)^2$). Say it once in the opening lines, or drop the words.

**Row 3, $X_i$.** The symbol appears only here. The body says "what a dollar on each horse earns" with no letter. It is a second meaning of $X$ (A4). Chances add up to 1. The illustration is incomplete: "For Ada: +0.95 with chance 0.5. For Byte: +2.80 with chance 0.3" leaves out $-1$ with chance 0.5 and $-1$ with chance 0.7. Means −0.025 and +0.140, variances 0.9506 and 3.0324, SDs 0.975 and 1.7414: all reproduce and agree with @tbl-moments. $0.975^2 = 0.951$, $1.741^2 = 3.03$.

**Row 4, $f_{\text{Ada}} X_{\text{Ada}} + f_{\text{Byte}} X_{\text{Byte}}$.** No symbol of its own. $f_i$ is undefined. The three chances add up to 1, and the three values are right.
- Mean, variance and SD are numbers only, and the stakes are not in the row. With the exact stakes (4.844%, 6.392%) I get 0.007738, 0.007738, 0.08797: the row reproduces. With the stakes as @tbl-race prints them (4.8%, 6.4%) I get 0.00776 and 0.00778, which print as **0.0078**, not 0.0077. A printed result should work out from its printed inputs.
- Mean and variance are both 0.0077. The reader will take this for a copying slip. It is not: at Markowitz's best split with $\gamma = 1$ the mean equals the variance (I get 0.00773838 for both). Say so in one sentence.
- Formulas in letters exist (Step 5b).

**Box bullets.**
- "The mean of $X$ minus half the mean of its square is $0.04 - 0.02 = 0.02$": right. But the table has no column for the mean of the square. It has the variance, 0.0384. A reader who follows the bold rule of section 1 ("minus half of its variance") gets $0.04 - 0.0192 = 0.0208$. See E1.
- "**The last row has a smaller spread than its parts would have alone.**" Not true of both parts. Byte's part alone has 0.111, Ada's part alone has 0.047, and the split has 0.088. Smaller than Byte's part, larger than Ada's. (Two independent bets of these sizes would have 0.121.)

**tbl-rv.png.**
- Row 4 is about twice as tall as the others. "Here:" stands alone on a line, and each "and then it is" breaks before its formula.
- The row 4 name breaks before the plus, with a gap between $f$ and its subscript.
- Row 2: the variance cell is five lines of words in a narrow column, the SD cell four.
- Row 3: "−0.025 and +0.140" breaks over three lines.
- Row 1's name runs to six lines.
- No formula is cut in the middle.

---

## Step 3. The lab box

- **Opening lines.** "This is the same lab with the random variables of @tbl-rv" is false. The lab's table (play-5.png) has $X$, $W$, $\overline{W}_n$, $L_n$, $S_n$. @tbl-rv has $X$, $W$, $X_i$ and the race split. Two rows of the table are not in the lab. Three rows of the lab are not in the table, nor anywhere else on this page.
- **Two titles.** The box says "Press play: …". The lab itself says "Play it: …" (both screenshots).
- **"Rule of thumb"** is the lab's name, used in all three steps. The body never uses it. The body says "stand-in" and "the parabola". The tile is not labelled "rule of thumb" either, so step 1 leaves the reader to match "Mean of X minus half the mean of its square" to it. Pick one name.
- **NEW. "Growth per toss".** The tile and steps 1 and 2 say "the growth per toss". The series' word is "growth rate".
- **"From the left end of its range to the right".** UNSURE. In play-sweep.png the axis runs from 0.50 and the dots start at $p = 0.60$, where the slider stood. If Play starts where the slider stands, the sentence is wrong.
- **Step 1.** Says what to read. Does not say why. It repeats the first bullet under the table. Add: "They differ by 0.0001. That is section 1 in two numbers." Matches play-5.png.
- **Step 2.** Clear. The moral follows from the numbers (−0.0250 against −0.0340). It should say "read the same two tiles".
- **Step 3.** Cut or replace.
  - It shows the hill of Part 1. It never mentions the rule of thumb, and the lab does not draw the parabola. So the step does not show what this post teaches.
  - **NEW.** Step 2 leaves the stake at 0.50, and step 3 does not put it back. If Play starts where the slider stands (see above), the reader never passes 20% and sees no top. UNSURE.
  - The stake slider seems to run to about 0.9 or further. There the mean of the total growth after 100 tosses is −54 (at 0.9) to −143 (at 0.99). On that scale a hill 2 high between 0 and 39% is flat. "Its top is at 20%" can then be read from the tile, not from the curve. The sheet: a lab task may only name what the picture shows. UNSURE, no screenshot shows this step.
  - **NEW.** "The hill" is listed under Part 9 on the sheet, not Part 1. UNSURE.
  - Replacement: "**Let Play move the stake.** Set *Play moves* to *the stake, f* and press *Play*. Watch the two tiles. Up to a stake of about 0.30 they agree to three decimals. After that the rule of thumb is too hopeful." (I get 0.0148 against 0.0150 at 0.30, and −0.0340 against −0.0250 at 0.50.)

---

## Step 4. Errors and conflicts

**E1. Variance or mean of the square: one rule, two forms, two answers for one coin.**
- The heading, the subtitle, the bold line ("**For small bets, the growth rate is the mean of the return minus half of its variance.**") and the cover's legend ("Markowitz: mean minus half the variance") say *variance*.
- The formula under the bold line ("$0.2f - \frac{f^2}{2}$"), the legend of @fig-parabola, the box bullet and the lab's tile use the *mean of the square*.
- "It is at its top where $f = 0.2$, and that is Kelly's stake of 20%, exactly" holds for the mean of the square. With the variance the parabola is $0.2f - 0.48f^2$, with its top at 20.83%.
- @tbl-coins then prints 20.83% and "+4%" for the same coin. Nobody says that this 4% is the swap ($1/(4pq) = 1/0.96$) and has nothing to do with the log.
- The cover's dashed curve crosses 0 at 40% and ends near −0.29. That is the mean-square curve (−0.292 at 99%). The variance curve crosses at 41.7% and ends at −0.272. So the cover's label names a curve that it does not draw.
- For the 60% coin at 20%: true 0.0201, mean minus half the mean square 0.0200, mean minus half the variance 0.0208.

Fix: keep the mean of the square through section 1, and say so in the bold line. Then one sentence in the text: "The mean of the square is the variance plus the square of the mean. For a small bet the square of the mean is tiny. From here on we say variance." Under @tbl-coins: "The +4% of the first row is that swap."

**E2. "Long odds are not small bets" gives the wrong reason, and the claim fails on other cases.**
"A dollar on a golfer at odds of 251 earns $-1$ or $+250$. That is not a small number, however small the stake." By section 1 the return $X$ is what you gain per dollar *that you own*, and the stake does shrink it. At Kelly's stake of 0.102% a win adds $0.00102 \times 250 = 0.255$ per dollar owned. That is the edge, $po - 1$, and it is so for every bet with two outcomes at Kelly's stake. What is not small is the edge. I get, all at odds of 251:

| Edge | Edge ÷ variance against Kelly |
|:-:|:-:|
| 25.5% (the page's golfer) | −20% |
| 20% | −17% |
| 5.4% | −5% |
| 2.9% | −3% |
| 0.9% | −1% |

At odds of 1,200 with an edge of 20% it is −17%, no worse than at 251. At long odds the formula is short by about edge ÷ (1 + edge).

**NEW.** The other half of the claim fails too. "For the coins near even money the formula is within a few percent" is true of the two coins in the table because their edges are 20% and 5%. At even money I get: 70% coin, Kelly 40.00% against 47.62% (+19%). 80% coin, 60.00% against 93.75% (+56%). The lab's first slider reaches 0.80.

The table mixes the two causes. Its four rows with long odds have edges of 20%, 20%, 20% and 25.5%. Its one row with a small edge (5%) is the one nearest even money. The step from −15% to −20% is the larger edge. The caption "for bets with longer and longer odds" is also untrue of row 2 (1.91 is shorter than 2).

So "With real odds the gap is easy to meet … 54% of all the players started at odds of 251 or more" overstates. With an edge of a few percent the gap at those odds is a few percent. The advice "For bets like these, use the log itself" is not harmed, but its reason is.

Fix: give every row of @tbl-coins one edge (20%: the golfer gets $p = 1.2/251$ and −17%). Rewrite: "What must be small is the win as a part of your money. At Kelly's stake a win adds your edge to every dollar that you own. With an edge of 20% that is not small. At long odds the formula is then short by about a sixth." Change the heading to "A large edge is not a small bet", and change item 3 of the opening list to match.

**E3. NEW. "because Ada pays exactly when Byte doesn't."** False on the post's own race. When Cobol wins (chance 0.2) neither pays. Ada pays in 0.5 of the 0.7 of races that Byte loses. Fix: "because Ada pays only when Byte doesn't".

**E4. The words for $\gamma$ are off by a factor of 2.**
"your **risk aversion**: how many units of mean you ask for a unit of variance". In $\mathbb{E}[X] - \frac{\gamma}{2}\operatorname{Var}[X]$ a unit of variance costs $\gamma/2$ units of mean. With $\gamma = 1$ that is half a unit, as "minus half a variance" says. The same words are in the table of letters. Fix: "the larger $\gamma$ is, the more mean you ask for a unit of variance: $\gamma/2$ units."

**E5. NEW. "Staking a share $1/\gamma$ of Kelly's stake *is* having a risk aversion of $\gamma$."** Exact for "edge over variance", only roughly so for Kelly's stake. On the post's own @tbl-bold: half of Kelly's 150% is 75%, and $\gamma = 2$ gives 85% (I get 84.5%, 13% more). A quarter is 37.5% against 42%. On the 60% coin: 10% against 10.42%. Fix: "For small bets, staking a share $1/\gamma$ of Kelly's stake is having a risk aversion of $\gamma$." And drop the italics on "is".

**E6. "Let the investor borrow, up to five times their own money."**
The row for 0.25 holds 480% + 20% = 500%. I get that split (480.3%, 19.7%) with *holdings* capped at five times the investor's money. That is borrowing up to four times. With borrowing of five times (holdings of 600%) I get 598% and 2%. Fix: "Let the investor hold up to five times their own money, the rest of it borrowed."

**E7. 2.70 does not work out from the printed inputs.**
"an edge of 9.3% a year and a usual move of 18.6% a year. The edge over the variance is 2.70." $0.093 / 0.186^2 = 2.688$, which prints as 2.69. Print one more digit of the inputs, or show the division.

**E8. Two yardsticks for "agree".**
"The two rules agree to within a percentage point on every horse." On Ada, Markowitz stakes 4.84% against Kelly's 4.22%: 15% more. In @tbl-coins a gap of −15% is the sign that the formula "stakes too little". Use one yardstick. The growth rates (0.00396 against 0.00394) are the fair one here. Also "differ in the fifth digit" should be "in the fifth decimal".

**E9. UNSURE. "Part 2 found where that ends for the coin, and called it the brink."** The sheet lists "the brink $f_c$ (39% on the 60% coin)" under Part 1. The lab step on the same page says "the hill of Part 1 … from 39% on it is below 0".

**E10. Box bullet: "smaller spread than its parts would have alone"** is true of Byte's part (0.111) and false of Ada's (0.047). See Step 2. Fix: "The last row has a smaller spread than the bet on Byte alone."

**E11. Lab: "the same lab with the random variables of @tbl-rv"** is false. See Step 3.

**E12. Headings against their sections.**
- "The log of a small bet is a mean minus half a variance": the log of a bet is the return minus half its square. The *growth rate* is a mean minus half a variance. The opening list says it right.
- "Kelly is Markowitz with one taste for risk" against the bold line "**Kelly's rule is not one taste among many.**" Read alone, they contradict (A25). Fix for the bold line: "Kelly's place on the dial is special. It is the one that grows the fastest."
- "Long odds are not small bets": see E2.
- "The same happens with real choices" introduces "a small world", which is invented.

**E13. "Three things in this series follow from that, and each took a whole part to find."** Two are from Part 9, and one is from a companion post.

**E14. "at about twice Kelly's stake the growth is gone."** Right for the 60% coin (38.9% against 40%), and the sentence says "for the coin". Do not let it stand as a rule: play-sweep.png itself shows "60.0%, 92.8%" for the 80% coin, which is 1.55 times. For the 70% coin I get 71.7% against 80%.

Checked and found right: "at odds of 251 it stakes a fifth too little" (−20.2%). "The hedge lets you bet more" (4.6% against 6.4%, and with Kelly 5.0% against 6.5%). "At 0.5 the investor holds twice as much, and the growth rate is below 0" (−0.1293). "Markowitz's split is close to Kelly's and grows nearly as fast" (0.0566 against 0.0576). The covariance column (−1.1115, −0.8208).

---

## Step 5. The series' rules

- **"Bet" for something other than the dollars.** "For small bets", "when a bet is large", "Long odds are not small bets", "A day on the stock market is a small bet". The sheet fixes *bet* = the dollars and *stake* = the fraction. Here "small bet" means "small return", and it is never defined.
- **A term from a later part or an unread post.** "a usual move of 18.6% a year" (Part 9), "the careful gambler of Part 9" (the sheet's word is "careful doubter"), "An option costs $1" and "a small world" (Part 10), "a rule of the reserve" (Many Horses), "the 43 golf tournaments of the other posts".
- **A random variable without a symbol.** The return on the race split is an expression in @tbl-rv and has no letter. "What a dollar on each horse earns" has no letter in the body. $X_i$ appears only in the box.
- **One letter, two meanings.** $X$ is the return per dollar owned (section 1, row 1). $X_i$ is the return per dollar staked (row 3). The sheet's "*return* $X$ = factor minus 1" is the first.
- **NEW. "Distance from the mean" for "the miss".** "the mean of the squared distance from the mean", "the distance from the mean is nearly $X$ itself", "the mean of the product of their distances from their means". The sheet's word for value minus mean is *the miss*, and "the usual distance" is kept for the standard deviation.
- **NEW. "Growth per toss" for "growth rate"** in the lab's tile and steps 1 and 2.
- **$W$ without its index.** The series has $W_k$. Small.
- **"The brink" credited to Part 2**, "the hill" credited to Part 1. Both UNSURE (E9, Step 3).
- **Three words for $\gamma$:** "risk aversion" (the sheet's word), "taste for risk", "dial".
- **A lab task may only name what the picture shows:** step 3, UNSURE.
- **A printed sum must work out from its printed inputs:** 2.70 (E7). 0.0077 in row 4 (Step 2).
- **The log.** The sheet writes $\ln V_k$ for Part 1. This page writes $\log$ and never says natural (A5).
- Not broken: no "in the mean", no short bar, no capital mu. Capital and small letters are right ($X$ random, $x$ a number, $\gamma$ Greek). "Cut", "hedge", "return", "risk aversion" are used as fixed. The closer has nine words.

## Step 5b. The general case first

**Rows of the table.**
- Row 2, mean: only "$\mu(f)$". Formula: $p\log(1 + f) + q\log(1 - f)$.
- Row 2, variance and SD: only words. Formulas: $pq\,\bigl[\log\frac{1+f}{1-f}\bigr]^2$ and $\sqrt{pq}\,\log\frac{1+f}{1-f}$. On the 60% coin at 20%: 0.03946 and 0.1986.
- Row 3, values: the illustration should be the whole distribution, with the $-1$ outcomes.
- Row 4, mean, variance, SD: numbers only. Formulas: mean $\sum_i f_i\,(p_i o_i - 1)$. Variance $\sum_i p_i\,(f_i o_i)^2 - \bigl(\sum_i p_i f_i o_i\bigr)^2$, or the same thing as $f_A^2\,o_A^2\,p_A(1 - p_A) + f_B^2\,o_B^2\,p_B(1 - p_B) - 2 f_A f_B\,o_A o_B\,p_A p_B$. Both give 0.007738 on the post's race. The stakes 4.8% and 6.4% should stand in the row.
- Box bullet 1: "$0.04 - 0.02 = 0.02$" is $(p - q)f - f^2/2$. At $f = f^* = p - q$ it is $(p - q)^2/2$.

**In the body.**
- "Its mean is $0.2f$, and its square is always $f^2$ … $0.2f - \frac{f^2}{2}$ … top where $f = 0.2$": in letters, mean $(p - q)f$, stand-in $(p - q)f - f^2/2$, top at $f = p - q = f^*$. On the 70% coin: top at 0.4, Kelly 0.4. This also explains "exactly": the mean-square parabola hits Kelly's stake for every coin at even money. (Not at other odds: for the 40% coin at odds of 3 its top is at 9.09%, Kelly 10%.)
- Footnote: "the mean of $X$ is 0.04, so the last term is 0.0016, next to a variance of 0.0384": $(p - q)^2 f^2$ next to $4pq\,f^2$.
- @tbl-coins: the two stakes are never written in letters. Kelly's stake is $(po - 1)/(o - 1)$. Edge ÷ variance is $(po - 1)/(o^2\,pq)$. Both reproduce all six rows.
- "five times 20%": $f^*/\gamma$.
- "with a mean of 0.2 and a variance of 0.96": $p - q$ and $4pq$. On the 70% coin: 0.4 and 0.84.
- The covariance of two horses in one race: $-o_i o_j\,p_i p_j$. Ada and Byte: $-1.95 \times 3.80 \times 0.5 \times 0.3 = -1.11$. Cobol and Byte: $-3.60 \times 3.80 \times 0.2 \times 0.3 = -0.82$. This one line lets the reader rebuild the column.
- "0.14 ÷ 3.03 = 4.6%": $(p_i o_i - 1)/\bigl(o_i^2\,p_i(1 - p_i)\bigr)$.
- Do not put "at about twice Kelly's stake the growth is gone" into letters (E14).

---

## Step 6. Verdict

**The five places that most need work, worst first.**

1. **"Long odds are not small bets" and @tbl-coins (E2).** The reason given contradicts the post's own definition of the return, and both halves of the claim fail on other coins (odds of 251 with an edge of 5%: −5%. Even money with an 80% coin: +56%). Give every row of the table an edge of 20%, or add a column "Edge". Replace the paragraph with: "What must be small is the win as a part of your money. At Kelly's stake a win adds your edge to every dollar that you own. With an edge of 20% that is not small." Rename the heading and item 3 of the opening list. Cut the sentence about the 43 tournaments, or say what edges those players had.

2. **Variance or mean of the square (E1).** Two answers for the 60% coin (20% "exactly" and 20.83%), and a cover that labels one curve with the other's name. Section 1 keeps the mean of the square. The bold line becomes "For small bets, the growth rate is the mean of the return minus half the mean of its square." Move the footnote into the text as two sentences and name the swap. Under @tbl-coins say that the +4% of the first row is the swap. Change the cover's legend. Write "about five times" in the ruin section.

3. **"Many bets" (A19, A20, A31, E3).** The covariance carries the subsection and gets one sentence. Split the paragraph in three. Work Ada against Byte in full, in a small table: three outcomes, the two misses in each, their product (−1.11, −2.59, +1.11), and the mean of the products with chances 0.5, 0.3, 0.2, which is −1.11. Then the rule: "The variance of two bets together is the two variances added, plus twice the covariance, each with its stakes." Then the hedge follows, row 4 can be checked, and exercise 3 can be done. Correct "exactly when". Cut "diversification".

4. **The small world, and what the reader has not read (A23, E6, A1, A15, A16).** Either open with "Read Part 9, Part 10 and Many Horses first", or make each loan stand alone: "a usual move, which is the standard deviation, of 18.6%". "2.70 means a stake of 270%: all your money and 1.7 times as much again, borrowed." "169% in stocks means that you borrow 69 cents for every dollar you own." Correct "borrow up to five times" to "hold up to five times". Replace "real choices" with "The same happens when there is more than one thing to buy." Hide the four cells that only print tables, or replace the first with the two lines that compute Kelly's stake and edge ÷ variance.

5. **The lab box and the words for $\gamma$ (Step 3, E4, E5, E11).** Replace step 3 with the step that watches the two tiles. Change "the same lab with the random variables of @tbl-rv" to "the same lab for the coin of the first two rows". Use one name, "stand-in" or "rule of thumb", and "growth rate" for the tile. Correct "how many units of mean you ask for a unit of variance" to $\gamma/2$. Add "For small bets" to the half-Kelly sentence.

After these: say "natural log" once in section 1 (A5). Cut the third paragraph of "Where utility comes in" (A30). Reword the bold line "not one taste among many" (E12).

**Ratings for this reader.**
- Clarity of the ideas: 5
- Ease of reading: 6
- Wish to read the next part: 6
