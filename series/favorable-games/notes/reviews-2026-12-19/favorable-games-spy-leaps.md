# Review: Favorable Games, Part 10: Asymmetric Bets With SPY LEAPS

Read: `page.md` whole, `../sheet.md`, `cover.png`, `fig-januaries.png`, `fig-hole.png`, `tbl-rv.png`,
`play-5.png`, `play-sweep.png`. Computed with `work/check1.py` (found in the folder, rerun) and `work/check2.py`.

Two things I could not check. The page says "The files lab*.png show it" for the first lab, and no `lab*.png`
is in the folder, so the four steps of "Try it in the lab" were judged from the text alone. The 18 slips of the
stocks' bag are printed nowhere, so row 2 of the table was checked only against values read off the cover.

Numbers that I recomputed and that hold are listed at the end of Step 4, so that nobody checks them twice.

---

## Step 1. The reader's audit

Severity 3: none. No paragraph stops the reader for good. The trouble is the sum of many severity 2 places, and
the length (see Step 6, place 1).

| # | First words | Label | What is missing | Sev |
|---|---|---|---|---|
| 1 | "Such a right is called an **option**. If you buy one," | CROWDED | Six things in one paragraph: the word option, the word asymmetric, the data, 5 of 18, the $1.75, the comparison with Part 1. | 1 |
| 2 | "So how much of your money should go into options? Surely not all" | STEP | "then you are broke after the first year" is true only if the first year is a bad one. 13 of 18 years win. It should say "after the first bad year". | 1 |
| 3 | "1. First we look at bets with a huge prize." (the plan of three steps) | WHY | The plan names three steps. The largest block of the post (the bag of years, the right price against $8, the wilder bag, what an insurance is worth, what a mistake costs) is in none of them. Step 3 says only "several bets at the same time". The reader has no map for the 2,500 words that carry the answer. | 2 |
| 4 | "Let us take round numbers. A piece of the fund costs $100 today." | CROWDED | The paragraph that defines *strike* also rescales the option of 2013 ("For a fund of $100 that makes $6.17") and gives the average of 18 prices. | 1 |
| 5 | "The picture at the top of this page shows the 18 years" | STEP | "The dollars in options lie along a line with a bend." They do not. 2013 sits at $4.29 and 2023 at $2.17 for nearly the same move of the fund (+26% and +25%). Nothing says that the line is an option for $8 and that every year's option had its own price. The reader also has to scroll back to the top. | 2 |
| 6 | "Say that your chance of winning is 10%, and that it stays 10%." | CROWDED | Chance, prize, average, edge, profit on a winning dollar, the rule of Part 2 and the answer, all in six sentences. | 1 |
| 7 | "The rule of Part 2 shows why. Say that a winning dollar becomes" | SYMBOL | The formula has the numbers 0.1 and 0.9 in it where the series has $p$ and $q$. The next paragraph then has to explain what 0.1 and 0.9 are. (Also Step 5b.) | 1 |
| 8 | "- **If they win,** the second gambler has twice as much" | SYMBOL | "$\log 2 = 0.69$" with no reminder that this is the natural log. This reader's log is base 2, where $\log 2 = 1$. One clause is enough. | 1 |
| 9 | "Two words about this rule. *Winning* means that the bet pays" | WORD | The bold rule uses "your chance of winning" one paragraph before it says what winning is. Here it means "pays anything", also when you lose money ($4 for $8). The definition belongs before the bold line. | 1 |
| 10 | "But do you believe in the 48%? Part 9 has warned us." | CROWDED | Nine sentences: the warning, the redraw, how to redraw, the result, the conclusion. The numbers 9% and 81% come at the very end. | 2 |
| 11 | "If we want to learn about options in this way, we have to" | STEP | "a few hundred Januaries" has no number behind it. (It is roughly right: the width of the range shrinks with $\sqrt{n}$, so a range 20 points wide needs about 230 slips.) Either say that or cut the sentence. | 1 |
| 12 | "What should this option cost? You can find the answer by building" | WHY | The recipe (half a piece, $40 loan) comes before the reader knows how it was found. The explanation stands two paragraphs lower. A half sentence ("we show below how to find these two numbers") would do. | 1 |
| 13 | "The hidden loan is large. With $10 of your own, you hold" | STEP | "a stake of 500%" needs its division: $50 of stocks on $10 of your own money. | 1 |
| 14 | "Look at the second row. If stocks have no edge, the option" | LOST | This paragraph defines the *right* price, the word the second half of the post stands on. It is defined by a condition that you may not believe in ("as long as stocks have no edge"), and "it stays the right price if you believe in another row" asks the reader to hold both at once. See Step 4, C3, for what the word later has to carry. | 2 |
| 15 | "Twice as wild, twice the price. (The good end gets better" | CROWDED | Seven ideas: the rule, its reason, what the price tells, the Market's forecast of Part 9, "you can watch it change", the price of 2018, the price of 2009. | 2 |
| 16 | "One thing is missing in our small world. There the fund ends" | WHY | "Let the real one cost $10 as well." Why would it? The reader has just learned that the price depends on how far the fund can move. Say: "To compare them, let both cost $10." | 1 |
| 17 | "And who pays in a wild year? The seller. They have built" | LOST | The seller's result is the first row of @tbl-insurance minus the second, done in the reader's head for three columns ("$15 short", "$10 short", "$10 are left"). A third row in the table would show it. | 2 |
| 18 | "We take a small world again, this time with three outcomes." | CROWDED | A third small world, a second option for $10 (this time "from the Market"), a parenthesis on why you can't build it, and the $2.50. It is also the sixth setting of the post (see Step 6, place 1). | 2 |
| 19 | "How do you find the best split? A program tries them all." | LOST | The sign `@` is explained in words before the reader has seen one line of the program. After the code it would take half the words. The five beliefs in `beliefs` are not introduced at all: nothing says that the chance of the middle outcome stays 20% and the chance of a rise goes from 40% to 60%. | 2 |
| 20 | "- **With an edge of 7.5% or 10%,** you would like to have" | STEP | "more stocks than you can pay for" is asserted. Nothing shows that the best stake in stocks alone is above 100% here. (It is exactly 100% at the edge of 5%, by $0.5(1 - 0.25f) = 0.3(1 + 0.25f)$, so above 5% it is more.) One sentence. | 2 |
| 21 | "Why doesn't the program take options from the beginning? Look at the" | CROWDED | The setting of @tbl-same and two calculations in a parenthesis, before the table. | 1 |
| 22 | The second program, "days = pd.read_csv(" | WORD | `days.bill` and `days.extra` are Part 9's columns and get no reminder. The Python tab reads `../../series/favorable-games/cache/sp500-days.csv.gz` and the R tab reads `cache/sp500-days.csv.gz`. No link says where the file is. | 1 |
| 23 | "Because they are too expensive. Look at the column "$1 in options"." | CROWDED | Eight sentences and four numbers. And the printed inputs do not give the printed result: 0.70 × $8 = $5.60, the page says $5.57. (Print 0.696, or say "about 70 cents".) | 2 |
| 24 | "The row with 4.7% is the one for a careful gambler." | CROWDED | Who the gambler is, why 4.7%, $1.10 against $1.047, the 5 cents, the quarter of a cent, the 31%, and two growth rates. Two paragraphs. Also Step 5, "careful gambler". | 2 |
| 25 | "So we fill a second bag. We take all the slips of the old one," | STEP | "we stretch their ups and downs" does not say how a slip is stretched. The answer (the distance from the middle, in logs, times 1.47) is in a closed box four screens lower. | 1 |
| 26 | "(A large edge is the exception. Then you want the loan so much" | LOST | Exception to what? The parenthesis follows a bold takeaway and takes a piece of it back. The reader has to work out that it refers to the first row of @tbl-price. | 2 |
| 27 | "We compare two bets again that bring nearly the same on average," | STEP | "$1 in options becomes $1.397" appears with no source. It is a new number of the wilder bag. | 1 |
| 28 | "- **The bad years.** In the small world stocks never lost more" | STEP | "a lead of 0.041": the reader is not told that this is the sum of the log leads over the bad years, divided by the number of *all* years. Without that, 0.041 and the 0.92 of the next paragraph look like the same kind of number. | 2 |
| 29 | "Wasn't $5.45 a good price? It is below the $5.57 of our" | LOST | "the years that began after a quiet one (the quietest third of them)": quiet by which measure, and the quietest third of what? A third right price, $3.66, in passing. | 2 |
| 30 | "So should you buy options like the believer? Think of what they" | STEP | "they brought 11% a year more than the savings account". The page's own numbers are $1.13 and $1.01, which make 12%. (See Step 4, U1.) | 1 |
| 31 | "Now let the believer start eight years earlier, in January 2000." | CROWDED | An invented price, an edge of 17%, three splits, three losing years and two results in one paragraph. | 2 |
| 32 | "3. **Try a cheaper option.** Choose the savings account again, and a" | WORD | "a strike of 110%". The strike was defined as a price in dollars. Say "a strike 10% above the fund's price". Steps 3 and 4 also ask questions that nothing answers. | 2 |
| 33 | "It is like this at every best split: the share of a bet" (closed box) | STEP | The general claim is drawn from one example. Its reason is one parenthesis ("one more dollar has to be worth the same on every bet that you hold"). This is the whole proof of the footnote's claim about several bets. The sheet: never compress half of a proof. | 2 |
| 34 | "**The test.** The program tries the splits in steps of 5%." (closed box) | LOST | "The dividends that the Market expected can be worked out from the option prices of the same day": how is not said, and cannot be with what this post has taught. "the fund ends at $x \times (1 + \text{interest} - \text{dividends})$" comes with no reason. | 1 |
| 35 | "As in Part 1, a distribution lists the values of a random" (the box of random variables) | SYMBOL | $D_{\text{option}}$, $D_{\text{stocks}}$ and $V$ appear here for the first time. The body never uses them. See Step 2. | 2 |
| 36 | "- **Stocks and options are not independent, so only their means add.**" | STEP | "the rule of Part 1 would give 0.19" without the sum: $\sqrt{0.7^2 \times 0.044 + 0.1^2 \times 1.55} = 0.19$. The reader does not remember the rule. | 2 |

---

## Step 2. The table of random variables

### Every row

**None of the five symbols was introduced in the body.** The body says "what $1 in options becomes" and "your
factor" in words. Its only formula (the closed box "The same rule as a formula") calls what $1 in bet $j$ becomes
$o_{ij}$. The table calls the same thing $D_{\text{stocks}}$ and $D_{\text{option}}$, with values $d_i$. So the
reader meets $D$ and $V$ here cold, 4,000 words after the things they name, and is never told that the values of
$D_{\text{stocks}}$ in the small world are the $o_{i2}$ of the formula box.

**The same two symbols name two different pairs of random variables.** In rows 1 and 2, $D_{\text{option}}$ and
$D_{\text{stocks}}$ are a draw from the bag of 18 Januaries. In rows 3 and 4 they are the small world with three
outcomes. Only the words "in the small world" tell them apart. And $d_i$ is the option's slip in row 1 and the
stocks' slip in row 2.

| Row | Symbol in words? | Equation | Mean, Var, SD recomputed | Agrees with the body? |
|---|---|---|---|---|
| 1. $D_{\text{option}}$, bag | Yes. Not in the body. | **Wrong as written.** $P(D_{\text{option}} = d_i) = 1/18$ fails for the five slips that say $0: $P(D_{\text{option}} = 0) = 5/18$. The box's own third remark says "with a chance of 5 in 18 it becomes nothing". The chances add up to 1 if you count slips, but the equation is about values. | From the 18 values printed on @fig-januaries: mean 1.7494, variance 1.7948, SD 1.3397. Printed $1.75, 1.80, $1.34: reproduced. This is the variance with divisor 18. With divisor 17 it would be 1.90 and 1.38. The box calls $s$ "their standard deviation" and does not say which divisor. $1.34^2 = 1.796$, rounds to 1.80: fine. | Yes ($1.75, five at $0, $4.29). |
| 2. $D_{\text{stocks}}$, bag | Yes. Not in the body. | Same form. No two slips need be equal here, so it may be right, but the 18 slips are printed nowhere. Only "from $0.66 to $1.32". | Cannot be reproduced from the page. From the cover (price moves read off the dots, plus 1.9% dividends) I get mean 1.12, variance 0.0295, SD 0.172. Consistent with $1.13, 0.030, $0.17. **Printed digits do not square:** $0.17^2 = 0.029$, the table has 0.030. | Yes ($1.13). |
| 3. $D_{\text{stocks}}$, small world | Yes. Not in the body. | Correct. 0.25 + 0.20 + 0.55 = 1. Numbers only. | Mean 1.075, variance 0.044375, SD 0.2107. Printed $1.075, 0.044, $0.21: reproduced. $0.21^2 = 0.044$: fine. | Yes (edge 7.5% in the program's output). |
| 4. $D_{\text{option}}$, small world | Yes. Not in the body. | Correct. 0.45 + 0.55 = 1. The 0.45 is 0.25 + 0.20, which the row does not say. Numbers only. | Mean 1.375, variance 1.546875, SD 1.2437. Printed $1.375, 1.55, $1.24: reproduced. **Printed digits do not square:** $1.24^2 = 1.54$, the table has 1.55. | Yes ("its edge of 0.375" in the lab box). |
| 5. $V$, small world | Yes. The body says "your factor" and never writes $V$. | Correct. Chances add up to 1. The equation $V = 0.2 + 0.7\,D_{\text{stocks}} + 0.1\,D_{\text{option}}$ has the numbers of one split where the post's letters are $\lambda_1, \lambda_2, \lambda_3$. | Mean 1.09, variance 0.0709, SD 0.2663. Printed 1.09, 0.071, 0.27: reproduced. **Printed digits do not square:** $0.27^2 = 0.073$, the table has 0.071. | Yes (0.725, 0.90, 1.325). But see below. |

Fix for the three rounding cases: print the SD with three digits, as the lab does (0.173, 1.244, 0.266). Then
$0.173^2 = 0.030$, $1.244^2 = 1.55$, $0.266^2 = 0.071$.

### What is missing from the table

- **The log factor has no row.** The number this part is built on is the growth rate, 0.053, and the growth rate
  is the mean of the log of $V$. The table stops at $V$ and gives $\mathbb{E}[V] = 1.09$. A reader who looks here
  for "how fast does this split grow" finds 9% and not 5.3%. The series' name for the missing variable is the log
  factor $W = \log V$ (Part 1). Its row: values $-0.322$, $-0.105$, $0.281$ with the chances 0.25, 0.20, 0.55.
  Mean $\mu(\boldsymbol\lambda) = 0.0533$, variance 0.0688, SD 0.262. The lab under the table has this row, under
  the name "$\log V$".
- **The fund's price at the end of the year has no row and no symbol.** The first remark under the table says
  "the option is the fund's random variable, passed through a rule". That random variable is the one thing the
  table does not have. In the small world the rule can be written in the table's own letters:
  $D_{\text{option}} = \max(D_{\text{stocks}} - 1,\, 0)/0.10$. That one equation would say more than the remark.
- **The opening lines name $\overline{d}$ and $s$ and nothing else.** $p_i$, $o_{ij}$ and $\lambda_j$ are defined
  only in a closed box of the body.
- **$V$ has no subscript.** The series writes the factor of play $k$ as $V_k$. Here there is one year, but the lab
  under the table plays many.

### The remarks under the table

- First remark: true for the small world. Not true for rows 1 and 2 as stated: in the 18 Januaries the option's
  result is not fixed by the fund's alone, because every January had its own price (the cover shows it).
- Second remark: 1.09 reproduced. 0.27 reproduced. 0.19 reproduced ($\sqrt{0.49 \times 0.044375 + 0.01 \times
  1.546875} = 0.1929$), but the sum is not shown (audit 36).
- Third remark: fine. "the best stake stops at 48%" belongs to the bag with savings, which the remark does not say.
- Fourth remark: $1.34/4.24 = 0.316$, printed $0.32: fine. **"Together they hold about 34 years of days"
  conflicts with the closed box "Where the numbers come from", which says "they don't tell you more than 33
  separate years would".** 8,516/252 = 33.8 and 8,264/252 = 32.8. Pick one.

### tbl-rv.png

No formula is broken across lines. The first column is too narrow: row 5 runs to seven lines and row 4 to five,
so the last two rows are far taller than their content. In rows 3 to 5 the three numbers sit at the top of a tall
cell, level with the first equation only. The header of the last column takes three lines.

---

## Step 3. The lab box "Press play"

**Opening lines.** The reader can follow them, but they describe things that no step uses: the hundred gamblers,
their average and variance, the click on a row, and "the years, one after the other". All three steps use only
the amber curve and one tile. Three statements are not exact:

- "This is the same lab with the random variables of @tbl-rv." The lab has six rows. Three of them
  ($D_{\text{stocks}}$, $D_{\text{option}}$, $V$) are rows 3 to 5 of the table. The other three ($\log V$, $L_n$,
  $S_n$) are not in the table, and rows 1 and 2 of the table are not in the lab.
- "The lab starts with the split of @tbl-rv." The split is the one of @tbl-split.
- The box is called "Press play". The lab in both screenshots is headed "Play it".

**Step 1.** It says what to do. It does not say what to look at (the tile "Your year just now" and the row $V$),
and it has no reason. The reader presses four times and learns three numbers that the table above already has. It
agrees with play-5.png (a fifth year, "stocks fall", $0.45 = 0.725^3 \times 1.325 \times 0.90$). Either cut it or
give it a point, for example: "After four years you have $0.63, and the option has paid once."

**Step 2.** What to do and what to look at are clear. What is missing:

- Why 50 years. The place of the top does not depend on the number of years.
- The dots. play-sweep.png shows a row of purple dots above the amber curve and a row of green dots far below it.
  The step names neither, and the reader will look at them first.
- **The loan.** With 70% in stocks, every share in options above 30% is borrowed money. The lab's own tile then
  reads "a loan of 10%" (play-sweep.png). The step's "from 40% on it is below 0" lies in that region and does not
  say so. The post has just told this reader twice that nobody borrows.
- How to read "14%" off the picture. I cannot tell from the two screenshots whether the lab marks the top. If it
  does not, tell the reader to watch the tile "Growth per year" while Play runs. UNSURE.
- The link to the post. The program's best split for these chances is 90% stocks and 10% options. The step
  finds 14% and never says why that is not a conflict (the stocks are held at 70% here).

**Step 3.** Clear, and the only step with a moral. The moral is supported by its numbers (25% alone, 14% next to
$70 of stocks). It misses the chance to tie the lab to the rule of the post: 25% is below the chance of winning,
55%.

**A step that sounds wrong:** none. **A step to cut:** step 1, unless it gets a reason.

---

## Step 4. Errors and conflicts

### Errors

- **E1. Row 1 of @tbl-rv,** "${P(D_{\text{option}} = d_i) = \dfrac{1}{18}}$". Wrong for the five slips that say
  $0. Correct: $P(D_{\text{option}} = 0) = 5/18$, and $P(D_{\text{option}} = d_i) = 1/18$ for each of the other 13
  slips.
- **E2. "Because they are too expensive."** The table printed above it has 0.70, and 0.70 × $8 = $5.60. The page
  says $5.57, here and in every later place. The true factor is 0.696. Print three digits in the program's
  output, or the sum in the text.
- **E3. @tbl-longshots, last row, "10.0%".** The text under it says "the stake stays below 10%" and "you always
  take away something". The value is 9.99991%. The table shows the ceiling as reached. Print "9.9999%" or "just
  under 10%".
- **E4. "The picture at the top of this page shows".** The sentence "The dollars in options lie along a line with
  a bend" is not what the cover shows. The purple dots scatter widely around the line: $4.29 (2013) and $2.17
  (2023) at nearly the same move, $3.08 (2017) and $1.43 (2009) at the same +18.5%. The line is the option for $8.
  Every dot had its own price ($6.17 in 2013, $12.91 in 2009).
- **E5. "Together they hold about 34 years of days"** against **"So they don't tell you more than 33 separate
  years would"** (closed box). And the body: "34 years can't tell you how often it comes".
- **E6. Three rows of @tbl-rv whose printed variance is not the square of the printed SD** (rows 2, 4, 5). Rounding
  only. See Step 2.

### Conflicts and misleading places

- **C1. The heading "Several bets at the same time" against its section.** Its first two subsections are about
  several bets. The other four ("A bag full of years", "What if the years get wilder?", "What an insurance is
  worth", "What does a mistake cost?") are about whether the option is worth its price. That is another question,
  and it is the one that decides the post's answer.
- **C2. "So how much?" and "Try it in the lab" stand under "## The test".** "So how much?" is the answer of the
  whole part. And all seven boxes hang under the level-three heading "Try it in the lab".
- **C3. The word "right" price against the post's own numbers.** The reader takes "right" to mean "at this price
  the option is a fair deal". The post's numbers say otherwise. At the right price the program prefers the option
  to stocks (rows 2 and 3 of @tbl-price). And "In the wilder bag it still puts 10% into options if they cost
  $8.50, a little more than the right price." So the bold line "Ask whether it costs more than its right price"
  is not the test that the program applies. The post knows this ("One thing is still strange"), but the word
  keeps pulling the other way, down to answer 6 and the summary.
- **C4. The heading "An option is stocks with a hidden loan" against its section.** The section ends by adding an
  insurance, and the summary says "only stocks with a loan and an insurance". The heading states half of it.
  Small.
- **C5. "Our 18 Januaries obey the rule too."** They must. The rule is a theorem about the best stake of any bag,
  so this is no test of it. "obey" reads as evidence. Say "You can see the rule in our 18 Januaries".
- **C6. The believer of January 2000.** The body says "the program puts 90% of their money into options" and "one
  cent left". The closed box says that the program on this page would put 55%, 40% and 15%, and leave 15 cents.
  So the most dramatic number of the section depends on an invented price ($10) and on which of two programs is
  asked. The body gives one of them as the fact.
- **C7. "Try it yourself", 2.** The lottery ticket wins with a chance of 3%, so the rule of this part caps the
  stake at 3% before any sum. The answer does not use it. The exercise is on the section's rule, and the answer
  goes around it.
- **C8. The first remark under @tbl-rv** against the cover, as in Step 2.

### Unsure

- **U1. "In these 18 years they brought 11% a year more than the savings account."** The page prints $1.13 and
  $1.01 for the same 18 years. The difference is 12%, the ratio is 1.119. With unrounded inputs 11% may be right
  (for example 1.126/1.013 = 1.1115). The printed numbers give 12%.
- **U2. "The holder has 65 cents"** (January 2000 to January 2003). From the usual yearly returns of the fund
  (−9.7%, −11.8%, −21.6%) I get 62 cents. A different first day can explain 65. Not checkable from the page.

### Recomputed and found right

$9.01 → $38.69 is 4.29 times. $6.17. @tbl-payoff. 20% stake in 2013 and 2008 (1.66, 0.81). $23.68, $8.84, 20 cents
and the top at 48% (from the 18 printed values I get 23.9, 8.88, 0.20, 48%). The redraw: I get 7% to 10% and 81%
to 82% for the two ends, the page says 9% and 81%. @tbl-longshots except E3. 0.069 and 0.106. The first row at a
stake of 10% loses (−0.026 per play). @tbl-build, @tbl-lens, @tbl-swing, @tbl-insurance and the seller's three
numbers. @tbl-split and 0.053. All five lines of the first program's output. They are exact best splits, and not
only the best on the grid (I checked that one more dollar is worth the same on every bet held). @tbl-same (0.0063,
0.0049). The quarter of a cent. 0.92. @tbl-mistake's sums (0.015, 0.038, 0.027, 0.0265, 0.0155). The doubter
against the holder (+22%, +1%, −12%, +26%). 72 = 40 + 32. The believer's loss of 54% in 2018. The proof box,
both parts. 57%. All six answers.

Not checkable without the data: both outputs of the second program, the 31%, $1.397, 0.041 and 0.031, the 11
years in 100, $3.66, $7.40, $8.50, @tbl-test, @tbl-market.

---

## Step 5. The series' rules

- **"spread" for the standard deviation.** "But the spread of the factor is 0.27" and "**The mean favours the
  option, and the spread decides.**" The sheet's words are *the usual distance* and *give or take*.
- **"careful gambler" for the doubter.** "The row with 4.7% is the one for a careful gambler" and "The careful
  gambler, who counts on 4.7%, is not there yet." The gambler who halves the edge is *the doubter* in Part 9 and in
  this post's own test. Part 9 also has a *careful doubter*, who is somebody else. UNSURE whether this is meant.
- **"can't" for something that has chance 0.** "the ratio to Kelly can't swing up and down for ever". The sheet:
  write "with probability 1 it does not".
- **One thing with two letters.** What $1 in bet $j$ becomes is $o_{ij}$ in the formula box and $d_i$, as a value
  of $D$, in the table. The sheet: one letter per meaning.
- **One letter for two things.** $D_{\text{option}}$ and $D_{\text{stocks}}$ each name two random variables (Step 2).
- **A random variable without a symbol.** The fund's price at the end of the year ("the fund's random variable"),
  and the log factor in the table. The lab writes "$\log V$" where the series has $W$.
- **The factor without its subscript:** $V$ for $V_k$.
- **"a strike of 110%"** and "the strike of 90%". The strike was fixed as a price in dollars.
- **"Move your share slowly to the right."** Two sections earlier the post says "This is your stake."
- **No closed table of the letters.** The pattern on the sheet asks for one. This part has $\lambda_j$,
  $\boldsymbol\lambda$, $o_{ij}$, $p_i$, $\mu(\boldsymbol\lambda)$, $D$, $V$, $\overline{d}$, $s$, and they are
  spread over two boxes.
- **The exercise with a seller.** "Somebody wants to sell you an option" makes a claim. On the sheet a *classmate*
  makes claims. UNSURE, a seller may be meant.
- **Length.** The sheet: 4,200 to 5,600 words in the open. I count about 8,500 words in the open body with the
  tables and captions, and about 1,400 more in the three open boxes.
- **One example through a part.** This part has three small worlds (two ends, a wilder two ends, three ends), two
  bags, the 18 Januaries and a long shot. The option costs $8, $10, $10 "from the Market", $8, $5.57, $8.50,
  $5.45, $12.91 and $3.66.
- Kept: "on average" everywhere, never "in the mean". Full bars on $\overline{d}$. "a piece of the fund"
  everywhere, never a share of it. Small letters for the slips and their statistics. A bold $\boldsymbol\lambda$.
  The closer has ten words.

---

## Step 5b. The general case first

### Rows of the table

Rows 1 and 2 lead with letters. Rows 3, 4 and 5 are numbers only. In the post's own letters ($p_i$ the chance of
outcome $i$, $o_{ij}$ what $1 in bet $j$ becomes, $\lambda_j$ the share in bet $j$, with savings, stocks, options
as $j = 1, 2, 3$):

- **Row 3.** $P(D_{\text{stocks}} = o_{i2}) = p_i$ for $i = 1, 2, 3$. Mean $\sum_i p_i\,o_{i2}$. Variance
  $\sum_i p_i\,o_{i2}^2 - \bigl(\sum_i p_i\,o_{i2}\bigr)^2$.
- **Row 4.** The option pays in one outcome only, so write $p$ for its chance ($p = p_3$), $q = 1 - p$, and $o$ for
  what a winning dollar becomes ($o = o_{33}$). $P(D_{\text{option}} = o) = p$, $P(D_{\text{option}} = 0) = q$.
  Mean $po$. Variance $pq\,o^2$. SD $o\sqrt{pq}$. Here: $0.55 \times 2.5 = 1.375$ and $0.55 \times 0.45 \times
  6.25 = 1.547$. Checked on the 60% coin at even money ($p = 0.6$, $o = 2$): mean 1.2, variance 0.96, the same as
  from the two values. Checked on the long shot ($p = 0.1$, $o = 20$): mean 2, variance 36.
- **Row 5.** $V = \lambda_1 + \lambda_2 D_{\text{stocks}} + \lambda_3 D_{\text{option}}$.
  $P\bigl(V = \sum_j \lambda_j o_{ij}\bigr) = p_i$. Mean $\lambda_1 + \lambda_2\,\mathbb{E}[D_{\text{stocks}}] +
  \lambda_3\,\mathbb{E}[D_{\text{option}}]$ (the second remark under the table says this in numbers). Variance
  $\sum_i p_i \bigl(\sum_j \lambda_j o_{ij}\bigr)^2 - \mathbb{E}[V]^2$. Checked on the second belief with $50 in
  stocks: mean $0.5 + 0.5 \times 1.025 = 1.0125$, as in @tbl-same.
- **Rows 1 and 2.** Say what $\overline{d}$ and $s^2$ are: $\overline{d} = \frac{1}{18}\sum_i d_i$ and
  $s^2 = \frac{1}{18}\sum_i (d_i - \overline{d})^2$, with 18 and not 17 below the line. The printed 1.80 is the one
  with 18.

### In the body

- **"The rule of Part 2 shows why."** The formula is written with 0.1 and 0.9. In letters:
  $f^* = \dfrac{po - 1}{o - 1} = p - \dfrac{q}{o - 1}$. Checked: $p = 0.6$, $o = 2$ gives 0.2. $p = 0.1$, $o = 20$
  gives 0.0526. $p = 0.55$, $o = 2.5$ gives 0.25, the lab's step 3. Then "the stake stays below 10%" becomes "below
  $p$" for every bet, and the bold rule follows from the line above it.
- **"Now look at the other rows. If stocks have an edge of 4%, the option has an edge of 20%. That is five times
  as much."** The five is not explained as a rule. It is the dollars of stocks in a dollar of the option ($50 for
  $10), which the post has two sections earlier. In letters, for a fund that ends at $100 + a$ or $100 - a$: the
  option costs $a/2$, and its edge is $100/a$ times the edge of the stocks. Checked: $a = 20$ gives 5. $a = 40$,
  $p = 0.6$: stocks 8%, option 20%, ratio 2.5. $a = 10$, $p = 0.55$: stocks 1%, option 10%, ratio 10.
- **"Twice as wild, twice the price."** Same letters: the option costs $a/2$. The table has $a$ = 10, 20, 40.
- **"That 25% is the best stake for the option alone"** (lab, step 3): the rule $(po - 1)/(o - 1)$ again, in
  numbers only.
- **"The mean of 18 independent draws has a standard deviation that is $\sqrt{18}$ times smaller"**: in letters
  $s/\sqrt{n}$, then $1.34/\sqrt{18}$.
- The proof box is in letters from its first line. The formula box too.

---

## Step 6. Verdict

### The five places that most need work

**1. The second half has no plan and is far too long ("A bag full of years" to "So how much?").** The intro
promises three steps. The post then spends about 2,500 words on a fourth question, whether the option is worth its
price, under a heading about several bets. On the way the reader meets two bags, three right prices, five tables
and four gamblers. Fix:

- Give the four subsections from "A bag full of years" on their own heading of the second level, for example "Is
  the option worth its price?". Move "So how much?" out from under "The test".
- Put the fourth step into the plan of the intro: "Then we ask what an option is worth, and compare that with its
  price."
- Cut to the bone. Candidates, each of which costs the argument nothing: the paragraph "And what if you think that
  both bags are equally likely?" (the two mistakes have already made the point). The sentence about $8.50. The
  paragraph "Wasn't $5.45 a good price?" (keep one sentence: "A low price is no bargain if the Market expects a
  quiet year and is right."). The parenthesis "(A large edge is the exception…)", whose content the program's
  table already shows. The believer of 2000 can lose its three splits and keep "three losing years in a row left
  one cent".
- One paragraph, one number to look at. The paragraphs of audit entries 23, 24 and 31 each need to be two.

**2. The table of random variables.** Fix:

- Use the body's letters. Introduce $D$ and $V$ in the body where the things are first counted ("Write
  $D_{\text{stocks}}$ for what $1 in stocks becomes, and $V$ for your factor"), or drop $D$ and build the rows on
  $o_{ij}$.
- Give the bag's rows and the small world's rows different symbols.
- Correct row 1 (E1).
- Lead rows 3 to 5 with the formulas of Step 5b, and name $p_i$, $o_{ij}$, $\lambda_j$ in the opening lines.
- Add the row of the log factor, whose mean is the growth rate 0.053.
- Print the SD with three digits. Settle 33 or 34 years. Give the first column more width.

**3. The word "right" price.** Fix in two places, with no new section:

- At the definition, say what the word does not promise: "Right does not mean that you should buy at this price.
  It means that the option has no edge of its own."
- Reword the bold line of "What if the years get wilder?" so that it agrees with the next section: "Don't ask
  whether an option is cheap. Ask what it is worth for the years that you expect, and compare."
- Move the definition's proof of use next to it: the first time the bag uses the word, repeat the recipe in one
  line ("Take away the edge, and see what the option pays on average. That is its right price.").

**4. The lab box "Press play".** Fix:

- Cut the opening lines to what the steps use. Correct "@tbl-rv" to "@tbl-split" and "Press play" or "Play it".
- Step 1: give it a result to check ("After four years you have $0.63") or cut it.
- Step 2: drop the 50 years or give the reason. Say which marks to ignore. Add: "Above 30% the lab lends you the
  rest. The post's gamblers never borrow." Add: "The program found 10% in options, but with 90% in stocks. Here the
  stocks stay at 70%."
- Step 3: add "25% is far below your chance of winning, 55%. The ceiling holds."

**5. The cover paragraph and the seller's paragraph.** Two places where the text tells the reader to see
something that the picture or the table does not show.

- Cover: "The line with the bend is an option that costs $8. The dots are not on it, because every January had its
  own price. In 2013 the option was cheap, so its dot is high." Or move the paragraph up to the cover.
- Seller: add a third row to @tbl-insurance, "The seller is left with: −$15, $0, +$10, $0, −$10", and let the
  paragraph point at it.

### Ratings for this reader

- Clarity of the ideas: **6**. The first half (what an option is, the ceiling, building the option, what the
  price can and can't tell) is clear. The second half carries the answer and is the unclear part.
- Ease of reading: **5**. About half as long again as the longest other part, with too many worlds and prices.
- Wish to read on (this is the last part, so: to open Breiman's paper or a companion post): **6**.
