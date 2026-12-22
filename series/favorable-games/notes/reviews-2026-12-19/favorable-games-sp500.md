# Review: Favorable Games, Part 9: Testing Breiman Against Wall Street

Read: `page.md` whole, `sheet.md`, `cover.png`, `fig-history.png`, `fig-hill.png`, `fig-decades.png`,
`fig-moves.png`, `tbl-rv.png`, `play-5.png`, `play-sweep.png`. Numbers were recomputed with
`work/check2.py` (and the `work/check.py` that was already in the folder).

Not checked: the first lab ("Try it in the lab"). Its marker says "The files lab*.png show it", and the
folder holds no `lab*.png`. Its four steps are judged from the text only.

Most of the body's numbers reproduce. A short list of what I recomputed and found right is at the end of
Step 4, so that nobody checks it twice.

---

## Step 1. The reader's audit

Each entry: first words, label, what is missing, severity.

**Opening**

1. "The other number is the risk. It changes from year to year." — WORD. "The risk" is never defined. The
   body later uses "usual move", "variance", "how wild" and "the ride" for nearly the same thing, and the
   reader is never told that the risk *is* the usual move. Severity 1.

**A day on the stock market is a toss**

2. "@fig-history shows what became of one dollar in each" — WORD. "Trading days" is used without a line
   saying that the exchange is closed at weekends and on holidays, which is why a year has 252 of them
   two paragraphs later. Severity 1.
3. "**The usual move.** On most days stocks move much further" — WORD. "The usual distance from the
   middle": the series' noun is "the mean" (see Step 5). Severity 1.
4. "Why is there an edge, anyway? Everybody can see" — STEP and WHY. "Then their price would go up today,
   there would be less to gain tomorrow, and the edge would be gone" is a piece of finance that this
   reader has never met and that is given in one clause. The paragraph is also not needed for anything
   that follows. Move it to a closed box, or cut it. Severity 2.

**How much would Kelly buy?**

5. "There is another way to count the same thing," — STEP. "It works like this for every stake" rests on
   one case, a stake of 200%. A second case below 100% is missing (stake 50%, same day:
   0.5 × 1% + 0.5 × 0.01% = 0.505%, and 0.01% + 0.5 × 0.99% = 0.505%). Severity 1.
6. Same paragraph, the formula "factor = 1 + interest + stake × extra" — SYMBOL. The body writes every
   formula in words. The table of random variables and the Press play lab then use $Y_d$, $f$, $V_d$,
   $L_n$, $S_n$, which the body of this part has never shown. The reader meets the letters for the first
   time inside a table. Severity 2.
7. "Look at what we did. First we divided the" — STEP. The reader did not divide the edge by the move.
   They subtracted two chances, 51.6% − 48.4%. The link is missing: the equation above says
   (chance of heads − chance of tails) × move = edge, so the difference of the chances *is* the edge
   divided by the move. "Because an edge of 0.037% is 3.2% of a move of 1.17%" repeats the claim and
   does not give the reason. Severity 2.
8. "**On the stock market, the best stake is the edge" — STEP. The rule is only close, and only where the
   edge is small against the move. The page says neither here (the "≈" stands in a closed box). See
   Step 4, E11. Severity 1.
9. "You can take both numbers for a day, or" — CROWDED. Four facts in five sentences: the edge grows 252
   times, the move √252 times, the variance 252 times, the 252 cancels. "So it is 252 times as large
   again" does not say as large as what. Severity 2.
10. "The recipe of Part 1 can deal with it." — STEP (small). The text says that the growth rate is the mean
    of the log factor over all slips. The program multiplies this by 252, and only a comment says so. One
    sentence is missing: "We count it for a year, so we multiply by 252." Severity 1.
11. "@fig-hill shows the growth rate of every stake. You" — CROWDED. One paragraph holds the stake of 100%,
    the turn from 0.1011 to 10.6%, the top, the 530% with the rule of Part 2, and the gambler at 630%.
    Split it after "and you earn 16.2%". Severity 2.

**The past is a bad teacher of the edge**

12. "The edge of the bag is 9.3%. But the" — WORD. "Show you anything from −3% to 21%" is not anything. The
    footnote takes it back (middle 95%), and the histogram runs from −10% to 26%. Say "nearly all of them
    lie between". Severity 1.
13. "The usual move is another matter. In 95% of" — CROWDED. A new result (luck hardly moves the usual
    move), the table read again, the conclusion, and a pointer forward. It works, but the reader has to
    hold the edge story open while reading it. Severity 1.
14. "Take the 60% coin of Part 1, and bet" — STEP and WHY. "This is the number that counts" is asserted.
    The reader is never told what "tells you as much about your edge" means, so they cannot see why the
    edge divided by the move measures it. The meaning is two paragraphs further down and is never named:
    how far off your guess of the edge usually is, as a share of the edge. Severity 2.
15. "The answer is 40 days. Let us check it." — STEP. The 40 is checked and never found. The reader who
    tries to find it from the page's own numbers gets (0.20 / 0.03)² = 44, because the ratio is printed
    as 3% and as 0.03. With 0.0316 it is 40. One line is missing: "√n × 0.0316 = 0.2, so √n = 6.3 and
    n = 40." Exercise 3 asks the reader to do exactly this step without ever having seen it. Severity 2.
16. "The seven wonderful years before 2000 were worth 44" — CROWDED. Five steps in one paragraph: the
    square-root rule for heads, 7% of 44, 67% or 53%, the stake of 34% (that is 67% − 33%, not shown),
    the brink at 39%. "The rule of Part 1" is not named. Severity 2.
17. "There is a second reason for the half bet," — WORD. "The half bet" for a fraction (see Step 5).
    Severity 1.

**The last month is a good teacher of the risk**

18. "You can use that. Here is a test. Before" — LOST. The recipe is packed into three sentences: look back
    21 days before every day, work out one number, sort all 8,495 days by that number into five groups,
    then look at the *next* day. The reader has to work out alone that each day is sorted by the month
    before it. Then the table's middle heading, "The usual move of the next day", speaks of the usual move
    of a single day. It is the usual move of the 1,699 next days of a group. Severity 2.
19. "The last column shows the edge of each group," — STEP. "Give or take 13" comes from 12 and 4, and the
    page does not say how (the squares add: √(12² + 4²) = 12.6). This reader will add 12 and 4 and get 16,
    or will stop. Nor is it said where "give or take 4" comes from. Simpler: "The 15% alone is uncertain
    by 12 points. That is more than the whole difference of 11." Severity 2.
20. "Why can you learn the one thing so fast," — STEP (small). "About 64 points off" is given without its
    sum (18.6 × √12 = 64). Severity 1.
21. "Compare the last two rows. Let us call the" — CROWDED. The paragraph names the follower, makes two
    comparisons, and then tells March 2020 with five numbers. Break it at "March 2020 shows how this
    works." Also: the gambler they are compared with has no name for four paragraphs ("the gambler with
    132.5% every day", "the other gambler" three times). Severity 2.
22. "Now look at the last column. The money of" — STEP. **Severity 3.** Two gaps, and the next three
    paragraphs stand on this one.
    - "The follower only 10.1%": the reader cannot tell what was added up to get this (the stake of each
      day times the extra of that day, over all days, for a year).
    - The gain falls by 2.2 points (12.3% to 10.1%), but the growth rate falls only from 0.118 to 0.110.
      The page never says why. The reason is the drag: the follower's is about half as large (my sum from
      the page's numbers: 0.016 against 0.031). A reader who subtracts will think that one of the numbers
      is wrong.
23. "But the follower's ride was much calmer. The usual" — CROWDED. A new measure (the usual move of your
    own money, 1.144% and 1.549%), a new stake (179%), a new gain (13.7%) and a new growth rate (0.132) in
    five sentences. The 0.132 cannot be rebuilt from the page. Severity 2.
24. "So does the rule make you richer too? Other" — LOST. "In our 34 years they missed some of it, and at
    the same risk the rule still came out ahead" needs two readings: who missed what, and ahead of whom.
    Severity 2.
25. "So let us draw other pasts, as we did" — LOST. "On each day of such a piece, the follower has the
    stake that they had on this day in the real past" is hard. And the result is put so that the reader
    has to turn it round: "in more than one of five" the follower is slower, so in nearly four of five
    they are faster, and the conclusion is "may just have been kind". "One of five" should be "one in
    five". Severity 2.
26. @tbl-crashes against the program's output — STEP (small). The program prints a worst fall of 49% for
    the follower, and the largest loss in their row is −47%. The caption does not say that the crash
    columns run between the top and the bottom *of stocks*, and the worst fall between the gambler's own
    top and bottom. Severity 1.

**The test**

27. "The *careful doubter* starts with the doubter's stake, and" — LOST (small). "As wild as usual" is not
    pinned down for the test. The bracket says "the mean in it is now taken over the days so far", and the
    reader has to go back to the program to see which mean. Severity 1.
28. "Even if you *knew* your edge, you would need" — STEP (small). 56%, 69%, 82% and 106 years arrive from a
    footnote that ends in "the bell curve turns this number into a chance". Acceptable for a footnote, but
    the 106 years is the strongest number of the section and deserves its sum:
    0.16 × √n = 1.645 gives n = 106. Severity 1.
29. "So did Breiman pass the test? His theorems are" — WHY. The title's question is asked and not answered
    in a plain sentence. The reader has to infer "the theorems are right, and they do not apply to you".
    Severity 2.

**Stay on the left side of the hill**

30. "**Further away, the two sides look alike, but they" — LOST (small). "Look alike, but they are not
    alike" stops the reader. Say what is alike (the growth rate) and what is not (the ride). Severity 1.
31. "So go a little further, to 100%: all your" — STEP (small). The variance of a year is 0.035 here, 0.0344
    in the table and 0.0346 in the formula box (Step 4, E1). Severity 1.
32. "**Follow the risk.** Go back to all years and" (first lab, step 4) — WHY. The step ends with "Now raise
    the stake to 180%" and does not say what to look at or what it shows (the body's point: the same ride
    as 135% without the rule, and a faster growth). Severity 1.

**The table of random variables and its box**

33. "One thing is new in this part: the numbers" — CROWDED. Seven ideas in one paragraph: data get small
    letters, $\overline{y}$ and $s$, capitals are undecided, $Y_d$, what the second column does,
    $P(X = x)$, how to read row 1. It also never says why the slips are counted with $i$ and the days with
    $d$. Severity 2.
34. Rows 5 and 6, "$Y_d$ after one of the quietest months" — SYMBOL. The symbol $Y_d$ now stands for three
    different distributions (rows 1, 5, 6), and $y_i$ for the slips of three different bags. This reader has
    not met conditional chances. Severity 2.
35. "**An edge that is worked out from data is" — WORD. "The edge of a year is 9.3%, give or take 18.6%"
    uses "edge" for a random quantity. The box's first paragraph has just said that the edge is the mean.
    Row 3 calls the same quantity "the extra of one year". Severity 2.
36. "**The days are not independent.** Wild days come in" — STEP. Rows 3 and 4 were built on slips "each
    drawn on its own". The reader is now told that the days are not independent and is left to wonder
    whether 18.6% and 5.9% are still true. Severity 2.
37. "**The same mean and the same standard deviation do" — STEP. The moral is that the bag and the coin
    differ, and the number offered is 270% against 265% (Step 4, E6). Severity 1.

**Press play** — see Step 3.

---

## Step 2. The table of random variables

**For all rows.** No symbol of the table appears in the body. The body says "the extra", "the coin that
looks like the stock market", "the edge of a decade that could have happened". $Y_d$, $y_i$,
$\overline{y}$, $s$, $C_d$ and $\overline{Y}_{2520}$ exist only in the box. So the answer to "was it
introduced in the body under the same name" is no for every row.

**Units.** Means and standard deviations are in percent, variances are fractions (0.000137). The caption
explains it, but the reader cannot square 1.17 and get the neighbour cell. One more line per cell would
do: "0.0117² = 0.000137".

| Row | Words and symbol | Equation | Mean, variance, SD recomputed | Agrees with the body |
|---|---|---|---|---|
| 1. $Y_d$ | Explained. The index $d$ (the day drawn) against $i$ (the slip) is not explained. | Right. 8,516 × 1/8,516 = 1. | 0.037% ✓. 0.0117² = 0.000137 ✓. 1.17% ✓. | Yes. −10.9% and +14.5% match the two days in the body. |
| 2. $C_d$ | "Toss $d$ of the coin" is not a quantity. It should say what $C_d$ measures: the move of stocks on toss $d$. | Right. 0.516 + 0.484 = 1. **Numbers only, no letters.** | Mean 0.032 × 1.17% = 0.0374% ✓. Variance 4 × 0.516 × 0.484 × 0.0117² = 0.0001367 ✓ (prints as 0.000137). SD 1.169% ✓. | Yes. |
| 3. $Y_1 + \cdots + Y_{252}$ | Explained. | Not a distribution of the sum. It gives the chance of one pair of slips, which says "independent". Acceptable, but the cell never says what values a year takes. | Mean 252 × 0.037% = 9.3% ✓. **Variance 0.0344 ✗ from the printed numbers: 252 × 0.000137 = 0.0345, 252 × 0.0117² = 0.0345, and 0.186² = 0.0346.** SD 18.6% ✓ (18.57). **The variance is not the square of the SD at the printed digits.** | The body says 0.035, the formula box 0.0346. Three values on one page. |
| 4. $252\,\overline{Y}_{2520}$ | Explained, with a long bar. | The first line is a definition, the second a single chance. **"= 0.95" is too exact** (see below). | Mean 9.3% ✓. **Variance 0.0034: 25.2 × 0.000137 = 0.00345, which rounds to 0.0035, and 0.059² = 0.0035.** SD 1.17% × √25.2 = 5.87% → 5.9% ✓. | Yes for −3% and 21%. |
| 5. $Y_d$ after a quiet month | Words given. **Same symbol as row 1 for another distribution.** "The quietest months" is not defined in the row (the quietest fifth). | Right. 1,699 × 1/1,699 = 1. Numbers only. | **Mean: the cell is empty.** From @tbl-wild it is 4% / 252 = 0.016% a day (give or take 0.015). Variance 0.0061² = 0.000037 ✓. SD 0.61% ✓. | Yes. |
| 6. $Y_d$ after a wild month | As row 5. | As row 5. | **Mean: the cell is empty.** From @tbl-wild it is 15% / 252 = 0.060% a day (give or take 0.048). Variance 0.0196² = 0.00038 ✓. SD 1.96% ✓. | Yes. |

**Where the 0.0344 comes from.** The lab's own table (play-5.png) shows the variance 0.000683 for five
days. So $s^2 = 0.0001366$ and $s = 1.169\%$, not 1.170%. Then 252 × 0.0001366 = 0.0344 and
25.2 × 0.0001366 = 0.00344. The table's variances were worked out from the unrounded $s$, and its other
cells print the rounded one. The sheet's rule: "A printed sum must work out from its printed inputs. Use
fractions or one more digit." Fix: print $s^2$ as 0.0001366 in row 1. Then both products work, and the
body and the formula box can use 0.0344.

**Row 4, the chance.** $P(-3\% \le 252\,\overline{Y}_{2520} \le 21\%) = 0.95$ is written as an equation,
but it is a count from 1,000 drawn decades. The row's own mean and SD, with the bell, give −2.2% to
20.8% for the middle 95%, and a chance of 0.958 for −3% to 21%. Write "≈ 0.95" and add "in our 1,000
draws". UNSURE whether the author wants this as an error: the two agree to the rounding of the body.

**Rows that are missing.** The sheet says that a new random variable goes into its part's table. These are
random in this part and have no row and no symbol:

- the factor of a day and its log factor. The mean of the log factor is the growth rate, the quantity the
  whole series is about, and the lab under the table lists both ($V_d$, $\log V_d$);
- the total growth $L_n$ and the fortune $S_n$ (in the lab, not in the table);
- the best stake worked out from a drawn bag (the body: between 80% and 450% for 34 years);
- the worst fall of a drawn history (the body: typically 86%, and 55% at half the stake);
- the follower's stake.

**tbl-rv.png.**

- The first column is too narrow. Row 4's name wraps onto eleven lines, and the row is three times as tall
  as row 2. Rows 3, 5 and 6 wrap onto six lines each.
- In row 1 the range breaks so that "+14.5%" stands alone on a line.
- Rows 1, 3 and 4 have a letter over a number in the last three columns. Row 2 has only numbers, and rows
  5 and 6 have a hole where the mean should be. The eye reads the hole as a mistake.
- No formula is broken across lines.

---

## Step 3. The lab box "Press play"

**Opening lines.**

- "This is the same lab with the random variables of @tbl-rv" is not true. The lab's table (play-5.png)
  has six rows: $Y_d$, $V_d$, $\log V_d$, $Y_1 + \cdots + Y_n$, $L_n$, $S_n$. Only $Y_d$ is a row of
  @tbl-rv, and the sum is close to row 3. $C_d$, the edge of a decade and the two rows after quiet and wild
  months are not in the lab. $V_d$, $\log V_d$, $L_n$ and $S_n$ are not in the table.
- "One of the sliders, from the left end of its range to the right": the lab offers one slider to Play,
  the stake. Say "the stake".
- The sentence that lists what the table shows ("its value in your game, then the mean, … and then the
  average and the variance of the hundred gamblers' values") is 45 words. It can be read, slowly.
- The box is called "Press play". The lab's own title in the screenshots is "Play it".

**Step 1 (One step, three times).** The reader can do it. It says what to do and what to look at. It does
not say why it matters: its only point is that two numbers match the table. Either cut it, or give it the
lesson of the part. The three extras are +0.07%, +0.27% and +1.45%. Their average is +0.60% a day, which
is 150% a year. The bag's edge is 9.3% a year. Three days tell you nothing about the edge. That would be a
step worth keeping.

**Step 2 (Play to 1,260).** Clear. It uses $L_n$, which this part's body has not shown, but the lab's
caption names it. It draws no moral from "11 are below where they started". One could be added in six
words: "with stocks only, and no loan".

**Step 3 (Let Play move the stake).** The moral is supported by its numbers (your top at 570%, the hill's
at 265%). Three things:

- The step works only if the days still stand at 1,260. It does not say so. play-sweep.png shows the same
  sweep at 5 days, and there the amber curve is flat and nothing can be seen. Add "Leave the days at
  1,260."
- "The stake runs from 0 to 800%." In play-sweep.png the dots begin at 100%, where the slider stood, and
  not at 0. UNSURE: the screenshot may have been made another way. If Play begins at the slider's place,
  the sentence and "from the left end of its range" are wrong.
- "The hundred's average has its top at 250%" is given without a reason. The reader will ask why it is not
  265%. Four words: "by luck, a little lower".
- "Cannot" is the only uncontracted one on the page. Everywhere else the page writes "can't".

**What the screenshots show that the text does not.**

- The explanation under the lab says "Moving a slider keeps the coins". There are no coins in this lab.
  It is a leftover from Part 1's lab: "keeps the days".
- In play-sweep.png the label "2 below, 1 above" runs into the axis label "800%".
- The lab's row is "$\log V_d$, the log factor of this day". The series' symbol for the log factor is
  $W$ (Step 5).

**A step that is missing.** The part's main lesson is that a few years cannot show the edge. The lab can
show it with the row $Y_1 + \cdots + Y_n$: after 1,260 days it has the mean 0.47, give or take 0.41 (my
sum: 1,260 × 0.00037 and √1,260 × 0.01169). Divided by five, the edge that five years show is 9.3% a year,
give or take 8.3. This would replace step 1 well.

---

## Step 4. Errors and conflicts

**E1. The variance of a year has three values.**
- @tbl-rv, row 3: 0.0344.
- "The hill as a formula": "0.025 + 0.093 − 0.0346/2 = 0.101".
- "So go a little further, to 100%: all your": "The variance of a year is $0.186^2 = 0.035$", and answer 6
  uses 0.035.
- From the printed $s$: 252 × 0.0117² = 0.0345.
- Correction: 0.0344 everywhere (it is the value of the unrounded data). The formula box still works:
  0.025 + 0.093 − 0.0344/2 = 0.101. In the body: "The variance of a year is 0.034. So if your edge is 3.4%
  a year, the best stake is 100%."

**E2. @tbl-rv, row 4, variance 0.0034.** 25.2 × 0.000137 = 0.00345 and 0.059² = 0.0035. Print 0.00344, with
$s^2 = 0.0001366$ in row 1.

**E3. @tbl-rv, rows 5 and 6: the mean cells are empty.** Values: 0.016% and 0.060% a day (4% and 15% a year
in @tbl-wild).

**E4. @tbl-rv, row 4: "= 0.95".** Should be "≈ 0.95, in our 1,000 draws". UNSURE (see Step 2).

**E5. "The edge of a year is 9.3%, give or take 18.6%"** (box, third bullet). The edge is the mean, by the
box's own first paragraph. Correction: "The extra of a year is 9.3%, give or take 18.6%."

**E6. "This is why the program draws from the bag and not from the coin. The coin gives a best stake of
270%, and the bag gives 265%."** (box, second bullet). The numbers say that it hardly matters, and the body
says "So the coin was a good picture of the stock market". The moral is not supported. Where the two
differ is the ride. Correction, with numbers from the page: "For the best stake this makes little
difference: 270% against 265%. For the ride it makes all the difference. The coin's worst day costs a
stake of 265% about 3% of the money. The bag's worst day costs it 29%." (2.65 × 1.17% = 3.1%,
2.65 × 10.9% = 28.9%.)

**E7. "This is the same lab with the random variables of @tbl-rv."** Not the same variables (Step 3).
Either change the sentence ("This lab plays the days of the bag") or add $V_d$, the log factor and $L_n$
to the table.

**E8. The lab's own text: "Moving a slider keeps the coins".** Should be "the days".

**E9. "The stake runs from 0 to 800%"** against play-sweep.png, where the dots begin at 100%. UNSURE.

**E10. The 40 days cannot be found from the printed numbers.** @tbl-forty prints the ratio as 0.03, and the
text says "only 3% of the move". (0.20 / 0.03)² = 44. Print 0.032 in both places: (0.20 / 0.0316)² = 40.
The same ratio is 3.2% in "Look at what we did" and 3% here, and it is turned upside down in "The move is
32 times as large". Three shapes for one number.
A smaller point in the same table: the "usual move" of one toss is given as $1.00. The usual move is the
standard deviation, and for a $1 bet on the 60% coin that is 2 × √(0.6 × 0.4) = $0.98. With it the ratio is
0.204 and the answer is 42 days. The year is still worth six tosses. Either call the column "Move" for the
coin, or say "about $1".

**E11. "On the stock market, the best stake is the edge divided by the variance."** Stated as exact. It is
an approximation that needs a small edge. On the page's own coin the exact answer is the edge divided by
the square of the step, (p − q)/1.17% = 2.735, and the rule gives 2.738. No harm there. On the 60% coin of
Part 1 the rule gives 0.2/0.96 = 0.208 and not 0.20, and on a 90% coin 2.2 and not 0.8. The sheet's first
lesson is about rules of thumb stated without their limits. Correction: "the best stake is close to the
edge divided by the variance, as long as the edge is small against the move".

**E12. "$3.20/1.17 = 2.7$ times $100. So Kelly puts $270 into stocks".** The printed inputs give 2.74, and
so $274. The $270 comes from the unrounded 3.16. Print "$3.16" (51.58% − 48.42%), or say "about $270".

**E13. Headings against their sections.**
- "A day on the stock market is a toss", and then, two sections later: "But a day on the stock market is
  not a coin." And in the box: "So tomorrow is not a draw from the whole bag." The picture is corrected
  twice, which is fine as teaching, but the heading states the first version flat. "A day on the stock
  market is like a toss" would survive both corrections.
- "Bet half" is an order. The test then shows the doubter behind the holder both times, and the last
  section says "So go a little further, to 100%" and "don't borrow". Read alone, the headings advise half
  of Kelly, and the post advises less than 40% of it. "What half the stake buys" would not promise more
  than the section holds.

**E14. Answer 2: "$45.70".** 2.65 × 20.5% = 54.325%, and $45.68 is left. The page rounds the percent first.
Trivial. Print 54.3% and "about $45.70", or $45.68.

**E15. "Edge" has two meanings throughout.** It is the mean of the bag (9.3%, fixed) and also the average
of a drawn or a real period ("Work out its edge", "the four real ones", "an edge of 16%"). Add "the true
edge" and there are three. The series keeps these apart elsewhere ($\overline{W}_n$ against $\mu$). Here
one word carries all, and E5 is where it breaks. A fix that costs little: "the edge" for the true or the
bag's mean, and "the edge that a decade shows" for the average of a sample, every time.

**Recomputed and right** (no action): $30.47, $2.34 and $161 from the growth rates; 9.3%, 18.6%, 32 times;
51.6%; 0.093/0.186² = 2.7; e^0.1011 and e^0.1504; all cells of @tbl-belief against the hill formula; three
quarters; the weighted edge and usual move of the four periods against the last row of @tbl-decades; all
"give or take" of @tbl-wild (252 × SD/√1,699) and the 13; 44, 213, 169 and 500 tosses; 3.2 heads and 7%;
the brink at 39%; 49 and 7 points; 400 years; 64 points; 98% on the 1987 day; less than 3% and more than
14% on March 16, 2020; 179%, 13.7% and 0.132; the factor of 27; 56%, 69%, 82% and 106 years; 0.13 at 100
points either side; 0.075 for 60%; the costs box (235%, 0.134); 127 against 23 days; exercises 1, 3, 4, 5.
"Luck alone can make the edges of two decades as different as 16% and −1%": a spread this wide among four
periods of these lengths has a chance of about one in four under the bell, so the sentence holds.

---

## Step 5. The series' rules

1. **Stake and bet.** The sheet: stake = the fraction, bet = the dollars; Part 9 fixed "full/half stake".
   "There is a second reason for the half bet" should be "the half stake".
2. **The Market.** The sheet fixes the capital. Lower case twice: "Say that the market is twice as wild as
   usual" and exercise 5, "Last month the market was three times as wild as usual". Elsewhere the page has
   "the Market" (twice) or "the stock market". Here "the stock market" is meant.
3. **"The middle" for the mean.** The sheet: the noun is "the mean", and "typical" and "middle" belong to
   the middle gambler. Three cases: "The usual distance from the middle, the standard deviation";
   "the number of heads is usually … 3.2 away from the middle"; "18.6 percentage points away from the
   middle". UNSURE whether Part 1 allows "the middle" for the mean. If it does not, these are breaks.
4. **The bell.** Part 7 fixed "the bell". Here: "A bell-shaped curve with this mean" (box) and "The bell
   curve turns this number into a chance" (footnote).
5. **The log factor's letter.** The sheet: log factor $W_k = \ln V_k$. The lab's row is "$\log V_d$, the
   log factor of this day". It should be $W_d$.
6. **Random variables without a symbol.** The best stake of a drawn bag, the worst fall, the follower's
   stake, and in the body also the factor and the log factor (Step 2).
7. **One symbol, three distributions.** $Y_d$ in rows 1, 5 and 6.
8. **$n$ counts three things.** Years in the body ("After $n$ years") and in the footnote, tosses in answer
   3, days in the lab ("Days so far, n"). The series' $n$ is the number of plays.
9. **The variance is introduced as new.** "The square of the standard deviation has a name of its own. It
   is called the **variance**." The box below says "As in Part 1, … Var is its variance". If Part 1's box
   has a variance column, the body should say "You met it in Part 1's table".
10. **The pattern: a closed table of the letters.** There is none. The page has no letters in the body, so
    this may be meant, but then the letters of the box and of the lab are explained nowhere else.
11. **Length.** The sheet: "The parts have 4,200 to 5,600 words in the open." The body up to the first lab
    has about 6,300 words (code and table rows not counted). The table's box (about 560) and the Press play
    box (about 370) are open too.
12. **Not broken:** no "in the mean"; "typically" is used for the middle game; every average has a long
    bar; small letters for data and capitals for draws are right in the box; "option" at the end is a
    pointer to Part 10 and comes with its meaning; "a small piece of a company" keeps to "piece"; the
    closer has ten words.

---

## Step 5b. The general case first

**Rows of the table.**

| Row | What is given only as a number | The formula in letters |
|---|---|---|
| 2. $C_d$ | the equation, the mean, the variance and the SD | $P(C_d = +s) = p$, $P(C_d = -s) = q$, with $p - q = \overline{y}/s$. Mean $(p - q)\,s = \overline{y}$. Variance $4pq\,s^2$. SD $2s\sqrt{pq}$. Checked on the 60% coin with $s = 1$: mean 0.2, variance 0.96, SD 0.98. On this coin: 0.037%, 0.000137, 1.17%. |
| 5, 6 | the equation's 1,699, the variance and the SD; the mean is missing | The sub-bags need their own letters, for example $\overline{y}_{\text{quiet}}$, $s_{\text{quiet}}$ and $\overline{y}_{\text{wild}}$, $s_{\text{wild}}$: mean $\overline{y}_{\text{quiet}}$, variance $s_{\text{quiet}}^2$, SD $s_{\text{quiet}}$. |
| 1 | the number of slips, 8,516 | With $m$ slips in the bag: $P(Y_d = y_i) = 1/m$. |
| 3 | the 252 | For $n$ days: mean $n\,\overline{y}$, variance $n\,s^2$, SD $s\sqrt{n}$. Checked with $n = 40$: 1.48% and 7.40%, the body's $1.48 and $7.40. |
| 4 | the 25.2 | For a period of $m$ days: mean $252\,\overline{y}$, variance $252^2 s^2/m$, SD $252\,s/\sqrt{m}$. With $m = 2{,}520$ this is $25.2\,s^2$. Checked with $m = 1{,}748$: SD 7.0 points, the body's "7 points off" for seven years. |

The box's opening lines name $\overline{y}$ and $s$, but not $p$ and $q$ of the coin, and the numbers under
the formulas carry no label ("In our bag: …").

**In the body.** The body states its rules in words, which is general, and it finds them on one example,
which the author allows. These are the places where a rule that holds for every coin or every fund
appears only with one set of numbers. Each general form was checked on a second case.

1. "factor = 1 + interest + stake × extra", found on a stake of 200% only. In the series' letters:
   $V_d = 1 + \text{interest}_d + f\,Y_d$. Check with $f = 0.5$: 0.505% both ways.
2. "For that it has to land heads 51.6% of the time". General: $(p - q) \times \text{move} = \text{edge}$,
   so $p - q = \text{edge}/\text{move}$. Check: edge 2 cents, move $1 gives $p = 51\%$, the coin of
   exercise 3.
3. "the best stake is the chance of heads minus the chance of tails: 51.6% − 48.4%". The letters
   $f^* = p - q$ are not there. For a coin that moves stocks by ±move: $f^* = (p - q)/\text{move}$.
   Check on Part 1's coin, move 1: 0.2.
4. "So the edge is a fifth of the move. This is the number that counts", and "The answer is 40 days".
   General: $n$ days tell as much as one toss when $\sqrt{n} \times \overline{y}/s = p - q$, so
   $n = \bigl((p - q)\,s/\overline{y}\bigr)^2$. Check: 51% coin against the 60% coin gives
   $(0.2/0.02)^2 = 100$, the answer to exercise 3.
5. "$\sqrt{44 \times 0.6 \times 0.4} = 3.2$". General first: $\sqrt{npq}$ heads, which is $\sqrt{pq/n}$ of
   the tosses. Check with $n = 100$, $p = 0.5$: 5 heads, 5%.
6. "That is three quarters" (gain 4, drag 2). General: a stake of $c$ times the best one keeps $c(2 - c)$
   of the top's growth above the savings account. Check: $c = 2$ gives 0, the page's rule for 530%.
7. "$18.6/\sqrt{n}$ points for every year". General: the year's usual move divided by $\sqrt{n}$. Check:
   20% and five years give 8.9, the answer to exercise 4.
8. "So if your edge is 3.5% a year, the best stake is … 100%". General: a stake of 100% is the best one
   when the edge equals the variance, and the holder is on the left side when the edge is larger than
   the variance. Check: exercise 1's fund, edge 4%, variance 0.2² = 0.04, best stake 100%.

---

## Step 6. Verdict

**The five places that most need work, worst first.**

1. **The follower's money: "Now look at the last column" to "So let us draw other pasts"** (four
   paragraphs, audit 22 to 25). This is where the reader is lost. Replace the first three paragraphs by
   one small table and four sentences, and move the accounting to a closed box.

   | Gambler | Stake on average | Usual move of their own money, a day | Growth rate per year |
   |:--|:-:|:-:|:-:|
   | always 132.5% | 132.5% | 1.55% | 0.118 |
   | the follower | 132.5% | 1.14% | 0.110 |
   | the follower, with more | 179% | 1.55% | 0.132 |

   "The follower's money grew a little more slowly. But their ride was much calmer. So let them stake more,
   until their money moves as far as the other gambler's. Then it grew faster." Then one sentence on the
   redrawn pasts: "In nearly four in five redrawn pasts the follower with 179% still wins. In more than
   one in five they lose." Give the other gambler a name when the follower gets theirs.

2. **The table of random variables** (Step 2, E1 to E5). Print $s^2 = 0.0001366$ so that 0.0344 and 0.00344
   work, and use 0.0344 in the body and in the formula box. Fill the two empty means. Give rows 5 and 6
   symbols of their own. Give row 2 its letters. Add the rows that the lab plays ($V_d$, the log factor,
   $L_n$), or stop calling it the same lab. Widen the first column. Show the letters once in the body,
   where the factor is built: "In letters: $V_d = 1 + \text{interest} + f\,Y_d$."

3. **"One year is worth six tosses", first two paragraphs** (audit 14, 15, E10). Say first what is being
   measured: "How far off is your guess of the edge, as a share of the edge?" Then find the 40 in one
   line, with 0.032 in place of 0.03. Then let the two examples meet, which they do and the page never
   says: 44 tosses leave the coin's edge about three quarters of its size off (34% against 20%), and seven
   years leave the stock market's edge about three quarters off (16% against 9.3%).

4. **"Look at what we did"** (audit 7, 8, E11). Put in the missing link, and the limit. "The coin's edge is
   the move times the difference of the two chances. So the difference of the chances is the edge divided
   by the move. That told us how much to risk." And in the bold rule: "close to", with "as long as the edge
   is small against the move".

5. **The Press play box** (Step 3, E7 to E9). Correct the first two sentences. Replace step 1 by a step
   with a point (three days show an edge of 150% a year, or the row of the summed extras after five
   years). Add "Leave the days at 1,260" to step 3. Fix "keeps the coins" in the lab's own text.

Cuts that would bring the part towards the series' length: the paragraph "Why is there an edge, anyway?"
(to a closed box), the 179% passage as above, and the second half of "@fig-hill shows the growth rate of
every stake".

**Ratings for this reader.**

- Clarity of the ideas: 7
- Ease of reading: 6
- Wish to read the next part: 7
