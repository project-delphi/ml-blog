# Report on Parts 2 and 3

**In short.** Both parts work for this reader. They can do 27 of the 28 exercises and six of the seven new problems from the
open text. What needs repair is this:

1. **Two open tables of formulas (2.4 and 3.5) are where this reader leaves.** The best teaser for Part 3 and Breiman's
   theorem itself stand below them.
2. **3.3 and 3.4 give a reason for themselves that is not right.** The one-in-ten ceiling cannot break in the long run,
   whatever the mean does.
3. **Five places mislead a student who takes them at their word** (S1 to S5 in step 4). One is an answer that marks a true
   sentence as wrong.

**What I could not check.** The picture of the 3D lab on 2.2 shows only "Loading the 3D scene…", and `page.md` has no
`[LAB …]` mark at that place. So I cannot say whether the scene shows what the text says.

**A slip of mine.** One search used the pattern `*/page.md` and so matched pages outside my brief. It printed single lines
of 5.2, 5.3, 6.2, 7.3 and 11.2. Nothing in this report rests on them.

Quotes are in code spans, copied exactly from `page.md` or `boxes.md`.

---

## Step 1. The audit

Paragraphs that are fine are not listed. The last column is how bad it is: 1 a small bump, 2 rereads, 3 stops.

### 2.1

| Where | Label | What is missing or too much | |
|---|---|---|:-:|
| `When a win does not pay even money, "stake your edge" is no longer the right rule.` | WORD | "Even money" stands in the subtitle, here, in the next paragraph, in the first question and in the callout. It is explained only later, in the paragraph on odds. | 2 |
| `At even money $o - 1$ is 1, and this is the formula of Part 1: $\mu(f; p, 2)$ is the $\mu(f; p)$ of Part 1.2.` | SYMBOL | Housekeeping about when the 2 is left out stands between the formula and the search for its top. A footnote would do. | 1 |
| `You need one win in every 2.73 bets, and that is a share of 36.6%.` | STEP | The page has said that at odds of 3 a chance above 1/3 is enough. Now "how often do you have to win" has the answer 36.6%, and no sentence says why the two differ. | 2 |
| `On the 40% coin you lose more often than you win, whatever you stake. How often do you have to win to come out ahead?` | CROWDED | The bold sentence just above has answered the question of the page. Here a second question starts, with logs, about ten new numbers and a lab. | 2 |
| `The lower picture draws the chance of ending ahead.` | PICTURE | It draws two lines. The dashed one ("at or above the mean") and its tile ("Chance of reaching the mean") are never mentioned. | 1 |
| Lab steps 3 and 4, `**The 60% coin: $p = 0.60$, odds 2.0, stake 20%.**` and the long shot | LONG | They read out ×7.49 and ×1.46, which stand in the table above. See the pattern below. | 2 |

### 2.2

| Where | Label | What is missing or too much | |
|---|---|---|:-:|
| `The pair is two tosses, so one toss costs about half of it, $f^2/2$.` | STEP | The 60% coin does not land in pairs. What do the twenty heads without a partner cost? | 1 |
| `The drag is only *close* to a square, so "twice the best stake" is a rule of thumb.` | CROWDED | One paragraph says when the rule is good, when it is poor, gives a bet from another page, and adds a stronger rule for even money. | 2 |
| `the true brink is within 2% of the double` | WORD | Stakes are percentages themselves, so "2%" can be read in two ways. | 1 |
| `So far every winner was paid in full. Real bookmakers keep a part, their **cut**, and we write it $\gamma$, the Greek g, "gamma".` | CROWDED | The fourth subject of the page, after the drag, the half stake and the binary search. It brings a new letter when the page's question is already answered. | 2 |
| `The gambler in the middle took about 34 tosses to double their money, and now they take about 61.` | STEP | The 34 was not mentioned before, and nothing says how to get it from 0.0201. | 1 |
| 3D lab, `Its floor is a map of bets: the chance of a win runs from left to right, and the odds run from front to back.` | PICTURE | All three steps are done by reading tiles, and the numbers of steps 1 and 3 stand in the text above. No step asks the reader to see what the page is about: the upper sheet stands about twice as high as the surface. | 2 |

### 2.3

| Where | Label | What is missing or too much | |
|---|---|---|:-:|
| `The same law holds when the bets change.` | WORD | Which law? Its name is only in a footnote. | 1 |
| `This makes life easy. You do not need to know which bets are coming` | STEP | "This" follows the warning that some gamblers are "not covered yet". It means the formula two paragraphs up. | 2 |
| `We will call a gambler who does this at every toss a **Kelly gambler**.` | WORD | The name that carries all of Part 3 comes without a word on who Kelly is. | 1 |
| Lab steps 1 to 3, `**Stake 5% on both coins.**` | LONG | The growth rates and ×7.49, ×1.28 and ×0.128 stand in the two tables above. Only the chances are new. Step 4 is the one that shows something. | 2 |

### 2.4

| Where | Label | What is missing or too much | |
|---|---|---|:-:|
| The open note, from `Two names save space.` to the end of the table | LOST | Five columns of formulas, with $H_k$ in exponents and variances such as $o^2f^2pq$, for a reader who needs a reminder of what a variance is. | 3 |
| `In your game $d_k$ is \$0 each time, $v_k$ is 0.9 and $w_k$ is −0.105.` | SYMBOL | The small letters are never introduced. The table, the lab and the closed table of letters have only capitals. | 2 |
| `The table under the picture has a row for each random variable that the lab plays, and four of them are the rows of @tbl-rv.` | LONG | Ten sentences about rows, tiles and buttons before the reader may press Play. The note inside the lab says much of it again. | 2 |
| `After 500 tosses its mean is 4.86, give or take 3.15.` | WORD | "Give or take" stands for one standard deviation, and the page does not say so. | 1 |

### 3.1

| Where | Label | What is missing or too much | |
|---|---|---|:-:|
| `And if the coin is against you, with $p$ below one half? Then Kelly stakes nothing, and Kelly's money never changes.` | STEP | Why does Kelly not bet on tails? 2.3 said `you may bet only on heads`. This page does not. | 1 |
| `The mean of the crowd's money is 273 times the mean of Kelly's money.` | STEP | The only one of the three verdicts without its sum, which is 1.10 to the power 100 over 1.04 to the power 100. Exercise 4 asks for this same sum. | 2 |
| Section `## A mean of 1 is not a draw` | CROWDED | Four things to keep apart: the ratio of the means, the mean of the ratio, the ratio of the gambler in the middle, and why the first two disagree. It comes at the end of the longest page of Part 3. | 2 |
| The lab, `**Read the three verdicts.**` | PICTURE | Two panels with seven lines, and no sentence says what the panels draw. Step 1 reads out the three numbers of the text. | 2 |
| `At a stake of 50% that is $-0.0340 - 0.0201 = -0.0541$ a toss, on average.` | STEP | The −0.0340 comes from nowhere. | 1 |

### 3.2

| Where | Label | What is missing or too much | |
|---|---|---|:-:|
| `Chances work in the same way.` | STEP | The step from people to chances is only stated. "Think of 1,000 games that are all equally likely" would carry it. | 1 |
| `After 29 tosses it is 2.3%, and that is the most it ever gets.` | STEP | The reader takes this as the chance of *ever* being ten times ahead. That chance is 9% (S2). | 2 |
| Lab steps 1 and 2, `**Slide $n$ to 1,000.**` | LONG | All the numbers were printed two paragraphs earlier. | 1 |

### 3.3

| Where | Label | What is missing or too much | |
|---|---|---|:-:|
| `Does the ceiling also hold in the long run, for the ratio that you end up with when the tosses go on for ever?` | WHY | 3.1 said `But nobody plays for ever`, and 3.2 said `It does not matter which coin you toss, how you bet, or how long you play.` So the question looks answered already, or of no interest. The next paragraph then answers another question, about the mean. | 2 |
| `After 100 tosses 6.2% of them hold as much as Kelly or more, and those few hold 96% of the mean.` | WORD | What is it to hold a part of a mean, when there is no block to look at? "96% of all the ratios added up" would say it. | 1 |

### 3.4

| Where | Label | What is missing or too much | |
|---|---|---|:-:|
| `Can it also come out *larger*? A lot hangs on that.` | WHY | Again the reason is a ceiling in a game that never ends, and it is not a true reason (S1). The question of the next section, a crowd with a mean of 0 where everybody ends ahead, is a far better opening. | 2 |
| Caption of the figure, `The line of 1,000 gamblers who double the bet, after one to five tosses.` | LONG | Seven sentences. | 1 |

### 3.5

| Where | Label | What is missing or too much | |
|---|---|---|:-:|
| Subtitle, `Then a hundred gamblers try it, and you watch the mean of their ratio stay at 1 while every one of them sinks.` | STEP | A hundred numbers cannot all sink while their mean stays where it is (S3). | 2 |
| The open note, from `As in Parts 1 and 2, a distribution lists the values of a random variable with their chances` to the end of the table | LOST | As on 2.4, with fractions inside brackets inside exponents. | 3 |
| Lab step 2, `**Press *Play* and let the game run to toss 500.**` | CROWDED | Eleven sentences. They quote numbers from tosses 100, 400 and 500, but the reader is told to let the game run through. | 2 |
| Lab step 4, `You threw 58 heads in these 100 tosses, and for a game with 58 heads a stake of 16% would have been the best.` | LONG | A side topic, the best stake in hindsight, inside a step about the mean. | 1 |

### A pattern: most labs read the text aloud

On 2.1, 2.2, 2.3, 3.1 and 3.2, about half of the lab steps ask the reader to set the sliders to numbers that the text has just
printed. After two labs this reader has learned that nothing new comes, and skips the rest. Then they miss the steps that do
show something: step 4 on 2.3 (a stake past the brink, paid for by the other tosses), step 3 on 3.1 (a small stake looks *worse*
in the mean than it is), step 4 on 3.2 (twice Kelly's money). Cut the repeated steps, and open each lab with the new one. The
lab of 3.3 shows how: `Before each step, say what will happen to the width of the block, to its height and to the mean.`

---

## Step 2. The exercises

I did all 28 before I opened the answers. The reader can do 27 of them from the open text.

**Not possible as it stands**

- **3.1, question 4** (`So what is the rival's mean in dollars, divided by Kelly's mean?`). The reader gets 1.06 and 1.02 for one
  bet. That the mean after 100 bets is the hundredth power is on no page of this part. The place to say it is the 273 of the
  text, which has no sum beside it.

**Possible, but the question is open to two answers**

- **3.3, question 2** (`At which toss does the line run out of gamblers who hold money?`). The answer says the 8th toss, because
  fewer than one gambler is left. Only a parenthesis in the text hints at that rule. The lab rounds to whole gamblers and keeps
  one for a toss longer, so a reader who learned it from the lab says the 9th.

**A wrong answer**

- **3.3, answer 3** marks a true sentence as wrong. See S4.

All the other answers agree with mine, and they answer what was asked.

---

## Step 3. The new problems

| | Answer | The sentence that told me how | Solved? |
|:-:|---|---|:-:|
| 1 | Edge 0.3 × 4 − 1 = 0.2, profit 3, so stake 6.7%. Growth stops at about 13.3%. (The true brink is 13.8%.) | 2.1: `The best stake is your edge divided by the profit on a winning dollar, $f^*(p, o) = (po - 1)/(o - 1)$, or nothing if you have no edge.` 2.2: `At about twice the best stake the two are level, and the growth is gone.` | yes |
| 2 | The odds are 1.90. Edge 0.14, profit 0.90, so 15.6%. | 2.1, the same sentence. 2.2: `(When a bookmaker quotes you odds, the cut has already been taken out of them.)` | yes |
| 3 | A. Both edges are 0.10, and A wins more often. (Growth rates 0.0041 and 0.0005.) | 2.1: `**Among bets with the same edge, the one that wins more often deserves the larger stake, and it grows your money faster.**` | yes |
| 4 | No. The growth rates are 0.0150 and 0.0147, from the two tables of 2.2. Their average is 0.0149, about three quarters of Kelly's 0.0201. | 2.3: `**A strategy's growth rate is the average of the growth rates of its bets.**` | yes |
| 5 | False: 5 × 0.5 = 2.5, and the budget is 1. The chance is at most 20%, unless the system knows the chances better than Kelly does. | 3.5: `Multiply the two. If you get more than 1, the claim is false, whatever the system is.` | yes |
| 6 | At most 1.11 times Kelly's money. The other 10% pays: with a lead of 5% it holds 55% of Kelly's money on average or less, and with a lead of 11% nothing. | 3.2: `So with a chance of 90% the lead is at most $1/0.9 = 1.11$ times Kelly's money.` 3.5: `What the lead uses up of the mean is missing elsewhere.` | half |
| 7 | No. Their own money grows, but their ratio to Kelly shrinks toward 0. | 3.1: `at every steady stake other than Kelly's your ratio shrinks toward 0 in a long game, while its mean stays at 1.` | yes |

**What is missing for problem 6.** The pages give a ceiling for 90%. A ceiling does not say that anybody gets there, and the only
plan on the page has a chance of 60%. The answer is yes: stake 28%, then 43%, then 100%, stop at the first head, and then copy
Kelly. That gives 1.068 times Kelly's money with a chance of 93.6%, and nothing otherwise. (Checked over all ways that ten
tosses can land.) I would not add this to the page. It would make a good exercise.

---

## Step 4. The sceptic

### Important

**S1. 3.3, last paragraph, and 3.4, second paragraph: the ceiling cannot break in the long run.**

- 3.3: `If it can also turn out better, the ceiling of Part 3.2 falls.`
- 3.4: `If the long run could beat those means, the ceiling could break for the ratio that you end up with.`

Say that 150 gamblers in 1,000 ended for good above ten times Kelly's money. Each of them would hold more than ten times from some
toss on. So at a late enough toss more than 100 of them would do so at once, and 3.2 has ruled that out at every toss. So the
ceiling of 3.2 holds in the long run by itself, whatever the mean does. The doublers of 3.4 do not show a ceiling that breaks in the
long run either: after *one* toss half of them are \$1 ahead with a mean of \$0. What breaks the ceiling is the debt, from the
first toss on.

What does hang on the question is the *mean* of the final ratio, the second statement of Breiman's theorem. So ask about the mean.
All three repairs are cuts or swaps:

- 3.3, first paragraph: "Is the mean also at most 1 in the long run, for the ratio that you end up with when the tosses go on
  for ever?" (Then `You might think that it has to.` follows as it should. As it stands, the text asks about the ceiling and
  answers about the mean.)
- 3.3, last paragraph: "Here the long run turned out *worse* than the means along the way. Can it also turn out better?"
- 3.4, second paragraph: "Can it also come out *larger*? Then a gambler could be level with Kelly on average after every toss,
  and still end ahead of Kelly on average."

The section `## So the ceiling holds in the long run too` is true and can stay. The road map on 3.1 announces the same question
(`then ask whether the ceiling still holds when the tosses never end`) and should change with them: "then ask what becomes of the
mean when the tosses never end".

**S2. 3.2: "the most it ever gets" is the chance at one toss, and not the chance of ever getting there.**

`After 29 tosses it is 2.3%, and that is the most it ever gets.` In the lab: `The most that the chance ever gets is 0.17, after 13 tosses. The bound is 0.5, so this gambler gets a third of it.`

A student will say: "At a stake of 50% I have at most a 2.3% chance of ever being ten times ahead of Kelly." The chance of ten times
Kelly's money at *some* toss is 9.0%, four times as much. For twice Kelly's money it is 43%, and not 17%. (Counted exactly up to
toss 600, and confirmed with 200,000 simulated games.) And the page has just shown how to keep a lead: copy Kelly from then on.

True and as plain: "After 29 tosses it is 2.3%, and at no other toss is it larger. (That is the chance at one toss that you name
beforehand. The chance of ten times Kelly's money at some toss or other is 9%. That is still below the bound, because 'stake 50%
until you are ten times ahead, and then copy Kelly' is a strategy too.)" This also answers the question that every gambler asks:
what if I stop while I am ahead?

**S3. 3.5, subtitle: it disagrees with the lab on the same page.**

`Then a hundred gamblers try it, and you watch the mean of their ratio stay at 1 while every one of them sinks.`

If all of a hundred numbers sink, their mean sinks. The lab says so: `That one gambler holds the hundred's average at 3.3, above the formula's 1.`
and, by toss 400, `their average is about 0.00005`. What stays at 1 is the formula's mean. The difference between the two is the
whole point of 3.3.

Replace with: "Then a hundred gamblers try it. The formula's mean stays at 1, and every one of them sinks."

**S4. 3.3, answer 3: a true sentence is called wrong.**

The classmate says: `So on average the all-in gambler stays level with Kelly, however long they play.` The answer says: `The second is wrong.`
But the page itself says: `The mean says that the all-in gambler is level with Kelly, after three tosses or after a million.` The mean
is 1 after 20 tosses and after 1,000, however long they play. Only the mean of the *long run* is 0. The exercise blurs the one
distinction that the page is about.

Change the classmate's sentence and keep the answer: "So in the end the all-in gamblers are still level with Kelly on average."

**S5. 2.3, bold rule: good and bad luck do not even out.**

`**In the long run good and bad luck even out, and per toss you get what your strategy was worth.**`

The second half is true. The first half is the gambler's fallacy, in bold, and it disagrees with what the reader kept from 1.4: luck
moves the log of your fortune by about σ√n, and that grows. For Kelly on the 60% coin, one standard deviation of luck multiplies
or divides your money by 7 after 100 tosses, and by 400 million after 10,000.

Replace with: "**In the long run luck counts for less and less per toss, and your average step closes in on what your strategy was
worth.**"

### Minor

**S6. 2.2, introduction: half the stake does not cost "so little".** `The same reason explains why half of the best stake costs you so little.`
It costs a quarter of the growth *rate*. In dollars, on the 60% coin, the gambler in the middle holds \$4.50 and not \$7.49 after
100 tosses. After 1,000 tosses it is \$3.4 million and not \$556 million, which is less than one hundredth. Replace with: "The same
reason explains why half of the best stake still keeps about three quarters of the growth rate."

**S7. 2.3: the law does not need stakes that never look back.** `This needs two things:` and
`The law needs stakes that do not look at how earlier tosses landed, so those are the only strategies that we have compared.`
3.1's `ride` looks back at every toss, and the gap between its average step and the average growth rate of the bets it made closes
too. In eight simulated games the gap was between 0.006 and 0.048 after 100 tosses, and between 0.00002 and 0.0006 after a million.
What is lost is only that you can work out the average beforehand. Replace "This needs" with "This version of the law asks for",
and "The law needs" with "This version of the law asks for".

**S8. 3.2, heading and bold rule: the price of a small lead need not be high.** `## A small lead you can buy, but the price is high` and
`**You can buy a good chance of a small lead by risking a large loss. Nobody can buy a good chance of a large lead.**`
Stake 25% on the first toss of the 60% coin, and after that what Kelly stakes. With a chance of 60% you are 4.2% ahead of Kelly for
ever, and with a chance of 40% you are 6.25% behind. That is not a large loss. What is always true, when the chance is better than
one half, is that you risk *more than you win*. So "a large loss" becomes "a larger loss" (also in the third sentence of the
summary), and the heading becomes "A small lead you can buy, but you risk more than you win".

**S9. 3.3 and 3.4 say opposite things in the same words.** 3.3: `You get 1, then 1, then 1 again, and so on for ever. In the long run it is 1.`
3.4: `The mean of their ratio to Kelly was 1 after every toss, and in the long run it was 0.` "It" is the mean both times. Replace the
sentence of 3.4, and the one after it, with: "The mean of their ratio to Kelly was 1 after every toss, but the mean of the long run
was 0, which is *smaller*."

**S10. 2.1 gives two answers to "how often must I win?".** `At odds of 3 it is $1/3$, and a coin that lands heads 40% of the time is good enough.`
and `You need one win in every 2.73 bets, and that is a share of 36.6%.` Both are true, for different stakes. At odds of 3 you need
33.7% wins at a stake of 1%, 36.6% at 10%, 39.9% at 20%, and 40% at the brink. Add one sentence after the 36.6%: "The break-even
chance of 33.3% is enough only for a tiny stake. The swings of a 10% stake cost you the other 3.3 points."

**S11. 2.2: two rules without their "about" or "in general".** The bold rule says `Doubling the stake doubles the gain and quadruples the drag.`
The summary says `Doubling the stake doubles the gain and about quadruples the drag.` The summary is right: from 45% to 90% on the 60%
coin the drag goes up 6.7 times. And the summary says `No formula gives the brink, but a binary search finds it`, where the text has
`In general no formula gives the answer`. The coin of the exercises shows the difference. For every bet that wins half the time the
brink is exactly twice the best stake, (o − 2)/(o − 1), which is the 50% of answer 2.

### Tested, and found true

- With the same edge, the bet that wins more often has the larger best stake and the faster growth (200,000 random pairs of bets).
- The larger your stake, the more often you have to win (200,000 random pairs of stakes, at odds up to 50).
- If the edge and the best stake are both under 5%, the brink is within 2% of the double. The worst case is 1.7%.
- After any number of tosses, no more than one chance in ten of ten times Kelly's money. It even holds for "at some toss", at all
  the steady stakes that I tried.
- With a limit on debt, the long run cannot beat the means. (By argument, not by program: add the limit to everybody's money, and
  nobody is below 0.)

---

## Step 5. The verdict

### Part 2

**Told to a friend.** A bet is good if a dollar brings back more than a dollar on average, and what it brings back above a dollar is
your edge. Don't stake the edge itself: divide it by the profit on a winning dollar, and then a win grows your money by exactly your
edge. If you stake more, the gain grows with the stake but the damage of the swings grows with its square, so at about twice the best
stake all the growth is gone, and at half of it you keep three quarters. When the bets change, the growth rates average, so give each
bet its own best stake and sit out the bad ones. In real life you only guess the chance, so take half.

**What most needs work, worst first**

1. **2.4, the open note with the table of random variables.** Close it, like the two boxes that follow. And move
   `## One gambler that Part 2 left out` up, to stand right after `## Part 2 in three lines`. It is the best reason to go on to Part 3,
   and now it stands below the table and the lab.
2. **2.2 has four subjects and a 3D lab.** Move `## A small cut takes a big bite, because it comes out of your edge` to 2.4, whose
   title, slider and third lab step are about the cut. In the 3D lab keep one step: turn the picture, and see that the sheet
   stands about twice as high as the surface, but not over the strong favourites.
3. **2.1, `## You lose six bets in ten, and 37 wins in a hundred are enough`.** Join the 36.6% to the break-even chance with one
   sentence (S10), and cut lab steps 3 and 4.
4. **2.3, the bold law.** Replace the first half (S5). Then swap the paragraphs that begin `One warning.` and `This makes life easy.`
5. **2.1, "even money".** Explain it where it first matters: "a friend who paid even money: a winning dollar came back as two."

**The pages**

| Page | What this reader remembers a week later | Clarity | Ease | Wish to go on |
|:-:|---|:-:|:-:|:-:|
| 2.1 | Stake your edge divided by the profit on a winning dollar. | 9 | 7 | 8 |
| 2.2 | Double the stake: the gain doubles, the drag goes up four times, and nothing is left. | 8 | 7 | 7 |
| 2.3 | Growth rates average, so every bet gets its own best stake. | 8 | 8 | 7 |
| 2.4 | Five steps, and half if you are guessing. | 7 | 5 | 6 |

**Where this reader is most likely to stop.** 2.4, at `Two names save space.` They have the recipe, the page has told them that they may
leave, and now come two long formulas and a table of twenty cells. They never see the question that would have pulled them into Part 3.

**The two best moments**

- 2.2: `Say the gain is 4 and the drag is 2. Double the stake, and the gain is 8. The drag is four times as large, so it is 8 too. Nothing is left.`
- 2.2: the coin that you misjudge, `Suppose you believe that a coin lands heads 60% of the time, so you stake 20%. In truth it lands heads only 55% of the time.`

### Part 3

**Told to a friend.** Count your money in multiples of what a Kelly gambler holds, and on average you are level, whatever you stake:
after a win Kelly is richer too, so your win counts for less. Watching the earlier tosses doesn't help, because you can fold the tree
of the game from the end back to the start, and every fold gives the number that was there already. So you have a budget of 1, and ten
times Kelly's money can't have more than one chance in ten. A mean of 1 can still end with everybody broke, because fewer and fewer
gamblers hold it. The opposite, a mean of 0 where everybody ends ahead, takes endless credit, and nobody has that.

**What most needs work, worst first**

1. **The openings of 3.3 and 3.4.** Ask about the mean, and not about the ceiling (S1). In 3.4 cut from `A lot hangs on that.` to the
   end of the paragraph.
2. **3.5, the open note with the table.** Close it. Move `## Breiman's theorem, and the half that is still missing` up, to stand right
   after `## Part 3 in four lines`. It is what the whole part was for. And repair the subtitle (S3).
3. **3.1, from `## A mean of 1 is not a draw` on.** Keep one paragraph: the gambler in the middle holds 1/224 of Kelly's money, while the
   mean of the ratio is 1. Move the mean in dollars and the lab into the closed box on the three verdicts, which is there already.
   3.3 takes the thread up again anyway. (Then exercise 4 moves with them, or gets the sum for the 273.)
4. **3.2, the chance at a steady stake.** Say that it is the chance at one toss (S2).
5. **3.3, exercise 3.** Change the classmate's sentence (S4).

**The pages**

| Page | What this reader remembers a week later | Clarity | Ease | Wish to go on |
|:-:|---|:-:|:-:|:-:|
| 3.1 | Measured against Kelly, every bet is a fair bet. | 9 | 7 | 8 |
| 3.2 | Among 1,000 gamblers with \$1,000, at most 100 can hold \$10. | 9 | 9 | 8 |
| 3.3 | The mean stays at 1, in fewer and fewer hands. | 8 | 8 | 7 |
| 3.4 | Doubling up works only on endless credit. | 8 | 7 | 6 |
| 3.5 | Multiply the lead by its chance. More than 1 is a lie. | 7 | 5 | 6 |

**Where this reader is most likely to stop.** The first paragraph of 3.3. The page before has just given a full answer that is easy to
remember. Now the text asks whether it still holds "when the tosses go on for ever", to a reader who was told that nobody plays for
ever, and that it does not matter how long you play. The second paragraph (`The mean says that they are level with Kelly. The long run says that they are broke.`)
would have caught them. Open with it.

**The two best moments**

- 3.2: `Put 1,000 gamblers in a room with \$1,000 between them, which is an average of \$1.`
- 3.3: number 300 in the line, `Now follow one gambler, and not the whole line. Number 300 has 1.667 times Kelly's money after one toss, and 2.778 times after two.`
