# Part 1 in order, with the boxes shut

**Does the open text stand on its own?** As an argument, yes. With every box shut I could do all 17 exercises and
all seven new problems. But the shut boxes leave five holes that this reader notices (and two small ones), and one
of them is where they stop reading. Most of what is missing is letters and pointers, not steps of the argument.

How I read: page by page, writing the entries for each page before I opened the next. I wrote down my answers to
the exercises before I looked at "Answers", and my answers to the new problems before I opened any box. One slip:
I loaded all the pictures of page 1.1 at once, so I saw one picture from a shut box (`lab-2.png`) too early. I did
not use it in the audit. I saw the labs only as pictures and never moved a slider, so I can judge what the text asks
the reader to do with them, but not how they feel to use.

I also recomputed the numbers that follow from the text (tables, growth rates, the brink, the chances on 1.4, the
program on 1.2 with its seed) and found no wrong number. I did not check the ones that depend on the coins behind a
lab or a figure, such as "two of the hundred", "$79,551" or "eight of the twenty".

---

## Step 1. The audit

### The holes that shut boxes leave

| | Where, and first words | Label | What the open text never gave | Where it is now | How bad |
|---|---|---|---|---|:-:|
| 1 | 1.5, "Four names come back from the text. N_n = N(H⃗) = ...", and the big table under it | SYMBOL | Only two of the four, `μ` and `σ`, come back from the text. `N_n` and `z_n` stood only on 1.3, where they came out of nowhere (hole 2), and the record `H⃗`, `p_k` and `f_k` were in no open sentence at all. Several cells (`1 − f + 2f H_k`, `4f²pq`, `S_0² E[V_k²]^n − E[S_n]²`) are explained nowhere in the open. The mean of the fortune is said to come from 1.1, whose open text has it only for betting everything. | "The long run" on 1.1 and on 1.2, "Eight things" on 1.5 | **3** |
| 2 | 1.3, "**The number of heads.** We write N_n" and "**Your multiple.**", in "What you need from Parts 1.1 and 1.2" | SYMBOL | `N_n`, `Binomial(n, p)`, `binom(n, h, p)` and `z_n(h; f)` are listed as things you bring along, but the open text of 1.1 and 1.2 never shows them. The link for the formula goes into a shut box (1.1 itself sends you to 1.5 for the same formula). `z_n` is not used on this page at all. | "The long run" on 1.1 | **2** |
| 3 | 1.1, "So the mean leaves nearly everybody behind." | STEP | The bold claim "At every stake above 0, your chance of reaching the mean goes to 0", and the three numbers before it, have no reason in the open text of any of the five pages. It is also sentence 2 of the summary. | 1.1's box gives half of it (you need 62.4% heads, the coin gives 60%) and promises the rest on 1.2, where it is in another shut box | **2** |
| 4 | 1.4, "Why do we measure luck on the log of the fortune" | STEP | It says "The last two rows of the table in Part 1.5 show it with numbers." Those two rows hold only letters. | The seventh bullet of "Eight things" on 1.5, or step 4 of the lab there | **2** |
| 5 | 1.4, "The band in @fig-luck shows where the gamblers stand after n tosses. It does not show the way there." | STEP | Nobody says that the order of the tosses decides how deep you fall. And 1.1 says in bold "Only the number of heads matters", which pulls the reader the wrong way. | "The long run" on 1.4: "The same heads in another order can take you down to half of your start, or spare you that." | **2** |
| 6 | 1.3, "Over a long game that adds up." | STEP | Kelly is ahead in 70 games out of 100, and then in 94: no reason for either number. | "Kelly's lead" on 1.3 (Kelly is ahead when more than 57.5% are heads) | 1 |
| 7 | 1.3, "**A stake never changes the coin.**" | STEP | "... so the best stake for them is your edge" does not follow from reading one column. | A footnote in "The same in letters" on 1.3 | 1 |

The cheapest fix for each hole of level 2 or 3:

1. Put the table and its lead-in into the box with "Eight things". This would make one new hole: 1.1 sends the reader to
   1.5 for the binomial formula. So leave that short paragraph open, or cut the pointer on 1.1.
2. Delete both bullets. The first row of the table on that page can simply say "Its chance".
3. Replace the paragraph "Nobody could pay such a mean, either" by one sentence: at a stake of 10% you need 63
   heads in 100 tosses to reach the mean, and the coin usually brings about 60.
4. Put the box's own numbers here: after 100 tosses at the best stake the mean is $50.50, the gambler in the middle
   holds $7.49, and 82 gamblers in 100 end below the mean.
5. Move the quoted sentence out of the box, to the end of this paragraph.

I can't tell from these files whether a link like `#heads` opens the shut box that it points into. If it does not,
the reader who clicks it on 1.3 or 1.5 lands on a closed lid.

### Page 1.1, the other entries

| Where, and first words | Label | What is missing or too much | How bad |
|---|---|---|:-:|
| "### The same average for one gambler: a random variable and its mean" | WHY | About 500 words, two formulas, a table and a figure lead back to the $1.73 that the reader already has, just when they want to know what to bet. The idea that all of Part 1 rests on, the gambler in the middle, comes after it, without a heading of its own. | 2 |
| "The last column divides the money in the room" | CROWDED | The factor `2p`, the power `(2p)^n`, two results, the claim that no stake beats betting everything, and the 20 cents per dollar all stand in one paragraph. | 2 |
| "Part 1 takes five short pages." | LONG | This first page alone has about 3,300 words, two labs and a program. | 1 |
| "## The gambler in the middle throws heads as often as the coin lands heads, and of six stakes does best at 20%" | CROWDED | Two claims in one heading, and the first sounds empty until you have read the section. | 1 |
| "Read P(X = x) as" | SYMBOL | "A small letter is a number that is already known" clashes with the next formula, where `x` runs over values that nobody knows yet. | 1 |
| "The bet is a share of what you hold *now*" | STEP | "The coin never changes, so you have no reason to change it" is a claim without a reason, and the reader has just played a game that was all about changing the bet. | 1 |
| "Try four settings, all at p = 0.60." | LONG | The stakes come in the order 95, 10, 20, 40, and then the reader has to go through them again in the order 10, 20, 40, 95. | 1 |
| the title, "..., the Market" | WHY | The five pages never mention a market again. | 1 |

### Page 1.2, the other entries

| Where, and first words | Label | What is missing or too much | How bad |
|---|---|---|:-:|
| "Let's name the columns. The whole series uses these five letters." | CROWDED | Five letters and three formulas at once. `S_n` and `Z_n` name the same column, and after its definition `Z_n` is never used on this page. | 2 |
| "The first row of the table shows why the two differ" | STEP | It promises a reason, and then shows only that the average grows by 2% a toss. The reason (the cost of swinging up and down) comes one paragraph later. | 2 |
| "So the gambler in the middle falls further and further behind the mean." | STEP | The 62% is 4.50 divided by 1.02^100, but the page never writes down the mean after `n` tosses, and exercise 4 needs it. | 1 |
| "Now collect what we have" | LONG | The formula was already there two sections earlier. Only its name, `μ(f; p)`, is new. | 1 |
| "The lab draws the twenty gamblers of @fig-settle again" | SYMBOL | In the figure the amber line is the growth rate. In the lab under it amber is the line that the steps do *not* settle on. | 1 |

### Page 1.3, the other entries

| Where, and first words | Label | What is missing or too much | How bad |
|---|---|---|:-:|
| "## A stake changes what each count of heads is worth, and never the coin" | WHY | The page has already given its answer. Now 528 words and a table explain for the third time why the mean and the middle part (1.1: the lucky few, 1.2: the cost of swinging). | 2 |
| the open boxes "What you need from ..." on 1.2, 1.3 and 1.4 | LONG | About 730 words on three pages that a reader in order has just read. These are the boxes that could be shut. | 1 |
| "How fast does your money grow at the best stake?" | LONG | `p log(2p) + q log(2q)` is never used again in Part 1. Putting 0.2 into the growth rate gives 0.0201 at once. | 1 |
| "Follow the curve past its peak." | SYMBOL | Nobody says what the c in `f_c` stands for. And "by trying stakes" hides a binary search, which this reader knows well. | 1 |
| lab, "4. **Set p to 0.70.**" | STEP | "Before you read its labels, do the exercise below" can't work: the lab prints the best stake and the brink on the hill as soon as `p` moves. | 1 |
| "**The mean reads every column.**" | STEP | "... while the column that the middle reads falls": the paragraph above says that this column first rises, up to 20%. | 1 |

### Page 1.4, the other entries

| Where, and first words | Label | What is missing or too much | How bad |
|---|---|---|:-:|
| the whole page | CROWDED | Three questions (how far, how long, how deep) and about twenty new names, symbols and rules, from the Bernoulli variable to "have been down". | 2 |
| "## A formula for how long growth needs" | CROWDED | 544 words of letters stand in front of the result that this reader can use best: half the stake. | 2 |
| "So luck usually moves the log of your fortune by σ(f; p)√n." | STEP | That `σ` is the standard deviation of `W_k` is only stated. The reason is algebra in a footnote. | 2 |
| "Two short rules give such a chance" | STEP | At most `x`, and at most `x³`, with no hint why a cube. The proof is in Part 4.2. | 2 |
| lab, "Try three settings, all with x = 0.50." | CROWDED | Four sliders, two panels and four tiles, and three steps with fifteen numbers to read. | 2 |
| ""Level" does not mean safe." | STEP | "One gambler in six" comes without a reason, though the reader has it in hand: one in three is outside the band, and half of those are below it. | 1 |
| "**Luck.** One extra head multiplies your fortune by" | STEP | It uses log(a/b) = log a − log b, which is not among the three facts about logs on 1.2. | 1 |
| the table of falls (@tbl-ride) | CROWDED | Two kinds of fall, from the most you have held and from your start, share one table, and the page's summary runs them together. | 1 |
| lab, "2. **Set n to 1,000. Stake 10%, and then 30%.**" | WHY | At 10% growth and luck are level after 43 tosses, against 97 at the best stake. Nobody says that a smaller stake shows its growth sooner, so the reader thinks they misread. | 1 |
| "You can see it in the lab of Part 1.3" | LONG | It sends the reader back a page for one number, while step 3 of this page's own lab uses the same coin and stake. | 1 |

### Page 1.5, the other entries

| Where, and first words | Label | What is missing or too much | How bad |
|---|---|---|:-:|
| lab, "Try four things, in this order." | CROWDED | Four sliders, three buttons, two switches, six tiles and a table of seven rows. Steps 2, 3 and 4 show again what 1.2, 1.4 and 1.1 showed. | 2 |
| "4. **Be patient.** Square your edge" | STEP | The rule holds if you stake the whole edge, and rule 3 has just offered half. At half the edge the wait is less than half as long (43 tosses against 97 on 1.4). | 1 |
| "Breiman calls a game **favorable** if" | CROWDED | A new definition, a slope and a question about fair coins, on the page that should only collect. | 1 |
| "## Part 1 in five lines" | LONG | A second summary, straight after the four rules, which do it better. | 1 |
| "Averages. Flatter. Watch." | LOST | Eleven one-word sentences that the reader has to put back together. | 1 |

---

## Step 2. The exercises

**This reader can do all 17 from the open text.** My answers agree with all of the "Answers" boxes.

| Page | My answers, written before looking |
|---|---|
| 1.1 | (1) 343 gamblers, $8 each, average $2.74. (2) $0 with chance 0.657, $8 with chance 0.343, mean 2.744. (3) $1.42. (4) $225, and about $10,800. |
| 1.2 | (1) 0.0351. (2) $33.48. (3) The average of the crowd grows by 20% a toss, the gambler in the middle by 7.9%. (4) 66%. |
| 1.3 | (1) 40%. (2) $2.28. (3) Yes, the growth rate is −0.07. (4) 1.24 times, and the lead grows by that factor every ten tosses. (5) No. The stake changes what 7 heads are worth. |
| 1.4 | (1) 70, give or take 4.6. (2) It multiplies it by 2.33. (3) 22 tosses; the rule gives 25. (4) At most 1/4, and at most 1/64. |

Where a real student would struggle most:

- **1.2, exercise 4.** It needs the mean after 100 tosses, 1.04^100. The page never writes that step. The only clue is
  "the average fortune grows by 2% a toss".
- **1.4, exercise 4.** The student has to notice that 20% is half of the best stake, 40%. Then it is one line.

**Page 1.5 has no exercises**, and it is the page with the four rules. Problems 1, 3 and 6 of step 4 would fit there.

---

## Step 3. The boxes

### Which would this reader click, going by the title?

| Box | Click? | Why |
|---|---|---|
| "Check your answer" (1.1, 1.4), "Answers" | yes | The page has just asked a question. |
| "Every letter so far, in one table" (1.5) | when lost | Three pages send the reader there. |
| "Why the variances of independent parts add, checked on two tosses" (1.4) | perhaps | It answers a "why", and "two tosses" sounds small. |
| "Two more things to try" (1.5) | perhaps | It sounds like fun, but it stands behind the heaviest table of the part. |
| "The long run: ..." (1.1, 1.2, 1.3, 1.4) | no | Four near-identical titles that promise more formulas. The ones on 1.1 and 1.3 have a lab inside, and the title doesn't say so. |
| "The general case" (1.1) | no | "General" means harder. |
| "The same in letters, and which gamblers hold the mean" (1.3) | no | "The same" says that nothing new is in it. |
| "Eight things worth knowing about this table" (1.5) | no | The reader has just given up on the table. |

### Is anything in there that the open text needs?

Yes: the seven holes of step 1. The box "The long run" on 1.1 even says so itself: "You can read on without it. Later
pages come back to its letters." The second sentence takes back the first. That box also hides the definitions that
1.3 and 1.5 link to under a title about something else.

For all the other boxes "You can read on without it" is true, apart from the single sentences and numbers listed in
the table of holes.

### Is anything there that this reader would miss?

Two things, both short:

- **The share of heads that you need** (1.1, "The long run"): "At a stake of 40% you need more than 60.3% heads to
  end ahead. That is a little more than the 60% that the coin gives." This is the shortest reason for the brink
  anywhere in Part 1.
- **Your own hill** (1.5, "Two more things to try"): the stake slides, the hill draws itself, and "Your own green dots
  make a lower hill with its top at 16%: you threw 58 heads in these 100 tosses". It is more fun than the four open
  steps of that lab.

They would not miss the binomial theorem, the coin of the mean, or the bets with K classes.

---

## Step 4. The new problems

All seven solved from the open text. Only the second half of problem 7 has no sentence that says it.

1. **Stake 10%, and wait about 400 tosses.** The edge is 0.55 − 0.45 = 0.10, and 4/0.1² = 400. (The exact formula on 1.4
   gives 397.)
   - 1.3: "the rule for a bet at even money is: *stake your edge*"
   - 1.5: "Square your edge, and divide 4 by the result. That is about how many tosses it takes until growth is as big
     as luck."
2. **At most 1/3. With half of the edge at most 1/27, about 4%.**
   - 1.4: "**At the best stake**, the chance of ever being down to the share x is at most x." "**At half of the best
     stake**, it is at most x³."
3. **No.** The growth rate is 0.55 log 1.3 + 0.45 log 0.7 = 0.1443 − 0.1605 = −0.0162. The gambler in the middle loses about
   1.6% a toss, and in the long run the money shrinks toward 0. The friend stakes three times the edge.
   - 1.2: "if μ(f; p) is below 0, the total falls without limit, and your fortune shrinks toward 0"
   - 1.5: "At twice your edge, a winning game becomes a losing one."
4. **The median: what did the person in the middle of the 1,000 make?** A few lucky ones can make the 40%.
   - 1.5: "And judge every plan by the gambler in the middle, because a few lucky gamblers can make the average of a
     terrible plan look wonderful."
   - 1.1 has the name for it: "That gambler's money is the **median**".
5. **The one who bets 10%.**
   - 1.4: "So when two stakes grow alike, take the smaller one." And the reason: "at 10% about one gambler in ten is ever
     down to half of the start, and at 30% it is more than three in four".
6. **10%.** That is half of the edge you were told, and the whole edge if the coin is only 55%. If you bet 20% and the coin
   is 55%, you are at twice the edge.
   - 1.5: "**Stake half of your edge if you want a calmer ride, or if you are not sure of the chances.**" and "**Never
     stake more than your edge.**"
   - 1.3: "twice the best stake is always past the brink"
7. **At the end: no.** In any order you hold 1.2⁵ × 0.8⁵ = 0.82 of your money. 1.1: "A product does not care about the order
   of its factors."
   **On the way: yes.** With the five tails first you are down to 0.8⁵ = 0.33. With the five heads first you are never below
   0.82. For this I had to put two sentences of 1.4 together: "It does not show the way there" and "four tails in a row
   leave you 0.8⁴ = 0.41 of it". No open sentence says that the order matters. A real student could well answer "no"
   twice, because the bold sentence on 1.1 is "Only the number of heads matters". (This is hole 5.)

---

## Step 5. Explain it back

"Say you have a coin that lands heads 60% of the time, and a friend who matches every bet. If a crowd bets everything
every time, its average shoots up, but only because a few people get absurdly lucky. Nearly everyone is broke, so look
at the person in the middle and not at the average. Money multiplies, so winning 10% and then losing 10% leaves you with
99%; take logs, and every bet size gets one number, its growth rate, which tells you where you end up in the long run. That
number is a hill with its top at your edge, heads chance minus tails chance, so 20% here, and at about twice that you go
broke on a coin that still favours you. It takes about 100 tosses before any of this shows through the luck, and on the way
your money gets cut in half even if you do everything right. So bet half your edge: you keep three quarters of the
growth, and you fall much less."

What did not come back: `S`, `V`, `Z`, `σ`, the five-toss table of 1.3, and the table of 1.5. Those are also the places that I
name below.

---

## Step 6. The verdict

### The five places that most need work, worst first

Each page has one section that interrupts its story, and in four of the five that section is mostly notation.

1. **1.5, the table of seven random variables.** It uses letters from shut boxes, it answers no question that the reader
   has, and it stands between the four rules and the end.
   **Change:** put the table, its lead-in and the lab that plays it (about 1,240 words together) into one closed box, with
   "Eight things worth knowing about this table". Later parts link to that lab, so the box has to open when a link points
   into it.
2. **1.4, two pages in one.** The best practical result of Part 1 (half the stake keeps three quarters of the growth) comes
   after 544 words of algebra with `σ`.
   **Change:** split it where the question turns from "how long" to "how deep". Move "On the way up your money will fall by
   half" and "Hardly anyone is behind in the end", with their lab and exercise 4, to the top of 1.5, into the space that the
   table leaves. The falls then lead straight to rule 3, and 1.5 gets an exercise.
3. **1.3, everything after the lab.** The page peaks at the brink, and then explains for the third time why the mean and the
   middle part. The two bullets of new symbols at the top of the page are there only for this section.
   **Change:** keep the table, the paragraphs "reads one column" and "reads every column", and the sentence "A stake never
   changes the coin. It changes what each count of heads is worth." Cut the rest, and the bullets on `N_n` and `z_n` with
   it.
4. **1.1, the lesson on random variables.** It stops the story to find $1.73 again, and the main idea of Part 1, the gambler
   in the middle, comes behind it without a heading.
   **Change:** move the lesson to 1.2, in front of "One toss is enough to work out the growth rate", where the reader first
   needs it. Give the café and the median a heading of their own on 1.1. (Exercise 2 goes along. 1.4 calls the mean "the
   balance point", so the plank goes along too, or that sentence goes.)
5. **1.2, five letters in one table.** Two of them name the same column, and the step that the story needs next uses only two.
   **Change:** name only `W_k` and `L_n` here. Leave `S_n`, `V_k` and `Z_n` to the table of letters.

By my section counts the open pages would then have roughly 2,800, 2,900, 2,350, 2,300 and 1,650 words. Now they have
3,300, 2,450, 2,650, 3,300 and 1,850. 1.2 would become the longest page, so the lesson that moves there should lose
words on the way: the table of one toss on 1.2 already shows two distributions with their means.

### Page by page

| Page | What this reader remembers a week later | How long it felt | Clarity | Ease | Wish to go on |
|---|---|---|:-:|:-:|:-:|
| 1.1 | A few lucky gamblers carry the average, so look at the one in the middle. | long, and not the "short page" it promises (3,300 words) | 8 | 7 | 8 |
| 1.2 | Take logs, and every stake gets one number, its growth rate. | a little long in the middle (2,450) | 7 | 6 | 7 |
| 1.3 | Stake your edge. At about twice that, the same coin ruins you. | just right up to the lab, too long after it (2,650) | 8 | 7 | 7 |
| 1.4 | Even at the best stake your money falls by half, and half the stake keeps three quarters of the growth. | very long, two pages in one (3,300) | 7 | 5 | 7 |
| 1.5 | Judge every plan by the gambler in the middle. | the first screen flew by, the rest dragged (1,850 and a big table) | 5 | 4 | 5 |

The four rules on their own would get 9, 9 and 9.

### Where this reader is most likely to stop

**On 1.5, at "Four names come back from the text."** The four rules have just answered the question of Part 1. Then comes a table
of seven rows and five columns of formulas. The first two of the four names are strangers to this reader, and nothing on the
page says what the table is for, so they close the tab. They leave with the rules, but without the wish to start Part 2.

The stop that would cost them most is an earlier one: **1.4, "A formula for how long growth needs"**. A reader who gives up there
never gets to the falls, or to half the stake.

### The two best moments

1. **1.3, one head and one tail at a stake of 50%:** "The head turns $1 into $1.50. The tail takes half of that and leaves $0.75.
   You won one bet and lost one, and a quarter of your money is gone." This is where the brink stops being a formula.
2. **1.4, the ride from $5.36 down to $1.19 and the table of falls after it:** "They made no mistake: the stake was the best one at
   every toss." It ends in the most useful sentence of Part 1: "So when two stakes grow alike, take the smaller one."
