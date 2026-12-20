# Review: Favorable Games, Part 7: The Sawtooth Triangle Mystery

Second pass, 2026-12-19 evening. The report that stood here before (17:35) is kept as
`reviews/favorable-games-sawtooth/work/previous-report-1735.md`. I did not read it beyond its
first lines. This report is an independent read.

Read: `page.md` whole, `../sheet.md`, and all eight pictures (`cover`, `fig-staircase`,
`fig-stones`, `fig-sawtooth`, `fig-cushion`, `tbl-rv`, `play-5`, `play-sweep`). The folder has
no `lab*.png`, so INTERACTIVE LAB 1 was judged from its text. No other part was opened, so two
cross-references are marked UNSURE.

Scripts in `reviews/favorable-games-sawtooth/work/`: `check1.py`, `check2.py`, `check3.py`,
`count.py` (found there, read, rerun), `check4.py` and `check5.py` (new).

**Numbers.** Every printed number that I recomputed came out as printed: all of @tbl-tickets,
@tbl-play, @tbl-stones, @tbl-coins, @tbl-kelly, @tbl-time, @tbl-far, @tbl-hard, @tbl-rv, the
program's output, the eight answers, 73.3%, 50.4%, 76.3%, 97.8%, 91.2%, 99.9%, 13.0%, "three
games out of four" (73.9%), "one game out of a thousand" (0.114%), $28.44, 36 tails, 30.5 / 54.3
/ 23.9%, 393 and 3,990 tails, "41 times", "about $59" with 67% and 31%, the largest differences
65 / 37 / 19 / 8 / 3, "about 490" and "about 47,000" tosses, "500 million times". The faults are
in sentences, in two labs and in the letter $n$. None is in the arithmetic.

---

## Step 1. The reader's audit

Paragraphs that are not listed are fine for this reader. The first half of the page (tickets,
table, allowance, stones) is clear. Most entries are in the second half.

| # | First words | Label | What is missing | Sev |
|---|---|---|---|:-:|
| 1 | "You hold $500, so you can buy four tickets. (Put $125 into each of four envelopes" | STEP | Four envelopes on one coin sounds impossible (one envelope bets heads, another tails, on the same toss). The answer comes a section later with no pointer. | 1 |
| 2 | "And what about betting everything on the first toss?" | STEP | "These are four tickets as well" assumes that winning on a sequence is the same as owning its ticket. Not said. | 1 |
| 3 | "Take any strategy, and count the sequences on which it ends" | CROWDED, WHY | Five ideas in one paragraph: $w$, the swap to a fair coin, same sequence gives same money, a fair bet wins nothing on average, fair bets stay fair in a row. The reader does not know why a fair coin appears until three paragraphs later ("The fair coin was only there to help us count"). The sheet says: say the plan before the characters come on. | 2 |
| 4 | "$125, $500 and $875 have something in common." | CROWDED | The definition of a stepping stone is cut in two by a five-sentence bracket about Part 6. | 2 |
| 5 | "Your $500 lie exactly in the middle between these two stones." | STEP | "It has to be like that" gets one clause. The missing link: the tickets say that you land on $750 or on $250, and one bet moves you equally far both ways. | 1 |
| 6 | "One of your tickets begins with a head, and the other one" | STEP | The reader is not told first that the $50 can buy nothing, so the chance stays 36% whatever happens to them. Without that, "You may bet them too" has no reason and "every bet from $0 to $50 is a best bet" has no proof. | 2 |
| 7 | "**Bet just enough to land on the nearest stepping stone of the next row.**" | STEP | Called "his whole rule" after one case. On a stone ($500) two stones are equally near. The rule does not say that this is the case of @tbl-play. | 2 |
| 8 | Figure @fig-stones, caption "The stepping stones, and Breiman's way to play with $300." | LOST | Five kinds of marks. The orange $200 and $400 and the hollow dots are not named. "The grey lines show that every stone … lies in the middle" holds for four stones. For $250 and for the lower $500 the two lines are dashed or purple. | 1 |
| 9 | "The upper picture is Breiman's Figure 2, in dollars." | WORD, STEP | Pascal's triangle is not explained. Three tosses give 1, 2, 1, which is the row for two tosses, and six tosses give the row for five. The reader expects 1, 3, 3, 1 and is not told that the feet belong to the next row. | 2 |
| 10 | "With the same prices and the same order you buy the same tickets." | LOST | The bracket "(You only have to choose in the same way if two tickets are equally likely.)" is cryptic. It means the free choice between HHT, HTH and THH. | 1 |
| 11 | "What happens with many more tosses? Take 100." | CROWDED | New length, a bell, a new rule for winning (money when the bell rings), and Kelly plays past $1,000. The rule change decides the numbers that follow and is said in passing. | 2 |
| 12 | "3. **How many tails does the coin bring?**" | STEP | "which you know from Part 1" is the whole reminder. The formula is only $\sqrt{100 \times 0.6 \times 0.4}$. This reader needs $\sqrt{n\,p\,q}$ in words and letters first. | 2 |
| 13 | "Most of this difference comes from a rule, and not from the bets." | WHY | It comes after 76.3% against 97.8% and takes most of it back. The reader does not know which of 76.3% and 91.2% to remember, and every later table uses the first. | 2 |
| 14 | "Why does it grow faster? Every toss makes Kelly a little richer" | STEP | The reason is wrong as stated (see Step 4, E2), and the link from money to tails is missing. This paragraph carries the bold line above it. | 2 |
| 15 | "Then Kelly makes it in about 98 games out of 100" | STEP | Where 98 comes from is told only in the third bullet under @tbl-rv, 150 lines later. Where 490 and 47,000 come from is not told at all. | 2 |
| 16 | "You can use this as a rule of thumb: with a stake ten times smaller" | STEP | One pair of coins. (It holds: 55% against 50.5% gives 1,921 against 187,366 tosses. No error.) Say that a program tried other coins. | 1 |
| 17 | "That is the last theorem of the paper. To see why it is true" | CROWDED | The *worst start* was defined one paragraph earlier. Now a *hard start* replaces it, in a new game, with a new way to choose it. Why the argument leaves the worst start is in a bracket of six words. The sheet warns of exactly this: a new example and a new way to count in each paragraph. | 2 |
| 18 | "The hard start is $28.44, the price of all the tickets" | STEP | "Kelly is allowed only 36 tails" has no sum, although step 1 of the list above showed how to do one ($28.44 \times 1.2^{64} \times 0.8^{36} \approx 1{,}079$, and $719$ with 37 tails). | 1 |
| 19 | "Now take 10,000 tosses. From the hard start of that game" | STEP | "Ten numbers" is asserted. The hard start of this game is about $10^{-86}$ dollars. The body never says that a hard start in a long game is an absurd amount. A footnote in a closed box says it, for 1,000 tosses only. | 2 |
| 20 | Closed box: "- *The middle stone is below you.* Then a tail puts you on it" | LOST | "There you may have $j$ tails, and some of your tickets have $j + 1$" packs two facts. The $300 numbers should stand beside each bullet. | 2 |
| 21 | Closed box: "The second effect is the stronger one. So the last column shrinks" | SYMBOL | $\log n$ and $1/\sqrt n$: $n$ is not named here as the length of the game. The page's own table of letters says that $n$ counts the tosses that are left. | 1 |
| 22 | Closed box: "**Step 1: the money.** Kelly is allowed 4,000 tails if" | LOST | Three steps in one paragraph, and an equation in words that starts with a number the reader has to trust. | 2 |
| 23 | Answer 8: "With one toss you would be right. But you have three." | LOST | "After a tail you hold $350, and two heads are enough" reads as good news. It means: then you need both heads. | 1 |
| 24 | "As in Part 1, a distribution lists the values of a random variable" | CROWDED | One paragraph of seven sentences: three words, the gambler, three letters, the layout, the meaning of $P(X = x)$, and a sample reading. | 2 |
| 25 | "- **The best strategy turns your money into all or nothing.**" | WORD | "a Bernoulli variable" is not explained here. UNSURE whether Part 1 has the word. The sheet's list for random variables does not. | 1 |
| 26 | "[Part 1](../favorable-games-wealthy-friend/#play-lab) has a lab that plays" | CROWDED | Six sentences, a new control in each, before the reader has seen the lab. | 2 |
| 27 | "You need most of these letters only for the closed boxes." | SYMBOL | Says that $n$ counts the tosses that are left. The lab just above says "Tosses so far, n". See E3. | 2 |

No entry of severity 3. The page never loses this reader for good. It loses pace from "With more
time, Kelly catches up" on.

**Length.** `count.py`: about 6,600 words in the open (tables, code and closed boxes not
counted), of which about 780 are the two new boxes. The sheet gives 4,200 to 5,600 for a part.

---

## Step 2. The table of random variables

Recomputed with `check2.py` and `check4.py`, on the 60% coin and on the 75% and 90% coins.

**Row 1, $(H_1, H_2, H_3)$, the sequence.**

- Words: yes. But the body writes sequences as letters (HTH) and never writes $H_1$. The link "1
  for a head, 0 for a tail" stands only in the closed table of letters, below this box. Put it in
  the cell: "for each of the 8 sequences of 1s (heads) and 0s (tails)".
- Equation: correct. The eight chances add up to 1 ($\sum_t \binom3t p^{3-t} q^t = 1$).
  $h_1, h_2, h_3$ are not explained. $t$ is given in words. Better also $t = 3 - (h_1 + h_2 + h_3)$.
- Mean, variance, SD: three empty cells with no word. Write "a sequence is not a number, so it has
  no mean" in the cell or in the opening lines.

**Row 2, $n - (H_1 + \cdots + H_n)$, the number of tails in $n$ tosses.**

- This is an expression, not a symbol. The body speaks of "the number of tails" about forty times
  and never writes this. The sheet asks for a symbol plus words.
- Equation: correct, and the chances add up to 1. Mean $nq = 40$, variance $npq = 24$, SD
  $\sqrt{npq} = 4.899$, printed 4.9. All reproduced. $4.9^2 = 24.0$.
- Against the body: the body says "$\approx 5$ tails" and "give or take 5". The table says 4.9.
  Consistent, but say "4.9, which we round to 5" once.
- $n$ here is the length of the game. See E3.
- The illustration is not labelled "On the 60% coin", as it is in rows 1, 3 and 4.

**Row 3, $S_3$, your money with the best strategy, from $500.**

- Words: yes. The body never writes $S_3$ (it says "you hold"). The letter comes from earlier
  parts. Its subscript counts tosses that are over, in a part that declares that $n$ counts
  tosses that are left.
- Equation: correct for $p > \frac12$, and the two chances add up to 1. 0.648 and 0.352 reproduced.
- Mean $1{,}000(p^3 + 3p^2q) = 648$: reproduced. Variance $228{,}096$, printed "about 228,000":
  reproduced. SD $477.59$, printed $478: reproduced. $477.59^2 = 228{,}092$.
- Variance and SD are given only as numbers. See Step 5b.
- Agrees with the body (64.8%, and 35 games out of 100 in the lab).

**Row 4, $S_3^*$, Kelly's money, from $500.**

- Equation: correct, chances add up to 1. $864, $576, $384, $256 with 0.216, 0.432, 0.288, 0.064:
  reproduced, and equal to @tbl-kelly.
- Mean $500\,(1 + (p - q)^2)^3 = 562.43$: reproduced, also on the 75% coin ($976.56) and the 90%
  coin ($2,205.47, as play-sweep.png shows). Variance $34{,}902$, printed "about 34,900":
  reproduced. SD $186.82$, printed $187: reproduced. $186.82^2 = 34{,}902$.
- The value is written with $f^*$ and the mean with $(p - q)$. Use one of them in both cells.
- Variance and SD only as numbers. See Step 5b.

**tbl-rv.png.**

- The first column is too narrow. "$n - (H_1 + \cdots$" breaks before "$+ H_n)$", so the name of
  the random variable is split over two lines. "$S_3$, your money after three tosses, with the
  best strategy, from $500" takes seven lines.
- Rows 3 and 4 are about twice as tall as row 2. The line "On the 60% coin: $864 with chance
  0.216, …" wraps over five lines. A list of four short lines would read better.
- "about 228,000" and "24 in 100 tosses" each break over two lines. Readable.
- No formula is broken inside itself except the one in the first column.

**The three bullets under the table.**

- "Every chance in this part is a sum of its bars." Not every one. See E6.
- "We write it as $\text{Binomial}(n, 0.4)$": a number where the letter $q$ belongs.
- The third bullet explains the 98% of the body. It is the right explanation in the wrong place.

---

## Step 3. The lab box "Press play"

Numbers were not recomputed where the brief forbids it. I did recompute the chances by deadline,
because the moral of step 3 rests on them.

**Opening lines.** A reader can follow them, slowly. One paragraph names the hundred gamblers,
three groups of columns, the *Play moves* switch and the click on a row. Split it: two sentences
before the lab, the rest inside the steps where each control is first used.

**Step 1 ("Press *One step* three times").** Says what to do and what happens. Agrees with
play-5.png: the bold line goes $500, $250, $0, and Kelly's value is $384. It does not say where
to look (the bold green line, and the tile "Your money now"). It gives no reason. One sentence
would do: "The best strategy can lose everything in two tosses. Kelly's rule never does."

**Step 2 ("Read the tiles and the table").** Agrees with the screenshot: "65 best, 0 Kelly",
64.8%, mean $648.00, variance 228,096, average $650. Two small things.

- The text says "In the table $S_3$ has the mean $648". The lab's row is labelled "$S_n$, your
  money, with the best strategy". The reader looks for $S_3$ and does not find it.
- The moral ("not the safe one … 35 games out of 100") is supported.

**Step 3 ("Let Play move the deadline").** The numbers are right: 60%, 60%, 64.8%, 64.8%, 68.3%.
The moral is not. See E1. Also:

- No screenshot shows this sweep. play-sweep.png shows a sweep of "the chance, p" (dots from 0.60
  to 0.90), and no step of the box sweeps $p$. So step 3 could not be checked against a picture.
- In play-sweep.png the dots begin at 0.60 and the axis begins at 0.50. The opening lines say
  that Play runs a slider "from the left end of its range". UNSURE: the picture may only be an
  unfinished run.
- "Drag *Tosses so far* to 5, so that every game is over" is clear.

**The lab against the post.**

- The lab's footer (both screenshots): "With the best strategy you make the largest of the best
  bets of this part on every toss." The post teaches the opposite choice: "Bet just enough to
  land on the nearest stepping stone." See E4.
- The lab's title is "Play it: a few tosses to reach $1,000". The box is headed "Press play".
- In play-5.png the amber band reaches from about $170 to about $1,130. The best strategy's money
  is never above $1,000. The band is mean plus and minus one SD, as the footer says. A reader who
  has just learned "all or nothing" sees a band in the forbidden region with no word about it.

**A step to cut?** None. Step 1 is the weakest. Give it its reason or merge it into step 2.

---

## Step 4. Errors and conflicts

**E1. Lab step 3: "More time helps, but only on every second toss."**
True from $500 only. The lab has a slider "You start with". From $300 the best chance by deadline
is 0%, 36.0%, 36.0%, 38.9%, 44.1%, so the fourth toss and the fifth both help. From $600 it is
60.0%, 60.0%, 64.8%, 70.6%, 75.2% (`check4.py`). Correction: "From half of the goal, more time
helps only on every second toss. Move *You start with* to $600 and it helps on every toss after
the second."

**E2. "Why does it grow faster? Every toss makes Kelly a little richer on average, so the cushion
grows roughly in step with the number of tosses."**
The reason does not give the conclusion. A gambler who stakes 50% on the 60% coin also gets
richer on average with every toss (mean factor 1.1). Their allowance from $500 is 36 tails in 100
tosses and 368 in 1,000, against the usual 40 and 400. Their cushion is negative and falls. Part
1 taught exactly this difference. What makes the cushion grow is Kelly's growth rate above 0, the
series' own word. Correction: "Kelly's growth rate is above 0. So in a middle game Kelly's money
is multiplied by a little more than 1 with every toss. It takes a fixed amount of extra money to
stand one more tail (1.5 times as much). So the allowance moves away from the usual number of
tails, roughly in step with the number of tosses."

**E3. The letter $n$ has three meanings on this page.**

- "Let $n$ be the number of tosses that are *left*" (first box), repeated in the table of
  letters: "Here it counts the tosses that are left."
- The lab: "Tosses so far, n", "$S_n$", "the number of tails so far". This is the meaning that
  the page says it has dropped.
- @tbl-rv row 2 and the boxes "grows like $\log n$", "In a game with $n$ tosses": the length of
  the game.

Correction: keep "tosses left" out of the open text (it is needed only for $\phi_n(\xi)$ in the
boxes), and let $n$ be the number of tosses of the game in @tbl-rv and the last boxes, with one
sentence that says so. In the lab label the slider "Tosses so far" without a letter, or say in
the box that the lab counts as Parts 1 to 6 do.

**E4. The play lab's best strategy is not the rule that the post teaches.**
Footer of the lab: "you make the largest of the best bets". The post: "We take the $50, as
Breiman does", and "Bet just enough to land on the nearest stepping stone". From $300 with three
tosses the largest best bet is $300 and Breiman's is $50 (program output: "0 25 50 200 225 250
275 300"). From $500 with four tosses the largest is $375, and Lab 1 step 3 says "Breiman's bet
is $0". The chances are equal, so no number is wrong. But a reader who moves a slider sees bets
that the post never made. UNSURE how the lab really plays. I have only its footer. Correction:
let the lab play Breiman's rule, or add one sentence to the box: "Where several bets are best,
this lab takes the largest. Breiman takes the smallest. The chance is the same."

**E5. "So all four together have a chance of at most $4 \times 8.1\% \approx 32\%$. Kelly's
chance can't be further behind than that."**
True from the hard start. The same game's largest difference is 37 points (the page's own box:
"37 with 100"), from $59. The sentence reads like a bound for the game. Correction: "From this
start Kelly's chance can't be further behind than that."

**E6. "Every chance in this part is a sum of its bars."**
Not the 91.2% of the Kelly gambler who stops at $1,000. That chance depends on the order of the
tosses. Not, without a share of a bar, the 36% from $300 (the bar at 0 tails plus a third of the
bar at 1). Correction: "Kelly's chance and the best chance from $500 are sums of its bars."

**E7. "The largest difference of all is the one from our $500. … So $500 is Kelly's *worst
start* in this game."**
The difference is 64.8 points from every start between $500 and $578.70 (Kelly's three heads
reach $1,000 only from $578.71). `check4.py` scans every cent: the largest is 64.8, first reached
at $500. Not wrong, but $500 is one worst start of many. Correction: "So $500 is a worst start in
this game, and so is every amount up to $578."

**E8. "the bell" means two things.** In the body and in the table of letters a bell rings at the
deadline ("when the bell rings"). In the bullet under @tbl-rv "the bars form a bell" is the
normal curve. The sheet fixes *the bell* as a word of Part 7. Correction: "With many tosses, the
bars take the shape of a hill" or just "the bars come close to one smooth curve, the *normal*
distribution".

**E9. "Then Kelly makes it in about 98 games out of 100."**
At twice the give-or-take exactly: 97.9% to 98.4% for the 60% coin between 487 and 500 tosses (`check5.py`).
Beyond that it is more. The rule says "at least twice". Round in the safe direction: "Then Kelly
makes it in at least about 98 games out of 100."

**E10. Intro, list item 3: "With $500 and three tosses it is useless."**
Only on coins below 63% ($(2p)^3 < 2$). On the 75% coin Kelly's three heads make $1,687, and
Kelly's chance is 42.2% against 84.4%. play-sweep.png shows 72.9% at $p = 0.9$. The item stands
two paragraphs after "the best bets are the same" for every coin, so the reader may carry the 0
to every coin. Correction: "On the 60% coin, with $500 and three tosses, it is useless."

**Headings against their sections.** Read alone and with their sections: all agree. "With more
time, Kelly catches up" holds on the section's numbers (13.0% against 64.8%, 76.3% against 97.8%,
99.9% against nearly 100%).

**Figures against text.** @fig-staircase, @fig-sawtooth and @fig-cushion agree with their
sentences and captions. @fig-stones: see audit entry 8. Cover: agrees.

**Worked examples against conclusions.** @tbl-play, the $300 walk, @tbl-kelly, the four-toss
example and the answers all support what they are used for. The $300 walk reaches 0.36 as the
staircase says.

**Comparing and advising sentences tested and found true:** "no strategy has a better chance",
"Between two steps, extra money is no use at all", "It is the same for every stone", "the nearest
stone is always the middle one", "you fail in only 3 games out of 10,000", "The program finds the
same bets on all five coins", "the best strategy can stand more", "the cushion grows faster than
the give-or-take" (60% coin: 3 and 5, then 47 and 15; 51% coin: −13 and 16, then 32 and 50),
"about as good as 100 tosses of the 60% coin" (74.2% and 76.3%), "nearly a hundred times as many"
(96), "The second effect is the stronger one", "Most of this difference comes from a rule" (14.9
of 21.5 points).

---

## Step 5. The series' rules

- **"the bell"** used for the normal curve: "**With many tosses, the bars form a bell.**" (E8)
- **$n$**: three meanings (E3). The sheet has $n$ as tosses played in every other part.
- **A random variable without a symbol**: the number of tails is "$n - (H_1 + \cdots + H_n)$" in
  the table and words everywhere else. It is the main random variable of the second half.
- **"growth rate"** (Part 1's word for $\mu$) is avoided where it is meant: "Every toss makes
  Kelly a little richer on average" and "their money grows slowly". Use the fixed word.
- **"on average"**: used correctly, twice. "in the mean" does not occur. "the mean of your
  money" is the noun, correct.
- **"typically"**: once, in a footnote, for the middle game. Correct.
- **"can't"**: "they can't get to $1,000 in three tosses", "$w$ can't be more than 4", "Kelly's
  chance can't be further behind". All three are true impossibilities, not chance 0. Correct.
- **Capital, small, Greek**: $S_3$, $S_3^*$, $H_k$ capital and random. $w$, $j$, $t$, $h_k$ small
  and fixed. $\xi$, $\kappa$, $\pi_i$, $\phi_n$ Greek and fixed. All correct. $t$ and $h_k$ are
  missing from the table of letters.
- **The star**: $\phi_n^*$ is Kelly's chance and not the best one. The page says so. Fine.
- **Short bars, capital mu, entropy as H, vig**: none.
- **Words of later parts**: none found ("Market", "log-loss", "edge", "option" do not occur).
- **UNSURE 1.** "(The word is from Part 6. There, too, you went from stone to stone…)". The sheet
  lists *stepping stones* under Part 7, and for Part 6 only the two-thirds game, distance
  covered, floor and wasted distance.
- **UNSURE 2.** "(Part 4 showed that by folding a tree.)" The sheet puts *fold* and the *fair*
  bet in Part 3, and *freeze* in Part 4.
- **The pattern of a section** is kept in the first half (question, tiny case, table, rule, bold
  line). In "Breiman's last theorem" the bold line comes before the tiny case.

---

## Step 5b. The general case first

Each form below was tried on a second coin (75%, and 51% or 90% where noted).

**Rows of @tbl-rv with a number where a formula exists.**

- Row 3, variance: only "about 228,000". Formula: $1{,}000^2\, c\,(1 - c)$ with $c = p^3 + 3p^2q$,
  the chance of the goal. Equal to $10^6\, p^2 q^2 (p + 3q)(3p + q)$. 75% coin: 131,836.
- Row 3, SD: only "$478". Formula: $1{,}000 \sqrt{c\,(1 - c)}$. 75% coin: $363.
- Row 4, variance: only "about 34,900". Formula:
  $500^2 \bigl[(1 + 3f^{*2})^3 - (1 + f^{*2})^6\bigr]$. 75% coin: 386,169. 90% coin: 1,360,165
  (the lab shows $1.4 \times 10^6$).
- Row 4, SD: only "$187". Formula: the square root of the line above. 75% coin: $621.
- Row 2: the formulas are there. The numbers are not labelled "On the 60% coin".
- Row 4, mean: in letters, but with $(p - q)$ where the value has $f^*$. Write $500\,(1 + f^{*2})^3$.
- Bullet 1: "$\text{Binomial}(n, 0.4)$" should be $\text{Binomial}(n, q)$, then "on the 60% coin
  $q = 0.4$".

**Places in the body.**

- "**With three tosses left, a ticket on any sequence costs an eighth of the goal.**" General:
  with $n$ tosses left a ticket costs the goal divided by $2^n$. (Four tosses: a sixteenth. The
  body uses this for 4, 10 and 100 tosses and never states it in the open.)
- "That is the whole difference between 60% and 64.8%." General: you swap HTT (chance $pq^2$) for
  THH (chance $p^2q$) and gain $p^2q - pq^2 = pq\,(p - q)$. 60% coin: 0.048. 75% coin: 0.094.
- @tbl-coins, "Your best chance": $p^3 + 3p^2q$, which stands only in @tbl-rv.
- "A head multiplies Kelly's money by 1.2, and a tail multiplies it by 0.8." General: by $2p$ and
  by $2q$. Now only in a footnote, in words. 75% coin: 1.5 and 0.5.
- "So Kelly's allowance is 43 tails." General: the largest $t$ with
  $500 \times (2p)^{n-t} (2q)^t \ge 1{,}000$. Checked: 477 on the 51% coin with 1,000 tosses, 6 on
  the 75% coin with 20.
- "Here it is $\sqrt{100 \times 0.6 \times 0.4} \approx 5$ tails." General: the usual number is
  $nq$ and the give-or-take is $\sqrt{n\,p\,q}$. 51% coin, 1,000 tosses: 490 and 15.8.
- "one tail less makes Kelly $1.2/0.8 = 1.5$ times as rich". General: $p/q$ times. 75% coin: 3.
- "the likeliest number of tails has a chance of about $0.81/\sqrt n$". General:
  $1/\sqrt{2\pi\, p\, q\, n}$. 60% coin: 0.814. 75% coin: 0.921. In a closed box, so a footnote
  is enough.
- Lab step 3, "$600 … $648 … $683": $1{,}000\,p$, $1{,}000\,(p^3 + 3p^2q)$,
  $1{,}000\,(p^5 + 5p^4q + 10p^3q^2)$.

The ticket table, the play table and the stones are worked examples that find a rule. They may
stay in numbers.

---

## Step 6. Verdict

**The five places that most need work, worst first.**

1. **"Why does it grow faster?" (E2, audit 14).** The bold line of the section rests on a reason
   that is also true of a gambler whose cushion shrinks. Replace the paragraph with the corrected
   wording in E2. It is four short sentences and uses a word the reader already owns.

2. **"Breiman's last theorem" (audit 17, 18, 19, E5, E7).** Two named starts in two paragraphs.
   - Say why the argument leaves the worst start: "The worst start is hard to find. A start close
     to it is easy to find, and the argument is the same there."
   - Show the one sum for 36 tails.
   - Move the footnote about absurd amounts into the body, with the 10,000-toss figure: "In so
     long a game the hard start is far less than a cent. That is no worry. Kelly's money grows
     that much too."
   - Add "from this start" to the 32% sentence.

3. **The 100-toss game and its stopping rule (audit 11, 13).** Move the content of "Most of this
   difference comes from a rule" up, straight after the bell: "This is not quite a fair match. The
   best strategy stops at $1,000. Our Kelly gambler plays on and can lose it again. We follow
   Breiman here." Then add one column to @tbl-time, "Kelly, if they stop at the goal" (91.2% for
   100 tosses), and cut the later paragraph.

4. **"Nobody can do better" (audit 3).** Put the plan first, then split in three. "We count the
   winning sequences with a trick. We swap the coin for a fair one. On a fair coin no strategy
   makes money on average, and that limits how many sequences can win." Then one paragraph for
   "same sequence, same money", one for "the mean stays $500".

5. **$n$ and the play lab (E1, E3, E4, Step 5b).** One meaning for $n$ in the open text. Qualify
   the moral of step 3 with "from half of the goal". Say which best bet the lab takes. Give rows
   3 and 4 of @tbl-rv their variance and SD in letters. Widen the first column of the table.

Smaller, and cheap: the Pascal sentence (audit 9: "With three tosses left the feet are the stones
for two tosses. Two tosses have 1 sequence with no tail, 2 with one and 1 with two."), the Part 6
bracket (audit 4: cut it to one sentence or a footnote), the $50 (audit 6: start with "The $50
can't buy a third ticket. So they don't change your chance, whatever you do with them."), E6,
E8, E9, E10, and about 1,000 words of length.

**Ratings for this reader.**

- Clarity of the ideas: 7
- Ease of reading: 6
- Wish to read the next part: 7
