# Part 5 after the split: a reader's review of pages 5.1 to 5.7

Reviewed on 2026-12-20, branch `post/favorable-games`, sources only (nothing under `docs/` or `_freeze/` was read, nothing was rendered, no post was edited).

Pages, in reading order:

- 5.1 `posts/favorable-games-magnitude/index.qmd`
- 5.2 `posts/favorable-games-shortfalls-add-up/index.qmd`
- 5.3 `posts/favorable-games-the-helper/index.qmd`
- 5.4 `posts/favorable-games-the-splitter/index.qmd`
- 5.5 `posts/favorable-games-the-learner/index.qmd`
- 5.6 `posts/favorable-games-endless-list/index.qmd`
- 5.7 `posts/favorable-games-press-play-5/index.qmd`

The brief said that the table of random variables on 5.7 is included from `series/favorable-games/tables/`. There is no such folder. The include on 5.7 line 57 is `series/favorable-games/_rv-table.qmd`, which holds only the CSS for the table. The table itself is in 5.7, lines 70 to 81, and that is what was checked.

## How the numbers were checked

- Arithmetic in the prose, tables, boxes, exercises and answers: recomputed with `.venv-favorable-games/bin/python`, from the formulas on the pages, without the series' helpers. The script is in the session scratchpad.
- Exact distributions: the learner's gap, its mean log and its median, the splitter's gap, the 101-candidate splitter's gap, the mean shortfall of the learner on each toss, and all three columns of every row of `@tbl-rv`, as sums over the number of heads.
- The four new figures (`fig-sums`, `fig-interest`, `fig-stake`, `fig-learner`) and `fig-shortfall`: their cells were run as written, saved as pictures in the scratchpad, and looked at. Every assert in them passes.
- The lab on 5.6: `node series/favorable-games/widgets/check_part5.mjs` passes (439437/439437). It covers the tiles 21, 2.0, 2.75 and 0.69 after 1,000 tosses, 205, 2.0, 5.05 and 0.69 after 100,000, the 52% coin (far from 0.69 after 1,000, at 0.69 from 10,000 on, 5.03 after 100,000), and the 1.15 per factor of ten on every coin of the slider.
- The lab on 5.7: `node series/favorable-games/widgets/check_play.mjs` passes (5138/5138). It covers 0.54, 1.05 and 36 ahead, 2.69, 2.34 and 10 ahead, the tile 377, the variances 0.0023 and 0.00048, your guess 0.578 and 0.606, the bottom of the valley at 20%, and 2.55 and 27.
- Breiman's Theorem 3 was read in `series/favorable-games/paper/breiman-1961.pdf`. The quotation on 5.2 and "p. 73" are right, word for word. "Two results from Doob's book" is right: Breiman's reference [7] is Doob 1953, used at pp. 319–320 (a martingale theorem) and p. 324 (the conditional Borel–Cantelli lemma).

Every number not listed in the findings came out as printed. Among them:

- **5.1:** all eight rows of `@tbl-sitting` (1.382 at the end); 1.22, 7.49 and 56 (exactly the middle Kelly gambler, since $mp$ is a whole number of heads); 20 misses in a million tosses and 1.50; $2^{99}$ has 30 digits; −0.0800, 0.1335, 0.0054 (exact 0.005387), 1.0054; 0.02014, 0.01475, 0.00539; all of `@tbl-shortfall`; "a quarter" (0.252) and "a hundredth" (0.0102); 0.0052 against 0.0051. Exercises: 0.0607, 0.0216, 8.7 (exactly the game with 70 heads), 100 squares, 1.68, 0.0060 and 0.0015, exact 0.0056 and 0.0014, "more than a million".
- **5.2:** 0.0105; 5.4 and "about 220" (exact 5.387 and 218.5); 0.105 for 60%; the stakes 40, 24, 20.4, 30, 20.4 and 20.004%; all twelve numbers of `@tbl-sums`; "about 0.2" a decade (0.175, 0.193, 0.193, 0.192, 0.192, against $0.0833 \times \log 10 = 0.192$); the fast sum's limit 0.161031, so "never lifts it to 0.162" is right; 0.083; all of `@tbl-blocks`; $\mu(0.3) = 0.0147$ and $\mu(0.1) = 0.0150$; the all-in-once gap 0.6. Exercises: 0.216, 1.167, 0.75, 1.24 $= e^{0.216}$ (exact, since seven heads in ten is the mean), and question 2 (the first sum stops at 0.0103, the second grows).
- **5.3:** `@tbl-interest`; 0.16% and 0.45%; the head-and-tail check (0.9375, 0.8789, 0.8736, 1.0061); "about half as fast" in the long run ($2 \times 0.00132 / 0.00539 = 0.49$); 1.00007 and 1.00016, "about 25 times" (23.5 and 27.9); all fourteen cells of `@tbl-leak`; "about a third" (0.37 and 0.30); the two rules with 0.06, on a grid of 400,001 stakes from −99.999% to 99.999% (the worst ratio is 0.0607, at a stake of 96.9%; on the tails side the worst is 0.175); $\log\frac13 = -1.10$. Exercises: 1.0019, 1.0035, 0.00189, 1.89, 6.6, −0.0053.
- **5.4:** all eight rows of `@tbl-splitter`; 0.191, 0.038, 0.153, 13.4%; $1.5^{10} = 58$, 19.3%; 19.99%; 5.06 and 13.4%; 1.670; "typically ten ahead after 50 tosses" and "twenty after 100" (the median head counts are 30 and 60); the program's 0.1340 and 0.1999. Exercises: 0.823, 0.151, 0.974, 1.646, 1.690, 0.269, 27.6%, 5.44; 16.6%, −0.0610, 0.0811, $e^{8.11} = 3{,}328$.
- **5.5:** 0.598 and 19.6%; all eight rows of `@tbl-learner-game`; −0.128 and 0.148; 0.0049 and 0.0005 (exact 0.00488 and 0.000499); all ten numbers of `@tbl-learner` (0.5443, 1.6073, 2.7495, 3.8999, 5.0511; 2.207, 6.740, 20.853, 64.835, 205.489, so "205 times" is right); the footnote's 0.020, 0.065, 0.073, 0.070; "from about toss 50 on" (0.0097 against 0.0100); 17% to 23%; 4.9 and half a point; 0.98; 0.96 and 1.92; 0.65 and 0.32; 0.2508 and 2.76; 0.399, 0.67 and 80%; 0.81; $e^{2.75} = 15.6$; 16.5%, 4.0%, 1.1%, 0.3%. Exercises: 3/5, 218, 70, 69.4, 64.8, 0.35, 1.4.
- **5.6:** the program's 0.134, 0.333 and 0.333 (the 101 candidates are within $10^{-7}$ of Laplace's rule); the typical gap of the 101-candidate splitter, 21.06 against the learner's 20.85 after 1,000 tosses and 90.96 against 91.57 after 20,000, so "21 for both" and "92 and 91" are right; that splitter is at 101.0 after 100,000. Exercises: \$0, \$1/3, \$2/3, 66.7%, 33.3%, 34.0% (exactly 0.3399), 1,540, 2.37 million.
- **5.7:** all 24 numbers of `@tbl-rv` (row 4: 1.935, 0.0609, 0.247; row 5: 5.809, 5.187, 2.278; row 8: 0.01526, 0.0000485, 0.00696); "about 380" (377.2); 54 and 10; 19.6 ± 9.6 and 20.0 ± 1.0; 1.011, and the mean factor of the ratio is exactly 1; `@tbl-all` (220 against 218.5, 21, 1.22, 0.161, 0.69); the examples in the table of letters (1.382, 0.0147, 0.0054, 0.0153, 2/3).

Not checked: the lab pictures themselves (no browser was opened; the numbers come from the two check scripts), Rissanen 1984 and Kakutani 1948 (not read; the statement on 5.5 matches the known form of Rissanen's Theorem 1, $(k/2)\log n$ for all coins but a set of chance 0, with $k = 1$), and the rendered pages.

## Verdict per page

| Page | Sits in 30 minutes? | Words (body + boxes and captions) | Wrong | Stumble | Small |
|---|---|---|:-:|:-:|:-:|
| 5.1 What One Toss Costs | yes, 30 to 35 | 1,936 + 798 | 1 | 0 | 0 |
| 5.2 Add Up the Shortfalls | yes, about 30 | 1,303 + 1,102 | 1 | 1 | 2 |
| 5.3 Why Good Luck Cannot Save You | yes, if the two proof boxes stay closed (25); 40 with them | 1,217 + 1,907 | 0 | 3 | 4 |
| 5.4 The Splitter | yes, about 30 with the program | 1,477 + 764 | 0 | 2 | 2 |
| 5.5 Learning the Coin from Nothing | yes, but full: 35 with both boxes | 1,530 + 1,419 | 0 | 4 | 2 |
| 5.6 A List Without End | yes, 25 to 30 with the lab | 976 + 769 | 0 | 0 | 2 |
| 5.7 Press Play | yes, as a lab page, 35 to 40 | 627 + 1,742 | 2 | 0 | 5 |

A finding that spans pages is counted once, on the page where most of its fix goes (finding 2 on 5.7, finding 5 on 5.2, finding 12 on 5.5, finding 31 on 5.3).

- **5.1: yes.** The cleanest page of the part. One table, one figure, one closed box, and every number holds. Most useful change: finding 4, so that the last answer's arithmetic works with the digits it prints. The letter $m$ needs a decision (finding 2).
- **5.2: yes.** Most useful change: finding 5, one paragraph saying that "on average, the log of the gap is the sum of your shortfalls" also holds, as a mean, for a gambler who looks back. Three later pages lean on it.
- **5.3: yes,** as long as the proofs stay optional, which the page says they are ("No later page needs them"). Most useful change: finding 7, the answer to exercise 3, whose argument assumes the luck fails. Then finding 14, the figure.
- **5.4: yes.** Most useful change: finding 10, the box item that gives Kelly's stake a sign that is wrong for the 40% coin.
- **5.5: yes,** at the top of the half hour. Most useful change: finding 9, one sentence about the dives in the figure, where one learner is seven times as rich as Kelly at toss 3,652. Then finding 8, a new case for exercise 1.
- **5.6: yes.** The shortest page. Nothing wrong. Most useful change: finding 28, saying that the learner *is* the splitter with every chance on the list, exactly.
- **5.7: yes,** as a lab page for a reader who has done 5.1 to 5.6. Most useful change: findings 1 and 2, two false sentences about the tables.

## Findings, most serious first

Counts: 4 WRONG, 10 STUMBLE, 17 SMALL.

### WRONG

### 1. Page 5.7, line 66. "Three rows have numbers and no formula"

> "Three rows have numbers and no formula, because no short formula exists."

Two rows have "no short formula" in their cells: the splitter's gap (row 4) and the learner's gap (row 5). Every other row has a formula in all three columns, and the last row has formulas with "about", which the next sentence covers. A student who counts finds two.

Proposed replacement:

> Two rows have numbers and no formula, because no short formula exists: the splitter's gap and the learner's gap.

### 2. Page 5.7, line 169. The letters $m$ and $d$ are not "only in the box about the interest"

> "| $m$, $d$ | only in the box about the interest: the helper's number, and how far yours is away from it | 1.25 and 0.05 for a stake of 30% and a head |"

Both letters have other meanings in the body of Part 5, and the table gives neither:

- $m$ is the number of missed tosses on 5.1, line 103 ("So after $m$ missed tosses the typical gap is $e^{m \mu^*}$") and in its summary, line 213 ("sit out $m$ tosses, and the typical gap is $e^{m \mu^*}$").
- $d$ is how many more heads than tails there have been on 5.4, lines 111 to 153 ("say that heads are $d$ ahead of tails"), in its formula, its figure's assert and its summary, line 258.

And line 156 says "The letters of Parts 1 to 4 keep their meaning", but $m$ was a number of climbs in Part 4.5's table. So $m$ has three meanings over Parts 4 and 5, and $d$ two within Part 5. A student who looks up $d$ while on 5.4 finds the helper's distance, which has nothing to do with heads.

Proposed:

- On 5.4, write the lead as $h - t$, which row 4 of `@tbl-rv` on 5.7 already does: "In letters: say that there have been $h$ heads and $t$ tails. Then the heads gambler has $(p/q)^{h - t}$ times as much as the tails gambler, and your stake on heads is $f^* \times \frac{(p/q)^{h - t} - 1}{(p/q)^{h - t} + 1}$." Then "With $h - t = 4$ on our coin", "As $h - t$ grows", "$\frac{2}{1 + (q/p)^{h - t}}$", and in the summary "when heads are $h - t$ ahead". The asserts in `fig-stake` use a Python name, which can stay.
- On 5.1, drop the letter: "So each missed toss multiplies the typical gap by $e^{\mu^*} = 1.02$. For 10 missed tosses the log is $10 \times 0.0201 = 0.201$ …" and in the summary "every toss that you sit out multiplies the typical gap by $e^{\mu^*}$". ($e^{0.020136} = 1.0203$.)
- On 5.7, the row then reads: "only in the box about the interest on Part 5.3: the helper's number, and how far yours is away from it. (In Part 4, $m$ was a number of climbs.)"

### 3. Page 5.2, line 197. $1.167^{10}$ is 4.69, not 4.67

> "After ten heads it stops at $1.167^{10} = 4.67$."

$1.167^{10} = 4.685$, which prints as 4.69. The 4.67 is $(7/6)^{10} = 4.672$. A student who checks with the 1.167 on the page gets the last digit wrong. (The other product in the answer holds either way: $1.167^7 \times 0.75^3 = 1.244$ and $(7/6)^7 \times 0.75^3 = 1.241$.)

Proposed: "A head multiplies the gap by $1.4/1.2 = 7/6 = 1.167$ … After ten heads it stops at $(7/6)^{10} = 4.67$."

### 4. Page 5.1, line 234. $1{,}000 \times 0.0014$ is 1.4, not 1.44

> "The first half is right: one toss costs only 0.0014. … In the middle game each toss multiplies the gap by about $e^{0.0014}$. After 1,000 tosses that makes $e^{1.44} = 4.2$, and after 10,000 tosses $e^{14.4}$, which is more than a million."

With the printed 0.0014 the student gets $e^{1.4} = 4.1$ and $e^{14} = 1.2$ million. The 1.44 comes from the unprinted 0.001445. The conclusion holds either way.

Proposed: print the third digit, in answers 3 and 4: "(The exact shortfalls are 0.0056 and 0.00144.)" and "one toss costs only 0.00144 … about $e^{0.00144}$. After 1,000 tosses that makes $e^{1.44} = 4.2$ …".

### STUMBLE

### 5. Pages 5.2, 5.3, 5.5, 5.6, 5.7. "The mean of the log of the gap is the sum of the shortfalls" is given for planned stakes only, and then used for gamblers who look back

5.2 proves it for planned stakes, and says so:

> 5.2, line 66: "Say that you plan all your stakes before the game. Then [Part 2.3] has the answer already …"
> 5.2, line 180: "For stakes that are planned before the game, the mean of the log of the gap after $n$ tosses is the sum of the $n$ shortfalls."
> 5.3, line 55 (box): "For stakes that are planned before the game, the mean of the log of the gap is the sum of the shortfalls so far"

Part 2.3, where the fact comes from, even names the condition: "you do not choose your stakes by looking at how earlier tosses landed." But every gambler after 5.2 looks back, and four places use the fact for them:

- 5.3, line 209: the frozen version freezes on its own shortfalls, so it looks back, and "the argument above holds for it". The argument above starts with "Say that your shortfalls never add up to more than 5. Then the mean of the log of the gap is never above 5" (line 152).
- 5.5, line 107 and `@tbl-learner`: "The shortfalls add up to, on average", followed by "(The numbers are exact. The formula behind them is in a box below.)" The box gives a formula for the gap. Getting from the gap to the mean sum of the learner's shortfalls needs the missing fact. Line 223 uses it again: "the shortfalls add up to 2.75 on average … So the unusual games pull the mean of the log down".
- 5.6, line 178: "The splitter's line climbs to 0.69 and then stays there. Why 0.69? Because the splitter's gap comes closer and closer to 2, and $\log 2 = 0.69$." This answers a question about shortfalls with a fact about the gap.
- 5.7, line 51 and `@tbl-all` ("0.69 on average").

The fact is true. On every toss the shortfall of the stake just chosen is the mean of what that toss will add to the log of the gap, whatever came before, and adding these up gives the mean of the log of the gap. The pages never say so, so a careful student cannot get from 5.2 to 5.5's table.

Proposed: a paragraph on 5.2, after the bold line 68:

> This holds for a gambler who looks back at the tosses too, if "on average" means the mean over all games. When such a gambler has chosen the stake for toss $k$, the shortfall of that stake is the mean of what toss $k$ will add to the log of the gap. That is true in every game, whatever happened before. So the mean of the log of the gap after $n$ tosses is the mean of the sum of the $n$ shortfalls. Only now the sum is random too, because the stakes are.

And sentence 1 of 5.2's summary: "The mean of the log of the gap after $n$ tosses is the sum of the $n$ shortfalls, and for a gambler who looks back it is the mean of that sum." The box item on 5.3 (and a new item on 5.5 and 5.6) says the same, with the link.

### 6. Page 5.3, line 186. Stakes below 0, two pages before anybody may bet on tails

> "If you work it out for all stakes from −100% to 100%, you find two rules."

Up to this point nobody in the series may bet on tails. Part 4.1 says so, and the rule only changes on 5.4, line 53 ("So from here on, and for the rest of the series, everybody may bet on tails as well"). A student on 5.3 does not know what a stake of −100% is. The range is needed, though: the theorem is applied to the splitter and the learner, who bet on tails. The rules hold over the whole range. The worst ratio is 0.0607, at a stake of 96.9%, and on the tails side the worst is 0.175.

Proposed:

> If you work it out for all stakes from −100% to 100%, you find two rules. (A stake below 0 is a bet on tails. Nobody has made one yet, but from Part 5.4 on everybody may, and the theorem has to cover such bets too.)

### 7. Page 5.3, line 235. Answer 3 assumes the luck fails

> "But the luck cannot hold. The same heads lift the helper too, and the helper's ratio to Kelly settles, as every ratio to Kelly does ([Part 4.4]). Meanwhile every toss brings interest of at least 1.0016, lucky or not."

If heads did keep coming 65% of the time, the helper (25%) would add $0.65 \log(1.25/1.2) + 0.35 \log(0.75/0.8) = +0.0039$ a toss to the log of its ratio, and that ratio would not settle. So "the same heads lift the helper too, and the helper's ratio settles" holds only because such games have a chance of 0, and that is what the question asks about. A student who tries the helper on 65% heads finds the helper growing, and the answer stops making sense. The conclusion is right, and the cleanest reason is the law of large numbers.

Proposed, from "But the luck cannot hold":

> But the luck cannot hold, except in games that together have a chance of 0. With probability 1 the share of heads closes in on 60% ([Part 1.2](../favorable-games-growth-rate/)). The helper says the same from the other side. With probability 1 the helper's ratio to Kelly settles ([Part 4.4](../favorable-games-ratio-settles/)), and every toss brings interest of at least 1.0016, lucky or not. So with probability 1 the classmate's ratio, which is the helper's squared ratio divided by all the interest, sinks to 0.

### 8. Page 5.5, lines 235 and 243. Exercise 1 is the worked example again

> Question: "The first three tosses were head, head, tail. What do you stake on the fourth?"
> Answer: "Your guess is $(2 + 1)/(3 + 2) = 3/5$. So you stake $2 \times 3/5 - 1 = 20\%$ on heads."

Line 99 and row 4 of `@tbl-learner-game` have just done this: "Before toss 4 you have seen two heads in three tosses. Your guess is $3/5$ … and you stake what Kelly stakes." The order of the tosses differs, the counts do not. The house rule asks for a new case.

Proposed, a case with a bet on tails:

> 1. You know nothing about the coin, and you follow Laplace's rule. The first five tosses were head, tail, tail, tail, head. What do you stake on the sixth, and on which side? If the coin is the 60% coin, what is the shortfall of that stake?
>
> Answer: two heads in five tosses, so your guess is $(2 + 1)/(5 + 2) = 3/7$. The stake is $2 \times 3/7 - 1 = -1/7$, which is 14.3% on tails. Its growth rate on the 60% coin is $0.6 \log\frac67 + 0.4 \log\frac87 = -0.0391$, so the shortfall is $0.0201 + 0.0391 = 0.0592$.

(Computed: $\mu(-1/7) = -0.03908$, shortfall 0.05921.)

### 9. Page 5.5, line 119 and `fig-learner`. The figure shows the learner far ahead of Kelly, and the page does not say why

> "After 1,000 tosses Kelly is typically 21 times as rich as you, and after 100,000 tosses 205 times. There is no sign that this will ever stop. @fig-learner draws the gap in six games, and the typical gap."

In the figure one of the six games dives to a gap of 0.147 at toss 3,652, so that learner is almost seven times as rich as Kelly at that point. Another is at 0.43 after 100 tosses. The student has just read "typically 21 times as rich" and sees the opposite in one line, with no word about it on the page. The explanation is on 5.6, line 181, and in a closed box on this page (line 223, "After an unusual number of heads … the gap is far below the typical one"). In the game that dives, 57.2% of the first 3,652 tosses were heads.

Proposed, after line 119:

> Some of the thin lines dive for a while. In one game the learner is almost seven times as rich as Kelly at toss 3,652. The learner bets on the share of heads that really came up, and Kelly bets on the coin's 60%. In that game only 57% of the tosses had been heads, and when the two are that far apart, the learner catches up. But the share of heads comes back to 60%, and every dive ends. [Part 5.6](../favorable-games-endless-list/) comes back to this.

### 10. Page 5.4, line 62. Kelly's stake gets the wrong sign on the 40% coin

> "**The Kelly gambler** knows the coin, and stakes $f^* = p - q$ on the likelier side."

On the 40% coin, which this page uses, $p - q = -0.2$, so the box says that Kelly stakes −20% on tails. The page itself means 20% on tails (line 73). Page 5.5's box uses the other convention: $f^* = p - q$ on heads, with a stake below 0 a bet on tails. So the two boxes disagree.

Proposed:

> **The Kelly gambler** knows the coin, and stakes $|p - q|$ on the likelier side: 20% on heads on the 60% coin, and 20% on tails on the 40% coin. Written as a stake on heads it is $f^* = p - q$, and a stake below 0 is a bet on tails.

### 11. Page 5.4, line 274. Answer 3 leaves out a tie, which happens one time in five

> "On the 60% coin, tails are ahead after ten tosses with a chance of 16.6%."

The classmate gives everything "to the gambler for the side that came up more often". Five heads and five tails has a chance of 20.1%, and then the rule says nothing. A student who works out "what can go wrong" gets stuck on the tie.

Proposed:

> On the 60% coin, tails are ahead after ten tosses with a chance of 16.6%, and the two are level with a chance of 20.1%. In a tie the classmate has to pick a side at random. So a wrong pick has a chance of $16.6\% + 10.0\% = 26.7\%$. Then the classmate stakes 20% on tails for ever. …

(Computed: $0.16624 + 0.20066/2 = 0.26657$.)

### 12. Pages 5.5 and 5.7. What $n$ is in $G_n$

> 5.5, line 101: "So before the game, your guess is a random variable, and we write it with a capital, $G_n$."
> 5.7, line 66: "$G_n$ is the learner's guess after $n$ tosses that are still to come."

On 5.5 the index $n$ is never said. On 5.7, "after $n$ tosses that are still to come" has to be read twice. Page 5.2's box (line 171) and the stake on toss $k$ both need $G_{k-1}$, so the index matters.

Proposed, on 5.5: "So before the game, your guess after $n$ tosses is a random variable, and we write it with a capital, $G_n$. Your stake on toss $n + 1$ is $2G_n - 1$." On 5.7: "$G_n$ is the learner's guess after $n$ tosses, before those tosses are known."

### 13. Page 5.5, lines 162 and 244. "The coin has dropped out", then "the coin hardly matters"

> Line 162: "The coin has dropped out, because $pq$ cancels."
> Answer 2: "(The exact number is 69.4.) The coin hardly matters: on the 60% coin it is 64.8."

The rule the answer uses, $0.32\sqrt{n/(pq)}$, has the coin in it. On a 90% coin the typical gap after 10,000 tosses is 105.7, not about 65. So "hardly matters" holds for these two coins only, and a student who has just read that the coin dropped out cannot see where $pq$ came back from. What is free of the coin is the cost of a late toss, and so the growth, not the size of the gap.

Proposed for the end of answer 2:

> On the 60% coin it is 64.8, so these two coins are close. The coin does matter through $pq$: on a coin with 90% heads the typical gap after 10,000 tosses is about 106. What does not depend on the coin is the cost of a late toss, about $1/(2n)$. So on every coin the gap grows at the same pace, about three times as large whenever the game gets ten times as long.

### 14. Page 5.3, line 113 and `fig-interest`. The figure's game shows neither "half as fast" nor a lucky stretch

> "The helper's squared ratio does not stay level in it. A steady stake of 25% is not Kelly's stake either, so in the long run it sinks too, about half as fast as your ratio does."

In the long run, on average, that is right ($2 \times 0.00132$ against $0.00539$, a ratio of 0.49). In the game of the figure the helper's squared ratio ends at 0.051 and yours at 0.00022. On the log scale that is a fall of 1.3 powers of ten against 3.7, about a third. The reason is luck: the game has 1,211 heads in 2,000 tosses, and each extra head lifts both lines by about the same amount (0.214 and 0.211 in logs), which helps the line that falls more slowly more, relatively. A student who checks the sentence against the picture finds a third.

Also, the section is about good luck ("so good luck cannot save you", and the cover's title "Good luck can keep the gap small for a while"), but in this game your ratio is above 1 only after toss 1 (1.083) and never again. The figure does show the main point well: the interest climbs on every toss, and the purple and teal lines wiggle together. Two smaller things: the y-axis says only "on a log scale", and the caption does not say that the dashed line is where a ratio is level with Kelly.

Proposed: "so in the long run it sinks too, on average about half as fast as your ratio does. (In the game of the figure it falls more slowly than that, because 1,211 of the 2,000 tosses are heads, and that luck lifts both lines by about the same amount.)" Better still, choose a seed in which your ratio stays above 1 for a hundred tosses or more, so that the figure shows the luck that the section is about. Add to the caption: "The dashed line is level with Kelly."

### SMALL

### 15. Page 5.2, line 171. A letter from three pages later

> "For the learner of [Part 5.5] it is our $\mu(2G_{k-1} - 1)$."

$G$ is defined on 5.5. In a closed box this is harmless, but it is the only place where a page uses a letter before it is defined. Proposed: "For the learner of Part 5.5 it is the growth rate of the learner's stake, which that page writes $\mu(2G_{k-1} - 1)$."

### 16. Page 5.7, lines 72 to 83. $\operatorname{binom}(n, h, p)$ is used in the table and defined after it

The table uses it in five rows, and line 83 defines it. Proposed: move line 83 into the paragraph at line 66, after "with the mean $np$ and the standard deviation $\sqrt{npq}$".

### 17. Page 5.3, line 200. "Part 3 showed" where the page says Part 4.1

> "And Part 3 showed that this mean is never above 1."

The main text (line 156) and the box (line 58) give Part 4.1. Proposed: "And Part 4.1 proved that this mean is never above 1."

### 18. Page 5.4, line 163. A heading that states no claim

> "## The splitter as a program"

Every other heading of the part states a claim. Proposed: "## One function turns a list of strategies into a splitter".

### 19. Page 5.6, lines 302 and 308. "Stops at" and "stays at" for a limit that is never reached

> Line 302: "With 1,001 candidates the gap stops at 1,001, and so on."
> Line 308: "In the lab the splitter's typical gap stays at 2 …"

The gap closes in on 1,001 and never gets there, as 5.4 says of 2 ("comes closer and closer to 2, and never quite gets there"). And the splitter's typical gap is 1.38 after 10 tosses, so it does not "stay" at 2. Proposed: "With 1,001 candidates the gap closes in on 1,001 and never gets there", and "the splitter's typical gap closes in on 2".

### 20. Page 5.7, line 87. "Nobody"

> "After 10,000 tosses it is 54, give or take 10, and nobody is."

The chance of being ahead of Kelly then is $1.2 \times 10^{-7}$, about one gambler in 8.7 million. Proposed: "and practically nobody is: about one gambler in nine million."

### 21. Page 5.7, line 170. $W_k$ is not only Breiman's

> "| $\Lambda$, $W$, $W_k$, $R_{k-1}$ | only in the box about the paper: Breiman's letters |"

$W_k$ is Part 1's log factor (5.2's box says so: "It is the log factor of toss $k$, as in Part 1"), and 5.7 itself uses $W_{n+1}$ on line 90. Proposed: drop $W_k$ from the row.

### 22. Page 5.7, line 123. "The gamblers of Part 5" leaves out the slow gambler

> "The gamblers of Part 5 are in @tbl-all"

The slow gambler of 5.2, the best contrast to the fast one, is missing, and so is the 101-candidate splitter. Proposed, a row: "| You are the slow gambler and stake $20\% + 40\%/\sqrt{k}$ | about $0.083/k$ | infinity: about 0.19 more each time $n$ grows tenfold | grows without limit |".

### 23. Page 5.7, lines 90 and 91. Two sentences that say more than the table

> "The numbers of the row show that its distribution moves up toward $\mu^* = 0.0201$ and gets narrow."
> "**The first three rows are one toss, stretched and shifted, as in Part 1.**"

The row has numbers for 100 tosses only, so "moves up" comes from the formulas. And row 3 is a count of heads over $n$ tosses, not one toss. Proposed: "The formulas of the row show …" and "The first three rows are one toss, or a count of heads, stretched and shifted, as in Part 1."

### 24. Page 5.5, lines 107 and 162. Two words that are off

> Line 107: "The first column is the mean over all the games that the coin can produce. The second is the gap of the game in the middle."
> Line 162: "On the 60% coin the same sum reads $(0.96/n)/1.92$."

The mean is the second column of `@tbl-learner` and the typical gap the third. And $(0.96/n)/1.92$ is a quotient, not a sum. Proposed: "The second column … The third …" and "the same division reads".

### 25. Page 5.3, line 216. "Holds, squared"

> "A helper who stakes halfway between you and Kelly holds, squared, your money times Kelly's money times the interest …"

Proposed: "Square the money of a helper who stakes halfway between you and Kelly, and you get your money times Kelly's money times the interest. Every toss brings in interest, whatever the coin does."

### 26. Page 5.3, line 194. "Replace the halfway stake by square roots"

> "If you replace the halfway stake by square roots, you get to a famous theorem of Shizuo Kakutani [@kakutani1948]."

The student cannot tell what is replaced by which square root. Proposed: "Put the square root of your factor times Kelly's factor in the place of the helper's factor, and the same argument becomes a famous theorem of Shizuo Kakutani."

### 27. Page 5.5, line 187. "Could not shrink below 2%"

> "If one game out of fifty were such a lucky game, this chance could not shrink below 2%."

A lucky game may settle below 10 only late, so at a given toss the chance can be below 2%. What cannot happen is that it stays below 2% for ever. Proposed: "… this chance could not stay below 2% in the long run."

### 28. Page 5.6, line 302. "You can think of the learner as" a splitter: it is one, exactly

> "So you can think of the learner as a splitter who has *every* number between 0 and 1 on the list."

The student is left wondering whether this is a picture or a fact. It is exact: equal shares for every chance between 0 and 1 make $2^n \int_0^1 c^h (1 - c)^t\,dc = 2^n\, h!\,t!/(n + 1)!$, the learner's money in the box of 5.5, and the stake they play together is Laplace's rule. Proposed, after the sentence: "And that is not only a picture. Give the same share to a gambler for every chance between 0 and 1, and together they hold the $2^n\, h!\,t!/(n + 1)!$ of [the box in Part 5.5], and stake by Laplace's rule."

### 29. Page 5.2, line 70. Why the middle game by gap is the one with 600 heads

> "Look at the game in the middle, the one with 600 heads and 400 tails."

The typical gap was defined by lining games up by their gap, and here they are picked by their heads. Proposed: "Look at the game in the middle. Every head makes the gap smaller, so the middle game by the gap is the middle game by the heads, the one with 600 heads and 400 tails."

### 30. Page 5.4, the box. Two facts the page uses and the box does not give

- Line 99, "for that your stake has to close in on Kelly's 20%", needs "the shortfall is 0 only at Kelly's stake". The box says only "never below 0".
- Answer 3, "In the middle game it is multiplied by $e^{8.11}$", needs the middle game, which is not in the box.

Proposed: in the shortfall item, "It is never below 0, and it is 0 only at Kelly's stake." And an item "**The game in the middle.** Line games up by their gap and take the middle one. At a steady stake, each toss multiplies its gap by about $e$ to the shortfall ([Part 5.1])."

### 31. Pages 5.3 and 5.6. The exercises leave the part's exercise coin

The exercises of 5.1, 5.2, 5.4 (question 1) and 5.5 (question 2) use the 70% coin. Those of 5.3 and 5.6 use the 60% coin. The notebook's convention is one exercise coin for the whole part. This is a choice for the author: the 60% coin lets 5.3's answers reuse the page's 1.0016, and 5.6's lean on the 101 candidates.

## Stand-alone check, page by page

- **5.1.** The four box items are all used, and nothing the page uses is missing.
- **5.2.** The seven items are all used. Missing: finding 5, the mean of the sum for a gambler who looks back. That is not needed on this page, but the next three pages need it.
- **5.3.** The seven items are all used, the frozen version only in the second box, as the box says. Missing: finding 5 (box 2 applies the planned-stakes fact to the frozen version, which looks back) and the meaning of a stake below 0 (finding 6).
- **5.4.** The five items are used. Missing: the two facts of finding 30. The sign of Kelly's stake is wrong for one coin (finding 10).
- **5.5.** The seven items are used. $\mu^* = 0.0201$ is only there indirectly, as "0.0201 for a toss that you sit out", and the page uses 0.020 on line 97. Fine for a student who reads the box carefully. Missing: finding 5, for `@tbl-learner`.
- **5.6.** The six items are used. Missing: finding 5, for lab step 2.
- **5.7.** No box, as on the other lab pages. The list "this is where it came from" does the job, and it names the right page for every row.

## Figures

- **`fig-sums` (5.2): right.** The asserts hold (1.050, 0.161, 0.666, 0.153). The labels sit clear of the lines, and the log scale and its ticks match the caption. The picture shows what line 88 says: one sum climbs evenly on the log scale, and the other flattens at 0.161.
- **`fig-interest` (5.3): right, but see finding 14.** The asserts hold: the helper's square is you times Kelly times the interest, and the interest climbs by more than 0.0016 a toss. The interest ends at 234, the helper's squared ratio at 0.051, yours at 0.00022.
- **`fig-stake` (5.4): right.** The asserts hold (13.4% at 4 ahead, 19.3% at 10, 19.99% at 20). Nothing at 0, tails on the left, and the annotation points at the right dot. It teaches what line 117 and the caption say.
- **`fig-learner` (5.5): right, but see finding 9.** The asserts hold (20.9 after 1,000 tosses, 205.5 after 100,000). The dashed $0.65\sqrt{n}$ is within 4% of the typical gap from toss 100 on. The thin lines sit on or above the thick line except in their dives, which fits the box ("never far above it").

## Headings and the summaries

- Every H2 states a claim that its section supports, except "The splitter as a program" (finding 18). Checked in particular: "Half the error costs about a quarter" (0.252), "One endless sum stops, and the other passes every number", "The typical gap triples whenever the game gets ten times as long" (3.05, 3.12, 3.10, 3.17), and "Do not ask how small your mistakes are, ask what they add up to" (`@tbl-all` bears it out: the gambler with the rarest mistakes still grows without limit, and the fast gambler with costs on every toss settles).
- Every "Part 5.k in three sentences" matches its page. Two need words changed (findings 19 and 25). On 5.2 the first sentence would change with finding 5.
- "Part 5 in seven lines" on 5.7 agrees with pages 5.1 to 5.6, line by line.

## Sequence check

- Every opening ties to the page before: 5.2 opens on 5.1's shortfall and the gambler who sits out, 5.3 on 5.2's theorem, 5.4 on "Parts 5.1 to 5.3 were about gamblers who know the coin", 5.5 on the splitter's factor of 2, 5.6 on both, and 5.7 on all six.
- 5.1 lists the six questions and names a page for each (lines 52 to 61), and each page answers its question. Item 6 is answered twice, once on 5.5 (the learner's shortfalls add up to infinity) and again on 5.6 (a list without an end). That is by design, since 5.6 says it is "another way to see it".
- Every closing pointer names the right next page, and what it promises is on that page. 5.7 ends with "That is the race of Part 6" without a link, and the bottom navigation supplies it.
- The links within the part point at anchors that exist: `#tbl-shortfall` and `#fig-shortfall` on 5.1, `#tbl-blocks` on 5.2, `#tbl-splitter` on 5.4, `#tbl-learner-game` on 5.5, `#tbl-rv` and `#letters` on 5.7, and `#letters` on 1.5, 2.4, 3.5 and 4.5.
- The facts quoted from earlier parts are on the pages named: the law of large numbers and the middle gambler on 1.2, $\sqrt{npq}$ and $\sigma(f)$ on 1.4, growth rates of planned bets on 2.3 (with its condition), the all-in-once gambler on 3.2, the mean factor of 1 on 3.3, the strategy as a function of `"HHT"` on 4.1, the ratio that settles on 4.4, and Part 4's closing question on 4.5, line 245.
- Nothing is promised and not delivered. Nothing is explained twice at length, apart from the dives, which 5.6 explains and 5.5 does not (finding 9).

## House rules

- No semicolons or dashes in the prose, and no maths in a heading.
- Capital for random, small for known: $G_n$ and $g$, $h$ and $t$ in the table, $\mu(2G_n - 1)$ for the random growth rate, and no capital mu.
- One letter per meaning is broken by $m$ and $d$ (finding 2).
- Exercises use a classmate.
- "Typical" is used only for the middle game, including "heads are typically ten ahead" on 5.4.
- The tails rule ("from 'What it costs to learn the coin' on, everybody may bet on tails") is kept in the body. It is broken once, in a box on 5.3 (finding 6).
- The general case comes first in `@tbl-rv`, with the 60% coin under each formula.
- The closer on 5.7 has eleven words.
