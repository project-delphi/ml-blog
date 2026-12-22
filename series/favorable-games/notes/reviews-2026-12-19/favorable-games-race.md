# Review: Favorable Games, Part 6: The Race to $1,000,000

Read: `page.md` whole, `sheet.md`, all seven pictures. Scripts and their output are in
`reviews/favorable-games-race/work/` (`crowd.py`, `more.py`, `twothirds.py`, `fastest.py`, `extra.py`).
The folder has no `lab*.png`, so "The bill in the lab" could be checked by numbers only, not against a picture.

What I recomputed and found right (no entry below): 686.13, 690.27, 4.14, 0.0835, 0.1461, 643, "12 in 100",
60.7%, "about 760", every cell of tbl-bill and tbl-all, 9.05, 34.4, 82/128/145, 156/114/42/505, all of
tbl-times and tbl-rules (the unexplained "5 plays" is right), 13/3, the $22 remark, all six answers, the
whole golden-coin box (3.96, 3.70, 3.79, 4.68, 3.51, m = 2.34), 695.2, the footnote values 0.05/0.22/0.14,
threshold 77%, 0.13, "less than a hundredth", "less than 0.002", lab 1's 1,372.3, 81.5, $300, 254.5, 49.4, 1.6.
A rough rebuild of the search gives 686.19 for the fastest strategy and about 686.29 for the best threshold rule.

---

## Step 1. The reader's audit

Severity 3: none in the open body. The open body is followable. The visible box of random variables is the
weakest place on the page, and it is not collapsed.

| # | First words | Label | What is missing | Sev |
|---|---|---|---|---|
| 1 | "We start with a different bet, because its races can" | WORD | "bet" names a game here ("We call this bet the two-thirds game"). The series fixed bet = the dollars. Say "a different game". | 1 |
| 2 | "In the words of Part 2, the chance is $p = 2/3$," | SYMBOL | The displayed formula has no left side. Write $f^* = \frac{po-1}{o-1}$. | 1 |
| 3 | "With a chance of 1/3 it is a loss. Then" | STEP | "each of these two doublings also takes $m$ plays" uses "means add" without saying so. One clause. | 1 |
| 4 | "**If you land exactly on the goal, the mean length**" | STEP | The rule rests on one case where two sums agree. Say here that the reason comes in "The bill of a race". | 1 |
| 5 | "Back to the 60% coin and to $1,000,000. Here a toss" | CROWDED | Five ideas in one paragraph: no doublings, doublings are log base 2, switch to natural log, "only changes the unit", time unchanged. The reader knows log base 2 and gets no number for the switch. Show it on the race just done: $\log 1{,}024 = 6.931$, speed $\frac13 \log 2 = 0.2310$, $6.931/0.2310 = 30$. | 2 |
| 6 | "Going too far costs tosses. To land on the goal," | STEP | The argument runs through a bet Kelly never makes ("could have bet much less") and a tail that did not happen. It does not show why 0.1461 of distance costs tosses. The plain reason is in the next paragraph and in "The bill of a race". The same story of the smaller bet is told again, and well, at "$900,000". | 2 |
| 7 | "It counts like any other piece of the way." | STEP | Asserted. The proof is one section later. Say "we check this in the next section". | 1 |
| 8 | "Part 1 warned us about means. A few lucky gamblers" | CROWDED | Four ideas: Part 1's warning, a limit to good luck, "long races have to be rare", Markov. It also says the opposite of the box below (see Step 4, C2). | 2 |
| 9 | "We divided the distance by the speed as if a" | LOST | "60.7% … on average, and not 60%" and four paragraphs later "60% of them are heads on average". Two different averages with the same two words. Name them: "the share of heads in one race, averaged over races" against "the share of heads among all tosses". | 1 |
| 10 | "Now add up all the tosses of the whole crowd." | STEP | The jump from "each toss is worth 0.0201" to "total distance = 0.0201 × total tosses" is the heart of the part and has no numbers. A three-row table does it: toss 1, 1,000 racing; toss 500, about 760; toss 1,000, about 120. Each row covers 0.0201 × its count. Add the rows. | 2 |
| 11 | "Now let the crowd play another strategy. Say that all" | WORD | "shortfall" comes back from Part 5 without its meaning. Add "Kelly's growth rate minus yours". | 1 |
| 12 | "We could call this number their speed, and divide by it." | CROWDED | The 30% example is opened and never finished. The reader is told a speed of 0.0147 and never sees the division. Then five new steps follow in one paragraph. Finish the tiny case first: $(13.8155 + 0.1188)/0.014749 = 944.8$. Then say why the learner needs another count. | 2 |
| 13 | "This holds for every strategy. (Kelly's shortfalls are all 0.)" | STEP | "Put them in, and solve" skips the line "μ* × tosses = way to the goal + overshoot + shortfalls". | 1 |
| 14 | "You can read this as a bill with three items." | WORD | "every 0.0201 above the line": "the line" is the fraction bar. Say "every 0.0201 in the top of the fraction". | 1 |
| 15 | "Let us check one item. The gambler in the last row" | WHY | "two sections from here" is three headings down, or four with the box. Name it: "in 'How late does a rival arrive?'". | 1 |
| 16 | "The crowd argument is also a program. It sends the" | CROWDED | The dictionary, its two values, why heads are enough, and "these three gamblers" before any gambler is named. Move the bracket about the order of heads under the program. | 2 |
| 17 | "**The gambler who always stakes 30%** pays the same shortfall" | STEP | 156 and 114 come from nowhere. Add: one zero is a distance of $\log 10 = 2.3026$, and $2.3026/0.014749 = 156.1$, $2.3026/0.0201355 = 114.4$. | 2 |
| 18 | "Suppose that a rival's shortfalls add up to a finite" | CROWDED | Item 2 of the theorem holds five things: the condition, the division, the limit, the cancelling, the exception. Split after "the result". | 2 |
| 19 | "**Stake half first.** Say that the threshold is $20." | CROWDED | Nine facts and a recursion in one paragraph. Put the two outcomes of the first bet in two bullets, as the $m$ recursion did. | 2 |
| 20 | "above $24, up to $28 \| 5 plays." | STEP | No reason given, unlike every other row. (It is right: $t = 1 + \frac23 \times 2 + \frac13(3 + t)$.) | 1 |
| 21 | "$12 or less \| No end. The rule bets everything at $12" | STEP | True for thresholds above $6. At $6 or less the rule wants to bet to the goal from $6 and cannot. Say "at $12 or before". | 1 |
| 22 | "That doesn't mean that you should always bet to a" | STEP | "From $22 … the bet to the goal is faster" has no numbers. (It is right: 2.33 plays against 3.06 for the bet of $4 that leaves $18.) | 1 |
| 23 | "Here nothing comes out in whole dollars, so we let" | WHY | The open text argues from a picture that is shut in a closed box. @fig-best is the only picture of the last third of the part. Take it out of the box. | 2 |
| 24 | "**Kelly is the fastest way to everywhere, give or take**" | WORD | "give or take" is the series' reading of a standard deviation, and the box below has "690 tosses, give or take 260". See Step 4, E2. | 2 |
| 25 | "As in Part 1, a distribution lists the values of" | CROWDED, SYMBOL | About 170 words in one paragraph: four definitions, which rows belong to which game, $p > 1/2$, $f^*$, the second column, $P(X = x)$. And $x$ is "a value" here and "the goal" four rows lower. $T(\cdot)$, $S_n$, $V_k$ are not named. | 2 |
| 26 | Row "$T(2)$ in that game: the number of plays for one" | SYMBOL | $\binom{2j}{j}$ is never said in words. $T(2)$: nothing says that 2 is the goal in dollars (row 4 does, two rows later). The body called this mean $m$; the table never says $m = \mathbb{E}[T(2)]$. | 2 |
| 27 | Row "$T(x)$, the number of tosses in a race from $1" | LOST | "$P(T(x) < \log x/\log(1+f^*)) = 0$" is a hard way to write "$T(x) \ge \log x / \log(1 + f^*)$, always". Same in row 5. | 2 |
| 28 | Row "$\log S_{T(x)} - \log x$, the overshoot of that race" | SYMBOL | $S_{T(x)}$, a subscript that is itself random, is explained only in the closed table of letters. | 2 |
| 29 | "**The spread of the race is the luck of Part 1,**" | SYMBOL | 0.199 is not named. Say "0.199, the standard deviation of one toss's log factor in Part 1". | 2 |
| 30 | "[Part 1](../favorable-games-wealthy-friend/#play-lab) has a lab that plays" | CROWDED | One paragraph of 130 words before the lab. See Step 3. | 2 |
| 31 | "**Everybody else.** If somebody's mean number of tosses is infinite," (closed box) | LOST | "the tosses that are still to come … become fewer and fewer" needs "on average" at its first use, and "missing distance ≤ log 2 × tosses to come" written out. | 1 |
| 32 | "Now the theorem [@breiman1961, p. 68]. Breiman writes $E$" (closed box) | CROWDED | Seven of Breiman's letters in three sentences. A two-column list would do. | 1 |

## Step 2. The table of random variables

**Row 1, $\log_2 V_k$.** Formulas right: mean $p - q$, variance $1 - (p-q)^2 = 4pq$, SD $2\sqrt{pq}$. Numbers right
(1/3, 0.889, 0.943, and $0.943^2 = 0.889$). Chances add to 1. The body never writes $\log_2 V_k$ or $V_k$. It says
"a win takes it up by one doubling". $V_k$ is defined only in the closed table of letters.

**Row 2, $T(2)$.** Equation right and complete: the chances add to 1 for $p > 1/2$ (checked for $p$ = 2/3, 3/4, 0.9).
0.667, 0.148, 0.066, 0.037 right. Mean $1/(p-q) = 3$, variance $4pq/(p-q)^3 = 24$, SD 4.899: all reproduced.
Not readable by this reader as it stands (audit 26). The SD cell has words where a formula exists (Step 5b).
$T(\cdot)$ is introduced in the open body nowhere. It first appears in the closed box "Theorem 1 in Breiman's own words".

**Row 3, $T(1{,}024)$.** Right: 30, 240, 15.49. New notation: $T_1, \dots, T_{10}$ with an index, next to $T(2)$ with a
goal in brackets. Two uses of $T$ in one cell. Write "ten independent copies of $T(2)$".

**Row 4, $T(x)$ on the coin.** At least 76 tosses: right ($13.8155/0.18232 = 75.8$). $P(T \le 405) = 0.102$,
$P(T \le 643) = 0.5005$, $P(T \le 1{,}035) = 0.901$: right. Mean 690.27: right. The equation is not a distribution
(three points of it), which is honest but should be said: "no short formula; three points of it". **Variance: I get
67,160, SD 259.15.** The page prints "about 67,200" and 259. $259^2 = 67{,}081$, so the printed pair does not
square. Print 67,160 and 259. The mean is in words although the letters exist (Step 5b).

**Row 5, the overshoot.** Bound right ($\log 1.2 = 0.1823$). Mean 0.0835: right (0.08345). **Variance and SD cells
are empty.** I get variance 0.00263 and SD 0.0513 on the 60% coin, to $1,000,000. The body agrees with the row
(0.0835, 0.1823).

**Against the body.** All five rows agree with the body's numbers. Three names do not match: the body's $m$ is the
table's $\mathbb{E}[T(2)]$, the body's "speed" is the table's mean of row 1, and the body's "overshoot" has no
symbol in the body.

**tbl-rv.png.**
- Column 1 is the narrowest and holds the longest text. Row 1's label runs over ten lines, row 5's over nine, row 3's over seven. The rows are three times as tall as their formulas need.
- Row 5: the symbol is broken after "$\log S_{T(x)}$", and "$-\log x$, the" starts the next line.
- Row 4, mean: "the distance $\log x$ plus the mean overshoot, divided by $\mu^*$" wraps to seven lines of one or two words.
- Rows 2 and 3, SD: "the square root of the variance" wraps to three lines.
- Row 5: two empty cells.
- The caption stands above the table and explains row 2 before the reader has seen row 2.

## Step 3. The lab box "Press play"

- **Opening.** Followable, but it is one block of 130 words. Split it: what the lab follows, what the table shows, what Play does.
- **"This is the same lab with the random variables of @tbl-rv."** It is not. The lab's rows are $\log_2 V_k$, $\log_2 S_n$, $S_n$ and $T(x)$. Two of them are not in @tbl-rv, and the table's coin rows and the overshoot are not in the lab. The lab has only the doubling game. Say so: "The lab plays the game of the first three rows."
- **Title.** The box is "Press play: …", the widget in both screenshots is "Play it: …".
- **Word.** The widget says "fortune" five times. The post says "money" everywhere outside Breiman's quote.
- **The race does not stop.** In play-sweep.png the goal is $2 and "Your fortune now" is $32.00. The post's race ends at the goal ("You don't care what happens after that"). One sentence: "The lab plays on after you arrive. $T(x)$ is fixed from then on."
- **Step 1.** Says what to do. It names two tiles' worth of numbers but not where to look. In play-5.png the picture is a mean line that runs to $10^{88}$ over 500 plays, and the race to $2 cannot be seen in it. Tell the reader to click the row $T(x)$ first, or to watch the tile "Gamblers who have arrived". No moral. Add: "Most races are over at once and a few are long. That is the long tail of the table." The screenshot agrees with the step ($0.50 after five plays, last play a halving, $T(x)$ "not yet").
- **Step 2.** "Their average is 26.8 plays. The formulas give … the mean 30." The reader sees a miss of 3.2 and no word about it. A hundred races miss by about $15.5/\sqrt{100} = 1.5$ plays as a rule, so 26.8 is a rather unlucky draw. Say that. "Every gambler's line begins at the play on which that gambler arrives" does not say what the height of the line is. No moral. Neither screenshot shows this view, so I could not check it.
- **Step 3.** The best step: do, look, why. It only works if the row $T(x)$ is still chosen from step 2. Say "with the row $T(x)$ still chosen".
- **Step 4.** Three problems.
  1. "at $p = 0.6$ it is 50". The reader will take $p = 0.6$ for the 60% coin, where ten doublings take $6.931/0.0201 = 344$ tosses. Add: "This is not the 60% coin. Here a play doubles or halves."
  2. UNSURE. In play-sweep.png the dots begin at 0.667, the slider's own value, and the slider ends at 0.900. So Play seems to start where the slider stands, not at "the left end of its range" as the opening says. Then a reader who follows steps 3 and 4 never sees $p = 0.6$ or the climb near 0.5. If so, add "drag the chance to 0.5 first".
  3. "As $p$ comes down to 0.5": Play moves $p$ up. Write "Near the left end, at 0.5, …".
  The tile says "Doublings per play, 2p − 1", the step says $p - q$.
- **Cut?** None must go. If one goes, step 2: it lists six numbers and draws no conclusion.

## Step 4. Errors and conflicts

- **E1. "On average, no strategy beats Kelly by as many as 10 tosses, however clever it is, and however far away the goal."** True for the 60% coin only, and the sentence does not say so. The bound is $\log(2p)/\mu^*$: 9.05 at 60%, 19.0 at 55%, 99.0 at 51%, 3.1 at 75%. Correction: "On the 60% coin, no strategy beats Kelly by as many as 10 tosses on average, …". (The numbered list under "Together, these two results are Theorem 1" says "For the 60% coin, 10 is such a number", so the page disagrees with itself.)
- **E2. "Kelly is the fastest way to everywhere, give or take a few tosses."** Same limit: "a few" is the 60% coin. On a 51% coin it is up to 99 tosses (in a race of about 69,000). And "give or take" reads as a spread: the page says "690 tosses, give or take 260" for one race. Correction: "On the 60% coin, Kelly is at most a few tosses behind the fastest way, on average, wherever you want to go."
- **E3. Row 4 of @tbl-rv, "about 67,200" and 259.** Computed 67,160 and 259.15. $259^2 = 67{,}081$. Print 67,160 and 259.
- **E4. Row 5 of @tbl-rv**, variance and SD empty. Computed 0.00263 and 0.0513.
- **E5. "This is the same lab with the random variables of @tbl-rv."** Not the same rows (Step 3).
- **C1. Step 4 of "Press play" against play-sweep.png.** Play starts at the slider's value in the picture, the text says "from the left end". UNSURE (Step 3).
- **C2. "Why do we trust a mean here? Because with time it is the other way round."** against the third-last box, first bullet: "The few very long races pull the mean up, as the few rich gamblers did in Part 1." One says the reverse of Part 1, the other says the same as Part 1. Both are true, of different tails. Correction in the body: "Bad luck has no limit, so a few very long races pull the mean up a little: 690 against a middle of 643. The mean errs on the slow side. It can't flatter a slow plan."
- **C3. "The bill in the lab", steps 2 and 3**: "81.5 tosses after Kelly", "254.5 tosses after Kelly". The paragraph above says "Each bar shows what one gambler pays on top of the floor", which for 30% is 258.7 (the cover shows it). UNSURE whether the lab prints the delay after Kelly anywhere. No screenshot in the folder. If it does not, the reader must subtract 4.1.
- **C4. "Every race ends, but there is no limit to how"** (closed box). The sheet's rule: write "with probability 1". An endless run of tails never ends.
- **C5. "the 0.0201 of Part 1"** and "0.0201355" are both used as Kelly's speed in the same displays ("0.0201 ×" in the crowd equations, "μ*" one screen later). Not wrong. One of the two would do.
- **Headings against sections.** All agree. "Nobody beats Kelly by more than a few tosses" needs "on the 60% coin" somewhere in its section's bold line (E1).
- **Figures against text.** fig-race: 483, 637, 1,006, $964,440, $1,157,328 agree. The right panel is in plain dollars while the text measures the overshoot in logs. Harmless. fig-delays: 82, 128, 145, 505, about 34 agree. fig-best: 77%, 78%, 28%, 23%, 16%, 69.4%, 83.3% agree. cover: 4.1, 38.6, 132.6, 258.7 are the sums of tbl-bill's items 2 and 3.
- **Worked examples against conclusions.** $14 with $5 (13/3) against every threshold rule (14/3): holds. The golden coin: 3.51 against 3.70: holds.

## Step 5. The series' rules

- **"bet" for a game.** "We start with a different bet", "We call this bet the **two-thirds game**". Sheet: bet = the dollars.
- **"give or take" for something that is not a standard deviation.** "Kelly is the fastest way to everywhere, give or take a few tosses."
- **"stepping stones".** The page defines it ("Think of these amounts as *stepping stones*"). The sheet lists it as a word of Part 7. Either the sheet is in the wrong order or Part 7 uses it for something else. UNSURE.
- **"wasted" distance.** The sheet lists it as a word of Part 6. The page never uses it.
- **Random variables without a symbol.** "$\mathbb{E}[\text{overshoot}]$" and "$\mathbb{E}[\text{sum of the shortfalls of tosses } 1 \text{ to } T(x)]$" have words inside $\mathbb{E}$. The sum of a race's shortfalls is a random variable of this part ("Their sum is different in every race") and has no symbol and no row in @tbl-rv. The share of heads in a race (60.7%) has neither.
- **Total growth.** The sheet fixed $L_n = W_1 + \cdots + W_n$, the *total growth*. This part's "distance covered" is $L_{T(x)}$, and the page writes "the log of the money" and $\log S_{T(x)}$ and never $L$. UNSURE whether Part 5's reader has $L_n$ yet. If so, one sentence should tie the two.
- **Small letters for fixed numbers.** $m$ and $t$ are means, fixed numbers. The rule gives small Latin letters to values taken and to statistics. $m = \mathbb{E}[T(2)]$ is never written. UNSURE, since $p$, $q$, $f$, $x$ are small and fixed too.
- **Two meanings of $x$** in the visible box: a value in "$P(X = x)$", the goal in "$T(x)$".
- **Letters missing from the closed table of letters:** $j$ (halvings), $d$ (the lab's doublings), $T_1, \dots, T_{10}$.
- **"with probability 1":** "Every race ends" (C4).
- Clean: no "in the mean", no short bars, no "typical", "friend" and "classmate" used as fixed, "stake" for the fraction everywhere else, closer of twelve words.

## Step 5b. The general case first

**Rows of the table.**
- Row 2, SD: words only. $2\sqrt{pq/(p-q)^3}$. Check: 2/3 gives 4.899, 3/4 gives 2.449 (variance 6).
- Row 3, SD: words only. $2\sqrt{10\,pq/(p-q)^3}$. Check: 2/3 gives 15.49, 3/4 gives 7.746.
- Row 4, mean: words only. $\bigl(\log x + \mathbb{E}[\log S_{T(x)} - \log x]\bigr)/\mu^*$, with $\mu^* = p\log 2p + q\log 2q$.
- Row 4, variance and SD: numbers only. A close rule exists: $\operatorname{Var}[T(x)] \approx pq\,(\log(p/q))^2\;\mathbb{E}[T(x)]/\mu^{*2}$. Check: 60% coin 67,176 against 67,160. 75% coin to $1,000: 718 against 714.5. It is the box's own second bullet in letters.
- Row 5, mean: a number only. There is no short formula. Say so in the cell: "between 0 and $\log 2p$, no short formula".

**In the body** (each checked on the 75% coin, $\mu^* = 0.1308$, unless noted).
- "The speed … $\mu^* = 0.0201355$" and "$13.8155/0.0201355$": the floor is $\log x/\mu^*$ with $\mu^* = p \log 2p + q \log 2q$. The letters come only in the closed box.
- "mean distance covered = 0.0201 × mean number of tosses" (twice): $\mu^* \times$, as the next display has it.
- "every 0.0201 above the line costs one toss": every $\mu^*$.
- "less than $\log 1.2 = 0.1823$" and "9.05 tosses": the overshoot is below $\log(1 + f^*) = \log 2p$, and Kelly is at most $\log(2p)/\mu^*$ above the floor. 75%: 3.10.
- "nobody ever gets farther than $\log(1.2\,x)$": $\log(2p\,x)$.
- "$0.693/0.0201355 = 34.4$ tosses": $\log 2/\mu^*$. 75%: 5.30.
- "their race takes 156 tosses more, and Kelly's only 114 … 42": with a fixed stake $f$ and $\mu(f) = p\log(1+f) + q\log(1-f)$, a zero costs $\log 10/\mu(f)$ against $\log 10/\mu^*$. 75% coin, stake 60%: 18.65 against 17.60.
- "$m = 1 + \frac13 \times 2m$" and "$\frac23 - \frac13$": $m = 1 + q \cdot 2m$, so $m = 1/(p-q)$, and the speed is $p - q$. These find the rule and may stay in numbers. The letters should follow them once, since the table uses them.
- "One of them is at 83.3% of the goal": the stones are at $1/(2p)$ and $1/(2p)^2$ of the goal. 75%: 66.7% and 44.4%.
- "$1 + 0.6 \times (\dots) + 0.4 \times (\dots)$" in the search box: $1 + p \times (\dots) + q \times (\dots)$.
- "$0.199 \times \sqrt{690} = 5.2$ … about 260": $\operatorname{SD}[W]\sqrt{\mathbb{E}[T]}/\mu^*$ with $\operatorname{SD}[W] = \sqrt{pq}\,\log(p/q)$. 75% to $1,000: 26.8 against 26.73.
- The program has 0.6, 0.4 and `growth(0.2)` written in. A `p` at the top would let the reader run the 75% coin of the exercises.

## Step 6. Verdict

**The five places that most need work.**

1. **The box "The random variables of this part" (visible, not collapsed).** Its opening is one paragraph of 170 words, $x$ means two things, $T(\cdot)$, $S_{T(x)}$ and $V_k$ come from closed boxes, two cells are empty, one pair does not square, and column 1 is too narrow. Fix: (a) open with three short lines: "$T(x)$ is the number of plays or tosses in a race from $1 to $x$ dollars. $S_n$ is your money after $n$ of them, so $S_{T(x)}$ is your money when the race ends. $P(X = a)$ is the chance that $X$ takes the value $a$." (b) Write rows 4 and 5 as "$T(x) \ge \log x/\log(1+f^*)$, always" and "$0 \le$ overshoot $< \log(1 + f^*)$, always". (c) Print 67,160 and 259. Fill 0.00263 and 0.0513. (d) Give column 1 more dashes, and cut its labels to one line each: "$\log_2 V_k$: doublings added by play $k$". (e) Say "$\binom{2j}{j}$, read 2j choose j".
2. **"Going too far costs tosses. To land on the goal,"** Cut the paragraph. Put in its place: "The gambler did not cover 13.8155. They covered 13.8155 + 0.1461. Every piece of the way takes tosses, and the piece past the goal does too. We check this in the next section." The bet-less story stays where it is told well, at $900,000.
3. **"We could call this number their speed, and divide by it."** Finish the example before the general count. "For this gambler we can. Their way past the goal is 0.1188 on average. So the race takes $(13.8155 + 0.1188)/0.014749 = 944.8$ tosses." New paragraph: "The learner has no fixed speed. So we count in another way, which gives the same 944.8." Then the bill.
4. **"On average, no strategy beats Kelly by as many as 10 tosses" and "Kelly is the fastest way to everywhere, give or take a few tosses."** Put the coin in both, and give the rule in letters once: "Kelly is never more than $\log(2p)/\mu^*$ tosses above the floor. On the 60% coin that is 9.05." Drop "give or take" from the closing line.
5. **The four steps of "Press play".** Step 1: say where to look, add the moral. Step 2: explain 26.8 against 30 in one sentence. Step 4: say that $p = 0.6$ here is not the 60% coin, and check where Play starts. Change "the same lab with the random variables of @tbl-rv" to "the game of the first three rows".

After these: the crowd sum needs its three-row table (audit 10), the logs paragraph needs $6.931/0.2310 = 30$ (audit 5), 156 and 114 need their division (audit 17), and @fig-best should leave its closed box (audit 23).

**Ratings for this reader.** Clarity of the ideas: 7. Ease of reading: 6. Wish to read the next part: 7.
