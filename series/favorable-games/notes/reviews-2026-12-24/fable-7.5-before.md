# Reader report: Part 7.5, "Breiman's Last Theorem" (before)

Read as the second-year student of the brief. Files read: `page.md`, `cover.png`,
`fig-gap.png`, `lab-1.png`. Numbers recomputed with
`scratch-before/check.py` (the series venv), from the rules the page itself states.

## The two places asked for

**First stumble.** "Take a game with three tosses first, and compare the two chances from a
few starts. From $300 the best chance is 36%, and Kelly has none." Six chances arrive in five
sentences and none is worked out. I remember that a ticket costs $125, but I have to rebuild
36% = 21.6% + 14.4% and $300 × 1.2³ = $518 myself, three times over, before I can agree
with anything. The working that I need is on the page, but at the very bottom, in the answer
to exercise 1.

**Most likely place to stop.** "Kelly buys a little of every ticket, in proportion to its
chance ([Part 7.4]…). A number of 4,000 tails has a chance of 0.81%, so 0.81% of Kelly's
money is in the tickets with 4,000 tails." This one paragraph holds the whole reason for the
theorem: a share of money, a price, a ratio of 123, a factor of 1.5, a twelfth power, and a
conclusion about allowances. The sentence "So Kelly could pay it too with 1/0.0081 ≈ 123
times as much money as the best plan" does not follow from anything I was told. I read it
three times, did not get it, and from here on I only believed the page.

## Step 1. The audit

| First words | Label | What is missing | How bad |
|---|---|---|:-:|
| "**Kelly** stakes 20% of their money on every toss…" (recap box) | CROWDED | Four facts in one bullet; the last, "Kelly plays on until the bell rings", means that Kelly can hold $1,000 and lose it again, and that is never said. | 1 |
| "**What the coin brings.** In $n$ tosses it lands tails $nq$ times on average, give or take $\sqrt{npq}$" | SYMBOL | The formula comes before the example; nothing says that "give or take" is the standard deviation, which a closed box later assumes. | 1 |
| "Take a game with three tosses first…" | STEP | No working for 36%, 0, 93.6%, 64.8%; the two chances from $500 (64.8% and 0) are not given at all, only their difference. | 2 |
| "From $500 the difference is 64.8 points, and no start has a larger one." | STEP | "No start has a larger one" is asserted; I can't check it without trying every start. | 1 |
| "That is the last theorem of the paper. @fig-gap draws…" | WHY | Why the difference rises from 3 tosses to 4 before it falls is never said, here or in the lab. | 1 |
| Figure and cover | WHY | The cover is the same chart as the figure, so I see the answer before the question, and then again. | 1 |
| "(And if Kelly stops at the goal, as you would? …" | WHY | It makes me doubt the main number: if a sensible Kelly is 25 points behind and not 37, why does the page study the other one? No answer. | 2 |
| "Why is the theorem true? Take a game with 100 tosses, and a start that is hard for Kelly…" | WHY | Why this start is hard for Kelly is not said; the description is about the best plan. That $28.44 wins half the time is a surprise that gets no word. | 2 |
| "With the same money Kelly is allowed only 36 tails." | STEP | No working; one line ($28.44 × 1.2⁶⁴ × 0.8³⁶ ≈ $1,080, and with 37 tails $720) would let me check it. | 1 |
| "(Kelly's worst start is not exactly the hard start. With 100 tosses it is about $59…" | LOST | "Hard start" and "worst start" are two names for nearly the same thing. And the numbers given contradict "the argument is the same": see Step 4, error 1. | 3 |
| Footnote "With 1,000 tosses the hard start is far less than a cent…" | WHY | The page opened with "You may hold $28, or $900", and now the starts that matter are less than a cent. The footnote says so and moves on; I am left asking why I should care about the theorem. | 2 |
| @tbl-hard, column "Each of these has a chance of at most" | WORD | Fine once read with the text; the table does not show the hard start in dollars. | 1 |
| "The second effect is the stronger one. So the last column shrinks…" | STEP | "Grows like log n" is asserted from 4, 7, 10 and "shrinks like 1/√n" from 8.1, 2.6, 0.81. Nobody says "plus 3 for every times 10 is what a logarithm does" or "divided by about 3.2, which is √10". | 2 |
| "*Why does each number get less likely?*" | — | Clear. The best paragraph of the page. | — |
| "*Why are there so few numbers between the two allowances?* Take the last row." | WHY | The plan (first money, then tails) is good, but I don't yet see why money and tails can be traded. | 1 |
| "Kelly buys a little of every ticket, in proportion to its chance…" | CROWDED, STEP | (a) "A number of 4,000 tails" reads oddly. (b) Why 0.81% of the money is in those tickets rests on a half-remembered line of 7.4. (c) "The best plan pays the full price for the same tickets. So Kelly could pay it too with … 123 times as much money" skips two steps: Kelly's 0.81% must equal that price, and the best plan's whole money is at least that price. (d) "One tail less" silently means "one head more". (e) Why being 130 times as rich at the end answers needing 123 times as much at the start is not said. | 3 |
| "*And what about all the other starts?*" | STEP | "There the two allowances are close together" was shown for one start only. | 1 |
| "The lab draws the largest difference, and the difference from the hard start…" | LOST | In the opening state the lab shows "The largest difference 36.6%" beside "All of them together, at most 32.49%". Nothing on the tile says that the bound is for the hard start. | 2 |
| "**Set the coin to 0.51, and slide up again.**" | WHY | "The game has to be very long" has no reason in the open text; the reason (1.04 in place of 1.5) is in a closed box. | 1 |
| "Look back at the two ways to bet…" | WORD | "The coin's edge" is not a word I kept. "Count tickets" as advice is shorthand for two earlier pages. | 1 |
| "**If the deadline is near, count tickets. If it is far enough away…**" | WHY | "Far enough" has no number. From the worst start 10,000 tosses still leave 8 points; from $500, 250 tosses were enough in 7.4. Which one is the advice about? | 2 |
| Closed box "The theorem in Breiman's letters" | SYMBOL | "The star is Kelly's, as always. Here it does not mark the best" confuses more than it helps. Otherwise readable. | 1 |
| Closed box "Why the distance … grows only like log n", "**The money.**" | WORD | "The rule of Part 5.3: the top of the bell curve is 0.399 divided by the standard deviation": I don't remember it, and 0.24 is not explained as p × q. | 2 |
| Same box, "**The tails.**" | — | Clearer than the main text, because it works with small factors (3.2 and 1.5³). This is the version I understood. | — |
| Closed box "The long run…" | SYMBOL, LOST | $N_n = N(\vec H)$, $\operatorname{binom}(n,t,\frac12)$, $z_n(h; f^*)$, $f^*$ and a formula with three logs arrive in five bullets. I skipped it, as the box allows. | 2 |
| Same box, "**On a coin close to fair, the race is slow.**" | STEP | 28, 44, 70 goes up by 16 and then by 26. I was just taught that "like log n" means the same step every time, and this is offered as the same law. | 1 |
| Exercise 4 answer, "(A program finds 15 numbers, and a difference of 1.2%.)" | WORD | Is 1.2% the real difference or the bound? (Both are 1.22%.) | 1 |

Where I understood only because I know more than the student: the 123-times step (it is a
statement about the price of a payoff under a fair coin), the claim that the best chance is a
step function of the money, and the bell-curve rule in the closed box. The student has none
of these.

## Step 2. Problems

1. **400 tosses, allowances 160 and 154, likeliest number 4.1%.** The numbers between are
   155 to 160, six of them. Each has a chance of at most 4.1%, so together at most
   6 × 4.1% = 24.6 points. The page told me ("So only four numbers make a difference … at
   most 4 × 8.1%"). (My program: the exact difference from that start is 23.4 points.)
2. **"With 100 tosses Kelly is nearly as good from every start."** No. With 100 tosses the
   largest difference is still 37 points: from about $59 the best plan wins 67.3% of the time
   and Kelly 30.7%. The theorem is about what happens as the number of tosses grows without
   end; even 100,000 tosses leave 3 points. The page told me (the figure, the footnote on
   $59, and lab step 1).
3. **Why not ten times as many numbers in between?** The distance between the two allowances
   does not depend on how many tails there are. It depends on how many times more money Kelly
   would need, and that is one divided by the chance of the likeliest number, which grows
   only about 3.2 times when the game gets ten times as long. Every tail less multiplies
   Kelly's final money by 1.5, so 3.2 times costs only about three more tails. The page told
   me, but the general version only in the closed box "Why the distance … grows only like
   log n". The open text does one row, and from it alone I could not have answered.
4. **More numbers in between, yet Kelly falls less far behind.** The difference is at most
   the count of numbers times the chance of each. The count goes 4, 7, 10 (plus 3) and the
   chance goes 8.1%, 2.6%, 0.81% (divided by about 3.2). The second is stronger: the last
   column of @tbl-hard falls from 32% to 18% to 8%, and the curve of the figure falls. The
   page told me.

## Step 3. Explain it back

Before a deadline, Kelly's 20% stake is not the best way to reach a goal, and for every length
of game there is one starting amount where Kelly is furthest behind the best plan. Breiman's
last theorem says that this largest gap shrinks to nothing as the game gets longer: on the
60% coin it is 69 points with four tosses, 37 with a hundred and 3 with a hundred thousand.
The reason is that both players win when there are few tails and both lose when there are
many, so only the numbers of tails between the two "allowances" count. In a game ten times as
long there are about three more such numbers, but each is about three times less likely,
because the chance is spread over more numbers. So their total chance falls. On a coin that
is nearly fair the same thing happens, but it takes about a hundred times as many tosses.

I could not explain to my friend why there are only three more numbers. I would say "each
tail less makes Kelly one and a half times as rich, and that adds up quickly", and hope that
they don't ask further.

## Step 4. Errors

Every number that I could recompute agrees with the page: the three-toss chances, 64.8 / 69.1
/ 67.4, $28.44, 36 tails, 8.1%, 30.5%, 54.33% and 23.86%, the worst start near $59 with 67.3%
and 30.7%, 36.6 / 18.7 / 8.2 / 3.3, all of @tbl-hard, 25 points for the Kelly who stops, the
single dollar in 98 games of 100, 41 times, all of @tbl-n, the 51% coin (28, 44, 70 and 53.0,
33.3, 17.5), and the four exercise answers. The errors are between the parts.

1. **The worst-start parenthesis contradicts "the argument is the same".** It says that from
   about $59 the best plan is allowed 41 tails and Kelly 37. That is four numbers, 38 to 41,
   so by the page's own argument at most 4 × 8.1% ≈ 32% (31.6% exactly). But its footnote
   gives 67.3% − 30.7% = 36.6 points. The missing 5 points are games with 42 tails: at $59
   the best plan also holds about two thirds of those tickets. The page defines an allowance
   as a whole number and never mentions part-groups, so a reader who checks finds a bound
   that is broken.
2. **The lab's opening state shows the same conflict.** "The largest difference 36.6%" sits
   beside "All of them together, at most 32.49%". The bound belongs to the dashed line (the
   hard start, 30.5%), but the tile does not say so, and no tile shows the dashed value.
3. **@tbl-hard says "at most 32%" and the figure says 37 points for the same game.** The
   only reconciliation is one sentence inside a closed box.
4. **That sentence is incomplete.** "With 100 and with 1,000 tosses that is a little more
   than in @tbl-hard": it is also more with 10,000 (8.2 against a bound of 8.1; lab step 1
   says 8.2%, the table says 8%) and with 100,000 (3.3 against 3.09 in @tbl-n).
5. **Units.** The prose counts differences in "points"; the lab steps, the tiles and both
   tables write "%"; the lab's axis runs from 0 to 1.
6. **@tbl-n, rounding.** 50.1% − 47.0% reads as 3.1, above the "at most 3.09%" two rows
   down. (Unrounded: 50.14 − 47.05 = 3.09.)
7. **Could not verify.** In `page.md` the long-run box and @tbl-n contain
   `$$1{,}000 \times \sum …$` and `$$2.6 \times 10^{-874}$`: a dollar sign glued to inline
   maths. I can't see from the file whether the browser shows this as "$1,000 × Σ…" or as
   broken display maths.

Headings: each agrees with its section. Figure and caption agree with each other and with
the text. The three worked examples in the exercises support their conclusions.

## Step 5. Verdict

**The three places that most need work, worst first.**

1. **"Kelly buys a little of every ticket, in proportion to its chance…"** Split it in two
   (the money, the tails), and do it on the first row and not the last, where the numbers are
   small: about 12 times the money, and 1.5⁷ ≈ 17, so at most 7 tails (counted, 4). Spell out
   the skipped step: Kelly's 8.1% has to pay what the best plan pays with all its money. Or
   move the money step into the closed box and keep only "a tail less is a factor of 1.5, and
   factors multiply fast" in the open text.
2. **Hard start against worst start.** The proof is given for one, the theorem is about the
   other, and the bridge is a parenthesis whose numbers break the bound. Either say in one
   sentence that at $59 the best plan also holds two thirds of the tickets with 42 tails, or
   cut the allowances from the parenthesis and keep only "from other starts the count is
   nearly the same". Label the lab tile "from the hard start, at most". Consider one name
   that cannot be confused with "worst".
3. **"Take a game with three tosses first…"** Cut it to one start worked in full ($500: four
   tickets, 64.8%; Kelly ends with at most $864, so 0), or move the $700 working from the
   answer to exercise 1 up to here. Three unexplained pairs of numbers are a poor first
   paragraph.

Also worth a line: the parenthesis on the Kelly who stops at the goal and the footnote on
starts below a cent both raise "why should I care" and neither answers it.

**Ratings for this reader.** Clarity of the ideas: 6. Ease of reading: 6. Wish to read the
next page: 7.
