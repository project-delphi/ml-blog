# Review: Favorable Games, Part 1 (favorable-games-wealthy-friend)

Read: `page.md` whole (727 lines), `../sheet.md`, `cover.png`, the five `fig-*.png`, `tbl-rv.png`,
`play-5.png`, `play-sweep.png`. Computed with `work/check.py` and `work/check2.py` in the review folder.

Not available: page.md says of the first lab "The files lab*.png show it". The folder has no
`lab*.png`. I checked the first lab's arithmetic, but not what its picture shows.

An earlier report stood at the report path (written 17:19). I did not read it. A copy is at
`work/previous-report-1719.md` in the review folder.

Recomputed and found right, so the author need not look again: every number of tbl-crowd, tbl-dist,
tbl-five, tbl-logs, tbl-toss, tbl-spread and tbl-moments; 0.6^100 = 6.5e-23; 457 / 81 / 462; the six
lines of the simulation (they are the exact 60-heads values); 1.1623 and 1.0152; all five lines of
the seed-14 program; 0.01504; 4.50 and 3.4 million; 0.0201, 34 tosses, 0.0150, 0.0147, "about a
quarter" (25% and 27%); the brink 0.38939; 0.71; the first lab's 23,600, 0.93, 4e-19, 3e8, 2e16, 4e24;
the three answers on the 70% coin; 7.6, 0.99, 11, 86, 270; 64% (exact 64.2%); 1.3% (exact 1.30%);
0.199 and 97 tosses (exact 97.3); 0.0002, 0.02 and 10,000 on the 51% coin (exact 9,997); 50.50 and 285;
82 in 100 (exact 82.05%); the labels under fig-heads; "twice the best stake is always past the brink"
(mu(2f*) is below 0 for every p between 0.5 and 0.75, and 2f* is 100% or more above that); every
formula of tbl-rv on two other coins.

---

## Step 1. The reader's audit

No entry has severity 3. The reader can get through the whole post. The entries of severity 2 are
places where this reader rereads. Line numbers are those of page.md.

| # | Line | First words | Label | What is missing | Sev |
|---|---|---|---|---|---|
| 1 | 36 | "The bet is a share of what you hold *now*" | STEP | "The fraction `f` itself stays the same, because the coin is the same at every toss" gives a cause that is not one. You choose to keep f the same. "In Part 2 both will change" does not say which two things. | 1 |
| 2 | 59 | "Now read the second column. It shrinks by 40%" | STEP | 6 gamblers with $1,024 each give $6.14 per head, but the line above says $6.19. The reader who checks is stopped. See Step 4, E2. | 1 |
| 3 | 86 | "Read $P(X = x)$ as "the chance that" | CROWDED | Four ideas in one paragraph: how to read P(X = x), capital against small, "a number that we worked out from results", and "the chances add up to 1". Also the rule says a small letter is "a value that a random variable took", but the x of tbl-dist is a value X *can* take, and f, p, q, n are small letters that are neither. | 2 |
| 4 | 106 | "@fig-balance shows where the mean lies. Put a" | STEP | "a weight of 0.006 sits at $1,024. The plank then balances at $6.19": 0.006 × 1,024 = 6.14. See E2. | 1 |
| 5 | 152 | "This tells us who stands in the middle." | CROWDED | Five steps in one paragraph: the line by money is the line by heads, the binomial gives the chances, three counts, places 458 to 538, the conclusion. The binomial arrives with no reminder, for a reader who "remembers it roughly". | 2 |
| 6 | 161 | "**On this coin, the gambler in the middle throws" | STEP | The gambler in the middle is found once, after 100 tosses. From here on the post treats them as one person who is followed through time ("that is the one we will follow", "doubles their money about every 34 tosses", the straight line of fig-luck). Nobody says that the middle of the line is a different person after each toss. The first lab then shows a bold line that "climbs to thousands ... gives it all back", which fits the truth and not the picture the text built. | 2 |
| 7 | 241 | "That is the gambler in the middle. What" | WHY | The law of large numbers is promised ("we will get to it soon") and arrives 85 lines later, after logs and six new letters. The reader holds an open promise through the hardest stretch. | 1 |
| 8 | 265 | "Let's name the columns. The whole series uses" | CROWDED | Lines 265 to 297 give six symbols and five bold names in 30 lines: S_n fortune, V_k factor, W_k log factor, Z_n multiple, L_n total growth, then the average step. Z_n is used once more in the open text of this part. | 2 |
| 9 | 271 | "The small number under a letter counts tosses" | WORD | The small number stands low beside the letter, not under it. The letters box repeats "The small letter under a letter". Also S_0 is a capital letter that is known, against the rule of line 76, and the exception is stated only in the closed letters box. | 1 |
| 10 | 325 | "The share of heads jumps about at first," | STEP | "this always happens: with probability 1". The footnote of line 70 has just taught that "always" and "with probability 1" are not the same. | 1 |
| 11 | 348 | "The first row of the table shows why" | CROWDED, STEP | Three ideas (why the mean factor is 1.02, the gap of half a percent, the pairs). "60% of the money in the room grows by 10%" needs its reason: the coin does not know how rich its gambler is. The pairs account matches only on this coin. See E4. | 2 |
| 12 | 358 | "The letter $\mu$ is the Greek m, pronounced" | CROWDED, WHY | Seven sentences on notation: the name of the letter, the word "argument", two arguments, the semicolon form μ(f; p), and why p is left out. μ(f; p) is never used again in this part. The reader has just met the main formula and is taken away from it. | 2 |
| 13 | 362 | "What does it say about the gambler in" | SYMBOL | "That is their total growth $L_n$" uses the capital, the letter for a number not yet known, for the fixed number nμ(f). | 1 |
| 14 | 391 | "The slope of $\log x$ is $1/x$. So" | SYMBOL | μ′(f) appears with no word that the dash means "the slope of". | 1 |
| 15 | 418 | "The best stake is known as the **Kelly fraction**," | WORD | "the Kelly gambler" is used twice and never defined. "No way of betting has more than a small chance of ending up far ahead" is too vague to mean anything yet. | 1 |
| 16 | 432 | "Follow the curve past its peak. At $f" | STEP | Where 0.389 comes from is not said here. The answer (a computer finds it, Part 2) comes 14 lines later. The c of f_c is not explained. | 1 |
| 17 | 458 | "Now go through the three settings again and" | CROWDED, STEP | Six numbers in powers of ten and three comparisons in one paragraph. The open text has never said how the mean of a fortune is worked out for a stake below 100%. That is in a closed box 160 lines later. So the reader cannot check 3 × 10^8. | 2 |
| 18 | 503 | "In symbols, for any random variable $X$," | SYMBOL | X was the money of the all-in gambler (tbl-dist). Now it is any random variable. One mean stands inside another with no word of help. | 1 |
| 19 | 526 | "Standard deviations do *not* add. The standard deviation" | STEP | "To be 49 heads away from the mean, every toss would have to miss in the same direction" is not possible. See E5. | 1 |
| 20 | 528 | "So in 100 tosses you throw 60 heads," | STEP | "give or take 5" is followed by "between 56 and 64", which is 4 to either side. The reader expects 55 to 65. | 1 |
| 21 | 552 | "What is one extra head worth? It takes" | LOST | The stake is not named. "a factor of 1.2 replaces a factor of 0.8" arrives after 80 lines about one toss as 0 or 1, and the last factors the reader saw were 1.5 and 0.5. "at the best stake" comes one paragraph too late. | 2 |
| 22 | 558 | "Growth wins because it pulls the same way" | CROWDED, WORD | The paragraph holds the rule (four times as long, twice as far) and the description of fig-luck. "As with any bell-shaped spread" is a word and a rule (two in three) that the post has not given. | 2 |
| 23 | 573 | "At the best stake a tail is a step" | STEP | 0.1823 + 0.2231 = 0.4054, and the text prints 0.4055. A footnote repairs it. Print five digits in the text. | 1 |
| 24 | 603 | "Now try a coin that lands heads 51%" | WORD | "You can see it in the lab": the lab is 150 lines up. "the best bet there is" uses bet for the stake. | 1 |
| 25 | 631 | "Breiman calls a game **favorable** if some way" | CROWDED | A definition, a proof in two sentences for p above 1/2, the fair coin, and a pointer to Part 4. "every stake shrinks your money" is false for the stake 0. | 1 |
| 26 | 638 | "A distribution says which values a random variable" | LOST | Nine sentences in one paragraph. "as in the table of the first bet" names no table. q, h, μ(f), σ(f) and the bracket of the binomial are used in the table and not recalled here. See Step 2. | 2 |
| 27 | 636 to 691 | the two open boxes after "What to do" | WHY | The post has reached its conclusion. Then come 560 words and a table of seven rows of formulas, and 890 words of lab, all open. New facts arrive there for the first time (the binomial formula, the variance of the average step, the sign ∼, fortunes that are not independent). | 2 |
| 28 | 696 | "Capital letters other than $S_0$ are random: you" | SYMBOL | The column "On the 60% coin" holds entries that are not numbers of that coin ("$1 + f$ or $1 - f$", "$n\,\mu(f)$ on average", "closes in on $\mu(f)$"). | 1 |

Length. Counted with `work/check2.py`, without code and tables: 6,906 words of running text, 561 in the
open box of random variables, 886 in the open lab box, 49 in "Try it yourself", and 842 in closed
boxes. That is about 8,400 words in the open. The sheet says the parts have 4,200 to 5,600.

---

## Step 2. The table of random variables

### The opening lines and the caption

- "as in the table of the first bet" (line 638). No table has that name. It must be tbl-dist, which is
  the money after three tosses of betting everything. Write "as in @tbl-dist".
- The opening lines name p, f, n and S_0. They do not name q = 1 − p, the number of heads h (only the
  caption does), μ(f), σ(f) or the bracket of the binomial. The bracket is explained in the second
  bullet under the table, after the reader has met it twice.
- "@tbl-rv lists every random variable of this part" is not true. X, the money of the all-in gambler
  after three tosses (tbl-dist), has no row. Z_n, the multiple, which the post names and gives "a capital
  letter of its own", has no row either. It appears only inside the label of the last row. The sheet says
  that a new random variable goes into the table with its values, chances, mean and SD.
- The caption is right: the last three rows depend only on h.

### Row by row

All formulas were tried on the 60% coin (f = 0.2, n = 100) and on two other coins
(p = 0.7, f = 0.3, n = 37, S_0 = 2.5 and p = 0.55, f = 0.4, n = 12), by direct enumeration.

| Row | Symbol and words | Equation | Mean, variance, SD | Agrees with the body |
|---|---|---|---|---|
| 1. H_k | In the body under the same name (line 484). | Right. Chances p + q = 1. | p, pq, √(pq): right. 0.6, 0.24, 0.490: right. 0.490² = 0.2401. | Yes (lines 484 to 509). |
| 2. H_1 + ⋯ + H_n | In the body as a sum (line 521). It has no letter of its own. Its value is h. | Right. The chances add up to 1. The bracket is not explained until after the table. The body never gave this formula. It only said "the binomial distribution gives the chance". | np, npq, √(npq): right. 60, 24, 4.9 (exact 4.899): right. | Yes (line 528). |
| 3. V_k | Yes (line 268). | Right. | 1 + (p − q)f = 1.04, 4f²pq = 0.0384, 2f√(pq) = 0.196 (exact 0.19596): right. 0.196² = 0.0384. | The numbers agree with tbl-moments, which is in a closed box. The formulas 4f²pq and 2f√(pq) appear nowhere in the body. One clause would give them: V_k = (1 − f) + 2f H_k, a stretch by 2f. |
| 4. W_k | Yes (line 269). | Right. | μ(f) = 0.0201 (exact 0.020136), σ(f)² = 0.0395 (exact 0.039456), σ(f) = 0.199 (exact 0.19864): right. Note: 0.199² = 0.0396, not the printed 0.0395. Both are correct roundings. | Yes (lines 355, 584). |
| 5. W̄_n | Yes (line 291). | Right and complete. | μ(f) = 0.0201, σ(f)²/n = 0.000395 (exact 0.00039456), σ(f)/√n = 0.0199 (exact 0.019864): right. 0.0199² = 0.000396. | **The body never states the variance or the SD of the average step.** It gives only the sum (line 589). The first bullet under the table explains rows 2 and 6 and is silent on row 5. The lab's step 2 then uses "shrinks like 1/n" as known. |
| 6. L_n | Yes (line 283). | Right. "with the same chance" is clear. | nμ(f) = 2.01 (exact 2.0136), nσ(f)² = 3.95 (exact 3.9456), σ(f)√n = 1.99 (exact 1.9864): right. 1.99² = 3.96. | Yes (line 589). |
| 7. S_n | Yes (line 267). | Right. | S_0[1 + (p − q)f]^n = 50.50 (exact 50.505): right. Variance "about 81,000" (exact 80,972): right, **but a number only**. SD $285 (exact 284.55): right, **but a number only**. 285² = 81,225, fine with "about". | Agrees with the closed box at line 620. Nothing in the open text gives the mean of the fortune for a stake below 100%. |

Formula that is missing in row 7 (checked on the two other coins, to 12 digits):

    Var[S_n] = S_0² × { [1 + 2(p − q)f + f²]^n − [1 + (p − q)f]^(2n) },   SD[S_n] = its square root.

On the 60% coin at 20% the two brackets are 1.12 and 1.04, as in tbl-moments.

### The five bullets under the table

- Bullet 5 (line 659), "where the gambler holds $e^{2.01} = 7.49$ dollars". **Wrong as printed.**
  e^2.01 = 7.46. The 7.49 is e^2.0136, or 1.2^60 × 0.8^40. Write "$1.2^{60} \times 0.8^{40} = 7.49$", or
  "$e^{2.0136} = 7.49$". (The sheet: a printed sum must work out from its printed inputs.)
- Bullet 1: "That is how the second row comes from the first, and the sixth from the fourth". Right.
  Add the fifth: "The fifth row is the sixth divided by n. Dividing by n is a stretch, so its standard
  deviation is σ(f)√n / n = σ(f)/√n."
- Bullet 4: "Every other row is the toss, or the number of heads, in other units". S_n is not the number
  of heads in other units. It is (1 + f)^h (1 − f)^(n − h), and that is why its mean misbehaves. "is
  fixed by" in the next sentence is the right phrase.
- Bullets 2 and 3 bring new words after the conclusion of the post: the sign ∼, Bernoulli(p),
  Binomial(n, p), `math.comb`, and fortunes that are not independent. None is wrong.

### tbl-rv.png

- The first column is about 70 pixels wide. Row 2's label takes six lines, row 6's eight lines and row
  7's ten lines. Rows 6 and 7 are about three times as tall as row 1.
- Three labels break inside an equation: "W_k / = log V_k,", "L_n / = log Z_n / = n W̄_n,",
  "S_n / = S_0 Z_n,".
- Row 7's mean breaks in two: "S_0" on one line and "[1 + (p − q)f]^n" on the next.
- Row 7's variance breaks in two: "about / 81,000".
- The second column and the three last columns read well.

Fix: give the first column wider dashes (the sheet's own lesson), and shorten the labels to
"$L_n$, your total growth" and "$S_n$, your fortune". The equations "= log Z_n = n W̄_n" and "= S_0 Z_n"
can go into the second column, or into a row for Z_n.

---

## Step 3. The lab box "Press play"

### The opening lines

- Clear in the main. The three groups of columns match the lab's headers in both screenshots.
- "These are the small letters of this part: $h_k$, $v_k$, $w_k$ and so on" (line 671). The body never
  writes h_k, v_k or w_k. And h without a k is the number of heads in tbl-rv, so h_k and h are two
  things that differ by one small letter.
- **Conflict.** "So their average comes close to the mean, and it does not match it" (line 675). Step 4
  of the same box shows the hundred's average fortune at $14 million against a mean of $330 million,
  24 times less. Step 6 shows the hundred's average below $1 where the mean is enormous. The sentence
  is true of six rows and false of the seventh, and the seventh is the point of the box.
  Fix: "For six of the seven rows their average comes close to the mean. Step 4 is about the row where
  it does not."
- **UNSURE.** "one of the sliders, from the left end of its range to the right" (line 677). In
  play-sweep.png the axis runs from p = 0.40 to 0.80, the slider stands at 0.80, and the purple and green
  dots start at 0.60, where the slider stood. If Play had started at the left end there would be purple
  dots between 0.40 and 0.60 (the hundred's average there lies near the amber line, inside the
  picture). So Play seems to start where the slider stands. Then step 5's "The stake runs from 0 to 95%"
  needs the reader to drag the stake to 0 first, and the step does not say so. It may be that the
  screenshot was made in another way. Check it in the lab.
- The box does not say which line is the reader's. The lab's own caption says "the bold green line for
  you". One clause in the opening would do.

### The steps

| Step | Do / look / why | Agrees with the post and the screenshots | Problem |
|---|---|---|---|
| 1 | All three. | Yes. play-5.png shows tails, 2 heads, mean 3, variance 1.2, the values 0, 0.8, −0.223, and $0.74. | None. |
| 2 | Do and look. The why is missing. | The amber line at 0.0201 agrees. | It does not say that this is the law of large numbers of line 325, drawn a hundred times. "it is 0.0395 after one toss": after step 1 the reader stands at toss 5, where the row shows 0.00789 (play-5.png). They cannot see the value for one toss. The body never gave σ(f)²/n. |
| 3 | All three, but see the problem. | 3.95, 19.7, 10.07 and 4.44 agree with the formulas. The band in play-5.png ends near 5.6 to 14.5. | In step 2 the hundred lines close in. In step 3 they spread out. It is the same game. The step does not say how both can be true. This reader will ask. One sentence: "The total is n times the average. The average's spread shrinks like 1/√n, and n times that grows like √n." Also "the total growth is 10.07, give or take 4.44" should be "the mean of the total growth is 10.07". The reader's own is 11.28 (the log of $79,551). |
| 4 | All three. The best step. | Yes: 1.04^500 = 3.3 × 10^8. $79,551 is 303 heads. | None. |
| 5 | All three, in nine sentences and three actions. | Yes: with 58 heads in 100 the best stake for those tosses is (58 − 42)/100 = 16%. | It assumes that the row L_n is still chosen (it is, from step 3). See the UNSURE above on where Play starts. The moral of the green hill is not drawn. Add: "Nobody knows their own hill before the coins land." |
| 6 | All three. | The numbers agree with the body's claim. | **The moral uses the wrong word.** "a large stake makes the average rich and the gambler poor". In this box "average" is the hundred's average, and the step has just said that it "turns down, and at a stake of 82% it is below $1". What gets rich is the mean. Write: "a large stake makes the mean rich and the gambler poor. Even the average of a hundred gamblers cannot keep up with it." |
| last paragraph (3D) | Do and look. No why. | Cannot be checked: no screenshot shows it. | Candidate to cut. It teaches nothing new ("the hill again"). "it gets $n$ times as high as the tosses go by" is not a sentence the reader can follow. If it stays, make it step 7 and give it one point: "all your lines rise and fall together, because they are the same heads and tails". |

---

## Step 4. Errors and conflicts

**E1. Line 659 (table box, bullet 5), "where the gambler holds $e^{2.01} = 7.49$ dollars".**
e^2.01 = 7.46. Write 1.2^60 × 0.8^40 = 7.49 or e^2.0136 = 7.49.

**E2. Line 106, "After ten tosses a weight of 0.994 sits at $0, and a weight of 0.006 sits at $1,024.
The plank then balances at $6.19."** 0.006 × 1,024 = 6.14. The exact weight is 0.00605. The same clash is
at line 59: "about 6 of the 1,000 gamblers ... Each of them holds $2^{10} = 1{,}024$ dollars" gives
$6.14 per head, two lines after "$1.2^{10} = 6.19$". Fix: "a weight of 0.00605 sits at $1,024", and at
line 59 add "(6.05 to be exact, which is why the average is $6.19 and not $6.14)" or drop the check.

**E3. Heading at line 72, "One gambler has that average too: a random variable and its mean".**
Read alone it says that a gambler holds the average. Its own section says the opposite: "The gambler
ends with $8 or with nothing, and never with $1.73", and "the plank balances at $1.73, where no gambler
stands". Fix: "The same average, worked out for one gambler: a random variable and its mean".

**E4. Line 348, "Every pair like this costs you 1%, which is half a percent per toss."** It is offered
as the account of "the missing half a percent". It matches on this coin only. Computed: at p = 0.6,
f = 0.1 the mean factor is 1.0200 and the middle factor 1.0152, a gap of 0.48%. At p = 0.9, f = 0.1 the
gap is 0.19%, and at p = 0.75 it is 0.38%, while "a pair costs 1%" stays at 0.5%. The reason: not every
toss is half of a pair. The gambler in the middle has 6 heads and 4 tails in ten tosses, so four pairs
and two heads left over: 0.99^4 × 1.21 = 1.1623. Fix: "The gambler in the middle has four such pairs
in every ten tosses. They cost about 4% in ten tosses. That is most of the gap."
In the same paragraph, "60% of the money in the room grows by 10%" needs "because a coin does not know
how rich its gambler is".

**E5. Line 526, "To be 49 heads away from the mean, every toss would have to miss in the same
direction."** If every toss misses upward you have 100 heads, 40 from the mean. If every toss misses
downward you have none, 60 from the mean. Neither is 49, and 11 heads is 49 away with the tosses
missing in both directions. Fix: "Adding the standard deviations would be right only if the tosses
all missed together, all high or all low. In fact the lucky tosses and the unlucky ones partly cancel."

**E6. Line 675 against lines 686 and 688 (lab box).** "their average comes close to the mean" against
$14 million and $330 million. See Step 3.

**E7. Line 688 (lab box, step 6).** "a large stake makes the average rich" against "The hundred's
average ... turns down, and at a stake of 82% it is below $1" in the same step. See Step 3.

**E8. Line 638, "@tbl-rv lists every random variable of this part".** X and Z_n have no row. See Step 2.

**E9. Line 696 (letters box), "(Part 5 has a growth rate that is random, and it gets a capital Greek
letter.)"** The sheet rules: "No capital mu", and Part 5's rate is written μ(2G_n − 1). Cut the sentence.

**E10. Line 677 against play-sweep.png. UNSURE.** See Step 3.

**E11. Caption of fig-luck, "Luck and growth are exactly level after 97 tosses".** The two are level at
97.3. Drop "exactly". (The body says "after 100 tosses luck is as big as growth", counting 5 heads
for 4.9. The two agree well enough.)

**E12. Line 631, "On a fair coin the curve starts level and then only falls, so every stake shrinks your
money."** Not the stake 0. Write "every stake above 0".

**E13. Line 325, "says that this always happens: with probability 1".** Cut "always". The footnote of
line 70 taught the difference.

**E14. Line 36, "The fraction `f` itself stays the same, because the coin is the same at every toss."**
The coin does not make the fraction stay. Write: "In this part you keep the same fraction on every
toss. The coin never changes, so you have no reason to change it."

Checked and found consistent: every other heading against its section; fig-allin, fig-balance,
fig-heads, fig-growth and fig-luck against their captions and the sentences about them (bars, labels,
the six purple dots, the brown dot at 38.9%, the lower edge back at $1 near 97 tosses, the band from
about $270 to about $2 million at 500 tosses); the 50% example against the bold rule of line 444; the
70% exercise against the rules it uses; the 51% coin against "a hundred times longer" (97 against
9,997).

Cover: cover.png shows the answer (20%, the brink at 39%) above the first paragraph, before the question
has been asked. That is a choice, not an error. Its words break the series' rules (Step 5).

---

## Step 5. The series' rules

1. **"Kelly fraction"** (line 418: "The best stake is known as the **Kelly fraction**", and the letters
   box: "the best stake, or Kelly fraction"). The sheet fixes "best stake or Kelly stake".
2. **"the Kelly gambler"** (line 418, twice). A word of Part 2 by the sheet, used here with no
   definition.
3. **"bell-shaped"** (line 558: "As with any bell-shaped spread"). The sheet gives "the bell" to
   Part 7.
4. **bet for stake.** Line 603: "although they are all making the best bet there is". Cover: "bet 20%:
   fastest growth", "bet over 39%: the fortune shrinks to zero", "fraction of the fortune bet on each
   toss". The cover also says "growth per toss" for the growth rate.
5. **A capital Greek letter is promised** (line 696). The sheet: "No capital mu". See E9.
6. **Random variables with no row in tbl-rv:** X and Z_n. See E8.
7. **Random variables with no symbol of their own:** the number of heads (written only as the sum
   H_1 + ⋯ + H_n, with the value h), and the share of heads (line 325, "the share of heads closes in on
   the chance of heads").
8. **Capital for a known number:** S_0 (the exception is stated only in the closed letters box), and
   "their total growth $L_n$" for the fixed number nμ(f) at line 362.
9. **One new idea per paragraph** is broken at lines 86, 152, 348, 358, 458, 558 and 638 (Step 1).
10. **"A lab task may only name what the picture shows"**: the lab's step 2 quotes the variance of the
    average step "after one toss", which the reader at toss 5 cannot see.
11. **"A printed sum must work out from its printed inputs"**: E1, E2, and 0.1823 + 0.2231 = 0.4055 at
    line 573 (repaired by a footnote).
12. **Length**: about 8,400 words in the open against the sheet's 4,200 to 5,600.

Kept: no "in the mean" anywhere; every average has the long bar; no capital mu in the text; "typical"
once, for the gambler in the middle; "the usual distance" and "give or take" as fixed; "favour"
outside the defined word; the closer has eleven words; the letters box is closed; "Try it yourself" is
on a new coin with closed answers; "edge" is defined here as p − q, which agrees with Part 2's po − 1
at even money.

---

## Step 5b. The general case first

### The table

- **Row 7, variance and standard deviation: numbers only.** The formula is in Step 2. It holds on
  the two other coins.
- Rows 4, 5 and 6 are in letters, but μ(f) and σ(f) are names, and the box does not repeat what they
  are. Add one line to the opening: "μ(f) = p log(1 + f) + q log(1 − f) is the growth rate, and
  σ(f) = √(pq) × [log(1 + f) − log(1 − f)]."
- All other cells give the formula first and the number under it.

### The body

p and q arrive at line 352. A rule above that line can only be put in letters by a sentence after it.
Each form below was tried on a second coin (p = 0.7, and where a stake is needed f = 0.4 or 0.3).

| Line | The page, in numbers | The general form | Second coin |
|---|---|---|---|
| 57, 68 | "It grows by 20% at every toss"; "chance $0.6^n$"; "Every dollar you bet earns 20 cents on average" | Betting everything: the average is (2p)^n and the chance of still holding money is p^n. Every dollar bet earns p − q on average. | p = 0.7: (1.4)³ = 2.744 = 8 × 0.343 |
| 348 | "the average fortune grows by 2% a toss" | The mean factor is 1 + (p − q)f: the edge times the stake. (It is in tbl-rv only.) | 0.7 × 1.4 + 0.3 × 0.6 = 1.16 = 1 + 0.4 × 0.4 |
| 423 | "μ(0.2) = 0.6 log 1.2 + 0.4 log 0.8 = 0.0201" | μ* = μ(f*) = p log(2p) + q log(2q), because 1 + f* = 2p and 1 − f* = 2q. | 0.7 log 1.4 + 0.3 log 0.6 = 0.0823 |
| 426 | "0.693/0.0201 is about 34" | The gambler in the middle doubles every log 2 / μ(f) tosses. | 0.693/0.0823 = 8.4 |
| 434 | "a quarter of your money is gone" | One head and one tail leave (1 + f)(1 − f) = 1 − f² of your money. It also covers the "0.99" of line 348. | f = 0.1: 0.99; f = 0.2: 0.96; f = 0.5: 0.75 |
| 552 | "1.2/0.8 = 1.5" | One extra head multiplies the fortune by (1 + f)/(1 − f). At the best stake that is p/q. | 1.4/0.6 = 2.33 = 0.7/0.3 |
| 458, 620 | "The mean of $S_n$ is $1.04^n$ ... its second moment is $1.12^n$" | S_0 [1 + (p − q)f]^n and S_0² [1 + 2(p − q)f + f²]^n. At the best stake: (1 + f*²)^n and (1 + 3f*²)^n. | p = 0.7, f = 0.3, n = 37: 165.58 by formula and by enumeration |
| 603 | "The edge is ten times smaller ... and the wait is a hundred times longer" | At the best stake the wait is about 16pq/(p − q)² tosses, or roughly 4 divided by the edge squared. **Approximate.** Exact against 16pq/(p − q)²: 9,997 and 9,996 at 51%; 397 and 396 at 55%; 97.3 and 96 at 60%; 22.3 and 21 at 70%; 8.3 and 7.1 at 80%. Say "about", and only for small edges. | as listed |

Stated in letters already, nothing to do: the gambler in the middle throws a share p of heads (line 362),
μ(f), f* = p − q, the edge, the variance pq, np and npq, σ(f), n = (σ/μ)², "twice the best stake is past
the brink".

---

## Step 6. Verdict

### The five places that most need work, worst first

**1. The box of random variables (lines 636 to 660).** It has a wrong number (E1), a false "every"
(E8), a reference to a table that does not exist under that name, a symbol explained after its use, a
row whose formula the post never gave (the variance of the average step), a row with no formula at all
(the variance of the fortune), and a first column too narrow to read. Fixes, all small:
- Break the opening into three short paragraphs. Second paragraph, new: "Four letters come back from
  the text. q = 1 − p is the chance of tails. h is the number of heads. μ(f) is the growth rate and σ(f)
  is the standard deviation of one log factor. The bracket in the second row counts the ways to choose
  which h of the n tosses are the heads."
- "as in @tbl-dist" for "as in the table of the first bet".
- "lists the random variables that the rest of the series uses", or add rows for Z_n and X.
- Row 7: put the formula of Step 2 above "about 81,000".
- Bullet 1: add the sentence on the fifth row (Step 2).
- Bullet 5: 1.2^60 × 0.8^40 = 7.49.
- Wider dashes for the first column, shorter labels.
- Think about closing the box (collapse="true"), as the letters box is closed. It is reference
  material, and it stands between the conclusion and the closer.

**2. The lab box (lines 664 to 691).** Two sentences contradict the steps they stand beside (E6, E7),
and the link between steps 2 and 3 is missing. Fixes: the two rewordings of Step 3; one sentence in
step 3 on how the average can close in while the total spreads; in step 2 "it was 0.0395 for one toss.
It is 0.0079 now, at toss 5, and 0.000395 at toss 100"; cut the 3D paragraph or make it a step with one
point; check where Play starts on a slider (E10).

**3. The run of new letters, lines 265 to 297 and line 358.** Six symbols in thirty lines, then seven
sentences about brackets and a semicolon. Fixes: replace the prose of lines 265 to 287 by a small table
with three columns (letter, name, which column of tbl-logs it is), and keep the three displayed
equations under it. At line 358 cut from "The number in the brackets is called" to "on the right", and
keep: "We write μ(f) because the growth rate depends on the stake f. It depends on the coin too, but
the coin stays the same while we try one stake after another, so we leave p out."

**4. Line 348, "The first row of the table shows why".** Three ideas and an account that works on one
coin only (E4). Fix: split in two paragraphs. First: the mean factor is 1.02 because a coin does not
know how rich its gambler is, so 60% of the money grows and 40% shrinks. Second: the middle gambler,
the pair that leaves 0.99, "four such pairs in every ten tosses", "most of the gap".

**5. Lines 552 to 558, the worth of an extra head.** The stake is missing where the reader needs it,
and "bell-shaped" is not theirs. Fixes: start line 552 with "Go back to the best stake of 20%. A head
multiplies by 1.2 and a tail by 0.8." Replace "As with any bell-shaped spread, it holds about two
gamblers in three" by "It holds about two gamblers in three, like the 56 to 64 heads above." Move the
two sentences about fig-luck into a paragraph of their own.

Next in line: one sentence at line 161 that the gambler in the middle is whoever stands in the middle
at that moment, not one person (audit 6); the heading of line 72 (E3); line 526 (E5); the two
6.14-against-6.19 sums (E2); split line 86 (audit 3) and line 152 (audit 5).

### Ratings for this reader

- Clarity of the ideas: **7**
- Ease of reading: **6** (the text up to "What to do" would get 7; the length and the two open boxes after
  the conclusion take one off)
- Wish to read the next part: **7**
