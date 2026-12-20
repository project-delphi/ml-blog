# Reader review of Part 2 in four pages (2.1 to 2.4)

Reader: a second-year CS or maths student at a middle-ranked university, reading each page top to bottom, code cells included.

Files read:

- `posts/favorable-games-fractions/index.qmd` (2.1)
- `posts/favorable-games-the-brink/index.qmd` (2.2)
- `posts/favorable-games-one-bet-at-a-time/index.qmd` (2.3)
- `posts/favorable-games-press-play-2/index.qmd` (2.4)
- the five pages of Part 1, skimmed for what the reader already knows
- `series/favorable-games/widgets/playkit.js` and `favkit.js`, for the labs' defaults and seed

Method. Every number in the boxes, tables, exercise answers, lab steps and comparing sentences was recomputed with `.venv-favorable-games/bin/python`. The seeded numbers of the 2.4 lab (five losses in a row, 195 heads, a total growth of 3.42, \$30.50, 5 gamblers below the start) were replayed in node from `luck(100, 500, 1961)` in `playkit.js`. Nothing under `docs/` or `_freeze/` was read, and nothing was rendered. Line numbers are those of the `.qmd` files on branch `post/favorable-games` on 2026-12-20.

Count: 4 WRONG, 10 UNCLEAR, 7 NIT.

All four closing pointers match the opening of the next page. Every number not listed below agreed with the recomputation, to the digits printed. No semicolon, no dash punctuation and no maths in a heading was found in the prose of the four pages.

## Findings, most serious first

### 1. Page 2.1, WRONG. "The rarer the win, the smaller the stake" is false as written, and the page's own exercise contradicts it

Where: sentence 3 of "Part 2.1 in three sentences" (line 255), and the last sentence of the frontmatter `description` (line 4).

> At the best stake a win grows your money by exactly your edge, so the rarer the win, the smaller the stake.

Why: it holds only among bets with the same edge, as in the table of four bets above it. The exercise right under it breaks it. The coin that lands heads half the time at odds of 3 wins less often than the 60% coin at even money, and its best stake is larger: $(0.5 \times 3 - 1)/2 = 25\%$ against 20%. A reader who checks the summary on the exercise finds the opposite of what the summary says.

Replace with:

> 3. At the best stake a win grows your money by exactly your edge. So among bets with the same edge, the rarer the win, the smaller the stake.

And in the description: "Among bets with the same edge, the rarer the win, the smaller the stake."

### 2. Page 2.4, WRONG. "Both rules need a strategy that does not look" contradicts Part 1.4, where means add always

Where: third note under the table (line 93).

> Both rules need a strategy that does not look at how earlier tosses landed. If it does, a stake depends on earlier tosses, and so the log factors are no longer independent.

Why: Part 1.4 states the first rule as "The mean of a sum is the sum of the means, always", and only the second with "if the parts are independent". The reason given here (independence) is the reason for the variance rule alone. A reader who remembers Part 1.4 stops here.

Replace with:

> Means add always. Variances add only for independent parts, and that needs a strategy that does not look at how earlier tosses landed. If it does look, a stake depends on earlier tosses. Then the log factors are no longer independent, and $\overline{\mu}_n$ is no longer a number that you know before the game.

### 3. Page 2.4, WRONG. The page says Part 2 "brought in" four random variables and sends the reader to Part 2.1 for the factor and the log factor

Where: the first sentence (line 55), the first bullet of the list under it (line 61), and the sentence over the letters box (line 139).

> The three pages of Part 2 brought in four random variables: what a dollar brings back, the factor, the log factor, and the average of your log factors when the bets change.

> What a dollar brings back, the factor and the log factor are from [Part 2.1].

> The box below lists the letters that Part 2 added.

Why: only $D_k$ is new. $V_k$, $W_k$ and $\overline{W}_n$ are Part 1.2's letters, and the box of Part 2.3 says so ("Three letters and a law from Part 1.2"). Part 2.1 never writes "log factor", $V_k$ or $W_k$, so a reader who follows the pointer finds nothing under those names. The letters box lists $\mu(f)$, $f^*$, $f_c$, $V_k$, $W_k$ and $\overline{W}_n$ as added, and all six are in Part 1.5's table. It leaves out two letters that Part 2 did add: the cut $c$ and $\sigma_k$.

Replace with:

> Part 2 used four random variables. One is new: what a dollar brings back. The other three are the factor, the log factor and the average of your log factors. They come from Part 1.2, and Part 2 took them to any odds and to bets that change.

> - What a dollar brings back is from [Part 2.1], and so are the two values of the factor at any odds.
> - The names "factor" and "log factor" are from [Part 1.2]. The box at the top of [Part 2.3] repeats them.

> The box below lists the letters that Part 2 uses. Some are Part 1's letters, now at any odds.

Add two rows to the letters table:

> | $c$ | the friend's cut, which divides the odds by $1 + c$ | 0 until you set it |
> | $\sigma(f)$, $\sigma_k$ | the standard deviation of one log factor, and of the log factor of toss $k$ | $\sigma(0.1) = 0.141$ |

### 4. Page 2.3, UNCLEAR. "The best strategy" is shown only among strategies that do not look back, and the page does not say so

Where: "So make every bet as good as it can be" (lines 183 to 191) and sentence 3 of the summary (line 211).

> So the best strategy gives every bet its own best stake, or nothing if the bet has no edge

Why: two paragraphs earlier the law needed "you do not choose your stakes by looking at how earlier tosses landed". So the gambler who bets more after a win has not been compared with anyone. The page then says "the best strategy" without the limit. The limit is first admitted on Part 2.4 ("One gambler that Part 2 left out"). A careful student asks the question here and gets no answer on this page.

Add after "or nothing, if that bet has no edge." (line 189):

> One warning. The law above needs stakes that do not look at how earlier tosses landed, so those are the only strategies that we have compared. A gambler who bets more after a win, or doubles up after a loss, is not covered yet. Part 2.4 names that gambler, and Part 3 takes them up.

And in the summary: "3. So among strategies that do not look back, the best one gives every bet its own best stake, or nothing if the bet has no edge. A stake past the brink has to be paid for by the other tosses."

### 5. Page 2.2, UNCLEAR. The box uses "the gambler in the middle" and never says who that is

Where: the box, second bullet (line 67). Used again in exercise 2 (line 535) and its answer ("throws 5 heads and 5 tails").

> After $n$ tosses the gambler in the middle holds $e^{n\mu(f)}$ times the starting money.

Why: the boxes of 2.1 and 2.3 both define this gambler and say that they win a share $p$ of the tosses. The box of 2.2 does not, and the exercise needs exactly that fact.

Add a bullet to the box:

> - **The gambler in the middle.** Line up a crowd of gamblers from poorest to richest, and take the one halfway along. That gambler wins a share $p$ of the tosses. After $n$ tosses they hold $e^{n\mu(f)}$ times the starting money.

and cut the sentence "After $n$ tosses the gambler in the middle holds…" from the growth-rate bullet.

### 6. Page 2.4, UNCLEAR. The page has no box, and it uses three things that it never states: the formula for $\mu(f)$, the cut, and the two coins of Part 2.3

Where: "$\mu(f)$ is the growth rate of the bet" (line 76), "no cut" and "Let Play move the cut" (lines 116 and 120), "the strategy that stakes 20% on the 60% coin and nothing on the 45% coin" (line 94).

Why: the list at the top says where each thing came from, but it does not say what it is. The page's own table gives the mean of $W_k$ only as the name $\mu(f)$. The cut is in the title, and its one definition is inside lab step 3 of Part 2.2. The 45% coin appears with no word that both coins pay even money and are tossed in turn.

Add a box after the list at the top:

> ## What you need from Parts 2.1 to 2.3
>
> A bet wins with chance $p$ and loses with chance $q = 1 - p$. Its **odds** $o$ are the dollars that a winning dollar brings back, with your own dollar included. You stake the fraction $f$ of the money that you hold.
>
> - **The growth rate.** It is the mean of one log factor: $\mu(f) = p \log\bigl(1 + (o - 1)f\bigr) + q \log(1 - f)$.
> - **The best stake and the brink.** The best stake is your edge over the profit on a winning dollar, $f^* = (po - 1)/(o - 1)$. The brink $f_c$ is the stake above 0 at which the growth rate is back at 0.
> - **The cut.** A bookmaker keeps a part of what a win owes you. A cut of $c$ divides the odds by $1 + c$. With a cut of 5%, odds of 2 become $2/1.05 = 1.905$.
> - **Two coins in turn.** Part 2.3 tossed a 60% coin and a 45% coin in turn, both at even money. Its best strategy staked 20% on the first and nothing on the second, and it grew at 0.0101 per toss.

### 7. Page 2.2, UNCLEAR. The cut, a new idea, is defined inside step 3 of a lab's to-do list

Where: "Try four things", step 3 (line 520), an eleven-sentence item.

> **Give the friend a cut.** Real bookmakers do not pay in full. The part that they keep is their **cut**, and it divides your odds by 1 plus the cut. …

Why: a reader who skips the lab, or only plays with it, never meets the definition. The cut is not in the page's three sentences, and Part 2.4 depends on it. Inside a numbered task the definition, the worked number, the instruction and the conclusion all run together.

Move the definition out, as a paragraph before "Try four things":

> Real bookmakers do not pay in full. The part that they keep is their **cut**, and we write it $c$. A cut divides your odds by $1 + c$. With a cut of 5%, they hand over \$1 for every \$1.05 that they owe you. So a winning dollar at even money brings back $2/1.05 = 1.905$ dollars, and not 2. The lab has a slider for the cut.

Step 3 then reads:

> 3. **Give the friend a cut.** Go back to the 60% coin at odds of 2, and set the cut to 5%. The best stake falls from 20.0% to 15.8%, and the brink falls from 38.9% to 30.9%. A small cut takes a big bite, because it comes straight out of your edge, which drops from 20 cents to 14. The edge is gone when $1 + c$ reaches $po$. On this coin $po = 1.2$, so a cut of 20% takes the whole edge, and the bet with it.

### 8. Page 2.4, UNCLEAR. The heading says "The same four", but the lab plays six rows, and its picture opens on one that is not in the table

Where: heading "The same four, in a game that you can play" (line 97), and step 2 (line 119).

> The picture draws the total growth $L_n$.

Why: the lab's table has $D_k$, $V_k$, $W_k$, $\overline{W}_n$, $L_n$ and $S_n$ (`playkit.js`, `part2`), and the picture tracks $L_n$. Neither $L_n$ nor $S_n$ is in the table of this page or in its letters box, and step 2 quotes both ("Your own total growth is 3.42, and your dollar has become \$30.50"). The sentence "some of them are rows of @tbl-rv" does not say which are not.

Rename the heading "The same bet, in a game that you can play", and replace "and some of them are rows of @tbl-rv" (line 104) with:

> Four of them are the rows of @tbl-rv. The other two are from Part 1. Your total growth $L_n = W_1 + \cdots + W_n$ is the log of the number that has multiplied your money. Your fortune $S_n$ is your money itself, which is $e^{L_n}$ dollars when you start with \$1.

### 9. Page 2.1, UNCLEAR. The mean factor $1 + (po - 1)f$ is asserted for "any bet" one section before the page works out what a win multiplies your money by

Where: line 171.

> On any bet the mean factor is $1 + (po - 1)f$, which is 1 plus the edge times the stake, because every dollar that you stake brings back $po$ on average.

Why: three stumbles in one sentence. "Mean factor" is Part 1.2's term and is not in the box. The formula comes before its two numeric cases, and before $1 + (o - 1)f$ exists on this page. And the "because" skips the step from "a dollar brings back $po$" to the formula. It also says "every dollar that you stake", where the series keeps "stake" for the fraction.

Replace the paragraph and the lines around the two bullets with:

> Compare one toss of each coin at a stake of 20%. Take the mean of the factor: each of its two values times its chance. Part 1 called this the mean factor. It is what the average of a big crowd is multiplied by at each toss.
>
> - On the 60% coin your money is multiplied by 1.2 or by 0.8, and the mean factor is $0.6 \times 1.2 + 0.4 \times 0.8 = 1.04$.
> - On the 40% coin it is multiplied by 1.4 or by 0.8, and the mean factor is $0.4 \times 1.4 + 0.6 \times 0.8 = 1.04$ again.
>
> Both are $1 + 0.2 \times 0.2$, which is 1 plus the edge times the stake. That holds for any bet. You keep $1 - f$, and the $f$ that you put on comes back as $po \times f$ on average. Together that is $1 - f + pof = 1 + (po - 1)f$. The means agree because the edges agree.

### 10. Page 2.2, UNCLEAR. The paragraph asks why the drag eats half of the gain, and answers a different question

Where: line 175, which opens "Why does the drag eat half of the gain at the best stake, and not a third?" (line 169).

> So the best stake is halfway to the brink, at $p - q$.

Why: the paragraph shows that the top of the parabola is halfway between its two zeros. It never puts the best stake back into the gain and the drag, so "half of the gain" is left for the reader to work out. The numeric check ("the drag should be $0.2^2/2 = 0.02$") gives the drag, and not the gain beside it.

Add after "So the best stake is halfway to the brink, at $p - q$.":

> At that stake the gain is $(p - q) \times (p - q)$, and the drag is $(p - q)^2/2$. That is half of the gain, and it is the half that the question asked about.

and extend the check: "At a stake of 20% the gain is $0.2 \times 0.2 = 0.04$. The drag should be $0.2^2/2 = 0.02$, half of that, and the table says 0.0199."

### 11. Page 2.4, UNCLEAR. The variance 0.0395 arrives with no working

Where: the fourth note under the table (line 94).

> Each of the 100 tosses with a stake has a variance of 0.0395, and each of the other 100 has none.

Why: the only variance of a log factor worked on this page is 0.0199, for another coin and another stake. The reader has to guess that 0.0395 is $\sigma(0.2)^2$ on the 60% coin at even money, and then compute it. "0.0101" two sentences later is also unexplained on this page.

Replace with:

> Each of the 100 tosses with a stake has the variance $\sigma(0.2)^2$ of the 60% coin at even money. That is $pq$ times the square of the distance between the two logs: $0.24 \times (\log 1.2 - \log 0.8)^2 = 0.24 \times 0.4055^2 = 0.0395$. On the other 100 tosses you stake nothing, so the log factor is always 0 and its variance is 0. Together that is 3.95. Divide by $200^2$ and take the root: $\sqrt{3.95}/200 = 0.0099$. So after 200 tosses the average of the log factors is 0.0101, the $\overline{\mu}_{200}$ that Part 2.3 worked out, give or take 0.0099.

### 12. Page 2.2, UNCLEAR. The lab uses "the break-even chance", which is not in the box

Where: lab step 2 (line 519), and the lab's tile "Break-even chance".

> At 0.33 both dots lie on the floor, because the chance has dropped below the break-even chance of 1/3.

Why: Part 2.1 defines the break-even chance $1/o$. The box of 2.2 lists the edge and stops there.

Extend the box's bullet on the edge:

> - **The edge.** A dollar that you bet brings back $po$ on average, so it earns $po - 1$. That is your edge. You have an edge when $p$ is above $1/o$, the **break-even chance**.

### 13. Pages 2.2, 2.3 and 2.4, UNCLEAR. "Step" is used for a log factor, and no box says so

Where: 2.2 line 123, 2.3 lines 161 and 210, 2.4 line 94.

> You may wonder whether the two can be compared, because the gain is a share of your money and the growth rate is a step in a log.

> the average step of Part 1

Why: "step" is Part 1.2's picture of a staircase. None of the three boxes carries it over. In 2.2 the sentence has to be read twice even with it, because "a step in a log" is not a phrase that Part 1 used.

In 2.2 replace with:

> You may wonder whether the two can be compared, because the gain is a share of your money and the growth rate is a mean of logs. For small numbers they are nearly the same thing. A growth rate of 0.0201 multiplies your money by $e^{0.0201} = 1.0203$ per toss, which adds 2.03%.

In the box of 2.3, add to the last bullet: "Part 1 called a log factor a *step*, and $\overline{W}_n$ your average step."

### 14. Page 2.3, WRONG (small). $20 \times 0.0294$ is 0.588, and the answer writes 0.589

Where: answer 2 (line 227).

> So the strategy grows at $(0.0589 + 0)/2 = 0.0294$ per toss. After 20 tosses the gambler in the middle holds $e^{20 \times 0.0294} = e^{0.589} = 1.80$ dollars.

Why: the unrounded rate is 0.029446, so 0.589 is the true exponent, but the line as printed does not multiply out. A student who checks it gets 0.588. Halving 0.0589 by hand also gives 0.02945, which rounds to 0.0295.

Replace with:

> So the strategy grows at $(0.0589 + 0)/2$ per toss, which is half of 0.0589. After 20 tosses the total growth is $10 \times 0.0589 + 10 \times 0 = 0.589$, and the gambler in the middle holds $e^{0.589} = 1.80$ dollars.

### 15. Page 2.1, NIT. The second heading states the rule that the third section derives

Where: "## The best stake is your edge divided by the profit on a winning dollar" (line 109).

Why: the section under it tries five stakes and finds that 10% is the best of them. The words "edge divided by profit" do not appear in it. The rule is derived and stated in the next section, "The formula, for any chance and any odds".

Rename the two headings:

> ## With the same edge, the 40% coin deserves half the stake
>
> ## The formula: your edge divided by the profit on a winning dollar

### 16. Page 2.1, NIT. A forward reference with a new letter interrupts the definition of the edge

Where: line 88.

> (The table in [Part 2.4] calls what the dollar brings back $D_k$: it is $o$ with chance $p$ and 0 with chance $q$, and its mean is $po$.)

Why: it sits between "which we write $po$" and "You paid \$1 for it, so", the two halves of one argument. The $k$ has no meaning yet on this page.

Cut it from line 88, and put this after the sentence "On the 60% coin it is $0.6 \times 2 - 1 = 0.2$, exactly the same.":

> The table in [Part 2.4] gives what a dollar brings back a letter of its own, $D_k$, for the dollar on toss $k$.

### 17. Page 2.2, NIT. "With another number in place of the 1/2" does not say which number

Where: line 175.

> Bets at other odds work the same way, with another number in place of the $1/2$.

Why: the table above has two rows for the 40% coin at odds of 3, and the reader cannot check the claim on them.

Replace with:

> At other odds the drag is still close to a number times $f^2$, and only the number changes. On the 40% coin at odds of 3 it is 1.1. At a stake of 10% that gives $1.1 \times 0.1^2 = 0.011$, and the table says 0.0103.

(The number is $\bigl(p(o - 1)^2 + q\bigr)/2 = (0.4 \times 4 + 0.6)/2 = 1.1$. At a stake of 20% it gives 0.044 against the table's 0.0393.)

### 18. Page 2.3, NIT. The table of one toss puts the numbers before the letters

Where: the table "One toss before it lands, in numbers and in letters" (lines 143 to 149), and its caption.

Why: the house rule is the general case first. The paragraph above the table does give the letters first, but the table's columns run "Toss 7" and then "Toss $k$".

Put the two "Toss $k$" columns on the left and the two "Toss 7" columns on the right, and make the caption "One toss before it lands, in letters and in numbers."

### 19. Page 2.1, NIT. The caption counts five dots, and the figure has six

Where: caption of the figure of stakes (line 143).

> The dots are the five stakes of the table.

Why: the code also draws a purple dot at the top of the 60% coin's curve (line 154).

Replace with: "The teal dots are the five stakes of the table, and the purple dot is the best stake of the 60% coin."

### 20. Page 2.4, NIT. The sentence about the switch has to be read twice

Where: line 123.

> The switch *Picture* shows every stake at once on your own coins, as in Part 1.

Replace with:

> The switch *Picture* has a second view. It keeps your own 500 tosses, and it shows what they would have given you at every stake at once, as in Part 1.

### 21. Page 2.3, NIT. "Bet" is used for a fraction

Where: line 191.

> Look at the bet in front of you, work out its best stake, and bet that.

Replace with: "Look at the bet in front of you, work out its best stake, and stake that."

## Verdict per page

**2.1, Edge Over Profit.** Yes. About 2,570 words of prose, one derivation, three short tables and one figure. The box covers what the page uses, except the mean factor (finding 9). The change that would help most: qualify "the rarer the win, the smaller the stake" with "among bets with the same edge" (finding 1), because it is the sentence the reader takes away and the exercise under it says the opposite.

**2.2, Twice the Best Stake Is Too Much.** No, not in 30 minutes with the lab. The prose is about 2,640 words, but the page carries the rule of thumb, the gain and the drag, the parabola, a closed proof, a binary search in two languages, a 3D lab with four tasks and three exercises. The change that would help most: take the cut out of lab step 3 and give it a short paragraph of its own (finding 7), or move it to Part 2.4, whose title carries it. The box also needs the gambler in the middle and the break-even chance (findings 5 and 12).

**2.3, One Bet at a Time.** Yes. About 2,150 words, and the box lists everything that the page uses and nothing that it does not. The change that would help most: say on this page that the argument compares only strategies that do not look back at earlier tosses (finding 4).

**2.4, Press Play: Any Odds, with a Cut.** Yes for the time, about 2,150 words and a lab. No for standing alone: it has a list of sources in place of a box, and it uses $\mu(f)$, the cut, $L_n$ and the two coins of Part 2.3 without stating them. The change that would help most: add the box of finding 6.
