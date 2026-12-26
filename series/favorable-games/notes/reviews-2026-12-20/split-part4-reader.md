# Part 4 after the split: a reader's review of pages 4.1 to 4.5

Reviewed on 2026-12-20, branch `post/favorable-games`, sources only (nothing under `docs/` or `_freeze/` was read, nothing was rendered, no post was edited).

Pages, in reading order:

- 4.1 `posts/favorable-games-martingales/index.qmd`
- 4.2 `posts/favorable-games-freeze-a-lead/index.qmd`
- 4.3 `posts/favorable-games-the-trader/index.qmd`
- 4.4 `posts/favorable-games-ratio-settles/index.qmd`
- 4.5 `posts/favorable-games-press-play-4/index.qmd`

## How the numbers were checked

- Arithmetic in the boxes, tables, captions, answers and comparing sentences: recomputed with `.venv-favorable-games/bin/python`.
- The three programs (`mean_ratio`, `freeze`, `buy_low_sell_high`) and the figure code of 4.3 and 4.4: rerun as written.
- The table of 4.2 (a lead at the end, a lead at some time) and the climb tables of 4.4 and 4.5: an exact count of my own, toss by toss, over the number of heads, the number of climbs and whether the trader is copying.
- The lab on 4.4: `node series/favorable-games/widgets/check_part4.mjs` passes (7966/7966). It covers rivals 84 and 9, the 5.26, 45.9, 4.73, 1.6% and 19.9%.
- The lab on 4.5: `node series/favorable-games/widgets/check_play.mjs` passes (5138/5138). It covers the 25 and 44 gamblers, 25.3% and 43.0%, the 76, 29 and 7 of the level sweep, and the 0.59 climbs.
- Breiman's Theorem 2 was read in `series/favorable-games/paper/breiman-1961.pdf`. The quotation, page 72 and "the martingale theorems" on page 73 are right.

Every number not listed in the findings came out as printed. Among them: 16.7 / 25.3, 4.0 / 42.3 and 0.0 / 43.0 (exact: 43.049% after 1,000 tosses and after 20,000), 2.403 and 0.526, the climbs of the figure on 4.3 (tosses 55 to 113, 188 to 214, 242 to 358, a fourth purchase at 388, ratios 2.22, 4.94, 10.38 and 4.9 at the end), 45.6 / 20.5 / 9.1 / 3.9 / 1.6, the six chances of $M$ (0.54417, 0.25039, 0.11453, 0.05180, 0.02295 and 0.01616), mean 0.8172, variance 1.3959, and 1.84 / 1.39 / 1.18 and 0.77 / 0.88 in the table of 4.5.

## The four points that were asked about

1. **Page 4.2, the exercise with a lead of 1.5.** All the numbers are right. The lead is reached in head-head-head and head-head-tail only, with chance 0.36. At the end it is 0.216. The frozen version ends at 1.5625 (0.36), 0.977 (0.288), 0.488 (0.288) and 0.244 (0.064), and the mean is exactly 1. Answer 3 is right: 70% is above $1/1.5 = 66.7\%$. One sentence of answer 1 gives a false reason. See finding 1.
2. **Page 4.3, answer 3.** The argument is correct, with probability 1. A steady stake of 50% adds $0.6 \log 1.25 + 0.4 \log 0.625 = -0.0541$ a toss to the log of the ratio, so by the law of large numbers the rival's ratio goes to 0. Then it is at or above the upper level for a last time. After the last sale (or from the start, if there is none) the trader is waiting, and a ratio that goes to 0 must fall to the lower level once more. So there is one more purchase, and it is never sold. From then on the trader's ratio is a fixed multiple of the rival's, so it goes to 0 too. A simulation agrees: 4,000 games of 3,000 tosses each, with the levels 0.7 and 1.2 and with 0.5 and 1. Every trader was copying at the end, and every trader's ratio was below 0.001 (the median was about $10^{-70}$). The mean of 1 after every toss does not contradict this. It is a mean that escapes. What is wrong is the wording, not the mathematics. See finding 3.
3. **Page 4.4, the exercise.** All right. $1/0.9 = 1.111$, $0.9^5 = 0.590$, $0.9^{43} = 0.0108$, $0.9^{44} = 0.0097$, so 44 climbs. For the 10% stake $-0.0522 + 0.0471 = -0.0051$, and $(1.1/1.2)^{600} \times 1.125^{400} = 0.0061$. For two all-in tosses $4/1.44 = 2.778$ and $0.36 \times 2.778 = 1$.
4. **The proof over pages 4.1 to 4.4.** Every step is sound, and every step is on the page that the later pages name.
   - *The fold, 4.1.* Base case, one-toss step and induction are right. For a coin without an edge the step "the next fold starts from numbers that are no higher" is the right argument, since a mean of smaller numbers is smaller. One thing is asserted and not shown on this page: that the number left at the start is the mean of the whole game. See finding 6.
   - *Ville's inequality, 4.2.* The equivalence is exact: the old strategy has been at 2 or more at some time in the first $n$ tosses exactly when the frozen version is at 2 or more after toss $n$. The frozen version is a strategy with stakes between 0 and 1, so its mean is at most 1 and Markov's inequality applies. The step from every $n$ to "ever" is right (chances that rise and stay below $1/2$).
   - *Two ways not to settle, 4.3.* The split is complete. A ratio either passes every number or stays below some number. If it stays below some number and does not settle, its low points and its high points stay apart, and two levels fit between them. Both levels are above 0, which the bound needs.
   - *The bound for climbs, 4.3 and 4.4.* The trader starts at 1, stands still while waiting, and is multiplied by at least $b/a$ over each climb, whatever happens inside it. So $m$ climbs put the trader at $(b/a)^m$ or more at some time, and Ville's inequality gives $(a/b)^m$. The trader's stakes depend only on the tosses so far. The closed box on all pairs of levels is correct: pairs of fractions can be listed, and a listed sum of zeros is 0.
   - *Fatou's lemma, 4.4.* Used correctly: the ratio is never below 0, its mean is at most 1 after every toss (4.1), and it settles with probability 1 (first half), so the mean of the number where it settles is at most 1. Part 3.2 is the page that holds the lemma.

## Findings, most serious first

Counts: 2 WRONG, 9 UNCLEAR, 9 NIT.

### 1. Page 4.2, WRONG. Answer 1 gives a false reason

> "Every other way stays below 1.5: after a tail the ratio is at most 0.625, and two more heads bring it only to $0.625 \times 1.25^2 = 0.977$."

After head, tail the ratio is $1.25 \times 0.625 = 0.781$, which is above 0.625. So the sentence does not cover the ways that start head, tail, and a reader who checks it on head-tail-head finds it false. The conclusion is right: in the six other ways the ratio never gets above 1.25.

Proposed replacement for the two sentences:

> Every other way has a tail among its first two tosses. Before that tail the ratio is at most 1.25. After it the ratio is at most $1.25 \times 0.625 = 0.781$, and one more head brings it only to 0.977. So every other way stays below 1.5.

### 2. Page 4.5, WRONG. "Two rows have a number and no formula"

> "Two rows have a number and no formula, because no simple formula exists: the largest ratio, and the variance of the frozen version."

Three rows have such cells. The row of $M$ has "no formula" under the variance and under the standard deviation, and only a bound under the mean. The same paragraph also says that the second column "writes every distribution as equations", but rows two to four give a bound there, not a distribution.

Proposed replacement:

> Some cells have a number and no formula, because no simple formula exists: all three cells of the largest ratio, and the variance and standard deviation of the frozen version and of the number of climbs. For the mean number of climbs there is only a bound. In the second column, rows two to four also give a bound. The distribution itself depends on the strategy, so the numbers under the bound are for one gambler.

### 3. Page 4.3, UNCLEAR. Answer 3 points at the wrong rival, says "must" and uses a fact that the box does not list

> "In @fig-trader that happens at the fourth purchase, and the trader falls from 10.4 to 4.9. And for this rival it must happen in the end. A steady stake of 50% grows more slowly than Kelly, so the rival's ratio sinks toward 0. There is a last purchase, the rival never gets back to the upper level, and the trader sinks with them."

Four stumbles. (a) "This rival" follows a sentence about the figure, whose rival stakes 30%, and the next sentence says 50%. (b) "Must" is true only with probability 1. (c) That a steady stake other than Kelly's sinks toward 0 is from Part 3.3, and the box "What you need from Parts 4.1 and 4.2" does not have it. (d) Why there is a last purchase, and why it is never sold, is skipped. The argument itself is correct (point 2 above).

Proposed replacement for the end of the answer:

> In @fig-trader that happens at the fourth purchase, and the trader falls from 10.4 to 4.9. For a rival with a steady stake it happens in the end, with probability 1. Take the rival of question 1, who stakes 50%. That stake grows more slowly than Kelly's 20%, so the rival's ratio shrinks toward 0 ([Part 3.3](../favorable-games-fair-against-kelly/)). From some toss on it stays below the upper level, so the trader never sells again. But it also falls to the lower level once more, so the trader buys one last time. From then on the trader copies the rival for ever, and sinks with them.

Proposed new line for the box (and "six more things" becomes "seven", and the box title "from Parts 3, 4.1 and 4.2"):

> - **Every steady stake other than Kelly's falls behind.** It grows more slowly than Kelly, so with probability 1 its ratio to Kelly shrinks toward 0 ([Part 3.3](../favorable-games-fair-against-kelly/)). Only answer 3 uses this.

### 4. Page 4.5, UNCLEAR. Why adding up the "or more" chances gives the mean is skipped, twice

> "For any two levels the bounds $(a/b)^m$ add up to $a/(b - a)$, so that is the most that the mean number of climbs can be."

> Lab step 4: "Add these chances up, $1/2 + 1/4 + 1/8 + \dots = 1$, and you have a bound on the mean"

The reader knows the mean as "each value times its chance, added up". Nothing in the series so far says that the chances of 1 or more, 2 or more, 3 or more also add up to the mean. Without that step the cell "at most $a/(b - a)$" comes from nowhere.

Proposed replacement for the sentence in the box:

> Add up the chances of 1 climb or more, of 2 or more, of 3 or more, and so on. A game with 3 climbs is counted in the first three of these chances and in no other. So it is counted 3 times, which is just what the mean asks for, and the sum is the mean number of climbs. For the rival of the table it is $0.456 + 0.205 + 0.091 + 0.039 + 0.016 + \dots = 0.82$. Each of these chances is at most its bound $(a/b)^m$, and the bounds add up to $a/(b - a)$. So the mean number of climbs is at most $a/(b - a)$.

And in step 4: "Add these bounds up, $1/2 + 1/4 + 1/8 + \dots = 1$. The box over the lab showed that this is a bound on the mean: whatever the strategy, the mean number of climbs is at most 1."

### 5. Page 4.4, UNCLEAR. From "on average the log falls" to "the ratio shrinks to nothing" needs the law of large numbers, and the box does not have it

> "So on average, one toss adds $0.6 \log 1.25 + 0.4 \log 0.625 = -0.054$ to the log of the ratio, and in the long run the ratio shrinks to nothing."

> Answer 2(b): "That is below 0, so the ratio settles at 0 with probability 1."

The box defines the growth rate as a mean and says where it is largest. It does not say that a growth rate below 0 means shrinking toward nothing with probability 1. That is the law of large numbers, from Part 1.2, and a reader who has only this page cannot make the step. "Part 1 showed that it is below 0" also has no link, and the box title names Parts 3 and 4 only.

Proposed replacement for the box item (title: "What you need from Parts 1, 3 and 4.1 to 4.3"):

> - **The growth rate.** $\mu(f) = p \log(1 + f) + q \log(1 - f)$ is the mean of the log of one toss's factor, and $\log$ is the natural logarithm. In a long game the log of your money grows by about $\mu(f)$ a toss, with probability 1. That is the law of large numbers ([Part 1.2](../favorable-games-growth-rate/)). So a growth rate below 0 means that the money shrinks toward nothing. The growth rate is largest at Kelly's stake $f^* = p - q$ ([Part 1.3](../favorable-games-stake-your-edge/)), and $\mu^*$ is short for $\mu(f^*)$.

And in the bullet: "… $= -0.054$ to the log of the ratio. By the law of large numbers the log then falls without end, with probability 1, and the ratio shrinks to nothing."

### 6. Page 4.1, UNCLEAR. The page never says why the folded number is the mean of the whole game

> "At the start of the tree we were left with the mean ratio of the whole game, and it was 1."

The proof shows that `mean_ratio` returns the ratio that it was given. The theorem is about the mean of the ratio after $n$ tosses. The link between the two is that folding in steps gives the same number as "each end value times its chance, added up". Part 3.3 said so in a bracket. On this page it is only asserted, here and in the docstring of the program, and it is the one step of the induction that a careful reader cannot check.

Proposed addition after the quoted sentence:

> Why is that last number the mean of the whole game? Follow one box on the right, say 2.083. The first fold multiplies it by 0.6, and the last fold multiplies it by 0.6 again. So it enters the last number as $0.36 \times 2.083$, and 0.36 is the chance of two heads. In the same way every box on the right enters with its own chance. That is the mean: each value times its chance, added up.

### 7. Page 4.4, UNCLEAR. A sentence that has to be read twice

> "There are endlessly many pairs of levels to choose from, and the ratio must not keep crossing even one of them."

"Must not … even one" reads as a rule that the ratio has to obey, and the double negative hides the point.

Proposed replacement:

> There are endlessly many pairs of levels. A ratio that settles keeps crossing none of them. Could a ratio keep crossing at least one pair? That has a chance of 0 too, and the box shows why.

### 8. Page 4.2, UNCLEAR. $F_n$ is introduced in front of the wrong list, and never used

> "We write $F_n$ for the ratio of the frozen version after $n$ tosses:" (followed by the two steps that define the frozen version)

The colon promises something about $F_n$, and the list is about what the strategy does. The letter does not come back anywhere on the page.

Proposed: end the sentence before it ("… its *frozen version*:"), and put the letter where it does some work, after the two bullet points of the next section:

> In letters, write $F_n$ for the frozen version's ratio to Kelly after $n$ tosses. Chance decides it, so it gets a capital letter. The old strategy has been at 2 or more at some time in the first $n$ tosses exactly when $F_n$ is 2 or more.

### 9. Page 4.3, UNCLEAR. $M$ is defined and never used, and $m$ is used and never defined

> "We write $M$ for the number of climbs in a game. Chance decides it, so it gets a capital letter."

> Recap: "So $m$ climbs would put the trader $2^m$ times ahead of Kelly at some time"

$M$ does not appear again on 4.3 or on 4.4. The general statement with $m$ is never made in the body of 4.3. It first appears in the recap, and page 4.4 opens by quoting it as a result of 4.3.

Proposed addition under the table of bounds:

> In letters: for every whole number $m$, the chance that $M$ is $m$ or more is at most $1/2^m$.

### 10. Page 4.5, UNCLEAR. "Or better" does not say better for whom

> "**The climbs behave like a run of heads on a fair coin, or better.**"

Better could mean more climbs or fewer. The comparison also holds only for the levels 0.5 and 1, which the heading does not say.

Proposed replacement:

> **From 0.5 to 1, many climbs are no more likely than a long run of heads on a fair coin.**

### 11. Page 4.5, UNCLEAR. The largest ratio: $k$ is not defined, and 1.84 counts the start

> "$\max_{k \le n} S_k/S_k^*$, the largest ratio that a strategy reaches in the first $n$ tosses" … "1.84 for that gambler in ten tosses"

The letter $k$ is in no table of letters of Part 4, and the row does not say whether the start counts. The numbers do count it: with the ratio of 1 at the start the mean is 1.8377, the variance 1.3912 and the standard deviation 1.1795. A reader who takes the largest of the ten ratios after a toss gets 1.7756, 1.5112 and 1.2293.

Proposed replacement for the first cell:

> $\max_{k \le n} S_k/S_k^*$, the largest ratio that a strategy has had so far: at the start, where it is 1, or after any of the first $n$ tosses

And a row for the table of letters: "$k$ | the number of a toss up to now, from 0 (the start) to $n$ | the largest of $S_k/S_k^*$ for $k = 0, 1, \dots, n$".

### 12. Page 4.1, NIT. A heading that says more than its section

> "## On a coin without an edge, a fold can only lower the mean"

The section says "the number in the box, or less", and its own fair coin gives exactly the number in the box.

Proposed: "On a coin without an edge, a fold never raises the mean".

### 13. Page 4.3, NIT. A heading that leaves out one of the section's two cases

> "## A ratio that never settles keeps crossing two levels"

The section's first case is a ratio that passes every number, and such a ratio need not cross any pair of levels again and again.

Proposed: "A ratio that never settles passes every number, or keeps crossing two levels".

### 14. Page 4.2, NIT. A heading that has to be read twice

> "## The frozen version turns at some time into at the end"

Without marks, "turns at some time into" reads as a statement about when something turns.

Proposed: "Freezing turns “at some time” into “at the end”".

### 15. Page 4.3, NIT. The same question is asked twice within twenty lines

> Opening: "This page turns that bound on the question that Part 3 left open. Why does a gambler's ratio to Kelly settle?"

> First section: "Now for the question that Part 3 left open. Why does the ratio settle?"

Proposed: cut the two sentences in the first section, and start it with "To settle means to close in on one number."

### 16. Page 4.1, NIT. "Edge" is not in the box, and one clause stumbles

> "**On every coin with an edge, the mean of the ratio to Kelly is 1 …**" (the box only says "a coin with $p$ above one half")

> "There the Kelly gambler stakes nothing, because as always so far, heads is the only side that anybody may bet on."

Proposed for the box, in the item on the Kelly gambler: "Your edge is $p - q$. A coin has an edge when that is above 0, so when $p$ is above one half."

Proposed for the sentence: "There the Kelly gambler stakes nothing. So far in this series nobody may bet on tails, and a bet on heads has no edge."

### 17. Page 4.5, NIT. A semicolon in the table of letters

> "the number of climbs that chance brings in a game; $m$ is one of its values"

Proposed: "the number of climbs that chance brings in a game, and $m$ is one of its values".

### 18. Page 4.4, NIT. The numbers come before the letters

> "Take two levels that are closer together, 0.8 and 1. …" and only then "In letters, call the lower level $a$ and the upper level $b$"

The house rule asks for the general case first. Proposed order for the section:

> There is nothing special about 0.5 and 1. Call the lower level $a$ and the upper level $b$, both above 0. One climb multiplies the trader's ratio by at least $b/a$, and $m$ climbs multiply it by at least $(b/a)^m$. By Ville's inequality the chance of ever being that many times as rich as Kelly is at most $(a/b)^m$. So that is the bound for $m$ climbs or more. Take the levels 0.8 and 1. A climb multiplies the trader's ratio by at least $1/0.8 = 1.25$, and two climbs by at least $1.5625$. So the bound for two climbs is $0.8^2 = 0.64$, and for three it is $0.8^3 = 0.512$.

(Page 4.2 does the same with 2 before $r$. There the example carries the whole argument, so it is not listed as a finding of its own.)

### 19. Page 4.4, NIT. Answer 2(b): 0.006 does not look like "takes its time"

> "It takes its time: after 1,000 tosses a gambler with 600 heads still holds 0.006 times Kelly's money."

0.006 reads as next to nothing, so "still" puzzles. It is slow only next to another stake.

Proposed: "It takes its time. After 1,000 tosses with 600 heads this gambler holds 0.006 times Kelly's money. A gambler who stakes 50% would hold $3 \times 10^{-24}$ times Kelly's money after the same tosses." (Computed: $1.25^{600} \times 0.625^{400} = 3.1 \times 10^{-24}$.)

### 20. Page 4.5, NIT. In lab step 4 the reader changes sides without being told

> "**Click the row $M$.** It counts your climbs from 0.5 to 1."

On 4.3 and 4.4 the reader was asked to be the trader, and $M$ counted the rival's climbs. The lab has no trader.

Proposed: "It counts your climbs from 0.5 to 1. Here you play the rival's part, and no trader is shown."

## Stand-alone check, page by page

- **4.1.** The box has every fact that the page uses, apart from the word "edge" (finding 16). Nothing in it is unused.
- **4.2.** Complete. `always_half` and `mean_ratio` are both listed and both called. Nothing unused.
- **4.3.** The four names from the programs are complete (`always_half`, `mean_ratio`, `ratio_path`, `KELLY`). Missing: the Part 3.3 fact that answer 3 rests on (finding 3). Nothing unused.
- **4.4.** All seven items are used. Missing: the law of large numbers (finding 5).
- **4.5.** No box, as on the lab page 3.5. The list "this is where it came from" does the job. The table needs the two steps of findings 4 and 11.

## Sequence check

- Every closing pointer matches the opening of the next page: 4.1 to 4.2 (a lead at some time), 4.2 to 4.3 (why the ratio stops swinging), 4.3 to 4.4 (other levels, and where it settles), 4.4 to 4.5 (the table and the lab).
- The four questions listed at the top of 4.1 are answered on the pages that it names. "Two such functions will do all the work" is delivered by `freeze` and `buy_low_sell_high`.
- Links between pages point at the right page and the right anchor: `#tbl-bounds` on 4.3, `#tbl-ever` on 4.2, `#letters` on 1.5, 2.4, 3.5 and 4.5, `#play-lab` on 1.5. Fatou's lemma, the all-in-once gambler and the doubling system are on Part 3.2, Markov's inequality on Part 3.4, the escaping mean on Part 3.1, as the pages say.
- Nothing is promised and not delivered. Nothing is explained twice at length across pages. The only repeat within a page is finding 15.

## House rules

One semicolon (finding 17). No dash punctuation in prose, and no maths in headings. "Stake" and "bet" are used as the rule asks. Capital letters are random variables ($F_n$, $M$), small letters known values ($x$, $r$, $a$, $b$, $m$). Letters before numbers holds on 4.1 and in the table of 4.5, and is broken once on 4.4 (finding 18).

## Verdict per page

- **4.1: yes.** About 2,200 words of prose, one figure, one program. Most useful change: finding 6, the one sentence that ties the fold to the mean of the whole game.
- **4.2: yes.** About 2,200 words, two tables, one figure, one program. Most useful change: finding 1, so that the answer a student checks first is true.
- **4.3: yes,** but it fills the half hour (about 2,550 words and an exercise with three parts). Most useful change: finding 3, the rewrite of answer 3 with its line in the box.
- **4.4: no.** About 3,100 words of prose, three closed boxes, a lab with three steps, a quoted theorem with its gloss, and an exercise with three parts. Allow 40 to 45 minutes. Most useful change: move the section "How close is the bound?" with its table, lab and three steps (about 600 words) to page 4.5, which is the lab page and already carries the same chances in the row of $M$. Then 4.4 runs from "any two levels" straight to the theorem. After that, finding 5.
- **4.5: yes,** as a lab page for a reader who has done 4.1 to 4.4. Most useful change: finding 4, the step from the "or more" chances to the mean.
