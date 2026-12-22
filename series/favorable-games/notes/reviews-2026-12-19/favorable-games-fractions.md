# Review: Favorable Games, Part 2: The Bet, the Best and the Brink

Read: `page.md` whole, `sheet.md`, `cover.png`, `fig-curves.png`, `fig-cost.png`, `fig-plans.png`,
`tbl-rv.png`, `play-5.png`, `play-sweep.png`. Nothing else of the repository was opened.

Not reviewable: the first lab. `page.md` says "The files lab*.png show it", and the folder holds no
`lab*.png`. Its three tasks were checked by arithmetic only (all numbers reproduce), not against a picture.

Scripts: `reviews/favorable-games-fractions/work/rev_a.py` and `rev_b.py` (two older files `check.py`,
`check2.py` were already in that folder and were not used).

**Numbers.** Every number in the body, the five tables, the program output, the answers box, the
table of random variables and its three bullets was recomputed. All reproduce to the printed digits,
with the three small exceptions listed in Step 4 (E7, E8, E9). The faults of this page are in words,
symbols and order, not in arithmetic.

---

## Step 1. The reader's audit

Entries are in page order. Severity: 1 small bump, 2 rereads, 3 stops understanding.

| # | First words | Label | What is missing | Sev |
|---|---|---|---|:-:|
| 1 | "To compare bets we need a word for what a win brings." | CROWDED | One paragraph defines the odds, the letter $o$, two coins' odds, the profit $o - 1$, and a footnote on British odds. The profit $o - 1$ carries the whole next section and is the fifth sentence of a paragraph about something else. | 1 |
| 2 | "The horse in the last row is a bad bet." | WORD | "A long shot" is never explained. A reader who does not bet may not know it means a bet that rarely wins. | 1 |
| 3 | "The means agree because the edges agree. But the 40% coin" | STEP | "because the edges agree" is stated, not shown. One clause is missing: each mean factor is $1 + \text{edge} \times \text{stake} = 1 + 0.2 \times 0.2$. | 1 |
| 4 | "Why *half* the stake, and not a third? A winning dollar" | STEP | The paragraph shows that at half the stake a win adds the same share. It does not say why "the same share on a win" should decide the stake. The losses are not the same (10% against 20%). The reader gets a coincidence and a promise. The reason arrives twelve paragraphs later, as the bold line "At the best stake, a win grows your money by exactly your edge." | 2 |
| 5 | "The growth rate now has three arguments: the stake" | WHY | The notation $\mu(f; p, o)$ with a semicolon is new, unexplained and never used again. The paragraph sits between the formula and its check at even money. | 1 |
| 6 | "The best stake is at the top of this curve," | LOST | No curve has been drawn in this part yet. @fig-curves comes a whole section later. The reader must remember Part 1's picture to know that $\mu(f)$ has one top. Also: "The slope of $\log x$ is $1/x$" is true only for the natural log. The page never says that $\log$ is the natural log (no "ln", no "natural" on the page), and this reader knows logs mostly as base 2. | 2 |
| 7 | "Multiply each slope by its chance and add, and" | SYMBOL | $\mu'(f)$ appears with a prime that the sentence does not name. UNSURE: fine if Part 1 wrote "$\mu'$ is the slope". | 1 |
| 8 | "What if you have no edge? Then $po - 1$" | STEP | "to the left of it" means a stake below 0, which the reader has not been told can be read off the formula. "From a stake of 0 on, the curve only goes down" rests on a footnote. | 1 |
| 9 | "A dollar bet on either coin earns 20 cents" | STEP | The gain is defined only with the number 0.2. The general form $(po - 1) f$ is never written, and the table header says "Gain, $0.2f$". (See Step 5b.) | 1 |
| 10 | "You may wonder whether the two can be compared," | LOST | "a step in a log" is not a phrase this reader can unpack. The paragraph raises a doubt the reader did not have, answers it with $e^{0.0201}$, and stands between the table and the sentence that reads the table ("Now read the first two rows"). | 2 |
| 11 | "You can see where the four comes from in" | STEP | The pair costs $f^2$ for two tosses. The table's drag is per toss. The link, "so about $f^2/2$ per toss", is missing here, and it is exactly what the parabola paragraph needs four paragraphs later. | 1 |
| 12 | "Why does the drag eat half of the gain" | STEP | "On the 60% coin the drag is close to half the square of the stake" is asserted from one number (0.02 against 0.0199). The reader was just shown that a head and a tail together cost $f^2$. Nobody tells them that this is where the half comes from. | 2 |
| 13 | "This is 0 at $f = 0$. It is 0" (last sentence: "Other bets work the same way, with their own") | LOST | "their own number in place of the $1/2$" names no number and gives no way to find it. For the 40% coin the number is 1.1 (drag about $1.1 f^2$: 0.0110 against the table's 0.0103). With it the parabola tops at 9.1% and crosses 0 at 18.2%, not 10% and 20.4%. A reader who tries to "work the same way" on the page's second coin cannot. | 2 |
| 14 | "The drag is only *close* to a square, so" | CROWDED | Four claims in one paragraph: it is a rule of thumb, when it is good (with a number), when it is poor (with an example), and a stronger claim at even money. "within 2% of the double" can be read as 2 percentage points. (Computed: for every bet with edge and best stake both at most 5%, the brink is between 98.3% and 101.6% of the double. The claim holds as "2% of the double".) | 2 |
| 15 | "Write $d$ for the edge. At even money" (closed box) | SYMBOL | Two new letters for things that already have names: $d$ for the edge and $x$ for a stake, although the stake is $f$ everywhere else. The last display is labelled $\mu(2d)$ after six lines of $\mu(x)$. | 1 |
| 16 | "The lab shows both answers for every bet with" | CROWDED | One paragraph explains a floor, two axes, a solid surface, a see-through sheet, what "flat" means, two dots and how to turn the picture. (The picture itself was not in the folder.) | 2 |
| 17 | "**Give the friend a cut.** Real bookmakers do not" | CROWDED, WORD | A new idea, the cut, is defined inside a numbered lab task: nine sentences, one formula in numbers only ($2/1.05$), and a parenthesis that seems to undo it ("the cut has already been taken out"). The second lab's title and its task 3 then use "the cut" and the letter $c$ with no other definition anywhere on the page. A reader who skipped this task is lost there. | 2 |
| 18 | "Suppose that no two tosses are alike. Then each" | CROWDED | Six letters in four sentences ($p_k$, $q_k$, $o_k$, $f_k$, $V_k$, $W_k$). The table that follows rescues it. | 1 |
| 19 | "There is no luck in it. You can work" | CROWDED, WHY | Five things in one bullet: no luck, known before the toss, why the letter is Greek, a forward reference to Part 5 in brackets, and why there is an $n$. The reader cannot use the Part 5 remark, and it conflicts with the series' rule (Step 4, E1). | 2 |
| 20 | "In Part 1 every bet was the same, so" | CROWDED | The paragraph recalls Part 1's law, extends it, states it with "with probability 1", says what it means, and opens a list of two conditions. This reader needs the law of large numbers said once in plain words before it is extended. Here it gets half a clause. | 2 |
| 21 | "No toss can swing your money too far. It" | WHY | No reason is given why a limit is needed. One clause would do: a stake of 100% that loses leaves nothing, and the log of nothing is minus infinity. | 1 |
| 22 | "The second strategy is the best you can do" (in "The last strategy makes the right bet") | STEP | The claim sits in the text and its reason sits in a footnote. Fine as it is, but the footnote's "edge of 5%, so 5% is its best stake" is the only place the reader can check it. | 1 |
| 23 | "Part 1 showed how to describe a random variable:" | CROWDED | Seven sentences: four ways to describe a variable, what the formulas are for, what the numbers are for, what the second column does, what $P(X = x)$ means, and how to read row 1. $q$ is used in the table and is not among the letters the paragraph names. | 2 |
| 24 | "$D_k$, what a dollar on toss $k$ brings back" (table row 1) | SYMBOL | $D_k$ appears here for the first time. The body speaks of "what a dollar brings back on average, $po$" and never gives the variable a letter. | 2 |
| 25 | "$W_k = \log V_k$, the log factor of toss $k$" (row 3) | LOST | Variance and SD are sentences, not formulas. In `tbl-rv.png` they wrap to one word a line. "distance" is the third word on the page for the same thing (bullet 1 calls it "the gap" and "the stretch"), and "the usual distance" already means the SD. | 2 |
| 26 | "$\overline{W}_n$, the average of your first $n$ log factors, when" (row 4) | LOST | The "values and chances" cell gives a definition of $\overline{W}_n$ and the distribution of $W_k$, not the values and chances of $\overline{W}_n$. The variance is a sentence. There is no number, although the box says "The numbers are for the 40% coin". $W_k$ now has subscripted letters ($o_k$, $f_k$, $p_k$) where row 3 gave the same $W_k$ plain ones. | 2 |
| 27 | "**Each row is a Bernoulli variable, stretched and shifted.**" | STEP | Row 4 is not one. The next sentences say "the first three rows". "Write the toss as a number" makes a random variable with no symbol. The SD $\sqrt{pq}$ is asserted. | 2 |
| 28 | "**When the bets change, the log factors are still**" | CROWDED | Ten sentences and five ideas: different distributions, means add, variances add, a worked example, and the condition. The sum $\sqrt{100 \times 0.199^2}/200$ moves the "divided by $n^2$" of the table outside the root without a word. The result, "0.0101, give or take 0.0099", is the most striking number of the box and gets no comment. | 2 |
| 29 | "[Part 1](../favorable-games-wealthy-friend/#play-lab) has a lab that plays the rows" | LOST | The third sentence has 45 words and six items. "the random variables of @tbl-rv" is not what the lab shows: it has two more rows, $L_n$ and $S_n$. | 2 |
| 30 | "**Press *Play* and let the game run to toss 500.**" | WHY, SYMBOL | $L_n$, "the total growth", appears nowhere else on this page, not in the body, not in @tbl-rv, not in the letters table. The task gives four numbers and no reason to care about any of them. | 2 |
| 31 | "**Set the cut back to 0, and let Play move the stake.**" | WORD | "the hill of this part": the page never called the curve a hill. It is "the curve" and "the top of this curve" everywhere else. | 1 |
| 32 | "$f^*$, $f_k^*$ … the best stake, or Kelly fraction" (letters table) | WORD | "Kelly fraction" is new. The body says "best stake" and "Kelly gambler". Part 1 fixed "Kelly stake". | 1 |
| 33 | The box "The random variables of this part" as a whole | WHY | It comes after the page has ended ("Part 3 is about that question"). Nothing says what the reader gains from it now. Its bullet 2 holds the page's best one-line reason for the smaller stake on the 40% coin ($1.20 give or take $0.98 against $1.20 give or take $1.47), far from the section that asked "Why?". | 1 |

No entry reaches severity 3 in the body. The nearest are 13, 26 and 28.

Paragraphs that are fine and need nothing: the opening and the three questions, the ten bets of $1,
the edge, the break-even chance, the worked factors 1.4 and 0.8, the two tables of stakes, the six
lines of algebra with their reasons, @tbl-same, the "Say the gain is 4 and the drag is 2" paragraph,
the binary search and its table, the program, Try it yourself and its answers, the three strategies,
toss 7 and @tbl-general, "So make every bet as good as it can be", and the 20%/45% switch.

---

## Step 2. The table of random variables

Recomputed for $p = 0.4$, $o = 3$, $f = 0.1$, $q = 0.6$ from the equations in the second column.

| Row | Mean (page / mine) | Variance (page / mine) | SD (page / mine) | SD² |
|---|---|---|---|---|
| $D_k$ | 1.20 / 1.2000 | 2.16 / 2.1600 | 1.47 / 1.4697 | 2.1609, agrees |
| $V_k$ | 1.02 / 1.0200 | 0.0216 / 0.021600 | 0.147 / 0.14697 | 0.021609, agrees |
| $W_k$ | 0.0097 / 0.009712 | 0.0199 / 0.019863 | 0.141 / 0.14093 | 0.019881, agrees |
| $\overline{W}_n$ | $\overline{\mu}_n$ | no number | no number | n/a |

All printed numbers reproduce. No wrong number in the table.

**Row 1, $D_k$.**
- Words: yes. Introduced in the body: **no**. $D_k$ is first seen in this table (audit 24).
- Equation: correct. Chances $p + q = 1$. Readable. $q$ is defined in the body (the edge paragraph), not in the box's opening lines, which name only $p$, $o$, $f$.
- Formulas $po$, $o^2pq$, $o\sqrt{pq}$: correct (also on the 60% coin at even money: SD $= 2\sqrt{0.24} = 0.98$, as bullet 2 says).
- Agrees with the body: the edge is this mean minus 1.
- Picture: "in dollars" stands as a third line under the two equations and reads like a third value. Otherwise fine.

**Row 2, $V_k$.**
- Words and body: yes, same name, same meaning.
- Equation correct and complete. Mean $1 + (po - 1)f$ is right, and it is 1 plus the gain of the body. The page never says so, and it would tie the table to the section on gain and drag in one clause.
- Formulas $o^2f^2pq$ and $of\sqrt{pq}$: correct.
- Picture: fine.

**Row 3, $W_k$.**
- Words and body: yes.
- Equation correct and complete.
- Mean $\mu(f)$: correct, and it agrees with the body ($\mu_7 = 0.0097$).
- Variance and SD are given in words. They are correct: $0.24 \times (0.18232 + 0.10536)^2 = 0.01986$. The formula in letters exists (Step 5b).
- Picture: **the worst cell of the table.** The variance cell runs to eight lines of one word each ("pq times / the / squared / distance / between / its two / values / 0.0199"), the SD cell to six. The row is about three times as tall as rows 1 and 2.
- The digits 0.0199 are also the drag of the 60% coin at 20% in @tbl-cost. Here they are the variance of the 40% coin at 10%. A reader may conclude that the drag is the variance. (It is about half the variance: 0.0103 against 0.0199 on this coin.) Severity 1.

**Row 4, $\overline{W}_n$.**
- Words and body: yes, "what happened to you".
- Second column: correct as far as it goes, but it is not a distribution of $\overline{W}_n$ (audit 26). If none can be written for changing bets, the cell should say so in five words.
- Mean $\overline{\mu}_n$: correct for a strategy that does not look back. The condition is in bullet 3 only.
- Variance in words: correct, given independence. No number. For the box's own example (the same bet every toss) it is $0.0199/n$ and the SD is $0.141/\sqrt{n}$. The lab prints exactly these at $n = 5$: 0.00397 and 0.063 (mine: 0.003973, 0.06303).
- Picture: the first line of the second cell breaks as "$\overline{W}_n = \frac{W_1 + \cdots + W_n}{n}$, and toss $k$ / has its own bet:". Variance cell: seven lines of one or two words.

**The three bullets under the table.**
- Bullet 1: the heading is wrong for row 4 (E2). The stretches $o$, $of$ and the gap of the logs are correct.
- Bullet 2: $1.20 give or take $0.98 and $1.47: both reproduce (0.9798, 1.4697). "The wilder bet has the smaller best stake" holds for every pair of bets with the same edge (the SD $o\sqrt{pq}$ rises with $o$, the stake falls).
- Bullet 3: 0.199 (mine 0.19864), 0.0101 (mine 0.010068), 0.0099 (mine 0.009932). See E3 and E9.

---

## Step 3. The lab box "Press play"

Numbers not recomputed, except where a printed sum should follow from its printed inputs.

**Opening lines.** Followable, but only just (audit 29). Two faults:
- "the same lab with the random variables of @tbl-rv": the lab's table has six rows. $L_n$ and $S_n$ are not in @tbl-rv, and task 2 is about $L_n$.
- The opening describes the two columns "the hundred gamblers, their average, their variance" at length. No task ever sends the reader to them. Either a task uses them or the opening should not spend a clause on them.
- "The cut" is in the box's title and in task 3. It is defined only in task 3 of the first lab (audit 17).

**Task 1, five single steps.** Says what to do and what to look at. The moral ("The formulas take no notice of your luck") is supported: `play-5.png` shows $0.00, 0.9, −0.105 against $1.20, 2.16. "One gambler in thirteen" is right ($0.6^5 = 1/12.9$). Agrees with the screenshot.

**Task 2, run to toss 500.** Says what to do and what to look at. **Says nothing about why it matters.** Four numbers, no moral. Two morals are there for the taking and both are true on the printed numbers: you began with five losses and still ended at $30.50, and your 3.42 lies within one "give or take" (3.15) of the mean 4.86. Also: $e^{3.42} = 30.57$, not 30.50 (E8). And $L_n$ needs six words: "the sum of your log factors".

**Task 3, Play moves the cut.** Does, looks, and has a moral. The moral is rounded the wrong way: "With a cut of 10% it stands at the brink." The brink is 10.6%, the stake is 10%, and the task itself says the mean stays above 0 until a cut of 11%. (Mine: at a cut of 10% the growth rate of a 10% stake is +0.0005, so the amber line is at +0.26 after 500 tosses.) Three tens and an eleven in three sentences: a stake of 10%, a cut of 10%, a brink of 10.6%, a cut of 11%. The task depends on task 2 having been run, or the picture shows 5 tosses, not 500. It does not say so.

**Task 4, Play moves the stake.** Does, looks, and ties back to the post. "the hill of this part" should be "the growth rate curve of @fig-curves, times 500 tosses" in the page's own words. "from 21% on it is below 0, just past the brink of 20.4%" is right.

**A task to cut?** None. Task 2 should either get a moral or be folded into task 3 as its first sentence ("Press Play and let the game run to toss 500").

**Against the screenshots.** `play-5.png` agrees with task 1 and with the starting values. `play-sweep.png` shows a sweep of the chance $p$, which no task uses, so tasks 3 and 4 cannot be checked against a picture. The amber line and band are as the tasks describe them.

---

## Step 4. Errors and conflicts

**E1. Conflict with the series' rule on capital letters.**
"(A gambler who chooses the stakes by looking at earlier tosses has growth rates that depend on luck. Part 5 meets one, and gives the random growth rate a capital letter.)"
The sheet says: "No capital mu", and Part 5 writes the learner's rate as $\mu(2G_n - 1)$. The page promises a letter that the series has since ruled out.
Correction: cut the whole parenthesis. The closing section already says that the argument left this gambler out.

**E2. A heading that contradicts its own table.**
"**Each row is a Bernoulli variable, stretched and shifted.**"
Row 4 is an average of $n$ of them, not one. The next sentences say "Each of the first three rows".
Correction: "**The first three rows are one Bernoulli variable, stretched and shifted.**"

**E3. "Both rules" is one rule too many.**
"Both rules need a strategy that does not look at how earlier tosses landed."
Means add always. Only the rule for variances needs independent parts. What fails for a strategy that looks back is something else: $\overline{\mu}_n$ is then itself random, so it cannot be "the mean" of $\overline{W}_n$. UNSURE how Part 1 worded the rule for means, but as written the sentence says that means stop adding, and Part 3 will add means of things that are not independent.
Correction: "The rule for variances needs a strategy that does not look at how earlier tosses landed. If it does look, a stake depends on earlier tosses, and the log factors are no longer independent."

**E4. The lab is not "the same lab with the random variables of @tbl-rv".**
"This is the same lab with the random variables of @tbl-rv."
`play-5.png` shows six rows. $L_n$ and $S_n$ are not in @tbl-rv or anywhere else on the page, and task 2 is built on $L_n$.
Correction: "This is the same lab. Its table has the four rows of @tbl-rv, and under them the total growth $L_n$ (the sum of your log factors) and your fortune $S_n$ from Part 1."

**E5. A moral rounded in the unsafe direction.**
"Your stake of 10% was the best one without a cut. With a cut of 10% it stands at the brink."
Brink 10.6%, stake 10%, growth still above 0 (the task's own "from a cut of 11% on").
Correction: "With a cut of 10% it is nearly at the brink, and it earns next to nothing."

**E6. The heading and the bold rule say "quadruples". The numbers say "about".**
"### Double the stake, and the gain doubles but the drag quadruples" and "**Doubling the stake doubles the gain and quadruples the drag.**"
On the page's numbers the drag goes up 4.15 times on the 60% coin (0.0199 to 0.0824) and 3.82 times on the 40% coin (0.0103 to 0.0393). The text between says "about *four* times" and "nearly four times". The gain doubles exactly.
Correction: "about quadruples" in both places, or "roughly four times".

**E7. "Other bets work the same way" does not work on the page's other bet.**
"Other bets work the same way, with their own edge in place of 0.2 and their own number in place of the $1/2$."
For the 40% coin at odds of 3 the number is $\bigl(p(o-1)^2 + q\bigr)/2 = 1.1$. The parabola $0.2f - 1.1f^2$ tops at 9.1% and crosses 0 at 18.2%. The page gives 10% and 20.4%. So the parabola puts the brink below twice the best stake, and the true brink is above it. Not wrong as an approximation, but the reader who tests it gets the opposite side from the one @fig-curves shows.
Correction: cut the sentence, or replace it with: "Every bet has such a parabola, with its own two numbers. It is exact for no bet, and that is why the rule says *about* twice."

**E8. A printed result that does not follow from its printed input** (sheet: "A printed sum must work out from its printed inputs").
"Your own total growth is 3.42, so your dollar has become $30.50."
$e^{3.42} = 30.57$. (195 wins in 500 give a total growth of 3.4177 and $30.50.)
Correction: print "3.418".

**E9. The same, in bullet 3.**
"give or take $\sqrt{100 \times 0.199^2}/200 = 0.0099$"
From the printed 0.199 the sum is $1.99/200 = 0.00995$, which a reader rounds to 0.0100. With the unrounded SD 0.19864 it is 0.00993.
Correction: print 0.1986 in both places, or write "$10 \times 0.1986/200 = 0.0099$".

**E10. The letters table uses a name the series does not have.**
"the best stake, or Kelly fraction: edge over profit"
Part 1 fixed "best stake or Kelly stake". The sheet makes "stake" the word for the fraction.
Correction: "the best stake, or Kelly stake".

**E11. Missing pictures.** "**[INTERACTIVE LAB 1 stands here. The files lab*.png show it.]**" No such file is in the review folder. If the published page shows the lab this is a fault of the review bundle only.

**Checked and found right** (each tested on the page's own numbers or on a grid):
- every heading against its section, apart from E2 and E6;
- @fig-curves against its paragraph and caption (best stakes 10% and 20%, brinks 20.4% and 38.9%, both curves from 0);
- @fig-cost against its caption (largest distance 0.0201 at 20%, lines meet at 38.9%);
- @fig-plans against @tbl-plans ($7.49, $1.28, $0.13);
- "Half the stake does much better" (2.64 against 1.07);
- "the best of these stakes is 10%";
- "Your growth rate is lower than the gain" (true for every bet and stake, since $\log(1 + x) \le x$);
- "At the best stake, the drag has eaten about half of the gain" on the two coins (49.7% and 51.4%). It is 39.6% on the strong favourite of @tbl-same and 52.4% on the last row, so it is a statement about these coins and the page words it that way;
- "If both are under 5%, the true brink is within 2% of the double" (grid of edges from 0.1% to 5% and odds from 1.01 to 1000, keeping the bets with a best stake of at most 5%: 98.3% to 101.6%);
- "Its brink is at 91%, only one and a half times as far out" (0.9073, ratio 1.51);
- "twice the best stake is *always* past the brink" at even money, and the series in the box (the sum reproduces −0.002447);
- "after 50 steps the range is narrower than $10^{-15}$" ($7.1 \times 10^{-16}$);
- "The second strategy is the best you can do with one stake" (the maximum over all single stakes is at 5.00%);
- "it grows ten times more slowly" (10.2 times);
- the three checks $e^{200 \times \dots}$ against @tbl-plans;
- the cut of 5% (1.905, 15.8%, 30.9%, edge 14 cents) and of 20% (edge exactly 0);
- "only 0.6% of them still hold any money … $6.19";
- "Never. Double. It." and "By about twice the best stake the growth is gone, and on a strong favourite it goes sooner": true on every bet of the page. On the two long shots the growth lasts a hair longer (brinks 20.4% and 8.4% against doubles of 20% and 8%), which "about" covers.

---

## Step 5. The series' rules

1. **Capital letter for a random growth rate.** "Part 5 meets one, and gives the random growth rate a capital letter." Against "No capital mu." (E1)
2. **A random variable without a symbol.** "Write the toss as a number, 1 for a win and 0 for a loss. That number has the distribution $\text{Bernoulli}(p)$". Part 1 fixed $H_k$ for heads. Use it: "Part 1's $H_k$ is 1 for a win and 0 for a loss."
3. **A random variable that the body never names.** $D_k$ has a symbol and words in the table and in the letters table, but the body does not introduce it. The sheet asks that a new variable goes into @tbl-rv. It does not excuse the body.
4. **A word that a later part reserves.** "the gap between $\overline{W}_n$ and $\overline{\mu}_n$ closes to 0" and "the gap between them is the stretch". Part 5 fixes *the gap* as Kelly's money divided by the gambler's. Here it is a difference, twice, of two different things. Say "the difference" in the first place and "the distance between its two values" (the table's own words) in the second.
5. **A word from a later part, used early.** "The amber curve is the hill of this part." *Hill* and *top* are Part 9's. The page's word is "the curve".
6. **A word from a later part, used early.** "A long shot can be a good bet". *Long shot* is Part 10's. Here it is undefined (audit 2).
7. **"Kelly fraction"** in the letters table, for "Kelly stake". (E10)
8. **Three words for one quantity.** Row 3: "the distance between its two values". Bullet 1: "the gap between them is the stretch". The sheet has *stretch* (from Part 1) and gives *distance* to the SD ("the usual distance").
9. **New words for the SD.** "Two bets can have the same mean and different spreads", "The wilder bet", "swings wider". The fixed words are *the usual distance* and *give or take*. "Swings" is Part 1's and fine. "spreads" and "wilder" are new.
10. **A new word for the growth rate.** Caption of @fig-plans: "Each line is drawn at the strategy's average pace." The fixed word is *growth rate*.
11. **"Cannot" for something of chance 0.** "Leo Breiman … proved that nobody can." and "In the long run every one of them is broke". The sheet: write "with probability 1". Suggested: "proved that, with probability 1, nobody does."
12. **Small letters that clash with the capital rule.** The closed box writes $d$ for the edge and $x$ for a stake. By the rule, small $d$ reads as a value of $D_k$. It is not: $D_k$ takes $o$ or 0, and the edge is its mean minus 1. The stake already has the letter $f$. Use $p - q$ (or $f^*$, which is the same number at even money) for $d$, and $f$ for $x$.
13. **The letter $c$.** The lab calls the cut $c$ ("The friend's cut, c"; task 3: "*the cut, c*"). The sheet gives $c$ to the *commission* of the companion posts and gives the cut no letter. UNSURE whether these are meant to be one thing. If not, the letter is taken twice. $c$, $L_n$ and $S_n$ are also missing from "The letters of this part".
14. **The natural log is never named.** The sheet writes $W_k = \ln V_k$. The page writes $\log$ throughout and uses $e$. One reminder at "The slope of $\log x$ is $1/x$" is needed: "($\log$ is the natural log, as in Part 1)".

Kept correctly: "on average" and "the mean" (no "in the mean"), every average with a full bar, "the gambler in the middle" (no "typical"), British "favour", the Try it yourself box on a new case with closed answers, a closed table of letters, a closer of twelve words, "with probability 1" for the law of large numbers, heads only.

---

## Step 5b. The general case first

**Rows of @tbl-rv without a formula in letters, or without the example's numbers.**

| Row, cell | What the page has | Formula in letters | Checked on |
|---|---|---|---|
| $W_k$, variance | "$pq$ times the squared distance between its two values" | $pq\left[\log\dfrac{1 + (o - 1)f}{1 - f}\right]^2$ | 40% coin, odds 3, 10%: 0.019863. 60% coin, even money, 20%: 0.039456. $p = 0.25$, $o = 5$, $f = 0.05$: 0.010233. All equal the variance from the two values. |
| $W_k$, SD | "$\sqrt{pq}$ times the distance between its two values" | $\sqrt{pq}\,\log\dfrac{1 + (o - 1)f}{1 - f}$ | same three bets: 0.14093, 0.19864, 0.10116 |
| $\overline{W}_n$, variance | "the $n$ variances $\operatorname{Var}[W_k]$ added up, and divided by $n^2$" | $\dfrac{1}{n^2}\displaystyle\sum_{k=1}^{n} \operatorname{Var}[W_k]$, then the example: $\dfrac{0.0199}{n}$ when every toss is the 40% coin | $n = 5$: 0.003973 (the lab shows 0.00397). Two-coin strategy, $n = 200$: 0.0000986 |
| $\overline{W}_n$, SD | "the square root of that variance" | $\dfrac{1}{n}\sqrt{\displaystyle\sum_{k=1}^{n} \operatorname{Var}[W_k]}$, then $\dfrac{0.141}{\sqrt{n}}$ | $n = 5$: 0.06303 (lab 0.063). Two-coin strategy: 0.00993 (page 0.0099) |
| $\overline{W}_n$, mean | $\overline{\mu}_n$, no number | add: "0.0097 when every toss is the 40% coin" | 0.009712 |

Rows 1 and 2 and the mean of row 3 already lead with letters. The numbers under them carry no label. The sheet's form is "On the 40% coin: …". The box's opening lines cover it, so this is a matter of taste.

**Places in the body where a rule that holds for every coin is stated only in one coin's numbers.**

1. "So a stake of $f$ earns $0.2f$ per toss, on average, for each dollar you hold. Call this the **gain**." and the header "Gain, $0.2f$" in @tbl-cost.
   General: gain $= (po - 1)f$. Then "On both of our coins the edge is 0.2, so the gain is $0.2f$."
   Checked: $p = 0.5$, $o = 3$, $f = 0.25$ gives 0.125, and the mean factor is $0.5 \times 1.5 + 0.5 \times 0.75 = 1.125$.
2. "the mean factor is $0.6 \times 1.2 + 0.4 \times 0.8 = 1.04$" and "The means agree because the edges agree."
   General: mean factor $= 1 + (po - 1)f$, which is 1 plus the gain. This is row 2 of @tbl-rv. Checked on $p = 0.55$ at even money, $f = 0.1$: 1.01. This example finds a rule, so the numbers may stay first. The rule itself is never written in the body.
3. "So the growth rate is close to $0.2f - \dfrac{f^2}{2}$"
   General, at even money: $\mu(f) \approx (p - q)f - \dfrac{f^2}{2}$, which is 0 at $f = 2(p - q) = 2f^*$. Checked on $p = 0.55$, $f = 0.1$: 0.00500 against the true 0.00501.
   For any odds: $\mu(f) \approx (po - 1)f - \bigl(p(o - 1)^2 + q\bigr)\dfrac{f^2}{2}$. Checked on the 40% coin at 10%: 0.0090 against 0.0097. On $p = 0.25$, $o = 5$, $f = 0.05$: 0.0066 against 0.0071. This form is rough, and I would not print it (see E7). The even-money form is enough.
4. "So a winning dollar at even money brings back $2/1.05 = 1.905$ dollars"
   General: with a cut $c$ the odds $o$ become $o/(1 + c)$. The lab's own small print says so ("The cut c divides the odds by 1 + c"). The page does not. Checked: $3/1.1 = 2.727$ gives the best stake 5.3% of the second lab's task 3.
5. "At a cut of 20% the edge is gone"
   General: the edge is gone when $1 + c$ reaches $po$. On the 60% coin $po = 1.2$. On the 40% coin at odds of 3 it is also 1.2. (Task 3 of the second lab finds 11% because there the reader keeps a stake of 10%, which is not the same question.)
6. "$1.20 give or take $0.98, and the second as $1.20 give or take $1.47" (bullet 2): the general forms $po$ and $o\sqrt{pq}$ are in the table above it. Fine.

Already general first, and right: the edge, the break-even chance, the two factors, $\mu(f)$, $\mu'(f)$, $f^*$, $\mu_k$, $\overline{W}_n$, $\overline{\mu}_n$, $f_k^*$, and the proof in the closed box.

---

## Step 6. Verdict

### The five places that most need work, worst first

**1. The table of random variables, rows 3 and 4, and bullet 3 under it.**
Audit 24 to 28, E2, E3, E9, Step 5b.
- Put the two formulas for $W_k$ in letters (Step 5b). That also cures the eight-line cell in the picture.
- Give row 4 its sum in letters and the example's numbers: $0.0097$, $0.0199/n$, $0.141/\sqrt{n}$.
- Introduce $D_k$ in the body, in one sentence at the edge: "Write $D_k$ for what a dollar on toss $k$ brings back. It is $o$ with chance $p$ and 0 with chance $q$, so its mean is $po$."
- Change the heading of bullet 1 to "The first three rows", and name the toss $H_k$.
- Split bullet 3 in two. First: the two rules and the last cell. Second: the example. Write the sum so that it follows the table: "Each of the 100 tosses with a stake has a variance of 0.0395. Together that is 3.95. Divide by $200^2$ and take the root: 0.0099." (Checked: $\sqrt{3.95}/200 = 0.00994$.) Then say what it means: "So after 200 tosses the best strategy is 0.0101, give or take 0.0099. It can easily still be behind." (Computed: it is behind in 18 games of 100.)

**2. "Why does the drag eat half of the gain at the best stake".**
Audit 11, 12, 13, E7.
- Earn the $f^2/2$ from the pair that the page has just shown. After "So the pair costs you $f^2$" add: "That is the cost of two tosses. One toss costs about half of it, $f^2/2$."
- Then the parabola paragraph can start from it: "So at even money the drag is close to $f^2/2$. Check it at 20%: $0.2^2/2$ is 0.02, and the table says 0.0199."
- Write the parabola with $p - q$ first, then 0.2.
- Cut "Other bets work the same way, with their own edge in place of 0.2 and their own number in place of the $1/2$."
- Split the next paragraph ("The drag is only *close* to a square") into two: when the rule is good, and when it is poor.

**3. The cut.**
Audit 17, E5, Step 5 item 13, Step 5b items 4 and 5.
- Take the definition out of the lab task. Give it three sentences of its own before the first lab: "Real bookmakers keep a part of what a win should pay. We call it the **cut**, $c$. With a cut the odds $o$ become $o/(1 + c)$. A cut of 5% turns even money, 2, into $2/1.05 = 1.905$."
- Task 3 of the first lab then only says what to set and what to read.
- Cut the parenthesis "(When a bookmaker quotes you odds, the cut has already been taken out of them.)" or move it to a footnote.
- In the second lab write "nearly at the brink".
- Decide whether $c$ is the cut or the commission, and put it in the letters table.

**4. "What your strategy was worth" and the law of large numbers.**
Audit 19, 20, 21, E1.
- Cut the parenthesis about Part 5.
- Give the law one paragraph of its own before extending it: "Part 1 used the law of large numbers. It says that the average of many independent tosses of the same bet closes in on the mean of one toss. There, the average was $\overline{W}_n$ and the mean was $\mu(f)$." Then a new paragraph: "The law also covers bets that change."
- Add the reason for the second condition in one sentence.

**5. The order of the second section.**
Audit 4, 6, 10.
- Move "Why *half* the stake, and not a third?" to just after the bold line "At the best stake, a win grows your money by exactly your edge." There it is a consequence and needs no promise: "That is why the 40% coin gets half the stake. A win pays $2 on the dollar there and $1 on the 60% coin, so half the stake adds the same 20%."
- Before "The best stake is at the top of this curve", say what the curve is: "Draw $\mu(f)$ against $f$. As in Part 1 it rises from 0, reaches one top and falls. (@fig-curves below shows it.)" And add "($\log$ is the natural log, as in Part 1.)"
- Move "You may wonder whether the two can be compared" into a footnote on the header of @tbl-cost.

Also worth ten minutes: give task 2 of the second lab a moral and a definition of $L_n$ (Step 3), and move the sentence about $1.20 give or take $0.98 and $1.47 up to "Wider swings cost more", where the reader asked for it.

### Ratings for this reader

- Clarity of the ideas: **7**
- Ease of reading: **6**
- Wish to read the next part: **7**
