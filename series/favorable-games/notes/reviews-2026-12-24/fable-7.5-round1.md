# Reader report: Part 7.5, "Breiman's Last Theorem" (page 5 of 6)

Read as the second-year student of the brief. Files read: `page.md`, `cover.png`,
`fig-gap.png`, `fig-between.png`, `lab-1.png`, and nothing else. I recomputed the page's
numbers with two scripts in `scratch-after/` (`check.py`, `stop.py`).

Severity: 1 = a small bump, 2 = slows down and rereads, 3 = stops understanding.

## The two places asked for

**The first stumble.** The recap box, third bullet: "**Kelly** stakes 20% of their money
on every toss, so a head multiplies it by 1.2 and a tail by 0.8. They have an allowance
too." The sentence that makes this true is missing: Kelly's money at the bell depends only
on *how many* tails there were, so there is a largest number of tails with which Kelly
still has $1,000. Without it "an allowance too" is an assertion, and it collides with the
one thing I kept from 7.4, "Kelly has a little of every ticket and no full one". If Kelly
holds no full ticket, how can Kelly have an allowance? The whole page stands on Kelly's
allowance, so this bump costs more than its size.

The first stumble in the running text is two paragraphs later: "Take a game with three
tosses first, and compare the two chances from a few starts." (entry 4 below).

**Where this reader most likely stops.** "*Why are there so few numbers between the two
allowances?* Because a few tails are worth a lot of money." By here the claim is already
shown by the table, this is the third question-paragraph in a row, and it is the first one
that I cannot follow: "even where Kelly would need a hundred times as much money" comes
from nowhere, and the paragraph sends me to a closed box whose second paragraph is the
densest on the page. A reader who clicks that box stops inside it, at "Kelly buys a little
of every ticket, in proportion to its chance". A reader who doesn't click skims from here
to the three sentences at the end.

## Step 1. The audit

1. "*Before a deadline the best bets ignore the coin, and Kelly's stake is nothing but the
   coin.*" — LOST, 1. "Nothing but the coin" has to be decoded as "depends only on the
   coin's chance of heads"; it is the first sentence of the page.

2. Cover picture ("the best chance minus Kelly's chance, from the worst start for Kelly")
   — WHY, 1. It uses "the largest difference" and "the worst start" before either is
   explained, and it is the same chart as Figure 1, so I see the chart twice and understand
   it only the second time.

3. "- **Kelly** stakes 20% of their money on every toss…" — STEP, 2. See "the first
   stumble" above. Also "43 tails, where the best plan is allowed 49" is taken on trust.

4. "Take a game with three tosses first, and compare the two chances from a few starts."
   — CROWDED and STEP, 2. Seven numbers in six sentences and none is worked. $300 is 2.4
   tickets, and nothing says what the spare $50 does (I had to recall that only whole
   tickets count: HHH and one ticket with one tail, 21.6 + 14.4 = 36). For $500 only the
   difference is given; the two chances (64.8% and 0) appear only in a closed box near the
   end. The number 64.8 appears twice with two meanings: Kelly's chance from $900 and the
   difference from $500. "No start has a larger one" is asserted. "A worst start" (with
   "a") is not explained: every start from $500 up to $578.70 ties.

5. "That is the last theorem of the paper. @fig-gap draws the largest difference…" —
   WHY, 1. I remember from 7.4 "about 250 tosses, and Kelly reaches the goal nearly as
   often". Here I see 37 points at 100 tosses and 19 at 1,000. The page never puts the two
   side by side (from $500 Kelly has caught up at 250; from the worst start Kelly is still
   about 29 points behind there, by my own count), so "nearly keeps up" and the chart pull
   apart until I work out for myself that "very long" means far longer than in 7.4.

6. "(And if Kelly stops at the goal, as you would?…" — STEP, 1. "That can only help"
   needs its half-sentence of reason. "And not 37" refers to a number that the text has not
   said yet; it is only a label in the figure. It also leaves a question open: if I would
   stop, why does the page study the Kelly who does not?

7. "Why is the theorem true? Take a game with 100 tosses, and a start that is hard for
   Kelly…" — CROWDED, 2. Three new things in three sentences: a second named start
   ("hard start", two paragraphs after "worst start"), "the usual number of tails", and
   $28.44 as "the price of all the tickets with at most 40 tails". I remember a ticket at
   $125 with three tosses; what a ticket costs with 100 tosses is not said, so $28.44
   cannot be checked or even pictured. Nothing says *why* this start is hard for Kelly, or
   why we study it in place of the worst start; the reason arrives four paragraphs later
   ("And what about all the other starts?") and in a footnote. And nobody remarks on the
   surprising part: $28 turns into $1,000 in about half of the games.

8. "With the same money Kelly is allowed only 36 tails." — STEP, 1. On trust. One line
   would let me check it: $28.44 × 1.2⁶⁴ × 0.8³⁶ ≈ $1,078, and with 37 tails about $719.

9. "So only four numbers make a difference. The likeliest of them is 40…" — STEP, 2.
   "From this start Kelly can't be further behind than" 32%, but Figure 1 has just said 37
   points for 100 tosses. The answer (the worst start is $59, not the hard start) is in a
   footnote. So the section that opens with "Why is the theorem true?" bounds a different
   number from the theorem's, and the text does not say so. The unit also changes here,
   from "points" to "%", and stays mixed to the end of the page.

10. Footnote "With 1,000 tosses the hard start is far less than a cent, and nobody starts
    with so little." — WHY, 1. This is the sentence that tells me how to read "19 points
    behind with 1,000 tosses", and it is in a footnote.

11. "The second effect is the stronger one." — STEP, 1. Asserted. The table shows it, but
    the reader has to do the division: the count goes up 1.75 times and then 1.4 times, the
    chance goes down 3.2 times each row.

12. Figure 2 and its caption, "A longer game has more amber numbers, but together they are
    a smaller part of all games." — LOST, 2. Each panel has its own scales, so the bars
    are equally tall in all three and the amber band is *narrower* in the longer game.
    Neither named effect can be seen: "more amber numbers" looks like fewer, and "each much
    less likely" is only in the tick labels. The titles say 30.5%, 17.6% and 8.1%, the
    table says 32%, 18% and 8%, and the caption does not say that one is exact and the
    other "at most".

13. "You know such races from the running times of algorithms." — STEP, 1. "Grows like
    log n" and "shrinks like 1/√n" are asserted. Both can be read off the table (three
    more for every ten times; divided by about 3.2 for every ten times), but the paragraph
    does not point there. "The first number" and "the second one" point back across a
    figure to two bullets.

14. "*Why are there so few numbers between the two allowances?*" — STEP, 2 (and the heart
    of the proof). It answers "why few", not "why only three more when the game is ten
    times as long", which is what "log n" claims. "Even where Kelly would need a hundred
    times as much money" has no source in the open text, and nothing says why the missing
    money is not far larger in a longer game. The direction also flips inside the
    paragraph: "one tail less makes Kelly 1.5 times as rich when the bell rings" is about
    the end, "need a hundred times as much money" is about the start, and the link (1.5
    times the money at the start buys one more tail of allowance) is left to me. "A dozen"
    sits beside a table that says 10. I follow this paragraph only because I, the model,
    already know the argument of the closed box. That is the finding.

15. "*And what about all the other starts?*" — STEP, 1. "There the two allowances are
    close together" has been shown for the hard start only, and the worst start is not
    named here, where it belongs.

16. The lab and "Try three things." — 1 each:
    - the y-axis runs from 0 to 1 in fractions, the cards and the text use per cent;
    - "step to 4 and to 5": the picture shows two sliders and no step button, and I cannot
      tell how to land on 3, 4 and 5 on a log slider that runs to 100,000;
    - the dashed line zigzags between 10 and 100 tosses and nothing says why;
    - the card says "All of them together, at most 32.49%" while the dashed dot sits near
      0.30: two numbers for the hard start, and only the earlier footnote tells them apart.

17. "Kelly's stake is nothing but the coin's edge." — WORD, 1. "Edge" is not in the recap
    box and I do not remember it.

18. "**If the deadline is near, count tickets. If it is far enough away, Kelly does nearly
    as well…**" — WHY, 2. "Far enough" is never given a size for a reader with ordinary
    money. The chart says 19 points behind at 1,000 tosses and 8 at 10,000, which reads as
    "never, in practice". Only the footnote of entry 10 says that those worst starts are
    sums nobody holds. So I leave unsure what to do with $500 and 1,000 tosses.

19. Box "The theorem in Breiman's letters" — SYMBOL, 1. Clear for a closed box. The aside
    on the star ("Here it does not mark the best") is one more thing to hold.

20. Box "Why the distance… grows only like log n", "Kelly buys a little of every ticket,
    in proportion to its chance…" — LOST, 3 inside the box. Three steps in three
    sentences: Kelly's money is split by chance; the best plan's purse covers at least the
    full price of those tickets (said only in the *next* paragraph); so 123 times the best
    plan's money would do. Then it jumps from money at the start to tails at the end with
    no bridge sentence ("so with the same money Kelly wins with 12 tails fewer"). "A number
    of 4,000 tails has a chance" is an odd phrase.

21. Same box, "**The money.**" — WORD, 2. "The top of the bell curve is 0.399 divided by
    the standard deviation" rests on Part 5.3, which I do not hold; "0.24 n" is not named
    as n × p × q.

22. Same box, "**The tails.**" — STEP, 1. Good and concrete (√n grows 3.2 times, three
    factors of 1.5). The step "the same number more for every ten times, and that is what
    log n means" is missing. This paragraph is the one the open text needs (see entry 14).

23. Box "The long run", "Let N_n = N(H⃗) be the number of heads…" — SYMBOL, 2. N_n, H⃗,
    z_n(h; f*), f*, binom(n, t, ½) and P(…) in a few lines, all from older parts. The box
    says I can skip it, and I would.

24. Same box, "**Who decides what.**" — WHY, 2. I cannot tell what this paragraph is for.
    "So is the best plan's win from the hard start, a stepping stone: it wins when…" has
    to be read twice.

25. Same box, "**On a coin close to fair, the race is slow.**" — WHY, 1. Clear, and it is
    the explanation of the lab's third task, but it is hidden in a closed box under a title
    that does not mention the coin. Its bold conclusion is hidden with it.

26. "Try it yourself", problem 2: "Say that Kelly has 20 times too little money to be
    allowed as many tails as the best plan." — STEP, 1 to 2. It needs the conversion from
    missing money to tails that the open text only gestures at (entry 14).

## Step 2. Problems

**1. 400 tosses, allowances 160 and 154, likeliest number 4.1%.** The numbers of tails
between the two are 155 to 160, which is six numbers. With 154 or fewer both win, with 161
or more both lose. Each of the six has a chance of at most 4.1%, so together at most
6 × 4.1% = 24.6%. Kelly is at most about 24.6 percentage points behind from this start.
*The page told me:* the section "From a hard start, only four numbers of tails make a
difference" (4 × 8.1% ≈ 32%) and the last column of the table.

**2. "With 100 tosses Kelly is nearly as good from every start."** No. With 100 tosses of
the 60% coin the largest difference is 37 points (36.6% in the lab; 25 if Kelly stops at
the goal). The theorem is about very long games: 19 points at 1,000 tosses, 8 at 10,000,
3 at 100,000. On the 51% coin it is still 17.5 points at 100,000. *The page told me:*
Figure 1, the lab's first task, the box with Breiman's letters.

**3. Why not ten times as many numbers in between?** The numbers in between are not a
share of the tails. They are the count of tails that Kelly must do without to make up for
missing money, and every tail less multiplies Kelly's final money by 1.5, so the count is
"how many times 1.5" and not "how many tails in all". Even a hundred times too little
money is only a dozen tails. *The page told me half.* Why the missing money grows so
little when the game gets ten times as long (about 3.2 times, which is three factors of
1.5) is only in the closed box "Why the distance between the two allowances grows only
like log n". With the open text alone I can say "a few tails are worth a lot", not why
"a few" stays a few.

**4. Why does Kelly fall less far behind, and which effect is stronger?** What counts is
the chance that the number of tails lands in between, which is at most the count times the
chance of one number. The count grows a little (4, 7, 10), and the chance of each falls a
lot (8.1%, 2.6%, 0.81%), because the give-or-take grows like √n and more numbers share
the chance. The second effect is stronger: from row to row the count grows by less than
two times while each chance falls by more than three times. I see it in the last column of
the table (32%, 18%, 8%), in the titles of Figure 2 (30.5%, 17.6%, 8.1% of games), and in
the falling line of Figure 1. *The page told me.*

## Step 3. Explain it back

Kelly's 20% rule knows nothing about the deadline, and the best plan before a deadline
knows nothing about the coin, so you would expect Kelly to do badly at reaching a goal
before a bell. For every length of game you can look for the starting money from which
Kelly is furthest behind the best plan; Breiman's last theorem says that this largest
difference goes to 0 as the game gets longer. The reason: both players win when there are
few tails and both lose when there are many, and Kelly loses alone only when the number of
tails lands in a small band between Kelly's limit and the best plan's limit. In a game ten
times as long that band holds only about three more numbers, because each tail less
multiplies Kelly's money by 1.5, while each single number becomes about three times less
likely, because the tails spread over more numbers. So the chance of landing in the band
shrinks: 32%, 18%, 8% for 100, 1,000 and 10,000 tosses. It is slow, though: 37 points
behind at 100 tosses, 3 at 100,000, and far slower on a coin close to fair.

## Step 4. Errors

I recomputed these and they agree with the page: the three-toss chances from $300, $500,
$700 and $900; the largest differences 64.8, 69.1, 67.4, 36.6, 18.7, 8.2 and 3.3; the
hard start $28.44 with allowances 40 and 36, 8.12%, 30.5%, 54.33% and 23.86%; the worst
start near $59 with 41 and 37; all three rows of the table; allowances 49 and 43 from
$500; 98 games in 100 from $1 with 1,000 tosses; "41 times are enough"; the 100,000 column
of the letters table; the 51% coin (28, 44, 70 numbers; 53.0, 33.3, 17.5); 15 numbers and
1.2% at a million tosses; 25 points when Kelly stops at the goal. **I found no wrong
number.** What I found is this:

1. **An "at most" below the exact figure.** The table and answer 3 say "at most 8%" for
   10,000 tosses; the title of Figure 2 says "8.1% of games". The bound is 8.14% and the
   exact chance 8.10%, so the rounding puts the limit under the thing it limits.
2. **The section "Why is the theorem true?" bounds the hard start (at most 32%), and the
   theorem's own number for 100 tosses is 37.** Only a footnote reconciles them. Not wrong,
   but the text reads as if 32% were a limit on the largest difference.
3. **Figure 2 against its caption.** "A longer game has more amber numbers", and the amber
   band is drawn narrower in every longer game. The picture shows the product and hides
   both effects that the text names.
4. **Points and per cent are mixed.** Section 1 and Figure 1 say "points"; the lab tasks,
   the table and the letters table give the same differences as "%".
5. **The lab's axis is in fractions (0.25, 0.5…), its cards and the text in per cent.**
6. **Heading 2 says "only four numbers" without "with 100 tosses"**, and heading 3 then
   says there are more. Read alone, the two headings contradict each other mildly.
7. **The recap box against my memory of 7.4**: "no full ticket" there, "an allowance too"
   here. This may be my summary of 7.4 and not the page, but the box does not settle it.
8. **Cannot verify from a picture:** whether the lab can "step" to 3, 4 and 5 (no button
   is visible), and whether the sums of money that run into the maths in the long-run box
   (written `$$1{,}000 \times \sum…$` in my copy) draw correctly in the browser.
9. A note beyond this reader, not an error on the page as drawn: with 2 tosses and exactly
   $1,000, a Kelly who plays on has 36% against the best plan's 100%, which is 64 points,
   more than the 60 that the lab's line seems to show at n = 2. So the lab seems to count
   only starts below the goal. Figure 1 starts at 3 tosses and is not affected, and
   "4 tosses is the worst" holds either way.

Each worked example supports its conclusion: the 100-toss count, the table, the lab tasks
and the four answers all point the same way as the theorem.

## Step 5. Verdict

**The three places that most need work, worst first.**

1. **"*Why are there so few numbers between the two allowances?*"** The open text never
   says why a game ten times as long adds only three numbers, which is half of the proof.
   Suggestion: cut the sentence about "a hundred times as much money" and "a dozen tails",
   and move up the one concrete sentence from the closed box: from one row of the table to
   the next Kelly is short of about 3.2 times as much money, and 3.2 is about three factors
   of 1.5, so three more tails. Then move the "races" paragraph (log n, 1/√n) *after* the
   two why-paragraphs, where both of its claims have been earned.

2. **"Why is the theorem true? Take a game with 100 tosses, and a start that is hard for
   Kelly…"** Split it. First say in one sentence why this start: both players win with few
   tails and lose with many, so Kelly can only be far behind where the best plan's limit
   sits at the usual number of tails. Then the price ($1,000/2¹⁰⁰ a ticket, $28.44 for all
   with at most 40 tails). Bring the footnote's sentence into the text: the worst start is
   close by, at $59, with allowances 41 and 37, also four numbers, and 37 points. That
   removes the clash between 32% and 37.

3. **"Take a game with three tosses first…"** Replace the paragraph's seven numbers with a
   three-row table (start; best chance; Kelly's chance; difference) for $300, $500 and
   $900, with the $500 pair shown (64.8% and 0), and one clause on where 64.8 comes from
   (four tickets). Or cut $300 and keep two rows.

Also worth one sentence each: add "so Kelly's money at the bell depends only on the number
of tails" to the recap box; give Figure 2 a caption line that says the titles are exact and
the table is "at most", and that the amber band looks narrower because the axis is wider;
say in the closing section that the worst starts in long games are sums nobody holds, so
from ordinary money Kelly is close much sooner (it is now in a footnote); choose "points"
or "%" and keep it.

**Ratings for this reader.**

- Clarity of the ideas: 7
- Ease of reading: 6
- Wish to read the next page: 7
