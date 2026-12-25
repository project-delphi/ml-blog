# Reader report: Favorable Games, Part 7.5 (Breiman's Last Theorem)

Read as the second-year CS student of the brief. Files read: `page.md`, `cover.png`,
`fig-gap.png`, `fig-between.png`, `lab-1.png`. Nothing else was opened and nothing was run;
the arithmetic below was done by hand.

## Step 1. The audit

Entries are in page order. Severity: 1 a small bump, 2 the reader rereads, 3 the reader
stops understanding.

### Top of the page and the recap box

1. *"Before a deadline the best bets ignore the coin, and Kelly's stake is nothing but the
   coin."* — **LOST, 1.** Two slogans in one sentence. "Ignore the coin" and "nothing but
   the coin" only decode if the reader still holds 7.3 firmly; the plain version comes
   only in the last section ("the same for every coin that favours you", "the coin's edge").

2. *"**The best plan** buys the likeliest lottery tickets … So your money buys an
   **allowance of tails**"* — **WORD, 2.** "Allowance" is the working word of the whole
   page, and it is introduced inside a recap bullet as if it were old. The definition
   ("the most tails with which you still win") does not say what the allowance is when the
   money buys only part of a group of tickets. The very first example of the page then
   uses such a start ($300 with three tosses: HHH and one of the three one-tail tickets).

3. *"**Kelly** stakes 20% of their money on every toss…"* — **CROWDED, 2.** One bullet
   holds five things: the stake, the two multipliers, "depends only on the number of
   tails", Kelly's allowance with a 100-toss example (43 against 49), and "Kelly plays on
   until the bell rings". The last one is a rule of this page, and the reader cannot see
   what the other choice would be (stopping at the goal) or why it matters. That is said
   only in a closed box.

### Section "In a very long game Kelly nearly keeps up, even from the worst start"

4. *"Take a game with three tosses first."* — **CROWDED, 2.** Six things in one paragraph:
   the ticket count, the best chance, Kelly's largest possible money, the difference, two
   more starts, and the definition of "worst start". Where 0.216 and 0.144 come from
   (0.6³ and 0.6² × 0.4) is not said.

5. *"Worked out in the same way, it is only 28.8 points from $900 and 36 from $300."* —
   **STEP, 2.** It is not the same way. From $500 Kelly cannot win at all. From $900
   Kelly wins with no tails and with one tail (900 × 1.2 × 1.2 × 0.8 = 1,036.80), which
   the reader has to find out alone, and $900 buys seven tickets. I needed pen and paper
   to confirm 28.8. This was the first place where I had to stop and work.

6. *"No start has a larger difference than $500. So $500 is a *worst start*…"* —
   **STEP, 1.** Asserted from three starts. And "a worst start" hints that there are
   several, without saying so (every amount from $500 up to about $578 gives 64.8).

7. *"**It goes to 0.**"* with fig-gap — **WHY, 1.** The figure first rises (65, then 69
   with four tosses) before it falls. The caption reports this and the lab repeats it, but
   nobody says why four tosses are worse than three. A reader who was just told "it goes
   to 0" trips on the first two dots.

8. fig-gap and its caption — **WHY, 2.** The picture says 19 points with 1,000 tosses and
   still 3 with 100,000. The main text never comments on how long "very long" is. A reader
   who remembers 7.4 ("about 250 tosses are enough from half the goal") cannot fit the two
   together. The sentence that would fit them together is in a footnote two sections later
   (the starts where Kelly is far behind in a long game are tiny amounts of money).

### Section "From a hard start with 100 tosses, only four numbers of tails make a difference"

9. *"Why is the theorem true? Take a game with 100 tosses, and a start that is hard for
   Kelly…"* — **WORD, 2.** "Hard start" arrives one section after "worst start". The two
   sound like the same thing and are not. The reader was told to "look for the start from
   which Kelly falls furthest behind", and now a different start is studied with no
   sentence saying why this one and not the worst one.

10. Same paragraph, *"That is $28.44, the price of all the tickets with at most 40
    tails."* — **STEP, 1.** The reader knows a ticket costs $125 with three tosses. What a
    ticket costs with 100 tosses, and how many tickets have at most 40 tails, is not
    said, so $28.44 is taken on trust.

11. *"With the same money Kelly is allowed only 36 tails."* — **STEP, 2.** Asserted here.
    The calculation that gives 36 (the $213, the factor 4.7, 1.5⁴ ≈ 5.1) comes six
    paragraphs later, in the next section, and that paragraph never says "this is where
    the 36 came from".

12. *"So only four numbers make a difference. … (The 37 points of @fig-gap belong to
    another start, about $59, where the argument is the same.)"* — **LOST, 2.** The
    sentence before the bracket says "From this start Kelly can't be further behind than
    that" (32%). The bracket then gives a larger number, 37, from another start. "The
    argument is the same" is not shown: the reader is not told which numbers of tails
    count from $59, or how many. It also takes the ground from under the name "hard
    start": the start that was introduced as hard for Kelly is not the hardest.

### Section "A longer game has a few more such numbers, and each is much less likely"

13. Footnote, *"With 1,000 tosses the hard start is far less than a cent. Nobody starts
    with so little…"* — **WHY, 2.** This changes what the theorem means for a real player,
    and it is in a footnote. The last sentence ("a single dollar takes Kelly to the goal in
    98 games out of 100") is the most surprising fact on the page and has no support.

14. tbl-hard — **STEP, 1.** The allowances 393 and 3,990 are given, not derived. The
    paragraph that explains them needs two numbers that the table does not carry: the
    money of the hard start, and what Kelly ends with at the usual number of tails.

15. fig-between and its caption — **LOST, 1.** Each panel has its own scale on both axes
    (about 30 numbers wide, then 80, then 300; 8% high, then 2.5%, then 0.8%). The
    "thinner slice" is partly made by the change of scale, and the caption does not say
    that the axes differ. The caption says "purple"; the picture shows a pale lilac. The
    caption says "The titles give their exact share, and the table a bound", but only the
    first title (30%) differs from the table (32%); the other two (18%, 8%) are the same
    numbers as the bound, so the reader cannot see the difference that the sentence
    announces.

16. *"*Why are there so few numbers between the two allowances?*"* — **CROWDED, 2 to 3.**
    Nine numbers in one paragraph (1.5, 213, 4.7, 3.4, 5.1, 13, 41, 17, 58). It answers
    half of its own question. It shows that a shortfall of 4.7 times, 13 times or 41 times
    costs only 4, 7 or 10 tails. It does not say why Kelly is short by only those factors:
    "In the next two rows Kelly ends with less, and the goal is 13 times and 41 times as
    much" is stated without a start or a sum. Two smaller points: "One tail less makes
    Kelly 1.5 times as rich" needs "one tail less is one head more"; and in "ten make them
    58 times as rich" the word "them" can be read as the tails.

17. *"About three more numbers from row to row is what a logarithm does…"* —
    **CROWDED / STEP, 2.** Three ideas in three sentences: adding a fixed amount each time
    n is multiplied is a logarithm; the chance shrinks like 1/√n; the product goes to 0.
    The link that would make the first one follow is missing from the main text: the
    shortfall grows about 3.2 times from row to row (4.7 → 13 → 41), and 3.2 is about
    three factors of 1.5. That link is only in a closed box. "1/√n" appears here for the
    first time in the main text; the reader must connect it alone to "give or take
    √(npq)" two paragraphs up. This paragraph, straight after entry 16, is where I would
    most likely stop reading.

18. *"*And what about all the other starts?*"* — **STEP, 2.** This short paragraph carries
    the whole jump from one start to every start, which is the theorem. "A lot of money"
    and "far too little" are not sized. "There the two allowances are close together" is
    not shown, and the reader holds a number that pulls the other way: the recap says that
    from $500 with 100 tosses the allowances are 43 and 49, six apart, more than the four
    of the hard start. The rule that would cover every start in one line is never stated:
    from any start, the difference is at most (the numbers in between) × (the chance of
    the likeliest number).

19. Lab, task 1, *"The largest difference is 36.6%, then 18.7%, 8.2% and 3.3%. … 4
    numbers …, then 7, 10 and 12."* — **SYMBOL / STEP, 1.** Differences are "percentage
    points" in the text and the figure, "%" in the lab and its tiles. And 12 breaks the
    rule given three paragraphs above ("about three more numbers from row to row" gives
    13) with no remark.

20. lab-1.png — **SYMBOL, 1.** The lab's vertical axis runs from 0 to 1 in fractions; the
    tiles, the text and fig-gap use per cent. The lab starts at 1 toss, fig-gap at 3. The
    dashed line zigzags below 100 tosses and nothing says why. The tile "The hard start …
    as n grows: goes to $0" states something the main text never says (only the footnote).

21. Lab, task 3, *"On a coin close to fair the game has to be very long."* — **WHY, 1.**
    The reason is only in a closed box.

### Section "Near a deadline count tickets. Far enough from it, Kelly does nearly as well"

22. Heading and *"**If the deadline is near, count tickets.**"* — **WORD, 1.** "Count
    tickets" is not how the reader remembers the rule (buy the likeliest tickets; bet your
    distance to the nearest stone).

23. *"Kelly's stake is nothing but the coin's edge."* — **WORD, 1.** "Edge" is not in the
    recap box.

24. *"If it is far enough away, Kelly does nearly as well, and doesn't even need to know
    when it is."* — **STEP / WHY, 2.** "Far enough" has no number. The page has given
    three that point in different directions: 19 points behind at 1,000 tosses (worst
    start), nearly level at 250 tosses (from half the goal, Part 7.4), and 98 games out of
    100 from one dollar at 1,000 tosses (footnote). The reader cannot turn these into a
    rule for their own case. "Doesn't even need to know when it is" is a new claim in the
    last clause of the page's conclusion, with no sentence under it (Kelly's 20% never
    uses n).

### The closed boxes

25. *"The theorem in Breiman's letters"*, *"(With 100 and with 1,000 tosses that is a
    little more than in @tbl-hard…)"* — **STEP, 1.** The table's column is headed "at
    most". A reader sees a "largest difference" above an "at most" and has to work out
    that the bound is for the hard start only.

26. Same box, *"**And if Kelly stops at the goal, as you would?** … 25 points, and not
    37."* — **WHY, 2.** The page's Kelly plays past a goal above which money is worth
    nothing. The reader has wondered about this since the recap box. The answer, with a
    number that changes the picture by a third, sits in a closed box under a heading about
    Breiman's letters.

27. *"Why the distance … grows only like log n"*, *"so 0.81% of Kelly's money is in the
    tickets with 4,000 tails. The best plan pays the full price for the same tickets. So
    Kelly could pay it too with 1/0.0081 ≈ 123 times as much money…"* — **STEP, 2.** The
    step from "0.81% of the money is in those tickets" to "123 times the best plan's
    money buys them in full" is one sentence too short. That the best plan also pays for
    all the tickets with fewer tails (which is why 123 is too many and 41 is enough) comes
    a paragraph later.

28. Same box, *"the top of the bell curve is 0.399 divided by the standard deviation, and
    here that is 0.399/√(0.24 n)"* — **WORD / SYMBOL, 1.** The main text says "give or
    take"; here it is "standard deviation", with no word that they are the same thing.
    0.24 is pq, not said.

29. *"The long run"*, *"Let N_n = N(H⃗)…"* and the bullets — **SYMBOL, 2.** N_n, H⃗,
    z_n(h; f*), f*, binom(n, t, ½) and P(…) arrive within two paragraphs; f* and binom are
    not explained on this page. The base of "log" in Kelly's allowance is not given.

30. Same box, *"**Who decides what.**"* — **WHY, 1.** I could not tell what this paragraph
    is for.

31. Same box, *"28 with 1,000 tosses, 44 with 10,000, and 70 with 100,000"* — **STEP, 1.**
    The steps are 16 and then 26. The box has just said that the count grows like log n,
    which the reader takes to mean the same step each time.

### The end of the page

32. *"1. For a game of every length there is a worst start for Kelly, and…"* —
    **CROWDED, 1.** The first of the "three sentences" is about 45 words and holds the
    definition, the limit and the name of the theorem.

33. Try it yourself 2, *"Kelly has 20 times too little money"* — **LOST, 1.** Awkward; I
    read it twice before I took it as "needs 20 times as much".

## Step 2. Problems

**1. 400 tosses, best plan allowed 160, Kelly 154, likeliest number 4.1%.**
The numbers of tails where only the best plan wins are 155 to 160: six numbers. Each has a
chance of at most 4.1%. So Kelly is at most 6 × 4.1% = **24.6 percentage points** behind
from this start. The section on the hard start told me how ("So all four together have a
chance of at most 4 × 8.1% ≈ 32%"), and the table repeats it. The post equips the reader
for this one.

**2. "With 100 tosses left Kelly is nearly as good from every start. That is Breiman's
last theorem."**
No. With 100 tosses the largest difference is still **37 points** (36.6% in the lab), from
a start of about $59; from the hard start of $28.44 it is 30.5 points. The theorem does
not say anything about 100 tosses. It says that the largest difference goes to 0 as the
game gets longer: 19 points with 1,000 tosses, 8 with 10,000, 3 with 100,000. The post
equips the reader (fig-gap, the bracket about $59, lab task 1).

**3. Why not ten times as many numbers between the allowances?**
The count between the allowances does not come from how many tails there are. It comes
from how much money Kelly is short, measured in tails: one tail less makes Kelly 1.5 times
as rich, so a shortfall of 4.7 times costs 4 tails, 13 times costs 7, and 41 times costs 10.
Each longer game adds about three more factors of 1.5, and adding a fixed amount when the
game is multiplied by ten is what a logarithm does.
*What is missing:* the main text gives 4.7, 13 and 41 as facts. Why the shortfall grows
only about three times from row to row, and not ten times, is in the closed box only (it
grows like √n). So from the main text the reader can answer "because a few tails are worth
a lot of money", but cannot say why the money needed grows so slowly. The answer is half
equipped.

**4. More numbers in between, and Kelly still falls less far behind. Which effect wins?**
The chance of landing between the allowances is about (how many numbers) × (how likely
each one is). From row to row the count only adds three (4, 7, 10), and the chance of each
falls to about a third (8.1%, 2.6%, 0.81%), because ten times as many tosses spread the
chance over about three times as many numbers. The second effect is stronger. I see it in
the last column of the table (32%, 18%, 8%), in the amber slice of fig-between getting
thinner, and in the lab (36.6%, 18.7%, 8.2%, 3.3%). The post equips the reader.

## Step 3. Explain it back

Before a deadline the best plan and Kelly bet in completely different ways, so you would
expect Kelly to reach the goal less often. For each length of game you can look for the
amount of money from which Kelly is furthest behind; with three tosses that is $500 and
the difference is 65 points. Breiman's last theorem says that this largest difference goes
to 0 as the game gets longer, though slowly: 37 points with 100 tosses and 3 with 100,000
on the 60% coin. The reason is that each player wins up to a certain number of tails, and
Kelly is behind only when the coin brings a number between Kelly's allowance and the best
plan's. A game ten times as long adds only about three numbers to that gap, because every
tail less makes Kelly 1.5 times as rich, and at the same time each single number gets
about three times less likely, so the chance of landing in the gap shrinks. So near a
deadline you should play the ticket plan, and far from it Kelly's fixed 20% does nearly as
well without knowing when the bell rings.

(What I could not explain to the friend: why the page studies a "hard start" that is not
the worst start, and how far "far enough" is for someone with a normal amount of money.)

## Step 4. Errors, conflicts and misleading places

I checked the page's arithmetic by hand and found **no wrong number**. Checked and
correct: 0.648, 864, 28.8 and 36 points; 69.1 with four tosses and 67.4 with five; $28.44;
the $213, 4.7, 13 and 41; Kelly's allowances 36, 393 and 3,990; 8.1%, 2.6%, 0.81%; the
36.6 points from about $59; the 98 games out of 100 from one dollar; the allowance formula
in the long-run box (it gives 36 from $28.44 and 43 from $500); 2.6 × 10⁻⁸⁷⁴; the 28, 44
and 70 of the 51% coin; all four answers of "Try it yourself". Headings match their
sections. fig-gap, fig-between and the lab picture match the sentences about them. I could
not check from the folder: the 51% figures of the lab (53.0%, 33.3%, 17.5%), the "25
points" if Kelly stops at the goal, and the Breiman quotation.

What remains is conflict and misleading wording, not wrong sums:

1. **A bound, then a larger number, in the same paragraph.**
   *"From this start Kelly can't be further behind than that. (The 37 points of @fig-gap
   belong to another start, about $59, where the argument is the same.)"*
   Each half is true. Together they read as "at most 32, and also 37". And the section
   introduces this start as *"a start that is hard for Kelly"* and says *"that makes this
   start hard"*, while the page's own figure shows a harder one. "Hard start" and "worst
   start" are two names that the reader will take for one thing.

2. **"Worked out in the same way" is not the same way.**
   *"Worked out in the same way, it is only 28.8 points from $900 and 36 from $300."*
   The numbers are right. But from $500 Kelly has no chance, and from $900 Kelly wins with
   no tails and with one tail, so the sum is a different one (93.6 − 64.8).

3. **"Close together" against the page's own recap.**
   *"Only in between can Kelly fall far behind, and there the two allowances are close
   together."*
   The recap box says *"With 100 tosses from $500 it is 43 tails, where the best plan is
   allowed 49"*: six apart, against four at the hard start. Not a contradiction, but the
   only other pair of allowances on the page is wider than the example, and the paragraph
   does not say how the gap changes with the start. From $500 Kelly is also clearly behind
   (allowed 43 where the usual number is 40, give or take 5), so $500 is neither "a lot of
   money … both win nearly always" nor obviously "in between".

4. **"About three more" against 12.**
   *"About three more numbers from row to row is what a logarithm does"* and, in the
   long-run box, *"about three more each time the game gets ten times as long"*; but the
   lab task says *"4 numbers …, then 7, 10 and 12"*, and tbl-n says 12. "About" covers
   it, and answer 4 does admit 15 against 16, but the lab sentence passes over the break
   in silence right after the rule was given.

5. **"With 100 and with 1,000 tosses" leaves out 10,000.**
   *"(With 100 and with 1,000 tosses that is a little more than in @tbl-hard, because the
   worst start is not exactly the hard start.)"*
   With 10,000 tosses the lab gives a largest difference of 8.2%, and the table's bound is
   10 × 0.81% = 8.1%. So it is a little more there too; the rounding to "8" hides it. Very
   small.

6. **fig-between: "exact share" and "bound" look the same in two of three panels.**
   *"The titles give their exact share, and the table a bound."*
   Titles: 30%, 18%, 8%. Table: 32%, 18%, 8%. True after rounding, but the reader can see
   the difference only in the first panel.

7. **Units.** Differences are "percentage points" in the text and in fig-gap (*"37
   points"*), and "%" in the lab tasks and tiles (*"The largest difference is 36.6%"*).
   The lab's axis is in fractions (0.25, 0.5).

8. **A thing to check in the browser, which I could not see.** In the long-run box and in
   tbl-n, page.md has a dollar sign directly in front of opening maths:
   *"`$$1{,}000 \times \sum_{t \le nq} \operatorname{binom}(n, t, \frac12)$`"*,
   *"`$$1{,}000 \sum_{t \le nq} …$`"* and *"`$$2.6 \times 10^{-874}$`"*. If the source
   does not escape the first dollar, these may render as broken display maths. I have no
   picture of that box, so this is a question, not a finding.

## Step 5. Verdict

### The three places that most need work, worst first

**1. The hard start against the worst start, and the jump to "every start"** (entries 9,
12, 18).
The page promises the worst start, studies a different one, mentions the real worst one in
a bracket, and then covers all other starts in three vague sentences.
- Say in one sentence, at the top of the section, why this start is taken: it is the one
  where the best plan's allowance is exactly the usual number of tails, so the counting is
  easy; the worst start is close by.
- Rename one of the two. "Hard" and "worst" are too near. Something like "the even-chance
  start" (the best plan wins about half the time from it) would keep them apart.
- Move the bracket about $59 out of the paragraph that ends on "can't be further behind
  than that". Put it into the "other starts" paragraph, with its numbers, and cut the
  vague sentences there in exchange. State the one rule that covers every start: the
  difference is at most (numbers in between) × (chance of the likeliest number).

**2. The two paragraphs "Why are there so few numbers…" and "About three more numbers…"**
(entries 11, 14, 16, 17).
Nine numbers, then three ideas in three sentences; this is where I would stop.
- Move the shortfall into the table as one column ("Kelly is short by a factor of": 4.7,
  13, 41). Then the paragraph needs only: one tail less makes Kelly 1.5 times as rich; a
  factor of 4.7 costs four tails; see the column for the other rows.
- Add the one missing link in place of the binary-search clause: the factor grows about
  3.2 times from row to row, and 3.2 is about three factors of 1.5. With that sentence the
  logarithm follows and the reader does not need the closed box.
- Point back from here to "Kelly is allowed only 36 tails" in the section before, or
  point forward from there.

**3. What the theorem means for a real player** (entries 8, 13, 24, 26).
The facts that tell the reader what to make of the result are hidden: the footnote (the
hard start of a long game is far less than a cent; one dollar is enough at 1,000 tosses)
and the closed box (if Kelly stops at the goal, 25 points and not 37).
- Move the footnote's two sentences into the last section, in place of "Breiman was
  pleased with this result…", so that "far enough" gets a number.
- Move the "stops at the goal" sentence next to the recap line "On this page Kelly plays
  on until the bell rings", or into the last section.
- Give "doesn't even need to know when it is" its one supporting clause (Kelly's 20% never
  uses n), or cut it.

### Ratings for this reader

- Clarity of the ideas: **7 / 10**. The core (two allowances, a few numbers between them,
  each getting rarer) is clear and the table carries it. The hard/worst split and the
  jump to every start are not clear.
- Ease of reading: **6 / 10**. Easy up to the table; the two paragraphs after
  fig-between are a wall of numbers.
- Wish to read the next page: **7 / 10**. "Then you play" is a good pull, and this page
  ends on a rule I can remember.

### Summary for the hand-over

- **First stumble:** a small one at the subtitle ("the best bets ignore the coin, and
  Kelly's stake is nothing but the coin"). The first place I had to stop and work was
  "Worked out in the same way, it is only 28.8 points from $900 and 36 from $300."
- **Where I would most likely stop reading:** the paragraph "*Why are there so few numbers
  between the two allowances?*" followed by "About three more numbers from row to row is
  what a logarithm does…".
- **Errors:** no wrong number found. Seven conflicts or misleading wordings and one
  rendering question, listed in Step 4.
