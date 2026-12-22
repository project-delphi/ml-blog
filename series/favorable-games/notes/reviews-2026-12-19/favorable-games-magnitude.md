# Review: Favorable Games, Part 5: When Shortfalls Add Up

Read: `page.md` whole, `sheet.md`, `cover.png`, `fig-shortfall.png`, `tbl-rv.png`, `play-5.png`,
`play-sweep.png`. Numbers recomputed with `work/r2_check.py` (same folder as the page).
Not checked: the first lab ("Both gamblers in the lab"). The page says "The files lab*.png show it",
and there is no such file in the folder.

**Arithmetic in one line.** Every number that I recomputed came out as printed, apart from the
rounding cases listed in Step 4 (items E2, E3, E4). The faults of this page are in definitions,
in the order of the argument and in the table's layout, not in the sums.

---

## Step 1. The reader's audit

Entries are in page order. Severity 1 = bump, 2 = rereads, 3 = stops understanding.
No entry reaches 3, because the learner half can be read without the proof half. Two come close
(A14 and A22).

| # | First words | Label | What is missing | Sev |
|---|---|---|---|---|
| A1 | "So it doesn't help that the mistakes are" | CROWDED | Five ideas in one paragraph: the shortfall, a sum that stays below a limit, a sum that passes every limit, the theorem, Breiman. Split after "We will call it the *shortfall* of that toss." | 1 |
| A2 | "And how much is that? It depends on" | WORD | "Typical gap" is defined by lining up *Kelly gamblers* by *their money*. It is not said that they play only the missed tosses. And this definition gives another number than the one printed later for the learner (see E1). | 2 |
| A3 | "How large is it? Part 1 told us" | STEP | The growth rate is printed as 0.0201, and then $e^{2.014}$ appears. $100 \times 0.0201$ is 2.01, and $e^{2.01} = 7.46$, not 7.49. Print 0.02014 here. | 1 |
| A4 | "That is more than 0, so the tails" | STEP | "the gap grows by about half a percent per toss" is true of the typical game only. On average one toss multiplies the gap by 1.011 (the table of random variables says so). Say "in the typical game". | 2 |
| A5 | "We could have got the 0.0054 in another" | SYMBOL | $\mu(f)$ is written with 0.6 and 0.4 only. The letters $p$ and $q$ come 50 lines later, in a closed box. | 1 |
| A6 | "Second, the shortfall shrinks fast when the stake" | CROWDED | Quarter and hundredth, the parabola, "falls with the square", and the rule with 1.92: four ideas. Also the rule needs the distance as a fraction (0.1), and the table just above gives it as "10 points". A reader who puts in 10 gets 52. | 2 |
| A7 | "Close to its top, a smooth curve looks" (box) | STEP | "A smooth curve looks like the parabola top $- \frac12 c\,d^2$" is asserted. The reader with rusty calculus has no reason for the $\frac12$. One sentence: "Take the second derivative of $\frac12 c\,d^2$ and you get $c$." | 1 |
| A8 | "That was one toss. What do many tosses" | WHY | "Say that you plan all your stakes before the game." The reader is not told why that matters (the stakes are then fixed numbers, not random). | 1 |
| A9 | "How can one endless sum stop, and the" | STEP | The rule "square of the distance divided by 1.92" was given for stakes *near* 20%. It is used here at 60%, where it gives 0.083 against the true 0.105. Say "for the later tosses, where the stake is close to 20%". | 1 |
| A10 | "This is Theorem 3 of Breiman's paper. It" | CROWDED | Four new things: single games against the mean, stakes that look back, a sum for each game, and "it doesn't tell you how large the gap is". Make it a list of three lines. | 2 |
| A11 | "(The theorem has one condition: the strategy must" | LOST | A whole paragraph in brackets with five ideas. "That counts even when the toss is a head" has no clear subject. The reader cannot tell whether the all-in-once gambler breaks the theorem or shows why the condition is there. | 2 |
| A12 | "Look at the slow gambler again. Say that" | STEP | "after these six heads they are three times as rich as Kelly" cannot be checked without six stakes that are not printed (60%, 48%, 43%, 40%, 38%, 36%; I get 2.99). Then the very next paragraph drops this gambler. | 1 |
| A13 | "No. One trick is enough to see it." | WHY | Third character in three paragraphs: the slow gambler, then "a gambler who always stakes 30%", then "you". The question was about the slow gambler. The reader does not see yet why the answer for 30% answers it. | 2 |
| A14 | "This little bit more comes in on every" | STEP | The line about three fortunes is given for a whole game at once. The one-toss line is never written: $1.5625 = 1.56 \times 1.0016$. And "interest" is left open: is it the 0.16% or the factor 1.0016? Two paragraphs later "the interest passes every number" means the product of all of them. | 2 |
| A15 | "Now divide both sides by Kelly's money, and" | STEP | "and then do it once more" hides two steps: the left side becomes (helper ÷ Kelly)², and "your money × Kelly's money" becomes "your money ÷ Kelly's money". Also the part defined *the gap* so as not to use the ratio, and here the ratio is back (sheet: "Don't turn a quantity upside down in the middle of a part"). | 2 |
| A16 | "**Stakes that close in on 20%.** And the" | STEP | "one who always stakes halfway": for the slow gambler the helper's stake changes on every toss, so "always" misleads. "That is why the two go together" is concluded from one comparison (22% against 30%), and the real reason is sent to a closed box. | 2 |
| A17 | "**And a finite sum?** Why does it do" | LOST | A proof by contradiction that is not announced as one. A new gambler without a name ("your shortfalls never add up to more than 5"), then "one game out of ten", then "100". Step 3 jumps from "pulls with only 2.3" and "one game in ten" to "less than 1 in all". That does not follow from what is in the open. | 2 (near 3) |
| A18 | "**How much is it?** For stakes close to" (box) | WORD | "sure interest" is a new term in a caption-like sentence. "all stakes from −100% to 100%": a stake below 0 has not been defined yet. It comes 60 lines later. | 2 |
| A19 | "$E(W_k \mid R_{k-1})$ is the mean of" (box) | SYMBOL | "For the learner it is our $\mu(2G_{k-1} - 1)$." The learner, $G$ and "random variable" for a growth rate all come later in the post. | 2 |
| A20 | "One rule has to change first. So far" | STEP | "(… Measured against Kelly, a bet on tails is fair at best, like every other bet.)" is too short to check. And "the Kelly gambler may do so too" puzzles: on the 60% coin Kelly never bets on tails. Say "if the coin is the 40% one, Kelly bets on tails". | 1 |
| A21 | "Breiman's theorem then tells us something about your" | STEP | Two jumps. (a) The theorem was stated as two "if"s, and here it is used backwards. (b) "And for that your stake has to close in on Kelly's 20%": why? (The terms of a finite sum must shrink to 0, and a shortfall near 0 means a stake near 20%.) | 2 |
| A22 | "This goes very fast. On this coin, heads" | STEP | "heads are typically ten ahead after 50 tosses": say "(30 heads against 20 tails)". | 1 |
| A23 | "\| Toss \| It was a \| Your stake \| Its shortfall" (@tbl-learner-game) | STEP | The table shows the stake, and not the guess that the two paragraphs before it defined. To follow "33% on tails" the reader has to work out $g$ for every row. Add a column "Your guess": 1/2, 1/3, 2/4, 3/5, 3/6, 4/7, 5/8, 6/9. | 2 |
| A24 | "**A growth rate that is random.** So before" | LOST | Three paragraphs of notation between the worked game and the table that answers the question. "So before the game, your guess is a random variable" has a "So" that follows from nothing the reader can point at. | 2 (near 3) |
| A25 | "How does it hang together with the log" | WHY | The reader did not ask this. $W_k$ appears here for the first time in the open text of this part. The answer is conditional expectation in words, which this reader has not met. The example that would carry it is already on the page (toss 2: $\log\frac23$ with chance 0.6, $\log\frac43$ with chance 0.4, mean −0.128), and the paragraph does not point at it. | 2 |
| A26 | "What is its distribution? After $n$ tosses there" | CROWDED | Eight facts: $n+1$ values, binomial chances, the cap $\mu^*$, two means, two standard deviations, "moves up and gets narrow", the mean shortfall, "ten times the tosses, a tenth of the shortfall". Only the last is needed here. | 2 |
| A27 | "For longer games we look at all the" | WORD | "all the games that are possible" is vague. The two columns of @tbl-learner are two different summaries (a mean of logs, and a middle gap), and the reader has just learned that the gap is $e$ to the sum (220 = $e^{5.4}$). Here $e^{1.61} = 5.0$ and the table says 6.7. The reason is in the last closed box. | 2 |
| A28 | "3. **What does that cost?** The shortfall goes" | STEP | "the mean of the squared distances. That is the square of the standard deviation" is the variance, never named. The distance meant is from 20%, and the standard deviation measures from the stake's own mean (19.6% after 100 tosses). Say that the two are nearly the same after many tosses. | 1 |
| A29 | "How fast does it do that? @tbl-blocks has" | LOST | "it" is the sum $1 + \frac12 + \frac13 + \dots$, two paragraphs and a footnote back. "give or take a fixed number" uses the phrase that the series reserves for the standard deviation. | 1 |
| A30 | "**In a long game** the chances of the" (box) | WORD | "the bell curve", with "three facts … which you can look up". The sheet has *the bell* as a word of Part 7. | 2 |
| A31 | "Some of the thin lines in the upper" | STEP | "(The splitter catches up only when there are too few.)" has no reason. One clause would do: "because then the tails gambler earns". | 1 |
| A32 | "As in Part 1, a distribution lists the" (box) | CROWDED | Ten sentences in one paragraph: four reminders, the coin, the example, $h$ and $t$, the binomial, the second column, $P(X = x)$, how to read row 1. Make it a short list. | 2 |
| A33 | "**Turning a random variable upside down does not**" | LOST | "by 1.011 on average, not by $1/1$". The reader sees $1/1 = 1$ and has to work out the point. Write "not by 1". | 1 |
| A34 | "[Part 1](../favorable-games-wealthy-friend/#play-lab) has a lab that plays" | LOST | Five sentences of interface in one paragraph. And "you are gambler number 1" stakes a steady 30%, but rows $G_n$, $2G_n - 1$, $\mu(2G_n - 1)$ belong to a learner who watches your tosses. Only the lab's small print says so. | 2 |

---

## Step 2. The table of random variables

Recomputed on the 60% coin with a stake of 30%, and each formula once more on the 70% coin with a
stake of 20%.

| Row | Symbol in words? In the body under this name? | Equation | Mean / Var / SD (mine) | Agrees with the body? |
|---|---|---|---|---|
| 1. $V_k^*/V_k$ | Words: yes. Body: **no**. The body never writes $V_k$ or $V_k^*$. They are only in the closed table of letters. | Correct. $p + q = 1$. | 1.01099 / 0.011593 / 0.10767. Printed 1.011 / 0.0116 / 0.108. **OK.** Formula $2p^2/(1+f) + 2q^2/(1-f)$ holds on the second coin too (1.04167). | Body says "the gap grows by about half a percent per toss". The row's mean is 1.1% per toss. Both are right, and the body sentence lacks "in the typical game" (A4). |
| 2. $\log(V_k^*/V_k)$ | Words: yes. Body: in words only ("a head adds … to the log of the gap"). | Correct. | 0.005387 / 0.010947 / 0.10463. Printed 0.0054 / 0.0109 / 0.105. **OK**, but $0.105^2 = 0.0110$, not 0.0109 (E4). | Yes. |
| 3. $\log(S_n^*/S_n) = L_n^* - L_n$ | Words: yes. Body: **no**. $L_n^*$ is not in the body, and not in this part's table of letters. | Correct, complete (binomial chances). | After 100: 0.5387 / 1.0947 / 1.0463. Printed 0.54 / 1.09 / 1.05. **OK**, but $1.05^2 = 1.10$, not 1.09 (E4). | Yes (5.4 after 1,000 tosses). |
| 4. $S_n^*/S_n$ for the splitter | Words: yes. Body: the formula $2/(1 + (q/p)^{h-t})$ is **nowhere in the body**. | Correct: with $h - t = 4$ it gives 1.6701, the last row of @tbl-splitter. "with the same chance" points at the row above without saying so. It is not said that this splitter's two candidates are $p$ and $q$. | **Three empty cells.** No mean, variance or standard deviation, and no word about why. Mine, on the 60% coin: after 8 tosses mean 1.26, SD 0.44. After 100 tosses mean 1.93, SD 0.25. Mean of its log after 100 tosses: 0.64, on the way to $\log 2 = 0.69$. | Yes ("always below 2"). |
| 5. $G_n$ | Words: yes, but "after $n$ tosses that are still to come" is hard to parse. Body: yes. | Correct, complete. | After 100: 0.59804 / 0.002307 / 0.04803. Printed 0.598 / 0.0023 / 0.048. **OK.** | Yes (61/102). |
| 6. $2G_n - 1$ | Words: yes. It is not said that a value below 0 is a bet on tails. Body: yes. | Correct. | After 100: 0.19608 / 0.009227 / 0.09606. Printed 19.6% / 0.0092 / 9.6%. **OK.** After 10,000: 20.0% and 0.98%, as the bullet says. | Yes ("between 17% and 23%" after 1,000: I get 16.9% to 23.1%). |
| 7. $\mu(2G_n - 1)$ | Words: yes. Body: yes. | Correct. | After 100: 0.015256 / 0.0000485 / 0.006964. Printed 0.0153 / 0.000049 / 0.0070. **OK.** After 1,000: 0.01964 and 0.00071, as the body says. | Yes. **Numbers only, no formula in letters** (see Step 5b). |

**Missing row.** The learner's gap is the main random variable of the second half (@tbl-learner, the
cover, the lab, the summary table). The closed box gives its whole distribution:
$P\bigl(S_n^*/S_n = (n+1)\binom{n}{h}p^h q^{n-h}\bigr) = \binom{n}{h}p^h q^{n-h}$. It has no row. The
splitter's gap has a row with three empty cells. For the learner's gap on the 60% coin after 1,000
tosses I get: mean of the log 2.750 (the table's sum of shortfalls), middle value 20.85, mean 18.2.

**Two ways to write one thing.** The table writes $\binom{n}{h}$. The box "An exact formula" writes
$\frac{n!}{h!\,t!}$. Use one.

**tbl-rv.png.**

- The first column is far too narrow. Row 1 runs to 11 lines, row 3 to 12 and row 5 to 12, with one
  or two words on a line ("that are still / to come. / Once the / tosses are / known it is / a number,").
- The Variance column breaks "$pq$ times the squared distance between its two values" over seven lines.
  The Standard deviation column does the same over five.
- The mean of row 1 breaks in the middle: $\frac{2p^2}{1+f}$ on one line and $+ \frac{2q^2}{1-f}$ on the next.
- Row 6, Variance: "0.0092 after 100 tosses, with the stake written as a fraction" runs to six lines.
- Row 4 has three empty cells with no dash and no note.
- Fix: give the first column and the two right columns wider dashes (the sheet's own lesson), and
  replace the sentences in the Variance and SD cells by the formulas of Step 5b, which are shorter.

---

## Step 3. The lab box "Press play"

- **Title.** The box is called "Press play: the gap to Kelly, and the learner's guess". The lab in
  both screenshots is headed "Play it: the gap to Kelly, and the learner's guess".
- **Opening lines.** "This is the same lab with the random variables of @tbl-rv." The table has seven
  rows, and the lab has six. The splitter's gap is not in the lab. The opening does not say that the
  last three rows belong to a learner who sees your tosses (A34). "Under *Play moves* you choose …" is
  one sentence with a list inside it. Make it two.
- **Step 1.** Clear. It says what to do, what to look at and what it means ("Luck is still the larger
  of the two"). It agrees with the table (0.54 and 1.05).
- **Step 2.** Says what to do and what to see. It does not say what "growth and luck are level" means
  or why 377 matters. The meaning is in the first bullet above the lab ("about 380"). Add: "From there
  on the mean is larger than the standard deviation, and fewer and fewer gamblers are ahead."
- **Step 3.** No moral at all. It quotes two variances and two values of "your own guess", and stops.
  The lesson of the post is in the standard deviation: 0.048 after 100 tosses, 0.022 after 500. Five
  times the tosses, and the spread is not a fifth but $1/\sqrt5 = 0.45$ of what it was. The step uses
  the variance, where that lesson is hidden (0.0023 to 0.00048 is a fifth, which looks fast).
  Also "Your own guess is 0.578 after 100 tosses" cannot be read while the lab stands at toss 500. The
  table shows "its value now" only, and the picture does not give three digits. The reader has to drag
  back to 100, and the step does not say so. (Sheet: "A lab task may only name what the picture shows.")
  And "your own guess": you are the gambler with the steady stake.
- **Step 4.** Clear on what to do. "The amber curve is a valley … only that stake has no shortfall"
  agrees with the post. `play-sweep.png` shows the sweep over the chance $p$, not over the stake, so
  the step cannot be checked against a screenshot. The same shape (a valley that touches 0, at
  $p = 0.65$ where Kelly stakes 30%) is there. The step compares 10% (10 points below Kelly) with 50%
  (30 points above) and gives no reason for this pair. A reader may take 2.55 against 27 as "too much
  costs ten times more than too little". At the same distance it is 2.55 against 2.69 (30%). Either
  quote 10% and 30%, or add "three times as far away costs about ten times as much: the square again".
  The step also does not say how to read a number at one stake (drag the stake slider and read the
  "mean" column). "log gap" is "the log of the gap" everywhere else.
- **Cut?** None. Step 3 should be rewritten, not cut.

---

## Step 4. Errors and conflicts

**E1. "Typical gap" has two meanings, and they give different numbers for the learner.**
"And how much is that? It depends on" defines it as the gap in the game of the Kelly gambler in the
middle *by money*. "For a gambler who always stakes 30%" repeats it: "the game in the middle, the one
with 600 heads and 400 tails". By that definition the learner's typical gap after 1,000 tosses is the
gap at 600 heads, $1001 \times 0.02574 = 25.8$. @tbl-learner prints 20.9, which is the middle of the
*gaps* (line the games up by their gap). My values, middle of the gaps against gap in the middle game:
10 tosses 2.21 / 2.76, 100 tosses 6.74 / 8.20, 1,000 tosses 20.85 / 25.77, 100,000 tosses 205.5 / 257.5.
The closed box prints both for 10 tosses without saying that they differ: "after six heads the gap is
$11 \times 0.2508 = 2.76$", and the table has 2.2. Fix: define the typical gap once as "line the games
up by their gap, and take the one in the middle". For the gambler who sits out and for the 30% gambler
this is the same game as before. Then say under @tbl-learner that for the learner it is not the game
with the middle number of heads.

**E2. @tbl-splitter, rows 6, 7 and 8: the printed parts do not add up to the printed total.**
$0.66 + 0.29 = 0.95$, printed $0.96. $0.80 + 0.24 = 1.04$, printed $1.03. $0.96 + 0.19 = 1.15$,
printed $1.14. The caption says "rounded to cents", but the column is headed "You: both together",
and the reader will add. (Sheet: "A printed sum must work out from its printed inputs. Use fractions
or one more digit.") Exact: 0.6636 + 0.2949 = 0.9585, 0.7963 + 0.2359 = 1.0322, 0.9555 + 0.1887 = 1.1443.
Fix: three decimals in this table. The text below it already uses them ($0.956, $0.189, $1.144).

**E3. "How large is it? Part 1 told us": $e^{2.014}$ after a growth rate printed as 0.0201.**
$100 \times 0.0201 = 2.01$. Print the rate as 0.02014 in this paragraph (as @tbl-shortfall does later).

**E4. Table of random variables: two variances are not the squares of the printed standard deviations.**
Row 2: $0.105^2 = 0.0110$, printed 0.0109. Row 3: $1.05^2 = 1.10$, printed 1.09. The exact values are
0.10463 and 1.0463, so both cells are correctly rounded, and the reader who checks gets another
number. Print 0.1046 and 1.046. (UNSURE whether you count this as an error. It is the sheet's rule about printed sums.)

**E5. The heading "Why good luck can't save you" covers half of its section.**
The first half shows that good luck cannot stop a gap that has to grow. From "**And a finite sum?**"
on, the section shows the opposite: bad luck cannot make a gap grow when the sum is finite. Its last
bold line is "So a finite sum can't do endless damage", which has nothing to do with good luck. Give
the second half its own heading, for example "Why a finite sum does only finite damage".

**E6. "At a stake of 30% the gap grows by about half a percent per toss" against the table's 1.011.**
See A4. The body sentence is about the typical game, the table's mean about the average over all
games. The bullet "Turning a random variable upside down" half explains it, at the very end of the page. (Sheet:
"A statement about the mean over all games says nothing about single games: say which.")

**E7. "nobody is" (first bullet under the table).** "After 10,000 tosses it is 54, give or take 10, and
nobody is." The chance to be ahead is about 1 in 9 million, not 0. Write "practically nobody".

**E8. Step 3 of the lab and the table point the other way from the post's lesson.** See Step 3 above:
the variance falls to a fifth, the post teaches that the guess improves only like $1/\sqrt{n}$.

**E9. The helper and the interest are in the open text. The sheet puts them in the proof box.**
("*interest* and *helper* (proof box)".) One of the two is out of date. The pattern on the sheet says
"proofs and side material in closed boxes".

**E10. "On every coin, a factor of ten adds about $\frac12 \log 10 = 1.15$" (lab 1, step 3).**
True for every coin with $0 < p < 1$. On a coin that always lands heads the learner's gap is exactly
$n + 1$, so a factor of ten adds $\log 10 = 2.3$. If the slider cannot reach 0% or 100%, the sentence
is safe. UNSURE, because I could not see the lab.

**Checked and found right** (so that nobody checks them twice): all of @tbl-sitting, @tbl-shortfall,
@tbl-sums (slow 0.1046, 0.2800, 0.4728, 0.6657, 0.8579, 1.0499; fast 0.1046, 0.1531, 0.1602, 0.1609,
0.1610, limit 0.1610), @tbl-blocks, @tbl-interest, @tbl-leak, @tbl-learner-game, @tbl-learner
(sums 0.544, 1.607, 2.750, 3.900, 5.051; middle gaps 2.21, 6.74, 20.85, 64.83, 205.49), @tbl-all; the
figure against its caption and its sentence (five bars, the curve from 0% to 42%, the dashed line at
0.0201); "three times as rich" after six heads (2.99); the interest at 22% (0.0068% and 0.016%); the
two rules with 0.06 (the smallest ratio is 0.0607, at a stake of 96.9%; "about a third" near 20% is
0.3333); the footnote (0.0201, 0.0652, 0.0730, 0.0704); the chances that the gap is below 10 (16.5%,
4.0%, 1.1%, 0.3%); $0.65\sqrt{n}$; the 101-candidate splitter (21.1 after 1,000 tosses, 91.0 after
20,000, against 20.9 and 91.6 for the learner); the program's three outputs by hand; all six answers
of "Try it yourself"; 377 tosses until growth and luck are level (377.2).

---

## Step 5. The series' rules

1. **"give or take" for something that is not a standard deviation.** "So after $n$ terms the sum is
   about $\log n$, give or take a fixed number." and "So they add up to about $\frac12 \log n$, give or
   take a fixed number." The sheet reads *give or take* as the standard deviation, and the bullets
   under the table use it that way ("0.54, give or take 1.05"). Answer 6 has the right words: "plus a
   fixed number". (The number is about $-0.70$ on the 60% coin.)
2. **A stake below 0 before the rule changes.** "If you work it out for all stakes from −100% to 100%"
   stands in the box of the heads-only half. The sheet: "From 'What it costs to learn the coin' on,
   everybody may bet on tails … Before that: heads only."
3. **A word of a later part.** "the chances of the different numbers of heads form the bell curve".
   *The bell* is fixed in Part 7.
4. **A forward reference inside the part.** "For the learner it is our $\mu(2G_{k-1} - 1)$", in the box
   about Breiman's words, before the learner and $G$ exist.
5. **"Can't" and "no" for chance 0.** "There can be no such unlucky games." "But it can't make it
   larger and larger for ever, because nobody gets further and further ahead of Kelly." "So there is
   no room for lucky games." The sheet: write "with probability 1 it does not". (The box does say
   "So the chance is 0" once.)
6. **A quantity turned upside down in the middle of the part.** The part sets up the gap, and "Now
   divide both sides by Kelly's money" goes back to ratios for a page, down to "And a ratio that sinks
   to 0 is a gap that grows without limit."
7. **One example through a part.** "Why good luck can't save you" uses the slow gambler, the 30%
   gambler, a 22% gambler, the slow gambler again, and a gambler whose shortfalls stay below 5.
8. **Random variables without a row or without a letter.** The learner's gap (no row). The number of
   heads is random, and it is written small: "In the table, $h$ is the number of heads in $n$ tosses …
   The number of heads has the binomial distribution." By the rule a random variable has a capital
   (Part 1 has $H_k$ for a head), and $h$ is a value that it takes. The rows use $h$ correctly as a
   value ("when $h$ of the $n$ tosses are heads"). Only the opening sentence mixes the two.
9. **One letter, two meanings.** $d$ is "the distance from the top" (a distance between stakes) in
   "Where the 1.92 comes from", and half of that (a distance between factors) in "The proof, first
   half". The table of letters lists only the second.
10. **Printed sums** (E2, E3, E4).
11. **A lab task that names what the picture does not show** (lab step 3, the guess "after 100 tosses").
12. Not broken: no "in the mean", no short bar, "on average" and "the mean" used as fixed, "typical"
    only for a middle game, the closer has eleven words.

---

## Step 5b. The general case first

### Rows of the table

| Row | Cell | Now | Formula in letters (checked on the 60% coin at 30% and on the 70% coin at 20%) |
|---|---|---|---|
| 1 | Variance | words + 0.0116 | $\dfrac{4pq\,(f - f^*)^2}{(1 - f^2)^2}$. Gives 0.011593 and 0.036458. |
| 1 | SD | words + 0.108 | $\dfrac{2\sqrt{pq}\,\lvert f - f^*\rvert}{1 - f^2}$. Gives 0.10767 and 0.19094. (The distance between the two values is $\frac{2(f^* - f)}{1 - f^2}$.) |
| 2 | Variance | words + 0.0109 | $pq\,\Bigl[\log\dfrac{p\,(1 - f)}{q\,(1 + f)}\Bigr]^2$. Gives 0.010947 and 0.040995. |
| 2 | SD | words + 0.105 | $\sqrt{pq}\,\Bigl\lvert\log\dfrac{p\,(1 - f)}{q\,(1 + f)}\Bigr\rvert$. Gives 0.10463 and 0.20247. |
| 3 | Variance, SD | "n times the variance of the row above" | $n$ and $\sqrt{n}$ times the two formulas of row 2. |
| 4 | Mean, Var, SD | empty | No short formula. Say so in the cell, and give the 60% coin: 1.93, give or take 0.25, after 100 tosses. |
| 7 | Mean | 0.0153 only | Exactly $\sum_h \binom{n}{h} p^h q^{n-h}\,\mu\bigl(\tfrac{2(h+1)}{n+2} - 1\bigr)$. After many tosses about $\mu^* - \dfrac{1}{2n}$: 0.0151 against 0.0153 at $n = 100$, 0.01964 against 0.01964 at $n = 1{,}000$. On the 70% coin 0.07728 against 0.07741, and 0.08178 against 0.08178. |
| 7 | Variance | 0.000049 only | About $\dfrac{1}{2n^2}$: 0.000050 at $n = 100$. |
| 7 | SD | 0.0070 only | About $\dfrac{1}{n\sqrt2}$: 0.00707 against 0.00696 at $n = 100$, 0.00071 against 0.00071 at $n = 1{,}000$. The 70% coin gives the same two numbers. The coin drops out, as in the body's $1/(2n)$. |

### Places in the body

1. **"3. **What does that cost?**" and the two steps before it.** This is the case that matters most.
   The result $1/(2n)$ holds for every coin, the bold takeaway and the lab say "on every coin", and the
   derivation is in the numbers of one coin, so the reader cannot see the coin cancel. In letters:
   the number of heads is usually $\sqrt{npq}$ away from the middle. So the share of heads is off by
   about $\sqrt{pq/n}$, and the stake by $2\sqrt{pq/n}$. Its square is $4pq/n$. Divide by $8pq$:
   $\dfrac{4pq/n}{8pq} = \dfrac{1}{2n}$. Then: on the 60% coin these are $0.49/\sqrt{n}$, $0.98/\sqrt{n}$,
   $0.96/n$ and 1.92. (Checked on the 70% coin: mean shortfall 0.00050 after 1,000 tosses.)
2. **"For a stake $f$ on this coin it is"**: $\mu(f) = 0.6 \log(1 + f) + 0.4 \log(1 - f)$. General:
   $\mu(f) = p \log(1 + f) + q \log(1 - f)$, which the page has only in the closed box.
3. **"shortfall ≈ (distance from Kelly's stake)² / 1.92"**. General: $\dfrac{(f - f^*)^2}{8pq}$, then
   "on the 60% coin $8pq = 1.92$". (70% coin, stake 30%: rule 0.00595, exact 0.00563.)
4. **"So after 10 missed tosses the typical gap is 1.22."** General: after $m$ missed tosses the typical
   gap is $e^{m\mu^*}$.
5. **"Every further head makes the heads gambler 1.5 times as rich"**: the factor is $p/q$. The
   splitter's stake after $h$ heads and $t$ tails is $(p - q)\,\dfrac{1 - (q/p)^{h-t}}{1 + (q/p)^{h-t}}$.
   It gives 13.4% at $h - t = 4$, 19.3% at 10 and 19.99% at 20, the three numbers of the text. (70%
   coin, two heads: 27.6% by the formula and by hand.) The gap $2/(1 + (q/p)^{h-t})$ is only in the table.
6. **"The Kelly gambler gives a head the chance 0.6 and a tail the chance 0.4 every time, so
   $S_n^* = 2^n \times 0.6^h \times 0.4^t$"** and the gap after it. General: $S_n^* = 2^n p^h q^t$ and
   $\dfrac{S_n^*}{S_n} = (n + 1)\,\dfrac{n!}{h!\,t!}\,p^h q^t$.
7. **"The typical gap is about $0.8 \times 0.81\sqrt{n} = 0.65\sqrt{n}$."** General:
   $0.8 \times 0.399\,\sqrt{n/(pq)} = 0.32\sqrt{n/(pq)}$. (70% coin, 10,000 tosses: 69.7 by the
   formula, 69.4 exactly.)
8. **"After $n$ tosses it is $\sqrt{n \times 0.6 \times 0.4} = 0.49\sqrt{n}$"**: $\sqrt{npq}$ first.
9. **"Close to 20% the sure interest is about a third of the shortfall"** (box). The third belongs to
   this coin: it is $q/(2p)$ for a coin with $p > q$ (70% coin: 0.21). The box says that 0.06 changes
   with the coin, and not that the third does.
10. Worked examples that *find* a rule and may stay in numbers: @tbl-sitting, the 30% gambler's two
    logs, @tbl-interest, @tbl-splitter, @tbl-learner-game.

---

## Step 6. Verdict

### The five places that most need work

1. **"### Why good luck can't save you" (the whole section, about 900 words in the open).**
   It is the proof of the theorem, with five gamblers, two directions and a wrong heading for its
   second half (A12 to A17, E5). Fix by cutting and splitting.
   - Keep in the open: the question (one paragraph, about the 30% gambler from the start, without the
     slow gambler's six heads), the helper, @tbl-interest, and the long run down to "**Good luck can
     keep the gap small for a while. But it can't stop the interest.**"
   - Before the line about three fortunes, write the line for one toss: "After a head,
     $1.25 \times 1.25 = 1.30 \times 1.20 \times 1.0016$." Then: "Every toss gives such a line.
     Multiply them all."
   - Say what the word names: "We call this factor the **interest** of the toss."
   - Show the step to ratios in one displayed line (helper ÷ Kelly, squared, on the left, and your
     money ÷ Kelly's on the right), and say at once: "Your ratio to Kelly is 1 divided by the gap."
   - Move "**Stakes that close in on 20%.**" into the first box.
   - Give "**And a finite sum?**" its own heading, and open it with the plan: "Suppose it did go wrong
     in one game out of ten. We show that the numbers then do not fit." Bring the two sentences that
     carry the step out of the box: "The log of a number is less than the number. And Part 3 showed
     that your ratio to Kelly is at most 1 on average. So all your leads together pull the mean down by
     less than 1."
2. **"**A growth rate that is random.** So before" and the two paragraphs after it (A24 to A26).**
   They stop the story at its best moment. Keep four sentences in the open: "In another game you would
   see other tosses. So before the game, your guess is a random variable, and we write it $G_n$. Your
   stake $2G_n - 1$ is random too, and so is its growth rate, $\mu(2G_n - 1)$. After one tail it took
   the value $\mu(-1/3) = -0.128$." Then one sentence with the result: "On average the shortfall of
   toss 100 is 0.0049, and that of toss 1,000 is 0.0005: ten times the tosses, a tenth of the
   shortfall." Move the paragraph about $W_{n+1}$ and the means and standard deviations into the box
   under the table of random variables, where row 7 has them already. Add the column "Your guess" to
   @tbl-learner-game (A23).
3. **The typical gap (E1, A2, A27).** Define it once by the gaps and not by Kelly's money. Under
   @tbl-learner add two sentences: "For the 30% gambler the typical gap was $e$ to the power of the
   sum. Here it is a little larger, and the last box says why."
4. **The three steps to $1/(2n)$ (Step 5b, place 1).** Write them in $p$ and $q$ first, so that the
   reader sees $8pq$ cancel against $4pq$. That is the only place where the page can *show* that the
   cost of learning does not depend on the coin. Now it only says so, in the lab.
5. **The table of random variables and its lab (Steps 2 and 3).** Widen the first column. Put the
   formulas of Step 5b in the Variance and SD cells of rows 1 and 2 in place of the sentences. Fill
   row 4 or say "no short formula". Add the row for the learner's gap. Give row 7 its three
   approximations. In the lab box say who "you" are, rewrite step 3 around the standard deviation with
   its moral, and compare equal distances in step 4. Break the opening paragraph of the table's box
   into a list.

Smaller, and quick: three decimals in @tbl-splitter (E2). 0.02014 in the paragraph with $e^{2.014}$
(E3). "plus a fixed number" for "give or take a fixed number". "in the typical game" after "half a
percent per toss". Take "from −100%" and "For the learner it is our $\mu(2G_{k-1} - 1)$" out of the
two early boxes, or move the box about Breiman's words below the learner. Turn the bracketed paragraph
about betting everything into a closed box. "practically nobody". "not by 1" for "not by $1/1$".

### Ratings for this reader

- Clarity of the ideas: **6**. The shortfall, the two sums in blocks, the splitter and the $1/(2n)$
  are clear. The proof section and the passage on the random growth rate are not.
- Ease of reading: **5**. The first half reads well up to "The theorem". Then come about 900 words of
  proof in the open, three boxes of proof, and later three paragraphs of notation in the middle of a
  worked game.
- Wish to read the next part: **6**. The summary table and the question about the race pull. The
  table of random variables and a second lab after the closing question push the reader away from it.
