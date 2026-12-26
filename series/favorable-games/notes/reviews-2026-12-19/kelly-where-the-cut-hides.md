# Review: "Where the Cut Hides" (companion post)

Read: `page.md` whole, `cover.png`, `fig-who.png`, `tbl-rv.png`, `play-5.png`, `play-sweep.png`, `../sheet.md`.
Computed with `work/check.py` and `work/check2.py`. "Computed" below means one of the two printed it.

This report replaces an earlier one at the same path, written from the same page. I redid the reading and the
numbers. Where the two agree the finding stands. Changes are marked NEW or CORRECTED.

Numbers that I recomputed and that hold: 1/1.9 = 0.526, book 1.053, cut 5%; 0.825/0.2 = 4.125 and 1/0.825 = 1.212;
cuts 2.5% and 5.2% for books 1.026 and 1.055; the sums of tbl-golf (5,748 players, 133.7 per tournament, 43.0
promised, 43 winners, 53.6% at 251 or more); the exchange numbers (1.95, half a cent, 95 cents, 0.45 and 4.75
cents, a ratio of 10.5); the cells of tbl-ways (power 1.053, Shin's share 0.027); e^0.068 = 1.070; tbl-growth
(10.0%, 5.5%, 0.0050, 0.0014, 72%); 52.4%; all four answers; every mean, variance and SD of tbl-rv; 72% and 47%;
400, 1,400 and "three and a half times" (exact: 397, 1,420, 3.57).

---

## Step 1. The reader's audit

In page order. "Sev" is the severity.

1. "Now a third person offers to hold the money" — LOST, sev 1. "You lose 5 cents of every dollar, however the coin
   lands in the long run" says two things that fight: "however the coin lands" (always) and "in the long run"
   (on average). In one game you lose $10 or win $9. Write "On average you lose 5 cents of every dollar."

2. "That $1 is the **cut**. Bookmakers call it the" — CROWDED, sev 1. Four trade names in one sentence (*vig*,
   *overround*, *takeout*, *spread*). Two come back with no reminder: "takeout" in exercise 2 and its answer,
   "Spread" in the closer. In between, the body says "takes 17.5% of the pool" and "the gap". Also question 3 asks
   about the best stake and answers about growth.

3. "The numbers come from real odds: 7,836 horse" — WORD, sev 2. "options on the S&P 500 fund of Parts 9 and 10".
   This reader has read Parts 1 to 8. "Option", "the fund" and "S&P 500" belong to later parts.

4. NEW. The opening coin and the last coin — LOST, sev 1. The opening has a coin at odds of 1.9, book 1.053, cut
   5%. The last section has a coin at odds of 1.91, book 1.047, cut 4.5%. They are nearly the same and never
   linked. The letters table mixes them (1.9, 0.526, 1.053, 5% from the first, "$1.91 or nothing" from the second).
   One price for both would save the reader a second set of numbers. With 1.9 the last section becomes rounder:
   edge 4.5 cents, best stake 0.045/0.9 = 5.0%.

5. "Part 8 read odds as a forecast. Odds" — WORD, sev 1. 1/o already has a name from Part 2, the *break-even
   chance*. The post gives the same number a second name and never says that they are one number. The link is
   needed later ("you need more than 1/1.91 = 52.4% before you bet at all").

6. "The book tells you what a sure dollar" — STEP, sev 1. Why 52.6 cents? The reader must find out alone that 52.6
   cents at odds of 1.9 bring back $1. One clause is missing.

7. "For our coin that is 5%, the dollar" — STEP, sev 1. "A book of 1.40 is a cut of 29%" is the first use of the
   formula on a new number and is not worked out (1 − 1/1.40 = 0.286). It disagrees with the 28% further down (E1).

8. NEW. "At the racecourse of Hong Kong there is" — LOST, sev 2. "All the money that is bet on the winner of a race
   goes into one pool" means the money bet on *which horse will win*. The next sentence says "the people who bet on
   the winner share the rest", and there "the winner" is the horse that won. One phrase, two meanings, side by
   side. Write "All the bets on which horse will win go into one pool."

9. "So the cut is fixed before anybody knows" — STEP, sev 2. "Whatever the shares are, the book comes out as
   1/0.825" is stated, not shown. The reader needs: the odds are 0.825 ÷ share, so the Market's chance is share ÷
   0.825, and the shares add up to 1. The paragraph also never says what ties this place to the section before:
   by the second measure the cut of a pool is exactly the 17.5%. The reader gets three books (1.212, 1.231, 1.22
   to 1.25) and no cut.

10. "A bookmaker sets the odds, and takes the" — WORD, sev 2. "each of the odds is a little *shorter* than the fair
    one". "Short" and "long" odds, "favourite" and "longshot" are never defined, and the whole next section hangs
    on "the longer the odds". Say once: long odds are large odds, on something unlikely. A longshot is a bet at
    long odds. The favourite is the outcome with the largest Market's chance.

11. "Now take a contest with many outcomes. Before" — STEP, sev 1. The book jumps from 1.03 (tennis) to 1.40 (golf)
    with no word on why. The reader will ask. The page answers only with Shin's story, three sections later, and
    does not link back. CORRECTED: I do not propose a reason. Point forward ("the next section but one says why").

12. "Unlike the pool, a bookmaker does not have" — LOST, sev 1. "The cut is the bookmaker's margin for being wrong."
    Wrong about what? (About the chances, and about where the money comes in.)

13. "On a betting exchange nobody sets the odds." — WORD, sev 1. "what you have *won* in a market": here "market"
    is all the bets on one event. Elsewhere it is a kind of venue ("four real markets"), and "the Market" is Part
    8's forecaster. Three meanings.

14. "This cut depends on the odds. At odds" — STEP, sev 1. CORRECTED. "pay half a cent" at odds of 1.1 here, and
    "0.45 cents at odds of 1.1" in the next section. The first is what a winner pays. The second is the average
    over wins and losses, and that place does say "on average". Here nothing says "if you win". Add it.

15. "An options market has no odds at all." — CROWDED and WORD, sev 2. Six new terms in five sentences for a reader
    who has not read Part 10: option, a piece of the stock fund, market maker, ask, bid, gap. "The stock fund" is
    never said to be anything. "The gap" is also taken (Step 5).

16. "If the right price is in the middle" — LOST, sev 2. "runs for about a month", "about as likely as not to pay"
    (this reader does not know when an option pays), 5 cents on $8.89, 0.6%, then a footnote with "calls" and
    "delta". "Calls" is never explained. The paragraph never turns the gap into a cut that can stand next to
    2.5%, 5.2%, 17.5% and 29%. Is it half the gap (one trade) or the whole gap (in and out)? The reader cannot
    compare the four places.

17. "If a book is 1.23, is every horse" — CROWDED, sev 2. One paragraph describes both panels before the reader
    has seen either. The panels read in opposite directions: on the left a *low* bar pays more of the cut, on the
    right a *high* dot does. "scaled so that the chances of each race add up to 1" is the way "in proportion",
    taught a section later. The question of the first sentence has a number for an answer that the paragraph
    never gives: if every horse were 23% too dear, every bar would be 1/1.23 = 81 cents.

18. NEW. Figure "Who pays the cut" — WHY, sev 1. The caption does not say what the line at 1.0 is. The line that
    the argument needs is the one at 81 cents. Without it the reader cannot see who pays more than their share.

19. "A dollar on the favourite of a race" — STEP, sev 2. The figure has no bar called "the favourite". 83¢ is the
    label of "30%–45%". The most likely class, "over 45%", is 85¢, and "15%–20%" is 86¢. The paragraph is also
    crowded: two results, "given" against "won", the name of the bias, a citation and who causes it.

20. "The options show the same shape, and there" — LOST, sev 2. "The gap in cents is small for a cheap option, but
    the option is cheaper still" has to be read twice and is still unclear. Four numbers from two periods come
    with no word on why there are two periods. "there a market maker does decide it" is asserted.

21. "Golf is the plainest case. @tbl-golf sorts" — WORD, sev 1. The classes "11 to 26", "26 to 51", "51 to 101"
    look odd and share their ends. They are 10 to 1, 25 to 1 and so on, plus the own dollar. Say it, or say "from
    11 up to, but not including, 26".

22. "More than half of all the players started" — STEP, sev 2. "there was 1" and "8 cents" rest on one winner. With
    0 winners the cell is 0¢, with 2 it is 16¢. If the odds were honest and promised 3.9, one winner or none would
    still turn up one time in ten (computed: Poisson, 9.9%). The warning about 43 tournaments comes only in the
    next section. It belongs here.

23. "**The cut is a number for the whole**" — STEP, sev 2. "The longer the odds, the more it pays" is not what
    the first rows of the table show (E5). And "much less than that" has no "that": no row of the table has the
    71¢ that the cut alone would leave (1/1.40).

24. "The commission of an exchange leans the same" — WHY, sev 1. A new case and a new formula come *after* the
    bold takeaway of the section. It reads as an afterthought. Move it before the takeaway or into "On your
    winnings". The step $(1/o) \times c(o - 1) = c(1 - 1/o)$ is also left to the reader.

25. "Often you want the Market's opinion without the" — WHY, sev 2. Why would I want that? The post gives no use
    (to compare the Market's chance with your own, as the last post did). The section is not among the "three
    questions" of the opening, and it is the hardest one.

26. "**By a power.** Raise each of the Market's" — STEP, sev 1. No number. The power for this race is 1.053
    (computed). One line makes it concrete: 0.513 becomes 0.495 (3.5% less), 0.263 becomes 0.245 (7% less).

27. "**Shin's method.** Hyun Song Shin asked why a" — STEP, sev 2. "they do the most damage at long odds" is the
    whole idea and gets no reason (somebody who knows a winner at odds of 100 takes $100 for each dollar). The
    formula exists only inside the program, and the text does not say so.

28. "def bisect(fun, lo, hi, steps=200):" (the program) — SYMBOL, sev 1. `np`, `Markdown`, `gf`, `tn` and `hk` are
    not defined on the page. In the table code `q` is a list of chances and `k` is a power. In the box below, $q$
    is the chance of tails and $k$ the number of a toss. The three cells that only build tables
    (`rows.append(...)`) teach nothing. Hide them.

29. "In this race the three ways differ in" — CROWDED, sev 2. Five things in one paragraph: how much the ways
    differ, why, the question which is right, a recap of Part 8's penalty and log-loss, and the next table. And
    "the third digit" is wrong (E4).

30. "Read the table from the top. At tennis" — CROWDED and STEP, sev 2. (a) "by 0.0004" is in neither tennis row
    (E3). (b) "gains 7%" needs e^0.068 = 1.07, which is not shown. (c) "bet all their money on every tournament"
    sounds like all on one player. Part 8 spread the money over all the outcomes by the gambler's chances. Say
    so. (d) The warning about 43 tournaments stands in brackets at the end, after the number has been used.

31. "The pool is the odd one. There the" — STEP, sev 2. Two screens earlier the pool was the first witness for
    "longshots pay more" (36¢). Now "in proportion", which says that every outcome carries the same share, is as
    good as the best in the pool (2.0442 against 2.0441). The paragraph explains why Shin is last. It does not
    explain why "in proportion" does so well where the bias was just shown (E6).

32. "**To take a small cut out, divide by**" — STEP, sev 2. The rule does not follow from the table (E7). "first"
    promises a second step. Neither method has one.

33. "What does a cut cost a gambler who" — WORD, sev 1. NEW. "a coin that you *believe* lands heads 55% of the
    time". The table and the lab then treat 55% as the truth. Say once that your opinion is right here. "an even
    bet at an American sportsbook" brings two more words for things that have names already.

34. "Part 2 has the best stake, the edge" — STEP, sev 2. The reader must recall two formulas of Part 2 from a
    clause. The table shows 0.10/1.00 and 0.0505/0.91 and never says that 0.10 = 0.55 × 2 − 1. The growth rates
    0.0050 and 0.0014 appear with no formula at all, so the reader cannot check the number that the section is
    about. Give both in letters, once: $f^* = (po - 1)/(o - 1)$ and $\mu(f) = p\log(1 + (o-1)f) + q\log(1 - f)$.

35. "Why so much? Because the cut does not" — STEP and WORD, sev 2. "a bet of half the size on half the edge earns
    about a quarter of the growth": why do the two halves multiply? Nothing on the page says that the growth at
    the best stake is about half of stake times edge. And "stake" has two meanings in one paragraph: in "does not
    come out of your stake" it is the dollars that you put down, in "about half the stake" it is the fraction.

36. "That also says where an edge has room" — LOST, sev 1. "the few prices that the cut has spared". On this page
    the cut spares no price: the best class of all brings back 90¢.

37. "Try it yourself" — WHY, sev 1. NEW. The four exercises cover measuring the cut, the pool, the exchange and the
    stake. None is on who pays the cut or on taking it out, the two sections where the reader most needs to try.

38. "As in Part 1, a distribution lists the" (box opening) — SYMBOL, sev 2. $D$ appears here for the first time.
    The body says "a dollar brings back" in words. $\mu$ is never named in this post, and row 2 uses $\mu(f^*)$.
    $W_k$ and "log factor" also arrive with no bridge from the body's "growth rate". The box writes $\log$ and
    does not say that it is the natural log. This reader thinks in base 2 and will not get +0.0953.

39. Row "$W_k$, the log factor of toss $k$ at odds" — LOST, sev 2. The variance and the SD are sentences, not
    formulas, and in the rendered table they break into one word per line (Step 2).

40. "**Each of them is a coin with two**" — WORD, sev 1. NEW. "That is the Bernoulli rule of Part 1." The sheet
    does not list "Bernoulli" among Part 1's words. UNSURE whether Part 1 uses the name. If not, it is a new word
    in a box.

41. "**The cut shrinks the growth more than the**" — STEP, sev 2. "growth and luck are level after about
    (0.100/0.0050)² tosses" assumes that the reader remembers that the growth of $n$ tosses is $n$ times the mean
    and the luck is $\sqrt{n}$ times the SD. One clause is missing. "to see that you have an edge" is a new
    reading of "level". This is a third cost of the cut, and it stands only in a box.

42. "[Part 1 of the series] has a lab that plays" (lab opening) — WORD, sev 1. "the same lab with the random
    variables of @tbl-rv": the lab has six rows, tbl-rv has two, and every step reads $L_n$, which is in neither
    tbl-rv nor the letters table.

43. "| $D$ | what a dollar on a bet brings" (letters table) — SYMBOL, sev 1. $p$, $q$, $f^*$, $\mu$ and $L_n$ are
    used in the boxes above and are missing here. The $W_k$ row has an empty third cell.

No entry of severity 3. The reader is never lost for good. "Taking the cut out again" and "Between two prices"
are where they come closest.

---

## Step 2. The table of random variables

**Row 1, $D$.**
- Words: yes. Introduced in the body: no. The body says "a dollar brings back" and never writes $D$. The lab
  calls it $D_k$, with an index. The table and the letters table call it $D$.
- Equation: $P(D = o) = p$, $P(D = 0) = q$. Correct. The chances add up to 1. Every letter is in the opening
  lines.
- The line of numbers gives only the winning value ("$2.00 with chance 0.55"). The losing value, $0 with chance
  0.45, is left out.
- Mean $po$: 1.10 and 1.0505. Holds. Variance $o^2pq$: 0.990 and 0.9029. Holds. SD $o\sqrt{pq}$: 0.99499 and
  0.9502. Holds.
- **Printed variance against printed SD.** The table prints variance 0.99 and SD $0.99. But 0.99² = 0.98 and
  √0.99 = 0.995. The reader who checks "variance = SD squared" fails on the printed numbers, and two equal
  numbers side by side look like a slip. Print the SD as $0.995. (0.95² = 0.9025 is fine.)
- Agrees with tbl-growth ($1.10 and $1.05).

**Row 2, $W_k$.**
- Words: yes. Introduced in the body: no. The body never mentions a log factor. It is Part 1's letter with Part
  1's meaning.
- Equation: correct and complete. $f^*$ is defined in the row. $\log$ is not said to be the natural log.
- Values: +0.0953 and −0.1054 hold. +0.0493 and −0.0571 hold with the exact stake 0.05549. With the printed
  "$f^* = 5.5\%$" the reader gets +0.0488 and −0.0566. Print "$f^* = 5.55\%$" (sheet: a printed sum must work
  out from its printed inputs).
- Mean: 0.005008 and 0.001404. Holds. It is given only as the symbol $\mu(f^*)$, and $\mu$ is not defined in
  this post.
- Variance: 0.009967 and 0.002800. Holds. SD: 0.09983 and 0.05291. Holds. 0.100² = 0.0100 and 0.053² = 0.0028.
  Holds.
- Agrees with tbl-growth (0.0050, 0.0014).

**tbl-rv.png.**
- Heading of row 2: the formula breaks across two lines, "$f^* = (po$" / "$- 1)/(o - 1)$".
- Mean column: "$1.10 / and / $1.05" on three lines, "0.0050 / and / 0.0014" on three lines. Too narrow.
- Variance of row 2: "pq times / the / squared / distance / between / its two / values / 0.0100 and / 0.0028",
  nine lines, mostly one word each. SD of row 2: seven lines. Row 2 is far taller than row 1.
- Cure for all three: put formulas where the sentences are (Step 5b), and give the last three columns more
  dashes.

---

## Step 3. The lab box

- **Opening lines.** They can be followed. Three slips.
  - "the same lab with the random variables of @tbl-rv" is not true: the lab shows six ($D_k$, $V_k$, $W_k$,
    $\overline{W}_n$, $L_n$, $S_n$) and tbl-rv has two.
  - The box is called "Press play", the lab itself "Play it".
  - NEW, UNSURE. "one of the sliders, from the left end of its range to the right". In play-sweep.png the axis
    runs from 0.50 to 0.70, and the dots start at 0.55, which is where the slider stood. So Play seems to start
    at the slider's value, not at the left end. If so, the sentence is wrong, and so is "over its whole range" in
    the lab's own legend. It matters in step 4: the odds stand at 1.91 then, and the dots would show nothing
    under 1.91. Only the amber line would.
- **Step 1.** Says what to do. Does not say where to look (the row $L_n$ under "what the formulas say", and the
  tile "Gamblers below where they started"). Does not say why it matters. The point is there for the taking:
  "Even with no cut, one gambler in ten is behind after 500 tosses." A total growth of 2.50 also means nothing to
  this reader until it is money: a multiple of about 12 (computed: e^2.5 = 12.2).
- **Step 2.** The best step. It says what to do and where to look. Its moral is a new idea that the body never
  has: what happens if you keep the stake of the fair odds at the bookmaker's price. The growth falls by 90%, not
  by 72%. Say it in one plain sentence at the end: "The stake that was best at fair odds is nearly at the brink at
  1.91." The step also relies on the tosses staying at 500. Say so.
- **Step 3.** What to do and what to look at, yes. No moral. The numbers carry one that is not drawn: 48 fall to
  28 with the right stake, and 28 is still nearly three times the 10 of step 1. That is the cut, and it is the
  title of the lab.
- **Step 4.** "It is below 0 for all odds under 1.91." Computed: the mean growth of a 10% stake crosses 0 at odds
  of 1.9003. At 1.90 the amber line is at −0.007 after 500 tosses, which nobody can see. The sentence is true only
  if the slider moves in steps of 0.01, and even then the reader sees a line that touches 0 at 1.90. Safer: "It
  crosses 0 at odds of 1.90." UNSURE about the slider's step, so UNSURE whether the sentence is false as printed.
  The moral "needs nearly the full fair odds to grow at all" is loose, and it hides the better one. NEW. Computed:
  the edge itself lasts down to odds of 1/0.55 = 1.82. Between 1.82 and 1.90 you still have an edge and a stake of
  10% still loses, because it is past the brink (at 1.85 the best stake is 2.1% and the brink 4.1%). Plain form:
  "The coin is worth a bet down to odds of 1.82. A stake of 10% stops growing at 1.90. The cut does not have to
  take your whole edge to sink a stake that is too large."
- **Against the screenshots.** The tiles, the three groups of columns and "Play moves" match the opening lines.
  play-5.png shows a brink of 19.9% at odds of 2, which fits (computed: 19.87%). play-sweep.png shows Play moving
  *the chance, p* at toss 5. No step does that, so no screenshot shows step 4. In play-sweep.png the label "22
  above" runs into the tick "0.70".
- **Cut?** None. Step 1 is the weakest. Keep it, and give it its sentence.

---

## Step 4. Errors and conflicts

- **E1. Two cuts for one book.** "A book of 1.40 is a cut of 29%, and not of 40%" (Two ways to measure a cut)
  against "A book of 1.40 is a cut of 28%" (Inside the prices). 1 − 1/1.40 = 28.6%, so 29% from the printed
  number. A 28% needs a book under 1.395. Make both 29%, or print the book with three digits.

- **E2. Caption of tbl-ways.** "Three ways to take a cut of 5.4% out of the odds 1.95, 3.80 and 3.60". The book
  is 1.054. The cut, by the post's own formula, is 1 − 1/1.0538 = 5.1%. The caption mixes up the two measures
  that the post took a section to tell apart. Write "a cut of 5.1%" or "a book of 1.054".

- **E3. "the best one beats 'in proportion' by 0.0004".** From the printed table: Pinnacle 0.5854 − 0.5849 =
  0.0005, Bet365 0.5864 − 0.5857 = 0.0007. Neither row gives 0.0004. Write "by 0.0005 and by 0.0007", or "by less
  than 0.001".

- **E4. NEW. "In this race the three ways differ in the third digit."** Ada: 0.487 against 0.495. Byte: 0.250
  against 0.245. They differ in the second digit after the point, by up to 0.008. Write "by less than 0.01".

- **E5. "The longer the odds, the more it pays."** Tested on the post's numbers:
  - tbl-golf: less than 11 → 76¢, 11 to 26 → 90¢, 26 to 51 → 84¢. The shortest odds paid *more* of the cut than
    the next two classes. The post calls this table "the plainest case".
  - fig-who, left: 4%–7% → 80¢, 7%–10% → 77¢. 15%–20% → 86¢, 30%–45% → 83¢. Apart from the first bar, nine
    classes lie between 76¢ and 86¢.
  - The cut of the pool is 18.8%, so the average dollar brings back 81¢. "A single bet can pay much less than
    that": the best bar pays 14 cents against 18.8. In the pool that is "a little less".
  - Question 2 of the opening: "A dollar on an unlikely outcome pays far more than a dollar on a likely one." In
    the pool this holds only for horses under 1%.
  Honest form: "The longest odds pay by far the most. In between, the shares are uneven."

- **E6. The pool is called to witness for both sides.** Section 3: the pool shows the favourite–longshot bias
  (36¢). Section 4: in the pool "in proportion", which assumes no such bias, scores 2.0442 against the best
  2.0441, and Shin's method, which moves chance away from longshots, comes last. The page explains only Shin's
  last place. The likely reason is that horses under 1% are few and the other nine bars are nearly level. UNSURE
  about the reason. The conflict is on the page.

- **E7. The bold rule of "Taking the cut out again" is not what tbl-score shows.** "To take a small cut out,
  divide by the book. To take a large one out, move chance from the longshots to the favourites first."
  - Small cut (tennis, two rows): "divide by the book" is the *worst* of the three in both rows, by a little.
  - Large cut: Hong Kong's cut is 19%, which the post itself treats as large in the last section ("At 1.23 or
    1.40 you need to be right by a wide margin"). There "divide by the book" is within 0.0001 of the best, and
    the method built to move chance is last.
  - The rule rests on one row, golf: 43 tournaments, of which the post says "take the size of that number
    loosely". The size of the cut is also mixed up with the number of outcomes: tennis has 2, golf 134.
  What the table supports: "With a small cut the three ways hardly differ. In golf, with a large cut and many
  longshots, moving chance to the favourites did better. In the pool it did not."

- **E8. "A dollar on each of them brought back 8 cents" and "there was 1".** Correct as counts. But they are the
  section's strongest numbers and they are one winner. Computed: if 3.9 were the true mean, 1 or 0 winners has a
  chance of 9.9%. All classes above odds of 51 together: 10 winners against 17.3 promised, chance 4%. So the
  pattern stands when the long odds are pooled, and the single cell "8¢" is mostly luck. The sheet: "Before you
  blame the past, ask what luck alone would have done."

- **E9. "A dollar on the favourite of a race brought back 83 cents."** The figure sorts by the Market's chance
  and has no bar for "the favourite". 83¢ is the label of "30%–45%". The most likely class is 85¢. Either the
  sentence quotes a number that the figure does not show, or it calls the wrong bar "the favourite". UNSURE
  which. Fix: quote a bar by its name.

- **E10. Printed SD of $D$.** Variance 0.99, SD $0.99. See Step 2. Print $0.995.

- **E11. Printed $f^* = 5.5\%$ against +0.0493 and −0.0571.** See Step 2. Print 5.55%.

- **E12. NEW. tbl-ways, row "in proportion".** 0.487 + 0.250 + 0.264 = 1.001, and the Sum cell says 1.000. The
  other three rows add up. (Sheet: a printed sum must work out from its printed inputs.) Small.

- **E13. Text 1.055, table 1.05.** "1.055 at Bet365" in the text, "1.05" in the Book column of tbl-score. A
  reader rounds 1.055 to 1.06. Print three digits in the column.

- **E14. tbl-score, Bet365 row.** "the smallest of each row is bold": "By a power" **0.5857** is bold and "Shin's
  method" 0.5857 is not. To the reader they are equal. One more digit, or bold both.

- **E15. "the Market's chance" has two meanings.** It is defined as 1/odds, which adds up to the book. The axis
  of fig-who, "a Market's chance below 1%", "were given 0.8%" and the third column of tbl-golf all mean the
  *scaled* chance that adds up to 1. The text says "scaled" once in each place. The axis label does not.

- **E16. "Because the cut does not come out of your stake."** Read with the series' meaning of *stake* (the
  fraction $f$) the sentence says nothing. Read as "the dollars you bet" it is false as it stands: the cut is 4.5
  cents of each dollar bet. What is meant: next to the dollar the cut is small, next to the 10 cents of edge it
  is half. Say that.

- **E17. Lab step 4.** "below 0 for all odds under 1.91". The crossing is at 1.9003. See Step 3. UNSURE.

- **E18. Lab opening.** "the same lab with the random variables of @tbl-rv": six against two. "from the left end
  of its range": the screenshot starts at the slider's value. UNSURE on the second.

- **Headings.** Read alone they fit their sections, with two notes. "Two ways to measure a cut": the two ways are
  "the book" and "the cut", so the heading says "two ways to measure a cut: the book and the cut". "An unlikely
  outcome pays more of the cut" is right in the large and fails row by row (E5). "Taking the cut out again" is
  announced by none of the three questions of the opening.

- **Figure against caption.** The caption and both panels agree. The right panel agrees with the numbers in the
  text (19%, 4%, 1.9%, 0.6%). The cover says "The longer the odds, the more of the cut you pay" over bars that
  are level from 1% up (E5).

- **Worked example against conclusion.** tbl-growth supports its section. 72% = 1 − 0.0014/0.0050 holds. "Half
  the edge, about half the stake, about a quarter of the growth": computed 0.505 × 0.555 = 0.280, and the growth
  that is left is 28.0%. Holds.

---

## Step 5. The series' rules

- **A term from a later part.** "the prices of options on the S&P 500 fund of Parts 9 and 10" and "In Part 10 an
  option was the right to buy a piece of the stock fund". The companion's reader has read Parts 1 to 8. *Option*,
  *a piece of the fund* and *stocks (the fund)* are fixed in Parts 9 and 10.
- **NEW. "the gap" is taken.** Sheet, Part 5: *the gap* = Kelly's money divided by the gambler's. Here: "The gap
  between the two is the market maker's cut", "a gap of 5 cents", "the gap was 19% of the price", the axis "gap,
  % of the price", the caption. Eight uses. The post already has the trade's word, "the spread", in the opening
  and in the closer. Use it in the section and on the axis.
- **"stake" for the dollars.** "Because the cut does not come out of your stake" and "ask how large it is next to
  your edge, and not next to your stake". Sheet, Part 1: *stake* = the fraction $f$, *bet* = the dollars. Two
  lines on, "about half the stake" is the fraction again.
- **Other words for the cut after the first mention.** "In a pool with a takeout of 20%" and "After the takeout"
  (exercise 2 and its answer). "Spread." in the closer. The sheet names only "vig", but the rule is one word for
  one thing.
- **"longshot".** One word here, six times, never defined. CORRECTED count. The sheet has Part 10's *long shot*,
  two words.
- **Break-even chance.** Part 2 fixed *break-even chance* for 1/o. "you need more than $1/1.91 = 52.4\%$ before
  you bet at all" is that chance and does not use the word.
- **A random variable without a symbol in the body.** $D$ exists only in the box. The body has "a dollar brings
  back" (tbl-growth, tbl-golf, fig-who) in words only. $D$ in tbl-rv is $D_k$ in the lab. $L_n$ is used in the
  lab steps and is in no table of this post. Part 8's penalty is used in words without its $Q_k$.
- **A symbol without words.** $\mu(f^*)$ in tbl-rv. $\mu$ is not in the letters table and the body says only "the
  growth rate".
- **Letters.** $\beta$ Greek and fixed: right. $c$ and $o$ as the sheet has them. In the printed program `q` is a
  list of chances, `k` a power and `z` Shin's share. $q$ is the chance of tails and $k$ the number of a toss in
  the box below. Rename to `chances`, `power`, `share`. UNSURE: the sheet lists $\overline{d}$ as a statistic of
  another part, so a capital $D$ here may meet a small $d$ that is not its value.
- **Pattern of a section.** "Two ways to measure a cut" has no bold takeaway. "The commission of an exchange
  leans the same" comes after the bold takeaway of its section. "Taking the cut out again" shows three program
  cells that only build tables. The post changes its example in every section (sheet: "Keep one example through a
  whole part").
- Not found: "in the mean", a short bar, a capital for a fixed number, "typical", "cannot" for chance 0, "vig"
  after its first mention.

---

## Step 5b. The general case first

**Rows of the table.**

- Row 1 is already in letters.
- Row 2, the values. Simpler in letters, since $(o-1)f^* = po - 1$: the two factors are $po$ and $qo/(o-1)$. So
  $P(W_k = \log(po)) = p$ and $P(W_k = \log\frac{qo}{o-1}) = q$. At $o = 2$ these are the sheet's $2p$ and $2q$.
  Checked: p = 0.55, o = 1.91 gives 1.0505 and 0.9445. p = 0.3, o = 4 gives 1.2 and 0.9333. p = 0.7, o = 1.6
  gives 1.12 and 0.8.
- Row 2, mean. Only "$\mu(f^*)$". Formula: $\mu(f^*) = p\log(po) + q\log\dfrac{qo}{o-1}$. Checked on the same
  three coins against the direct sum (0.001404, 0.006401, 0.012387).
- Row 2, variance. Only a sentence. Formula: $pq\left[\log\dfrac{p(o-1)}{q}\right]^2$. Checked: 0.002800,
  0.013263, 0.023775. At $o = 2$ it is $pq\,[\log(p/q)]^2$.
- Row 2, SD. Only a sentence. Formula: $\sqrt{pq}\,\log\dfrac{p(o-1)}{q}$. The log is positive whenever
  $po > 1$, which is whenever there is a bet.

**In the body and the boxes.**

- "Put 52.6 cents on heads and 52.6 cents on tails." General: put $1/o_i$ dollars on outcome $i$. You get $1
  back whatever happens, and you have paid $\beta$. Checked on exercise 1: 0.556 at 1.80 and 0.476 at 2.10 both
  bring back $1, for $1.032.
- "The second pays 1.91 on either side … a book of $2/1.91 = 1.047$." General, for an even bet that pays $o$ on
  both sides: $\beta = 2/o$, and the cut is $1 - o/2$. Checked: o = 1.9 gives 5%, o = 1.91 gives 4.5%.
- "If a fifth of the pool is on a horse, each dollar on it brings back $0.825/0.2$ … the book comes out as
  $1/0.825$." General, in words: odds = (1 − the club's share) ÷ (the horse's share of the pool), book = 1 ÷ (1 −
  the club's share), and the cut is the club's share. Checked on exercise 2: 0.20 and 0.25 give odds of 3.2, a
  book of 1.25 and a cut of 20%.
- "Part 2 has the best stake, the edge divided by the profit on a winning dollar". General: $f^* = (po - 1)/(o -
  1)$. It stands only in a row heading of tbl-rv. Checked on exercise 4: 3.45% and 8%.
- "With the cut you need more than $1/1.91 = 52.4\%$ before you bet at all." General: you bet only when
  $p > 1/o$, the Market's chance.
- "Half the edge means about half the stake, and a bet of half the size on half the edge earns about a quarter of
  the growth." General: $\mu(f^*) \approx \tfrac12 f^* (po - 1)$ for a small edge. Checked: 0.00500 against
  0.00501 (p = 0.55, o = 2), 0.00140 against 0.00140 (o = 1.91), 0.0200 against 0.0201 (p = 0.6, o = 2), 0.0067
  against 0.0064 (p = 0.3, o = 4), 0.0120 against 0.0124 (p = 0.7, o = 1.6).
- "**Each of them is a coin with two values**, so its mean is the two values weighted by 0.55 and 0.45, and its
  standard deviation is the distance between the two values times $\sqrt{0.55 \times 0.45} = 0.497$." A rule for
  every coin in the numbers of one. General: weighted by $p$ and $q$, times $\sqrt{pq}$. Then "on the 55% coin,
  0.497".
- "growth and luck are level after about $(0.100/0.0050)^2 = 400$ tosses". General: after
  $n = (\operatorname{SD}[W_k]/\mu(f^*))^2$ tosses. Checked: 397 and 1,420.
- tbl-growth is the example that finds the rule, so its numbers may stay.
- The book, the cut, the exchange's odds and the average commission $c(1 - 1/o)$ are already in letters.

---

## Step 6. Verdict

**The five places that most need work, worst first.**

1. **"Taking the cut out again", from "In this race the three ways differ" to the bold rule.** The rule is not
   what the table shows (E7). The pool contradicts the section before (E6). "0.0004" and "the third digit" are
   not in the tables (E3, E4). The caption has the wrong measure (E2). The reader is never told why they want
   this.
   Fix: (a) Open with the use: "The last post compared your chances with the Market's. For that you need the
   Market's chances without the cut." (b) Hide the three cells that only build tables. (c) Split the long
   paragraph in three: what the toy race shows, how to mark the ways (Part 8), the table. (d) Replace the bold
   rule by: "With a small cut the three ways hardly differ. With a large cut and many longshots, as in golf, move
   chance to the favourites. In a pool, dividing by the book was good enough." (e) Say in one sentence why the
   pool does not mind, once the author has checked the reason.

2. **"An unlikely outcome pays more of the cut": the benchmark is missing and the takeaway says too much.**
   Fix: draw a second line in the left panel at 81¢, with the label "every horse pays the same share". Add a last
   row to tbl-golf: "what the cut alone would leave, 71¢". Change "A dollar on the favourite of a race brought
   back 83 cents" to a bar that the figure has. Change the bold line to: "The cut is a number for the whole
   market. The longest odds pay far more than that. The shortest pay a little less." After "there was 1" add:
   "One winner is not much to go on. But all the players at odds over 51 together had 10 winners where the odds
   promised 17."

3. **"Between two prices".** Written for a reader of Part 10, read by a reader of Part 8, with a word that Part 5
   owns.
   Fix: cut it to the idea. "A market maker sells at one price and buys back at a lower one. The difference is
   the spread, and it is the cut. If you buy at $8.89 and sell at once, you get 5 cents less. That is 0.6% of the
   price." Say what an option is for this page in one sentence: "a bet that the fund ends the month above a fixed
   price". Drop "as likely as not to pay" from the main line, or move the options into a closed box and keep
   three places in the open.

4. **"Why so much?"** The key step of the last section is asserted, and "stake" changes its meaning inside it.
   Fix: put the two formulas in letters above tbl-growth. Then: "The cut is 4.5 cents of each dollar that you
   bet. Your edge was only 10 cents of that dollar. So the cut takes half of your edge. At the best stake the
   growth rate is about half of the stake times the edge. The stake is the edge divided by the profit, so it
   halves too. A half times a half is a quarter." Bold line: "The cut comes out of your edge. So ask how large it
   is next to your edge, and not next to the dollar that you bet."

5. **The table of random variables, its two bullets, and the lab's four steps.**
   Fix: give row 2 its formulas ($\log(po)$, $\log\frac{qo}{o-1}$, and the three of Step 5b). That also cures the
   one-word lines of the rendered table. Print $0.995 and 5.55%. Say "natural log". Write the first bullet in
   $p$, $q$ and $\sqrt{pq}$. Add to the second bullet: "After $n$ tosses the growth is $n$ times the mean and the
   luck is $\sqrt{n}$ times the standard deviation." Name $D$ once in the body, at tbl-growth. In the lab, give
   steps 1 and 3 one sentence of moral each, and end step 4 with "It crosses 0 at odds of 1.90", followed by the
   point about the edge that lasts to 1.82.

Also quick: make the two "book of 1.40" sentences agree (29%), write "All the bets on which horse will win go
into one pool", and use one coin (1.9 or 1.91) at both ends of the post.

**Ratings for this reader.**

- Clarity of the ideas: 6
- Ease of reading: 6
- Wish to read the next part: 6
