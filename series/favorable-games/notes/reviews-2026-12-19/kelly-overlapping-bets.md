# Review: "Bets That Overlap" (kelly-overlapping-bets)

Read: `page.md` whole, `cover.png`, `fig-hold.png`, `fig-harville.png`, `tbl-rv.png`,
`play-5.png`, `play-sweep.png`, `../sheet.md`. Nothing else of the repository.

Scripts of this review, in the review folder under `work/`: `r2_toy.py`, `r2_comm.py`,
`r2_lab.py`. A report from an earlier run stood at this path. It was not used. A copy is in
`work/previous-report.kelly-overlapping-bets.md`.

**Reproduced exactly:** the six chances of @tbl-orders, 0.675, 1.08, 1.14. Both rows of
@tbl-best (4.2 / 6.5 / 89.3 / 0.0040 and 2.4 / 3.7 / 10.1 / 83.9 / 0.0064). The six bars of
@fig-hold (one rounding, see E7). The five "worth" numbers 1.000, 1.000, 0.806, 1.000, 1.000.
The book 1.011, the shorter odds 1.912 / 4.04 / 3.66, all three rows of @tbl-commission,
the 9.2 and 10.0 cents, 0.0094. The books 1.22, 3.69, 1.23, the cut of 18 cents, the sure
dollar at $1.22 (a linear program over the 105 outcomes and the fourteen bets gives 1.2209,
with win bets only). 0.56 (plain normalised chances and Harville's rule give 0.555), 1.06,
7.2% and 0.0023 (one bet at chance 0.56 and odds 1.9), 0.53, 1.01. All four answers of
"Try it yourself". Every mean, variance and standard deviation of @tbl-rv, and the $1.90.

**Could not check:** 1,391 races, 17,180 runners, 67% and 59%, 52% and 49%, 84 cents. They
need the data.

---

## Step 1. The reader's audit

Order of the page. Labels and severities as the brief defines them.

1. "*Many Horses, One Wallet* had a rule for a race with many" · WORD · 1.
   The rule of the reserve is named and not recalled. One line would do: keep a reserve in
   your pocket, and stake on every horse that is let in. The rule comes back three times in
   the commission section.

2. "A betting exchange charges a commission on what you win" · WORD · 2.
   "a market" (small m: the bets on one question in one race) arrives here without a
   definition. The reader knows only "the Market" of Part 8 (capital M: the crowd behind the
   odds). Both are used later, two paragraphs apart: "The Market's chances add up to 1.011"
   and "all your bets in this market", "two markets". Only a capital letter tells them apart.

3. "Where do the chances of the orders come from? Here" · STEP · 1.
   In "0.3/0.5 = 0.6" the divisor 0.5 is 0.3 + 0.2. It is also Ada's own chance. A reader can
   take it for either. A second order with other numbers removes the doubt:
   Byte, then Ada: 0.3 × 0.5/0.7 = 0.2143.

4. "This idea is called **Harville's rule**" · STEP · 1.
   No rule in letters follows the worked case. The pattern asks for one. See Step 5b.

5. The code cell above @tbl-orders, "rows = [" · WHY · 2.
   The page shows the code that prints three tables. It uses `orders`, `toy`, `byte_place`,
   `WIN_ODDS`, `wins_only`, `stakes`, `race`, which are defined nowhere on the page. The one
   program that the post is about, `best_split`, is never shown. This reader is at home in
   Python and will look for it.

6. "The table is all that we need. Choose a stake" · STEP · 2.
   The recipe "your pocket, plus what your bets pay in that row" is never done for one row.
   The reader cannot check a single bar of @fig-hold or the 0.0064.

7. "**the growth rate of a split is the mean of the**" · STEP · 2, and SYMBOL · 1.
   Rule in words only. No formula with the symbols named, no check with numbers, although
   the series' pattern has both. And "log": this reader thinks of base 2. With base 2 the
   0.0064 would be 0.0092. Say "the natural log, as in Part 1".

8. "There is no short formula for the best split any" · CROWDED · 2.
   Four ideas in one paragraph: no formula. A hill with one top (why only one? the reader has
   not met concave functions, and "as it was in Part 2" is the whole reason given). A program
   climbs it (which one, and how?). Breiman's paper is about this game.

9. @tbl-best, "| Only win bets | 4.2% | 6.5%" · WHY · 1.
   0.0040 and 0.0064 are bare numbers. A reminder of what they mean would help: about 0.64%
   a race, so a doubling takes about 108 races and not 175.

10. "The two bets on Byte do different jobs. The place" · STEP · 2, CROWDED · 1.
    The paragraph before asked: the win bet brings back 1.14 and the place bet 1.08, so why
    not all on the win bet? The answer given is "it pays in four orders, so it carries most of
    the money". That does not follow. The reason is the risk: alone, the best stake on the
    place bet is 0.08/0.60 = 13.3%, and on the win bet 0.14/2.80 = 5.0% (both confirmed by
    the optimiser). The same paragraph also explains the win bet and the bet on Ada. Three
    bets in one paragraph.

11. "**Overlapping bets are not rivals. Each one pays in**" · STEP · 1.
    "every bet whose rows are worth it" says nothing until the next paragraph defines
    "worth". As a takeaway it is circular.

12. "One thing does survive from *Many Horses, One Wallet*" · LOST · 2.
    It leans on a closed box of another post. "Worth exactly one cent per cent" has to be
    read twice. The next line gives a worth for the pocket (the fifth 1.000), and the worth of
    the pocket was never defined. This is side material, and the pattern puts side material
    in a closed box.

13. "The post [Where the Cut Hides]" (first paragraph of the commission section) · WHY · 2,
    CROWDED · 1.
    The place bet vanishes ("there are only win bets") and a third set of odds arrives. In a
    post called "Bets That Overlap" the reader cannot see why a section without overlapping
    bets is here. The link comes only in the last paragraph of the section. Also "close to
    fair" comes before the number that shows it, and the sum 1.011 is not called the book,
    although the next section calls the same thing "a book".

14. The folded code "The best split under the two kinds of commission" · LOST · 1.
    SLSQP, a slack constraint and "the commission base w_i >= max(net_i, 0)" are beyond this
    reader, with no comment that says why the extra unknowns are there. It is folded, so 1.

15. "**On what you win in the market as a whole.**" · WORD · 1.
    "it adds up all your bets" means: what they won and what they lost. "Net" is used in the
    takeaway and "nets" in the catch, neither defined. One line: your net winnings are what
    you won minus what you lost in that market.

16. "Charged on every bet, the commission more than halves" · STEP · 1.
    The paragraph explains why the market charge leaves the insurance alone. It does not say
    why the charge on every bet halves it (Ada's dollar falls from 98 cents to 95.6 cents).

17. "This is why the title of this section says" · WORD · 2, CROWDED · 1.
    "your whole position" is a finance word. "Non-linear" is named and never used again. The
    useful sentence is the last one (0.0094 against 0.0103), and it is buried.

18. "On September 3, 2017, seven horses ran in the" · WORD · 1.
    "The collection" comes cold, here and again four paragraphs on.

19. "Three horses place in every race. So the Market's" · CROWDED · 2, LOST · 2.
    Six ideas: the Market's chance for a place is 1/odds (not said), they should add up to 3,
    divide by 3 for a book, "pool" (never explained, the toy race had a bookmaker), the cut,
    and then "the two together leave no gap". That last sentence states the result of a
    linear program in one line. The reader does not know what a gap would be or why it
    matters.

20. "Now do what the first section did. The list" · STEP · 1.
    "Harville's rule for second and third place": the rule was shown for second place only.
    "The bias towards longshots" is recalled by name only.

21. "We gave it the Market's own chances, and both" · STEP · 2.
    "So it should keep everything" does not follow for this reader. This post has just shown
    a bet that brings back 97.5 cents (Ada) getting a stake. The missing link: with no
    favourable bet there is nothing to insure. And the premise is loose, see E4.

22. "We can check it. The collection has 1,391 races" · STEP · 1.
    It does not say which win chances feed the rule for the 17,180 runners.

23. "The rule is too kind to the good horses. The" · CROWDED · 2.
    Five numbers and three claims. The favourite's 67% and 59% are not a dot of the figure.
    The 84 cents has no comparison beside it.

24. "Correct Fabulous One's chance by that ratio, and it" · LOST · 2.
    "Nothing is left of the edge worth a bet of that size" has to be read twice. One line
    earlier a dollar on such horses brought back 84 cents, and now this dollar brings back
    1.01. Nobody says why (this horse's odds of 1.9 are longer than the group's, about
    0.84/0.49 = 1.7).

25. "This is the lesson of Part 9 in a new place." · WORD · 2.
    The reader of a companion post has read Parts 1 to 8. The next sentence explains a lesson
    that they have not had.

26. Answer 2, "(It could still earn a place in a split" · WORD · 1.
    "A place" is this post's word for a bet. Here it means a seat. (The claim is true: at
    2.00 the program puts 16.5% on Cobol to place, and the growth rate rises to 0.0104.)

27. Answer 3, "Your bet on Byte wins $10 × 3.20" · STEP · 1.
    3.20 is 4.20 − 1. Not said. The same for 0.96 in answer 4.

28. Box opening, "As in Part 1, a distribution lists the values" · SYMBOL · 2.
    Five symbols appear here for the first time: $(I_1, I_2, I_3)$, $D_{\text{win}}$,
    $D_{\text{place}}$, $V$, $W$. The body never used one of them. "The invented race" is
    also a new name for the race of Ada, Byte and Cobol.

29. Bullet "**The two bets on Byte are far from independent.**" · STEP · 1.
    The $1.90 comes from nowhere. Show it: $\sqrt{3.03 + 0.56} = 1.90$.

30. Lab opening, "[Part 1 of the series] has a lab that plays" · CROWDED · 2.
    Seven sentences of interface before the reader may press anything. The text under the
    lab says the same again.

31. Lab step 4, "**Set the place stake back to 11%, and let Play**" · WHY · 2.
    Three numbers and no moral. See Step 3.

32. Letters table, "$o$ | odds: what a winning dollar brings back" · SYMBOL · 2.
    One letter with two values on one line (3.80 and 1.60). $v$, the chances, the stakes and
    the pocket have no entry. The cell of $D$ is empty.

No entry of severity 3. The post never loses this reader for good. It loses them for a
paragraph at a time, at entries 10, 12, 19, 21 and 24.

---

## Step 2. The table of random variables

All numbers reproduce. In every row the variance is the square of the standard deviation
within rounding (1.7414² = 3.0324, 0.7494² = 0.5616, 2.1862² = 4.7796, 0.11065² = 0.012244,
0.11207² = 0.012559).

**Row 1, $(I_1, I_2, I_3)$, the order of arrival.**
- Symbol in the body: no. The body says "orders of arrival" and never writes $I$.
- Equation: in words only. Correct, and the six chances add up to 1.
- The example "0.5 × 0.3/0.5 = 0.3" misleads. The two 0.5 look as if they cancel, and the
  second one looks like Ada's chance. It is 1 − 0.5, the chance of "the two that are left".
  Use an order where the numbers differ: Byte, Ada, Cobol: 0.3 × 0.5/0.7 = 0.2143.
- Mean, variance, SD: empty. Right, an order is not a number. Say so in the box
  ("an order is not a number, so it has no mean"), or the reader thinks the cells were
  forgotten.

**Row 2, $D_{\text{win}}$.** Mean 1.14, variance 3.0324, SD 1.7414. All correct. Chances add
up to 1. Symbol in the body: no ("what a dollar on each bet brings back", in words). The
mean agrees with the body's 0.3 × 3.80 = 1.14. Mean, variance and SD are numbers only.

**Row 3, $D_{\text{place}}$.** Mean 1.08, variance 0.5616, SD 0.7494. All correct. Agrees
with the body's 0.675 × 1.60 = 1.08. Numbers only. The letter $o$ is 3.80 in row 2 and 1.60
here.

**Row 4, $D_{\text{win}} + D_{\text{place}}$.** Chances 0.3 + 0.375 + 0.325 = 1. Mean 2.22,
variance 4.7796, SD 2.1862. All correct. The general case is in words ("both odds added
up") because $o$ cannot name two odds. Numbers only in the last three columns.

**Row 5, $V$.** Mean 1.0126, variance 0.012244, SD 0.11065. All correct for the split of
@tbl-best. "Your pocket and your bets add up to $v$" should be "your pocket and what your
bets pay add up to $v$": "your bets" reads as the stakes. Two orders share the value 1.14,
and the second line of the cell handles that correctly. The body never mentions the mean
1.013.

**Row 6, $W = \log V$.** Mean 0.006367, variance 0.012559, SD 0.11207. All correct. Agrees
with the body's growth rate 0.0064. Base of the log not stated.

**Against the box's own opening.** "Each row gives the general case first, and under it the
numbers of the invented race" is not true of the columns for the mean, the variance and the
standard deviation. Every one of the fifteen filled cells is a number alone. See Step 5b for
the formulas.

**tbl-rv.png.**
- The first column is too narrow. "$D_{\text{win}} + D_{\text{place}}$, a dollar on each"
  breaks inside the formula: "$D_{\text{win}}$" on one line, "$+ D_{\text{place}}$, a" on the
  next.
- The labels of rows 2 and 3 run to six lines of two or three words each.
- Row 1 breaks as "= 0.3. All / six are in Table 1".
- Row 4 is seven lines tall, the tallest of the table.
- Nothing is unreadable. Wider dashes under the first column would cure the first three.

---

## Step 3. The lab box

**Opening lines.** Too long before the first action (audit 30). Three things are wrong or
unsaid in them:

- "This is the same lab with the random variables of @tbl-rv." It is not the same list. The
  lab has no row for the order. It has two rows that the table lacks, $L_n$ and $S_n$. Steps
  3 and 4 are about $L_n$, the total growth, which this post never names.
- The rows $V$ and $W$ of the lab show other numbers than the table: 1.012, 0.012, 0.109 and
  0.00619, 0.0123, 0.111 in play-5.png, against 1.013, 0.0122, 0.111 and 0.0064, 0.0126,
  0.112 in @tbl-rv. The cause is that the lab has no bet on Ada. The box says that the lab
  has two bets. It does not say that the two rows differ from the table for that reason.
- "If these two are the only bets that you make, this is the best split." True to the half
  percent of the sliders: on that grid 2.5% and 11% is the best point (0.006189). The exact
  best split of the two bets is 2.7% and 10.6% (0.006195). Write "the best split that the
  sliders allow", or "close to the best split".

**Step 1.** Says what to do. Does not say where to look: the tile "Your race just now" and
the column "its value now" of the first two rows. No reason given, but it sets up step 2.
Agrees with play-5.png: after five steps the fortune is $0.64, and
0.865 × 0.865 × 0.865 × 1.136 × 0.865 = 0.636.

**Step 2.** The best step. Do, look and why are all there, and the numbers match the lab
(3.032, 0.562, 4.78). It should name the column: there are two columns of variances, "what
the formulas say" and "the hundred gamblers". It repeats the first bullet under the table
almost word for word. Keep one of the two.

**Step 3.** Do and look are there. The why is missing. 24.5% is the brink of Part 1 for the
place stake, and the step does not use the word. One sentence: "Past the top you bet more
and grow less. Past 24.5%, the brink, you shrink." The step does not say that the picture
must draw $L_n$ (it does by default, unless the reader clicked a row in step 2).

**Step 4. Rewrite or cut.**
- It conflicts with the post. The lab takes the commission "from what you win in a race as a
  whole: your winnings minus your stakes" (text under the lab), so it sets the win bet
  against the place bet. The post has just said: "Bets to win and bets to place are two
  markets, and each is charged on its own. So a win bet that insures a place bet gets no
  relief." When Byte is second, the lab charges 5% of 6.6 − 2.5 = 4.1 cents. An exchange
  would charge 5% of 6.6 cents.
- It puts an exchange's commission on a bookmaker's odds (3.80 and 1.60).
- It has no moral. The lesson of the commission section is that the way of charging changes
  the best split. The lab cannot show that. What the numbers do support is: "A commission of
  5% takes four tenths of your growth (0.62 to 0.36). At 13% the edge is gone."
- If the step stays, add that moral, and say in one clause that the lab charges both bets as
  one market, which a real exchange does not.

**In the lab's own text (both screenshots):** "Moving a slider keeps the coins." There are no
coins here. It is left over from Part 1's lab. "Keeps the races."

---

## Step 4. Errors and conflicts

**E1. The lab's commission against "There is a catch."** A contradiction. See Step 3, step 4.

**E2. "Each row gives the general case first"** (box opening). False for the last three
columns and for row 4. See Step 2 and Step 5b.

**E3. "This is the same lab with the random variables of @tbl-rv."** Other rows, and other
numbers in the rows $V$ and $W$. See Step 3.

**E4. "We gave it the Market's own chances, and both pools take a cut".** Misleading. The
program did not get the Market's own chances. It got win chances that were corrected for
the bias, and place chances from Harville's rule. The Market's own chance for Fabulous One
to place is on the page two paragraphs up: (1/1.9)/1.23 = 0.43. Harville's rule says 0.56.
That one comparison is the whole section, and the post never makes it. "Nobody has checked
it" is also too strong: the place pool has, with money.
Fix: "We gave it the Market's chances for a win. A dollar on any horse to win then brings
back about 82 cents. So nothing should be worth a bet." Then, after the 0.56: "The place
pool itself gives this horse 1/1.9, divided by its book of 1.23. That is 0.43. Harville's
rule says 0.56. One of the two is wrong."

**E5. "A dollar on each of them to place brought back 84 cents" against "A dollar then
brings back 1.01".** An unexplained clash one line apart. And "nothing is left of the edge"
overstates. At 0.53 the edge is 0.7 cents and Kelly's stake is 0.007/0.9 = 0.8%. From the
unrounded 0.56 × 49/52 = 0.528 the dollar brings back 1.003, so "1.01" holds only from the
printed 0.53.
Fix: "Its chance is then 0.53, and a dollar brings back 1.01. The program would now stake
under 1%, and not 7.2%."

**E6. "The favourite of a race gets a chance of 67% to place on average, and it placed
59%".** @fig-harville has no such point. Its dots are groups by chance. The nearest ones
are at about (0.68, 0.61) and (0.86, 0.76). The text quotes numbers that the picture does
not show. Either quote a dot ("horses with a chance near 0.68 by the rule placed 61% of the
time") or mark the favourites in the figure. The figure also shows the opposite error for
weak horses (the three dots left of 0.2 are above the line). The text is silent on it.

**E7. @fig-hold, the bar "$0.88".** From the printed stakes: 0.839 + 0.024 × 1.95 = 0.886,
which a reader rounds to $0.89. The exact value is 0.88498. A printed sum must work out from
its printed inputs. Three decimals on the bars, or one more digit in @tbl-best.

**E8. "Where they are wrong, it bets."** Only where they are too high. Where a chance is
too low, the program just stays away. "Where a chance is too high, it bets."

**E9. Heading "A commission on what you win together" against its section.** The heading is
right for the section. The section is odd for the post: it has no overlapping bets, and its
last paragraph says that the overlapping bets of this post (win and place) get no relief.
Read alone, the three headings promise "two bets on one horse", then a commission on them,
then a real race. The second promise is not kept. Say so at the top of the section: "Here
two bets meet in another way. Not in when they pay, but in how they are charged."

**E10. "so it carries most of the money"** (in "The two bets on Byte do different jobs").
The reason given does not support the conclusion. See audit 10.

**E11. "So it should keep everything."** Does not follow from what this post taught. See
audit 21.

**E12. Lab text: "Moving a slider keeps the coins."** See Step 3.

**Tested and found right:** "more than halves the insurance" (9.5% to 4.4% is a factor
0.46). "The insurance stays where it was" (9.5% to 9.6%). "Together that is a loss"
(9.2 − 10.0 = −0.8 cents). "Both pools take about the same cut" (18.1 and 18.8 cents). "The
cheapest way ... costs $1.22" (1.2209, with win bets only). "Byte places in four of the six
rows." The caption of @tbl-orders. "In one of them Byte has lost both bets." "It could
still earn a place in a split" (it does, with 16.5%). The closer has eleven words.

**UNSURE.** "a hill with one top, as it was in Part 2": the sheet lists *hill* and *top*
under Part 9. If Part 2 did not use the picture of a hill, the reference is wrong and the
words come from a later part. I could not read Part 2.

---

## Step 5. The series' rules

1. **A later part.** "This is the lesson of Part 9 in a new place. There the danger was an
   edge that you had measured badly." The reader has read Parts 1 to 8.
2. **"market" against "the Market".** "what you win in a market *as a whole*", "all your
   bets in this market", "two markets", against Part 8's "The Market's chances add up to
   1.011". Two meanings, one word.
3. **"insurance" against "hedge".** The sheet gives the companion posts the word *hedge*
   and gives *insurance* to Part 10 (options). The post writes "the insurance of *Many
   Horses, One Wallet*", "the insurance again", "halves the insurance", and never "hedge".
   UNSURE which word *Many Horses* used. One of the sheet and the post is out of date.
4. **"longshots".** "corrected for the bias towards longshots". The sheet's form is *long
   shot*, two words, and it is fixed in Part 10.
5. **"hill", "top".** "the growth rate is a hill with one top", "At the top of the hill".
   Part 9 words on the sheet. UNSURE, see Step 4.
6. **"bet" for a stake.** "the edge worth a bet of that size" (the size is 7.2%, a stake).
   "the small bet on Ada" (2.4%).
7. **"spread" for the standard deviation.** "two independent bets with these spreads", "the
   mean and the spread of any mix". The series says *the usual distance*, or *give or take*.
8. **"the book".** The sum 1.011 is not called the book. The next section says "a book of
   1.23" for a sum divided by 3. The sheet's $\beta$ is never written.
9. **Random variables without a symbol in the body.** All five symbols of @tbl-rv exist
   only in the box. In the body they are words ("what a dollar on each bet brings back",
   "your factor for that order").
10. **The letters for horses.** The sheet fixes $p_i$, $o_i$, $f_i$ and the reserve $b$.
    The post uses none of them. A stake, the pocket and a horse's chance have no letter
    anywhere, which is why the rule of the growth rate cannot be written down.
11. **$o$ with two values.** Rows 2 and 3 of @tbl-rv, and the letters table.
12. **"log".** The sheet's Part 1 has $W_k = \ln V_k$. This post writes $\log$ throughout
    and never says which log. UNSURE what Part 1 prints.
13. **The pattern of a section.** "Formula with every symbol named → check with numbers" is
    missing for the one rule that the post is built on, the growth rate of a split.
14. **Side material in a closed box.** The paragraph on "one more cent" is side material
    and stands open.

No capital letter for a fixed number, no short bar, no "in the mean", no capital mu.

---

## Step 5b. The general case first

Letters used below: $p_1$, $p_2$ are the chances that Byte is first and second.
$o_{\text{win}}$, $o_{\text{place}}$ are the two odds. Each form was tried on the post's
race and on a second case ($p_1 = 0.2$, $p_2 = 0.3$, $o_{\text{win}} = 4$,
$o_{\text{place}} = 2$).

**Rows of the table**

- Row 1: words only. $P\bigl((I_1, I_2, I_3) = (i, j, k)\bigr) = p_i \times \dfrac{p_j}{1 - p_i}$,
  with $p_i$ the chance that horse $i$ wins. Check: Byte, Ada: 0.3 × 0.5/0.7 = 0.2143.
- Row 2: $\mathbb{E} = p_1 o_{\text{win}}$, $\operatorname{Var} = o_{\text{win}}^2\, p_1 (1 - p_1)$,
  $\operatorname{SD} = o_{\text{win}} \sqrt{p_1 (1 - p_1)}$. Check: 1.14, 3.0324, 1.7414.
- Row 3: the same with the chance $p_1 + p_2$ and the odds $o_{\text{place}}$. Check: 1.08,
  0.5616, 0.7494.
- Row 4: values $o_{\text{win}} + o_{\text{place}}$, $o_{\text{place}}$, 0 with chances
  $p_1$, $p_2$, $1 - p_1 - p_2$.
  $\mathbb{E} = p_1 o_{\text{win}} + (p_1 + p_2)\, o_{\text{place}}$.
  $\operatorname{Var} = \operatorname{Var}[D_{\text{win}}] + \operatorname{Var}[D_{\text{place}}] + 2\, o_{\text{win}} o_{\text{place}}\, p_1 (1 - p_1 - p_2)$.
  Check: 3.0324 + 0.5616 + 1.1856 = 4.7796. Second case: 2.56 + 1 + 1.6 = 5.16, and directly
  8.4 − 1.8² = 5.16. The third term is exactly what step 2 of the lab talks about, and the
  table could show it.
- Row 5: $\mathbb{E}[V] = \sum_{\text{orders}} P(\text{order})\, v(\text{order})$ and
  $\operatorname{Var}[V] = \sum P(\text{order})\, v(\text{order})^2 - \mathbb{E}[V]^2$. Sums of
  six terms, but in letters.
- Row 6: $\mathbb{E}[W] = \sum_{\text{orders}} P(\text{order}) \log v(\text{order})$, the
  growth rate. This is the formula that the body lacks.

**In the body**

- "So a dollar on Byte to place brings back 0.675 × 1.60 = 1.08 dollars on average": a
  dollar brings back chance times odds, $p\,o$, and the edge is $p\,o - 1$ (Part 2). Then
  the numbers.
- Harville's rule: only the worked case and "in proportion". General form as in row 1.
- The growth rate: only words. With the sheet's letters, the reserve $b$ and the stakes
  $f_j$: what you hold in an order is $b$ plus $f_j o_j$ for every bet $j$ that pays in it.
  The growth rate is the sum over the orders of the chance times the log of that.
- "what one more cent on a bet is worth": only words.
  $\sum_{\text{orders where bet } j \text{ pays}} P(\text{order})\, o_j / v(\text{order})$. It
  is 1 for a bet that you hold and less for one that you leave. Check, Cobol to win:
  0.125 × 3.60/0.839 + 0.075 × 3.60/1.000 = 0.806. The pocket is the same sum with 1 in
  place of the odds, over all orders: 1.000.
- "If the sum is a win, it takes 5% of the sum": the commission is $c$ times the net
  winnings if they are above 0, and nothing otherwise. Check: exercise 3 gives
  0.05 × 22 = 1.10, exercise 4 gives 0.
- "the Market's chances for a place should add up to 3": with $m$ places they add up to
  $m$, and the book is the sum divided by $m$. Check on the invented race: Harville's
  chances to place are 0.839 + 0.675 + 0.486 = 2.
- "the $1.90 that two independent bets with these spreads would have":
  $\sqrt{\operatorname{Var}[D_{\text{win}}] + \operatorname{Var}[D_{\text{place}}]}$, then
  $\sqrt{3.03 + 0.56} = 1.90$.
- Stated well, letters first: "odds of $o$ become $1 + (1 - c)(o - 1)$. Here that is 1.912,
  4.04 and 3.66".

---

## Step 6. Verdict

### The five places that most need work, worst first

**1. The rule of the growth rate is never written and never checked** ("The table is all
that we need" to "There is no short formula"). The whole post rests on it.
- After @tbl-best, work one row: "Take the first order, Ada, Byte, Cobol. You kept 0.839.
  Ada pays 0.024 × 1.95 = 0.047. The place bet pays 0.101 × 1.60 = 0.162. You hold 1.047."
- Then a small table of the six rows: chance, what you hold (three decimals), its natural
  log, chance times log. The last column adds up to 0.0064.
- Then the rule in letters (Step 5b).
- Show the dozen lines of `best_split`, or say in one sentence what it does: "It tries
  splits, and keeps moving towards a higher growth rate until no step helps." Hide the three
  cells that only print tables.
- Split the paragraph "There is no short formula" in two. Move Breiman's sentence to the
  end of the section.

**2. Why the bet with the smaller edge gets the bigger stake** ("The two bets on Byte do
different jobs"). Answer the question that the post itself asked. Proposed wording:
"The win bet has the better edge, and still gets less money. Why? It loses seven times in
ten. The place bet loses only one time in three. Alone, the best stake on the place bet
would be 13%, and on the win bet 5%." Then the top-up sentence. Give Ada a paragraph of
her own. Move the paragraph on "one more cent" into a closed box, with the sum for Cobol in
it.

**3. The set-up of the real race** ("Three horses place in every race" and "We gave it the
Market's own chances").
- Say that the Market's chance is 1 divided by the odds, and what a pool is, in one clause
  each.
- Cut "And the two together leave no gap ... costs $1.22." Nothing later needs it.
- Replace the false premise as in E4, and add the comparison 0.43 against 0.56. It makes
  the point before any figure does.

**4. The end of the check** ("The rule is too kind" and "Correct Fabulous One's chance").
- Quote numbers that are dots of the figure, or mark the favourites in it.
- Drop the 84 cents, or explain it in one sentence ("most of these horses had shorter odds
  than 1.9").
- Rewrite the tangle as in E5.
- Cut the two sentences on Part 9.

**5. The lab's step 4 and the two markets.**
- Rewrite or cut step 4 (Step 3).
- Say why the lab's $V$ and $W$ differ from the table.
- Fix "keeps the coins".
- At the first use, define a market in the exchange's sense, so that it cannot be taken
  for the Market of Part 8.
- At the top of the commission section, say why a section without overlapping bets is in
  this post.

**Also, for the table:** give the two odds their own letters, put the formulas of Step 5b in
the last three columns, change the example of row 1, and widen the first column.

### Ratings for this reader

- Clarity of the ideas: **6**. The three ideas are clear. The rule under them is asserted,
  not shown.
- Ease of reading: **7**. Short sentences and plain words. Five paragraphs carry too much.
- Wish to read the next part: **6**. The real race pulls. Its ending is muddled.
