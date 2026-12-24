# Parts 4 and 5: the reader's test, and the sceptic's check

Pages 4.1 to 4.5 and 5.1 to 5.7, read in order with the boxes shut, pictures included.
Text between curly quotation marks is copied from the page files, so a text search finds it.
Programs for the checks: `scratch/p45/` in this folder.

---

## Step 1. The audit

Severity: 1 a small bump, 2 the reader slows down and rereads, 3 the reader stops understanding or stops reading.
Paragraphs that are not listed were fine.

### 4.1 Quit While You Are Ahead?

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “This page is about quitting.” | WORD | “the half of Breiman's theorem that Part 3 left open”: nobody has told this reader what the theorem says. It is explained on 4.4. Cut the sentence here. | 1 |
| “@fig-blocks draws the 92 and the 8.” | CROWDED | The 0.8 comes from nowhere, and then the last sentence says “In the long run every quitter wins, and the mean has *escaped*”. The bold rule above says that no strategy changes the mean. So does the endless game bring \$1 or \$0? The page does not say. | 2 |
| “On a coin with no edge Kelly stakes nothing, and your ratio is your own money.” | STEP | The fold is given as $x[1 + (p - q)f]$ without the line before it, $x[p(1 + f) + q(1 - f)]$. | 1 |

### 4.2 Freeze a Lead

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “1. **Read the tiles.** The lab opens at a stake of 50% on the 60% coin, with a lead of 2, at 100 tosses.” | WORD | The text has said *ceiling* so far. The lab says *bound*. | 1 |
| “On the 60% coin the exact chances are 0.46 for a half” | WORD | “the tail that takes Kelly past the line”: no line has been mentioned. | 1 |
| “The further behind you are, the less a clever plan can do for you.” | STEP | The rule is about catching Kelly. The next sentence, “Remember that when you feel like chasing your losses.”, is about one's own money. The reader kept from Part 1 that money grows without limit at the best stake, and now has to ask: do I get my losses back, or not? | 2 |

### 4.3 A Trader Who Buys Low and Sells High

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “2. **Meet a swinger.**” | WORD | In everyday English a swinger is somebody who swaps partners. A student grins, and the thread is gone. *Meet a rival who swings a lot* does it. | 1 |
| “**Measured against Kelly, buying low and selling high wins every time but the last, and the last time it loses everything.**” | STEP | The reader pictures a trader with many wins and one loss. But the first bar of the lab stands at about 46%: more than half of these rivals never climb at all, so most traders never win. The page does not say it. | 2 |

### 4.4 So the Ratio Settles

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “**Or it stays below some number, and keeps swinging.**” | STEP | That there must be two fixed levels is claimed, and then shown for one example. | 1 |
| “> Let $\Lambda$ be any strategy leading to the fortune $S_n$ after $n$ plays.” | SYMBOL | Five new signs at once, for something that the bold sentence above has just said in plain words. The explanation goes through all of them and forgets $S^*_n$. | 2 |
| “A ratio that settles at 0 gets below every level in the end, and stays there.” (all of “How soon the game is lost”) | WHY, STEP | The theorem is done, and the reader does not see what this section is for. And “Put together, the chance that this gambler *ever* holds a thousandth of Kelly's money again is at most 0.006.” cannot be followed: how 0.0033 and *rarely come back* make 0.006 is only in the closed box. | 2 |

### 4.5 Press Play: Leads, Freezes and Climbs

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “The formulas are for a coin that lands heads with a chance $p$ above $1/2$ and tails with chance $q = 1 - p$” and the paragraph after it | LONG | Two paragraphs of instructions for reading one table. | 2 |
| “: The random variables of Part 4. {#tbl-rv}” | LOST | Five columns of formulas with exponents such as $H_{n+1}$ and a maximum over $k \le n$. Seven of its cells say “no short formula”. It helps this reader neither to bet nor to understand the four pages. The top of the page offered the exit (“If you would rather go on”), and here they take it. | 3 |
| “4. **Click the row $M$.**” | STEP | Why chances that are added up bound a mean is only in a closed box. | 1 |
| The small print under the lab (in the picture, it begins *Play moves what you choose under “Play moves”*) | LONG | About fourteen lines, most of them about things that are not on the screen yet. The same in 5.7. | 1 |

### 5.1 What a Small Mistake Costs

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “**A small cost on every toss soon beats a large cost on a few.**” | WORD | *Beats* can mean *is larger than* or *does better than*. A reader who skims the bold lines gets the rule the wrong way round. | 2 |
| “The lab lets the two of you play up to a million tosses.” | PICTURE | The text has just said “But it comes, and Kelly's lead has no limit.” In the picture the sitter-out's line wobbles between 0.9 and 1.6 for a million tosses, and their chance of being ahead is 0.37 after 1,000 tosses and 0.40 after a million. It looks as if they did not fall behind at all. No lab step says a word about it, only the grey print in a tile: *about like n to the power 0.029*. | 2 |

### 5.2 The Splitter: One of Two Coins

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “You could guess. But if you guess wrong, you stake on the wrong side, and every toss puts you about four tosses further behind Kelly” | STEP | The reader knows that a toss that they sit out costs one toss. Where does *four* come from? Only the third answer, in a closed box, works it out. | 2 |
| The footnote “In the letters of [the general case](../favorable-games-wealthy-friend/#general-case) on Part 1.1” | LOST | $f_{k,1}$, $f_{k,2}$ and *the second class* are not for this reader. | 1 |
| “So when you are not sure about a coin, put it on the list. It costs you hardly anything.” | STEP | A few lines above, a list of ten lets Kelly get ten times as rich. That does not sound like hardly anything. | 1 |

### 5.3 Learning the Coin from Nothing

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “The first hundred tosses are expensive.” | WHY | 95 tosses behind after 100 tosses is about as bad as not playing. Then why does the learner bet from the second toss on, while they know nothing? And Part 1 said to stake half *if you are not sure of the chances*. The page does not take up either question. | 2 |
| “Compare that with the gambler of [Part 5.1](../favorable-games-magnitude/#costs-add-up) who knows the coin” | CROWDED | Tosses behind, then the toss where the two are level, then three fortunes in millions. The first two fortunes give a gap of 25.8 and not 20.9, so a footnote and a closed box have to repair it. | 2 |
| “What does it do to the gap?” | STEP | The $\sqrt n$ is explained, but the 0.65 and the 0.32 come from nowhere, and nothing says that a box has them. Exercise 2 needs the second one. | 2 |
| “A better rule than Laplace's would not help you much.” | CROWDED | “at least about $\frac12 \log n$ on average”: until here the reader knows only *0.35 for every doubling*. The $\frac12 \log n$ stood in a footnote. | 2 |
| “3. **Set $p$ to 0.55, at 1,000 tosses.**” | STEP | The gap is the same as on the 60% coin, and yet the coin is said to take longer *to learn*. It is Kelly who is slower. | 1 |
| “4. After 10 tosses of the 60% coin, the gap to the learner is $11 \times \operatorname{binom}(10, h, 0.6)$ when $h$ tosses were heads.” | SYMBOL | $\operatorname{binom}$ is explained only in closed boxes. | 2 |

### 5.4 A List Without End

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “That is no accident. For a long time the two do practically the same.” | WHY | After *no accident* the reader expects the reason, and gets more numbers. The reason is in the next section. | 1 |
| “If you want a splitter who keeps up with the learner for longer, you have to make the list longer.” | STEP | The splitter's gap is 101 and the learner's 205. So it is the learner who cannot keep up. Why would anybody want a longer list, with a larger gap? | 2 |
| “So you can think of the learner as a splitter who has *every* number between 0 and 1 on the list.” | LOST | “Give the same share of your money to a Kelly gambler for every chance between 0 and 1.” There are endlessly many, so what is a share? Then comes $2^n\, h!\,t!/(n + 1)!$, from a closed box on another page. | 3 |
| The first row of the table, “6 candidates: 0%, 20%, …, 100%” | PICTURE | The text speaks of 5 and of 101 candidates. This list appears nowhere but in the table. | 1 |

### 5.5 Add Up the Shortfalls

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “The theorem says more than we have worked out.” and the paragraph after it | CROWDED | On average against in every single game, shortfalls that are random themselves, and “(For them, the mean of the log of the gap is the mean of that sum.)”: three new thoughts in two short paragraphs. | 2 |
| “3. **Set the power to 0.55, at 10,000 tosses.**” | STEP | Why each block adds about 7% less, and why such blocks have a limit, is not shown. | 1 |

### 5.6 Why Good Luck Cannot Save You

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “Write that as a line for one toss.” | WORD | *Line* means an equation here. Then “watch this line”, “the three numbers of the line”, and a figure with three drawn lines. *Equation* is a word that this reader knows. | 1 |
| “That was a gambler who always stakes 30%.” | STEP | The case that Part 5 is about (stakes that get better) is only claimed: “But the two shrink together.” | 1 |
| “3. *But these games pull weakly.*” | CROWDED | The log is less than the number, the mean of the ratio is at most 1, so all these games together pull by less than 1. Three steps in one item, with *pull* as a new word for a share of a mean. | 2 |

### 5.7 Press Play: The Gap and the Guess

| Where | Label | What is missing, or too much | How bad |
|---|---|---|:-:|
| “5. **If you know nothing at all, count the heads.**” | WHY | Here the reader stakes all that the guess says. Part 1 told them to stake half if they are not sure of the chances. Which one is it? | 2 |
| “In the table, $H_k$ is 1 if toss $k$ is a head and 0 if it is a tail” | CROWDED | About ten letters in one paragraph, and the reader has not seen yet what they are for. | 2 |
| “: The random variables of Part 5. {#tbl-rv}” | LOST | Eight rows and five columns of formulas, most of them fractions or logs of fractions, and six cells that say “no short formula”. The reader scrolls past it. | 3 |
| The lab as it opens (picture) | PICTURE | Before the first toss everybody's guess is 0.5, the formulas say variance 0, and the hundred gamblers show a variance of 1.1 × 10⁻³¹. | 1 |

---

## Step 2. The exercises

I did all of them from the open text, and then compared with the boxes. **No answer is wrong**, and none answers another question
(recomputed in `exercises.py`). This reader could not do these:

- **5.3, question 4.** The question uses $\operatorname{binom}(10, h, 0.6)$, which the open page never explains. With *the chance of $h$ heads in 10 tosses* in its place the reader can do it.
- **5.5, question 4, second half.** The first half works (the gap does not settle, about 600 tosses). For *how many do they cost a learner who goes on counting* the reader needs the 0.35 for every doubling. That stands on 5.3, and page 5.5 repeats only the $1/(2n)$. With the 0.35 in the box “What you need from Parts 4 and 5.1 to 5.3” the question can be done.
- **5.4, question 4, last part.** The reader answers $e^{6.4} \approx 600$, and not 3,009. The factor 5 is easy to miss, because the open text never shows how the 2.8 billion of the first example is made (5 times $e^{20.1}$).

One answer is one-sided. **5.2, question 3**: “The half that the splitter "wastes" costs a factor of 2 at most. A wrong pick costs without limit.” True, but the classmate
picks right with a chance of 73%, and then the gap stays for ever where it is after the ten tosses. In 57 games out of 100 that is below 2, so there the classmate does better than the splitter.
A sharp student finds this. One sentence would be fair: *In 57 games out of 100 the classmate even ends up richer than the splitter. The other 43 pay for it, and in 27 of them the gap grows without limit.*

---

## Step 3. The new problems

| | My answer | The sentence that told me | Solved? |
|:-:|---|---|:-:|
| 1 | On average they win \$0. How often do they win? Only a guess: *more often than they lose, and the losses are larger*. | “**On a fair coin, no strategy changes the mean of your winnings. And a rule for when to quit is a strategy too.**” | **half** |
| 2 | At most 1 in 4. Keep the lead by staking what Kelly stakes from then on. | “**No strategy has more than a chance of $1/r$ of *ever* holding $r$ times as much as Kelly, not even for a moment.**” and “From some toss on, stake what Kelly stakes.” | yes |
| 3 | $(0.25/1)^3 = 1/64$, about 1.6%. | “So the chance of $m$ climbs or more is at most” $(a/b)^m$ (4.4) | yes |
| 4 | At most 1 in 5. | “**At the best stake, the chance that your money is ever down to a share $x$ of the start is at most $x$.**” | yes |
| 5 | $0.04^2/(8 \times 0.55 \times 0.45) = 0.0008$ in the log of the gap, so about 0.08%. At 12% a quarter of that, 0.0002. | “The top is the square of the distance from Kelly's stake. The bottom belongs to the coin.” and “half the error costs only about a quarter” | yes |
| 6 | Kelly never gets more than 5 times as rich (about 80 tosses on the 60% coin). | “**If the true coin is on your list, and you split your money evenly, then the gap never passes the length of the list.**” | yes |
| 7 | The guess is $8/12 = 2/3$, so 33% on heads. | “A safer rule is to pretend that you saw one head and one tail before the game began.” and “So this is what you stake.” | yes |
| 8 | It grows without limit: every mistake costs 0.0054, and they never stop. | “The sitter-out pays the same price again and again, so the sum has to pass every number.” and “**Misses that never end cost you without limit, however rare they are.**” | yes |

**Problem 1, second half.** No sentence tells how often this friend wins, and one sentence points the wrong way: “**Good timing can make you win nearly every time.
You pay for it with a loss that is rare and large.**” The exact chance of getting 3 dollars ahead within 50 tosses is only 0.67, and those who do not get there lose \$6.14 on average.
What is missing is one sentence: *the more you want to win, the less often you win*. It fits after the table on page 4.1. (In 100 tosses \$1 is won 92 times in 100.)

---

## Step 4. The sceptic

Most of the strong sentences hold. I tested the rules in bold about folding, freezing, Ville's inequality, falls at the best stake, catching up, climbs, the splitter's gap,
Breiman's two theorems and the helper with other coins, stakes and lengths, and found nothing against them. These sentences do not hold as they stand.

### Important

**1. The learner's advice leaves out what it costs on a coin that is fair, or nearly so, and it contradicts Part 1.**
Page 5.7: “5. **If you know nothing at all, count the heads.** Pretend that you saw one head and one tail before the game. Take the share of heads as your guess, and stake as if the guess were right.”
Also 5.3: “It costs less than you may fear.”

- What a dollar has become for the learner in the middle:

  | Coin | after 100 tosses | after 1,000 tosses | above the starting dollar for good after about |
  |:-:|:-:|:-:|:-:|
  | fair | \$0.15 | \$0.05 | never |
  | 52% | \$0.17 | \$0.09 | 5,000 tosses |
  | 55% | \$0.20 | \$5.90 | 600 tosses |
  | 60% | \$0.91 | \$21.6 million | 114 tosses |

  On a fair coin only 1 learner in 100 is above the start after 1,000 tosses. Neither page says a word about a fair coin, not even in a closed box.
- The reader has kept two rules from Part 1: *no edge, no bet*, and *stake half of it if you are not sure of the chances*. The learner does the opposite, from the second toss on. And in a short game the rule of Part 1 is the better one. If the learner stakes only half of what the guess says, they are typically 56 tosses behind after 100 tosses of the 60% coin, and not 95. The whole guess wins only from about toss 330 on (55% coin: from about toss 1,900 on; 52% coin: from about toss 16,000 on).
- Replacement for point 5: *If you know nothing at all, count the heads. Pretend that you saw one head and one tail before the game, and take the share of heads as your guess. While the guess rests on a few tosses, watch, or stake half of what it says. In a long game stake as if the guess were right, and never stop counting. And if the coin may well be fair, do not play: on a fair coin, whoever stakes the whole guess from the start typically has 5 cents of the dollar left after 1,000 tosses.*

**2. A better rule than Laplace's does help, a lot.**
Page 5.3: “A better rule than Laplace's would not help you much. On practically every coin, every rule pays at least about $\frac12 \log n$ on average”.

- Only watch and count for the first 20 tosses, and bet by Laplace's rule from then on. On the 60% coin you are then typically 46 tosses behind after 100 tosses (the learner: 95), 102 after 1,000 (the learner: 151) and 159 after 10,000 (the learner: 207). On the 55% coin it is 389 against 597 after 1,000. On a lopsided coin it costs a little: 2 or 3 tosses on the 70% coin, and about 15 on a 90% coin. (All exact, `final_checks.py`.)
- The second sentence disagrees with the page's own closed box, which says of the learner: “It is what the shortfalls add up to on average: 1.61 after 100 tosses and 2.75 after 1,000. It is about $\frac12 \log n - 0.71$ on our coin.” The lab of 5.4 shows the same 2.75, and $\frac12 \log 1{,}000$ is 3.45. So the learner pays less than what *every rule pays at least*. The theorem is about very long games, where a constant such as the 0.71 no longer counts.
- Replacement: *In a long game no rule gets away with much less than 0.35 for every doubling, on practically every coin. But you can save part of the start. If you only watch and count for the first 20 tosses, you are typically 102 tosses behind after 1,000 tosses of the 60% coin, and not 151.*

**3. Costs that *never end* are taken for costs that *pass every limit*, and page 5.5 is about the difference.**

- Page 5.7: “It can hide the costs for thousands of tosses, but it can't make up for costs that never end.” Page 5.1: “6. Can good luck make up for costs that never end?” Page 5.3: “But there is a catch: for the learner, too, the costs never end.” and the heading “Why the costs never end”. Page 5.6, the heading “The interest never stops, so good luck cannot save you”.
- The counterexample is the fast gambler of 5.5. “Neither of them ever stakes exactly 20%, so every toss costs both of them something.” So the costs of the fast gambler never end either. But they add up to 0.161 only, and “So 45 out of a hundred fast gamblers end up ahead of Kelly for good.” Their interest never stops either.
- Page 5.5 has it right: “Still, an endless list of costs can add up to a limit that it never passes.” A student who has learnt *never end = without limit* on 5.3 has to unlearn it there.
- Replacements: 5.7 *… but it can't make up for costs that add up without limit.* 5.1 *Can good luck make up for costs that pass every limit?* 5.3 *for the learner, too, the costs pass every limit*, and the heading *Why the costs pass every limit*. 5.6 *The interest passes every number, so good luck cannot save you*.

**4. The rule of page 4.1 is false for the quitter who is patient.**
“**On a fair coin, no strategy changes the mean of your winnings. And a rule for when to quit is a strategy too.**” and the subtitle, “And on average you win nothing, because no way of timing your bets can move the mean.”

- Take the rule *bet a dollar a toss, and quit when you are a dollar ahead, however long it takes*. That is what the subtitle and the first paragraph describe. With probability 1 it ends \$1 ahead, so the mean of the winnings is \$1, and not \$0. The page says so itself: “In the long run every quitter wins, and the mean has *escaped*”.
- The rule for the ratio on the same page has the words that are missing here: “after any number of tosses”.
- The second sentence of the summary, “A gambler who quits as soon as they are \$1 ahead wins nearly every time in a long game”, needs *on a fair coin* once more. On the 45% coin of the lab the chance stays at 82%, however long the game is.
- Replacement: *On a fair coin, no strategy changes the mean of your winnings, after any number of tosses. And a rule for when to quit is a strategy too.* (The same words in the subtitle.) And in place of the sentence about the long run: *And if you set no limit at all? Then every quitter gets the dollar sooner or later, with probability 1. So in the endless game the mean is \$1, although it is \$0 after every toss. The mean has escaped, into the debts of fewer and fewer hands.*

**5. The trader does not “win every time but the last”: in most games the first purchase is the last.**
Page 4.3: “**Measured against Kelly, buying low and selling high wins every time but the last, and the last time it loses everything.**” Page 4.5: “5. **You can buy low and sell high, and win every time but the last.**”

- By the page's own bound the chance of even one climb from 0.5 to 1 is at most 1 in 2. A rival with a steady stake other than Kelly's always falls to 0.5 in the end. So in at least half of the games the trader buys once, never sells, and never wins. Exactly: 54% of the games against a rival who stakes 30%, 62% against 50%, 76% against 80%. The sentence is true word for word, and it leaves the student with the opposite picture.
- The two pages disagree about the loss. 4.3 says “the last time it loses everything”, and 4.5 says “and then one last purchase takes all the gains away”. The first is right: the trader's ratio goes to 0, and not back to 1.
- The rule on 4.3 also needs the steady stake that 4.5 has. A rival who freezes at 0.391, after two tails at 50%, costs the trader nothing: the trader buys, stakes what Kelly stakes, and stays at 1.
- Replacement: *Copy a rival with a steady stake that is not Kelly's, and every climb is a win, but the last purchase loses everything. And with the levels 0.5 and 1, in at least half of the games the first purchase is already the last.* On 4.5: *… and then one last purchase takes everything.*

**6. The promise in tosses holds for the 60% coin only, and it stands in the advice for people who do not know the coin.**
Page 5.7: “With two coins on your list you are never more than about 34 tosses behind, and with a hundred coins never more than about 229.”

- On a 55% coin it is 138 and 919 tosses, on a 52% coin 866 and 5,755. What holds on every coin is the gap: never more than 2, and never more than 100.
- The subtitle of 5.3 does not name the coin either: “After 1,000 tosses you are typically about 150 tosses behind Kelly, and whenever the game doubles you fall another 17 behind.” The page's own lab says 597 tosses on the 55% coin, and there every doubling costs 69.
- Replacement for 5.7: *With two coins on your list Kelly never gets to be twice as rich as you, and with a hundred coins never more than a hundred times. (On the 60% coin that is at most about 34 tosses, and about 229.)* For the subtitle of 5.3: *On the 60% coin you are typically about 150 tosses behind Kelly after 1,000 tosses, and …*

### Minor

**7.** Page 5.4: “**A list with an end gives the gap a limit. The learner's list has no end, and the gap has no limit.**” (also the heading, and the title of the cover).
Only if the true coin is on the list. The table on the same page has a list with an end and a gap of 2,095 (101 candidates, 60.5% coin). The next section says so, and 5.7 has the condition: “A list with an end gives the gap a limit, if the true coin is on it.” Use that sentence here.

**8.** Page 5.4: “A short list is the best that you can have, if it holds the true coin, and the worst, if it misses it. The long list is never the best, but it is hardly ever a disaster.”

- A short list that misses by a little is still the best. The 6 candidates 0%, 20%, …, 100% miss a 59% coin, and their typical gap is 7.4 after 1,000 tosses and 48 after 10,000. The long list has 21 and 66, although it holds the coin, and the learner has 21 and 65.
- The long list can be the best. On a 47% coin, after 100,000 tosses, it has 101, the learner 202, and the two short lists more than $10^{78}$.
- Replacement: *A short list does best if the true coin is on it, or very close to something on it, and terribly if nothing on it is near. The long list is seldom the best in a short game, but it is hardly ever a disaster.*

**9.** Page 5.4, summary: “the learner is a splitter whose list is every number between 0 and 1, so the learner's gap has no limit”.
That the list has no end is not the reason. Give half of your money to the 11 candidates 0%, 10%, …, 100%, a quarter to the 101 candidates in steps of 1%, an eighth to the steps of 0.1%, and so on. This list has no end either, and on the 60% coin the gap never passes 21 (typically 20.5 after 100,000 tosses, where the learner has 205). The reason is the even split.
Replacement: *the learner splits the money evenly between all the numbers from 0 to 1, so the true coin has no share of its own, and the gap has no limit*.

**10.** Page 5.4: “Even when the coin lies halfway between two candidates, you notice it only after tens of thousands of tosses.”
Not on a coin that nearly always lands on the same side. With 99.5% heads the list of 101 has a typical gap of 474 after only 1,000 tosses, and 10,500 after 3,000 (the learner: 140 and 249). With 97.5% heads it is 1,890 against 203 after 10,000.
Add: *(On a coin that nearly always lands on the same side you notice it much sooner.)*

**11.** Page 5.4: “If you want a splitter who keeps up with the learner for longer, you have to make the list longer.”
It is the other way round: after 100,000 tosses the splitter is at 101 and the learner at 205. Replacement: *If you want a splitter who plays like the learner for longer, make the list longer.*

**12.** Page 5.1: “**A small cost on every toss soon beats a large cost on a few.**”
Not *soon*, if the cost is small. At a stake of 21%, which is step 2 of the lab on this page, you are 2.6 tosses behind after 1,000 tosses, and the sitter-out 10. You pass them only at about toss 5,000. And *beats* can be read as *is better than*.
Replacement: *However small it is, a cost on every toss ends up larger than a large cost on a few.*

**13.** Page 5.1: “**On one toss, half the error costs only about a quarter, and a stake that is nearly right costs next to nothing.**”
Not close to a stake of everything. On a coin with 99% heads Kelly stakes 98%. Stake 100%, and you are two points off, but the first tail takes all that you have. On a coin with 95% heads (Kelly: 90%) a stake of 99% costs 0.071. That is five times as much as a stake of 81%, which is just as far off, and more than three times what the rule with the square says.
Add after the next sentence: *(Only close to a stake of everything is it different: there a little too much is far worse than a little too little.)* The same holds for point 1 of 5.7.

**14.** Page 5.3: “The closer a coin is to fair, the more tosses it takes to learn it.”
It takes about as many. After 1,000 tosses the guess is usually off by 1.57 points on a 55% coin, by 1.55 on the 60% coin and by 1.37 on a 75% coin, and the sentence disagrees with step 1 of “Why the costs never end”. What changes is Kelly.
Replacement: *The closer a coin is to fair, the slower Kelly's money grows, and the more tosses the same gap is worth.*

**15.** Page 4.2: “Remember that when you feel like chasing your losses.”
The rule is about catching Kelly, and not about getting your own money back. On the 60% coin, down to a tenth of your start, stake 20%: you are back at your start within 200 tosses in 85 games out of 100, and sooner or later with probability 1. (On a fair coin the sentence is right, because there Kelly's money stands still.) Cut the sentence, or write: *Remember that when you feel like chasing Kelly.*

**16.** Page 5.2: “So when you are not sure about a coin, put it on the list. It costs you hardly anything.”
True on a long list, and not on a short one. The second coin costs up to half of your money, which is 34 tosses on the 60% coin and 866 on a 52% coin. The eleventh costs about 5 tosses on the 60% coin, and the hundred-and-first half a toss.
Replacement: *The longer the list already is, the less one more coin costs you. On the 60% coin the eleventh costs at most about 5 tosses, and the hundred-and-first half a toss.*

**17.** Page 5.3: “All you can do is watch the tosses, and count the heads. That is how it is with most real bets.”
With most real bets (a match, a share, an election) the same coin is not tossed again and again, so there is nothing to count. Replacement for the second sentence: *With most real bets, too, nobody tells you the chances.*

**18.** Page 5.7, points 1 and 2: “1. **Do not worry about a stake that is nearly right.**” and “2. **Worry about a mistake that you make every time.**”
They give opposite advice about the same gambler, because the example of point 1 is somebody who stakes 19% *on every toss*. And on 5.1, question 4, a classmate says what point 1 says (35% where Kelly stakes 40%), and the answer is that “The second half is wrong, because the cost comes back on every toss.”: after 10,000 tosses Kelly has more than a million times as much.
Keep point 1 to one toss: *Do not worry about one toss with a stake that is nearly right. Stake 19% where Kelly stakes 20%, and that toss puts you only about a 400th of a toss behind.* And move the 2.6 to point 2: *Its cost comes back on every toss. At 19% that is only 2.6 tosses after 1,000 tosses, but at 30% it is 268.*

**19.** Page 5.5: “**The sum tells you who falls behind in the end. But it takes a very long game until you can see it.**”
Only if the stakes are close to Kelly's. At a steady stake of 50% only about 1 gambler in 80 is still ahead of Kelly after 200 tosses, and at 30% it is 1 in 20 after 1,000, as 5.6 says.
Replacement for the second sentence: *But when your stakes are close to Kelly's, it takes a very long game until you can see it.*

**20.** Page 5.7: the cover says *13 of the hundred are still ahead of Kelly after 500 tosses*, and the lab step on the same page says “10 gamblers are still ahead” after 500 tosses, with the same stake on the same coin. (The chance is 12.7%, so both can happen.) Draw the cover with the hundred gamblers of the lab, or leave the count out.

**21.** Page 5.7, the lab as it opens: before the first toss the row $G_n$ gives the hundred gamblers a variance of 1.1 × 10⁻³¹. All the guesses are 1/2, so it is 0, as the column of the formulas says. A rounding error that is the first thing to be seen.

---

## Step 5. The verdict

### Part 4

**The part in five sentences, without looking.** On a fair coin you can quit as soon as you are a dollar ahead, and you win nearly every time, but the few who never get ahead lose as much as all the others have won. Against Kelly you can keep a lead: from then on you stake what Kelly stakes, and that freezes it. Because everybody could freeze a lead, the best moment of the game has the same ceiling as the end, so the chance of ever having ten times Kelly's money is at most one in ten. If somebody's ratio went up and down for ever, a trader could copy them on every way up, and that would break this ceiling, so the swings must stop. So every ratio to Kelly settles at some number, at 1 for Kelly and at 0 for everybody else with a steady stake, and on average that number is at most 1.

**Where it most needs work, worst first.**

1. *4.5, the table of five random variables.* Move it, with its two paragraphs of instructions, into a closed box behind the lab. The lab then follows “Part 4 in four lines” directly, and it is the better way to meet these five.
2. *4.1, “In the long run every quitter wins, and the mean has *escaped*”.* Give this its own short paragraph (text in step 4, finding 4), and put *after any number of tosses* into the bold rule and the subtitle.
3. *4.3, the bold rule about the trader, and point 5 on 4.5.* Say that in at least half of the games the first purchase is already the last (finding 5).
4. *4.4, “How soon the game is lost”.* Move the section and its lab into the closed box that has the bound. Keep two sentences: at a stake of 50% the game is as good as lost after 500 tosses, and at 10% it takes about ten times as many. The page then ends on its best picture.
5. *4.4, the quotation from Breiman.* Move it into the box about martingales, and say there what $S^*_n$ is.

**The pages.**

| Page | What stays after a week | Clarity | Ease | Wish to go on |
|:-:|---|:-:|:-:|:-:|
| 4.1 | Quitting while you are ahead makes you win more often, and the few who lose pay for all of it. | 8 | 8 | 8 |
| 4.2 | Stake what Kelly stakes, and your lead is frozen. | 9 | 8 | 9 |
| 4.3 | Start to copy a rival, and you have bought. Stop, and you have sold. | 9 | 8 | 8 |
| 4.4 | Every ratio to Kelly settles, and every steady stake but Kelly's settles at 0. | 7 | 6 | 7 |
| 4.5 | Time your bets by the coin, and not by your luck. | 6 (the five points alone: 9) | 5 | 7 |

**Where this reader stops.** At the table on 4.5. The top of the page offered the exit, and the first cell of the table is a fraction with $H_{n+1}$ as its exponent. They have read the five points and the four lines, and they feel that they are done.

**The two best moments.** (1) 4.2, the two bullets that look at the old strategy *along the way* and at the frozen version *at the end*, and right after it the gambler who never bets: “When Kelly is down to 50 cents, this gambler holds twice as much as Kelly.” A rule from Part 1 is proved in three sentences. (2) 4.3, “So to start copying is to *buy*, and to stop copying is to *sell*.”, with the one climb in the table.

### Part 5

**The part in five sentences, without looking.** One toss with a slightly wrong stake costs next to nothing, but you pay on every toss, and after 1,000 tosses at 30% you are where Kelly was 268 tosses ago. If you know that the coin is one of a few, give the same share of your money to a Kelly gambler for each, and Kelly never gets further ahead than the length of the list. If you know nothing, count the heads and stake what the count says, and then every doubling of the game costs you the same again. What decides whether Kelly gets away for ever is the sum of all your costs: 1 + 1/2 + 1/3 + … passes every number, and 1 + 1/4 + 1/9 + … does not. Luck cannot change that, because a helper halfway between you and Kelly collects a little interest on every toss, heads or tails.

**Where it most needs work, worst first.**

1. *5.3 and 5.7, the learner who bets the whole guess from the second toss on.* Answer the reader's question where it comes up, after “The first hundred tosses are expensive.”: watch for the first 20 tosses, and you save about 50 tosses. Cut “A better rule than Laplace's would not help you much.” In point 5 of 5.7 add the fair coin, and say how this fits the *half of it* of Part 1 (findings 1 and 2).
2. *5.3, the end of “Why the costs never end”.* Stop after the bold rule “**Whenever the game gets twice as long, you pay the same amount once more.**”, the 17 tosses and the $0.65\sqrt n$. Move the 0.32 and the $\frac12 \log n$ into the box with the exact formula, and give exercise 2 a pointer to it. Move the three fortunes in millions there too, with the footnote that has to repair them.
3. *5.4, from “If you want a splitter who keeps up with the learner for longer” to “together they stake by Laplace's rule”.* Cut the factorials. They are in the box. Keep: *With 1,001 candidates the limit is 1,001, and so on: the longer the list, the smaller the share of the true coin. The learner is what you get when every number between 0 and 1 is on the list.* And put *if the true coin is on it* into the bold rule.
4. *5.7, the table of eight random variables.* Into a closed box behind the lab, with the paragraph of letters.
5. *5.1, 5.3, 5.6 and 5.7, “never end”.* Say *pass every limit* in the five places of finding 3. It costs nothing, and 5.5 no longer has to correct it.

**The pages.**

| Page | What stays after a week | Clarity | Ease | Wish to go on |
|:-:|---|:-:|:-:|:-:|
| 5.1 | A small mistake is cheap on one toss, and after 1,000 tosses at 30% you are 268 tosses behind. | 9 | 8 | 8 |
| 5.2 | Give half of your money to a gambler for each coin, and you never have to guess. | 9 | 9 | 9 |
| 5.3 | Add one head and one tail, and stake what the count says. Every doubling costs the same again. | 7 | 5 | 6 |
| 5.4 | The learner is a splitter with every coin on the list, and a hole in the list can cost you everything. | 6 | 5 | 7 |
| 5.5 | What your costs add up to decides, and 1 + 1/2 + 1/3 + … passes every number. | 8 | 7 | 8 |
| 5.6 | A helper halfway between you and Kelly earns interest on every toss, whatever the coin does. | 8 | 7 | 8 |
| 5.7 | Do not ask how small your mistakes are. Ask what they add up to. | 7 | 5 | 7 |

**Where this reader stops.** In the last third of 5.3, at “What does it do to the gap?”. They have just understood that every doubling costs the same, and that was the point. Then come 0.65√n, 0.32√(n/(pq)), 1/√n, 1/(2n), ½ log n and a theorem about *practically every coin*, and after the lab three closed boxes in a row. If they get through, the factorials on 5.4 are the next place.

**The two best moments.** (1) 5.2, the table with the two gamblers, and under it “That half belongs to you, and the tails gambler's money comes on top of it.” The whole proof is in one look at a column. (2) 5.6, the last two columns of the table with the helper: “The last number is the larger one, *whatever the coin does*.”, with the rectangle and the square.
