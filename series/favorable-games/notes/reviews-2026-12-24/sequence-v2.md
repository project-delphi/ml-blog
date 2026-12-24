# Part 1 read in order, with the boxes shut

I read 1.1 to 1.5 in order as open text, with the pictures of the figures and the open labs. Of the closed boxes I opened only "Answers", after doing the exercises, and "Check your answer" on 1.4. I could not click the labs; I judge them by their pictures and by the text around them.

**In short.** All 20 exercises and all six new problems can be done from the open text. The numbers hold: I recomputed almost all of them and found no wrong one. What fails this reader is one long stretch on 1.2, one section on 1.3 that comes for the fourth time, one on 1.4 that is too dense, and a handful of single sentences that do not agree with the page around them. One of those carries half of the main claim of 1.1.

## Step 1. The audit

Marks: 1 a small bump, 2 slows down and rereads, 3 stops understanding or stops reading. "Wrong" marks a sentence that is wrong, promises too much, or disagrees with another place. What is not listed was fine for this reader.

### All five pages

**A1.** The boxes "What you need from Part 1.1" and so on (1.2 to 1.5), with the paragraphs above them. LONG, 1.
At every page change the reader who goes in order gets the same things three times in a row: "in three sentences", then the opening paragraphs, then the box. "The game has not changed. A coin lands heads with chance $p$" is printed four times, and each page needs roughly 290 to 390 words before its first section.
*Change:* make these four boxes closed ones.

**A2.** The covers. LONG, 1.
Each cover is the page's Figure 1 a second time, and the one on 1.2 uses words that the reader does not have yet ("average step in the log of the money").
*Change:* on 1.2, a cover without those words.

### Page 1.1

**1.1-1.** Lab 1, as it opens. LOST, 1.
The only bright, button-shaped thing in the picture says PLAY, and it seems to be a badge (the other labs say INTERACTIVE in the same place), while the real buttons stay grey until the slider moves.
*Change:* write INTERACTIVE there too. (If PLAY is a real button, ignore this.)

**1.1-2.** "What you will hardly ever do is end *far* ahead." STEP, 1. **Wrong** (disagrees with the next sentence).
"At most one in ten" is not "hardly ever". At any fixed stake the chance of ten times Kelly's money after 100 tosses is under 2 in 100, and that would fit.
*Change:* cut the first of the two sentences.

**1.1-3.** "Part 3 shows why." WORD, 1.
Nobody has said that "Part 1" is a group of six pages, so the reader takes "Part 3" for the third page, 1.3, and will not find the reason there.
*Change:* say once, here, that Part 1 has six pages, 1.1 to 1.6.

**1.1-4.** "Part 1 states every rule with $p$ and $q$ first, so that it holds for any such coin." LONG, 1. **Wrong.**
Both main results of this page come with numbers first (600 and 400 gamblers; 457, 81 and 462 gamblers) and with letters after, and 1.2 opens with $1.1^6 \times 0.9^4$.
*Change:* cut the sentence; the reader does not need it.

**1.1-5.** "After $n$ tosses it is $(2p)^n$ dollars, which grows without limit: ... and $1.2^{100}$, about 83 million, after a hundred." STEP, 2. **Wrong** for the crowd in the picture.
Three paragraphs on, the chance of still holding money after 100 tosses is $6.5 \times 10^{-23}$, so nobody among the 1,000 holds a cent and this crowd's average is \$0, not 83 million. A student with Python will test this: with the page's own `play(1, tosses)`, crowds of 1,000 averaged \$0.00 at 20, 30 and 100 tosses, five runs out of five. It is even odds that all 1,000 are broke after 14 or 15 tosses. The footnote says only that real counts are "a little off", and sentence 1 of the summary repeats the claim.
*Change:* stop the crowd at ten tosses and \$6.19, and leave "grows without limit" to the last section, where the mean counts every way that the tosses can land.

**1.1-6.** "The average over every way that the tosses can land has a name of its own: the **mean**." WORD, 2.
The reader has always used "mean" for "average"; the sentence does not say that each way counts by its chance, nor how this differs from the average of the crowd above, which is the whole point.
*Change:* add "each way counted by its chance, also the ways that no crowd of 1,000 will ever see". That also repairs 1.1-5.

**1.1-7.** "But hardly anyone gets it." STEP, 2. **Wrong** (disagrees with the same paragraph).
Three sentences later 31 gamblers in 100 get it, nearly one in three.
*Change:* "But in a long game hardly anyone gets it."

**1.1-8.** "So read it as arithmetic, and not as money in a bank. It tells you which way the mean goes, and how fast." LOST, 1.
"It" is the mean, so the sentence says that the mean tells you which way the mean goes.
*Change:* cut the paragraph "Nobody could pay such a mean, either."

**1.1-9.** The section "The mean grows with every stake, and leaves nearly everybody behind". LONG, 1.
"That is the work of the next two pages" has just closed the page, and then another section begins.
*Change:* move the paragraph "So there is a best stake, and there is a brink" to the end of this section.

**1.1-10.** "*Did a later part send you here for the lab that plays Part 1's table?*" WHY, 1.
The last line of the first page speaks to other readers, about a lab and a table that this one has never heard of.
*Change:* move it into a closed box.

**1.1-11.** The title, "My Infinitely Wealthy Friend, the Market". WHY, 1. **Promises too much.**
The market gets one sentence and is then put off to "the last four parts of this series".
*Change:* leave the market out of the title.

### Page 1.2

**1.2-1.** "The gambler in the middle throws 60% heads, which is 6 heads and 4 tails for every ten tosses." WORD, 2.
From here on the gambler in the middle sounds like one person who earns 1.5% a toss, but it is a place in the line, and after the next toss somebody else may stand there. The reader notices when two pictures disagree. In the lab on 1.3 the bold line of the middle gambler "climbs to thousands of times the starting money and gives it all back", at a stake whose growth rate is about 0. In Figure 1 of 1.4 "the gambler in the middle" is a straight line.
*Change:* one sentence on 1.1, where the median is defined: "Line the crowd up again after the next toss, and someone else may stand there."

**1.2-2.** "Let's name the columns. The whole series uses these four letters." CROWDED, 2.
$V_k$, $S_n$, $W_k$ and $L_n$ come at once, with $k$ and $S_0$, and the page goes on to $\overline{W}_n$, $\mathbb{E}[X]$, $P(X = x)$ and $\mu(f; p)$. In the open text of 1.3, 1.4 and 1.5 none of the four ever appears (I searched). $S_0$ also breaks the rule, given two sections later, that a capital letter is something you do not know until the coin has landed.
*Change:* move the table and the two formulas under it to the table of letters on 1.6. The words "factor", "log factor" and "total growth" are enough here.

**1.2-3.** "You do not need 100,000 tosses to find the growth rate. Look at a single toss before it lands." WHY, 3.
The section before has just given the formula and worked out 0.01504 without a single toss, so 860 words on random variables, distributions, $\mathbb{E}[X]$, a plank and the order of two operations answer a question that the reader no longer has.
*Change:* step 5, place 1.

**1.2-4.** "So **the growth rate of a stake is the mean of one toss's log factor.**" STEP, 2.
1.1 taught that a mean misleads, because a few lucky gamblers carry it; here a mean is the number to trust, and no sentence says why this one is safe.
*Change:* say it, in the place that 1.2-5 frees: "This is a mean that every gambler's average step closes in on."

**1.2-5.** "The two orders belong to the two answers of Part 1.1." CROWDED, 2.
One paragraph holds the algebra of the mean factor, 2% a toss, 1.5% a toss, the missing half a percent, $1 - f^2$, four pairs in ten tosses, and 4% as "most of the gap"; and 1.3 tells the pairs again, slower and better.
*Change:* stop after "The gambler in the middle grows by only 1.5% a toss."

**1.2-6.** The heading "The formula, for any coin and any stake". LONG, 1.
The formula for any $p$ and $f$ stands already in "In a long run, the average step settles down", so the heading announces old news; only $\mu$ is new.
*Change:* name it $\mu(f; p)$ where it first appears.

**1.2-7.** "the log of their multiple, so raise $e$ to it". WORD, 1.
"Multiple" is new here; so far it was "what has become of each dollar".
*Change:* use the old words.

**1.2-8.** "The lab draws the twenty gamblers of @fig-settle again". LOST, 1. **Wrong.**
They are other gamblers: after 12 tosses one line in the lab is still at the top, at +0.095, while the highest line in the figure is at about +0.06.
*Change:* "The lab draws twenty gamblers like those of @fig-settle".

### Page 1.3

**1.3-1.** "This rule is the **Kelly criterion**". LONG, 1.
It is bold, as if new, and "John Kelly, a scientist at Bell Labs, published the rule in 1956" stands word for word on 1.1.
*Change:* "This is the Kelly criterion of Part 1.1."

**1.3-2.** "Breiman's paper of 1961 shows how hard the gambler who follows it is to beat." LOST, 1.
The reader has to go back to find out who is hard to beat.
*Change:* "shows how hard it is to beat a gambler who follows it".

**1.3-3.** "The two balance when 57.5% of the tosses are heads." STEP, 1.
Nothing says where 57.5% comes from, and the paragraph does not need it, because 1.2 already said that the larger growth rate ends up far ahead.
*Change:* cut from "A head wins Kelly more" to "in the long run Kelly is ahead".

**1.3-4.** Lab, setting 4: "Do exercises 1 and 3 at the end of this page first". LOST, 1.
It sends the reader past two sections to the end of the page, and back.
*Change:* move the setting to the exercises.

**1.3-5.** The section "A stake changes what each count of heads is worth, and never the coin". LONG, 2.
After the lab the page has made its point; then 540 words tell for the fourth time (1.1 twice, 1.2 once) why the mean and the middle disagree. The key sentence, "The gambler in the middle reads that worth at the count that the coin usually gives", needs two readings.
*Change:* step 5, place 5.

### Page 1.4

**1.4-1.** "Which toss misses its mean by more". WORD, 1.
"Usually" is missing: the largest single miss, 0.9, belongs to the 90% coin, and the box answers "the fair coin".
*Change:* "Which toss usually misses its mean by more".

**1.4-2.** "the "give or take" is the distance from the top of that hill to either side". STEP, 2. **Wrong.**
On the figure that it points to, the hill runs from about 45 to 75 heads, so the distance from the top to either side looks like 15, and not 4.9.
*Change:* cut that half of the sentence; the next one (56 to 64 heads, 64% of the gamblers) says it rightly.

**1.4-3.** The section "A formula for how long growth needs". CROWDED, 2.
A second scale, a new letter $\sigma(f; p)$ and four displayed formulas, 560 words in all, stand before the one line that the reader will use, the bold rule at the end.
*Change:* step 5, place 4.

**1.4-4.** "There is a rule in these numbers." STEP, 2.
From one example ("here $\sigma$ is 0.02, and so is $f$") the paragraph goes through $2/f$ to $4/f^2$, and the reason sits in a footnote that points on to Part 2.2.
*Change:* step 5, place 4.

**1.4-5.** "With fewer heads you are behind." STEP, 1. **Wrong** by the page's own definition.
55 heads leave you with 0.99 of your start, so you are behind already, and the lab counts it so: its 0.18 after 100 tosses includes 55 heads (without them it would be 0.13).
*Change:* "With 55 heads or fewer you are behind."

**1.4-6.** Lab, setting 2: "Growth and luck are level after 43 tosses at 10%, and only after 423 at 30%." WHY, 1.
The best stake needed 97, so half of it gets there in less than half the time, and the reader asks why 20% is then the best; no sentence picks this up.
*Change:* move the 43 to 1.5, where it speaks for half of the best stake.

**1.4-7.** "the coin that lands heads 70% of the time, one last time". LOST, 1. **Wrong.**
Exercise 1 of 1.5 uses that coin again.
*Change:* cut "one last time".

### Page 1.5

**1.5-1.** "Does a smaller stake spare you such a fall? No, it only delays it." LOST, 1.
The next heading is "Half of the best stake makes the ride much calmer", which sounds like the opposite until the reader sees, from one word in italics, that there are two kinds of fall.
*Change:* name the two kinds in the two headings: a fall from the most that you held, and a fall below your start.

**1.5-2.** "**At half of the best stake**, it is at most $x^3$." STEP, 1.
The reader can use the cube but gets no hint of where it comes from, and "because the toss that takes you past the line usually takes you some way beyond it" does not tell them why the chance gets smaller.
*Change:* cut the because-clause.

**1.5-3.** "But if the chances were a guess, this is a good time to doubt the guess." STEP, 2. **Wrong** (disagrees with "It does not mean that the bet has gone wrong").
By the page's own count a fall by half comes in 99 games out of 100 on a coin that is as good as promised. I simulated 200,000 games of 100 tosses at a stake of 20%: the money fell by half in 98.9% of them on the 60% coin, in 99.9% on a 55% coin and in practically all on a fair coin. So the fall says next to nothing about the coin.
*Change:* cut the sentence. (What does tell is the share of heads so far.)

**1.5-4.** Rule 3: "or if you are not sure of the chances". WHY, 1.
A section earlier the page says "in a real bet you never know the chance $p$ exactly", so in every real bet the answer is half; the reader has to put the two together.
*Change:* move that sentence from the end of "Half of the best stake" into rule 3.

### Numbers checked and found right

- **1.1:** Kelly beaten in 30 and 13 games out of 100; both columns of the crowd table; 457, 81 and 462 gamblers; all six lines of the program, which I ran; 63 heads, and 31 in 100, 6 in 100 and fewer than one in a million; 178 tosses.
- **1.2:** the output of the program with seed 14, which I ran; both tables; 62% and "less than 1%"; 3.4 million dollars; every number in the three lab settings.
- **1.3:** the peak, the brink, 34 tosses, 57.5%, 70 and 94 games; the table of five tosses; 23,600, 0.93 and $4 \times 10^{-19}$ in the lab.
- **1.4:** 4.9 heads and 64%; 97, 9,997, 43 and 423 tosses; one in 77; 0.37, 0.18, 0.013, $9.2 \times 10^{-7}$, 0.065 and 0.16.
- **1.5:** the whole table of falls; 80, 99, 43 and 96 games out of 100; "about half of all games"; 0.68 and 0.33; 14%, 0.24 and 91%; 55% and 52.5%. I read the order of the 100 tosses off the lab picture and got the 22%, 52% and 5.7% of its deepest falls. Both ceilings, $x$ and $x^3$, hold for every coin with an edge.
- **Not checked:** the facts about the experiment and the history, and the counts for the twenty gamblers of 1.2 beyond what the figure shows.

## Step 2. The exercises

I did all 20 from the open text before I opened the answers. All my answers agree with the boxes.

| Exercise | My answer | Could this reader do it? |
|---|---|---|
| 1.1, no. 1 | 343 gamblers, \$8 each, \$2.74 on average | yes |
| 1.1, no. 2 | \$1.42 | yes |
| 1.1, no. 3 | \$2.14 on this coin, \$0.71 on ours | yes |
| 1.1, no. 4 | \$225, and about \$10,800 | yes, after scrolling up for the \$25 |
| 1.2, no. 1 | +0.0953 with chance 0.7, −0.1054 with chance 0.3; mean 0.0351 | yes |
| 1.2, no. 2 | \$33.5 | yes |
| 1.2, no. 3 | the average of the crowd; the middle grows by 7.9% a toss | yes |
| 1.2, no. 4 | 66% | yes |
| 1.3, no. 1 | 40% | yes |
| 1.3, no. 2 | \$2.28 | yes |
| 1.3, no. 3 | yes: the growth rate is −0.07, and 80% is twice the best stake | yes, in two ways |
| 1.3, no. 4 | 1.24 times; the lead grows without limit | yes |
| 1.3, no. 5 | no; it changes what 7 heads are worth | yes |
| 1.4, no. 1 | 70, give or take 4.6 | yes |
| 1.4, no. 2 | it multiplies it by 2.33 | yes |
| 1.4, no. 3 | 22 tosses; the rule says 25 | yes, but it is the hardest: the page works out $\sigma$ step by step for one coin only |
| 1.4, no. 4 | 2,500 tosses, about a year | yes |
| 1.5, no. 1 | at most 1/4, and at most 1/64 | yes |
| 1.5, no. 2 | ×0.6 against ×0.8; past the brink, so the money shrinks toward 0 | yes |
| 1.5, no. 3 | 0.0150 and 0.0201 on 60%, 0.0050 and −0.0001 on 55%; take 10% | yes |

**None was out of reach.** The only question that can be answered "wrongly" by a careful reader is the one in the text of 1.4 ("Which toss misses its mean by more"), for the reason given in 1.4-1.

## Step 3. New problems

**1. The 55% coin.** Bet 10% of your money. Growth is as big as luck after about 400 tosses.
- 1.3: "That average profit per dollar is your **edge**, and the rule for a bet at even money is: *stake your edge*." The edge is $0.55 - 0.45 = 0.10$.
- 1.4: "If you stake your edge, growth needs about 4 divided by the square of your edge until it is as big as luck." That is $4/0.1^2 = 400$. (The exact number is 397.)

**2. Down to one third.** At most 1/3 if you bet your edge, and at most $(1/3)^3 = 1/27$, about 4%, if you bet half of it.
- 1.5: "the chance of ever being down to the share $x$ is at most $x$", then "it is at most $x^3$", and "They hold for every coin with an edge, at even money."

**3. The friend at 30%.** They are wrong. The growth rate is $0.55 \log 1.3 + 0.45 \log 0.7 = 0.1443 - 0.1605 = -0.0162$, so the gambler in the middle loses about 1.6% a toss and holds 20 cents of each dollar after 100 tosses.
- 1.3: "Past the brink the growth rate is below 0, so with probability 1 your fortune shrinks toward nothing. The coin has not changed, and every toss still favours you."
- 1.5 gives it without a calculation: "before you reach twice your edge, the winning game has become a losing one". Twice the edge is 20%, and 30% is more.

**4. The advert.** Ask what the person in the middle of the 1,000 made, and whether those who lost everything are counted. Ask how deep the money fell on the way. Ask how many bets there were in that one year, because in a short game luck can do it.
- 1.5: "First ask what it does for the gambler in the middle of a long game, and never what it does on average, because a few lucky gamblers can make the average of a terrible plan look wonderful. Then ask how deep it falls on the way".
- 1.4: "With a small edge, growth takes a long time to show."
- The reader has to put the third question together alone, and can.

**5. Down to 40% of the most ever held.** Stake the same share of what is left. Do not raise it.
- 1.5: "Stake the same share of what is left. The coin does not know what you have lost." Also "A fall by half is part of a good bet. It does not mean that the bet has gone wrong." And "So never raise the stake to win back a loss."
- The words "as good as you were told" are needed here. Without them the last sentence of that paragraph (1.5-3) would send the reader the wrong way.

**6. Ten heads and ten tails at 20%.** They hold $1.2^{10} \times 0.8^{10} = 0.96^{10} = 0.66$ of their start, a third less, although they won as often as they lost. The order does not change that. It does change how deep they fall on the way: ten tails in a row leave 0.11 of what they held.
- 1.1: a gambler who throws $h$ heads in $n$ tosses turns every dollar into $(1 + f)^h (1 - f)^{n - h}$ dollars, "whichever tosses the heads came on".
- 1.5: "The number of heads settles where you end, but not how you get there."

**This reader could solve all six.**

## Step 4. Explain it back

Take a coin that lands heads 60% of the time, and you can bet on heads as often as you like, and win or lose what you bet. If everybody bets everything, the average goes through the roof, but only because of a few very lucky people; nearly everyone is broke, so look at the person in the middle of the crowd. Your money multiplies at every toss, so take logs, and then every stake has one number that says how fast the money grows in the long run. The best stake is your edge, the chance of heads less the chance of tails, so 20% here; past 39% you go broke in the long run although the coin is on your side, because every head with a tail costs you the stake squared. Growth needs time to beat luck, about 4 over the edge squared: 100 tosses here, 10,000 if the edge is 2%. Even the perfect stake cuts your money in half on the way. So bet half of your edge if you want it calmer, which keeps three quarters of the growth, and never bet more to win back a loss.

(What did not come back without looking: any of the four letters of 1.2, the word "distribution", $\sigma$, and the table of five tosses on 1.3. All of them stand in the places that I name below.)

## Step 5. The verdict

### The five places that most need work, worst first

1. **1.2, the section "One toss is enough to work out the growth rate"** (860 words; 1.2-3 to 1.2-5). It comes after the answer and has no question of its own.
   *Change:* cut it down to the table of one toss, the crowd of 1,000 under it and the plank. The general formula for $\mathbb{E}[X]$ can wait for 1.4, where the variance is the first to need it.
2. **1.1, the average of the crowd after 100 tosses** (1.1-5 to 1.1-7). Half of the first page's main claim, that the average grows and grows, fails when the reader runs the page's own program.
   *Change:* stop the crowd at ten tosses and \$6.19, and move "grows without limit" to the last section, where the mean counts every way that the tosses can land.
3. **1.2, the table of four letters** (1.2-2). The next three pages never use them in the open text.
   *Change:* move the table, with its two formulas, to the table of letters on 1.6.
4. **1.4, "A formula for how long growth needs"** (1.4-3 and 1.4-4). The one line that the reader will use comes last, behind the hardest paragraph.
   *Change:* cut the paragraph "There is a rule in these numbers", so that the bold rule follows the 51% coin directly: 97 is close to $4/0.2^2$, and 10,000 is $4/0.02^2$. The footnote, moved to the rule, keeps the reason.
5. **1.3, the section "A stake changes what each count of heads is worth, and never the coin"** (1.3-5). It is the fourth telling of the same story, after the page has peaked.
   *Change:* move it into the closed box under it, and keep only its line "A stake never changes the coin. It changes what each count of heads is worth."

Outside this list, three single sentences mislead, and each is quick to repair: the hill (1.4-2), the guess (1.5-3), and the gambler in the middle as one person (1.2-1).

### Page by page

| Page | What this reader remembers a week later | How long it felt | Clarity | Ease | Wish to go on |
|---|---|:--|:-:|:-:|:-:|
| 1.1 | Bet everything, and the average gets rich while nearly everyone goes broke; so watch the gambler in the middle | 25 minutes with the game; a little long, because it goes on after its own ending | 8 | 8 | 8 |
| 1.2 | Take logs, and multiplying becomes adding; then every stake has one number | 30 minutes, the longest; a third too long | 7 | 5 | 5 |
| 1.3 | A hill with its top at your edge; past 39% a good coin ruins you | 20 minutes; right up to the lab, then long | 8 | 8 | 8 |
| 1.4 | Growth adds up with $n$, luck only with $\sqrt{n}$: 100 tosses at an edge of 20%, 10,000 at 2% | 25 minutes; the first half quick, the formula section slow | 7 | 6 | 7 |
| 1.5 | Even the perfect stake loses half on the way; half of it keeps three quarters of the growth | 15 minutes; right | 9 | 8 | 9 |

### Where this reader is most likely to stop

On 1.2, at "What will its factor $V_k$ be? Nobody knows yet, because the coin decides it." The page promised one number, and the reader has it. What follows is the vocabulary of last year's probability course, with no new question in front of it, and the reward ("The best stake is the one with the largest growth rate") is still 1,300 words away.

### The two best moments

1. **1.3, the extra heads that pay for the pairs.** "In ten tosses the gambler in the middle throws six heads and four tails. That makes four pairs, and two heads are left over." With the two lines under it (a pair costs 4%, a pair costs 25%), this is where the reader sees why a good coin can ruin them.
2. **1.5, the fall from \$5.36 to \$1.19 at the best stake.** "They made no mistake: the stake was the best one at every toss." It makes the rest of the page, and its rules, worth reading.
