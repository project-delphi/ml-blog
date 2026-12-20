# Cold read of Part 1.4, "Growth Beats Luck, but It Takes Time"

Reader: second-year CS student, average maths, one probability course, has not read
Parts 1.1 to 1.3. Read: `page.md`, `cover.png`, `fig-luck.png`, nothing else. Every number
below that I say I checked, I recomputed with `node`.

## Step 1. The audit

Severity: 1 = small bump, 2 = slows down and rereads, 3 = stops understanding from here on.

| # | First words | Label | What is missing | Sev |
|---|---|---|---|:-:|
| 1 | Cover picture (`cover.png`) | WHY | A chart with an unlabelled purple band sits at the top before anything says what a band or a log axis is; the same chart comes back as Figure 1, so the reader meets it twice and understands it once. | 1 |
| 2 | "Part 1.3 found the best stake: your edge, 20% on our coin. At that stake the gambler in the middle doubles…" | WORD | "edge" and "the gambler in the middle" are used two paragraphs before the box explains them, and "doubles about every 34 tosses" cannot be got from the box (it needs log 2 ÷ 0.0201, which nobody shows) and is never used again. | 1 |
| 3 | Box: "**The game.** … at even money." | WORD | "even money" is never defined; the next sentence shows its effect, but Problem-style questions later use the phrase as if I knew it. | 1 |
| 4 | Box: "**The gambler in the middle.** … because a few lucky gamblers can carry an average." | STEP | Why the halfway gambler throws exactly a share p of heads is asserted, and "carry an average" is a figure of speech I have to guess at. | 1 |
| 5 | Box: "**The growth rate.** The log factor of a toss, $W_k$…" | CROWDED | One bullet holds five things: log factor, its symbol, the formula for μ(f), "log means natural log", and a "with probability 1" limit statement. "With probability 1" is never explained. | 2 |
| 6 | Box: "**Your total growth.** After n tosses the log of your money has moved by $L_n$…" | STEP | The page later needs the reverse direction (money = starting money × e^{L_n}) to get 7.5 and 23,600, and the box never says it. | 2 |
| 7 | "First write the toss as a number. Let $H_k$ be 1…" | CROWDED | Four new things in one paragraph: $H_k$, "random variable" applied to it, the name "Bernoulli variable", and its mean. The name is used only once more. | 1 |
| 8 | "What is the usual size of the miss? The mean of the misses can't tell us…" | CROWDED | Seven moves in one paragraph: misses average to 0, "balance point", square, mean of squares, the word variance, squared units, root, the word standard deviation. Two new terms land in three sentences. | 2 |
| 9 | same paragraph: "So we square each miss first, which makes them all positive" | WHY | Why square and not just drop the minus signs? Dropping them gives 0.6 × 0.4 + 0.4 × 0.6 = 0.48, which looks like a more honest "usual size". The real reason (squares are what add, next section) is never given. | 2 |
| 10 | "$\operatorname{Var}[X] = \mathbb{E}\bigl[(X - \mathbb{E}[X])^2\bigr]$" | SYMBOL | An $\mathbb{E}$ inside an $\mathbb{E}$; nothing says "the inner one is just a number, 0.6 here". | 1 |
| 11 | "For a coin that lands heads with chance $p$, the misses are $q$ and $-p$, and the sum gives…" | STEP | It does not say that the miss for heads is 1 − p = q, "the sum" is not named (it is the mean of the squared misses), and the factoring uses q + p = 1 silently. The letters also come before the numbers they generalise. | 2 |
| 12 | "which is $0.6 \times 0.4$, and the standard deviation is … In this series we also call the standard deviation the *usual distance*" | LOST | The table just showed that one toss misses by 0.4 or by 0.6, never by 0.49, so "usual distance 0.49" and the heading "misses its mean by about 0.49" need a sentence saying it is a kind of average of the two. | 1 |
| 13 | "The fair coin. Its standard deviation is … and no coin has a larger one." | STEP | "No coin has a larger one" is asserted with no reason. | 1 |
| 14 | "**Means add.** The mean of a sum is the sum of the means, always." | STEP | Stated as a rule with no reason and no check, while the harder rule (variances) gets a whole box. | 1 |
| 15 | "So in 100 tosses of our coin you throw 60 heads, give or take 5. The distribution…" | STEP | "Give or take 5" is followed by "between 56 and 64", which is give or take 4; nothing says the 5 is 4.9 rounded up and that 56 to 64 are the whole numbers inside 55.1 to 64.9. The 64% comes from nowhere. "That hill" is a picture I have not seen. | 2 |
| 16 | "**The spread of a sum grows with the square root of $n$**…" | WORD | "Spread" has not been defined. If it means the variance, the sentence is false (the variance grows with n); the reader has to work out that it means the standard deviation. | 2 |
| 17 | "…The rest of this section rests on that." | LOST | The section ends on this sentence. Only a closed box follows. It should say "the rest of this page". | 1 |
| 18 | Closed box: "Take two tosses. The miss of their sum…" / "For independent random variables, the mean of a product is the product of the means" | STEP | The proof leans on a new rule that is itself just asserted, and "the miss of the sum is the sum of the misses" quietly uses "means add". | 1 |
| 19 | "What is one extra head worth? It takes the place of a tail…" | CROWDED | General formula (1 + f)/(1 − f), then 1 + f* = 2p and 1 − f* = 2q (which needs 1 − q = p, not said), then p/q, then the numbers. The p/q result is never used again. "Extra" compared with whom is not said. "Final fortune" is a new word for "money". | 2 |
| 20 | "Compare that with growth. After 100 tosses at the best stake, the gambler in the middle holds 7.5 times…" | STEP | No working for 7.5. I have to guess either 1.2^60 × 0.8^40 or e^(100 × 0.0201). The whole comparison hangs on this number. | 2 |
| 21 | same paragraph: "So **after 100 tosses luck is as big as growth.**" | WHY | "Luck" here means exactly one standard deviation of heads. Nothing says why one and not two, or what being "level" means for my chance of being behind. | 2 |
| 22 | "After 500 tosses the balance has changed. The gambler in the middle holds 23,600 times…" | STEP | No working again. With the box's μ* = 0.0201 I get e^10.05 = 23,200, not 23,600. | 1 |
| 23 | "Growth wins because it pulls the same way at every toss… growth adds four times as much to the log of your fortune." | STEP | The section has worked in multiplying factors (×7.5, ÷7.6) and switches to "the log of your fortune" in mid-paragraph; the bridge from heads to logs is not built until the next section. | 2 |
| 24 | Figure 1 and its caption: "…Luck and growth are level after 97 tosses…" | LOST | The heading and the bold sentence say 100; the picture and caption say 97; the reason for 97 is a section away. The band is not labelled in the picture, and the two numbers in the heading (100 and 500) are not marked on it. The part that matters, the dip below $1 before toss 97, is a sliver. | 2 |
| 25 | "How likely is it that you are still behind after 500 tosses…? About 1.3%." | STEP | A bare number, with no matching number for the moment when luck and growth are "level". Without that pair I cannot tell what "level" buys me. "The normal curve" is unexplained (only a pointer, so small). | 2 |
| 26 | "At the best stake a tail is a step of $\log 0.8 = -0.2231$…" | WORD | "Step" is a new name for the log factor and is never said to be one. The printed sum 0.1823 + 0.2231 is 0.4054, the text says 0.4055, and I need a footnote to be told why. | 1 |
| 27 | "$W_k = \log(1 - f) + H_k \times \bigl[\log(1 + f) - \log(1 - f)\bigr]$" | STEP | Nobody plugs in $H_k = 0$ and $H_k = 1$ to show that the formula gives the two log factors. | 1 |
| 28 | "…**a shift does not change the spread of a random variable, and a stretch multiplies its standard deviation**…" | WORD | The rule says "spread" in its first half and "standard deviation" in its second, for the same thing. | 1 |
| 29 | "Now add up $n$ tosses. The log of your fortune moves by the total growth, $L_n$…" | CROWDED | Means add, variances add, n σ², σ√n and the "level" equation in one paragraph. "Growth" now has two meanings: $L_n$ is "the total growth" (luck included), and "growth moves it by n μ(f)" (luck excluded). | 2 |
| 30 | "Divide both sides by $\sqrt{n}$ and by $\mu(f)$…" | STEP | n ÷ √n = √n is left to me. | 1 |
| 31 | "Now try a coin that lands heads 51% of the time…" | CROWDED | New coin, μ and σ with no working, the answer, a ratio, a general rule and a footnote in one paragraph. "That is a rule" is drawn from two coins. The footnote's three approximations ("close to 2f", "close to f*²/2", "close to 1/4") cannot be checked by a reader with no series expansions. "The wait" is a new name. | 2 |
| 32 | "You can see it in the lab of Part 1.3: set $p = 0.51$…" | WORD | The box says nothing of a lab or its 100 gamblers, and the sentence does not say why 44 behind follows from "10,000 tosses" (500 tosses is a twentieth of the wait, so luck is still far bigger than growth). | 1 |
| 33 | Closed box: "There is a shortcut for the variance of any random variable…" and Table 2 | SYMBOL | $V_k$, $S_n$ and $S_0$ are never defined on this page. I can guess $V_k$ from the word order "the toss, the factor and the log factor"; $S_n$ I have to infer from "the fortune itself". | 2 |
| 34 | same box, as a whole | CROWDED | "Second moment", an unproved shortcut, a three-row table, "multiplies out to 1 + 2(p − q)f + f²" (uses p + q = 1 silently), the product rule for means, the mean fortune, its standard deviation, and then the point. Rows 1 and 3 of the table are not used in the argument. | 2 |
| 35 | same box, its title: "Why we measure luck on the log of the fortune, and not on the fortune itself" | WHY | I was never told that a choice was being made, and the section above measured luck as a factor on the fortune (×7.6). The reason arrives only in the last two sentences. | 1 |
| 36 | "Breiman's opening scene runs on a little past the lines that Part 1.1 quoted…" | WORD | Who Breiman is and what the scene was are not on this page. "Stake twice as much, and a winning game becomes a losing one" is not in the box and nothing on this page shows it. | 2 |
| 37 | same paragraph | WHY | The advice ("stake your edge") is Part 1.3's result. This page's own finding, that you must wait 97 tosses or 10,000, is missing from "What to do". | 2 |
| 38 | "Breiman calls a game **favorable** if some way of betting…" | CROWDED | A definition, "without limit, with probability 1", "the curve μ(f)" (never drawn here), its slope at 0 (a derivative nobody takes), the fair coin, and a forward pointer to Part 4, in one paragraph on a page about something else. | 2 |
| 39 | "Two things made this part easy. The friend paid even money…" | WORD | "The friend" and "the brink" are undefined here. The paragraph reads as the end of Part 1, but one more page follows. | 2 |
| 40 | "Try it yourself: the coin that lands heads 70% of the time, one last time" | LOST | "One last time" on the second-last page. | 1 |
| 41 | "## References" | WHY | The heading is followed by nothing I can see, while Breiman is named above with no citation. | 1 |

## Step 2. Problems

**1. A fair coin, 400 tosses.**
Mean = np = 400 × 0.5 = 200. Variance = npq = 400 × 0.5 × 0.5 = 100. Standard deviation =
√100 = 10. So 200 heads, give or take 10.
Passage: the two bullets "Means add" and "Variances add", and the sentence "The standard
deviation of the count is √(npq)". The page equips me fully.

**2. The 55% coin at even money, staking the edge.**
Edge = 0.55 − 0.45 = 0.10, so f = 0.1 (box, "The best stake").
σ = √(pq) × [log 1.1 − log 0.9] = √0.2475 × [0.0953 + 0.1054] = 0.4975 × 0.2007 = 0.0998.
μ = 0.55 × 0.0953 + 0.45 × (−0.1054) = 0.00501 (box, "The growth rate").
n = (σ/μ)² = (0.0998 / 0.00501)² = 397 tosses.
Rule for small edges: 4 / 0.1² = 400. They agree to within 1%.
Passages: the formula for σ(f), "n = (σ(f)/μ(f))²", and "the wait is about 4 divided by the
square of the edge". Equipped, provided I remember that `log` is the natural log (the box
says so once). Small trap: μ is a difference of two nearly equal numbers, so I need four or
five digits of each log, and the page does not warn me; with three digits I get a wait
anywhere from 350 to 450.

**3. "The SD of one toss is 0.49 heads, so the SD of 100 tosses is 49 heads."**
Wrong: standard deviations do not add, variances do. Variance of 100 tosses = 100 × 0.24 =
24, so the standard deviation is √24 = 4.9 heads. 49 would be right only if all hundred
tosses missed in the same direction together; in fact lucky and unlucky tosses partly
cancel.
Passage: "Standard deviations do *not* add…", which answers this almost word for word.

**4. After 500 tosses at the best stake on the 60% coin, can I still be behind?**
Yes. The page says so directly: "How likely is it that you are still behind after 500
tosses…? About 1.3%."
How unlucky: the gambler in the middle holds 23,600 times the start, and each missing head
divides by 1.5. I need 1.5^x = 23,600, so x = log 23,600 / log 1.5 = 10.07 / 0.4055 ≈ 25
heads short: 275 heads or fewer, where the middle is 300. The usual distance at 500 tosses
is 11 heads, so that is about 2.3 usual distances below the middle.
Passages: "one extra head multiplies your final fortune by 1.5", the paragraph "After 500
tosses the balance has changed", and the 1.3% sentence. Figure 1 agrees: at 500 tosses the
lower edge of the band is near $270, far above the $1 line, so being behind lies well
outside the band that holds two gamblers in three.
What is missing: the page never does this sum itself, so "25 heads short" and "2.3
standard deviations" are mine, and nothing on the page lets me turn 2.3 standard deviations
into a chance. The 1.3% has to be taken on trust. (I checked it: the exact binomial chance
of 275 heads or fewer is 1.30%.)

## Step 3. Explain it back

A toss is 1 for heads and 0 for tails, and it lands about √(pq) from its mean; that number
is the standard deviation, which is the root of the variance. When you add up independent
tosses the means add and the variances add, so the count of heads after n tosses is np give
or take √(npq): the luck grows only like √n. Each extra head at the best stake multiplies
your money by 1.5, so on the 60% coin after 100 tosses the usual luck (5 heads, ×7.6) is as
big as the growth (×7.5), and an ordinary unlucky gambler is back where they started. After
500 tosses growth is ×23,600 and luck only ×86, so growth has won, though about 1.3% of
gamblers are still behind. In logs, growth is n μ and luck is σ√n, and they are level at
n = (σ/μ)², which is 97 tosses on our coin and roughly 4 ÷ edge² in general, so a 51% coin
needs 10,000 tosses. A small edge is real, but you need a very long run before it shows.

## Step 4. Errors

I recomputed every number on the page (the two tables, 7.5, 7.6, 0.99, 23,600, 11, 86, 270,
0.199, 97, the 51% coin, 50.50, 285, the 64%, the 1.3%, and the three "Try it" answers).
**No arithmetic is wrong.** What is wrong or in conflict:

1. **"The rest of this section rests on that."** The section ends with that sentence. It is
   the rest of the page that rests on it.
2. **100 against 97.** The heading and the bold sentence say luck is as big as growth
   "after 100 tosses"; Figure 1, its caption and the summary say 97. Both are defensible
   (100 is the round number, 97 the exact one), but the page shows both before it explains
   either, and never says "about 100; 97 exactly".
3. **"Give or take 5" against "56 and 64".** The range quoted for "give or take 5" is give
   or take 4. It is correct (64.2% throw 56 to 64; 55 to 65 would be 73.9%), but it reads
   as a mistake. It then collides with the worked example: the gambler "with 55 heads",
   five short, is the page's picture of usual bad luck, yet 55 lies outside the 56-to-64
   range that the page has just called the usual range.
4. **Heading "One toss misses its mean by about 0.49" against Table 1.** The table shows
   the miss is 0.4 or 0.6 and never 0.49, and the plain average size of the miss is 0.48.
   The heading is true only once "standard deviation" has been accepted as the meaning of
   "about".
5. **Heading "What to do: stake your edge" against the page.** The section restates Part
   1.3's result and wraps up the whole of Part 1 ("Two things made this part easy", "one
   last time"), on page 4 of 5. The page's own conclusion, that the best stake needs 97 or
   10,000 tosses to show, is absent from the advice. A reader who has just learned that 44
   gamblers in 100 are behind after 500 tosses "although they are all making the best bet
   there is" is then told flatly to stake the edge.
6. **"Level" is never tied to a chance.** At 97 tosses about one gambler in six is still
   behind (exact: 16.5%; at 100 tosses 17.9%). The page gives 1.3% for 500 tosses and
   nothing for the level point, so "level" can be misread as "safe from here".
7. **The lab count, 44 of 100.** I cannot see the lab. The exact chance of being behind
   after 500 tosses at p = 0.51, f = 0.02 is 41.1%, so 44 is one run's count and not the
   expected one. If the lab's tosses are fixed, the sentence is fine; if they are random
   per visit, the reader will see a different number. Worth a check.
8. **"Growth" has two meanings.** $L_n$ is "your total growth" in the box and in the
   formula section, and it includes luck; two sentences later "growth moves it by n μ(f)"
   and "luck moves it by σ(f)√n" split that same $L_n$ into growth and luck.
9. **Box title "…on the log of the fortune, and not on the fortune itself"** against the
   section above it, which measures luck as a factor on the fortune (×7.6, ÷86). The two
   agree (a factor is a log in disguise), but the page does not say so.
10. **Empty References** heading under a page that names Breiman without a citation (as
    far as `page.md` shows).

Figure against text: the line passes about $7.5 at 100 tosses and about $23,600 at 500; the
band's lower edge is at $1 at 97 tosses and near $270 at 500; the upper edge is near $2
million at 500. All match the text. The band holds 66% of gamblers at 500 tosses (exact),
so "about two in three" is right. The cover is the same chart with a title.

## Step 5. Verdict

### The three places that most need work

1. **The closing section, "What to do: stake your edge" (three paragraphs).** It is the
   wrap-up of the whole Part sitting on the second-last page, it leans on five things the
   box never gave (Breiman's scene, the friend, the brink, "twice the stake loses", the
   curve's slope), and it ignores this page's own result. *Move it to Part 1.5*, where the
   Part actually ends. End this page on the three sentences and the exercise. If one line
   of advice must stay, make it this page's: "stake your edge, and expect to wait about
   4 ÷ edge² tosses before it shows."
2. **The section "After 100 tosses luck is as big as growth…".** The two numbers the whole
   comparison rests on, 7.5 and 23,600, arrive with no working; the 2p, 2q, p/q detour is
   never used; the text says 100 where the figure says 97; the paragraph jumps to logs
   before logs are set up; and "level" is never turned into a chance. *Cut* the 2p/2q/p/q
   sentence. *Show* 1.2^60 × 0.8^40 = 7.5 once. Say "about 100 tosses (97 exactly, next
   section)". Put the two chances side by side: about one in six behind at the level
   point, 1.3% at 500. Move "growth adds to the log" into the formula section.
3. **The definition of the standard deviation, and the first use of it.** The paragraph
   "What is the usual size of the miss?" carries seven moves and two new terms; the p-and-q
   algebra after it skips 1 − p = q and comes before the numbers; and "give or take 5 …
   between 56 and 64 … 64%" looks like an error. *Split* the paragraph in two (why the
   plain mean of the misses fails; then square, average, root), with one sentence on why
   squares. *Swap* the order so the 0.24 comes first and the letters second. *Replace*
   "give or take 5" with "give or take 4.9, so 56 to 64 heads", and say that the 64% is
   counted from the binomial. Use one word, "standard deviation" or "spread", not both.

Runners-up: the 51% paragraph (the small-edge rule is drawn from two examples and a
footnote this reader cannot check), and the closed box on the log of the fortune
($V_k$, $S_n$, $S_0$ undefined; too many new things; could lose its table).

### Ratings for this reader

- Clarity of the ideas: **7**
- Ease of reading: **6**
- Wish to read the next part: **6** (the page ends twice, and the second ending is about
  Part 2, so I am not sure what Part 1.5 is for)

### How long did the page feel?

Too long for 30 minutes. The main path without the closed boxes took me about 25 minutes
of careful reading, the "Try it" exercise another 8 to 10, and the two closed boxes another
10: 40 to 45 minutes in all.

- **Dragged:** the whole closing section; the closed box on the log of the fortune; the
  two footnotes; the general letters (p/q, pq × (q + p)) placed in front of numbers that
  already made the point.
- **Rushed:** where 7.5 and 23,600 come from; "means add, always"; the 64%; the 1.3%; the
  51% coin's μ and σ; the jump from two coins to "4 divided by the square of the edge".

Moving the closing section to Part 1.5 and cutting the log-fortune box to its last two
paragraphs would bring the page to about 30 minutes.

### The box "What you need from Parts 1.1 to 1.3"

**Was every item used?** Nearly. The game, the gambler in the middle, the mean, μ(f), the
best stake and $L_n$ are all used. One clause is not: "With probability 1, the average of
your log factors closes in on μ(f)" does no work in the argument (its only echo is the
definition of "favorable" in the closing section). The page is in fact about how fast that
closing-in happens, and never says so.

**Was anything used that neither the box nor the page told me?** Yes:

- that your money is the starting money times e^{L_n} (needed for 7.5 and 23,600);
- the name "factor" and the symbol $V_k$; the symbols $S_n$ and $S_0$;
- "fortune" as the word for your money;
- the lab of Part 1.3, its 100 gamblers, and what "behind" means there;
- Breiman, his opening scene, and the lines Part 1.1 quoted;
- "the friend";
- "the brink";
- that staking twice the edge turns a winning game into a losing one;
- "the curve μ(f)" and its slope at 0;
- Part 1.1's picture of the binomial "hill";
- "doubles about every 34 tosses" (stated in the opening, not derivable from the box);
- that the 70% coin has appeared before ("one last time").

The box is enough for the three middle sections. It is not enough for the closed box on
the log of the fortune or for the closing section.
