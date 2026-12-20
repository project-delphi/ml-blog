# Review: Favorable Games, Part 8: Betting on Boosted Trees

Read: `page.md` whole (698 lines), `cover.png`, `fig-days.png`, `fig-money.png`, `fig-trees.png`,
`fig-shares.png`, `tbl-rv.png`, `play-5.png`, `play-sweep.png`, `../sheet.md`.
Scripts: `work/review2.py` (every number below), `work/count2.py` (word count).

**Not checked, because the files are missing.** `page.md` says of the first lab: "The files lab*.png
show it." The folder has no `lab*.png`. So the four steps of "Try it in the lab" were judged against
@fig-trees, @fig-shares and the tables only, not against a picture of the lab.

Line numbers are those of `page.md`.

---

## Step 1. The reader's audit

Entries in page order. Labels: WORD, SYMBOL, STEP, CROWDED, WHY, LOST. Severity 1 to 3.
No entry reaches severity 3. The post never loses this reader for good. It loses them for a paragraph
at a time, fifteen times (the severity 2 entries).

| # | Line | First words | Label | What is missing | Sev |
|---|---|---|---|---|---|
| 1 | 11 | "So let a model say: "This will happen," | WORD | "a Market" comes with a capital and no sentence that says who that is (whoever offers the odds, the other side of every bet). | 1 |
| 2 | 13 | "The answer is short, and it has two" | CROWDED | Recalls the average step, names the log-loss, and adds two conditions ("no cut", "bet like Kelly") that mean nothing yet for a forecast. | 1 |
| 3 | 34–41 | "\| $40, $50, $10 \| $80 \| $200 \| $40 \|" (tbl-splits) | STEP | The column "Growth rate per race" shows −0.087 and −0.059 two paragraphs before the recipe is recalled, and no losing split is ever worked out. One line would do: 0.5 log 0.8 + 0.3 log 2 + 0.2 log 0.4 = −0.087. | 1 |
| 4 | 47–51 | "The last idea is the simplest one. *On" | STEP | The factors 1.00, 1.20, 0.80 in the formula are the $100, $120, $80 of the table divided by $100. Not said. "log" is used here, and the note that it is the natural log comes at line 179. | 1 |
| 5 | 68 | "(And why the $10 on Ada, where a" | STEP | Three things. (a) "a part of this loss" is wrong, see Step 4. (b) "kept these $10 in your pocket" breaks the strange rule, and how to keep pocket money under the rule is explained only in the next paragraph. (c) The 0.005 cannot be checked by the reader: it is 0.7 log 0.9 + 0.3 log 1.3, with $90, $130, $90 after the race. | 2 |
| 6 | 70 | "Now you also see why the strange rule" | WORD | "takes no cut": the cut is explained at line 137. | 1 |
| 7 | 91 | "Of course the odds still matter for your" | LOST | "That is why the best stake of Part 2 had the odds in it. A stake is only the real bet." Two sentences carry a whole idea (stake = the split minus the pocket money) with nothing to look at. The coin, where the reader could see it ($60/$40 → $20), comes 36 lines later. | 2 |
| 8 | 95 | "Take the split of $50, $30 and $20," | LOST | "(A small percent is a small step of the log, so here you may take averages.)" The series has taught that percents must not be averaged. This parenthesis lifts the ban in 17 words and gives no number. Also: where does "one more dollar" come from, if all the money is bet? That is answered only at line 101. | 2 |
| 9 | 105 | "This works with every split that differs from" | STEP | The middle link is missing: a horse with more than its chance brings less than 1% per dollar, a horse with less brings more than 1%. And the open text shows only that every other split can be made better. That the chances are the top is in the closed box (sheet: "never put its last link in a closed box"). | 2 |
| 10 | 116 | "Here $i$ runs over the three horses. We" | SYMBOL | "With $x = \lambda_j / p_j$": the sums run over $i$, and $j$ appears once and never again. | 1 |
| 11 | 135 | "Odds of 4 are fair for a horse" | WORD | The bookmaker turns into "the Market" inside the phrase "the **Market's chance**". The chance gets a definition, the Market does not. One sentence: "From now on we call whoever offers the odds the Market." | 2 |
| 12 | 179 | "Your money is multiplied from bet to bet." | CROWDED | Five moves in one paragraph: logs add up; take the chance given to what happened; take its log; flip the sign; the name "penalty"; and the natural log. | 2 |
| 13 | 186 | "The less you believed in what then happened," | WHY | **log-loss**, the word of the whole part, is defined in the middle of a paragraph, between the penalties and a table reference. It deserves its own line. | 1 |
| 14 | 205 | "Now take the average of each column. The" | CROWDED | The paragraph that leads to the rule of the part stops for a note on capital and small letters, and it contains the wrong word "ten" (Step 4). The reader arrives at the bold rule out of step. | 2 |
| 15 | 209 | "In the five bets it is $0.584 -" | STEP | 0.046 becomes 0.0462 in the next sentence, without a word. | 1 |
| 16 | 220 | "def given(q, up):" | SYMBOL | In the program `q` is a forecast of UP. Everywhere else in the series, and in this part's own box at line 655, $q = 1 - p$ is the chance of tails. | 2 |
| 17 | 275 | "Suppose that the true chance of heads is" | CROWDED, STEP | Four new things: a Market that says 50%; the stake as a parenthesis; "a log-loss in the long run", which is a mean and no longer an average of bets that happened; and a worked number. And the bridge is missing: the rule was shown for the average step of bets that are over. Line 285 calls the growth rate "our rule again" without saying that in the long run the average step becomes the growth rate and each log-loss becomes the mean penalty. | 2 |
| 18 | 308 | "You see a daily rhythm. And you see" | WORD | "is right in 85.9% of the bets": *right* is defined only at line 377 ("more than 50% to the side that won"). | 1 |
| 19 | 310 | "The log-loss is a better test. If this" | STEP | "That makes a log-loss of 0.407": the sum 0.859 × 0.152 + 0.141 × 1.959 is not shown. | 1 |
| 20 | 322 | "One small tree is a poor forecaster. **Boosting**" | CROWDED | Boosting, the night example, the sum of all trees, the sum turned into a chance, and "further from 0 is surer" in one paragraph. | 1 |
| 21 | 398–402 | "At the end you hold more than $10^{367}$" | WHY | The dashed line of @fig-money is in the caption and nowhere in the text. The reader sees the curve far under it for the whole time (in January 1998 about $10^{55}$ against $10^{150}$) and is told nothing. See Step 4 for "in 22 days". | 2 |
| 22 | 427 | "@fig-trees shows the log-loss for different numbers" | WHY, CROWDED | Line 425 asks "How can that be?". The answer starts at line 438. Between them stands a paragraph with five facts about a figure, and a figure with a dashed curve that "has to wait for a moment". The question is then asked a second time at line 438. | 2 |
| 23 | 494 | "On the new half-hours it is nearly as" (footnote) | WHY | The footnote says that the model with 1,000 trees wins in the last five months. That limits "with more than about 500 you lose" (line 427), and it sits in a footnote about the cover. | 1 |
| 24 | 536 | "This works with every other share of the" | WORD | *share* now has two meanings in one part: the share of your money on a horse (lines 47 to 139, the proof box, the play lab's "share on Ada") and the share of the full bet (from here on, @fig-shares, the first lab). Line 139 even has "the share on the winner" and line 536 "share of the bet" for different things. | 2 |
| 25 | 573 | "But careful! We drew this picture with hindsight." | CROWDED, LOST | The way to choose the share, a footnote, and two results in one paragraph. The footnote ("forecasts for 8,000 half-hours before the first bet") does not say whether those forecasts were made without looking ahead, after line 332 said that both models learn from all half-hours up to the first bet. | 2 |
| 26 | 588 | "4. **Go to 10 trees, and look for" | STEP | The moral does not follow, see Step 4. | 2 |
| 27 | 672 | "- **From the electricity on, nobody knows the" | WORD | "a Bernoulli variable": not in the sheet's list of fixed words, and not explained here. UNSURE whether Part 1 introduced it. | 1 |
| 28 | 680 | "[Part 1](../favorable-games-wealthy-friend/#play-lab) has a lab that plays the rows" | LOST | 120 words of instructions in one paragraph before the reader has seen the lab. And "the same lab with the random variables of @tbl-rv" is not what the lab shows (Step 3). | 2 |
| 29 | 687 | "2. **Press *Play* and let the races run" | SYMBOL | "The total growth $L_n$" is not in @tbl-rv and is not used anywhere in the body of this part. | 1 |

---

## Step 2. The table of random variables (@tbl-rv, line 657)

All printed numbers reproduce. Recomputed values in brackets.

| Row | Symbol in the body? | Equation | Mean | Variance | SD | Var = SD²? |
|---|---|---|---|---|---|---|
| $I$ | No. The body says "the winner". Words are there. | Correct. Chances add up to 1 (0.5 + 0.3 + 0.2). | none, rightly (a name) | – | – | – |
| $D_i$ | No. The body says "a dollar on Byte brings back … 1.20 dollars on average" (line 43). Same meaning. | Correct, complete ($p_i + 1 - p_i = 1$). | $p_i o_i$ = 1.20 ✓ | $o_i^2 p_i(1-p_i)$ = 3.36 ✓ | 1.833 ✓ | 1.833² = 3.36 ✓ |
| $V_k$ | From Part 1. The body says "your factor". | Correct. Values 1.00, 1.20, 0.80 ✓. | $\sum_i p_i^2 o_i$ = 1.02 ✓ | 0.0196 ✓ | 0.14 ✓ | 0.14² = 0.0196 ✓ |
| $W_k$ | From Part 1. The body says "log of your factor". | Correct. 0, +0.182, −0.223 ✓ | 0.0101 ✓ (0.010068) | 0.0198 ✓ (0.019830) | 0.141 ✓ (0.14082) | 0.141² = 0.0199, fine within rounding |
| $Q_k$ | No. The body says "penalty" (line 179). The letter appears only here. | Correct. 0.598 and 0.799 ✓ | 0.678 ✓ (0.67811), agrees with line 275 and tbl-closer | 0.0097 ✓ (0.009665) | 0.098 ✓ (0.09831) | 0.098² = 0.0096, fine within rounding |
| $U_k$ | No. The body has UP and DOWN, and `up` with 1 and 0 in the program. | Correct, as far as it goes. | blank | blank | blank | – |

Findings on the table:

1. **$Q_k$: the equation is half in words.** "$-\log(\text{your chance of heads})$": the model's chance has
   no letter anywhere in the post. Every other row is in letters. The row needs one letter for the
   model's chance of heads. It must not be $q$ (taken) and probably not $g$ (the learner's, Part 5).
2. **$Q_k$: "if your model says something else".** Else than what? The equation holds whatever the model
   says, also if it says $p$. And the distribution is the same for every toss only if the model names
   the same chance every time. Write: "if your model names the same chance of heads for every toss".
3. **$V_k$, $W_k$: the table covers one split only, and the lab plays every split.** The row says "if you
   bet the chances". The lab under the table shows "what the formulas say" for any split
   (play-sweep.png: mean 1.045, variance 0.278 with 73.5%, 24.5%, 2%). The formula that the lab uses,
   $P(V_k = \lambda_i o_i) = p_i$ with mean $\sum_i p_i \lambda_i o_i$, is not on the page. Checked:
   0.5 × 1.47 + 0.3 × 0.98 + 0.2 × 0.08 = 1.045, and the variance is 0.2778.
4. **Numbers without formulas** in $V_k$ (variance, SD), $W_k$ (mean, variance, SD), $Q_k$ (mean,
   variance, SD). See Step 5b.
5. **A small gap in two equations.** "$P(V_k = p_i o_i) = p_i$ for each horse $i$" is right only if
   no two horses have the same $p_i o_i$. If the Market agrees with you on two horses, both have the
   value 1 and their chances add up. True for the race of this part, so a half-sentence is enough.
6. **$U_k$: three blank cells with no word.** $I$ has blank cells because it is a name, and the text
   under the table says so. $U_k$ is 1 or 0, so it has a mean (its unknown chance). The text under the
   table explains this only by "nobody knows the distributions". Put "unknown" in the cells.
7. **Body against row.** No conflict in the numbers: 1.20 (line 43), 0.0101 (line 50), 0.598, 0.799,
   0.678 (line 275) all agree.
8. **A wrong sentence under the table** (line 671), see Step 4, item 3.
9. **tbl-rv.png.** No formula is broken across lines. The first column is too narrow: the $V_k$ row
   label wraps to 9 lines and the $Q_k$ label to 12 lines ("with / chance p, if / your model / says /
   something / else"), so these two rows are about twice as tall as the others. The second column
   wraps the example sentences to 3 or 4 lines, which is readable. Shorten the two labels (the long
   condition can go under the table) or give column 1 wider dashes.

---

## Step 3. The lab box "Press play" (line 677)

Numbers were not recomputed, as told. What I happened to check on the way agrees: 5.03, 3.15, $300,
−0.0204, the window 45% to 55%, and the five winners against play-5.png ($0.61 = 0.8 × 0.8 × 1.0 ×
1.2 × 0.8).

1. **"This is the same lab with the random variables of @tbl-rv." It is not.** The lab's table
   (play-5.png) has $D_{\text{Byte}}$, $V_k$, $W_k$, $\overline{W}_n$, $L_n$, $S_n$. @tbl-rv has $I$,
   $D_i$, $V_k$, $W_k$, $Q_k$, $U_k$. Three rows of each are missing in the other. Say which rows the
   lab plays and that it adds the average step, the total growth and the fortune from Part 1.
2. **The name.** The box is "Press play: three horses…". The lab's own title in both screenshots is
   "Play it: three horses…".
3. **Opening paragraph.** One paragraph of 120 words. The reader cannot follow "then the mean, the
   variance and the standard deviation that the formulas give, and then the average and the variance
   of the hundred gamblers' values" before seeing the table. Cut it to three sentences. The lab has
   its own long note under the table that says the same.
4. **Step 1** says what to do and what to see. It does not say where to look (the row $V_k$, column
   "its value now") and it draws no moral. The screenshot has one ready: after five races with the
   best split you hold $0.61, and 45 of 100 gamblers are below where they started.
5. **Step 2** says what to do and what to read, and stops. There is no "why". The numbers support a
   moral that the post never states: the growth rate 0.0101 is small beside the give or take of one
   race, 0.141, so even after 500 races with the best split 4 gamblers of 100 are behind. Also
   $L_n$ needs its words here: "the total growth $L_n$, the log of what your dollar has become".
6. **Step 3 states something that the picture contradicts.** "Byte keeps its 30%, and Cobol gets what
   is left." That holds only up to 68% on Ada. Beyond it the lab shrinks both shares so that Cobol
   keeps 2% (the lab's own note says so). play-sweep.png shows it: a sharp bend in the amber curve at
   68%, and the sliders read 90% on Ada, 30% on Byte and 2% on Cobol, which is 122%. The step should
   say: "Up to 68% on Ada, Byte keeps its 30%. Beyond that the lab shrinks both, and the curve has a
   bend." Or stop the sweep there. The step also does not say why 100 races and not 500.
7. **Step 4** is clear and its moral is supported (0.5 log 1.2 + 0.5 log 0.8 = −0.0204). It quotes
   the tile "Growth per race". The series' word is "growth rate". No step should be cut. Step 2 needs
   a moral or should be merged into step 1.

---

## Step 4. Errors and conflicts

**Errors.**

1. **Line 205, "Now take the average of each column. The": "These ten bets are over."** There are
   five bets in @tbl-five and @tbl-penalties. The ten bets come 230 lines later. Write "These five
   bets are over."
2. **Line 68, "(And why the $10 on Ada, where a": "So they make up for a part of this loss."** They
   make up for all of it. When Ada wins, the $10 on Ada come back as $20. That is $10 of profit, and
   it covers the $10 lost on Byte exactly. The second heap of $20 comes back as $20, and you hold
   $100 (@tbl-splits says so). Write: "They pay $20 when Ada wins. That covers the $10 that you lose
   on Byte." (The 0.005 is right: 0.7 log 0.9 + 0.3 log 1.3 = 0.00496.)
3. **Line 671, "- **Spreading the money gives up some of the": "your factor is the second row times
   your money".** The factor is the second row itself, $D_{\text{Byte}}$: 4 or 0. The second row times
   your money is your money after the race. Write: "With everything on Byte, your factor is the
   second row."
4. **Line 588, "4. **Go to 10 trees, and look for": the moral is wrong.** "This model has the opposite
   fault: it is not sure enough. … So it is better to listen mostly to the Market." If a model only
   lacked confidence, the cure would be the opposite of the cure for too much confidence: a share
   above 100%. A top at 10% says something else: this model knows much less than the Market
   (@fig-trees: log-loss 0.405 against 0.335). Write: "This model has learned too little. Its
   log-loss is 0.405, and the Market's is 0.335. So it has little to add, and it is better to listen
   mostly to the Market."
5. **Line 688, play lab step 3: "Byte keeps its 30%, and Cobol gets what is left."** False beyond 68%
   on Ada, see Step 3, item 6.
6. **Line 680: "the same lab with the random variables of @tbl-rv".** See Step 3, item 1.

**Misleading, or in conflict with a picture.**

7. **Line 402, "At the end you hold more than $10^{367}$": "With 3.1% per half-hour, $1 becomes more
   than all the money in the world … in 22 days."** The sum is right for a steady 3.1% (1,040
   half-hours). But the figure beside it and the cover show what did happen: after six weeks the
   curve is back close to where it started, and for the first year the curve runs far under the dashed line. Say "At a
   steady 3.1%", and add one sentence on the dashed line: "The growth was not steady. For a year it
   was slower than the dashed line, and in the last months it was faster."
8. **Line 427 against line 585.** "with more than about 500 you lose" and "from 700 trees on your
   money shrinks". In @fig-trees the dot at 500 lies on the Market's line. Use one of the two:
   "at 500 you are level with the Market, and from 700 on you lose".
9. **@fig-trees, the dashed curve.** At 10 and 20 trees the log-loss on the old half-hours lies above
   the log-loss on the bets. A reader who is told that the old half-hours are "learned by heart" will
   wonder. No sentence explains it. One clause is enough ("at the start the two curves are close").
10. **"broke" has two meanings.** @tbl-splits: "you go broke" means that the money is exactly $0. Lines
    22, 408, 425 and 646: "broke" means that the money shrinks at a steady rate (to $10^{-410}$ on the
    cover, never 0). The second use is the heading of a section. Either keep it and say once "your
    money shrinks towards nothing", or use "lose everything" as the subtitle does.
11. **@tbl-penalties, the "average" row.** The printed penalties of "Your penalty" add up to 2.687 and
    give 0.5374, which prints as 0.537. The table has 0.538 (true value 0.53753). The page excuses the
    last digit of bet 5 but not this one. Sheet: "A printed sum must work out from its printed
    inputs."
12. **Three claims rounded in the unsafe direction** (sheet: "Round claims in the safe direction").
    Line 288: "earns three quarters" is 0.747, so "nearly three quarters". Line 480: "wrong twelve
    times as often as it says" is 337/28.3 = 11.9 with the unrounded 28.3, so "about twelve times".
    Line 402: "more than $10^{367}$" is $10^{367.05}$ if the average step is exactly 0.0310, and it
    lies between $10^{366.5}$ and $10^{367.6}$ for a step that only rounds to 0.0310. UNSURE: I do not
    have the unrounded step. Check it, or write "about $10^{367}$".

**Checked and found right** (so nobody checks twice): all of @tbl-splits, the two heaps, the 1% per
dollar on each horse, @tbl-five, @tbl-penalties except item 11, the program's output, all of
@tbl-closer and its three bullets, 0.152 / 1.959 / 0.407, 0.0310 and $e^{0.0310}$, 265 bets and
$e^{9.2}$, @tbl-ten ($591, $2,954, $14.77, 1.61, 6.91), 15 and 28 in @tbl-sure, "four times as many",
June 25, 1997 is a Wednesday, 45,312 half-hours = 944 days, 81 weeks, @tbl-half ($255, $766, $385),
0.65/0.60 and 0.35/0.40, the $50 check, all of the cut box (1.587, 2.381, $95.24, 63%, 58%, 18.9%,
25%), all seven answers, and the three tops in @fig-shares against lines 571 and 573.

**Headings against their sections.** All agree. "Right more often than the Market, and broke" depends
on item 10. Read alone, the headings tell the story of the part.

**Figures against captions and text.** @fig-days, @fig-shares and the cover agree with what is said
about them (the cover: 14 months of falling, then a climb, as the footnote says). @fig-money and
@fig-trees: items 7 to 9.

---

## Step 5. The series' rules

1. **A word with two meanings: *share*.** The sheet fixes "a share of the full bet" for Part 8. The
   post also uses share for the split: "bet the share of your money that is its chance" (line 47),
   "the share on the winner" (line 139), "shares $\lambda_1, \lambda_2, \lambda_3$" (line 110), "your
   share on Ada" (line 688). Then "every other share of the bet" (line 536), "the best share"
   (line 573), "pull the share down to 50%" (line 586).
2. **A letter with two meanings: `q`.** `def given(q, up): """The chance that a forecast q of UP gave
   to what happened."""` (lines 220 and 250) against "$q = 1 - p$" (line 655).
3. **A stray index.** "With $x = \lambda_j / p_j$" (line 116).
4. **UNSURE, a term from a later part.** "These are the hills of Part 1 again" (line 571), "The dots
   are the tops of the hills" (caption of @fig-shares), "The hill is low, and its top is at 10%"
   (line 588). The sheet lists *hill* and *top* under Part 9. If Part 1 already has them, the sheet is
   out of date and the page is fine.
5. **UNSURE, the letter for shares.** The proof box writes the shares as $\lambda_i$. The sheet's rule
   for tables names "$p_i$, $o_i$, $f_i$, $b$ for horses" and keeps bold $\boldsymbol\lambda$ for the
   split of Part 10. Since this part makes a point of share ≠ stake, $\lambda_i$ can be defended. It
   should then be the letter in @tbl-rv too (Step 2, item 3).
6. **Random variables without a symbol in the body.** The penalty is named in words at line 179 and
   gets its letter $Q_k$ only in the table, 480 lines later. The winner, a dollar's return and UP get
   their letters $I$, $D_i$, $U_k$ only in the table as well. The forecasts ("your chance", "the
   Market's chance") have no letter at all, which is why the $Q_k$ row is in words.
7. **"growth rate".** The play lab's tile reads "Growth per race", and step 4 quotes it. @tbl-splits
   has "Growth rate per race".
8. **A word outside the list.** "a Bernoulli variable" (line 672). UNSURE, see audit entry 27.
9. **The pattern: "A closed table of the letters."** The page has no table of letters. The box of
   random variables is open (`callout-note` without `collapse`). UNSURE whether the new box replaces
   the table of letters. If it does, $p_i$, $o_i$, $\lambda_i$, $\overline{w}_n$ have no home.
10. **Length.** About 6,900 words in the open before the box of random variables (my count: prose,
    lists and exercises, without tables, programs, formulas and closed boxes). The sheet says the
    parts have 4,200 to 5,600.
11. **"Keep one example through a whole part."** Six examples: three horses, five bets, the 60% coin
    against a 50% Market, electricity, ten bets, 70% against 60%. Each is short and each does a job,
    but line 205 shows the cost: the author mixed up two of them.

Kept: "on average" throughout and never "in the mean". Every average has a full bar. No "typical", no
"cannot", no $H(\cdot)$. Capital and small are right ($\overline{W}_n$ against $\overline{w}_n$,
$U_k$ against $u_k$). British *favour*, *favourite*, *neighbouring*. "A classmate" in the exercise.
The closer has nine words.

---

## Step 5b. The general case first

**Rows of @tbl-rv with a number where a formula exists.** Each formula was tried on a second case: a
race with chances 0.4, 0.3, 0.2, 0.1 at odds of 4 each, and a coin with $p = 0.7$ and a model that
says 0.8.

| Row | Cell | On the page | Formula | Second case |
|---|---|---|---|---|
| $V_k$ | variance | 0.0196 | $\sum_i p_i^3 o_i^2 - \bigl(\sum_i p_i^2 o_i\bigr)^2$ | 0.16 ✓ |
| $V_k$ | SD | 0.14 | the square root of that | 0.4 ✓ |
| $W_k$ | mean | "the growth rate", 0.0101 | $\sum_i p_i \log(p_i o_i)$ | 0.1064 ✓ (the answer to exercise 1) |
| $W_k$ | variance | 0.0198 | $\sum_i p_i \bigl(\log(p_i o_i)\bigr)^2 - \bigl(\sum_i p_i \log(p_i o_i)\bigr)^2$ | 0.1809 ✓ |
| $W_k$ | SD | 0.141 | the square root of that | 0.4253 ✓ |
| $Q_k$ | values | in words | with a letter $r$ for the model's chance of heads (any free letter): $P(Q_k = -\log r) = p$, $P(Q_k = -\log(1 - r)) = q$ | – |
| $Q_k$ | mean | "the log-loss", 0.678 | $-p \log r - q \log(1 - r)$ | 0.6390 ✓ |
| $Q_k$ | variance | 0.0097 | $p\,q\,\bigl(\log\frac{r}{1 - r}\bigr)^2$ | 0.4036 ✓ |
| $Q_k$ | SD | 0.098 | $\sqrt{p\,q}\;\bigl|\log\frac{r}{1 - r}\bigr|$ | 0.6353 ✓ |
| $U_k$ | mean, variance | blank | the unknown chance, and that chance times 1 minus it | – |

And the wider point of Step 2, item 3: the general case of $V_k$ and $W_k$ is any split, not the
split that bets the chances. With shares $\lambda_i$: $P(V_k = \lambda_i o_i) = p_i$, mean
$\sum_i p_i \lambda_i o_i$. "Bet the chances" is then the illustration. Checked on the lab's
73.5%, 24.5%, 2%: mean 1.045, variance 0.2778, as in play-sweep.png.

**Places in the body where a rule for every coin is stated with one coin's numbers.**

1. Line 127, "The coin was a race with two horses": "Heads has a chance of 60% and tails of 40% …
   bet $60 … $40 … What is left is a bet of $20 on heads." General: put $p$ of your money on heads and
   $q$ on tails. A heap of $q$ on each side always comes back whole, so it is pocket money. What is
   left is $p - q$ on heads, and that is Kelly's stake $f^*$. Then the 60% coin. Checked with
   $p = 0.7$: 70 and 30, the heap 30 + 30 returns 60, left 40 = $p - q$.
2. Lines 84 to 86, the growth rate in two parts: only 0.5, 0.3, 0.2 and 2, 4, 4. The letters
   ($\sum_i p_i \log \lambda_i + \sum_i p_i \log o_i$) are only in the closed box. This is a worked
   example that finds a rule, so it may stay. The rule after it is in words and general.
3. Line 275, the log-loss in the long run: only "$0.6 \times 0.598 + 0.4 \times 0.799$". General:
   $p$ times the penalty for heads plus $q$ times the penalty for tails.
4. Lines 287 to 289, the three bullets under @tbl-closer: "nobody gets below 0.6730 on this coin",
   "three quarters", "twice Kelly's stake … just past the brink". General: the smallest log-loss on a
   coin is $-p \log p - q \log q$ (0.6730 for $p = 0.6$, 0.6109 for $p = 0.7$, checked). Against a
   Market that says 50%, a model that says $r$ stakes $2r - 1$, and Kelly stakes $p - q$. The second
   and third bullets are about this coin and can stay in numbers if they say so.
5. Lines 522 to 530, bet half: only 0.70 and 0.60. General, in the post's own words:
   $\frac12 \times \frac{\text{your chance}}{\text{the Market's chance}} + \frac12 =
   \frac{\frac12\,\text{your chance} + \frac12\,\text{the Market's chance}}{\text{the Market's chance}}$.
   Checked with 60% against 30% and a third of the bet: $\frac13 \times 2 + \frac23 = 1.333 =
   0.40/0.30$, as in answer 5.
6. Line 612, the cut box: only 63% and 58%. General: bet on UP only if your chance of UP is above the
   Market's chance times 1 plus the cut. Checked with a Market at 50% and a cut of 10%: above 55%
   (odds 1.818, and 0.55 × 1.818 = 1).

Already general, in words: "On every horse, bet the share of your money that is its chance",
"your chance for the winner, divided by the Market's chance for the winner", "Your average step is
the Market's log-loss minus your log-loss", and the stake against a Market at 50% (line 275).

---

## Step 6. Verdict

**The five places that most need work, worst first.**

1. **Line 205, the paragraph before the rule of the part.** Fix "ten" to "five". Move the note on
   capital and small letters behind the bold rule, as its own short paragraph. The paragraph then
   reads: "Now take the average of each column. The average of the last column is your average step.
   The averages of the other two are the two log-losses. So here is the rule that this part is
   about:". After the rule: "Part 1 wrote $\overline{W}_n$, with a capital, because there the game
   was still to be played. These five bets are over, so their average gets a small letter,
   $\overline{w}_n$."
2. **Line 588, the first lab's step 4.** Replace the moral, as in Step 4, item 4. Three short
   sentences. Or cut the step: it is the only place that introduces a new fault, and it does so in
   a lab note.
3. **The table of random variables and the play lab under it.** Give the model's chance a letter and
   write the $Q_k$ row in it. Put the formulas of Step 5b in the cells. State $V_k$ and $W_k$ for any
   split, because that is what the lab plays. Shorten the labels of $V_k$ and $Q_k$ so that the first
   column stops wrapping. Fix "the second row times your money". In the lab box: say which rows the
   lab has, cut the opening paragraph to three sentences, give step 2 its moral, and correct "Byte
   keeps its 30%".
4. **Line 275, "Suppose that the true chance of heads is".** Split it in three. First: "The true
   chance of heads is 60%, but nobody knows it. The Market says 50%, so it pays odds of 2 on both
   sides. Your model says 55%." Second, the bridge: "In the long run 60% of the tosses are heads and
   40% are tails. So your log-loss settles at $0.6 \times 0.598 + 0.4 \times 0.799 = 0.678$. The
   Market's settles at 0.6931. And your average step settles at the difference, which is your growth
   rate." Third: the stake, out of its parenthesis, just before the table that has a row for it.
5. **"Why are the chances the best shares?" (lines 95 to 105) and the two sentences before it
   (line 91).** Replace the parenthesis at line 95 with a number: "A gain of 2% adds 0.0198 to the
   log, which is nearly 0.02. So for small steps you may count in percent." Add the missing link at
   line 105: "A horse with more than its chance brings less than 1% per dollar. A horse with less
   brings more." Cut "That is why the best stake of Part 2 had the odds in it. A stake is only the
   real bet." at line 91 and say it at line 127, where the reader sees $60 and $40 turn into a stake
   of $20. Fix "a part of this loss" at line 68 on the way.

Next in line: move the paragraph on @fig-trees and the figure out from between "How can that be?"
(line 425) and "Ten bets by hand" (line 436). Put it after @tbl-long, before the question. Then give
@fig-money its sentence on the dashed line. Then rename `q` in the two programs (`chance` or
`forecast`). Then choose one word for the split's parts or for the part of the full bet, so that
"share" means one thing.

**Ratings for this reader.**

- Clarity of the ideas: **7**
- Ease of reading: **6**
- Wish to read the next part: **7**

The three big ideas (bet your chances; the average step is a difference of log-losses; half a bet is
an averaged forecast) each have a tiny case, a table and a bold line, and every number in them is
right. What costs the points is length (six examples, about 6,900 words in the open), the
paragraphs that do two or three things at once, and one wrong word in the paragraph that matters most.
