# Review: Favorable Games, Part 3: When the Mean and the Long Run Disagree

Read: `page.md` whole, `cover.png`, `fig-line.png`, `fig-tree.png`, `tbl-rv.png`, `play-5.png`,
`play-sweep.png`, `../sheet.md`. Computed with `work/review2.py` (every number of the body, the
table, the program output, the two long-run numbers for `chase`). A report of an earlier run stood
at this path. I did not read it. A copy is at `work/previous-report-backup.md`.

Two limits of this review:

- The brief names `lab*.png` for the first lab ("INTERACTIVE LAB 1"). No such file is in the folder.
  So the first lab's three tasks are checked by arithmetic only, not against a picture.
- `play-sweep.png` shows Play moving *the chance, p*. No step of the "Press play" box does that. So
  step 4 (Play moves the stake) has no picture to be checked against.

Summary of the arithmetic: every number in the body, in the five body tables, in the program output
and in `@tbl-rv` reproduces. The errors below are in sentences, headings, table wording and lab
morals, not in numbers.

---

## Step 1. The reader's audit

Entries are in page order. "L" is the line of `page.md`.

| # | L | First words | Label | What is missing | Sev |
|---|---|---|---|---|---|
| 1 | 40 | "(In dollars, the mean of the all-in gambler grows" | STEP | The reader has just seen 1.2 twice with two meanings: the mean factor of the all-in money (0.6 × 2) and Kelly's factor after a head. The answer does not say that these are the same number 2p, which is why the two cancel exactly. | 1 |
| 2 | 53 | "**Long run first, then the mean.** Play on until" | WORD | "settled" and "settles" are used here for the first time and never explained in the body. It is harmless for the all-in gambler, who lands on 0. It stops being harmless at L393, where a ratio "settles at 0" that is never 0. The meaning ("gets as near to a number as you like, and stays there") is only in the closed Fatou box. | 2 |
| 3 | 61 | "When it is all over, line the gamblers" | LOST | The line is made in hindsight ("when it is all over", past tense) and then read toss by toss. One sentence is missing that says why we may sort: who stands where changes no mean, and sorting puts the survivors in one block. | 1 |
| 4 | 76 | "(Our line of 1,000 runs out of lucky" | WHY | The reader cannot see why 28 tosses (it is twice 14). And the point of the paragraph, that a crowd of 1,000 is only a picture of the chances, is the sentence that lab step 3 at the end depends on. It is in brackets. | 1 |
| 5 | 78 | "So this crowd has two kinds of mean," | CROWDED | This is the third telling of one distinction in 25 lines: the two bullets "Mean first / Long run first" (L52), "the mean escapes" (L74), and now two more names. Two more follow later for the same thing: "final ratio" (L411) and "limit", $X_\infty$ (box). Five names for where a gambler ends. | 2 |
| 6 | 86 | "It could, if the gamblers may borrow as" | CROWDED | One paragraph holds the switch from ratios to dollars, the fair coin, even money, the doubling rule and a worked case. | 1 |
| 7 | 104 | "The system needs endless credit. Say that nobody" | STEP | "So you are stuck with your debt" does not say why the gambler does not place a smaller bet. One clause: "a smaller bet could not win it all back". | 1 |
| 8 | 106 | "But nothing has to escape. Take a gambler" | WHY | A third crowd comes on with no word of what it is for, under a heading about borrowing. The reader learns only from `@tbl-three` that it is the case where the two means agree. The paragraph also names a new character and points at a table. | 2 |
| 9 | 116 | "Breiman's gamblers cannot borrow at all. They stake" | STEP | "Only money can, and that makes the mean of the long run smaller, never larger" is the lemma itself. It is concluded from two examples. The part's main result gets no heading of its own and stands as the tail of the section on borrowing. | 2 |
| 10 | 118 | "**If a quantity can never go below 0," | STEP | The rule leaves out its third condition: the quantity must settle. The box has it, and L450 leans on it ("the lemma needs a ratio that settles"). | 1 |
| 11 | 125 | "Let $X_n$ be a quantity that is never" | CROWDED | One paragraph: $X_n$, settling, different numbers for different gamblers, the word *limit*, $X_\infty$, what $\infty$ says, the $\lim$ notation, the all-in example. Also "limit" meant a credit limit 21 lines earlier (L104) and "without limit" is used at L393 and L470. | 2 |
| 12 | 135 | "**Step 1. With the cap on, the means" | STEP | "Every gambler stops being late at some toss, so the share of late gamblers shrinks to 0." Each gambler stops at a toss of their own, so the reader does not see at once why the share falls. One sentence: "Count, after each toss, the gamblers who are still late. Nobody stays in that count for ever, so it drains." Also "Every gambler settles" where the box began with "with probability 1". | 1 |
| 13 | 158 | "1. **Watch money escape.** Start at one toss" | LOST | Tasks 2 and 3 do not say which control picks gambler number 10 or switches the crowd. I could not check this against a picture (none supplied). UNSURE. | 1 |
| 14 | 186 | "The mean is 1 in every row. A" | CROWDED | Four things in one paragraph: the result of the table, the definition of a fair bet, its simplest example, and the contrast dollars against multiples of Kelly. "Better than fair" and "worse than fair" are used (here and at L214) and never defined. "The mean of what you hold" does not say in which unit, and the unit is the whole point. | 2 |
| 15 | 190 | "Why does the stake make no difference? Work" | SYMBOL | "The mean of what the toss does to your ratio" is a random variable with no name here. `@tbl-rv` later calls it $V_k/V_k^*$, a symbol that the body never writes. (See also Step 5b: the derivation is in 0.6, 1.2, 0.4, 0.8.) | 2 |
| 16 | 204 | "The same happens with every coin that has" | LOST | "The box at the end of this section": the box is not at the end of this subsection, and not at the end of the big section either. It stands in the middle, after the next subsection. | 1 |
| 17 | 289 | "We have just *folded* the tree, from right" | CROWDED | Six sentences, five ideas: the name, what a fold is, that the result is the mean of the whole game, the link to the table, that a fair bet makes each fold give back its number, and the step to any number of tosses. The last one is the theorem and gets one short sentence. | 2 |
| 18 | 291 | "The program checks three gamblers over ten tosses." | WHY | The program prints "ahead of Kelly" and "ten times ahead" before the text says what they are for (the bracket at L383 comes after the output). The sheet: say what you are looking for before you show the numbers. | 1 |
| 19 | 393 | "A mean of 1 looks like a draw" | CROWDED | Growth rate, natural log, both rates, the result of Part 1 and the ratio settling at 0, in five sentences. The reader needs one reminder: the growth rate is the mean of the log factor, and a negative one means that the money shrinks. | 2 |
| 20 | 395 | "That is the all-in story again: the mean" | STEP | "Because they all grow more slowly than Kelly" does not give "the ratio settles at 0". A gambler who stakes 10% also grows without limit (rate 0.0150 a toss). The missing link: the ratio's own growth rate is the gambler's minus Kelly's, $\mu(f) - \mu^*$, and that is negative for every stake other than $f^*$ (10%: 0.0150 − 0.0201 = −0.0051). `@tbl-rv` row 4 and the "all of them are" of L472 rest on this one sentence. | 2 |
| 21 | 403 | "Chances work in the same way. If a" | CROWDED | The rule for 10, the rule for any $r$, the name of the inequality and its use on the ratio in one paragraph. | 1 |
| 22 | 409 | "The all-in gambler comes quite close. After five" | STEP | The sentence compares a chance of 7.8% for 12.86 times with a bound that was stated for 10 times. For 12.86 the bound is 1/12.86 = 7.8%. The all-in gambler meets it exactly, after every number of tosses. | 1 |
| 23 | 411 | "What about the long run? Suppose that the" | WORD | "Final ratio" is the fifth name for the number where a gambler ends (entry 5). It is the best of the five and comes last. | 2 |
| 24 | 417 | "None of this says that the Kelly gambler" | WHY | 22% after 100 tosses and 6% after 400 come from nowhere. The printed program stops at ten tosses and cannot do 100. (Both numbers are right: 22.4% and 6.3%.) | 1 |
| 25 | 421 | "How far can this go? Markov's inequality says" | STEP | "The chance times the ratio is never above 1" is not the form in which the inequality was given 18 lines earlier, and "a chance of 90% leaves room for a ratio of 1.11" does not say a chance of *what*. The reader must turn "the chance of $r$ or more is at most $1/r$" around alone. | 2 |
| 26 | 450 | "This part was about the second statement. A" | CROWDED | Recap, footnote, Fatou, the missing condition, a question and the pointer to Part 4 in one paragraph. | 1 |
| 27 | 457 | "As in Parts 1 and 2, a distribution" | CROWDED | One paragraph of about 190 words with twelve things in it: distribution, $\mathbb{E}$, Var, SD, usual distance, "one random variable in several forms", $p$, $q$, even money, $f^*$, $2p$ and $2q$, the 60% numbers, $P(X = x)$, how to read row 1. | 2 |
| 28 | 461 | "$V_k / V_k^*$, what toss $k$ multiplies your" | SYMBOL | $V_k^*$ and $V_k/V_k^*$ appear here for the first time. The body speaks of "what the toss does to your ratio". | 2 |
| 29 | 462 | "$S_n/S_n^*$ for the all-in gambler" | STEP | The value $1/p^n$ is not derived anywhere. The body has $2/1.2 = 5/3$. Missing: "each head multiplies the ratio by $2/(2p) = 1/p$". | 2 |
| 30 | 463 | "$S_n/S_n^*$ for a steady stake of $f$" | LOST | The variance is given in words: "1 plus the variance of the first row, to the power $n$, minus 1". It can be read as $1 + v^n - 1$. The reason (independent tosses, each with mean 1) is not given. $\binom{n}{h}$ is not explained in this part. | 2 |
| 31 | 471 | "**The standard deviation of one toss is your distance" | STEP | It is not the distance. See Step 4, E1. And "Each toss is then a fair bet of that size against Kelly" uses "size" of a fair bet, which nothing defined. | 2 |
| 32 | 486 | "1. **Press *One step* five times.** Your tosses" | WHY | See Step 3. | 2 |
| 33 | 487 | "2. **Press *Play* and let the game run" | STEP | See Step 3 and Step 4, E5. | 2 |
| 34 | 489 | "4. **Let Play move your stake.** Drag *Tosses" | STEP | See Step 3 and Step 4, E6. | 2 |

No entry has severity 3. The body carries the reader through. The places where the reader slows down
are the twenty entries of severity 2. Eight of them are in the last fifth of the page (table, bullets, lab).

---

## Step 2. The table of random variables

Recomputed from the equations in the table, with $p = 0.6$, $q = 0.4$, $f^* = 0.2$, $f = 0.5$, and on
second coins ($p = 0.8$, $f = 0.5$ and $p = 0.7$, $f = 0.1$) for the formulas.

**The box's opening lines (L457).**

- "This part has one random variable, the ratio to Kelly $S_n/S_n^*$, in several forms." Row 1 is another
  random variable, the factor of one toss $V_k/V_k^*$. (E2.)
- "where Kelly stakes $f^* = p - q$" holds only when $p$ is above $1/2$. The box does not say so. With $p$
  below $1/2$ the Kelly gambler stakes nothing (the post's own subsection at L206), and every "Mean = 1"
  in the table fails: the all-in gambler's mean is $(2p)^n$, which is 0.9, 0.81, …, 0.35 after ten tosses
  on the 45% coin. (E3.)
- $h$ and $n$ are defined in row 3. $f$ is "your stake" by the last sentence. All other letters are defined.

**Row 1, $V_k/V_k^*$.**

- Symbol and words: explained in the row. Not introduced in the body under this name. The body never writes
  $V_k$, $V_k^*$ or their quotient. `@tbl-onetoss` calls the same thing "A head multiplies the ratio by".
- Equations: correct, complete ($p + q = 1$), readable.
- Mean 1: reproduced. Variance $(f - f^*)^2/(4pq) = 0.09/0.96 = 0.09375$: reproduced, and equal to the
  variance worked out from the two values on three coins. Printed 0.094. SD $= 0.30619$, printed 0.306.
  $0.306^2 = 0.0936$. Consistent.
- A small clash: the table prints 0.094 and the lab prints 0.0937 for the same number, and lab step 1 quotes
  0.0937. Exactly it is 0.09375. Print 0.0938 in both, or 0.094 in both.
- Agrees with the body (`@tbl-onetoss`, row 50%).

**Row 2, all-in.**

- Symbol and words: fine, same name and meaning as in the body.
- Equations: correct and complete ($p^n + 1 - p^n = 1$). The value $1/p^n$ is not derived (audit 29).
- Mean 1, variance $1/p^n - 1 = 164.38$ at $n = 10$, SD 12.82: all reproduced. $12.8^2 = 163.8$, consistent
  with rounding.
- The illustration gives one of the two values. Add "and 0 with chance 0.994".
- The bullet's 0.82, 1.9 and 12.8 (after one, three and ten tosses): reproduced (0.8165, 1.9052, 12.821).
- Row 2 is row 3 with $f = 1$: $(1 + q/p)^n - 1 = 1/p^n - 1$. Checked. The table does not say so, and one
  sentence would tie the two rows together.

**Row 3, steady stake.**

- Symbol and words: fine.
- Equation: correct. The chances add up to 1 (binomial). The chance is given in words and not as $P(\ldots) = \ldots$,
  which breaks the box's own promise ("writes every distribution as equations") but reads well.
- Mean 1: reproduced by summing over $h$. Variance after ten tosses: 1.4501 by summing over $h$, and
  $(1.09375)^{10} - 1 = 1.4501$ by the rule. Printed 1.45. SD 1.2042, printed 1.20. $1.20^2 = 1.44$, consistent.
- The variance and the SD are given in words although a formula in letters exists (Step 5b).
- Agrees with the body. The bullet's 0.58 for six heads ($1.25^6 \times 0.625^4 = 0.5821$) and "62 gamblers
  in 100 are behind" (chance 0.6177) are reproduced.

**Row 4, the final ratio.**

- No symbol. It is written as words inside $P(\text{final ratio} = 0) = 1$. The sheet asks for a symbol for
  every random variable. The body keeps $X_\infty$ in the Fatou box on purpose, so the two rules pull
  against each other here (Step 5).
- Equation: correct and complete. Mean, variance and SD 0: correct.
- Agrees with L395, but rests on the step that L395 jumps (audit 20).
- Limit not stated: $p$ above $1/2$.

**`tbl-rv.png`.**

- Column 1 is too narrow. Row 1's label breaks over six lines ("what toss / k multiplies your / ratio by, if
  you / stake f: your / factor divided by / Kelly's").
- Columns 4 and 5 are too narrow for row 3. "1 plus the variance of the first row, to the power n, minus 1 /
  1.45 after ten tosses" stands on eight lines of two or three words. Row 3 is the tallest row because of this cell.
- Row 2's illustration breaks inside the equation: "(5/3)^10 = 165.4 with chance" / "0.6^10 = 0.006".
- The fractions in rows 1 and 3 are set small inside brackets. In row 3 the exponents $h$ and $n - h$ sit on
  small fractions and are hard to read.
- Rows 1 to 3 are three to four times as tall as row 4.

---

## Step 3. The lab box "Press play"

**Opening lines.** The reader can follow them, with two bumps.

- "This is the same lab with the random variables of `@tbl-rv`." The lab's table has four rows: $V_k/V_k^*$,
  $S_n$, $S_n^*$, $S_n/S_n^*$ (`play-5.png`). Two of them ($S_n$ and $S_n^*$ alone, with means of $1.61 and
  $1.22) are not in `@tbl-rv`. And rows 2 and 4 of `@tbl-rv` are not rows of the lab. (E4.)
- The sentence "For every random variable, the table under the picture shows…" lists six columns in one
  breath. Two sentences would do: your game and the formulas, then the hundred gamblers.
- The box is called "Press play". The lab's own title is "Play it". Small.

**Step 1.** Says what to do. Does not say what to look at or why. After five steps the picture shows next to
nothing, because the axis runs to 500 tosses and five tosses fill one hundredth of it (`play-5.png`). The
things to look at are the tiles and the table: your ratio is $0.625^3 \times 1.25^2 = 0.381$, and the first
row shows 0.625 for the last tail. The step agrees with `play-5.png` (tails just now, mean 1, variance 0.0937,
SD 0.306). It has no moral. Fold it into step 2, or give it one: "Three tails and two heads leave you at 0.381.
Your ratio is the product of these factors."

**Step 2.** What to do and what to look at are clear. The moral does not fit the picture: "A mean that stays
at 1 while nearly everybody sinks needs a few gamblers who are very far above 1, and a growing variance says
that they are there." In the lab they are not there. The step itself has just said that after 500 tosses all
hundred are behind. The reader will look for the lucky few among the hundred lines and find none. The true
moral is the bracket of L76: they are so rare that a hundred gamblers hardly ever hold one, and the mean is
worked out from chances. The step also leaves the best evidence unnamed: the column "their average" falls
toward 0 while the amber line stays at 1. (E5.)

**Step 3.** The best of the four. It says what to do, what to see and why the hundred's average (3.3) is not
the mean (1). One sentence is hard: "because ten heads in a row have a chance of only 0.6%, so two such
gamblers among a hundred are a piece of luck". Split it: "Ten heads in a row have a chance of 0.6%. Among a
hundred gamblers you expect less than one. This hundred has two, by luck." "Three tosses later both of them
are gone" asks for three more presses and does not say so.

**Step 4.** Two problems.

- "Your own green dots are above 1 only from a stake of 12% to a stake of 19%, and never by much." The step
  does not say why, and the reader can take the wrong moral from it: stake a little less than Kelly and you
  beat Kelly. What I computed: a game of 100 tosses with 58 heads gives a ratio above 1 exactly for stakes of
  12% to 19%, with a top of 1.086 at 16%. So the reason is that your hundred tosses held 58 heads and not 60.
  With hindsight the best stake for 58 heads is $2 \times 0.58 - 1 = 16\%$. Another gambler's dots would be
  above 1 on the other side of 20%. The step must say that this is one game's luck. (E6.)
- "From a stake of 70% on, the hundred's average is below 0.2, and at 100% it is 0." This is the escape of the
  mean, seen in a sample, and the step does not say so. One sentence: "The amber line says 1. The hundred say
  almost 0. The mean is carried by gamblers too rare to be among a hundred."

**A step to cut.** Step 1 as a step of its own (merge into step 2). In step 4, cut the 12% to 19% sentence
unless it gets its reason.

**Agreement with what the post taught.** Steps 1 and 3 agree. Step 2's moral blurs what L76 and L472 taught.
Step 4 states numbers and draws no moral. No step uses the slider for $p$, although the lab has it and the
table's formulas are in $p$.

**The lab's own words** (the text inside the widget, `play-5.png`): "fortune" for what the post calls money,
"a gambler who stakes the best fraction" for the Kelly gambler, "Your growth per toss" for the growth rate.
The sweep picture's axis has the ticks 0.549, 0.67, 0.819, 1.221, 1.492, which no reader can use.

---

## Step 4. Errors and conflicts

No wrong number was found. The errors are these.

- **E1. L471, "**The standard deviation of one toss is your distance from Kelly.**"** Not so. The table's own
  formula is $|f - f^*|$ divided by $2\sqrt{pq}$. On the 60% coin with a stake of 50% the distance is 0.300 and
  the SD is 0.306. They nearly agree only because $2\sqrt{0.6 \times 0.4} = 0.98$. On the 80% coin of
  `play-sweep.png` the distance is 0.10 and the SD is 0.125. Correction: "The standard deviation of one toss
  grows in step with your distance from Kelly. It is that distance divided by $2\sqrt{pq}$, which is 0.98 on
  the 60% coin."
- **E2. L457, "This part has one random variable, the ratio to Kelly"**. Row 1 is a second random variable,
  $V_k/V_k^*$. Correction: "This part has two random variables: what one toss multiplies your ratio by, and
  the ratio itself after $n$ tosses."
- **E3. L457, "where Kelly stakes $f^* = p - q$"**. True only for $p$ above $1/2$. The limit is missing, and
  with it the limit of every "Mean = 1" in the table. The post's own L206 subsection is the counter-case.
  Correction: add "for a coin with $p$ above $1/2$".
- **E4. L480, "This is the same lab with the random variables of"**. The lab's rows are not the table's rows
  (Step 3). Correction: "It plays the ratio to Kelly and its factor from `@tbl-rv`, and next to them your money
  and Kelly's."
- **E5. L487, "A mean that stays at 1 while nearly everybody sinks needs"**. "They are there" contradicts the
  picture and the sentence before it (all hundred are behind). Correction in Step 3.
- **E6. L489, "Your own green dots are above 1 only from a stake of 12%"**. True for this game, misleading
  without its reason. Correction in Step 3.
- **E7. L497–502, the letters table.** The third column is headed "For the all-in gambler on the 60% coin".
  The row for $V_k$, $V_k^*$ says "1.5 and 1.2 after a head, if the gambler stakes 50%". For the all-in gambler
  it is 2 and 1.2. Correction: write "2 and 1.2 after a head", or head the column "An example on the 60% coin".
- **E8. L204, "The box at the end of this section shows it."** The box is at L220, in the middle of the
  section, after the next subsection. Correction: "The box after the next heading shows it."
- **E9. L82, the heading "A mean of 0 can end as a gain, but only if you can borrow without limit".** It fits
  L84–104. The second half of its section (L106–160) is the opposite case: the all-in-once gambler,
  `@tbl-three`, Fatou's lemma, its proof and the first lab. Read alone, the headings of the page never name the
  lemma or the rule that the long run cannot beat the means. Correction: a new heading at L106 or L116, for
  example "Without borrowing, the long run can only lose".
- **E10. L118, the bold rule.** Its third condition is missing (audit 10). The sheet's lesson: no rule without
  its limits. Correction: "If a quantity can never go below 0, and it settles, and its means along the way are
  never above 1, then…".
- **E11. L409, "The all-in gambler comes quite close."** An understatement that hides the better fact: the
  all-in gambler meets the bound exactly, since $p^n \times 1/p^n = 1$. Not wrong.
- **E12. L154, "[INTERACTIVE LAB 1 stands here. The files lab*.png show it.]"** No such files were supplied.
  Not an error of the post.

Checked and found right:

- Each heading against its section, apart from E9. "On a coin that is against you, every bet is worse than
  fair" holds for every stake above 0, and the text says so.
- `fig-line.png` against L61–72 and the caption: 600, 360, 216, about 130, about 78 gamblers. 1.67, 2.78,
  4.63, 7.72, 12.86. Gambler 300 dotted. All agree. `fig-tree.png` against `@tbl-two` and L284–287: agrees.
  `cover.png`: agrees.
- Each worked example against its conclusion: `@tbl-allin`, `@tbl-doubling` (and the limit of $1,000: 1.95
  gamblers owe $511, which is $998, against $998 won), `@tbl-onetoss`, `@tbl-two`, the exercise.
- Sentences that compare or rank: "`chase` and `ride` are never ten times ahead after ten tosses" (the most
  they reach is 3.89 and 3.67). "The all-in-once gambler does better still" (60% against 47.9%). "`chase`
  grows more slowly than Kelly" (0.0080 against 0.0201 a toss). "After 100 tosses it is 22%, and after 400
  tosses it is 6%" (22.4% and 6.3%, exact count). "Runs out of lucky gamblers at the 14th toss" (1.3 gamblers
  after 13 tosses, 0.78 after 14). "One in 1.6 million" (1.63 million). Lab 1: gambler 10 lasts nine tosses
  and holds 99.23. In the doubling crowd 31.25 gamblers owe $31 after five tosses, and gambler 10 owes $63
  after six.
- The program: the three lines of output reproduce (means 1.0000, ahead 0.6%, 47.9%, 35.1%, ten times ahead
  0.6%, 0, 0).
- The box "The same calculation for every coin, at any odds": every line of algebra checked.
- The Fatou box: the argument is sound at the level it is told.

---

## Step 5. The series' rules

- **Exercises.** L428–432: "A rival stakes 30%", "Another rival bets everything", "A third rival says: 'My
  system…'". The sheet: a *classmate* bets or makes a claim. "Rival" is a new word, next to "the challenger"
  (you) of L166.
- **"Multiple" is reserved** for $Z_n = S_n/S_0$. L186: "when you count in multiples of Kelly's money". Also
  the cover's axis, "money, as a multiple of Kelly's". The post's own word is "times as much as Kelly".
- **A random variable without a symbol.** `@tbl-rv` row 4: "$P(\text{final ratio} = 0) = 1$". The sheet also
  says that Fatou's letters stay in the box, so $X_\infty$ is not free to use. The author has to choose. A
  plain way out is to keep the words and say in the row "in the box on Fatou's lemma this is $X_\infty$".
- **A symbol without an introduction.** $V_k/V_k^*$ and $V_k^*$ appear only in `@tbl-rv`, in the lab and in
  the letters table.
- **A word listed for a later part.** "Settles" is listed under Part 4. Part 3 uses it from L53 on, 20 times,
  and explains it only inside the closed box. "Floor" is listed under Part 6 (the two-thirds game). Part 3 has
  "their money has a floor at 0" (L116) and "Where did we use the floor at 0?" (L149). UNSURE whether Part 6
  means the same thing by it.
- **"Average" as a noun for a crowd.** L401: "which is an average of $1". At L70 the same kind of number for
  the line of 1,000 is "the mean", and `@tbl-doubling` has "Mean per gambler". The lab makes a useful rule of
  it (the hundred's *average* against the *mean* of the formulas). The body does not keep that rule.
- **Probability 1 written as "always" or "every".** L53 "something that always ends at 0". L100 "So every
  gambler settles at $1 ahead". L135 "Every gambler settles". L472 "In the long run all of them are". The
  sheet's lesson is about "cannot", and these are its cousins. Small.
- **The lab's own words.** "Fortune", "the best fraction", "growth per toss" (Step 3). UNSURE whether Part 1's
  lab already uses them.
- **"A lab task may only name what the picture shows."** Step 2 of the play lab names gamblers "very far above
  1" who are not in the picture.
- **"Say what you are looking for before you show the numbers."** The program's second and third numbers (audit 18).
- **Length.** About 6,200 words stand in the open, tables and the two open boxes at the end included, against
  the sheet's 4,200 to 5,600. UNSURE how the author counts.
- Not broken: no "in the mean", no short bar, no capital mu, capitals for random variables ($X_n$, $S_n$,
  $V_k$) and small letters for numbers ($f$, $r$, $h$, $n$). "Stake" and "bet" are kept apart. "Fold" is
  defined in the sentence after its first use. The closer has eleven words.

---

## Step 5b. The general case first

**Rows of the table.**

- Row 3, variance: only in words. Formula: $\Bigl(1 + \dfrac{(f - f^*)^2}{4pq}\Bigr)^{n} - 1$. Checked: 1.4501
  at $p = 0.6$, $f = 0.5$, $n = 10$, and 0.0806 at $p = 0.8$, $f = 0.5$, $n = 5$, which is the number in
  `play-sweep.png`.
- Row 3, SD: only in words. Formula: the square root of the line above.
- Rows 1, 2 and 4 lead with letters. Row 2's illustration lacks its second value (0 with chance $1 - p^n$).
- The three bullets under the table speak of "20%" where the table has $f^*$ ("If you stake 20% yourself",
  "The further your stake is from 20%").

**The body.** Each general form below was checked on a second coin ($p = 0.8$, or $p = 0.3$ for the coin
against you).

| L | The page says, in numbers | The general form |
|---|---|---|
| 27 | "each head multiplies the ratio by $2/1.2 = 1.667$" | by $2/(2p) = 1/p$ |
| 38 | "$5/3 \times 0.6 = 1$" | $(1/p) \times p = 1$ |
| 45 | $\mathbb{E}[S_n/S_n^*] = 1$ for the all-in gambler, shown on the 60% coin | $p^n \times (1/p)^n = 1$ for every coin with $p$ above $1/2$ |
| 70 | "$600 \times 5/3 = 1{,}000$" | $1{,}000\,p^n \times (1/p)^n = 1{,}000$ |
| 98–102 | the doubling crowd after 1, 2, 3 and 10 tosses | after $n$ tosses a share of $1/2^n$ owes $2^n - 1$, and $(1 - 1/2^n) \times 1 - (1/2^n)(2^n - 1) = 0$ |
| 106 | "$0.6 \times 5/3 + 0.4 \times 0 = 1$" (all-in once) | $p \times (1/p) + q \times 0 = 1$ |
| 190–198 | "$0.6 \times \frac{1+f}{1.2} + 0.4 \times \frac{1-f}{0.8}$" | $p\,\dfrac{1+f}{2p} + q\,\dfrac{1-f}{2q} = \tfrac12(1+f) + \tfrac12(1-f) = 1$ |
| 202 | "the 60% coin is a fair coin" | every coin with $p$ above $1/2$, at even money |
| 211 | "$0.45\,(1+f) + 0.55\,(1-f) = 1 - 0.1f$" | $p\,(1+f) + q\,(1-f) = 1 - (q - p)\,f$ |
| 393–395 | growth rates −0.0340 and 0.0201. "every steady stake other than 20%" | $\mu(f) = p\log(1+f) + q\log(1-f)$ is below $\mu(f^*)$ for every $f$ other than $f^*$ |
| 409 | "7.8% of them hold 12.86 times as much" | a share of $p^n$ holds $1/p^n$ times as much, which meets Markov's bound exactly |
| 421 | "a chance of 90% leaves room for a ratio of 1.11" | a chance of $c$ leaves room for a ratio of $1/c$ |
| 302–332 | the program has 0.6, 0.4, 1.2 and 0.8 written into `ratios` | a parameter `p`, with Kelly's factors `2 * p` and `2 * (1 - p)` |

The largest of these is L190–198. It is the derivation of the part's second main rule. With $2p$ and $2q$ it
is no longer than with 1.2 and 0.8, and it would make the first half of the closed box unnecessary for even
money. `@tbl-onetoss` and `@tbl-two` are examples that find a rule and may stay in numbers.

---

## Step 6. Verdict

### The five places that most need work

**1. The box of random variables (L455–473).** Eight of the twenty severity-2 entries are here or in the lab
under it. Fixes, all small:

- Split the opening paragraph in three: what the columns mean, the letters ($p$ above $1/2$, $q$, even money,
  $f^* = p - q$, Kelly's factors $2p$ and $2q$), and how to read row 1.
- Say "two random variables", and introduce $V_k/V_k^*$ in the body at L190: "Call your factor $V_k$ and
  Kelly's $V_k^*$, as in Part 1. Then the toss multiplies your ratio by $V_k/V_k^*$."
- Row 2: add "each head multiplies the ratio by $2/(2p) = 1/p$" and the second value of the illustration.
- Row 3: put the formula of Step 5b in the variance cell and "the square root of the variance" in the SD cell.
  Add one line under the table: "The tosses are independent and each factor has the mean 1. So the mean of
  the squared ratio is the mean of one squared factor, to the power $n$."
- Rewrite the second bullet (E1).
- Widen columns 1, 4 and 5.

**2. The morals of the play lab (L486–489).** Merge step 1 into step 2. Replace the last sentence of step 2
with: "The mean stays at 1 because of gamblers who are very far above 1. They are too rare to be among a
hundred. Watch the column *their average*. It sinks, and the amber line does not." In step 4 give the green
dots their reason: "Your hundred tosses held 58 heads, not 60. For 58 heads a stake of 16% would have been
best. That is luck, and no rule." Then end the step with the moral that it now lacks (Step 3).

**3. Why every other steady stake ends at 0 (L393–395), and the word "settles".** Add the missing link:
"Your ratio has a growth rate too. It is yours minus Kelly's. For a stake of 50% that is −0.0340 − 0.0201 =
−0.0541 a toss. For every stake other than Kelly's it is below 0. So the ratio shrinks toward 0." Check with
10%: 0.0150 − 0.0201 = −0.0051. And say once, at L53, what settling is: "A ratio settles at a number when it
comes as near to it as you like and stays there."

**4. One section doing two jobs, and five names for one thing (L78–160).** Put a heading before L106 or L116
that names the result ("Without borrowing, the long run can only lose"). Open L106 with its purpose: "In both
crowds something escaped. Here is a crowd where nothing does." Introduce "the final ratio" at L78, in place
of "the numbers where the gamblers settle", and use it from there on: "the mean of the final ratio" for "the
mean of the long run". Cut one of the three tellings at L52–78. Add "and it settles" to the bold rule at L118.

**5. The fair-coin derivation in letters (L186–218).** Split L186 so that the definition of a fair bet stands
alone, with "better than fair raises the mean, worse than fair lowers it". Write L190–198 with $p$, $q$, $2p$
and $2q$, and give the 60% numbers as the check underneath. Do the same at L211. Fix the pointer of L204.
Rewrite L421 so that it uses the inequality as stated: "The chance of a ratio of $r$ or more is at most
$1/r$. So a 90% chance needs $r$ to be 1.11 or less. A 60% chance needs 1.667 or less, which is what the
all-in-once gambler gets."

Also worth doing, in one line each: "classmate" for "rival" in the exercise. The letters table's column
heading (E7). "Times as much" for "multiples" at L186. Say at L409 that the all-in gambler meets the bound
exactly. Say at L417 where 22% and 6% come from.

### Ratings for this reader

- Clarity of the ideas: **7**
- Ease of reading: **6**
- Wish to read the next part: **7**

The body up to L452 would rate 8 for clarity on its own. The table of random variables, its bullets and the
lab morals pull the page down, and so does the count of names for the long-run quantity.
