# Part 7 after the split: a reader's review of pages 7.1 to 7.6

Reviewed on 2026-12-20, branch `post/favorable-games`, sources only. Nothing under `docs/` or `_freeze/` was read, nothing was rendered, and no post was edited. Figures and covers were drawn from the pages' own cells into a scratch folder, not into `posts/`.

Pages, in reading order:

- 7.1 `posts/favorable-games-sawtooth/index.qmd`
- 7.2 `posts/favorable-games-nearest-stone/index.qmd`
- 7.3 `posts/favorable-games-the-triangles/index.qmd`
- 7.4 `posts/favorable-games-kelly-catches-up/index.qmd`
- 7.5 `posts/favorable-games-last-theorem/index.qmd`
- 7.6 `posts/favorable-games-press-play-7/index.qmd`

(The table of random variables on 7.6 is written into the page itself, lines 72 to 79. `{{< include ../../series/favorable-games/_rv-table.qmd >}}` only brings in its CSS. I reviewed the table where it is.)

## Verdict per page

Words from `scripts/wordcount.py` (body, then the total with captions and boxes).

- **7.1: yes.** 1,563 / 2,382 words, one table, one figure, five exercises. About 25 to 30 minutes. Every number is right, and the fair-coin argument is the best thing in the part. Most useful change: finding 10, a heading that drops "from \$500".
- **7.2: yes.** 1,427 / 2,835 words, of which the closed box "Why the rule always works" is about 500. About 30 minutes, 40 with the box. Most useful change: finding 5, the reason why a stone lies halfway between two stones of the next row.
- **7.3: yes.** 1,303 / 2,064 words, a program in two languages and a lab with three steps. About 30 minutes. Most useful change: finding 6, the sentence on the widths of the triangles, which counts the wrong row's tickets.
- **7.4: yes.** 1,779 / 2,646 words, the longest body of the part. About 35 minutes. Every number of the page is right. Most useful change: findings 2 and 3. The page leans on two facts about the bell curve that it never supplies, and the student cannot reproduce "about 490 tosses" or "about 47,000".
- **7.5: yes, after finding 1.** 1,401 / 2,897 words, with two closed boxes (about 1,430 words of boxes and answers). About 25 to 30 minutes with the boxes closed, 40 opened. Most useful change: finding 1. The largest difference peaks at 4 tosses (69.1 points), not at 5, and @fig-gap leaves the 4-toss game out.
- **7.6: yes,** as a lab page for a reader who has done 7.1 to 7.5. 563 / 1,817 words and the play lab. About 25 minutes. Most useful change: finding 4, the letter $n$, which the letters table and the lab above it define in opposite ways.

## How the numbers were checked

- Arithmetic in the prose, boxes, tables, captions, exercises and answers: recomputed with `.venv-favorable-games/bin/python`, from the formulas on the page. Scratch scripts in `/private/tmp/claude-501/-Users-ravikalia-Code-github-com-ml-blog/74d6db4b-7d9c-4a93-a81d-28730c86f252/scratchpad/p7/` (`c71.py`, `c74.py`, `c75.py`, `c75b.py`, `c75c.py`, and `runpage.py`, which runs a page's cells and saves its figures).
- The best chances: exact fractions, by counting the likeliest tickets, and separately by my own dynamic program on a \$5 grid that tries bets on heads *and on tails* (7.1, 7.2). They agree.
- The largest difference of 7.5: my own exact computation in whole numbers (each Kelly threshold $10^n/(6^h 4^{n-h})$ in units of a ticket, just below each one), for $n = 3$ to 10, 12, 15, 20, 30, 50, 100, 200, 500 and 1,000. It agrees with `dp.sup_gap_exact` for $n \le 8$ and with the page's `dp.sup_gap` for $n = 20$ to 1,000 to within $10^{-6}$. For 10,000 and 100,000 I used the page's `dp.sup_gap` (0.0824 and 0.0335).
- Kelly with and without a stop at the goal (7.4): an exact walk over (toss, heads).
- The test for a far deadline (7.4): Kelly's allowance from $\lfloor(\log 500 + n\log 2p - \log 1000)/\log(p/q)\rfloor$, scanned over every $n$, for the 60%, 55% and 51% coins.
- Every Python cell of each page was run in order with Matplotlib's Agg backend, the figures and covers saved to the scratch folder, and looked at. 7.3's R tab ran through `rbridge` and prints the same lines as the Python tab. The hidden asserts of 7.3 (Breiman's bet is among the best on a grid of 960 for 1 to 6 tosses, five coins) and 7.5 all pass.
- Labs: `node series/favorable-games/widgets/check_part7.mjs` passes (67411/67411) and `node series/favorable-games/widgets/check_play.mjs` passes (5138/5138). The second covers 7.6's lab steps: tails, tails, heads; \$250 then nothing; Kelly's 400, 320, 384; 65 at the goal and 35 with nothing; 64.8% and 0.0%; 648 and 228,096; the deadline sweep 600, 600, 648, 648, 683. I checked 7.3's lab step 2 by hand (a bet of \$50.50 from \$300 gives $0.6 \times 0.36 = 0.216$, and bets from \$200 give $0.6 \times 0.6 = 0.36$).
- Breiman's paper, `series/favorable-games/paper/breiman-1961.pdf`, through `pdftotext` and a picture of page 76. Formula (5.8) is on p. 75, Figure 1 ($\phi_3$) and Figure 2 ($z_3$, triangles on $[0, \frac14]$, $[\frac14, \frac34]$, $[\frac34, 1]$) are on p. 76, "jockeying for position" is on p. 76, and "not without gratification", Theorem 4 and "somewhat tedious" are on p. 77, word for word.

## Numbers recomputed and found correct

Every number not named in a finding came out as printed. In particular:

- **7.1.** $500 \times 1.2^3 = 864$; the four tickets for \$500 and 0.648; the table's prices \$125, \$500, \$875, \$1,000 and chances 0.216, 0.648, 0.936, 1; the swap $pq(p - q) = 0.048 = 0.648 - 0.6$; \$300 and 0.36; \$499 and 0.504; ten tosses: 512 tickets at 97.7 cents and 73.3% (0.73343); $\kappa = \lfloor 2.4 \rfloor = 2$. My dynamic program, which may also bet on tails, finds 0.648 from \$500, 0.36 from \$300 and 0.648 from \$550. Answers: \$100, 1/4/6; 0.4752; 0.3888; 600 > 500; and for the classmate's \$550, four tickets and 64.8%, with 60% the best that one toss can give.
- **7.2.** Every row of @tbl-play and @tbl-stones; $3 \times 250 = 750$; from \$300 every bet from \$50 on tails to \$50 on heads gives 0.36 (so "every bet from \$0 to \$50 is a best bet" holds); \$600 and \$150 (0.648); the play from \$300 (THH and HHH, 0.36); from \$500, \$125 and \$875 the stone's bet is the only best bet. Answers: \$300, \$800 and \$200; stones \$100, \$500, \$1,100, \$1,500 and \$200, \$800, \$1,400; \$250 from \$450; the four winning sequences and 0.3888; \$200, then \$150, then \$500 from \$550, and 64.8%.
- **7.3.** Feet and tops of both triangles (widths 1:2:1 and 1:5:10:10:5:1); all five rows of @tbl-coins (0.514998, 0.648, 0.84375, 0.972, 0.999702); 1 game in 100 and 3 in 10,000 (2.98); Kelly's 2%, 20%, 50%, 80%, 98%; the program's printout (both tabs), which has the same bets on all five coins: \$250 from \$500, and 0 to 50 and 200 to 300 from \$300; lab step 3 (0.648 with four tosses from \$500 on *every* coin, since $p^4 + 4p^3q + 3p^2q^2 = p^2(p + 3q)$). Answers: 0.7383; feet, tops, heights \$100/\$300/\$300/\$100, widths 1:3:3:1; \$250 on tails and 64.8% on the 40% coin; the reason for `goal - money`.
- **7.4.** @tbl-kelly to the cent and the sum 500; \$62.50, \$64.80 and \$1,036.80; 13.0% with four tosses (HHHT gives \$691.20); 1,110 and 740 for 43 and 44 tails (1,109.6 and 739.7); 43 and 49; $\sqrt{24} = 4.9$; three games in four between 35 and 45 tails (0.7386); 76.3% (0.7635) and 97.8% (0.9781); 91.2% with a stop (0.9120), so the stop is worth 14.9 of the 21.5 points and "most" holds; @tbl-time (447, 15.49, 99.9%); 47 tails is 3.03 give-or-takes, and 448 or more tails come in 0.11% of games; @tbl-far (15.81 and 49.99, 477 and 4,932, 21.5%, 73.6%, 74.2%, 97.7%); 32/50 against 3/4.9 for "about as good"; 98 in 100 at two give-or-takes (97.7%); 490 and 47,000 tosses and "nearly a hundred times" (96), read as the length from which the test holds for good (finding 3). Answers: 1,687.50, 210.94, 42.2%, 562.50, 70.31, 14.1%; 42.2% and 84.4%; 2,281 and 760, 6 tails, give or take 1.94, cushion 1; $4 \times 490 = 1{,}960$, and the exact count 1,922.
- **7.5.** 36 and 28.8 points from \$300 and \$900; 64.8 points on $[\$500, \$578.70)$; the figure's 65, 37 (0.3657), 19 (0.1865), 8 (0.0824) and 3 (0.0335); the hard start \$28.44 (28.444) with Kelly at 36 tails; 8.1% (0.0812), 30.5% (0.3047), 54.3% and 23.9%; with 10,000 tosses 4,000 ± 49 and 0.81% (0.00814); @tbl-hard (393 and 3,990; 2.6% = 0.02574; at most 18% and 8%, exact sums 17.6% and 8.1%); \$1.4 × 10⁻⁷ for the hard start of 1,000 tosses and a typical growth of 556 million; Kelly needs 41.0 times the money with 10,000 tosses (13.2 times with 1,000); $1.5^{10} = 57.7$; the worst start with 100 tosses just below \$59.34, allowed 41 tails and some with 42; the box's 123, 41, 130 and 10, $0.81/\sqrt n$ ($1/\sqrt{2\pi \times 0.24} = 0.8143$), 1.23, 3.2 and 3.4. Answers: five tickets and 0.744, \$1,209.60, \$806.40, 21.6%, 52.8; 7 and 18.2%; 17 and 26, so 8 tails; the classmate.
- **7.6.** Every cell of @tbl-rv: $p^{3-t}q^t$; 40, 24, 4.9 ($4.9^2 = 24.01$); 0.648 and 0.352, \$648, 228,096 and \$478 ($477.6^2 = 228{,}102$); Kelly's four values and chances, \$562 (562.43), 34,902 and \$187 ($186.8^2 = 34{,}894$). The variance formula $10^6 p^2q^2(p + 3q)(3p + q)$ equals $10^6$ times the product of the two chances. The deadline sweep 0.6, 0.6, 0.648, 0.648, 0.68256, and "only on every second toss" holds for every length, because from half of the goal with an even number of tosses left Breiman's bet is \$0. The cover's count (63 of the hundred) is its own draw, and its assert holds.

## What I could not check

- The pages as rendered: I drew every figure and cover from its cell, but did not see the two labs in a browser. Their numbers are covered by the node checks above.
- The largest difference for 10,000 and 100,000 tosses exactly. I used the page's float routine there, after it matched my exact numbers up to 1,000 tosses.
- The forward claims on 7.6, line 118 and 120 (Part 10 plays Breiman's general game, Part 8 has a machine learning model). They agree with the descriptions in `parts.yml`, but I did not read those parts.

## The points that were asked about

1. **The lottery-ticket count and the stepping stones (7.1, 7.2).** All right, to the fraction, including the exercises on four tosses with a goal of \$1,600.
2. **The triangles and the missing coin (7.3).** All right. The program's printout is the same on all five coins, and the claim "the best bets are the same for every coin" holds for the whole *set* of best bets, not only Breiman's. (A bet is best exactly when the tickets it keeps are a likeliest set, and that test counts tails only.) One gap: the program tries only bets on heads (finding 7).
3. **The catch-up numbers (7.4).** All right: 57 heads and 43 tails give \$1,109.61, 44 tails give \$739.74, Kelly wins at the bell with 76.35%, with a stop at the goal with 91.20%, and the best strategy with 97.81%.
4. **Breiman's last theorem (7.5).** Stated correctly: Theorem 4 on p. 77 is $\lim_n \sup_\xi [\phi_n(\xi) - \phi_n^*(\xi)] = 0$ with $\phi_n^*(\xi) = P\{S_n^* \ge 1 \mid S_0 = \xi\}$, Kelly's chance *at the bell*. The page never gives the theorem's number (finding 11). The shape of the curve is wrong in one place (finding 1).
5. **The exercises.** Every answer is right and answers its question. One exercise only re-reads a table (finding 9). 7.1's exercise 5 is close to the worked example, but its \$550 is new, and it tests the point that money between steps buys nothing.
6. **The titles, against the pages' own numbers.**
   - *"Your Money Is a Number of Lottery Tickets"* holds: every best chance on the page is a sum of whole tickets.
   - *"Bet to the Nearest Stepping Stone"* holds: the rule is the page's, and @tbl-play, the \$300 play and every answer follow it.
   - *"The Triangles, and the Missing Coin"* holds: the bets are the same on five coins, and the chances are not.
   - *"With More Time, Kelly Catches Up"* holds from \$500 on the 60% coin: 64.8 points behind with 3 tosses, 51.8 with 4, 21.5 with 100, 0.1 with 1,000. The page itself says that the 51% coin needs far longer.
   - *"Breiman's Last Theorem"* holds.
   - *"Press Play: A Few Tosses to the Goal"* holds.
7. **Figures.** fig-staircase, fig-stones, fig-sawtooth and fig-cushion draw what the sentences pointing at them say, with the right axes and labels, and the quoted numbers can be read off them. fig-gap is right at every dot, but the dots skip 4 tosses, where the curve has its top (finding 1). Its first label sits on the y axis, and on the cover it lands on the tick label "60%" (finding 12). Two covers run a label past the right end of their axes (7.3's "the same for all three coins", 7.4's amber sentence). Neither sits on a line, so I do not count them.

## Findings, most serious first

Counts: 1 WRONG, 6 STUMBLE, 14 SMALL.

| Page | Wrong | Stumble | Small |
|---|---|---|---|
| 7.1 | 0 | 0 | 1 |
| 7.2 | 0 | 1 | 2 |
| 7.3 | 0 | 2 | 2 |
| 7.4 | 0 | 2 | 1 |
| 7.5 | 1 | 0 | 5 |
| 7.6 | 0 | 1 | 3 |

### 1. Page 7.5, WRONG. The largest difference peaks at 4 tosses, and the figure leaves 4 out (lines 77, 81 and 82)

> Line 77: "@fig-gap draws the largest difference for games of 3 tosses up to 100,000. With 5 tosses it is a little larger than with 3. From there on it falls."
>
> Line 81 (caption): "The difference is 65 percentage points with 3 tosses. It climbs to 67 points with 5 tosses, and from there it falls, to 3 points with 100,000."

Exactly, on the 60% coin:

| Tosses | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| Largest difference | 0.600 | 0.600 | 0.648 | **0.6912** | 0.6739 | 0.6428 | 0.6401 | 0.6204 | 0.6028 |

With 4 tosses the worst start is just below \$723.38, where Kelly needs four heads ($1/(1.2^3 \times 0.8) = 0.72338$). There the best strategy holds 11 tickets of 16, all the sequences with at most two tails, and wins with 0.8208. Kelly wins with 0.1296. The difference, 69.1 points, is the largest of any game. So the curve does not "climb to 67 points with 5 tosses". It climbs to 69 with 4 and already falls at 5. The two sentences are true word by word, but the line in @fig-gap goes straight from 3 to 5, and a student reads the top at 5. A student who works the four-toss game of the exercises on 7.1 to 7.3 (goal \$1,600, start just under \$1,157.41) finds 69.1 points and a figure that says otherwise. `notebook.md`, the first bullet of "Conventions that Part 7 added", records the same wrong shape ("only then does it fall").

Proposed:

- `lengths = [3, 4, 5, 10, ...]` at line 82. The assert at line 87 then checks the fall from 4 tosses on, which holds. Add `assert f"{100 * largest[1]:.0f}" == "69"`.
- Line 77: "It is 65 points with 3 tosses and 69 with 4, the most of any game. From there on it falls."
- Line 81: "The difference is 65 percentage points with 3 tosses and 69 with 4, the largest of all. From there it falls: 67 points with 5 tosses, and 3 with 100,000."

### 2. Page 7.4, STUMBLE. Two facts about the bell curve are used, and the box does not have them (lines 154 and 177)

> Line 154: "To use up this cushion, the coin needs about three times its usual bad luck. That happens in only about one game out of a thousand."
>
> Line 177: "Then Kelly makes it in about 98 games out of 100 or more, and no strategy can do much better than that."

Both numbers are right (448 or more tails in 0.11% of games, and the normal curve puts 97.7% below two give-or-takes). But nothing on the page or in its box says how a give-or-take turns into a chance. The box gives only $\sqrt{npq}$. The student has the bell curve from Part 5.5, but no item points there. Page 7.6 explains the 98 (line 87), two pages later. The rule of line 175, the bold claim of the section, rests on line 177.

Proposed box item:

> - **The bell curve.** In a long game the number of tails is spread like the bell curve of [Part 5.5](../favorable-games-the-learner/). It is more than two give-or-takes above its usual value in only about 2 games out of 100, and more than three in only about 1 game out of 1,000.

### 3. Page 7.4, STUMBLE. The student cannot find "about 490 tosses", and the reason for "in step" is only in words (lines 158, 177 and 202)

> Line 158: "So the log of Kelly's money grows roughly in step with the number of tosses, and every extra bit of it pays for another tail. The cushion grows in step with the number of tosses too."
>
> Line 177: "From \$500 to \$1,000 this takes about 490 tosses of the 60% coin, but about 47,000 tosses of the 51% coin."
>
> Answer 4, line 202: "(Counted exactly, it is about 1,900.)"

The page has no formula for the cushion, so the three counts cannot be reproduced, and "in step" is a picture, not a reason. The formula is short. Kelly's allowance is the largest whole number below $(n\log 2p - \log 2)/\log(p/q)$, and since $\log 2p - q\log(p/q) = \mu^*$, the cushion is about $(n\mu^* - \log 2)/\log(p/q)$ tails. On the 60% coin that is $0.0497\,n - 1.7$, which gives 3.3 for 100 tosses and 48 for 1,000 (the page's 3 and 47 after rounding the allowance down).

There is also a wrinkle in "about 490". The test first holds at 462 tosses. Because the allowance is a whole number, it fails again at some lengths up to 486, and it holds for good from 487. The same reading gives 1,922 on the 55% coin and 46,967 on the 51% coin, which is how the page's "about 1,900" and "about 47,000" come out. (Without the rounding down the three counts are 456, 1,856 and 46,663.)

Proposed, after line 158:

> In numbers: Kelly's cushion is about $(n\mu^* - \log 2)/\log(p/q)$ tails, so it grows by $\mu^*/\log(p/q)$ tails a toss. On the 60% coin that is $0.0497\,n - 1.7$ tails.

And at line 177: "From \$500 to \$1,000 the test holds for good from about 490 tosses of the 60% coin (from 462 on it holds now and then, because an allowance is a whole number of tails)".

### 4. Page 7.6, STUMBLE. The letters table says that $n$ counts the tosses that are left, and the lab above it counts the tosses so far (lines 113 and 140)

> Line 140: "The letters of Parts 1 to 6 keep their meaning, except for $n$. So far it counted the tosses that were over. Here it counts the tosses that are left."
>
> Line 113: "Drag *Tosses so far* to 5, so that every game is over."

The lab's slider is labelled "Tosses so far, n" (`playlab.js`, line 138), and its rows are $S_n$ and $n - (H_1 + \cdots + H_n)$ after $n$ tosses. So on one page $n$ means the tosses left (the table of letters, 7.1 to 7.5) and the tosses so far (the lab). A student who has just read the table of letters and then drags $n$ to 5 sees the game *end*.

Proposed letters-table row:

> | $n$ | the number of tosses that are left. In the lab, as in Parts 1 to 6, the tosses so far | 3 |

### 5. Page 7.2, STUMBLE. The reason given for "exactly in the middle" does not show it (line 118)

> "Your \$500 lie exactly in the middle between these two stones. It has to be like that, because at even money a head wins you just as much as a tail costs you. So the best bet is the distance to the two stones, \$250."

"A head wins as much as a tail costs" shows that *if* one bet lands you on both stones, you were in the middle. It does not show why the stone is in the middle, which is the heading's claim and the fact that the rule and @fig-stones rest on. The reason is the tickets, as line 77 already showed for \$500: the three tickets that begin with a head are, after a head, the tickets of the stone \$750, and the one that begins with a tail is, after a tail, the ticket of the stone \$250.

Proposed replacement:

> Your \$500 lie exactly in the middle between these two stones, and it has to be like that. After a head, your three tickets that began with a head are the three tickets of the stone \$750. After a tail, your ticket that began with a tail is the ticket of the stone \$250. A ticket's money doubles on its own side, so \$500 is half of \$750 plus half of \$250, and that is the middle. At even money a head wins you just as much as a tail costs you, so one bet lands you on both stones: \$250.

### 6. Page 7.3, STUMBLE. The widths count the tickets of the next row, not of this one (line 97)

> "These are rows of Pascal's triangle, and that is no accident. From one stone to the next you buy all the tickets that have one tail more, and Pascal's triangle counts them."

With three tosses left, from the foot \$250 to the foot \$750 you buy four three-toss tickets, and there are only three with one tail. The sentence is right only for the tickets of the next row, where two tosses are left and a ticket costs \$250: one with no tail, two with one tail, one with two. That is why three tosses give row 2 of Pascal's triangle (1, 2, 1), and six tosses give row 5. A student who expects 1, 3, 3, 1 for three tosses is not told why. (Exercise 2 and its answer get it right.)

Proposed:

> These are rows of Pascal's triangle, and that is no accident. The feet are stones of the next row, so the widths count the tickets of the next row. With three tosses left the next row has two tosses, and a ticket costs \$250: one ticket with no tail, two with one tail, one with two tails.

### 7. Page 7.3, STUMBLE. The program tries only bets on heads, and the page says it tries every bet (lines 128 and 130)

> Line 128: "## A program that tries every bet finds the same bets on every coin"
>
> Line 130: "If you don't trust the tickets, ask a program that simply tries all the bets on heads."

Every box of Part 7 says that the friend takes bets on tails too. A student who does not trust the tickets will ask why the program may skip them. The reason is one line: a bet on heads is never worse than the same bet on tails, because $p\,\phi(x + z) + q\,\phi(x - z) - [p\,\phi(x - z) + q\,\phi(x + z)] = (p - q)[\phi(x + z) - \phi(x - z)] \ge 0$. (So the program loses no best chance. It does miss some best bets: from \$300, bets of up to \$50 on tails also give 36%.)

Proposed heading: "## A program that tries every bet on heads finds the same bets on every coin". After the first sentence of line 130:

> (It may leave out the bets on tails. A bet on heads is never worse than the same bet on tails, because it puts the larger amount where the likelier toss leads.)

### 8. Page 7.5, SMALL. Two footnotes print numbers whose difference is not the number beside them (lines 122 and 159)

> Line 122: "Added up exactly, the four numbers have a chance of 30.5%. The best strategy wins with 54.3%, and Kelly with 23.9%."
>
> Line 159: "With 100 tosses the worst start is about \$59. … The best chance is 67%, and Kelly has 31%."

$54.3 - 23.9 = 30.4$, not 30.5, and $67 - 31 = 36$, while @fig-gap says 37 points. The exact values are 0.54329, 0.23861 (difference 0.30468) and 0.67255, 0.30681 (difference 0.36574). Proposed: "54.33% … 23.86%" and "67.3%, and Kelly has 30.7%".

### 9. Page 7.5, SMALL. Exercise 2 only re-reads the table (lines 216 and 225)

> "2. Check the middle row of @tbl-hard. With 1,000 tosses, how many numbers of tails lie between the two allowances? What is their chance together, at most?"

The row already prints 7 numbers, 2.6% and 18%, so the answer is $7 \times 2.6\%$. Proposed question, which uses the closed box on a game the box does not work:

> 2. With 1,000 tosses the likeliest number of tails has a chance of about $0.81/\sqrt{1000}$. Use the two steps of the second closed box: from the hard start, by how many tails at most is Kelly's allowance smaller than the best strategy's? @tbl-hard says 7.

Answer: $0.81/31.6 = 2.56\%$, so Kelly needs at most $1/0.0256 = 39$ times the money. $1.5^9 = 38.4$ is not enough and $1.5^{10} = 57.7$ is, so at most 10 tails. (Kelly truly needs 13.2 times the money, and $1.5^7 = 17.1$, hence 7.)

### 10. Page 7.1, SMALL. The heading drops "from \$500" (line 122)

> "## No strategy wins on more than four of the eight sequences"

Read alone, as in the table of contents, it is false: from \$875 Breiman's rule wins on seven. Proposed: "## From \$500, no strategy wins on more than four of the eight sequences".

### 11. Page 7.5, SMALL. The theorem's number is never given (lines 75 and 168)

The approved pattern puts theorem numbers in footnotes. The page calls it "the last theorem of the paper" throughout. Proposed footnote after the bold line 75: "^[Theorem 4 of the paper [@breiman1961, p. 77].]"

### 12. Page 7.5, SMALL. The label "65 points" sits on the y axis (line 94)

`xytext=(0, -24)` centres the label under the 3-toss dot, which is at the left edge. On the page's figure it crosses the axis line. On the cover (fontsize 12.5) it runs over the tick label "60%". Proposed: `xytext=(8, -20)` with `ha="left"` for $n = 3$ (and the new 4-toss dot of finding 1 needs a place too).

### 13. Page 7.5, SMALL. Where $0.81/\sqrt n$ comes from (line 199)

> "In a game with $n$ tosses, the likeliest number of tails has a chance of about $0.81/\sqrt n$. This is a fact about the 60% coin, and you can check it against the table"

It is Part 5.5's rule that the top of the bell curve is 0.399 divided by the standard deviation: $0.399/\sqrt{0.24\,n} = 0.81/\sqrt n$. Proposed: add that sentence, with the link to [Part 5.5](../favorable-games-the-learner/).

### 14. Page 7.3, SMALL. Exercise 1 cites the wrong page for 47.5% (line 337)

> "On the 60% coin you bet \$300, and your best chance is 47.5% ([Part 7.2](../favorable-games-nearest-stone/))."

47.5% (0.4752) is answer 2 on Part 7.1, and appears nowhere on 7.2. 7.2's answer 1 has the \$300. Proposed: "(the bet is from [Part 7.2](../favorable-games-nearest-stone/), the chance from [Part 7.1](../favorable-games-sawtooth/))".

### 15. Page 7.3, SMALL. "Breiman's Figure 2" has no citation (line 97)

7.1 cites Figure 1 with pages. 7.3's only mention of the paper has none, so the page's References section is empty. Figure 2 is on p. 76 and shows $z_3$, exactly the upper picture. Proposed: "The upper picture is Breiman's Figure 2, in dollars [@breiman1961, p. 76]."

### 16. Page 7.2, SMALL. The closed box works row by row, and does not say so (lines 190 and 191)

> "A head takes you to a place between the middle stone and the right one. There you may have $j$ tails, and some of your tickets have $j + 1$."

"There you may have" uses the claim itself, for the game one toss shorter. That is a proof by induction from the last toss up, and the box never says so. Proposed, at the end of line 188: "We check the rule from the last toss up, so from the place where a toss takes you we may already use it."

### 17. Page 7.2, SMALL. Two style points: "bet half" and "Breiman's rule" (lines 75 and 133)

> Line 75: "So you bet half of your money, and not all of it. (Half is past the brink of 39% …)"

Half is a fraction, so the series' word is *stake*: "So you stake half of your money". And "Breiman's rule" means, from line 133 on, the rule of the nearest stone. The table of letters on Part 6.6 uses the same words for the threshold rule ("$\xi_0$, the threshold of Breiman's rule"), which Part 6.4 calls his *guess*. A student fresh from Part 6 meets the same name for two strategies. Proposed: in 6.6's table, "the threshold of Breiman's guess".

### 18. Page 7.6, SMALL. Row 2 of the table has no numbers under its distribution (line 75)

Every other row gives the 60% coin under the formula. Row 2's second column stops at $\operatorname{binom}(n, t, q)$. Proposed: "<br> On the 60% coin: $\operatorname{binom}(n, t, 0.4)$, for example $\operatorname{binom}(100, 40, 0.4) = 0.081$".

### 19. Page 7.6, SMALL. "The bell" means two things in Part 7 (line 87)

> "With many tosses, the bars form a bell."

In Part 7 *the bell* is the one that rings at the deadline (7.4 line 100, 7.5's box, $\phi_n^*$ in the table of letters on this page). Proposed: "With many tosses, the bars take the shape of the bell curve of Part 5.5."

### 20. Page 7.6, SMALL. The table of letters has no $t$ (lines 142 to 153)

$t$, the number of tails in a sequence, is in the text of 7.1 (line 99), of 7.4 (line 104) and in three rows of @tbl-rv. Proposed row: "$t$ | the number of tails in a sequence | 1 for HTH".

### 21. Page 7.4, SMALL. Exercise 4 needs a law that the page states only for a factor of ten (lines 177 and 193)

> Line 177: "with a stake ten times smaller, Kelly needs about a hundred times as many tosses."

Exercise 4 halves the stake, and only the answer says that the number of tosses goes with one over the square of the stake. Proposed, at the end of line 177: "So the number of tosses goes with one over the square of the stake."

## Stand-alone check, page by page

- **7.1.** The box has every fact the page uses (Kelly's factors, the chance of a sequence, bets on tails, fair bets stay fair), and every item is used.
- **7.2.** Complete. The brink, the bets that cancel, the staircase and the word *stepping stone* from 6.4 are all used.
- **7.3.** Complete. All six items are used, the allowance in the 99% coin's "3 games out of 10,000".
- **7.4.** Missing: the two facts about the bell curve (finding 2). The two results it looks back at (Parts 3.4, 4.2 and 6.1) are used.
- **7.5.** Complete for the body. The box's $0.81/\sqrt n$ needs Part 5.5 (finding 13).
- **7.6.** No box, as on the other lab pages. The list "this is where it came from" does the job.

The titles of the boxes on 7.4 and 7.5 name fewer parts than the boxes cite (7.5's "Parts 7.1 to 7.4" cites Part 1.3). That is the series' pattern, so I do not count it.

## Sequence check

- 7.1 lists five questions and names the page for each. Every one is answered where it says: the best chance on 7.1, the bets on 7.2, the triangles and the missing coin on 7.3, Kelly with more time on 7.4, every start on 7.5. Part 7.6 is the lab, as announced.
- Every closing pointer matches the next opening: 7.1 to 7.2 (nobody sells tickets), 7.2 to 7.3 (draw the bet for every amount), 7.3 to 7.4 (Kelly in tickets, and more time), 7.4 to 7.5 (every other start), 7.5 to 7.6 (the table and the three tosses), and 7.6 to Part 8 (nobody knows the chances). 6.6's closing paragraph sets up 7.1 correctly.
- "Part 7 in six lines" on 7.6 agrees with the pages. Each line states its page's bold takeaway.
- Every "Part 7.k in three sentences" matches its page, numbers included.
- Every link points at a page that exists, and every anchor (`#letters` on 1.5 to 7.6, `#play-lab` on 1.5, `#tbl-stones` on 7.2) is there.
- Nothing is promised and not delivered. The stepping stones of 6.4 come back on 7.2 with a new meaning that the page announces. The allowance of 7.2 carries 7.4 and 7.5. The deadline sweep of the lab repeats 7.3's third lab step from the other side.

## House rules

- No semicolons and no dash punctuation in the prose (the only `;` is LaTeX spacing in 7.5's display). No maths in headings.
- Capital letters for random variables ($S_3$, $S_3^*$, $H_k$), small letters for fixed numbers ($n$, $t$, $w$, $j$), Greek for fixed numbers and functions ($\xi$, $\kappa$, $\pi_i$, $\phi_n$, $\mu^*$). No clash apart from $n$ in the lab (finding 4).
- A classmate makes every claim in the exercises (7.1 questions 4 and 5, 7.2 question 5, 7.5 question 4), and the friend only takes the bets.
- "Stake" for a fraction and "bet" for dollars throughout, except "you bet half of your money" on 7.2 (finding 17).
- Displayed arithmetic holds to the last printed digit everywhere. I checked $0.3164 + 0.4219 = 0.7383$, $0.4219 + 0.4219 = 84.4\%$, $1{,}687.50/8 = 210.94$, $108 + 3 \times 72 + 3 \times 48 + 32 = 500$, $4 \times 8.1\% \approx 32\%$, $10 \times 0.81\% \approx 8\%$, $7 \times 2.6\% = 18.2\%$, $1.5^{10} \approx 58$, $1.5^{12} \approx 130$, $1/0.0081 \approx 123$ and $74.4 - 21.6 = 52.8$. The two footnotes of finding 8 are the only places where printed numbers do not subtract to the number beside them.
- Headings state claims that their sections support, apart from finding 10 (it needs "from \$500") and finding 7 ("every bet" is every bet on heads).
- The one-word closer on 7.6 has nine words.
