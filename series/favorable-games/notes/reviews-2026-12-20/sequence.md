# Sequence review: Favorable Games, Parts 1.1 to 1.5, read in order

Reader played: second-year CS student, average maths marks, one probability course, rusty calculus.

Method. I read the five `page.md` files in order and opened every PNG in the five folders. I recomputed every number I could with `node -e` (binomial sums, growth rates, lab tiles, table cells, exercise answers). The exercise answers sit in the same file as the questions, so I had seen them by the time I worked the problems; I recomputed each from the pages' own rules and compared.

Severity: 1 = a small bump, 2 = the reader slows down and rereads, 3 = the reader stops understanding from here on.

One result up front: **I found no wrong number on any of the five pages.** Everything under "Errors" is a conflict of wording, placement, symbol or picture.

---

## Part 1.1: My Infinitely Wealthy Friend, the Market

### 1. The audit

| # | First words | Label | What is missing | Bad |
|---|---|---|---|:-:|
| 1 | "Part 1 states every rule with $p$ and $q$ first…" | WHY | A note on the author's method before the reader has seen one rule; it means nothing yet. | 1 |
| 2 | "The bet is a share of what you hold *now*… In Part 2 both will change." | CROWDED | "Both" has no clear owner (the coin and the fraction). | 1 |
| 3 | "The series has ten parts…" and "Part 1 comes in five short pages…" | WHY | About 150 words of series plan and page list sit between "Part 1 answers that question" and the first heading. The reader has read about 650 words and has no result yet. | 2 |
| 4 | "The last column divides the money in the room…" | CROWDED | Three ideas in one paragraph: the average multiplies by $2p$; "no stake does better than betting everything" (a claim about every stake, when only all-in has been worked); each dollar earns $p - q$. Nothing links $2p$ to $1 + (p - q)$. "Earns $p - q$ on average" uses a chance-weighted average one section before the mean is defined. | 2 |
| 5 | "Take one gambler who bets everything, and call the money…" through "Read $P(X = x)$ as…" | CROWDED | Four paragraphs bring in random variable, the capital-letter custom, distribution, $P(X = x)$, the small-letter custom, "chances add to 1", then mean, expected value, $\mathbb{E}$ and $\sum_x$. As a reminder it is just passable. The small-letter rule ("a number that we worked out from results that we have seen") has no example anywhere in pages 1.1 to 1.4. | 2 |
| 6 | "@fig-balance shows where the mean lies. Put a weight on a plank…" | CROWDED | The second half (ten tosses, weights 0.99395 and 0.00605) is a second example that the figure does not draw. | 1 |
| 7 | "This tells us who stands in the middle. Let 1,000 gamblers throw 100 tosses each." | STEP | The counts 457, 81 and 462 come from a formula that "Part 1.5 writes out". The reader takes all three on trust. | 1 |
| 8 | "The same holds on any coin. **The gambler in the middle throws a share $p$ of heads…**" | STEP | The page's most-used rule rests on one coin and one $n$, where $pn$ happens to be whole. "The same holds on any coin" is asserted. What happens at 25 tosses of a 70% coin? The caveat arrives as a footnote on page 1.2. | 2 |
| 9 | Heading "The gambler in the middle throws heads as often as the coin lands heads, and on our coin does best by staking 20%" | STEP | The section shows that 20% is the best of six stakes tried. The heading states it as the best stake. That is proved on page 1.3. | 1 |
| 10 | "It follows 100 gamblers through 500 tosses…" | LOST | The program used 100 tosses and printed $7.49 at 20%. The lab uses 500 and shows ×23,571. Nothing points out that the number of tosses changed. The lab also says "fortune" where the page has said "money". | 1 |
| 11 | "Try four settings, all at $p = 0.60$. The first tile is the expected fortune, which is the mean." | STEP | The page gave the mean only for betting everything ($2p$ a toss). For 10%, 20%, 40% and 95% the reader has no formula, so $5.9 \times 10^{37}$ is a number from nowhere. The mean factor $1 + (p - q)f$ arrives on page 1.2, and its $n$th power only in a closed box on page 1.4. | 2 |
| 12 | "3. **Stake 20%.** … No other stake on the slider does as much for them." | STEP | Asserted. To check it the reader would have to try every slider position. | 1 |
| 13 | "Next comes Part 1.2… (Later parts point to the lab that plays the rows of Part 1's table. It is in Part 1.5.)" | WHY | A note for someone arriving from another part. This reader has not met "Part 1's table" and cannot parse the sentence. | 2 |
| 14 | Picture `lab-0-far.png` | LOST | The note "lower paths run off the bottom" is printed under the lines and cannot be read. | 1 |

### 2. The exercise

- Q1: $1000 \times 0.7^3 = 343$ gamblers, $8 each, $2,744 in the room, $2.74 each. Agrees.
- Q2: $8 with chance 0.343, $0 with chance 0.657, mean 2.744. Agrees.
- Q3: 7 heads and 3 tails, $1.1^7 \times 0.9^3 = 1.42$. Agrees.

The page equips the reader for all three. Q3 works only because $0.7 \times 10$ is a whole number, and the reader is not told that this matters. The in-page check ("Try it for two tosses") is also right.

### 3. The joints

- Opening: no page before it. The setup is clear but long (see audit 3).
- No "What you need" box, correctly.
- The three sentences match the page. Sentence 3 says "some stake between nothing and everything is best", which is what the page showed. It is more careful than the heading in audit 9.
- Cover: 1,000 gamblers who bet everything, counts falling and average rising. It shows the claim. It is the same chart as Figure 1, so the reader meets one picture twice within a screen or two.

### 4. Errors

- No wrong number. Checked: $1.2^{10} = 6.19$; $0.6^{10} = 0.00605$; $0.6^{100} = 6.5 \times 10^{-23}$; binomial 457 / 81 / 462; $1.1^{60} \times 0.9^{40} = 4.50$; all six program lines; the dollar labels under Figure 3; the four lab settings ($5.9 \times 10^{37}$, $6.4 \times 10^{-174}$, 1,846, 23,600, 0.29).
- Heading against section: see audit 9.
- Promise not kept inside Part 1: "So there is a best stake, and there is a brink… To find both for any coin… That is the work of the next two pages." The page list says the same ("find the best stake, and the stake at which a good bet turns bad"). Page 1.3 finds the best stake for any coin. For the brink it gives a definition and one number, 0.389, and sends the method to Part 2.
- The closing parenthesis about "the lab that plays the rows of Part 1's table" is a redirect notice printed as body text.

### 5. Time

About 40 to 45 minutes, not 30. This is the longest page: three figures, three tables, an embedded quiz, a program, a lab with four settings, and a three-part exercise. It drags in the preamble before the first heading and in the second plank example. It rushes at the page's key rule (audit 8) and at the binomial counts.

---

## Part 1.2: One Number for Every Stake

### 1. The audit

| # | First words | Label | What is missing | Bad |
|---|---|---|---|:-:|
| 1 | "That is the gambler in the middle. What about everyone else? There is a famous law…" | CROWDED | Four moves in five short sentences: everyone else; a law to come later; the law is about averages; money multiplies; logs fix it. | 1 |
| 2 | "Let's name the columns. The whole series uses these five letters." (table) | CROWDED, SYMBOL | Five letters at once. $Z_n$ is "the column Money again" and never differs from $S_n$ anywhere in Part 1, so the reader cannot see what it is for. Why some letters carry $k$ and others $n$ is not said here; it is said in a closed box at the end of page 1.5. | 2 |
| 3 | "Think of the last column of @tbl-logs as a staircase." | WORD | "Step" becomes a third name for one thing (log of the factor, log factor, step). "Average step" is a second name for $\overline{W}_n$. "Total of the logs", "the total" and "total growth" are three names for $L_n$. | 1 |
| 4 | Program `random.seed(14)` | STEP | `random` is not imported on this page. The import is on page 1.1. A student who pastes this cell gets a NameError. | 1 |
| 5 | "The share of heads jumps about at first… The **law of large numbers** says…" | CROWDED | The law, its use on the steps, and the growth-rate formula all arrive in one paragraph. It holds together, but it is the page's main step and it gets the least room. | 1 |
| 6 | "The first row of the table shows why the two differ, and why the average and the gambler in the middle part ways." | STEP | The paragraph promises "why" and then computes the mean factor. The hard step, "A coin does not know how rich its gambler is. So in a big crowd 60% of the money in the room grows…", is one line. | 2 |
| 7 | "The gambler in the middle grows by only 1.5% a toss. The missing half a percent…" | STEP | The gap is quoted per toss (half a percent) and the cost of the pairs per ten tosses (4%). The reader has to turn 2% against 1.5% a toss into 21.9% against 16.2% per ten before "most of the gap" can be checked. | 2 |
| 8 | "The letter $\mu$ is the Greek m… The number in the brackets is called the *argument*" | REPEAT | A CS student knows what an argument is. | 1 |
| 9 | "What does it say about you? With probability 1 your own average step…" and the three bullets | CROWDED | Three conclusions and the thesis of page 1.3 arrive in the last 120 words. The third bullet (two gamblers on the same tosses) is a new argument in one clause. "Best" changes meaning quietly: on 1.1 it was best for the gambler in the middle, here it is the largest growth rate, for you. | 2 |

### 2. The exercise

- Q1: $0.7 \log 1.1 + 0.3 \log 0.9 = 0.0667 - 0.0316 = 0.0351$. Agrees.
- Q2: $e^{100 \times 0.03511} = 33.5$. Agrees. With the rounded 0.0351 the reader gets 33.4, which the answer foresees.
- Q3: the average of a large crowd grows by 20% a toss; $\mu(0.5) = 0.0759$, so the gambler in the middle gains 7.9% a toss. Agrees.

The page equips the reader for all three. Q3 is the only exercise in Part 1 that is not "the same sum on the 70% coin", and it is the best one.

### 3. The joints

- The opening ties to 1.1 (six stakes, 20% best, 40% loses) and states the new question.
- Box: all three items are used. Used and not in the box: "with probability 1" (defined on 1.1), and `import random`.
- The three sentences match the page.
- Cover: twenty gamblers' average steps settling on the growth rate. It shows the claim. It is Figure 1 again.

### 4. Errors

- No wrong number. Checked: 1.1623 and its tenth root 1.0152; every cell of the log table; the five printed lines of the 100,000-toss program; 0.01504; $\log 1.02 = 0.0198$; $e^{15.04}$ = 3.4 million; "eight of the twenty have lost money" after ten tosses (7.3 expected).
- The program cell cannot run alone (audit 4).
- A trap, not an error: "the average fortune grows by 2% a toss" here is the mean at a stake of 10%. Page 1.4's subtitle says "At the best stake your money grows by 2% a toss", which is the gambler in the middle at 20%. Same figure, different quantity and different stake.

### 5. Time

About 30 to 35 minutes. It drags at the naming table and the three lines after it. It rushes in "One toss is enough" (audit 6 and 7) and in the last 120 words (audit 9).

---

## Part 1.3: Stake Your Edge

### 1. The audit

| # | First words | Label | What is missing | Bad |
|---|---|---|---|:-:|
| 1 | Box "What you need from Parts 1.1 and 1.2" | REPEAT | The first two bullets are word for word those of page 1.2. | 1 |
| 2 | "The slope of $\log x$ is $1/x$…" | SYMBOL, STEP | The prime in $\mu'(f)$ is never said to mean "slope". That the slope of a sum is the sum of the slopes, with $p$ and $q$ carried along, is not said either. For rusty calculus that is two silent rules. | 1 |
| 3 | "The best stake is known as the **Kelly fraction**… No way of betting has more than a small chance of ending up far ahead… Parts 3 and 4 are about the proof." | WHY | A forward aside with a vague claim, placed between finding $f^*$ and using it. | 1 |
| 4 | "How fast does your money grow at the best stake?… Then $1 + f^* = 2p$" | STEP | $1 + p - q = 2p$ needs $q = 1 - p$ put in. One line is skipped. | 1 |
| 5 | "Follow the curve past its peak… We write it $f_c$… On our coin $f_c = 0.389$." | STEP, SYMBOL | No way to find 0.389 is given, and two paragraphs later it is sent to Part 2. This reader knows binary search and could find it in four lines of Python. The "c" is not explained. | 2 |
| 6 | "The lab lets you watch this happen. It is the lab of Part 1.1 with one more panel." | REPEAT | The paragraph is page 1.1's lab paragraph again, nearly word for word. Setting 1 is 1.1's setting 3 with the same numbers (23,600; two of the hundred). | 2 |
| 7 | "Try three settings, all at $p = 0.60$." and "Now go through the three settings again and watch the tile for the expected fortune." | WHY | The three settings teach page 1.1's lesson again (the mean goes up, the middle goes down). Nothing asks the reader to use the new panel or the $p$ slider, which is where this page's own claims (the peak at $p - q$, the brink) could be watched. | 2 |
| 8 | "At 20% one lucky gambler of the hundred does finish above the mean. At 39%…" | CROWDED | Three comparisons in three sentences. | 1 |

### 2. The exercise

- Q1: $0.7 - 0.3 = 0.4$. Agrees.
- Q2: $1.4^7 \times 0.6^3 = 2.28$. Agrees.
- Q3: $\mu(0.8) = 0.41 - 0.48 = -0.07$, below 0, so yes. $1.8^7 \times 0.2^3 = 0.49$. Agrees.

Equipped for all three. Nothing in the exercise asks the reader to find a brink, which fits what the page gave them.

### 3. The joints

- The opening ties to 1.2 and turns the question into "where is the top?".
- Box: all three items are used. Used and not in the box: the rule "growth rate below 0 means the fortune shrinks toward 0" (the brink section rests on it), and "the middle fortune is $S_0 e^{n\mu(f)}$" (the doubling time rests on it).
- The three sentences match the page.
- Cover: the hill with its peak at 20% and the shaded region past 39%. It shows the claim. It says "bet" where the page says "stake", and it is Figure 1 again.

### 4. Errors

- No wrong number. Checked: $\mu(0.2) = 0.0201$; 34 tosses to double; 0.0150 and 0.0147; $\mu(0.389) \approx 0$; $1.5^6 \times 0.5^4 = 0.71$; lab values 0.93 and $4 \times 10^{-19}$; expected-fortune tiles $3 \times 10^8$, $2 \times 10^{16}$, $4 \times 10^{24}$; in the far picture, $f^* = 0.50$, brink 0.839 and $-0.2481$ at $p = 0.75$.
- Headings agree with their sections.
- The brink is not "found" (see 1.1, Errors).
- Picture: in `lab-0-far.png` the note "lower paths run off the bottom" is again unreadable under the lines.

### 5. Time

About 20 to 25 minutes with the lab. This is the only page that fits its half hour with room to spare. It rushes at the brink value. It drags only in the lab paragraph that repeats page 1.1.

---

## Part 1.4: Growth Beats Luck, but It Takes Time

### 1. The audit

| # | First words | Label | What is missing | Bad |
|---|---|---|---|:-:|
| 1 | Box "What you need from Parts 1.1 to 1.3" | REPEAT | Six bullets, about 330 words. Three are word for word for the third time. A reader who has learned to skip the box misses the two new ones. | 2 |
| 2 | "What is the usual size of the miss? The mean of the misses can't tell us…" | CROWDED | Variance, squared units, standard deviation, and both general formulas in one paragraph. $\mathbb{E}[(X - \mathbb{E}[X])^2]$ puts a mean inside a mean and is not read out until the next paragraph. | 2 |
| 3 | "For a coin that lands heads with chance $p$, the misses are $q$ and $-p$, and the sum gives…" | STEP | "The sum" has nothing to refer to (it is the mean of the squared misses). The letters come before the 0.16 and 0.36 that the table has just shown. | 1 |
| 4 | "…In this series we also call the standard deviation the *usual distance*…" | WORD | One quantity now has the names standard deviation, usual distance, give or take, the miss, the spread and "the width of that hill". | 1 |
| 5 | "So in 100 tosses of our coin you throw 60 heads, give or take 5…" | STEP | "About 64% of the gamblers throw between 56 and 64 heads" is asserted. The page does no binomial sum. | 1 |
| 6 | "**The spread of a sum grows with the square root of $n$…** The rest of this section rests on that." | LOST | The section ends on that sentence. It is the rest of the page that rests on it. | 1 |
| 7 | "How likely is it that you are still behind after 500 tosses…? About 1.3%. A separate post…" | WHY | A number with no working and a link away. | 1 |
| 8 | "Those numbers are for one coin and one stake… The standard deviation takes one more rule." through the formula for $\sigma(f)$ | LOST | A detour through $W_k = \log(1 - f) + H_k \times [\dots]$ and a new stretch-and-shift rule. The section before had already put the same result in the reader's hands: luck is $\sqrt{npq}$ heads, and each head is worth $\log(1 + f) - \log(1 - f)$ in the log. The page never says that $\sigma(f)\sqrt{n}$ is that product. | 2 |
| 9 | "Now add up $n$ tosses. The log of your fortune moves by…" | CROWDED | Means add, variances add, the standard deviation $\sigma(f)\sqrt{n}$, and the "level" condition, in one paragraph. | 2 |
| 10 | "Divide both sides by $\sqrt{n}$ and by $\mu(f)$…" | STEP | $n / \sqrt{n} = \sqrt{n}$ is not shown. This reader will stop on it. | 1 |
| 11 | "Now try a coin that lands heads 51% of the time…" and its footnote | STEP | 0.0002 and 0.02 are given without working. The reason for the "4 over the edge squared" rule is a footnote with two approximations ($\log(1 + f) - \log(1 - f) \approx 2f$ and $\mu(f^*) \approx f^{*2}/2$) that this reader cannot derive. | 2 |
| 12 | "You can see it in the lab of Part 1.3…" | WHY | The reader must leave the page for a lab two pages back. | 1 |
| 13 | Closed box "Why we measure luck on the log of the fortune…" | CROWDED | Second moment, an unproved shortcut for the variance, the mean of a product of independent factors, and $S_n$ and $S_0$, which are not in the "What you need" box. All of it comes back on page 1.5. | 2 |
| 14 | "## What to do: stake your edge" | WHY | This section comes after "Part 1.4 in three sentences". It is the conclusion of all of Part 1, on page four of five. It defines "favorable", the title word of the series, for the first time. It uses the slope of $\mu$ at 0, which was a footnote on page 1.3. | 2 |

### 2. The exercise

- Q1: mean 70; variance 21; standard deviation 4.6. Agrees.
- Q2: $1.4 / 0.6 = 2.33$. Agrees.
- Q3: $\sigma = \sqrt{0.21} \times (\log 1.4 - \log 0.6) = 0.458 \times 0.847 = 0.388$; $(0.388/0.0823)^2 = 22$; the rule gives $4/0.16 = 25$. Agrees.

Equipped for all three. Q3 gives $\mu^*$ to the reader, which is kind. The in-page check (fair coin against 90% coin) is right.

### 3. The joints

- The opening ties to 1.3 (20%, doubling every 34 tosses) and "But you are not the gambler in the middle" is a clear new question.
- Box: all six items are used. Used and not in the box: "the mean is the balance point" (the plank of 1.1); $S_n$, $S_0$ and $V_k$ (closed box); the slope $p - q$ of $\mu$ at 0 (wrap-up); the figures 7.5 and 23,600, quoted without their sums.
- The three sentences match the body before them. They do not cover "What to do", which comes after them.
- Cover: the band around the middle gambler with the 97-toss mark. It shows the claim. It is Figure 1 again.

### 4. Errors

- No wrong number. Checked: 0.24 and 0.490; 60 and 4.9; 64% for 56 to 64 heads (64.2%); $1.5^5 = 7.6$; 0.99; $1.5^{11} = 86$; about 270; 1.3% behind after 500 tosses (1.30%); $\sigma = 0.1986$; 97 tosses (97.3); the 51% coin (9,997 tosses); 44 of 100 behind is plausible (41% to 45% expected); every cell of the moments table; $50.50 and $285; the two-toss variance 0.48.
- "The rest of this section rests on that" is wrong about its own section (audit 6).
- Page order: the last sentence says "The last page of Part 1 is Part 1.5", but this page already closes Part 1 ("Two things made this part easy… Part 2 gives up both"). Page 1.5 closes it a second time.
- The heading "After 100 tosses luck is as big as growth, and after 500 growth has won" is fair only if "luck" means one standard deviation. After 97 tosses about 16% of gamblers are still behind. The page says "level", which is right; "has won" in the heading is stronger than the 1.3% in the text.

### 5. Time

About 45 minutes, and the hardest page. It is two sittings in one: a refresher on variance and the rules for sums, then growth against luck with a formula. It drags in the box at the top, in the second closed box, and in the wrap-up after the summary. It rushes in "A formula for how long growth needs", where stretch-and-shift, $\sigma(f)$, the level condition and the small-edge rule go by in about 450 words.

---

## Part 1.5: Press Play

### 1. The audit

| # | First words | Label | What is missing | Bad |
|---|---|---|---|:-:|
| 1 | "Nothing here is new." | STEP | It is not true (see Errors). A reader who trusts it will think they have forgotten things they were never told. | 2 |
| 2 | Box "The random variables of this part, and how each one is distributed" | LOST | A table of 7 rows by 4 columns of formulas, a formula under it, and six bullets, about 700 words inside one box. There is no order to read it in. | 2 |
| 3 | "Three names come back from the text. $h$ is the number of heads." | SYMBOL | The number of heads never gets a capital letter; it is written $H_1 + \cdots + H_n$ six times. Its value $h$ is therefore not "the same letter written small" of anything, and it collides with $h_k$ (audit 8). | 2 |
| 4 | Table row "$V_k$, the factor of toss $k$": $4f^2pq$ and $2f\sqrt{pq}$ | STEP | Derived nowhere. Page 1.4's closed box had the numbers only. Bullet 4 ("stretched and shifted") is the reason, and it is not tied to these cells. | 1 |
| 5 | Table row "$\overline{W}_n$, the average step after $n$ tosses": $\sigma(f)^2/n$ and $\sigma(f)/\sqrt{n}$ | STEP | A new result. Page 1.4 worked the sum only. It is the size of the "closes in on" of page 1.2, the one fact that would tie 1.2 to 1.4, and it lives in a table cell and one lab step. | 2 |
| 6 | Bullet "**The tosses are independent, and they all have the same distribution.**" | WHY | "The fortunes are *not* independent" is new and is used for nothing. | 1 |
| 7 | Bullet "**The variance of the fortune comes from the mean of the squared factor.**" | REPEAT | Page 1.4's closed box again, under another name ("second moment" there). | 1 |
| 8 | "**Your game** is the value that the random variable took in your game. These are the small letters of this part: $h_k$, $v_k$, $w_k$ and so on." | SYMBOL | These letters appear nowhere on pages 1.1 to 1.4, and nowhere in the lab, whose rows carry capitals and a column "its value now". Step 1 then uses them. | 2 |
| 9 | "You choose two things. *Play moves* says what the Play button changes…" | LOST | The controls are described before the reader sees them. The lab has four sliders, a three-way switch, two picture modes, six tiles, a table of 7 rows by 6 columns and a caption of about 190 words. | 2 |
| 10 | "1. **Press *One step* five times.**" | LOST | In `play-5.png` the picture shows nothing after five tosses, because its axis is fixed for 500. The reader must find the change in the table alone. | 1 |
| 11 | "5. **Let Play move the stake.**… Your own green dots make a lower hill with its top at 16%: you threw 58 heads…" | STEP | Why 58 heads put the top at 16% ($0.58 - 0.42$) is left to the reader. | 1 |
| 12 | "One picture is left… The surface is the mean of the total growth… it gets $n$ times as high as the tosses go by." | LOST, WHY | The sentence does not parse at first reading. This is a third drawing of the same hill. No picture of it is in the folder, so I could not check it. | 1 |
| 13 | "Averages. Flatter. Watch. The. Middle. Stake. Your. Edge. Never. Double. It." | LOST | It reads as a rendering fault. | 1 |
| 14 | Closed box "Every letter so far, in one table" | WHY | The glossary sits at the end of the last page. The letters pile up on pages 1.2 and 1.4. $h$, $n$, $k$ and $\mu'$ are not in the table. The column "On the 60% coin" holds entries that are not about that coin ("$n\,\mu(f)$ on average", "$1 + f$ or $1 - f$"). | 2 |

### 2. The exercise

There is none. The page has no "Try it yourself" box and no closed answers. The six lab steps stand in for it, but each step tells the reader what they will see before they look, so nothing is tested. This is the one page where the reader is never asked to produce a number.

I checked the six steps as if they were answers. All agree: mean 3 and variance 1.2 after five tosses; 0.0079 and 0.000395; 3.95 and 19.7; 10.07 give or take 4.44; $3.3 \times 10^8$; $79,551 is exactly 303 heads in 500; a top at 16% for 58 heads; below $1 from a stake of 32% on for 58 heads.

### 3. The joints

- The opening ties back ("Part 1 is done. Its four pages brought in seven random variables") and lists where each row came from. Two attributions are loose: the mean of the fortune at a general stake is from 1.2 and from 1.4's closed box, not from 1.1; the variance of the fortune is from that closed box and is not listed.
- No "What you need" box. No "Part 1.5 in three sentences"; in its place "Part 1 in five lines", whose fifth line ("Seven random variables carry all of this, and the table on this page holds them") says nothing.
- Cover: titled "Part 1 in one table: seven random variables, one coin", and it draws one of the seven (the number of heads). It shows neither a table nor a lab. Its colours are the reverse of page 1.1's Figure 3: there the amber bar was the middle of the crowd, here amber is everything outside 56 to 64.

### 4. Errors

- No wrong number. Checked: all 28 cells of the table; binom(100, 60, 0.6) = 0.081; 82 in 100 below the mean (82.05%); about 81,000 (80,972); every cell of the lab tables in `play-5.png`, `play-sweep.png` and `lab-0-far.png` against the formulas.
- "Nothing here is new" conflicts with the page. New here: the binomial formula written out (promised by 1.1, so known to be new); $\sim$ and Bernoulli($p$) as a distribution name; "the fortunes are not independent"; the formulas $4f^2pq$ and $2f\sqrt{pq}$; the variance and standard deviation of the average step; "82 gamblers in 100 end below the mean"; the lower hill of your own coins with its top at your own share of heads; the small letters $h_k$, $v_k$, $w_k$.
- Sentence against picture: "These are the small letters of this part: $h_k$, $v_k$, $w_k$" — the lab shows no small letters.
- Sentence against picture, which I could not settle: the page says Play moves a slider "from the left end of its range to the right". In `play-sweep.png` the axis runs from 0.40 to 0.80 and the dots begin at 0.60. Either Play starts from where the slider stood, or the shot was taken another way.
- Picture: in `lab-0-far.png` the mean line leaves the bottom of the picture near toss 380, and the note says 52 of the hundred are below the cut. The picture is fitted to the lucky few and cuts off the half of the crowd that Part 1 tells the reader to watch. The note "the picture is cut off at the bottom" is printed under the lines.
- Symbol with two meanings: $h$ is the number of heads, and $h_k$ is the value of one toss.
- Page 1.4's figure draws the fortune on a log scale with a band. This lab's caption says "A fortune is drawn on a log scale, without a band." Neither page says why they differ.

### 5. Time

About 40 minutes if the reader does all six steps and the 3D picture; about 15 if they skim the table and press Play twice. It drags in the six bullets under the table. It rushes in the two paragraphs that explain the controls. There is no moment at which the reader has to think before being told.

---

## The five pages together

### 6. Part 1, told to a friend

A coin lands heads 60% of the time and a friend pays even money on any bet. If you bet everything each time, the average of a big crowd gets rich, because a tiny handful win everything, but you personally go broke for certain, so you should watch the gambler in the middle of the crowd and not the average. Because your money is multiplied at each toss, you take logs so that it adds up, and then each stake has one number, its growth rate: $p \log(1 + f) + q \log(1 - f)$, the average log step, which your own average step closes in on in a long game. That growth rate is a hill in the stake. Its top is at your edge, $p - q$, which is 20% on this coin, and a bit under twice that (39%) it drops below zero, so staking too much on a winning coin ruins you. Even at the best stake one toss is nearly all luck: growth adds up in proportion to the number of tosses and luck only in proportion to its square root, so it takes about 100 tosses before growth is as big as one standard deviation of luck, and far longer for a small edge. So stake your edge, never double it, and judge a plan by the middle gambler and not by the mean.

I could tell it back. I could not tell back the formula for $\sigma(f)$, the small-edge rule, or anything from the table on page 1.5.

### 7. The format

**What the cutting gained.**

- Each of pages 1.1 to 1.3 has one question and ends on an answer. 1.3 is the model: one hill, one top, one brink, 20 minutes.
- The opening sentence of each page ("ended with a program that tried six stakes", "gave every stake one number", "found the best stake") does its job. I always knew why the page existed.
- One 70% coin runs through all four exercises, so the reader builds a second worked example of their own.
- The three sentences are honest summaries on all four pages that have them.

**What it cost.**

- Length. By raw word count the five files come to about 15,000 words, against the 9,000 the brief gives for the single post. The counts are not like for like (mine include code, markup and TeX). But the growth is visible: three boxes, five openings, four summaries, four exercise sets, a lab paragraph printed twice, and a recap page.
- Time. My estimates are 40 to 45, 30 to 35, 20 to 25, 45 and 40 minutes: about three hours against a plan of two and a half. Only 1.3 fits its half hour.

**Repeated too often.**

- The first two bullets of the "What you need" box (the game; the gambler in the middle) appear word for word on 1.2, 1.3 and 1.4. By 1.4 the box is 330 words and the reader skips it.
- "A large stake makes the mean large and the gamblers poor" is told about ten times: the crowd table on 1.1, the lab on 1.1, the mean factor on 1.2, exercise Q3 on 1.2, the lab on 1.3, the closed box on 1.4, the wrap-up on 1.4, bullet 6 on 1.5, lab steps 4 and 6 on 1.5, and the five lines. It is the theme, but by the lab on 1.3 it bores.
- The lab paragraph on 1.3 is the one on 1.1. The 20% setting (23,600; two of the hundred) is on 1.1, on 1.3 and in the body of 1.4.
- "Stake your edge" is concluded on 1.3, again in 1.4's wrap-up, again in 1.5's five lines and again in its last line.
- Each cover on 1.1 to 1.4 is that page's first figure again.

**Where a page leans on an earlier one without saying so.**

- 1.2's program needs 1.1's `import random`.
- 1.3's brink section needs "growth rate below 0 means the fortune shrinks toward 0", and its doubling time needs "the middle fortune is $S_0 e^{n\mu(f)}$". Neither is in its box.
- 1.4 leans on the plank of 1.1 ("that is what makes the mean the balance point"), on $S_n$, $S_0$ and $V_k$, on a footnote of 1.3 (the slope of $\mu$ at 0), and on 1.3's lab.
- 1.5's last table row leans on a closed, optional box of 1.4.
- The only list of letters is at the end of 1.5. On the single long post it was one scroll away. Now it is three pages away from 1.2, where five letters arrive at once.

**Ideas split across pages in a way that hurts.**

- The mean of the fortune. $(2p)^n$ for all-in on 1.1; the mean factor $1 + (p - q)f$ on 1.2; its $n$th power only in a closed box on 1.4 and in the table on 1.5. Yet the lab on 1.1 shows that mean as its first tile for any stake.
- The law of large numbers. Words on 1.2 ("closes in on"); the tool that measures it on 1.4 (variances add); its size, $\sigma(f)/\sqrt{n}$, only in a table cell and one lab step on 1.5. No sentence on any page joins the three.
- The brink. Hinted on 1.1, defined on 1.3, found in Part 2. Page 1.1 promises it within "the next two pages".
- "The gambler in the middle throws a share $p$ of heads". Asserted on 1.1 from one example; its caveat is a footnote on 1.2.
- Why luck is measured on the log. A closed box on 1.4, then bullets 5 and 6 on 1.5.
- The end of Part 1. The conclusion ("What to do") is on 1.4; the summary ("Part 1 in five lines") and the farewell are on 1.5.

**Order.** 1.1, 1.2, 1.3 are in the right order, and 1.4 belongs after them. The fault is at the end. Part 1 concludes on 1.4, and 1.5 then opens with "Part 1 is done", so the last page announces itself as optional. A reader with the answer in hand has no reason to click.

**The lab page at the end.** As it stands it is not a good idea, for three reasons.

1. Its table is a reference, and a reference is wanted while reading 1.2 and 1.4, not afterwards.
2. Its lab asks nothing. The six steps say what will be seen. A half-hour sitting in which the reader never has to produce a number is the one this reader skips.
3. Its lab re-teaches what the labs on 1.1 and 1.3 already taught, through controls five times as complicated.

What I would do, without adding material: keep 1.5, but make its six steps the exercise (ask first, closed answer after); move "What to do" and the definition of "favorable" from 1.4 to the end of 1.5, so that the conclusion, the five lines and the farewell are on one page and the last page has a reason to exist; and put the closed letter box, or a link to it, inside every "What you need" box.

### 8. Verdict

**The five places that most need work, worst first.**

1. **Page 1.4 is two sittings and ends in the wrong place.** Cut three things. (a) Drop the stretch-and-shift route to $\sigma(f)$. The section before already has it: luck is $\sqrt{npq}$ heads, each worth $\log(1 + f) - \log(1 - f)$ in the log, so luck moves the log by their product, and you can name that product $\sigma(f)\sqrt{n}$. That removes the equation for $W_k$, one new rule and about 150 words from the hardest stretch of Part 1. (b) Delete the closed box "Why we measure luck on the log"; page 1.5's bullets 5 and 6 say it. (c) Move "What to do" to page 1.5. Then fix "The rest of this section" and cut the box at the top to its two new bullets.

2. **Page 1.5 tests nothing and says "Nothing here is new" while bringing in eight new things.** Turn the six steps into questions with closed answers ("Before you press Play: will the variance of the average step grow or shrink? By how much from toss 5 to toss 100?"). Delete "Nothing here is new". Delete the sentence about $h_k$, $v_k$, $w_k$ and say "the green column". Cut bullet 3 (independence of fortunes) and the 3D picture's paragraph, or make the 3D picture one optional line. Give the number of heads a letter or stop calling $h$ a name that "comes back".

3. **Page 1.1 carries too much before and after its argument.** Move the ten-part series plan off the page and shrink the five-page list to one line. Cut the plank's second example (ten tosses). Cut the lab to two settings, 95% and 40%, since 1.3's lab plays 20% again; or keep four and drop the expected-fortune tile until the reader has its formula. Delete the parenthesis about "the lab that plays the rows of Part 1's table". Soften the heading to "…and of six stakes does best at 20%". Move the footnote "when $pn$ is a whole number" from 1.2 to the sentence on 1.1 that states the rule.

4. **The letters.** On 1.2, drop $Z_n$ from Part 1: with $S_0 = 1$ it is $S_n$ on every page, and $L_n = \log(S_n / S_0)$ needs no extra letter. That makes four letters, not five. Say in the same place that $k$ is one toss and $n$ is the number so far. Settle on one word for $W_k$ after the staircase is introduced. Link the letter box from every page.

5. **The "What you need" box and the lab on 1.3 repeat what is known and leave out what is used.** Make the box one line for what has not changed ("The game and the gambler in the middle, as before") plus only the facts new since the page before, written as the formulas the page will use: on 1.3 that is $\mu(f)$, the sign rule, and $e^{n\mu(f)}$. On 1.3, replace the three lab settings, which replay 1.1's lesson, with settings that use the new panel: move $p$ to 0.70 and read where the top and the brink now sit. That checks the reader's own exercise answers, shows the peak at $p - q$ on a second coin, and goes some way to keeping 1.1's promise about finding the brink. Add `import random` to 1.2's program.

**Ratings for this reader, 1 to 10.**

| Page | Clarity of the ideas | Ease of reading | Wish to read the next page |
|---|:-:|:-:|:-:|
| 1.1 | 7 | 6 | 8 |
| 1.2 | 7 | 6 | 7 |
| 1.3 | 8 | 8 | 7 |
| 1.4 | 6 | 4 | 5 |
| 1.5 | 5 | 4 | 5 (to read Part 2) |
| Overall | 7 | 6 | 6 |

The format works for 1.1 to 1.3 and can be used for the other nine parts on that pattern: one question per page, a page the size of 1.3, a box that lists only what is new. It does not yet work for a page like 1.4, which was cut by length and not by idea, or for a closing lab page that asks nothing.
