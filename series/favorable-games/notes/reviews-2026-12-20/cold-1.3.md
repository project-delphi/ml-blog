# Cold read of Part 1.3, "Stake Your Edge"

Reader: second-year CS student, average maths marks, has not read Parts 1.1 or 1.2.
Files read: `page.md`, `cover.png`, `fig-growth.png`, `lab-0.png`, `lab-0-far.png`. Nothing else.
Every number on the page was recomputed with `node -e`; the arithmetic is listed at the end of Step 4.

## Step 1. The audit

Severity: 1 = a small bump, 2 = slows down and rereads, 3 = stops understanding from here on.

| # | First words | Label | What is missing | Sev. |
|---|---|---|---|---|
| 1 | "*The growth rate of a stake is a hill. Its top is at your edge*" (standfirst) | WORD | "growth rate" and "edge" both appear before anything explains them; "edge" is not defined until six paragraphs into the first section, although it is also in the title and the first heading. | 1 |
| 2 | cover.png | WHY | The cover is the page's own figure drawn a second time, with different words ("bet", "fortune", "growth per toss", "shrinks to zero") from the ones the page uses ("stake", "money", "growth rate", "shrinks toward nothing"); it gives the answer before the page has asked the question. | 1 |
| 3 | "Part 1.2 gave every stake one number, its growth rate." | STEP | "is now a question about a curve" jumps: nobody has said that the curve is the growth rate plotted against the stake. | 1 |
| 4 | Box, "**The game.**" | WORD | "at even money" is a betting term and is never put in words (you win as much as you staked), and the box never says that you are betting on heads; the reader has to work both out from "a head multiplies your money by $1 + f$". | 1 |
| 5 | Box, "**The gambler in the middle.**" | STEP | It does not say that the crowd all play the same game at the same stake with their own tosses, nor why the one halfway along throws exactly a share $p$ of heads; "a few lucky gamblers can carry an average" is too compressed to mean anything to someone who has not seen it happen. | 2 |
| 6 | Box, "**The growth rate.** The log factor of a toss, $W_k$" | SYMBOL | $k$ is never said to be the number of the toss, and $W_k$ is never used again on this page. | 1 |
| 7 | Box, "With probability 1, the average of your log factors closes in on $\mu(f)$." | STEP | The box stops one step short of what the page uses: that the log of your money is the sum of the log factors, so after $n$ tosses your money is about $e^{n\mu(f)}$ times the start. The 2% a toss, the doubling time and "shrinks toward nothing" all rest on that sentence, and it is nowhere. It also does not say "as the tosses go on", or that "with probability 1" means "certain, for practical purposes". | 3 |
| 8 | Box (whole) | WHY | Nothing in it says why a log is taken at all. A cold reader accepts $\mu(f)$ as a formula and cannot say why its mean, and not the mean of the money, decides the long run. | 2 |
| 9 | "@fig-growth draws $\mu(f)$ for our coin. The purple dots are the six stakes that the program of Part 1.1 tried." | WORD | "The program of Part 1.1" is not in the box. The reader does not know what it did, which six stakes, or what it found; they can only read the stakes off the dots. | 2 |
| 10 | Figure 1 and its caption | WORD | "The brown dot marks the brink" and the shaded region arrive a full section before the text defines the brink; the paragraph that introduces the figure mentions neither. | 1 |
| 11 | Figure 1 | SYMBOL | The figure's axis is in per cent (0% to 60%); the lab's is in decimals (0 to 0.6); the text switches between "20%" and "0.2". | 1 |
| 12 | "Calculus finds the peak for any coin." | WORD | "Slope" is used for the derivative without saying so; a rusty reader is not certain that "the slope of $\log x$ is $1/x$" is the derivative rule they half remember, or that it holds only for the natural log. | 1 |
| 13 | "The slope of $\log x$ is $1/x$. So the slope of..." | SYMBOL, STEP | $\mu'(f)$ appears with a prime that is never said to mean "slope". The step from the two separate slopes to the slope of $p\log(1+f) + q\log(1-f)$ (multiply each by its constant and add) is not said. | 1 |
| 14 | "where the star marks the best. On our coin it is..." | STEP | "20% beats every other stake" rests on the footnote, and the footnote's reason, "the slope only falls as $f$ grows", is asserted and then backed by only two sample values. Nothing says which stakes are allowed ($0 \le f < 1$) or what happens at $f = 1$. | 1 |
| 15 | "This is easy to remember. Bet $1, and you win $1..." | STEP | The paragraph makes the rule memorable but gives no reason why the best *fraction* should equal the average *profit per dollar*; the reader is left unsure whether that is a coincidence. It also drops "at even money", so "a coin with an edge of 2 cents deserves 2%" reads as a rule for every bet. | 1 |
| 16 | "The best stake is known as the **Kelly fraction**..." | WORD, CROWDED, WHY | "Breiman's paper" has never been introduced: who Breiman is, and what paper. The paragraph packs in a name, a date, a second author, a theorem stated in loose words ("more than a small chance", "far ahead"), "the Kelly gambler", and a pointer to Parts 3 and 4, and it sits between "what is the best stake" and "how fast does it grow", breaking the thread. | 2 |
| 17 | "How fast does your money grow at the best stake? Put $f^* = p - q$ into the formula." | STEP | "$1 + f^* = 2p$ ... because $p + q = 1$" hides the move (write 1 as $p + q$, so $1 + p - q = 2p$). | 1 |
| 18 | "That is about 2% a toss." | STEP | 0.0201 is a rise in the *log* of the money. Why that equals about 2% of the money is not said ($e^{0.0201} = 1.0203$), nor that the shortcut only works for small numbers. It also sits oddly beside two other numbers the reader can see: every toss moves your money by 20%, and the bet makes 4 cents per dollar staked on average. | 2 |
| 19 | "To double your money you need its log to rise by $\log 2 = 0.693$." | CROWDED, STEP | Three new things in four sentences: money doubles when its log rises by $\log 2$; the log of the middle gambler's money rises by $\mu(f)$ a toss (never stated, see entry 7); so divide. "Doubles about every 34 tosses" also sounds regular, and the bold line in the lab is anything but (it is flat from toss 330 to toss 500). | 2 |
| 20 | "A stake on either side of the best grows more slowly." | WHY | Fine in itself, but the last three sentences are the hinge to the next section and are buried at the end of a paragraph about 10% and 30%. | 1 |
| 21 | "Follow the curve past its peak. It comes back down to 0..." | CROWDED, SYMBOL, STEP | One paragraph gives: the brink, its symbol $f_c$ (why $c$?), its definition, its value, the reference to the unseen program, the consequence, and the paradox. "On our coin $f_c = 0.389$" comes from nowhere; the reader learns only four paragraphs later that Part 2 will show how it is found. "So with probability 1 your fortune shrinks toward nothing" again needs entry 7. | 2 |
| 22 | "How can a string of good bets ruin you? One head and one tail..." | STEP | The pair argument works at every stake: at 20% a pair also costs 4%, and 20% is the best stake. The paragraph does not say what is different past the brink, so the reader could conclude that every stake loses. | 2 |
| 23 | "A head does come more often than a tail, but not often enough." | STEP | "Not often enough" is shown at 50% only. The same ten tosses at 20% ($1.2^6 \times 0.8^4 = 1.22$) are not shown beside it, so the reader does not see the comparison that makes the point. "At this stake" arrives a sentence late; the 50% is carried silently from the paragraph before. | 1 |
| 24 | "Notice that 38.9% is a little less than twice the best stake." | WHY | A fact with its reason postponed to Part 2. The Breiman name turns up again in the footnote, still unintroduced. | 1 |
| 25 | "The lab lets you watch this happen. It is the lab of Part 1.1 with one more panel." | CROWDED | One paragraph describes two panels, three kinds of line, the log scale and the frozen coins. "One coin, a hundred gamblers" can be read as all hundred watching the same tosses, in which case all the lines would coincide; nobody says each gambler has their own tosses. | 1 |
| 26 | "2. **Stake 39%**, just past the brink." | WHY, LOST | The heading two screens up says that staking more than 39% ruins you. Here the gambler in the middle holds thousands of times the start for a while, ends at 0.93, and half the hundred finish *ahead*. The page does not say what to conclude. The missing sentence is that at 39% the growth rate is $-0.0001$ a toss, so 500 tosses are far too few to show ruin (halving takes about 5,000). | 2 |
| 27 | "Now go through the three settings again and watch the tile for the expected fortune." | WORD, CROWDED, STEP | "Expected fortune", "the mean" and (in the box) "the average" are three names for one thing, and "mean" was last used for $\mu(f)$. No formula for it is given, so $3 \times 10^8$ cannot be checked. The paragraph carries six numbers and a new idea (the mean rises while the middle gambler is ruined), which is arguably the most surprising thing on the page; it is absent from "Part 1.3 in three sentences". The lab has no tile for "the luckiest", so three of the six numbers cannot be read off the screen. | 2 |
| 28 | lab-0-far.png | LOST | The note "lower paths run off the bottom" is printed over the lines and the axis label and is nearly unreadable. Every path is off the panel by toss 300, so 40% of the top panel is blank. | 1 |
| 29 | "2. At the top your money grows by $\mu^* = \ldots$ a toss" (summary) | STEP | Says the money grows by $\mu^*$; it is the log of the money. See Step 4. | 1 |
| 30 | "Try it yourself: the coin that lands heads 70% of the time, once more" | WHY | "Once more" points at earlier pages. None of the three questions exercises the growth rate at the best stake or the doubling time, which is one of the three summary sentences. | 1 |
| 31 | Whole page | WORD | "Money" and "fortune", and "stake" and "bet", change places without notice ("your fortune shrinks", "the money that you hold", "bet $1", "a string of good bets", the cover's "bet 20%"). | 1 |

## Step 2. Problems

**1. A 55% coin at even money: best stake, growth rate, tosses to double.**

- Best stake. "The best stake is therefore $f^* = p - q$": $0.55 - 0.45 = 0.10$. Stake 10%.
- Growth rate. "$\mu^* = p\log(2p) + q\log(2q)$": $0.55 \log 1.1 + 0.45 \log 0.9 = 0.55 \times 0.0953 + 0.45 \times (-0.1054) = 0.0524 - 0.0474 = 0.0050$.
- Doubling. "At a stake of $f$ that takes the gambler in the middle $\log 2 / \mu(f)$ tosses": $0.693 / 0.0050 \approx 138$ tosses.

The page equips me for all three, as a recipe. I can do the division; I could not tell a friend why dividing $\log 2$ by $\mu$ gives a number of tosses without guessing the sentence missing from the box (entry 7).

**2. A classmate stakes 25% on that coin.**

Growth rate, from the formula in the box: $0.55 \log 1.25 + 0.45 \log 0.75 = 0.55 \times 0.2231 + 0.45 \times (-0.2877) = 0.1227 - 0.1295 = -0.0067$. It is below 0.

Two passages tell me what follows. "Past the brink the growth rate is below 0, so with probability 1 your fortune shrinks toward nothing." And "On a coin at even money, twice the best stake is always past the brink": twice the best stake is 20%, and 25% is more than that, so I know the sign before I compute it. The classmate is right that each toss favours them and wrong about the long run. Their money shrinks; using the doubling recipe backwards, it halves about every $0.693 / 0.0067 \approx 103$ tosses. The page never does that backwards step, but I can copy it.

I cannot say where the brink of this coin is. The page says Part 2 shows how to find it.

**3. On the 60% coin, 39% against 1%, after a very long game.**

The 1% gambler is ahead. Growth rate at 1%: $0.6 \log 1.01 + 0.4 \log 0.99 = 0.00597 - 0.00402 = +0.0020$. At 39% the page says we are "just past the brink", so the growth rate is below 0 (computed: $-0.0001$). The passages: "In a long game the stake with the larger growth rate leaves you far ahead" (opening), "A stake that is too small only slows you down. A stake that is too large can do worse", and "Past the brink the growth rate is below 0, so with probability 1 your fortune shrinks toward nothing."

A difficulty: lab setting 2 shows the 39% gambler in the middle at 0.93 after 500 tosses with half the crowd ahead. That does not look like losing to a 1% staker. I have to trust the sentence over the lab, and the page does not help me reconcile them (entry 26).

**4. Without the formula: why is there a best stake at all?**

What I can assemble from the page:

- Staking nothing "changes nothing", and a tiny stake "only slows you down": you keep nearly all your money out of a bet that pays on average, so you grow, slowly.
- Staking a lot: "One head and one tail multiply your money by $1 - f^2$", so a win and a loss together do not cancel; they cost you. At 50% a pair costs a quarter, and "to undo the loss of half your money you need to double what is left, and a head at this stake adds only 50%". "The bigger the stake, the more a loss costs compared with what a win repays."
- So somewhere between the two the gain from the extra heads and the cost of the pairs balance, and that is the top of the hill.

The third step is mine. The page never puts the two sides in one sentence: what you gain from the spare heads grows in step with $f$, and what each head-tail pair costs grows like $f^2$, so the cost is negligible when $f$ is tiny and wins when $f$ is large. The pair argument is also given only for the too-large side and only at 50%, so I had to notice by myself that it applies at 20% as well and does not sink that stake (entry 22). I can answer this problem, but less surely than the first three.

## Step 3. Explain it back

Every stake on a coin that favours you has a growth rate, and if you plot it against the stake you get a hill that starts at zero, rises, and comes back down. The top of the hill is at the stake equal to your edge, the chance of heads minus the chance of tails, so 20% on a 60% coin; this is called the Kelly fraction. At that stake the middle gambler's money grows by about 2% a toss and doubles roughly every 34 tosses. If you stake more than the best amount you grow more slowly, and past a stake called the brink, about 39% on this coin and a little under twice the best stake, the growth rate is negative and your money shrinks toward nothing even though each bet is in your favour. The reason is that a win and a loss do not cancel: one head and one tail at stake $f$ leave you with $1 - f^2$ of your money, and at big stakes the heads do not come often enough to pay for that. Meanwhile the average fortune over all possible runs keeps going up as you stake more, because it is carried by runs of luck too rare ever to see.

What I could not explain to the friend: why the growth rate is a mean of logs, and why a growth rate of 0.0201 is "2% a toss".

## Step 4. Errors

No arithmetic error found. What is wrong, misleading, or in conflict:

1. **"That is about 2% a toss" and summary sentence 2, "your money grows by $\mu^*$ a toss".** $\mu^*$ is the rise in the log of the money, not the rise in the money. On the 60% coin the difference does not show ($e^{0.0201} = 1.0203$). On the page's own exercise coin it does: $\mu^* = 0.0823$ at 70%, and the money grows 8.6% a toss. In `lab-0-far.png` the tile reads $-0.2481$ under "Growth per toss", and the money falls 22% a toss, not 25%. The page states the loose version twice and the exact one never.

2. **Heading against lab, at 39%.** The standfirst and the second heading say "Stake more than 39%" ruins you, which makes 39% the threshold. Lab setting 2 says "Stake 39%, just past the brink", which makes 39% already past it. Figure, lab and summary say 38.9% or 0.389. A strict reader cannot tell whether 39% is the edge or over it.

3. **Lab setting 2 against the sentence it is meant to show.** The section opens "The lab lets you watch this happen", where "this" is ruin past the brink. Setting 2, the one labelled "just past the brink", shows the gambler in the middle up thousands of times, finishing at 0.93, with half the hundred ahead. That is a picture of breaking even, set beside "with probability 1 your fortune shrinks toward nothing". The numbers are right (growth rate $-0.00014$, so $e^{-0.068} = 0.93$ after 500 tosses); the framing is what conflicts. Only setting 3 shows ruin.

4. **The pair argument proves too much as written.** "Every such pair costs you the share $f^2$ of your money" is true at 20% too, where the gambler thrives. The conclusion it supports ("Past the brink the losses win") needs the comparison with the spare heads, which is made only at 50%. The worked example is correct and supports the conclusion for 50%; it does not show why the line falls at 39% and not at 20%.

5. **First heading against its section.** "The best stake is your edge: 20% on a 60% coin" covers about half the section. The rest is the Kelly and Breiman history, $\mu^*$, the doubling time, and the 10% and 30% comparison.

6. **"The gambler in the middle doubles their money about every 34 tosses"** reads as a regular event. In `lab-0.png` the bold line roughly stands still from toss 330 to toss 500. "On average" or "over a long game" is missing. (The total is consistent: $2^{500/34.4} \approx 23{,}600$, the figure in lab setting 1. The page does not point this out, and it would be a good check to give the reader.)

7. **"Stake your edge" without "at even money".** The rule paragraph states it for "a coin" in general; the restriction is only in the box and, later, in the sentence about twice the best stake.

8. **Cover against page.** The cover says "bet over 39%: the fortune shrinks to zero"; the page and Figure 1 say "toward nothing" and "toward 0". The cover's wording differs from the page's on every label.

9. **Figure 1.** Matches its sentences: six purple dots at 0, 10, 20, 30, 40, 50%, peak at 20% labelled 0.0201, brown dot at 38.9%, the 40% dot just below zero, the curve at about $-0.085$ at 60%. One thing: the brown dot and the 40% purple dot nearly touch, and the caption counts on colour alone to tell them apart.

10. **Lab pictures.** `lab-0.png` matches setting 1 (×23,571, 2 of 100, +0.0201, Kelly 0.20, brink 0.389, expected ×3.3 × 10⁸). `lab-0-far.png` is self-consistent (Kelly 0.50, brink 0.839, $-0.2481$, expected 2.5 × 10⁸⁴; the middle gambler's 2.1 × 10⁻⁵¹ corresponds to 377 heads rather than 375, which is fine for a sample). Its on-chart note "lower paths run off the bottom" overlaps the lines and is hard to read.

Arithmetic checked and found correct: $\mu(0.2) = 0.0201$; $0.693/0.0201 \approx 34$; $\mu(0.1) = 0.0150$, $\mu(0.3) = 0.0147$, each about a quarter below the best (25% and 27%); brink 0.3894; $\mu(0.4) = -0.0024$; $1.5^6 \times 0.5^4 = 0.71$; the footnote's slopes 0.2 and $-0.4$; lab middle gambler 23,571, 0.934 and $4.4 \times 10^{-19}$; expected fortunes $3.3 \times 10^8$, $2.0 \times 10^{16}$, $4.1 \times 10^{24}$; the three "luckiest" statements, which all fit a luckiest gambler with 326 heads; exercise answers 2.28, $-0.07$ and 0.49.

## Step 5. Verdict

### The three places that most need work, worst first

1. **The box leaves out the one sentence the page runs on.** It gives "the average of your log factors closes in on $\mu(f)$" and the unused symbol $W_k$. It does not give: after $n$ tosses the gambler in the middle holds about $e^{n\mu(f)}$ times the start, so the log of their money rises by $\mu(f)$ a toss. "About 2% a toss", "$\log 2/\mu(f)$ tosses" and "shrinks toward nothing" all need it.
   *Suggestion:* swap, do not add. Cut $W_k$ and the "with probability 1" sentence from the box and put that one sentence in their place, with the 60% coin under it ($e^{0.0201} = 1.0203$, about 2% a toss). Then split the doubling paragraph off under its own short heading ("How fast: about 2% a toss, doubling every 34 tosses or so"), and correct summary sentence 2 to say that the log of your money grows by $\mu^*$.

2. **Lab setting 2 (39%) and the "more than 39% ruins you" headline pull against each other.** The reader is promised ruin and shown a gambler who breaks even with half the crowd ahead.
   *Suggestion:* either move the setting to 45% or 50%, where 500 tosses show the fall plainly (and 50% is the stake the section has just worked by hand), or keep 39% and call it what it is: "the brink: the growth rate is almost exactly 0, and the gambler in the middle ends about where they started". Settle on one of "38.9%" and "39%" for the threshold and use "past 39%" only for stakes that are visibly past it.

3. **The Kelly and Breiman paragraph, and the expected-fortune paragraph, are each a different page's idea dropped into this one.** The first interrupts the derivation with an unintroduced name and a loosely stated theorem. The second introduces "the mean grows while the middle gambler is ruined" in one six-number paragraph at the end of the lab, and the summary does not mention it.
   *Suggestion:* cut the Kelly paragraph to one sentence that names the Kelly fraction and move the rest, with the Dubins and Savage footnote, to a closing note or to the part that is about Breiman. For the expected fortune, cut the paragraph to its first three sentences (the three tile readings and "the more you stake, the larger the mean, while the gambler in the middle goes from rich to ruined") and drop the three "luckiest" numbers, which the lab has no tile for; or move the whole thing to Part 1.4, whose subject is luck.

A fourth, close behind: the pair argument needs its control. Put $1.2^6 \times 0.8^4 = 1.22$ beside $1.5^6 \times 0.5^4 = 0.71$, the same ten tosses at two stakes, and the reader sees that the pairs cost something at every stake and only sink you at a large one.

### Ratings for this reader

- Clarity of the ideas: **6 / 10**. The hill, the edge and the brink come through. Why the growth rate is the thing to maximise, and what 0.0201 means in money, do not.
- Ease of reading: **7 / 10**. Short sentences and an honest step-by-step derivation; the bumps are the unseen program, Breiman, and the two crowded paragraphs.
- Wish to read the next part: **7 / 10**. The 39% setting leaves a real question open (why half the crowd is still ahead), and the closing line promises the answer.

### How long did the page feel?

About right for 30 minutes: 10 to 12 minutes of reading, 5 on the derivation with a pencil, 5 to 8 in the lab, 5 on the exercise. It is not too long.

- **Dragged:** the Kelly and Breiman paragraph (nothing in it is used again on this page); the cover followed at once by the same curve as Figure 1.
- **Rushed:** the "about 2% a toss" and doubling paragraph (three ideas in five sentences); the brink paragraph, where $f_c = 0.389$ appears from nowhere inside a paragraph that also defines the term and the symbol; the expected-fortune paragraph in the lab.

### The box, "What you need from Parts 1.1 and 1.2"

**Was every item used?**

- The game ($p$, $q$, $f$, even money, the multipliers $1 + f$ and $1 - f$): used throughout.
- The gambler in the middle: used (doubling time, lab, exercise). The clause "because a few lucky gamblers can carry an average" is used only by the expected-fortune paragraph.
- The growth-rate formula and "natural logarithm": used.
- $W_k$ and the name "log factor": **not used** anywhere on the page.
- "With probability 1, the average of your log factors closes in on $\mu(f)$": used only in the echo "with probability 1 your fortune shrinks toward nothing", and the link between the two is not given.

**Used on the page, and told by neither the box nor the page:**

- That the log of your money rises by about $\mu(f)$ a toss, so money multiplies by about $e^{\mu(f)}$ a toss. Needed for "2% a toss", the doubling time and ruin past the brink.
- Why a log is taken at all.
- "The program of Part 1.1": that it existed, the six stakes it tried, and that 40% lost money. Referred to four times.
- "Breiman's paper": who and what. Referred to twice.
- "The lab of Part 1.1." Harmless, because the page describes the lab again in full.
- "The question of Part 1, 'which stake is best?'": best by what measure is left to the reader.
- "Expected fortune": what it is, set against the box's "the average", and how it is computed.
- "The coin that lands heads 70% of the time, once more": an earlier exercise the reader has not seen.

So the claim that the box "is all you need" fails on one point that matters (the first bullet above), and on two that only cost a moment each (the program and Breiman).
