# Review: Favorable Games, Part 4: Buy Low, Sell High

Read: `page.md` whole, `sheet.md`, `cover.png`, `fig-trader.png`, `tbl-rv.png`, `play-5.png`, `play-sweep.png`.
Not supplied: any `lab*.png`. page.md says "The files lab*.png show it" for INTERACTIVE LAB 1, and the folder has none.
So the three steps under "Try three things" (rivals 84 and 9) were checked against the text and by computation only, never against a picture.

Scripts: `reviews/favorable-games-martingales/work/review.py` and `more.py` (exact enumeration and toss-by-toss chances; exit code 0).

What reproduced, so the author need not look again: @tbl-ever (16.7/25.3, 4.0/42.3, 0.0/43.0), @tbl-freeze, the 2.403 and 0.526 of the frozen
gambler, @tbl-trader, @tbl-bounds, 0.64 and 0.512, @tbl-climbs (45.6, 20.5, 9.1, 3.9, 1.6), the −0.054, the 19.9% of lab step 3, all five answers
of "Try it yourself", and every number of @tbl-rv (details in Step 2).

---

## Step 1. The reader's audit

Entries are in page order. Severity 1 = bump, 2 = rereads, 3 = stops understanding. There is no severity 3 in the body. The two closest are A19 and the lab steps (Step 3).

| # | First words | Label | What is missing | Sev |
|---|---|---|---|:-:|
| A1 | "*Count any gambler's money in multiples of Kelly's, and*" (subtitle) | WORD | "multiples" is the sheet's word for $Z_n = S_n/S_0$; here it means the ratio to Kelly. The subtitle also ends without a full stop ("The chance of that is 0"). | 1 |
| A2 | "The proof comes first, because it is short." | WHY | "Two such functions will do all the work" does not name them. Say: one freezes a lead, one buys low and sells high. | 1 |
| A3 | "First, a reminder of how we compare. $S_n$ is" | STEP | "a head multiplies the ratio by $(1 + f)/1.2$" lacks its reason in one clause: your money times $1 + f$, Kelly's times 1.2. Numbers only (see 5b). | 1 |
| A4 | "Take any box in any tree, and call" | CROWDED | One paragraph brings $x$, $f$, "the coin has no memory", both outcomes, a footnote that names the conditional mean, and the formula. | 2 |
| A5 | "A tree with fifteen tosses ends in 32,768" | CROWDED | The four arguments of the function, how it recurses, and two gamblers, in one paragraph. The printed line "starting from a ratio of 0.7 instead" is not announced before the program. | 2 |
| A6 | "The same step takes us from two tosses" | CROWDED | Induction, its link to recursion, and the conclusion ("The game starts at a ratio of 1, so:") share a paragraph. The conclusion deserves its own line. | 1 |
| A7 | "What about other coins? On the 60% coin" | STEP | The rule for every coin rests on "Part 3 showed". One line in letters would show it here (see 5b, B1). | 2 |
| A8 | "And a coin without an edge? There the" | CROWDED, STEP | Five ideas: Kelly stakes nothing, the ratio is your own money, the 45% coin, the fair coin in brackets, Part 3. Then the last two sentences squeeze the whole induction into "the next fold starts from numbers that are no higher than before". | 2 |
| A9 | "That holds for a game of 10 tosses," | STEP | "The chance that this *ever* happens is the number that these chances rise to" is asserted. One clause would do: every game in which it ever happens is a game in which it has happened by some toss. | 1 |
| A10 | "**No strategy has more than a one-in-two chance**" | LOST | "of *ever* being twice as rich …, not even for a moment" joins "ever" to "not even". Write: "…of being twice as rich as Kelly at any time, even for a moment." | 1 |
| A11 | "Two was only an example. The same argument" | STEP | Markov's inequality was recalled only for 2 ("at most $1/2$"). Say that Part 3 gave it for every $r$: the chance of a ratio of $r$ or more is at most $1/r$. | 1 |
| A12 | "Is freezing a way to beat the game," | LOST | "then you pay for those who do" is loose. Nobody pays anybody. Say: "then you end below Kelly, and that balances those who got there." | 1 |
| A13 | "**Or it stays below some number.** Then it" | CROWDED | Three ideas: swings that die out, a ratio that creeps, swings that do not die out and the two levels in between. Split after "(…by less and less.)". | 2 |
| A14 | "We call the gambler whose ratio goes up" | CROWDED | Two new characters, the price picture, "copy the stakes", the same-factor fact, and the meaning of buy and sell, in one paragraph. Split before "A ratio is not for sale". | 2 |
| A15 | "The stretch from buying to selling is called" | CROWDED, WHY | Defines the climb, adds "It counts only when the trader has sold" with no reason, then introduces the table, the two factors and the tosses. The reason (a climb must end at 1 or more to be worth a doubling) comes four paragraphs later. | 2 |
| A16 | "Now we put two facts together. The first" | LOST | "(Those fix the rival's ratio, and also the rival's next stake.)" is the one sentence that shows the trader is a strategy, and it sits in brackets. | 1 |
| A17 | "There are endlessly many pairs of levels to" | LOST | "…the ratio must not keep crossing *any* of them. That has a chance of 0 too." "That" points at "must not keep crossing any", which is the event with chance 1. The reader reads the opposite. See E3. | 2 |
| A18 | "2. **The mean of that number is at**" | WHY | The reader has just learnt that the mean is exactly 1 after every toss on the 60% coin. Why "at most" for the number where it settles? The answer ("a mean that escapes") comes one section later, in brackets. Point forward in half a sentence. | 1 |
| A19 | "- For a gambler who stakes 50% on" | SYMBOL, STEP | "$0.6 \log 1.25 + 0.4 \log 0.625 = -0.054$": "log" has no base. This reader's log is base 2, which gives −0.078 (computed). Part 1 writes $\ln$ (sheet: $W_k = \ln V_k$). Also the step "so the ratio shrinks to nothing" needs Part 1's rule named: the average step closes in on its mean. | 2 |
| A20 | "What does the theorem say about a fair" | WORD | "beat a fair coin" is not defined, and exercise 1 has a quitter who wins with chance 5/8. Say "raise the mean of their money above the $1". | 1 |
| A21 | "Breiman's own proof takes only a few lines," | WORD | "martingales" in the body (see Step 5). | 1 |
| A22 | "The bound holds for every rival, however they" (and the heading "How close is the bound?") | WHY | The bound on climbs was three headings ago. In between came the theorem, Breiman's wording, the martingale box, "Where does the ratio settle?" and a first pointer to Part 5. The reader has to work out which bound. | 2 |
| A23 | "2. **Meet a swinger.** Rival number 9 makes" | WORD | "swinger" is a new name for a character the part calls "the rival", and it has another meaning in English. | 1 |
| A24 | "So every ratio to Kelly settles, and nobody" | WHY | The same pointer to Part 5 was given 50 lines earlier ("Which strategies end up like that? That is the question of Part 5."). And this closing paragraph is followed by about 1,250 more open words (table box, lab, letters). | 1 |
| A25 | "As in Part 1, a distribution lists the" (box opening) | CROWDED | Eight sentences: distribution, $\mathbb{E}$, Var, the letters $p$, $q$, $f^*$, the example coin, what column two does, $P(X = x)$, how to read row one. | 2 |
| A26 | "- **The ratios of one game are not independent.**" | CROWDED, WHY | Ratios not independent, factors not independent, "variances add is of no use", the property of row one, and a bracket on bad coins. The reader was never tempted to add variances of ratios, which multiply. | 2 |
| A27 | "- **The climbs behave like a run of heads**" | LOST | "or better": better for whom? Say "or rarer". | 1 |
| A28 | "[Part 1](../favorable-games-wealthy-friend/#play-lab) has a lab that plays the" (lab opening) | CROWDED | Six sentences of instructions before the reader has seen the lab. See Step 3. | 2 |
| A29 | "$S_n$, $S_n^*$ … $4 and $1.44 for the all-in gambler after two heads" (letters table) | WORD | "The all-in gambler" does not appear in this part. The part has "the all-in-once gambler", who would hold $2.40 and $1.44 (the numbers $4, $1.44 and 2.778 are right for a gambler who stakes everything twice). Use a gambler of this part: after four heads the 50% gambler has $5.06 and Kelly $2.07, a ratio of 2.441. | 1 |

---

## Step 2. The table of random variables

All letters used in the equations ($p$, $q$, $f$, $f^*$, $x$, $r$, $a$, $b$, $m$, $n$, $k$) are defined in the row, in the box's opening lines or in the body, with the exceptions listed.

**The whole table**

- T1. **No standard deviation.** The columns are "Mean" and "Variance". The sheet says a row gives "its values, chances, mean and SD", and Part 1 taught the reader to read the SD as "give or take". The box's opening line names the SD ("the square of its standard deviation") and the lab under the table shows an SD column. A variance of a ratio, in squared units, means nothing to this reader. The values, all computed: row 1 $x\,|f - f^*| / (2\sqrt{pq})$, which is $1.021\,x\,|f - 0.2|$ on the 60% coin (0.306 for $x = 1$, $f = 0.5$, as the lab shows); row 3 0.88; row 4 1.18; row 5 $\sqrt{q/p} = 0.82$ for the all-in-once gambler.
- T2. **The scope is not stated.** "A coin that lands heads with chance $p$ … where Kelly stakes $f^* = p - q$" holds only for $p \ge 1/2$. Below that, $p - q$ is negative and Kelly stakes 0 (the body says so), row 1's mean is less than $x$ for any stake above 0, and row 3's mean is less than 1. Add "with $p$ at least $1/2$" to the opening lines.
- T3. **Three of the five symbols never appear in the body.** $F_n$, $M$ and $\max_{k \le n} S_k/S_k^*$ are first met in the table. The body says "the frozen version", "$m$ climbs or more" and "at some time". Fix in the body: name $F_n$ where the frozen version is defined, and write the Dubins bound as $P(M \ge m) \le (a/b)^m$ under its sentence.

**Row 1, $S_{n+1}/S_{n+1}^*$**

- Equation: correct and complete, chances $p + q = 1$. Mean $x$: reproduced ($p \cdot x\frac{1+f}{2p} + q \cdot x\frac{1-f}{2q} = x$). Variance $x^2 (f - f^*)^2/(4pq)$: reproduced by algebra and on the 70% coin with $f = 0.5$ (0.011905 both ways). $1/(4 \times 0.24) = 1.0417$, so 1.042 is right.
- Agrees with the body, which has the same two values in numbers.
- The lab calls the same variable $V_k/V_k^*$. $V_k^*$ is defined nowhere on this page. One name, please.
- In `tbl-rv.png` the two fractions inside $P(\dots)$ are set small (`\tfrac`) and are the hardest thing to read in the table.

**Row 2, $\max_{k \le n} S_k/S_k^*$**

- This is a bound, not a distribution. That is honest, but the header says "Its values, and their chances".
- The notation $\max_{k \le n}$ is new to the reader and is explained only by the words next to it. It does not say whether $k$ starts at 0. It does (the lab shows a largest ratio of 1 for a gambler who is at 0.763).
- 25.3% and 43.0%: reproduced (25.26%, 43.05%).
- **Mean and variance cells are empty, with no dash and no reason.** Rows 3 and 4 give numbers "for that gambler"; this row could too. Computed for the 50% gambler after ten tosses: mean 1.84, variance 1.39, SD 1.18.

**Row 3, $F_n$**

- $P(F_{10} \ge 2) = 0.253$, $P(F_{10} < 2) = 0.747$: reproduced, sum 1.
- Mean 1: reproduced. Variance 0.77 after ten tosses: reproduced (0.7692, SD 0.877).
- Agrees with the body (25.3%, 2.403, 0.526).
- "it stops for good when it is $r$ or more": fine.

**Row 4, $M$**

- $P(M \ge m) \le (a/b)^m$: as in the body.
- The six chances: reproduced (0.5442, 0.2504, 0.1145, 0.0518, 0.0230, 0.0162). They add up to 1.000.
- Mean 0.82 and variance 1.40: reproduced (0.8172 and 1.3959, SD 1.18).
- T4. **A printed sum that does not work out** (sheet: "A printed sum must work out from its printed inputs"). The row's chances give $P(M \ge 2) = 0.115 + 0.052 + 0.023 + 0.016 = 0.206$. @tbl-climbs prints 20.5%. The exact value is 0.2054. One more digit in the row cures it.
- T5. The row defines $M$ without a number of tosses, and then gives numbers "in 2,000 tosses". They are not the numbers of the whole game: after 10,000 tosses the mean is 0.84 and $P(M \ge 5)$ is 2.0%, not 1.6% (computed). The words "in 2,000 tosses" are there, so this is not an error. But say in the row's first cell: "in the first $n$ tosses".
- T6. A formula in letters exists for the mean: at most $a/(b - a)$ (see 5b).

**Row 5, the final ratio**

- T7. **No symbol.** The equations say $P(\text{final ratio} = 1) = 1$. The sheet wants a symbol and words for every random variable. This is the variable of Breiman's theorem and of Part 5, so it will need one.
- Kelly, all-in-once ($1/p$ with chance $p$, 0 with chance $q$), variance $q/p = 0.667$: reproduced, also on the 70% coin (0.4286 both ways).
- T8. **The mean cell says only "at most 1"**, while the variance cell gives each case. The means are 1 (Kelly), 1 (all-in-once) and 0 (a steady stake other than $f^*$). Giving them shows the reader that "at most" is sometimes "exactly" and sometimes far below.
- T9. **"A steady stake other than $f^*$: $P(\text{final ratio} = 0) = 1$" is more than the body says.** The body shows it for one gambler (50%), with one number (−0.054). The table states it for every steady stake. It is true (checked on the 70% coin: $0.7 \ln(1.5/1.4) + 0.3 \ln(0.5/0.6) = -0.0064$), but the reason is not on the page: $\mu(f) < \mu^*$ for every $f$ other than $f^*$, from Part 1. "Steady stake" is also a new phrase. The body says "stakes 50% on every toss".

**`tbl-rv.png`**

- Column 1 and column 4 are too narrow. Row 1's description runs to four lines and row 3's to six. Row 5's variance cell runs to seven lines, with "gambler: $q/p$," broken away from its label.
- Rows 4 and 5 are about twice as tall as row 1.
- Row 2 has two blank cells (see above).

---

## Step 3. The lab box "Press play"

Numbers not recomputed, as instructed. (Three happened to fall out of my scripts and agree: 25.3%, 43.0%, and the bounds 80%, 33.3%, 12.5%.)

**Opening lines**

- L1. "This is the same lab with the random variables of @tbl-rv." Not quite. The lab's table has five rows: $V_k/V_k^*$, $S_n/S_n^*$, the largest ratio, $F_n$, $M$. The first is @tbl-rv's row 1 under another name. The second is not in @tbl-rv at all. @tbl-rv's last row, the final ratio, is not in the lab.
- L2. "the mean, the variance and the standard deviation that the formulas give": for two of the five rows these cells hold a dash (both screenshots). The lab's own small print says so. The opening lines should.
- L3. **$r$ is called "the level" here, and "level" already means something else.** In the body, the levels are $a$ and $b$, where the trader buys and sells. $r$ is a *lead* (`lead=2` in the program, "freeze a lead"). Step 4 then reads: "It counts your climbs from 0.5 to 1. Set the level back to 2." A reader who has just learnt "two levels" stops here. Call $r$ "the lead" in the lab, its slider, its tab and the steps.
- L4. The widget's title is "Play it: …", the box's heading is "Press play: …". Small.
- L5. The grey paragraph under the lab's table (both screenshots) is one block of thirteen lines. It says "A fortune is drawn on a log scale, without a band", and nothing in this lab is called a fortune. "Fortune" is Breiman's word, which this part translates as "money".

**Step 1**

- L6. At 20 steps a second, "After ten tosses there are 25 of them" passes in half a second. The step must say how to stop there: "Press *One step* ten times", or "drag *Tosses so far* to 10". Then "Now press *Play* and let it run to 500".
- "The chance goes on rising a little for ever": true, but the reader will see 43.0% from toss 500 on. Fine as it stands.

**Step 2**

- Follows from the post. "A frozen gambler holds 2 or a little more. If more than half of all the gamblers were frozen, the mean would be above 1." This is the best sentence of the box. Keep.
- It does not say that the tosses should still be at 500. Say so.

**Step 3**

- L7. **It says what to do, and neither what to look at nor why it matters.** Three pairs of numbers and no moral. The numbers are read from the two tiles, which the step does not name, and they race past while Play runs. Add the moral: "At every lead the count stays under the bound. That is Ville's inequality, for every $r$ at once."
- L8. UNSURE, conflict with a screenshot. The opening lines say Play runs a slider "from the left end of its range to the right", and this step says "The level runs from 1.25 to 8". In `play-sweep.png` the axis for $p$ starts at 0.50 and the dots start at 0.60, the value where the slider stood. If Play starts from where the slider stands, then a reader who starts at $r = 2$ never sees the level 1.25 and its 76 gamblers. Either the step must say "drag the level to the left end first", or the screenshot was taken by other means. I cannot tell which from the files.
- L9. No step uses the sliders for $p$ or $f$, although `play-sweep.png` shows that sweep. In it the axis has the ticks 0.819, 0.905, 1.105 and 1.221, and a label "35 below, 5 above" that nothing explains.

**Step 4**

- L10. **"so no strategy can bring this average above 1" is wrong as written.** "This average" is the average of a hundred gamblers. Luck can put it above 1. The bound is on the *mean*. (Sheet: "A statement about the mean over all games says nothing about single games: say which.") Write: "so the mean number of climbs is at most 1, whatever the strategy."
- L11. The step from "the chance of $m$ climbs or more is at most $(1/2)^m$" to "the mean is at most 1" is not shown. It needs: the mean of a count is the sum of the chances of 1 or more, 2 or more, 3 or more, and so on, and $1/2 + 1/4 + 1/8 + \dots = 1$. The reader has not met that rule. Either give it in one sentence or point to the note under the table (the run of heads, whose mean is 1).
- L12. **0.59 here, 0.82 in the table above, and no word on why.** The lab's gambler stakes 50% and plays 500 tosses. The table's rival stakes 30% and plays 2,000. The reader cannot make the lab show the table's row: with a stake of 30% and 500 tosses the mean is 0.54 (computed). Say which gambler this is, or give the table's row for the lab's gambler.
- L13. "Set the level back to 2" has no effect on $M$. Cut it.
- In the lab the reader is now the one who climbs ("your climbs"). In the body it was the rival who climbed, and the reader was told in Part 3 "you are the challenger". One clause: "Here you are the rival."

**A step to cut.** None, but steps 3 and 4 need the repairs above. If one has to go, cut step 3: without its moral it only shows numbers.

---

## Step 4. Errors and conflicts

No wrong number was found in the body. The errors are in sentences.

- E1. **Lab step 4, "so no strategy can bring this average above 1."** A sample average is not bounded by 1. See L10.
- E2. **@tbl-rv row 4 against @tbl-climbs.** 0.206 from the row's printed chances, 20.5% in the table. See T4.
- E3. **"There are endlessly many pairs of levels to choose from, and the ratio must not keep crossing *any* of them. That has a chance of 0 too."** Read literally it says that *not* crossing has a chance of 0. Write: "There are endlessly many pairs of levels. Could the ratio keep crossing at least one of them? That has a chance of 0 too."
- E4. **Lab against table: "the same lab with the random variables of @tbl-rv."** Two of the lab's rows are not rows of the table, one of the table's rows is not in the lab, and row 1 has two names. See L1.
- E5. **"level" for $r$** in the lab, against "levels" $a$ and $b$ in the body and in the letters table ("$r$: a number that the ratio may reach"). See L3.
- E6. **Third note under the table, "(On a coin that is against you it is less.)"** Not for a stake of 0, where it is the same. And on a fair coin it is the same for every stake. Write "it is that or less".
- E7. **Box opening, $f^* = p - q$ for "a coin"**: true only for $p \ge 1/2$. See T2.
- E8. **@tbl-rv row 5 generalises beyond the body** ("a steady stake other than $f^*$"). See T9.
- E9. **Letters table, "the all-in gambler"**: a gambler who is not in this part. See A29.
- E10. **Lab 1, step 3, "This rival's five climbs bring the trader only to 4.73."** UNSURE. A path with five climbs from 0.5 to 1 has at least five climbs from 0.8 to 1, and usually more. Five climbs of at least 1.25 each give at least 3.05, so 4.73 is possible for exactly five. I could not check it without the lab or its picture. If rival 9 makes more than five climbs from 0.8 to 1, "five" is wrong.
- E11. **"Lester Dubins found this bound in 1966."** UNSURE. Dubins gave the sharp bound for martingales that cannot go below 0 in 1962 ("Rises and upcrossings of nonnegative martingales"). The 1966 note is the one for supermartingales, which is what this part needs. If the reference is the 1966 note, the citation is right and "found" is a little late. I could not see the reference list.

**Headings against their sections.** Read alone: "No strategy can lift the mean: fold the tree" / "Freeze a lead: no strategy is likely to get far ahead, ever" / "Freezing as a program" / "Buy low, sell high: why the ratio stops swinging" / "The trader as a program" / "The same for any two levels" / "So the ratio settles: Breiman's theorem for a coin" / "Where does the ratio settle?" / "How close is the bound?". Each matches its section, except the last. "The bound" has no referent after two headings about settling, and under it stand the lab, the exercises, the closing paragraph, the table box, the second lab and the letters. It should be "How close is the bound on climbs?" and should stand before the theorem (see Verdict, 5).

**Figures against text.** `fig-trader.png`: three thick climbs, sells at about 2.2, 4.9 and 10.4, each at least double; "buys a fourth time" at about toss 388; the right end is near 4.9. All as the text says. The trader's line touches about 4.7 near toss 418, a little below the 4.9 of the text, which is the value at the right end. Fine. `cover.png` is the same game cut at toss 388, and its labels agree. Its axis says "money, as a multiple of Kelly's" (see Step 5).

**Worked examples against conclusions.** @tbl-freeze, @tbl-trader, the 0.8 and 1 example, exercise 4: each supports its rule. In @tbl-trader the climb is worth 2.980, which is "at least 2". No conflict.

**Comparing and advising sentences, tested.** "These bounds shrink more slowly": yes. "For one climb the bound is close. For five climbs it is about twice": 50.0 against 45.6, and 3.125/1.616 = 1.93. "Closer levels make climbs more common": 19.9% against 1.6%, mean 2.60 against 0.82. "it never passes $1/r$": yes. "The rival's climbs have smaller chances than that": yes for every $m$. "nobody can beat a fair coin": true of the mean only (A20).

---

## Step 5. The series' rules

- R1. **No SD in @tbl-rv.** Sheet: "with a symbol, what it is in words, its values, chances, mean and SD". The table has a variance column instead. The words "usual distance" and "give or take" do not occur on the page.
- R2. **A random variable without a symbol**: "$P(\text{final ratio} = 1) = 1$" (row 5).
- R3. **"martingale" outside a box.** Sheet: "the word martingale only in a box". Body: "because he uses a theorem about *martingales* from a book. The box explains the word." Possible repair: "because he calls on a theorem from a book. The box says which."
- R4. **"multiple"**, which the sheet gives to $Z_n = S_n/S_0$: "Count any gambler's money in multiples of Kelly's" (subtitle) and "money, as a multiple of Kelly's" (axis of `cover.png`). The fixed phrase is "ratio to Kelly".
- R5. **"log" where Part 1 has $\ln$**: "$0.6 \log 1.25 + 0.4 \log 0.625 = -0.054$". The sheet itself is mixed ($W_k = \ln V_k$, but $L_n = \log Z_n$). Whichever the series uses, this reader needs the base.
- R6. **"fortune"** in the lab's small print ("A fortune is drawn on a log scale"). The series says "money".
- R7. **The last link behind a closed box.** Sheet: "Keep a proof in one piece, and never put its last link in a closed box" and "Give its idea in two sentences and the whole of it in a box". The step from one pair of levels to all pairs is "That has a chance of 0 too. The box shows why." The idea is not given. Two sentences would do: "It is enough to look at levels that are fractions. All pairs of fractions fit in one list, and a list of chances that are all 0 adds up to 0."
- R8. **A new name for a fixed character**: "Meet a swinger" for the rival. And "steady stake" (table) for "stakes … on every toss" (body).
- R9. **Length.** 5,381 open words before the table box, inside the range. With the table box and the lab box, which are open, 6,639. The sheet's range is 4,200 to 5,600.

Kept: capital $F_n$ and $M$ for random variables, small $m$ for a value, small $x$ for a known number; no short bars; "on average" every time, never "in the mean"; no "typical"; "with probability 1" every time; no term of a later part ("gap", "shortfall", "floor" do not occur); the closer has nine words.

---

## Step 5b. The general case first

**Rows of @tbl-rv with a number only, where a formula in letters exists**

- Row 4, mean: "0.82 for that rival". Formula: $\mathbb{E}[M] \le a/(b - a)$, because the bounds $(a/b)^m$ add up to that. Checked: $a = 0.5$, $b = 1$ gives 1 (the "1" of lab step 4 and of the note on the run of heads); $a = 0.8$, $b = 1$ gives 4, and the exact mean for the 30% rival is 2.60.
- Row 5, mean: "at most 1". In letters, by case: Kelly 1; the all-in-once gambler $p \times 1/p = 1$; a steady stake other than $f^*$: 0.
- Row 2, mean and variance: empty. No formula exists. Numbers for the example do (1.84 and 1.39 after ten tosses).
- Row 3, variance: "0.77". No simple formula exists. Fine as a number.
- Not in the table but in the lab, with a formula: $S_n/S_n^*$ after $n$ tosses of a steady stake has the mean 1 and the variance $\bigl(1 + \tfrac{(f - f^*)^2}{4pq}\bigr)^n - 1$. Checked: $p = 0.6$, $f = 0.5$, $n = 5$ gives 0.565; $p = 0.8$, $f = 0.5$, $n = 5$ gives 0.0806. Both are the lab's numbers in the screenshots.

Rows 1 and 5 (variance) already lead with letters.

**Places in the body**

- B1. "Take any box in any tree, and call" and its formula. The fold is done with 0.6, 1.2, 0.4, 0.8. In letters: a head multiplies the ratio by $(1 + f)/(1 + f^*)$ and a tail by $(1 - f)/(1 - f^*)$. With $1 + f^* = 2p$ and $1 - f^* = 2q$, the mean is $p\,x\,\frac{1 + f}{2p} + q\,x\,\frac{1 - f}{2q} = x\bigl[\tfrac12(1 + f) + \tfrac12(1 - f)\bigr] = x$. Checked on the 70% coin with $f = 0.5$: 1.000. This also replaces "Part 3 showed …" in "What about other coins?".
- B2. "First, a reminder of how we compare." Kelly's factors 1.2 and 0.8 are $2p$ and $2q$ (sheet: "Kelly's factors are $2p$ and $2q$").
- B3. "**On the 60% coin, the mean of the ratio to Kelly is 1 …**" With B1 the bold line can say "On every coin with an edge".
- B4. "And a coin without an edge?" The rule is given with 0.45, 1.3, 0.7. In letters: $p\,(1 + f) + q\,(1 - f) = 1 + f\,(p - q)$, which is at most 1 when $p$ is at most $q$. Checked: $p = 0.3$, $f = 0.5$ gives 0.8 both ways; $p = 0.45$, $f = 0.3$ gives 0.97, the post's number.
- B5. "- For a gambler who stakes 50% on every toss it is at 0." The rule is for every steady stake $f$ other than $f^*$: one toss adds $p \ln\frac{1 + f}{2p} + q \ln\frac{1 - f}{2q} = \mu(f) - \mu^*$ to the log of the ratio on average, and that is below 0. Checked: 60% coin, $f = 0.5$: −0.054; 70% coin, $f = 0.5$: −0.0064.
- B6. "- For the all-in-once gambler of Part 3 … it is at $5/3$ or at 0." In letters: $1/p$ with chance $p$, or 0 with chance $q$ (the table has it).
- B7. The programs hard-code 0.6, 0.4, 1.2, 0.8 and `KELLY = 0.2`. One line `P = 0.6` with `KELLY = 2 * P - 1` would let the reader try another coin. This is the author's call, since programs are worked examples.

Already general: Ville's inequality ($1/r$), the bound on climbs ($(a/b)^m$), the rules of the trader.

---

## Step 6. Verdict

**The five places that most need work, worst first**

1. **The lab box "Press play", steps 3 and 4.** Rename $r$ to "the lead" everywhere in the lab. Step 1: say "Press *One step* ten times" before the 25. Step 3: name the two tiles, say whether the slider must be dragged to the left first, and end with "At every lead the count stays under the bound. That is Ville's inequality." Step 4: cut "Set the level back to 2". Say "Here you are the rival, with a stake of 50%, so the 0.82 of the table does not apply." Replace the last sentence by "The mean number of climbs is at most $1/2 + 1/4 + 1/8 + \dots = 1$, whatever the strategy." In the opening lines, say which two rows have no formulas, and that two rows of the lab are not in the table.
2. **@tbl-rv.** Give it an SD column, or replace the variance column by it. Give the final ratio a symbol. Fill row 2's cells (1.84 and 1.39, or a dash with "no formula"). Row 5's mean by case (1, 1, 0). Row 4's mean with its bound $a/(b - a)$, and one more digit in its chances. Add "with $p$ at least $1/2$" to the opening lines. Widen columns 1 and 4. And introduce $F_n$ and $M$ in the body, where the frozen version and the climbs are defined, so that the table repeats and does not introduce.
3. **"There are endlessly many pairs of levels …"** Rewrite as in E3 and R7, so that the sentence says the right thing and the idea of the last step stands in the open.
4. **The first section, from "Take any box in any tree" to "So whatever the coin".** Do the fold once in letters (B1). Then the 60% coin is one line of numbers under it, "What about other coins?" can go, and the paragraph on coins without an edge shrinks to the formula of B4 with the 45% coin under it. This removes two appeals to Part 3 and two crowded paragraphs (A4, A7, A8).
5. **The order after the theorem.** Move "How close is the bound?" with @tbl-climbs and the first lab to stand right after "The same for any two levels", where the bound is fresh, and call it "How close is the bound on climbs?". Then the part runs: mean, freeze, trade, how close, theorem, where it settles, exercises, one pointer to Part 5. Cut the first of the two pointers to Part 5. In "Where does the ratio settle?", write $\ln$ and name Part 1's rule.

Smaller, in one go: split A13, A14 and A15; cut the note on variances that add (A26) to two sentences; "the all-in gambler" in the letters table; "swinger"; the full stop in the subtitle.

**Ratings for this reader**

- Clarity of the ideas: 7. The three ideas (fold, freeze, trade) are each built from a tiny case, and the proofs hold. The table box and the second lab bring symbols and claims that the body did not prepare.
- Ease of reading: 6. About eight crowded paragraphs, one sentence that says the opposite of what it means, and a long tail after the closing paragraph.
- Wish to read the next part: 7. The question of Part 5 is clear and is asked twice. The reader who gets through the back matter arrives a little tired.
