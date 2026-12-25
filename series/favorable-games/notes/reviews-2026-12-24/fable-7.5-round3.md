# Reader report: Part 7.5, "Breiman's Last Theorem" (page 5 of 6 of Part 7)

Read as a second-year CS student with average maths. I read `page.md` and looked at all four
pictures (`cover.png`, `fig-gap.png`, `fig-between.png`, `lab-1.png`). I saw the lab only in
its opening state, so its other states are taken from the sentences after it. I checked the
arithmetic by hand; nothing was run.

## Step 1. The audit

Severity: 1 = small bump, 2 = slows down and rereads, 3 = stops understanding.

| # | First words | Label | What is missing | Sev. |
|---|---|---|---|:-:|
| 1 | `cover.png` ("Very far from a deadline, Kelly nearly keeps up from every start") | WORD | The cover is the same chart as Figure 1, with "from the worst start for Kelly" printed on it before the page has said what a worst start is. The reader meets the same picture twice within one screen. | 1 |
| 2 | "So go through every amount of money … The answer is the last theorem of Breiman's paper." | WORD | "Breiman" and "the paper" are not in what I kept from the earlier pages, and the page never says who or which paper in words (only a citation key). | 1 |
| 3 | "**The best plan** buys the likeliest lottery tickets … So your money buys an **allowance of tails**" | WORD | A bold new term appears inside a box titled "What you need from Parts 7.1 to 7.4", so I cannot tell whether I should already know it. It is defined in one clause, and the whole page rests on it. It is also only exact on a stepping stone (between stones you hold part of the next number's tickets, which surfaces later in a footnote). | 2 |
| 4 | "**Kelly** stakes 20% … On this page Kelly plays on until the bell rings, as in Breiman's paper" | WHY | I am not told what the other choice is (stop at the goal) or whether it changes the numbers. It does (25 points and not 37), but that is in a closed box about Breiman's letters. | 1 |
| 5 | "Take a game with three tosses first." | STEP, CROWDED | 64.8% is given without the sum (0.216 + 3 × 0.144). "From $900 … 28.8 points, and from $300 it is 36" and "No start has a larger difference than $500" are asserted with no working. Three starts and six numbers in one paragraph. | 1 |
| 6 | "Why is the theorem true? Take a game with 100 tosses, and a start that is hard for Kelly" | WORD, WHY | "Hard start" arrives one section after "worst start", and the two sound the same. The page does not say why this start is studied instead of the worst one, or why it is hard for Kelly (the numbers in between are the likeliest ones). It also passes without comment over the surprising fact that $28.44 gives the best plan a 54% chance of $1,000. | 2 |
| 7 | "So only four numbers make a difference. The likeliest of them is 40 …" | CROWDED | The clean bound (4 × 8.1% ≈ 32%) is followed at once by a footnote (30.5%, 54.33%, 23.86%), a parenthesis (37 points, $59, five numbers) and a second footnote (41, 37, part of 42). The 8.1% itself is asserted. "Five numbers count" does not match the footnote's "allowed 41 … and Kelly 37" (four) until the "part of the tickets with 42 tails" is worked out. | 2 |
| 8 | "@tbl-hard does the same for two longer games." (its footnote) | WHY | The footnote says that with 1,000 tosses the hard start is "far less than a cent" and that one dollar gets Kelly home 98 times in 100. That changes what the theorem means for a real player, and it is in a footnote. | 2 |
| 9 | Table `tbl-hard`, header "Kelly allows" | WORD | The prose says "Kelly is allowed 36 tails"; the header turns it round. The hard-start money for rows 2 and 3 is not in the table. | 1 |
| 10 | Figure 2 (`fig-between.png`), panel title "4 numbers, 30% of games" | STEP | The table and the prose say 32% for the same game; the figure says 30%. The caption does not say that the figure shows the exact chance and the table an upper bound. The y-axes are rescaled per panel, so the bars do not look lower in the longer games; only the axis labels say so. | 2 |
| 11 | "You know such races from the running times of algorithms." | STEP, LOST | "The first number" and "the second one" point back across a figure to a bullet list. log n and 1/√n are asserted before either "why" paragraph. Nobody says that "+3 each time n is multiplied by 10" is what "grows like log n" means, or that "÷3.2 each time" is 1/√n because √10 ≈ 3.2. "log n times 1/√n goes to 0" is stated, not shown. | 2 |
| 12 | "*Why does each number get less likely?*" | STEP | Jumps from 100 tosses to 10,000 and skips the middle row of the table (1,000 tosses, give or take 15), so the "÷3.2 per row" is never seen. | 1 |
| 13 | "*Why are there so few numbers between the two allowances?*" | CROWDED, STEP | Four ideas in one paragraph: a tail is worth a factor of 1.5; row 1 in dollars; Kelly's tickets are "in proportion to its chance"; row 2. The step "a third of the chance means a third of the money: $76 with 400 tails" does not follow from what I was told: the start is different in the two rows ($28.44, then far less than a cent), and the paragraph does not say why the result still scales with the chance. I cannot check $213 or $76. "They need 4.7 times as much" reads at first as if "they" were the dollars. | 3 |
| 14 | "*And what about all the other starts?*" | STEP | The theorem is about the worst start and the argument was about the hard start; this paragraph bridges the two with "there the two allowances are close together", which is asserted. The box at the top gives $500 with 100 tosses as 43 against 49, six numbers apart, more than the hard start's four, and the page never says why $500 is not worse. | 2 |
| 15 | "The lab draws the largest difference …" / `lab-1.png` | SYMBOL | The chart's y-axis runs from 0 to 1 while every tile and sentence uses percent. The dashed line ("from the hard start") has no tile: the dot sits near 0.30, and the nearest tile reads 32.49%, which is the bound. The chart starts at 1 toss; the page and Figure 1 start at 3. The zigzag in the dashed line between 10 and 100 tosses is not explained. | 1 |
| 16 | "1. **Slide $n$ from 100 to 1,000 …** … then 7, 10 and 12." | STEP | The page has just said "each row adds about three numbers"; the next step adds two, without a word. | 1 |
| 17 | "The best bets before a deadline are the same for every coin … nothing but the coin's edge." | WORD | "Edge" is not in the reminder box and not in what I kept. | 1 |
| 18 | "**If the deadline is near, count tickets. If it is far enough away …**" | WHY | "Near" and "far enough" get no number, though the page has them: 37 points behind with 100 tosses, 19 with 1,000, 8 with 10,000. From my memory of 7.4 (about 250 tosses is enough from half the goal) I cannot tell what a person with $500 should take from this. "Doesn't even need to know when it is" is a new idea inside the bold conclusion. | 2 |
| 19 | Box "The theorem in Breiman's letters": "(With 100 and with 1,000 tosses that is a little more than in @tbl-hard …)" | WHY | This is the only place that explains why Figure 1 says 19 points and the table says "at most 18%" for 1,000 tosses. The practical remark about stopping at the goal is also only here. | 1 |
| 20 | Box "Why the distance … grows only like $\log n$": "**The tails.** We count how many factors of 1.5 …" | STEP | The title promises log n and the body never writes a logarithm. "The number of factors of 1.5 that make up 1.23√n" is a logarithm, and one sentence saying so (as binary search counts halvings) is missing. | 2 |
| 21 | Same box: "**Other starts.** Near the hard start the same two steps work, with a somewhat smaller chance …" | LOST | A smaller chance means Kelly needs more money and so more tails; whether the product still shrinks is not said. | 2 |
| 22 | Same box: "It is the rule of Part 5.3: the top of the bell curve is 0.399 divided by the standard deviation" | WORD | Relies on a page I read long ago; "standard deviation" is the "give or take" of this page, and the box does not say so. | 1 |
| 23 | Box "The long run": "Let $N_n = N(\vec H)$ …" and the bullet on Kelly's allowance | SYMBOL | $z_n(h; f^*)$, $f^*$, $\operatorname{binom}(n, t, \tfrac12)$ and $\vec H$ all come from other pages; the base of "log" is not given (any base works, and the box does not say so). | 2 |
| 24 | Same box: "**Who decides what.**" | WHY | I cannot see what this paragraph is for; it restates the bullets above it. | 2 |
| 25 | Same box: "**On a coin close to fair, the race is slow.** … $p/q = 51/49 = 1.04$" | STEP | The main text used 1.2/0.8; here it is p/q with no line joining them. The counts 28, 44, 70 go up by 16 and then by 26, which does not look like "grows like log n" (the same amount more each time), and nothing explains that. | 1 |
| 26 | "Try it yourself", question 2: "Kelly has 20 times too little money" | WORD | Awkward; I read it twice to get "needs 20 times as much". | 1 |
| 27 | Summary sentence 1: "For a game of every length there is a worst start …" | CROWDED | Three clauses and the theorem's name in one sentence. | 1 |

## Step 2. Problems

**1. 400 tosses, best plan allowed 160 tails, Kelly 154, likeliest number 4.1%.**
The numbers of tails where the best plan wins and Kelly loses are 155 to 160, six numbers.
Each has a chance of at most 4.1%. So Kelly is at most 6 × 4.1% = 24.6, about 25 percentage
points behind. The passage: "So only four numbers make a difference … at most
4 × 8.1% ≈ 32%. From this start Kelly can't be further behind than that", and the last column
of `tbl-hard`. The page equips me. The one trap is counting 154 itself; the "37 to 40" of the
table shows that it does not count.

**2. "With 100 tosses left Kelly is nearly as good from every start. That is Breiman's last theorem."**
No. With 100 tosses the largest difference on the 60% coin is still 37 points (36.6% in the
lab, from about $59), and from the hard start of $28.44 the best plan wins 54.33% of the time
and Kelly 23.86%. The theorem says only that the largest difference goes to 0 as the game
gets longer and longer; it is 19 points with 1,000 tosses, 8 with 10,000 and 3 with 100,000.
Passages: the bold theorem sentence, Figure 1, and lab step 1. The page equips me well.

**3. Why not ten times as many numbers between the allowances?**
The distance between the allowances does not come from how many tails there are. It comes
from how many times too little money Kelly has, and every tail less multiplies Kelly's money
by 1.5. In a game ten times as long Kelly is short by a factor only about three times larger
(4.7 times, then about 13), and three more tails make that up because 1.5³ ≈ 3.4. So each
tenfold step adds about three numbers.
Passage: "Why are there so few numbers between the two allowances?". I could give this
answer, but one link I took on trust: why Kelly's shortfall grows by about three and not by
ten ("a third of the chance means a third of the money"). The main text does not equip me to
explain that; the closed box does, with effort.

**4. More numbers in between, yet Kelly falls less far behind. Which effect is stronger?**
The difference is the chance that the number of tails lands between the allowances: how many
such numbers there are, times at most the chance of each. The count goes 4, 7, 10 (not even
doubling), while the chance of each goes 8.1%, 2.6%, 0.81% (about a third each time). The
second effect is stronger. I see it in the last column of `tbl-hard` (32%, 18%, 8%), in
Figure 2, where the amber slice gets thinner, and in Figure 1, where the curve falls.
Passages: the two bullets under the table and "The second effect is the stronger one." The
page equips me well.

## Step 3. Explain it back

The best plan and Kelly each have an "allowance": the most tails with which they still reach
$1,000 by the bell, and Kelly's is always a bit smaller. Kelly loses out only when the number
of tails falls between the two allowances. With 100 tosses, from a start where the best plan
is allowed exactly the average 40 tails, that is four numbers, each with a chance of at most
8.1%, so Kelly is at most about 32 points behind. In a game ten times as long there are only
about three more such numbers, because each tail less makes Kelly 1.5 times as rich, while
each number gets about a third as likely, because the tails spread over more values. So the
total chance of landing in between shrinks, and Breiman's last theorem says that it goes to
0 even from the worst starting amount. It is slow, though: 37 points behind with 100 tosses,
3 with 100,000, and far slower on a coin close to fair.

## Step 4. Errors, misleading places, conflicts

I recomputed the three-toss numbers ($300, $500, $700, $900), the four-toss peak of 69.1%,
$213 and 4.7, $76 and 7 tails, the 41 times and 10 tails of the last row, 1.5¹² ≈ 130,
0.81/√n, the allowance formula of the long-run box (43 tails from $500) and the 51% coin's
28, 44 and 70. All of them hold. I found no outright wrong number. What I found are places
where two true numbers sit side by side and look like a contradiction.

1. **32% in the table, 30% in the figure, for the same game.** The table row "100 | … | 32%"
   and the sentence "So all four together have a chance of at most $4 \times 8.1\% \approx 32\%$"
   against the panel title of Figure 2, "100 tosses / 4 numbers, 30% of games". The figure is
   the exact chance (30.5% in the footnote) and the table is the bound; the caption does not
   say so.
2. **19 points in Figure 1, "at most 18%" in the table, for 1,000 tosses.** Table: "1,000 | …
   | 18%". Figure 1 and lab step 1: "19 points", "18.7%". They are different starts, but the
   main text says so only for 100 tosses ("The 37 points of @fig-gap belong to another
   start"). For 1,000 the explanation is inside a closed box: "(With 100 and with 1,000
   tosses that is a little more than in @tbl-hard, because the worst start is not exactly the
   hard start.)" That sentence also leaves out 10,000 (8.2% against 8.1%) and 100,000 (3.3%
   against 3.09%), where it is true as well.
3. **"Five numbers count" against its own footnote.** "There five numbers count, and the
   argument is the same." The footnote: "From $59 the best plan is allowed 41 tails and Kelly
   37". 41 − 37 is four; the fifth is the "part of the tickets with 42 tails". The argument
   is not quite "the same" either, since one of the five counts only in part.
4. **"Each row adds about three numbers" against the lab.** "So each row adds about three
   numbers." Lab step 1: "4 numbers of tails lie between the two allowances, then 7, 10 and
   12." The fourth step adds two. Answer 4 then computes "$10 + 3 + 3 = 16$" for a million
   tosses and ignores the page's own 12 for 100,000, which would give 15, the number that
   "a program finds".
5. **`tbl-n`, the column for 100,000 tosses.** "The best chance from there … 50.1%",
   "Kelly's chance from there … 47.0%", "All of them together, at most … 3.09%".
   50.1 − 47.0 = 3.1, which reads as more than the "at most 3.09%". By my estimate this is
   only rounding (the difference is about 3.087%), but a reader who subtracts will see a
   bound that is broken.
6. **The "other starts" paragraph against the reminder box.** "Only in between can Kelly fall
   far behind, and there the two allowances are close together." The box at the top: "With
   100 tosses from $500 it is 43 tails, where the best plan is allowed 49." That is six
   numbers apart, more than the four of the hard start and the five of the worst start. The
   count-times-chance bound from $500 would be 6 × 8.1% ≈ 49%, above the 32% of the hard
   start. The page never says that the numbers 44 to 49 are much less likely than 8.1%, which
   is what saves the claim.
7. **"Hard start" and "worst start".** The theorem, Figure 1 and the lab's solid line are
   about the worst start; the proof sketch, the table, Figure 2 and the lab's dashed line are
   about the hard start. The headings keep them apart correctly ("even from the worst start",
   "From a hard start with 100 tosses"), but the two names are near-synonyms, and the page
   never says in a sentence why the hard start is hard.
8. **The 51% coin and "grows like log n".** "28 with 1,000 tosses, 44 with 10,000, and 70
   with 100,000": that is 16 more, then 26 more. The same box says the count grows "only like
   $\log n$" and "about three more each time" on the 60% coin. On this coin the steps are
   still growing, and the box does not say why (the hard start is not yet small there).
9. **The practical conclusion against the footnote.** "If the deadline is near, count
   tickets. If it is far enough away, Kelly does nearly as well". The footnote: "With 1,000
   tosses the hard start is far less than a cent … With 1,000 tosses left a single dollar
   takes Kelly to the goal in 98 games out of 100." So with 1,000 tosses the "19 points
   behind" concerns a start that nobody holds. The body lets the reader believe that Kelly
   needs something like 100,000 tosses to be safe. Not wrong, but misleading by omission.
10. **Units of the difference.** "64.8 percentage points", "37 points", "36.6%", "32%" and a
    lab axis from 0 to 1 are all the same quantity.
11. **The lab picture.** The opening state agrees with the page: 36.6%, $28.44, "4: 37 to 40
    tails", 8.12%, 32.49%. But the dashed line's own value (about 30.5%) is on no tile, and
    the tile under it, "All of them together, at most 32.49%", is easy to take for it.
12. **Could not judge.** In `page.md` two places read `$$1{,}000 \times \sum…$` and
    `$$2.6 \times 10^{-874}$` (long-run box and `tbl-n`). If the source has an unescaped
    dollar sign before inline maths, that may open display maths. I see only the text, not
    the rendering.

Headings against sections: all four H2 headings state what their sections show. The worked
three-toss example supports its conclusion ($500 is a worst start; every start from $500 to
just under $578.70 ties with it, and the page correctly says "a worst start"). The answers to
"Try it yourself" are right.

## Step 5. Verdict

**The three places that most need work, worst first.**

1. **"*Why are there so few numbers between the two allowances?*"** This is where I would
   stop. Split it. Keep row 1 as it is ($213, 4.7 times, 1.5³ and 1.5⁴). For row 2 give the
   facts and drop the reason: "In the next row Kelly ends with $76 and needs 13 times as
   much, about three times the shortfall of the first row, and three more tails make that
   up." Move "in proportion to its chance, so a third of the chance means a third of the
   money" into the closed box, which already argues it properly. A cheaper alternative is
   three small table columns (Kelly's money with the usual tails: $213, $76, $24; short by a
   factor of 4.7, 13, 41; tails to make it up: 4, 7, 10) in place of most of the prose.
2. **Hard start against worst start** (the opening of "From a hard start", its parenthesis
   and two footnotes, and the "other starts" paragraph). Give the hard start a name that
   describes it, such as "the even-chance start", and say in one sentence why it is hard:
   the numbers in between are the likeliest ones. Move the $59 parenthesis and its footnote
   out of the paragraph that makes the 32% bound and into the "other starts" paragraph, and
   say there why $500, with six numbers in between, is not worse. Say in the caption of
   Figure 2 that its percentages are exact and the table's are bounds.
3. **"You know such races from the running times of algorithms."** Move it below the two
   "why" paragraphs, where both rates have been earned, and replace "the first number" and
   "the second one" with their names. Say the two plain things a CS student needs: three
   more for every tenfold is what a logarithm does, as binary search takes one more step for
   every doubling; and a third as likely for every tenfold is 1/√n, because √10 ≈ 3.2.

Smaller: bring the footnote about "far less than a cent" and "a single dollar … 98 games out
of 100" into the closing section, so the reader knows what "near" and "far enough" mean for a
real stake; and choose another cover, since this one is Figure 1 again.

**Ratings for this reader.**

- Clarity of the ideas: **7 / 10**
- Ease of reading: **6 / 10**
- Wish to read the next part: **7 / 10**

**First stumble:** the three-toss paragraph ("Take a game with three tosses first"), where
64.8%, 28.8 and 36 come without their sums. The first place I had to reread: "a start that is
hard for Kelly", one section after "worst start".

**Where I would most likely stop reading:** the paragraph "*Why are there so few numbers
between the two allowances?*", at "a third of the chance means a third of the money: $76 with
400 tails."
