# Part 3 after the split: a reader's review of pages 3.1 to 3.5

Reviewed on 2026-12-20, branch `post/favorable-games`, sources only (nothing under `docs/` or `_freeze/` was read, nothing was rendered).

Pages, in reading order:

- 3.1 `posts/favorable-games-fatou/index.qmd`
- 3.2 `posts/favorable-games-no-debt/index.qmd`
- 3.3 `posts/favorable-games-fair-against-kelly/index.qmd`
- 3.4 `posts/favorable-games-big-lead/index.qmd`
- 3.5 `posts/favorable-games-press-play-3/index.qmd`

## How the numbers were checked

- Arithmetic in the boxes, tables, answers and comparing sentences: recomputed with `.venv-favorable-games/bin/python`.
- The program on 3.3 and the figure code on 3.4: rerun as written, plus an exact calculation of `chase` after 100 and 400 tosses.
- The crowd lab (3.1, 3.2): `node series/favorable-games/widgets/check_part3.mjs` passes (40091/40091), and `crowdPath` was read off for gamblers 1, 2, 10 and 300.
- The play lab (3.5): `node series/favorable-games/widgets/check_play.mjs` passes (5134/5134), and the hundred gamblers of seed 1961 were followed toss by toss with `playkit.js`.

Every number not listed below came out as printed.

## The three points that were asked about

- **Fatou's lemma, page 3.2.** The statement in the closed box is correct: a quantity that is never below 0 and settles with probability 1, with means of at most 1 after every toss, has a limit whose mean is at most 1. The proof is valid. Step 1 is bounded convergence on the capped amounts, done by hand with the late gamblers. Step 2 passes the ceiling to the capped limit. Step 3 is the monotone limit as the cap rises. The two worked distances are right: `0.01 + 100/1000 = 0.11` and `0.01 + 100/1e6 = 0.0101`. The place where the floor is used is named correctly. No finding.
- **Markov's inequality, page 3.4.** Stated correctly, for every `r` above 0. The room of 1,000 gamblers is a sound argument for it. No finding on the mathematics.
- **"The only way to reach the bound", page 3.4, answer 2.** True as a statement about the values of the ratio. If the ratio is never below 0, its mean is at most 1, and the chance of `r` or more is exactly `1/r`, then `1 >= mean >= r * (1/r) = 1`, so the ratio is `r` with chance `1/r` and 0 otherwise. But the wording can be read as a false claim, and no reason is given. See findings 2 and 3.

## Findings, most serious first

### 1. Page 3.5, WRONG. Lab step 2 says the lucky gamblers do not turn up, and one does

> "The hundred lines leave it and sink." … "A mean that stays at 1 while nearly everybody sinks needs a few gamblers who are very far above 1. They are too rare to turn up among a hundred, and the growing variance is the trace that they leave in the table."

In the lab as it opens (stake 50%, seed 1961, 100 gamblers) one of them does turn up. Gambler number 14 throws 43 heads in the first 50 tosses and 76 in the first 100. Their ratio to Kelly is 547 at toss 50, 293 at toss 100, 5,198 at toss 116, 358 at toss 250 and 24 at toss 300. The table's column for the hundred shows it: their average ratio is 3.3 at toss 100, not below 1, and it is above 1 at 245 of the tosses from 2 to 283 (12.7 at toss 150). Only by toss 400 are all hundred behind Kelly, with an average of 0.0000488. So for the first half of the run the reader watches one line far above the amber line, reads a hundred's average above the formula's 1, and is told that such gamblers are too rare to see. The counts that the step quotes are right (92 behind after 100, all after 500, your ratio `1.4 × 10⁻¹¹`, variance 1.45 and 7,794).

Proposed replacement for the step:

> 2. **Press *Play* and let the game run to toss 500.** The amber line is the mean of the ratio, and it stays at 1. Nearly all of the hundred lines leave it and sink. After 100 tosses, 92 of the hundred gamblers are behind Kelly. One line stays high for a long time. It belongs to gambler number 14, who has 293 times Kelly's money after 100 tosses. That one gambler holds the hundred's average at 3.3, above the formula's 1. A mean that stays at 1 while nearly everybody sinks needs gamblers like this one, fewer of them and further out at every toss. By toss 400 the hundred have none left. All of them are behind Kelly, and their average is about 0.00005. The formula's mean is still 1. It now rests on gamblers who are too rare to turn up among a hundred, and the growing variance is the trace that they leave in the table: 1.45 after ten tosses and 7,794 after 100. Your own ratio after 500 tosses is $1.4 \times 10^{-11}$.

If this text is taken, `series/favorable-games/widgets/check_play.mjs` (the Part 3 block) needs matching assertions for gambler 14, the average of 3.3 and the average at toss 400.

### 2. Page 3.4, UNCLEAR. The heading says one gambler reaches the bound, and the page shows two

> "## One gambler reaches the bound, and most stay far below it"

Two sections later the all-in-once gambler reaches it too ("A chance of 60% needs 1.667 or less, which is just what the all-in-once gambler gets"), and answer 3 says "this gambler is on the bound too". "Most" is not shown either: the section's own sentence says "Many strategies", on the strength of two. The word "bound" is used here for the first time and is never named. And the sentence that points at the figure says "with these gamblers under it", while the five all-in dots lie on it.

Proposed:

- After "This is **Markov's inequality**." add: "We call $1/r$ *the bound* for a lead of $r$."
- Heading: "Betting everything reaches the bound, and many strategies stay far below it"
- "@fig-bound draws the bound, with the all-in gambler on it and the other two under it."

### 3. Page 3.4, UNCLEAR. Answer 2: "one result" and "the only way"

> "The all-in gambler puts all of the mean into one result, and that is the only way to reach the bound."

The claim is true (see above), but the reader cannot check it, and "result" was used on 3.3 for the result of a toss. Read that way the next answer contradicts it: the all-in-once gambler is on the bound, and after two tosses their mean sits on two ways that the tosses can land. What has to be single is the value of the ratio.

Proposed:

> 2. It is on the bound. For a lead of 6.25 the bound is $1/6.25 = 0.16$, and that is the all-in gambler's chance exactly. To reach the bound for a lead of $r$, a ratio must be $r$ with chance $1/r$, and 0 the rest of the time. That alone is a mean of $r \times 1/r = 1$, which is all the mean there is. A ratio between 0 and $r$ would use up some of the mean and add nothing to the chance. A ratio above $r$ would use up more than the lead needs. The all-in gambler's ratio is 6.25 or nothing.

### 4. Page 3.1, UNCLEAR. "Runs out at the 14th toss", and the lab keeps gambler number 1 until the 15th

> "(Our line of 1,000 runs out of lucky gamblers at the 14th toss. …)" and, in answer 2, "On the 60% coin it took until the 14th."

By the text's rule this is right: `1000 × 0.6^13 = 1.31` and `1000 × 0.6^14 = 0.78`, less than one gambler. But the lab on the same page rounds (`crowdValue` in `favkit.js` tests `(g − 0.5)/1000 < 0.6^n`). Set the gambler number to 1, and the lower panel shows money after 14 tosses, 1,276 times Kelly's, and 0 from the 15th. The step before sends the reader to do exactly this kind of check with gambler number 10.

Proposed for the parenthesis:

> (Our line of 1,000 runs out of lucky gamblers at about the 14th toss. By then the chances leave 0.8 of a gambler. The lab counts that as one, so its gambler number 1 lasts one toss longer. But a mean is worked out from chances, and a chance never runs out. …)

### 5. Page 3.4, UNCLEAR. The long-run claim is proved only for a ratio that settles

> "Suppose that the ratio settles with probability 1 …" and then, in bold, "**In the long run too, no strategy has more than a one-in-ten chance of ending up ten times as rich as Kelly.**"

The bold sentence drops the "suppose". A reader who stops here does not learn that settling is unproved until page 3.5, and may fairly ask what happens to a ratio that never settles.

Proposed opening for the section:

> What about the long run? Part 4 shows that every strategy's ratio to Kelly settles, with probability 1. Take that on trust for now, and call the number where it settles the *final ratio*.

### 6. Pages 3.2 and 3.1, UNCLEAR. Kelly's factor of 2p arrives without its step

3.2: "they hold \$2 against Kelly's $2p$ dollars, which is a ratio of $1/p$." The box on 3.2 gives $f^* = p - q$ and the factors 1.2 and 0.8, and never says $2p$. 3.1: "multiplies Kelly's by $1 + f^* = 2p$", with no reason. Only the box on 3.3 has the reason.

Proposed, 3.1:

> … each toss doubles the all-in gambler's money and multiplies Kelly's by $1 + f^*$. That is $1 + p - q$, which is $2p$ because $q = 1 - p$.

Proposed, 3.2, in the box's bullet on the Kelly gambler: add "In letters a head multiplies Kelly's money by $1 + f^* = 2p$, because $q = 1 - p$."

### 7. Pages 3.2 and 3.4, UNCLEAR. The exercises use "odds of 3" without saying what they pay

3.2, question 2: "Take the 40% coin of Part 2, at odds of 3, where Kelly stakes 10%." The answer needs \$3 for an all-in win and 1.2 for Kelly's head. Neither is on the page or in its box. 3.4 opens its exercise with the same sentence, and answer 3 needs the same two numbers. Page 3.1 and page 3.3 both spell them out.

Proposed, both pages:

> Take the 40% coin of Part 2, at odds of 3: a winning dollar brings back \$3. Kelly stakes 10% on it, so a head multiplies Kelly's money by 1.2 and a tail by 0.9.

### 8. Page 3.3, UNCLEAR. "Steady stake" is never defined

It first appears in a heading ("Every other steady stake falls behind Kelly, and its mean does not show it"), then carries the section, exercise 3 and three rows of the table on 3.5. Parts 1 and 2 do not use the term (no match in their nine pages).

Proposed, as the section's opening:

> A mean of 1 looks like a draw with Kelly. It is not one. Take a gambler with a *steady stake*, which is the same fraction $f$ at every toss.

### 9. Page 3.3, UNCLEAR. The growth rate of the ratio skips its one step

> "Your ratio has a growth rate too. It is yours minus Kelly's, $\mu(f) - \mu(f^*)$."

The reader has $\mu$ as the mean of the log of a factor, and is not told why dividing turns into subtracting.

Proposed:

> Your ratio has a growth rate too. One toss multiplies the ratio by your factor divided by Kelly's, and the log of a quotient is the difference of the logs. So the ratio's growth rate is yours minus Kelly's, $\mu(f) - \mu(f^*)$.

### 10. Page 3.3, UNCLEAR. "Such a ceiling" points at nothing

> "For a gambler who bets everything, the mean of the ratio to Kelly is exactly 1 after every toss. Part 3.1 found that. Part 3.2 found what such a ceiling is worth: …"

No ceiling has been mentioned. The sentence before is about a mean of exactly 1.

Proposed:

> [Part 3.2](../favorable-games-no-debt/) found what a mean that is never above 1 is worth: when nobody can owe money, the mean of the long run cannot be above 1 either.

### 11. Page 3.2, UNCLEAR. "Breiman proves that a mean is at most 1"

> "A lot hangs on the answer. Breiman proves that a mean is at most 1. If the long run could beat its means, that would tell us nothing about where a gambler ends up."

Which mean? Page 3.5 states Breiman's theorem as a statement about the mean of the long run itself, so the worry here is about our route to it, through the means along the way.

Proposed:

> A lot hangs on the answer. Part 3.3 will show that the mean of a gambler's ratio to Kelly is never above 1 along the way. If the long run could beat its means, that would tell us nothing about where the gambler ends up.

### 12. Page 3.5, UNCLEAR. The third thing "worth knowing" has to be read twice

> "The tosses are independent and each factor has the mean 1. So the mean of the squared ratio is the mean of one squared factor, to the power $n$. One squared factor has the mean 1 plus its variance, and taking away the square of the mean, which is 1, leaves the variance."

Two means and two variances share the last sentence, and no number anchors it.

Proposed:

> - **The third row's variance comes from the first row's.** Part 1.5 found the variance of a fortune in the same way. The ratio after $n$ tosses is a product of $n$ factors, and the tosses are independent. So the mean of the squared ratio is the mean of one squared factor, multiplied by itself $n$ times. The mean of one squared factor is its variance plus the square of its mean. Its mean is 1, so that is $1 + (f - f^*)^2/(4pq)$, which is 1.09375 at a stake of 50%. Now take away the square of the ratio's own mean, which is 1 again. What is left is the variance: $1.09375^{10} - 1 = 1.45$ after ten tosses.

### 13. Page 3.5, UNCLEAR. "62 gamblers in 100" sits above a lab where the count is 53

> "After those ten tosses, 62 gamblers in 100 are behind Kelly."

The 62 is the chance (`P(h <= 6) = 0.618` for ten tosses). The lab right below follows exactly 100 gamblers and has a tile for the gamblers behind Kelly. At toss 10 it reads 53.

Proposed:

> After those ten tosses the chance of being behind Kelly is 62%. (Among the lab's hundred it happens to be 53.)

### 14. Page 3.2, UNCLEAR. The caption of the debt figure claims equal areas that the figure draws once

> "Everybody behind them is \$1 ahead. After every toss the area below 0 is as large as the area above it."

The code draws five blocks below 0 and one grey strip above it, from place 31 to place 1,000. That strip is the picture after five tosses only. Against the block for one toss (500 wide, \$1 deep) the visible area above 0 is 969, not 500.

Proposed caption ending:

> Everybody behind a block is \$1 ahead. The grey strip shows them after five tosses: 969 gamblers with \$1 each, against 31 who owe \$31 each. After every toss the two areas are equal. After one toss they are 500 gamblers who owe \$1 and 500 who are \$1 ahead.

### 15. Page 3.1, NIT. Lab step 2 says the lower panel "has the answer" of 99.23

> "The lower panel has the answer: nine tosses, and by then they hold 99.23 times Kelly's money."

The toss slider stops at 5, so no tile ever shows toss 9. The panel shows nine dots and an axis.

Proposed:

> Count the dots in the lower panel: nine tosses. By then they hold $(5/3)^9 = 99.23$ times Kelly's money. The tenth toss takes all of it.

### 16. Page 3.3, NIT. Answer 3 uses "the brink", which the box does not list

> "(A stake of 30% is past the brink of this coin, 20.4%. …)"

The number is right (0.2039). The term is from Part 2.2 and is not in "What you need".

Proposed:

> (This rival's own growth rate is below 0 too, so their own money shrinks away as well. Part 2.2 called the stake where that starts the brink. On this coin it is 20.4%.)

### 17. Page 3.3, NIT. "As in Part 1" is attached to a letter that Part 1 never used

> "Call your factor $V_k$ and Kelly's $V_k^*$, as in Part 1."

$V_k^*$ does not occur in Parts 1 or 2.

Proposed: "Call your factor $V_k$, as in Part 1, and Kelly's factor $V_k^*$."

### 18. Page 3.5, NIT. "One ratio in four forms", and the first row is not the ratio

The intro and the heading say four forms of the ratio. The note under the heading says "several forms, and with it the factor". The table has the factor of one toss and the ratio in three forms.

Proposed heading: "One factor and three forms of the ratio, side by side". Proposed intro: "This page puts it in one table of four rows: the factor of one toss, and the ratio in three forms."

### 19. Pages 3.2, 3.3 and 3.4, NIT. Small gaps in the boxes

- 3.2 and 3.3 use "with probability 1" in the box and the body. Only the box on 3.1 says what it means. Add to each: "*With probability 1* means that there is no chance of anything else."
- 3.4's box says "0 for ever with chance $q$" and never says what $q$ is. Change the first sentence to "a coin that lands heads with chance $p$ and tails with chance $q = 1 - p$, at even money".

No box lists anything that its page does not use.

### 20. Page 3.2, NIT. The first section repeats the intro almost word for word

Intro: "The mean of the long run was *smaller* than the means along the way." First section, 120 words later: "For the all-in crowd, the mean of the long run was *smaller* than the means along the way. Could it also be larger?" The box between them says it a third time.

Proposed opening for the section: "Could a crowd have a mean of 0 after every toss, and still end with every gambler ahead?"

### 21. Page 3.1, NIT. The box gives $6.19 and the page argues from "20% at every toss"

The page says twice that the mean of the all-in crowd grows by 20% at every toss. The box gives only the mean after ten tosses.

Proposed for the bullet: "… After one toss the mean of their money is $0.6 \times 2 = 1.20$ dollars, so it grows by 20% at every toss. After ten tosses it is \$6.19, although 0.6% of the crowd hold \$1,024 each and the rest hold nothing."

## Sequence

The closing pointer of each page matches the opening of the next, and the four questions listed on 3.1 are answered on the pages that it names. The promise on 3.3 that Part 4.1 writes the folding argument out as a proof is kept (`posts/favorable-games-martingales/index.qmd`). Nothing is explained twice at length. The one loose end is finding 5.

## House rules

No semicolons and no dash punctuation in the prose of any of the five pages. No maths in headings. "Stake" and "bet" are used as the rule asks. Letters before numbers holds wherever there is a formula. No finding.

## Verdict per page

- **3.1: yes.** About 2,300 words of prose, one figure, one lab. Most useful change: finding 4, so that the lab and the "14th toss" agree.
- **3.2: yes,** with the proof box left for a second sitting. Most useful change: finding 6, the step to $2p$.
- **3.3: no.** It is the longest page by a third (about 4,500 words with code), with a tree, a program in two languages, two closed boxes and an exercise that asks for a drawn tree. Allow 40 minutes. Most useful change: say before the any-odds box that a first reading can skip it, since nothing later on the page uses it. After that, finding 8.
- **3.4: yes.** Most useful change: findings 2 and 3 together, so that the heading and answer 2 say what the page shows.
- **3.5: yes,** as a lab page for a reader who has done 3.1 to 3.4. Most useful change: finding 1.
