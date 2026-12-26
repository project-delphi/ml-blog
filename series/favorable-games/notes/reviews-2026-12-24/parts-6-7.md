# Report on Parts 6 and 7 (pages 6.1–6.6 and 7.1–7.6)

How to read the quotes: “curly quotes” hold the exact text of `page.md` or `boxes.md`, TeX and backslashes included, so a text search finds them. ‘Single quotes’ hold words that stand only inside a picture (a lab's note, a tile, a label). Replacements are in *italics*.

What I could not do: the labs were seen as pictures and through the text around them, not moved by hand. Where a finding says what a lab shows at another slider position, I computed the number myself and say so.

---

## Step 1. The audit (boxes shut)

How bad: 1 = a small bump, 2 = slows down and rereads, 3 = stops understanding, or stops reading.

### 6.1

- “If they win, the staked half brings in twice its size, and their money *doubles*.” — **STEP** — "Twice its size" can be read with or without the stake itself; one line of numbers would settle it (you hold \$2, you bet \$1, a win brings \$2 and your dollar comes back: \$4). — **1**
- “If you land exactly on the goal, the mean length of a race is the distance divided by the speed.” — **STEP** — One game in which two calculations agree becomes a rule for all races; the page should say here that 6.2 shows why. — **1**
- “On average, every toss takes the log of the money up by the speed, and the last toss is no exception.” — **STEP** — In the race just shown the last toss adds 0.18 to the log, nine times the speed, so the reader cannot follow "no exception", and 6.2 says later that the last toss is always a head. — **2**
- “Can it happen that Kelly never arrives? Look at what the goal asks for.” — **LONG** — The reader has just been told that the mean is 690.27 tosses and believes that races end; and 90, 585 and 5,538 heads come without a calculation (it is in a closed box). — **1**
- Lab 1, the note in the picture: ‘the dotted line, once the curves reach it, is what the whole world produced in 2025’ — **PICTURE** — No such line is in the picture as it opens, and no step needs it. — **1**

### 6.2

- “every $\mu^*$ above the line costs one toss” — **WORD** — "The line" is the fraction bar of the formula above; on a page about goals the reader looks for a goal line. — **1**
- “The lab also has a referee, who stops every race at toss $n$, whether it is over or not.” — **PICTURE** — The open text gives no reason for a referee (the reason is in a closed box), and in the position in which the lab opens (toss 500) a slide from 30% down to 20% makes the number of tosses go *up*, from 468.84 to 478.39, against the heading over the lab. — **2**

### 6.3

- “the last head multiplied it by $1 + f^* = 2p$” — **STEP** — Why $1 + f^*$ is $2p$ is not said ($1 + p - q = 2p$, because $1 - q = p$). — **1**
- “shortfalls add up to $\log 2 = 0.693$ on average, and no more than that, however long they play.” — **STEP** — The reader no longer knows where the log of 2 comes from, and exercise 3 needs to know that it is the same on every coin. — **1**
- “In the second one not even a toss or two is left over. The two overshoots cancel on average when the goal is far away. (On some special coins they don't.)” — **CROWDED** — Three remarks about a toss or two that the page has just told the reader to ignore. — **1**
- The heading “A farther goal costs Kelly and the splitter nothing extra” — **LOST** — After “Every zero on the goal costs the same” (6.1) this reads as false, and the first lab step under it says “The race gets twice as long”; it means "nothing extra *above the floor*". — **2**

### 6.4

- “We have not been able to solve this problem, but we hopefully conjecture that an optimal strategy is:” — **LOST** — One long sentence with $\xi_0$, $\Lambda^*$ and "unity" comes before the plain version; put the plain version first and the quotation after it. — **1**
- The table of all threshold rules, “No end, or no rule at all. At \$12 the bet to the goal is all that you have, and a loss there ends the race for ever.” — **CROWDED** — Whole arguments stand inside table cells, and the first row does not say how somebody with \$14 ever gets to \$12 (lose \$11, then \$3, \$6, \$12); the reader needs only "every threshold takes 4.67 plays or more". — **2**
- The heading “The fastest bet is not the one that is most likely to be there soon” — **LOST** — A bet cannot "be there"; the reader has to read the section to find out who is where. — **1**
- “If you lose, you hold \$3, and from there it takes at least four more plays.” — **STEP** — Four only if you go on staking half; with everything on each play it is three (see finding 9). — **1**
- “2. **Set the first bet to \$5, and go back to play 2.**” — **PICTURE** — The lower picture and two tiles now show ‘mean plays so far’ as 2.00 for \$5 and 1.33 for the bet to the goal, so the slower bet looks like the faster one; the open text never says what "so far" means. — **2**

### 6.5

- “(The best threshold rule is the one whose largest delay is smallest, if you look at all starting points from 5% of the goal up. Below 5% the computer plays like Kelly.)” — **CROWDED** — The smallest of the largest delays, with a cut at 5%, on the way to a figure that the reader has not seen yet; this is a footnote. — **2**
- The section that begins “Look at the right side of the figure first. From about 78% of the goal on, the fastest strategy bets to the goal.” — **WHY** — The page has already said “But it is wrong by so little that you would never notice.”, and now come a ragged line and six places (64%, 69.4%, 77%, 78%, 79%, 83.3%); the half of the page that the reader can use, “To look at the goal saves four tosses in 690”, comes only after it. — **2**
- “In the lab you move the goal away.” — **PICTURE** — No slider is called a goal: the slider is ‘The floor, n tosses’ and the goal is a tile, ‘e to the power n μ*’; the line jumps between 2 and nearly 7 for near goals while the text says “nothing much happens”; and the note names ‘the golden coin’, which only a closed box explains. — **2**

### 6.6

- The open box “The random variables of this part, and how each one is distributed” — **LOST** — Five rows of formulas, most of which no page has derived (the variances, the chance with $\binom{2j}{j}$), with an introduction like “The second column gives each distribution as far as it has a short form: as equations in the first two rows, as a sum of $d$ independent copies in the third, and in the last two rows as a smallest value and a bound.” — **3**
- “$\log_2 V_k$, the doublings that play $k$ adds” — **SYMBOL** — $V_k$ is explained only in the closed box of letters, further down. — **1**
- “1. **Press *One step* until you arrive.** Your first two plays are halvings, so you hold \$0.25 and need three doublings.” — **PICTURE** — The axis runs from \$1 to more than \$10^80 and over 500 plays, so a race that goes from \$1 to \$0.25 to \$2 in nine plays cannot be seen in it. — **2**

### 7.1

- Lab 1: the lower picture, the tile ‘The most tails that your tickets allow’, and ‘when the bell rings’ in the note — **WORD** — The allowance comes on 7.2 and the bell on 7.4, and no step uses the lower picture. — **1**

### 7.2

- “Your \$500 lie in the middle between these two stones, and it has to be like that.” — **STEP** — The two numbers that make it clear are missing: before the toss \$375 are in the three tickets that begin with a head (half of \$750), and \$125 in the one that begins with a tail (half of \$250). — **2**
- “After a tail you hold \$200 with one toss left, and that is not enough any more.” — **WHY** — The figure goes on and bets all \$200 (dashed lines to \$0 and \$400); the open text never says what to do when your money does not pay for one ticket, and the rule says "bet it". — **2**
- “We call such amounts **stepping stones**, like the amounts in” — **WORD** — In 6.4 the stones are fixed amounts and belong to Kelly's stake; here they move with every toss and have nothing to do with Kelly. — **1**
- “Up to \$50 your chance is 36.0%, and from \$200 on it is 36.0% again.” — **WHY** — The reason (HHH and HHT both begin with a head) comes only on 7.3. — **1**

### 7.3

- “The feet are stones of the next row, so the widths count the tickets of the next row.” — **STEP** — The link is missing: from one stone to the next you pay for all the tickets with one more tail. — **2**
- “The price of a stock option works in the same way” — **WORD** — This reader has met no options, and the sentence does not say what one is. — **1**
- “There are more triangles now, and they are lower.” — **PICTURE** — The lab stands at four tosses before this step, and from four to five the tallest triangle keeps its height, \$187.50; it is lower only than with three. — **1**

### 7.4

- The whole page, which asks “So when is the deadline so far away that you can bet like Kelly?” — **CROWDED** — Pieces of tickets, two allowances, stopping at the goal, the cushion, square-root growth, and a rule of thumb with three columns, in one page; the question is answered only in the fifth section. — **2**
- “Every toss adds to the log of Kelly's money on average, and every extra bit of money pays for another tail.” — **STEP** — From the log of the money to a number of tails in one sentence; a number would do it: the cushion grows by one tail for about every 20 tosses (from 3 tails to 47 over 900 tosses). — **1**
- “So the number of tosses goes like one over the *square* of the stake, and that gives the rule of thumb in the last row.” — **STEP** — The square is explained, the 10 is not (58 × 0.4² = 9.3, 231 × 0.2² = 9.2, 905 × 0.1² = 9.05, rounded up). — **1**

### 7.5

- “(Kelly's worst start is not exactly the hard start, but it is always close to it, and there the argument is the same.” — **LOST** — Two starts with similar names: the theorem is about one, the explanation is about the other, and the footnote gives \$59 where the text has \$28.44. — **2**
- “To be allowed 4,000 tails as well, Kelly would need 41 times as much money.” — **STEP** — The 41 comes from nowhere, and it carries the whole explanation of why so few numbers lie between the two allowances; the reason is in a closed box. — **2**
- “With 1,000 tosses the hard start is far less than a cent.” — **WHY** — From here on the examples are about starts that nobody can hold, and the reader doubts that they matter. — **1**
- The figure and the cover: the label ‘65 points’ — **PICTURE** — It stands next to the dot for 10 tosses, which is at 60%, and not next to its own dot. — **1**

### 7.6

- The open box “The random variables of this part, and how each one is distributed” — **LOST** — As on 6.6; the variance ${4S_0^2\,p^2 q^2}$ times two more factors has no derivation and no use on the page. — **3**
- Lab 1, the note in the picture: ‘With the best plan you make the largest of the best bets of this part on every toss.’ — **PICTURE** — That is not the rule that the page has just given (see finding 16). — **1**
- The cover says ‘63 of the hundred are at the goal’ and the lab says “65 are at \$1,000” — **PICTURE** — Two different hundreds with nothing that says so. — **1**

### Ten of the twelve pages

- “If you forget a letter, look in the table of letters of” — **LONG** — Six or seven links in one line, in the box at the start of 6.1–6.5 and 7.1–7.5; one link to one table of all the letters would do. — **1**

---

## Step 2. The exercises

This reader can do every exercise from the open text, and every printed answer is right and answers its own question. Two of them wobble:

- **6.3, exercise 3** (75% or 25%): the open text gives the log of 2 for the 60% coin only. The reader gets 5.3 tosses by analogy, without knowing that the sum is the same on every coin.
- **7.2, exercise 6** (ten tosses, two tails): it needs 45 sequences with two tails, and the open text counts sequences only by listing them. A reader who has forgotten "10 choose 2" is stuck here.

---

## Step 3. The new problems

1. **About 1,380 tosses, or a little more.** The log of 1,000 is 6.908, and 6.908/0.005 = 1,382; the way past the goal adds a few. (Exact mean: 1,388.) Told by 6.1: “So the race should take $\log x / \mu^*$ tosses.”
2. **No.** 600 is below the floor of 686.13. Told by 6.3: “On average, the race to \$1,000,000 takes at least 686.13 tosses, whatever the strategy.” (One lucky race can be that short, the mean cannot.)
3. **About 50 tosses later:** 1.0/0.0201355 = 49.7. Told by the formula on 6.3 that begins “\text{a rival arrives later by} \;\approx\;”.
4. **\$10, where Kelly would bet \$18.** Told by 6.4: “So here you should bet *less* than Kelly, just enough for a head to take you to the goal.” That 90% is close enough is told by 6.5: “From about 78% of the goal on, the fastest strategy bets to the goal.”
5. **A ticket costs \$125, you can pay for two, and the best chance is 0.216 + 0.144 = 36%.** Told by 7.1: “With $n$ tosses left, a ticket on any sequence costs the goal divided by $2^n$.” and by its example, “the same as with \$250”.
6. **Bet nothing, or bet all \$250. Both give 36%.** Nothing goes with the tickets HHH and THH, everything with HHH and HHT; every bet between them gives only 21.6%. Told by 7.3: “If you hold one of these amounts, the nearest stone is no distance away, and so you bet nothing.” and by 7.2: “You may take any of the three, because they are equally likely, so let us take THH.” The rule in bold gives only the first of the two answers; the second takes the tickets.
7. **Only the chance changes:** 0.343 + 0.147 = 49%. The price, the two tickets and the bets stay. Told by 7.3: “The coin only decides how often your tickets win.”
8. **Not fully solved with the open text.** The reader finds that the chance is 0: a ticket costs \$500 with one toss left, and 7.2 says “Money that does not pay for a whole ticket is no use.” So they would keep the \$400. But no sentence of the open text says so, and the rule in bold says the opposite: the nearest stone of the next row is \$0, so it tells you to bet all \$400. Only a closed box on 7.2 has the case: “(With less money than a ticket costs, no bet can help you, and any rule is as good as any other.)”
9. **No.** An edge of 10% is a stake of 10%, and 10/0.1² = 1,000 is less than 2,000. So bet like Kelly, 10% on every toss, and stop at the goal. Told by 7.4: “If at least $10/f^{*2}$ tosses are left, bet like Kelly, and stop at the goal.” (Checked: that Kelly gambler gets there in 99.8% of the games.)

---

## Step 4. The sceptic

Every number below comes from my own programs in `scratch/`. They are exact calculations, except the two comparisons "on the same tosses" in findings 1 and 2, which are simulations (40,000 and 100,000 games). "Kelly who stops" stops at the goal.

### Important

1. **6.3, the theorem list has lost "on average".** “Nobody beats Kelly by more than a fixed number of tosses.” and “If your shortfalls add up to a finite number, you arrive a fixed number of tosses after Kelly.”
   - *Counterexample:* On the same tosses, a gambler who always stakes 25% reaches \$1,000,000 ten or more tosses before Kelly in about 20 of 100 games, and a hundred or more before Kelly in about 3. The page's own bold line, “no strategy beats Kelly by as many as 10 tosses on average”, has the words.
   - *Replace with:* *On average, nobody beats Kelly by more than a fixed number of tosses.* And: *If your shortfalls add up to a finite number, you arrive on average a fixed number of tosses after Kelly.*

2. **6.6, the bold advice is false in a short race, and Part 6 itself says so.** “A larger stake than Kelly's does not get you there sooner. A better bet does.” (also point 2, “Above Kelly's stake the growth rate is lower, and you arrive later.”, and the heading “A larger stake than Kelly's does not get you there sooner” on 6.2).
   - *Counterexample:* From \$1 to \$1.25 a steady 25% takes 14.2 tosses on average, and Kelly 16.3. From \$1 to \$2 a steady 22% takes 38.3, and Kelly 38.7. In the race to \$10 on the same tosses, always 25% is there first in 51 of 100 games, and Kelly in 37.
   - *Disagrees with:* 6.5, “At 78% this bet is a stake of 28%, which is even larger than Kelly's. It is worth it, because now one head is enough.”, and with point 4 on the same page. The bold line of 6.2 has the right limits: “In a long race, a steady stake far above Kelly's takes you to the goal later on average”.
   - *Replace with:* *In a long race a larger stake than Kelly's gets you there later on average. A better bet gets you there sooner.*

3. **6.1, the last toss is an exception.** “On average, every toss takes the log of the money up by the speed, and the last toss is no exception.”
   - *Counterexample:* The toss that ends a race is always a head, so it adds log 1.2 = 0.182, nine times the speed of 0.0201. 6.2 says it: “A race stops at a lucky moment: its last toss is always a head”. The rule for the mean is right all the same, but not for this reason.
   - *Replace with:* *Why does that matter? The climb does not end at the goal. In this race the tosses together climbed 13.8155 + 0.1461, and not only 13.8155. So it is the whole climb that you divide by the speed. (The last toss is always a head. Part 6.2 shows with a crowd of gamblers why the rule holds all the same.)*

4. **7.2, the rule in bold tells you to bet everything for nothing.** “Bet just enough to land on the nearest stepping stone of the next row.” (repeated on 7.3 and as point 2 on 7.6).
   - *Counterexample:* With less than one ticket the nearest stone is \$0. With \$400 and one toss left the rule bets all \$400, and the chance of \$1,000 is 0. With \$100 and three tosses left it bets everything three times: you lose it all in 78 of 100 games, end with \$800 in the other 22, and are never at the goal. The figure on 7.2 shows such a bet, all of the \$200, right after the text has said “that is not enough any more”.
   - *Replace with:* keep the rule and add one sentence: *If your money does not pay for a single ticket, no bet can get you there, so keep it.* Take the dashed lines from \$200 out of the figure.

### Minor

5. **6.5, “everywhere” holds on the 60% coin.** “On average, Kelly is the fastest way to everywhere, to within a few tosses.” (also 6.6, “On average, nobody reaches it more than a few tosses before Kelly does.”, and the heading “On average, nobody beats Kelly by more than a few tosses” on 6.3).
   - *Counterexample:* From half of the goal, looking at the goal saves 23 tosses on the 52% coin (889 against 866) and 46 on the 51% coin (3,512 against 3,466).
   - *Replace with:* *On our coin Kelly is, on average, the fastest way to everywhere, to within a few tosses.* (On a weaker coin it is more tosses, but a smaller share of the race: to \$100 Kelly is 0.2% above the floor on the 51% coin, and 1.8% on the 60% coin.)

6. **6.2, a heading and its lab disagree.** “No stake on the slider beats Kelly's 20%”
   - *Counterexample:* The lab opens with the referee at toss 500. There a stake of 30% shows 468.84 tosses, 28% shows 467.99, and Kelly's 20% shows 478.39. Even at toss 1,000 a stake of 21% shows fewer than Kelly (664.10 against 666.20).
   - *Replace with:* open the lab at $n = 10{,}000$, or change the heading: *Once every race is over, no stake on the slider beats Kelly's 20%*.

7. **6.3, “whatever the goal” is too wide.** “for the three rivals of @fig-delays the difference is worth less than two tosses, whatever the goal.”
   - *Counterexample:* With a goal of \$2 the difference is 2.24 tosses for the gambler at 30%; with a goal of \$1.10 it is 3.45, and 4.97 for the learner. From \$10 up the largest is 1.94.
   - *Replace with:* *... is worth less than two tosses, for every goal from \$10 up.*

8. **6.3, a heading that contradicts 6.1 and its own lab.** “A farther goal costs Kelly and the splitter nothing extra” against “every zero on the goal costs 114 tosses” (6.1) and “The race gets twice as long” (the first lab step under the heading).
   - *Replace with:* *However far the goal, Kelly and the splitter pay the same extra tosses*.

9. **6.4, four plays is not the least.** “If you lose, you hold \$3, and from there it takes at least four more plays.”
   - *Counterexample:* Betting everything triples the money: \$3, \$9, \$27, and then a bet of \$4.50 lands on \$36. That is three plays.
   - *Replace with:* *If you lose, you hold \$3, and one more play can't take you to \$36.*

10. **7.5, “always close to it”.** “(Kelly's worst start is not exactly the hard start, but it is always close to it, and there the argument is the same.”
    - *Counterexample:* With 100 tosses the worst start is \$59 and the hard start \$28.44, twice as much; with 200 tosses \$7.92 and \$2.84; with six tosses \$750 and \$343.75. They are close only when you count in tails (41 and 40).
    - *Replace with:* *(Kelly's worst start is not exactly the hard start. With 100 tosses it is about \$59, where the best plan is allowed 41 tails and Kelly 37. The argument is the same.)*

11. **7.4, the first line of the summary is true for the 60% coin only.** “shortly before a deadline none of the pieces is a full ticket” (the subtitle says it too: “Kelly buys a little of every ticket and no full one”).
    - *Counterexample:* On the 75% coin with three tosses left, Kelly has \$210.94 in the ticket HHH, 1.7 full tickets, and a chance of 42.2%. That is the page's own answer to exercises 1 and 2.
    - *Replace with:* *and three tosses before the deadline, on the 60% coin, none of the pieces is a full ticket*.

12. **7.4, a heading that holds for a hundred tosses.** “Most of the difference goes away when Kelly stops at the goal”
    - *Counterexample:* Of the difference between Kelly who plays on and the best plan, stopping closes 69% with 100 tosses left, but only 34% with 20 (the page's exercise 6) and 21% with 10 (the first row of its next table).
    - *Replace with:* *With a hundred tosses left, most of the difference goes away when Kelly stops at the goal*.

13. **7.3 and 7.6, the odds are missing.** “The picture is the same for every coin that is in your favour.” (subtitle of 7.3) and “The best bets are the same for every coin that favours heads.” (point 3 of 7.6).
    - *Counterexample:* The 40% coin at odds of 3 (Part 2) is in your favour too, because 0.4 × 3 = 1.2. One toss before the end a third of the goal is enough there, and not half, so the stones and the triangles lie elsewhere. The two-thirds game of 6.1 does the same for the sentence on 7.6: a win is likelier than a loss, and one play before the end \$12 are enough for a goal of \$36.
    - *Replace with:* 7.3's own sentence, “The picture is the same for every coin that lands heads more often than tails.”; and on 7.6: *At even money the best bets are the same for every coin that favours heads.*

14. **7.2, a dollar can be wasted.** “which owns the likeliest tickets without wasting a dollar”
    - *Counterexample:* With \$300, \$50 buy nothing. The page says so: “But you still have the \$50 that are left over.”
    - *Replace with:* *which owns as many of the likeliest tickets as your money can pay for*.

15. **7.5 and 7.6, "far" and "long" mean two things.** “So near a deadline you count tickets, and far from it Kelly does nearly as well, from every start.” (7.5) and “In a long game Kelly nearly keeps up with the best plan from every start.” (7.6), a few lines after “That is 250 tosses on the 60% coin” as the meaning of "many".
    - *Counterexample:* With 250 tosses left, Kelly who stops has 66.7% from \$10 where the best plan has 80.4%, and 85.0% from \$50 where it has 93.8%. If Kelly plays on, the worst start costs 29 points with 250 tosses. With 1,000 it still costs 19, and that number stands in 7.5's own figure, under a cover that says ‘Kelly nearly keeps up from every start’.
    - *Replace with:* *very far from it* and *In a very long game*; and in point 4 of 7.6 add 7.4's sentence “With less than half of the goal you need more time.”

16. **7.6, the lab does not play the rule of the page.** The note says ‘With the best plan you make the largest of the best bets of this part on every toss.’, and point 2 says “Bet just enough to land on the nearest stepping stone of the next row.”
    - *Counterexample:* Set the start to \$300 with three tosses left. The rule bets \$50, and the largest best bet is all \$300. The chance is the same, 36%, but the reader sees another game than the one on 7.2. (I read the note; I could not move the lab.)
    - *Replace with:* let the lab make Breiman's bet.

17. **6.6 against Part 7.** “If you must be there by a certain day, you need other bets, and Part 7 has them.” Part 7 ends with “Far from it bet like Kelly, and stop at the goal.”
    - *Counterexample:* For the race from \$1 to \$1,000,000 with 690 tosses left, other bets do help: 70% against 57% for Kelly who stops. With 2,000 tosses left Kelly who stops gets there in 99.9% of the games, and no other bets are needed.
    - *Replace with:* *If you must be there by a certain day, and it is near, you need other bets, and Part 7 has them.*

### Tested and found true

So that nobody tests them again: Breiman's nearest-stone rule reaches the best chance for every amount, with one to eight tosses and coins from 51% to 99%; the rules of thumb $5/f^{*2}$, $10/f^{*2}$ and $20/f^{*2}$ are on the safe side on every coin that I tried from 53% to 99%; the largest difference on 7.5 falls with every extra toss from 5 to 120; “never by more than 0.13 of a toss”, 78%, 16% to 23%, and "less than a hundredth of a toss" on 6.5; all threshold rules on 6.4, and \$5 ahead from the third play on; the delays on 6.3, and the learner ahead of always 30% from \$300 on; the table of 6.6; "about four times as long" for half the edge (4.0 to 4.5 times for edges up to 80%); Kelly's 20% is the fastest whole-percent steady stake for every goal that I tried from \$10 to \$1,000,000. Two are true with small print: the tallest triangle on 7.3 gets lower only on every second toss (\$187.50 with four and with five), and “a Kelly gambler who misses the goal still holds some money” (7.4) means \$117 for the middle one of them after 250 tosses.

---

## Step 5. The verdict

### Part 6

**The part in five sentences.** You want to turn \$1 into \$1,000,000 on the 60% coin, and the time works as on a road trip: the way, measured in logs, divided by the speed, which is your growth rate. Kelly needs 690 tosses on average, and every zero on the goal costs the same 114. If you stake more because you are in a hurry you get there later on average, 945 tosses at 30%, because every bet that is not Kelly's puts a shortfall on your bill. On average nobody can be more than about nine tosses faster than Kelly, and if your shortfalls add up to a finite number you come a fixed number of tosses late. Close to the goal you save about four tosses if you bet just enough to land on it, and Breiman's guess that nothing else can be gained is wrong by a hair, because you should also ask where a loss leaves you.

**What most needs work, worst first.**

1. **6.6, the open box “The random variables of this part, and how each one is distributed”.** Shut it, like the boxes around it. And let the axis of the lab end at the goal.
2. **The bold sentences that lost their limits** (findings 1, 2, 5, 6 and 8). Put back "on average" in the list on 6.3, "in a long race" on 6.6, "on our coin" on 6.5.
3. **6.1, the paragraph on the overshoot.** Cut “and the last toss is no exception”, and use the replacement in finding 3.
4. **6.2, the lab.** Open it at $n = 10{,}000$, make the stake the first step, and move the referee into the closed box that explains the referee.
5. **6.5, the order.** Move “To look at the goal saves four tosses in 690” up, behind the introduction. Put the paragraph with 64%, 77% and 79% and the bracket about the largest delay into a closed box.

**Page by page.**

| Page | The one idea that stays for a week | Clarity | Ease | Wish to go on |
|:-:|:--|:-:|:-:|:-:|
| 6.1 | Time is distance divided by speed, and every zero costs the same. | 8 | 8 | 8 |
| 6.2 | A larger stake gets you there later; a race has a bill with three items. | 8 | 7 | 7 |
| 6.3 | On average there are at most about nine tosses to win against Kelly; a finite sum of shortfalls is a fixed delay. | 8 | 7 | 7 |
| 6.4 | Bet \$5 from \$14: ask also where a loss leaves you. | 8 | 7 | 8 |
| 6.5 | The guess is wrong by 0.13 of a toss, and looking at the goal saves four tosses. | 7 | 6 | 6 |
| 6.6 | A plan for a race in five points. | 7 | 5 | 7 |

**Where this reader most likely stops.** On 6.5, at the section “The fastest strategy keeps away from bad places”. The page has just said that you would never notice the difference, and then asks for the closest reading of the whole part. The open table on 6.6 is the place where they skip, not stop.

**The two best moments.** The crowd on 6.2: “These 760 have had a little less luck than the others. But their coins don't know that.” And the bet of \$5 on 6.4, which beats every threshold rule in one line of arithmetic: “That is a third of a play less.”

### Part 7

**The part in five sentences.** Now there is a deadline: you hold \$500, you need \$1,000 and you have three tosses, so growth no longer matters, only the chance to be there in time. Every sequence of tosses is a lottery ticket that costs an eighth of the goal, so you buy the four likeliest and win with 64.8%, and nobody does better, because on a fair coin the mean of your money would stay \$500. You do it by always betting just enough to land on the nearest stepping stone, and the bets are the same for every coin that favours heads, because the coin changes neither the prices nor the order of the tickets. Kelly buys a piece of every ticket and has no full one near the deadline, but with 10 divided by the square of the stake tosses left, 250 on our coin, Kelly who stops at the goal gets there in 98 of 100 games from half of the goal. In a very long game Kelly nearly keeps up from every start, and that is Breiman's last theorem.

**What most needs work, worst first.**

1. **7.5, the paragraph with “Kelly would need 41 times as much money”.** Replace it by the two steps of the closed box “Why the two allowances are so close together from the hard start” (first the money, then the tails), and delete that box. Drop “it is always close to it”.
2. **7.2, the rule.** Add the one sentence for less than one ticket (finding 4), and take the bet of \$200 out of the figure.
3. **7.6, the open box “The random variables of this part, and how each one is distributed”.** Shut it.
4. **7.4, the order.** Give the rule of thumb right after the introduction and the reasons after it. Move “Why does it grow faster?” into the closed box, or split the page after “If you bet like Kelly before a deadline, stop at the goal.”
5. **7.2, “Your \$500 lie in the middle between these two stones”.** Swap the abstract sentences for the two numbers: \$375 is half of \$750, and \$125 is half of \$250.

**Page by page.**

| Page | The one idea that stays for a week | Clarity | Ease | Wish to go on |
|:-:|:--|:-:|:-:|:-:|
| 7.1 | Your money is a number of lottery tickets; buy the likeliest. | 9 | 9 | 9 |
| 7.2 | Bet to the nearest stepping stone; and why one dollar can be enough. | 8 | 7 | 8 |
| 7.3 | The best bet is the same for every coin, because price and order are. | 9 | 8 | 8 |
| 7.4 | Ten divided by the square of the stake, and stop at the goal. | 7 | 6 | 6 |
| 7.5 | In a very long game Kelly nearly keeps up, even from the worst start. | 6 | 5 | 5 |
| 7.6 | Near: count tickets. Far: Kelly, and stop at the goal. | 7 | 6 | 7 |

**Where this reader most likely stops.** On 7.5, at “To be allowed 4,000 tails as well, Kelly would need 41 times as much money.” The number comes from nowhere, the starts are worth far less than a cent, and 7.4 has already given the rule that the reader can use.

**The two best moments.** The proof on 7.1 that borrows a fair coin and gives it back: “The fair coin was only there to help us count.” And the line on 7.2 that explains the whole part: “The tickets that you buy are rare on a fair coin, and that makes them cheap. They are common on your coin, and that makes them win.”
