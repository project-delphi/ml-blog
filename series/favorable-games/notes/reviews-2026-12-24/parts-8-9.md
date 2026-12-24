# Report on Parts 8 and 9

Text in “ ” is quoted exactly from `page.md` (or `boxes.md`, where it says so). Replacements stand after an arrow.
The programs behind my own numbers are `scratch/p89_*.py`.

## In short

- The reader gets through both parts, and can say what they are about. The best pages are 8.4, 8.6, 9.2, 9.4 and 9.7. The hardest are 8.5 and 9.5, and the two tables of random variables on 8.7 and 9.8.
- 64 of the 66 exercises work from the open text without a stumble. Of the seven new problems five work, one gets only half an answer (no. 5), and one gets two different answers from two pages (no. 7).
- Six sentences are wrong or mislead, and all six are rules, headings or advice: the last bold rule of 8.2, the bars of 8.5, the nine years of 9.3, the "huge move" of 9.5 and 9.6, and rules 3 and 4 of 9.8. All can be repaired in place, most of them by a shorter sentence.

---

## Step 1. The audit

How bad: 1 a small bump, 2 the reader slows down and rereads, 3 the reader stops.

### 8.1

- **1 WORD** “The answer is one line, with two numbers in it.” The rule about the log-loss comes a whole page before the reader knows what a log-loss is, so “to the last digit” can't impress them yet.
- **2 STEP** “This works because the break-even chances of the three horses” Why does a sum of 1 bring the heap back whole? Missing: one dollar back costs 50 cents on Ada, 25 on Byte and 25 on Cobol, and together that is one dollar.
- **1 CROWDED** “where a dollar brings back only a dollar on average?” A second argument (the bet on Ada insures the bet on Byte) and a new growth rate, both in one bracket.
- **2 CROWDED** “We count in percent, because your money is multiplied from race to race and the growth rate is the mean of a log.” Percent, log and mean percent arrive in four sentences, and “For a small change the two are nearly the same” doesn't say which two. One sentence is enough before Ada: 2% more money adds 0.0198 to the log, so for small changes one percent is as good as 0.01 in the log.
- **1 LONG** “You have met the rule in a third place, too.” A third example for the same idea, from a page read days ago. Cut it.
- **1 SYMBOL** The lab's sliders are called λ₁ and λ₂. The open text never uses these letters.
- **1 PICTURE** The note under the lab says that the dotted line is what the whole world produced in 2025. The only broken line that the reader sees is the one at 1 dollar. The same note stands under the labs of 8.3, 8.4, 8.6 (closed box) and 9.7.

### 8.2

- **1 SYMBOL** “The chance that a forecast q of UP gave to what happened.” In the program q is a forecast. A few lines later q is the chance of tails, and the forecast is called g.
- **2 STEP** “So one penalty is 0.678 on average, give or take 0.098.” Where does 0.098 come from, and why is it divided by √n? The page never says that a give-or-take is a standard deviation (exercise 6 suddenly uses that word), and the box “What you need from Parts 1.2, 2.1 and 8.1” has no reminder. This reader needs one.
- **2 LOST** “The closer two forecasts are, the more bets it takes to tell which of them is better.” The bullets above it say the opposite: the truth is farther from the Market than the 55% model is, and it needs more tosses. See S1.
- **2 LONG** “All of this was about the long run. A test is short, and there is luck in it.” The page has reached its rule, checked it and programmed it. Here a second page begins, about luck, with a dozen new numbers. [8.3 asks “Was it luck?” anyway.]
- **1 PICTURE** “far below the Market's dashed line” In the lab the two lines nearly touch (0.678 and 0.693, on an axis from 0.6 to 0.8).

### 8.3

- **2 STEP** “Then only about 4 of the 81 weeks would lose.” Nobody says how "10.4, give or take 6.5" turns into 4 weeks. Missing: a week loses if luck takes away more than 10.4, which is 1.6 give-or-takes. The bell curve gives that a chance of 5.4%, and 5.4% of 81 weeks are 4.
- **2 STEP** “You lost money in 42.1% of them.” The table has just said that this model is right in 87.5% of the bets. Right 87.5% of the time, and losing 42.1% of the time? Missing: you lose whenever you gave what happened a smaller chance than the Market did, even if you were right.
- **1 WORD** The lab says "If every step came from a bag" and "the bell curve, for a bag". The bag is explained only in the closed box.

### 8.4

- **1 WORD** “Right 90% of the time, you may say 99.9%, but not 99.99%” A heading that sounds like permission, over a table in which 99.9% earns nothing. See S15.

### 8.5

- **2 STEP** “So "too sure" shows in the bars as well.” The reader looks at the bars and sees that 100 trees, the good model, also puts most of its bets into the end groups, and more than the Market. See S6.
- **2 LOST** “That makes the true give-or-take a little smaller than this one, so the test leans towards luck.” No reason is given, nothing depends on it, and for these bets it is not even true (S7). Cut the bracket.
- **2 CROWDED** “Then two warnings come with the test.” Two warnings with four probabilities, and then a lab with eight more. One warning (a small miss needs a large group) and the lab are enough.
- **2 WHY** “In 1950 Glenn Brier proposed a way to score the weather forecasters” The reader already owns the score that is their money. Now come a second score, a formula, a footnote, a table and a comparison, to arrive at the advice to use the log-loss. The page carries five tools (the plot, the test of a dot, the calibration error, the Brier score, the comparison of four scores), and the reader came for one.

### 8.6

- **1 STEP** “That is better than *both*” How can an average beat both? The answer in the text is right, but abstract. The ten bets show it: the model alone ends with \$14.77, the Market's forecast leaves \$100, and the average of the two ends with \$385.

(In `page.md` the place of the first lab is not marked. I took `lab-0.png` to stand before “Try three things.”)

### 8.7

- **3 LOST** “As in Part 1, a distribution lists the values of a random variable with their chances” and the table after it: seven rows and about a dozen letters, most of them new to somebody who read only the open text. This reader jumps to the lab. Nothing in the four lab steps needs the table, apart from $V_k$, which step 1 explains.
- **1 LONG** “One line for each page so far.” Six lines, and four of them repeat the five points just above them.

### 8.1 to 9.7

- **1 LONG** “If you forget a letter, look in the table of letters of” Eight or nine links on every page, and the reader doesn't know in which part a letter was born. One table for all letters needs one link.

### 9.1

- **2 LOST** “In one stretch of five years out of four, stocks lost to the savings account” One reads "five years out of four", and starts again. → One in four stretches of five years lost to the savings account. (Also in the third sentence of the summary.)
- **1 WORD** “On most days stocks move much further than that, up or down.” The number is called the *usual* move, and four days out of five move less.
- **1 SYMBOL** “In the letters of this series, $f$ is the stake, $V_k$ is the factor of day $k$” $V_k$ and $Y_k$ don't come back in the open text before the table of 9.8. Move them into the closed box.
- **1 WORD** “The worst one turned \$1 into ×0.645.” Into 65 cents.

### 9.2

- **1 STEP** “The variance is the square of that, 0.0344” The square of the printed 18.6% is 0.0346. A reader with a calculator thinks that they have made a mistake. Add "(before rounding)".
- **1 STEP** “every stake below 540% ends ahead of the savings account in the long run” A few lines earlier the same brink was at 530%. See S12.
- **1 WHY** “days = pd.read_csv(” Where does a reader who wants to run this get the file? The answer is in a closed box of 9.8.

### 9.3

- **1 PICTURE** “But the decades that come out of it show you anything from −3% to 21%.” The bars in the figure run from −10% to 26%. That it is the middle 95% stands only in the footnote.
- **1 PICTURE** The lab has a switch "less when it is wild". Nobody says what it does before 9.6.
- **1 CROWDED** “What does such a rough guess cost you? Put the program to a test.” Draw seven years, ask, look up the answer on another hill, a hundred thousand times. It can be followed, but only slowly.

### 9.4

- **1 STEP** “In a single year, luck can easily multiply your money by 1.6, or divide it by 1.6.” Where from? (2.65 times 18.6% is 49%, and $e^{0.49}$ is 1.6.)
- **1 WORD** “In the lab three gamblers believe in the edge of the past, 9.3%.” One of them is called the doubter, and the holder asks nobody.

### 9.5

- **2 WORD** “So count every move in usual moves of the month before it.” From here on "huge" means large for its month. The reader goes on thinking of crashes, and so do the bold rule and 9.6. See S3.
- **2 WHY** “The average penalty is −3.207. (It can be below 0. Only the differences count.)” On 8.2 a penalty was the minus of the log of a chance, so it was never below 0. Now it is, without a reason, and nobody says whether 0.180 is much. The message (a week is too short, a year too long) needs two sentences and the picture.

### 9.6

- **1 STEP** “usual_move = days.extra.rolling(21).std().shift(1)” The program goes on from the program of 9.2 (`days`, `np`), and no sentence says so. Copied alone, it stops with an error.
- **1 PICTURE** “The lab opens with a stake of 135% on every day.” Text and tables have 132.5%, 67% and 0.118, the lab has 135%, 68% and 0.120. Half a sentence would do: the slider moves in steps of 5%.
- **2 CROWDED** “Every day keeps the stake that the follower really had on it.” The paragraph explains a new way to draw a past in six quick sentences, and here the reader asks: why keep the old stake? The result (one past in five) carries the point alone, and the way it was drawn can move into the closed box.

### 9.7

- **1 WORD** “So is Breiman's rule no good on Wall Street?” On Part 7.2 "Breiman's rule" was the bet to the nearest stepping stone. Here it is Kelly's stake.
- **1 WORD** “The *believer* does what the program says.” On 9.4 the believer staked 265% on every day, and the doubter 132.5%. Here the same names get a stake that changes every month.
- **2 STEP** “the calmer ride has its price” The table on this page shows no calmer ride than the holder's for a start in 2000: 64% against 55%. See S8.
- **1 LONG** “How many years would be enough, then?” A section and a lab stand between the verdict (one history is one game) and the answer that the reader has waited for since 9.1 (stay on the left side). It would be better after the answer.

### 9.8

- **2 STEP** “But that buys you a calmer ride, and not more money.” 9.6 has just said that nobody can tell. See S4.
- **2 WHY** “**Don't borrow.** With a stake of 100% you are on the left side of the hill for every edge above 3.44% a year.” What has become of "bet half", the title of 9.4? None of the five rules mentions it. See S5.
- **3 LOST** “One thing is new in this part: the numbers come from data.” and the table after it. Rows such as $252\,\overline{Y}_{2520}$ and $Y_k/R_k$ are a wall for this reader. They jump to the lab, and miss nothing there.
- **1 LONG** “Part 9 in seven lines” The same content for the third time, after the three sentences of every page and the five rules.

---

## Step 2. The exercises

I solved all 66 from the open text before I opened the answers, and compared the numbers by program. All printed numbers agree with mine.

**What this reader could not do, or only by guessing:**

- **8.5, no. 3**, “Which $g$ makes the mean smallest?” The reader finds the two values, their chances and the mean $p(1 - g)^2 + q g^2$. How to find the smallest value of such a formula stands nowhere in Part 8, and their calculus is rusty. A hint would do: "Write the mean as $pq$ plus a square."
- **8.2, no. 6**, “One of its penalties has the standard deviation 0.4151.” Can be done, but only if the reader guesses that the standard deviation is what the page called give or take.

**Answers that don't fit the question:**

- **8.6, no. 1** asks “As which chance of UP do you bet when your model says UP, and when it says DOWN?” For DOWN the answer gives the chance of DOWN, 0.39975. The chance of UP is 0.60025.
- **9.6, no. 5**, “And in every crash they lost less.” In this answer "they" is the follower with the steady gambler's ride, 179% on average. The table of the crashes is about the follower with 132.5%. See S19.

---

## Step 3. The new problems

1. **Three horses.** \$50, \$30 and \$20. “On every horse, bet the share of your money that is its chance.” (8.1) If the odds change, the split stays: “So the best split doesn't depend on the odds.” The odds decide “how much of the split is pocket money, and how much is a real bet” and how fast I grow, here $0.3 \log 1.5 + 0.2 \log 0.6 = 0.019$. Solved. (These odds hide a cut: 1/2 + 1/5 + 1/3 is 1.03. The question doesn't need it, because all the money must be bet.)
2. **Rain.** The Market thinks 1/4 = 25%. “So somebody who offers odds of 4 on Byte says: "I believe that Byte wins 25% of the races."” Rain: 0.40/0.25 = 1.6. Dry: 0.60/0.75 = 0.8. “Your money is multiplied by *your* chance for the winner, divided by the *Market's* chance for the winner.” (8.2) Solved.
3. **80% or 75%?** I can't say yet. “Ask for the log-loss, and not for how often the model is right.” (8.7) I ask for both log-losses on new bets, and for the Market's. Solved.
4. **Useless?** Not yet. “The model does know something that the Market doesn't know. It is only too sure of it.” I bet only a share, and let last year choose it. “And what if the best share of the past is 0%? Then don't bet with this model.” (8.6) Solved.
5. **The fund.** 0.06/0.09 = 67%: “On the stock market, the best stake is the edge divided by the variance.” (9.2) **Not sure of the 6%: only half solved.** From 9.4 I would take half, 33%: “If you bet half of Kelly's stake, you bet as if your edge were only half as large as in the past.” But the rules of 9.8, which are what I would look up, only say “Don't borrow.”, and that allows 100% of this fund, more than Kelly's own stake. No sentence says what to do when the best stake is already below 100%.
6. **Ten good years, 400%.** Don't believe it. “Don't take your edge from the past.” (9.8) Ten years have 2,520 days, and 2,520/40 = 63 tosses. “On the stock market, 40 days tell you as much about your edge as one toss of the 60% coin.” (9.3) Half of it doesn't save you either: “Half of a wild guess is still a wild guess.” (9.7) Solved.
7. **Twice as wild.** The follower halves the stake: “Twice as wild, half the stake.” **Richer in the end? Two pages, two answers.** 9.6: “Whether it also makes you richer, 34 years can't tell you.” 9.8: “But that buys you a calmer ride, and not more money.” I believe 9.6, because it shows me why.

---

## Step 4. The sceptic

### Important

**S1. 8.2, the last bold rule.** “The closer two forecasts are, the more bets it takes to tell which of them is better.”
On the page's own coin it is the other way round. The coin lands heads 60% of the time, and the Market says 50%:

| The model says | its distance from the Market | below the Market's log-loss after 100 tosses | 95% sure from |
|:-:|:-:|:-:|:-:|
| 51% | 1 point | in 97 games out of 100 | 75 tosses |
| 55% | 5 points | 94 | 125 tosses |
| 60%, the truth | 10 points | 82 | 281 tosses |

The closest pair is the quickest to tell apart. (The rule does hold if one of the two forecasts is the truth: 60% against 59% takes about 26,000 tosses.) The same slip is in the summary, “but a small difference takes many bets to show”, and in the closed box, “A model whose log-loss is close to the Market's needs many tosses before the chance leaves the middle.” (boxes.md)
→ **A gap between two log-losses shows only when it is larger than its give-or-take. That takes about 40 tosses for the model that says 55%, about 100 for the truth, and about 29,000 for the model that says 70%.**
→ In the summary: …, but it can take many bets before that shows.

**S2. 9.3, the nine years.** The heading “With less than nine years of the past, don't ask the program”, the bold rule “It takes about nine years of the past until the program does as well, on average, as the holder, who asks nobody.”, and the summary.
Nine years is right only if the true edge is the 9.3% of the bag, which is the number that this page says nobody can know. I let the same program (0% to 700%, steps of 5%) look at pasts from a market with the same usual move and another edge. It draws level with the holder after about 9 years if the edge is 9.3%, 16 if it is 8%, **52 if it is 6%**, and 235 if it is 4.65%, the half that 9.4 tells the reader to believe. (With 12% it is 3.) At 6% even all 34 years don't beat the holder: 0.064 against 0.068 a year. And the heading invites the wrong reverse: I have ten years, so I may ask. The figure on 9.7 seems to agree, because the believer is ahead from every January with nine years of the past or more.
→ Heading: With a short past, don't ask the program
→ **If the true edge is the 9.3% of the bag, the program needs about nine years of the past to do as well, on average, as the holder, who asks nobody. If it is 6%, it needs about fifty.**

**S3. 9.5 and 9.6, the huge move.** “It doesn't warn you of the rare huge move.” (bold on 9.5, also in its subtitle and summary, in the first box of 9.6, and in line 5 on 9.8.) Then 9.6: “On October 19, 1987, American stocks fell by 20.5% in a single day.”
"Huge" is counted in usual moves of the month before. So after the quietest months a move of 1.3% is huge, and the worst day of all 34 years is not: on March 16, 2020, stocks fell by 10.9%, but the month before had moved 4.3% a day, so that was 2.5 usual moves. The month *had* warned, and 9.6 says so itself: “On March 16, the worst day of all 34 years, it was down to 24%.” October 19, 1987 is no example either. Stocks had lost 10% in the three days before it, and the usual move of those 21 days was about 1.8%. The follower would have staked about 60%, not 478%, and lost about 12%, where the steady gambler loses 27%.
→ 9.5: **The month tells you how far tomorrow usually moves. But about four times a year a day moves more than three times as far.** (139 days in 34 years.)
→ 9.6: cut the sentence about 1987, and end with: With a stake of 478%, a fall of 5% takes 24% of your money in one day.
(Closing values for 1987: [282.70 on October 16](https://www.davemanuel.com/sp500-historical-data.php), and [a loss of 28.5% from October 14 to 19](https://insight.factset.com/factset-experts-look-back-at-the-crash-of-1987). The other days of that month are from memory.)

**S4. 9.8, rule 4.** “But that buys you a calmer ride, and not more money. In the test the careful doubter ended behind the holder from all 32 Januaries.”
This contradicts 9.6 (with the same ride 0.132 against 0.118 a year, and 34 years can't tell), 9.7 (“Once they ended a little richer, and once poorer.”) and line 6 on the same page. And the proof is about something else. The careful doubter and the holder differ in three things: the stake comes from the program, it can need a loan, and it follows the risk. To test the rule, compare the careful doubter with the doubter.
→ That buys you a calmer ride. Whether it also brings more money, 34 years can't tell: in the test the careful doubter once ended a little richer than the doubter, and once poorer.

**S5. 9.8, rule 3, and the five rules together.** “With a stake of 100% you are on the left side of the hill for every edge above 3.44% a year.”
True for this one fund. A reader takes home "don't borrow", and no rule says "bet half" any more, although it is the title of 9.4. The fund of problem 5 (edge 6%, usual move 30%) has a best stake of 67%. "Don't borrow" allows 100% there, one and a half times Kelly's stake, and on the right side for every edge below 9%. If the usual move is 40%, a stake of 100% falls behind the savings account by 2% a year.
→ 3. **Stake at most half of that, and never borrow.** For the stock market half of 270% is still more than 100%, so all your money in stocks is the limit. For a fund with a best stake of 67% the limit is 33%.

**S6. 8.5, the bars.** “So "too sure" shows in the bars as well.”
Measured in the figure: 100 trees put about 60% of their bets into the two end groups, more than the Market's 55%, and they are not too sure. A perfect forecaster would put all of them there. Later the page itself asks a forecaster “to name chances near 0% and 100%, and to be right about them”.
→ So the bars show how sure a forecaster is. Whether it is *too* sure, only the dots can tell you.

### Minor

**S7. 8.5.** “so the test leans towards luck” and “in about one group in twenty”. Both hold only for independent bets, and 8.3 has shown that these bets come in clusters. (Its answer 6: “A test that treats the bets as independent draws makes a model look safer than it is.”, boxes.md.) A forecaster who always says 14.5%, where the true chance is 9.5% or 19.5% in runs of 48 half-hours, is calibrated. The test accuses it in 15% of the groups of 1,251 bets, and with runs of 100 in 25%. (A miss of thirteen give-or-takes is still no luck.)
→ Cut the bracket, or: (This counts the bets as independent. They come in clusters, so the real give-or-take is larger, and a miss of two or three of them proves little.)

**S8. 9.7.** “The careful doubter ends behind the holder from every one of them: the calmer ride has its price.” From January 2000 the ride was rougher than the holder's, with a worst fall of 64% against 55%.
→ The careful doubter ends behind the holder from every one of them.

**S9. 9.5.** “A shorter look-back is mostly luck, and a longer one forgets that wild days come in groups.” In the lab, ten days have an average penalty of −3.17. That beats a year (−3.124), and it is not far from the month (−3.207).
→ **Look back a few weeks to forecast the risk. Five days can be calm by luck, and a year forgets that wild days come in groups. For the edge, no look-back is long enough.**

**S10. 9.5.** “After a quiet month, expect a little more risk than the month showed.” In the quietest tenth it was 0.58% after 0.41%, which is 40% more, and in the second tenth 20% more. For a stake that follows the month that is not a little.
→ **After a very quiet month, expect up to 1.4 times the risk that the month showed.**

**S11. 9.1.** “Five years in stocks were no safer than one.” That is right for how often stocks lost to savings, and wrong for how much. The lab steps just below have a worst year of ×0.526 and worst five years of ×0.645.
→ **Over five years stocks lost to the savings account even a little more often than over one.**

**S12. 9.2.** “If this edge is really yours, every stake below 540% ends ahead of the savings account in the long run, and 270% grows fastest.” In the figure on the same page the top is at 265%, and at 530% the hill is already below the savings account. The sentence is about the coin.
→ **On this coin, every stake below 540% ends ahead …**

**S13. 9.3.** “So a year is worth about six tosses.” That is the best case, because it uses the edge of the past. If the true edge is 6%, a year is worth 2.6 tosses, and if it is 3%, not even one. (The 500 tosses of a life on 9.7 shrink in the same way.) The honest sentence is also the stronger one.
→ **So even if the edge of the past is the true one, a year is worth only about six tosses.**

**S14. 8.2, heading.** “A short test cannot tell you whose forecast is better” Step 3 of the lab has a test of 100 tosses that is right in 0.9989 of the games.
→ Luck can hide for a long time whose forecast is better

**S15. 8.4, heading.** “Right 90% of the time, you may say 99.9%, but not 99.99%” At 99.9% you earn 0.0015 a bet and not 0.3681, and step 1 of the lab calls that little better than a fair coin.
→ Right 90% of the time? Say 90%. At 99.99% you go broke

**S16. 8.7, line 1.** “The odds decide only how fast you grow.” 8.1 says that they also decide how much of the split is a real bet.
→ The odds don't change the split. They decide how fast you grow, and how much of the split is a real bet.

**S17. 9.3.** “But the decades that come out of it show you anything from −3% to 21%.” The figure shows −10% to 26%.
→ But 95% of the decades that come out of it have an edge between −3% and 21%. (Then the footnote can go.)

**S18. 8.2, lab step 1.** “closes in on the line, far below the Market's dashed line” In the picture the two lines nearly touch.
→ … closes in on the line, until the Market's dashed line lies far outside the band.

**S19. 9.6, answer 5.** “And in every crash they lost less.” (boxes.md) The follower with larger stakes lost about 60% in 2000 to 2002, as much as the steady gambler. (My estimate, from the 47% and the 1.144% on the page. The lab gives a worst fall of 61% at a stake of 180%.)
→ And at the same average stake they lost less in every crash.

**S20. The note under five labs** (8.1, 8.3, 8.4, 8.6, 9.7), which says that the dotted line is what the whole world produced. The line that the reader sees is at 1, the start.
→ The dashed line at 1 is where you started.

### Tested, and true

"It charges more for being too sure than for being too careful" (no exception on a fine grid of coins and distances). Fewer than one in a million ahead with \$40, \$50, \$10 (exactly $8.9 \times 10^{-7}$). Half the bet is the average of the two forecasts. The brinks of 8.4 for 90%, 80% and 60%. The half and the quarter of the believed edge on 9.4. Luck alone makes edges as different as 16% and −1%: among four such periods in 24 histories out of 100. (Between two given decades it is only 4 in 100.) No stake beats the split by the chances, whatever the odds, if all the money must be bet.

---

## Step 5. The verdict

### Part 8

**To a friend, without looking.** You don't have to know the true chances to win. You only have to guess better than the Market, whose odds are guesses too. Put on every outcome the share that you believe is its chance. Then every bet multiplies your money by your chance for what happened over the Market's, and in the end the smaller log-loss wins. A model of trees beat a program like that on electricity prices, but when it was trained for too long it was still right more often than the Market and went broke, because it was far too sure. You see that on a plot whose dots don't follow the diagonal, and you cure it by betting half, which is the same as averaging your model with the Market.

**What most needs work, worst first**

1. **8.2, the end of “A short test cannot tell you whose forecast is better”.** The bold rule is wrong for the numbers above it. Replace it (S1), and cut the section to its first paragraph, the two bullets and the lab.
2. **8.5, five tools on one page.** Move the Brier score, from “In 1950 Glenn Brier proposed a way to score the weather forecasters” to the paragraph on the 337 bets, into a closed box. Keep the table of scores without its Brier column. Cut the bracket on luck, and correct the sentence on the bars (S6).
3. **8.3, right in 87.5% and losing in 42.1%.** Put one sentence into step 2 of the lab: You lose whenever you gave what happened a smaller chance than the Market did, even if you were right.
4. **8.7, the table of random variables.** Put it into a closed box, or behind the lab. The page then goes from the five points straight to the game.
5. **8.1, why the strange rule costs nothing.** Swap the sentence on the break-even chances for the price of a dollar: 50 cents on Ada, 25 on Byte, 25 on Cobol.

| Page | What the reader remembers a week later | Clarity | Ease | Wish to go on |
|:--|:--|:-:|:-:|:-:|
| 8.1 | Bet on every horse its chance. The odds don't change the split. | 8 | 8 | 8 |
| 8.2 | I needn't be right, only less wrong than the Market. | 8 | 6 | 7 |
| 8.3 | Right 86% of the time is easy, and a small gap in the log-loss is a fortune. | 8 | 7 | 9 |
| 8.4 | Nine right out of ten, and broke, because of one sure mistake. | 9 | 8 | 9 |
| 8.5 | Dots on the diagonal are good, and flatter is too sure. | 7 | 5 | 6 |
| 8.6 | Half the bet is the average with the Market, and it saves the spoiled model. | 9 | 8 | 8 |
| 8.7 | Bet what you believe, but listen to the Market. | 7 | 5 | 7 |

**Where the reader most likely stops.** On 8.5, between “How far?” and the Brier score. After the first plot they know how to see that a model is too sure. Then come a square root, an aside that they can't follow, two warnings, a lab about a single dot, and a second score that the page tells them not to bet on.

**The two best moments**

1. **8.4, the ten bets.** \$591, \$2,954, and then \$14.77, with the sentence “To be right, you only have to be on the right side of 50%. Your money also asks how sure you were.” It makes the log-loss something that one can feel.
2. **8.6, “That is the factor of somebody who says 65%!”** and the return of the sentence from 8.2, that betting the Market's chances is not betting at all. Two things that the reader knew become one.

### Part 9

**To a friend, without looking.** A day on the stock market is a toss with a tiny edge and a large move, and with a loan you can stake more than you own. The best stake is the edge divided by the variance, and for the last 34 years that would have been about 270%. But the past tells you nearly nothing about your edge, because a year is worth about six tosses, and so seven good years said 630%, and that ruined the one who believed it. The risk is easier: the last month tells you how wild tomorrow will be, and a stake that follows it makes the ride calmer, though nobody knows whether it makes you richer. You can't see the top of the hill, so stay on its left side, and don't borrow.

**What most needs work, worst first**

1. **9.3, the nine years.** Give the rule its condition, and take the number out of the heading (S2).
2. **9.5 and 9.6, the huge move, and 1987.** Replace the bold rule, and cut the sentence on 1987 (S3).
3. **9.8, rules 3 and 4.** Rule 4 contradicts 9.6 and proves it with the wrong pair. Rule 3 has lost the half. Replace both (S4, S5), and cut half a sentence on 9.7 (S8).
4. **9.5, “Why 21 days? The forecaster could look back over a week, or over a year.”** Move the penalties and their lab into the closed box, and leave two sentences: a week can be calm by luck, and a year mixes quiet months with wild ones.
5. **9.8, the table of random variables.** The same change as on 8.7.

| Page | What the reader remembers a week later | Clarity | Ease | Wish to go on |
|:--|:--|:-:|:-:|:-:|
| 9.1 | 630% was the best stake of the past, and it left 89 cents of \$1,000. | 8 | 8 | 9 |
| 9.2 | The best stake is the edge divided by the variance, about 270%. | 9 | 8 | 8 |
| 9.3 | A year is worth six tosses. | 8 | 7 | 8 |
| 9.4 | Half the stake costs a quarter of the growth, and survives a wrong belief. | 9 | 8 | 7 |
| 9.5 | The last month knows the risk, and nobody knows the edge. | 7 | 6 | 6 |
| 9.6 | Twice as wild, half the stake: calmer, perhaps not richer. | 8 | 7 | 7 |
| 9.7 | One history is one game. In the fog, stay on the left side. | 9 | 7 | 9 |
| 9.8 | Don't borrow. | 7 | 5 | 7 |

**Where the reader most likely stops.** On 9.5, at “Let us score every choice.” The message of the page is complete, the numbers below 0 mean nothing to them, and the answer to the question of Part 9 is still two pages away.

**The two best moments**

1. **The gambler of January 2000.** The opening of 9.1, and its answer on 9.3: “So the past had not even played you a nasty trick. It was as far off as it usually is.” The best use of a story in the two parts.
2. **9.7, the hill in thick fog**, up to “So if you have to be wrong, be wrong on the left side.” One picture carries the whole of Part 1 over to a world in which nobody knows the chances. (Close behind: “No, because these are not 32 games.”)
