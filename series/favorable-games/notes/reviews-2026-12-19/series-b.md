# Series review B: words, promises and the road through the fourteen posts

Scope: `digest.md`, `variables.md`, `landing.md`, `parts.yml`, `sheet.md` read in full. The
fourteen `page.md` files searched by word, letter and promise, and read at every opening,
every closing and every passage a search found. Line numbers are lines of `page.md`.
Tags: P1 to P10 are the parts. MH = `kelly-many-horses`, CUT = `kelly-where-the-cut-hides`,
OVL = `kelly-overlapping-bets`, MV = `kelly-and-mean-variance`.

Each finding: where, the exact words, what conflicts, the fix. Worst first inside each group.

---

## A. Errors: one post says what another post does not do

### A1. Parts 1 and 2 promise a capital letter that Part 5 refuses

- P1 `favorable-games-wealthy-friend` line 696 (box "Every letter so far"):
  "(Part 5 has a growth rate that is random, and it gets a capital Greek letter.)"
- P2 `favorable-games-fractions` line 481:
  "Part 5 meets one, and gives the random growth rate a capital letter."
- P5 `favorable-games-magnitude` lines 420 to 426 writes $\mu(2G_n - 1)$ and says:
  "This one is random, and still it needs no new letter."
- `sheet.md` agrees with Part 5: "No capital mu."

Fix, in P1 and P2 (Part 5 is right):
- P1: "(Part 5 has a growth rate that is random. It keeps the letter $\mu$, and the random
  thing is the stake inside the brackets.)"
- P2: "Part 5 meets one. Its growth rate is random because its stake is random. It still
  keeps the letter $\mu$."

### A2. "A cut of 5%" is three different numbers in four posts

- P2 line 385: "With a cut of 5%, they hand over $1 for every $1.05 that they owe you."
  So the odds are divided by 1.05. The book is 1.05.
- P8 `favorable-games-boosted-trees` line 606: "it takes a cut of 5%. Then it divides its
  odds by 1.05."
- MH line 69: "The extra 0.054 is the cut." (book minus 1)
- CUT line 38 and its table of letters: "the cut = 1 − 1/β", "$1 - 1/\beta$ | the cut".
  By this rule the cut of Parts 2 and 8 is 4.8%, and the cut of MH is 5.1%.
- CUT breaks its own rule twice. Caption of `tbl-ways` (line 179): "Three ways to take a
  cut of 5.4% out of the odds 1.95, 3.80 and 3.60." By line 38 that is 5.1%.
  Line 41: "A book of 1.40 is a cut of 29%". Line 59: "A book of 1.40 is a cut of 28%."
  (1 − 1/1.40 = 28.6%.)

Fix, in CUT (the later post), plus one word in MH:
- CUT, after line 41, add: "Parts 2 and 8 and *Many Horses, One Wallet* measured the cut in
  the first way. There a cut of 5% meant a book of 1.05. From here on this post uses the
  second way."
- CUT caption: "Three ways to take the cut out of the odds 1.95, 3.80 and 3.60, a book of
  1.054."
- CUT lines 41 and 59: print the same number in both. If the book in the middle is 1.40,
  write 29% in both.
- MH line 69: "The extra 0.054 is one way to measure the cut."

### A3. The letter $c$ is the cut in Part 2 and the commission in the companions

- P2 line 556 (lab): "Set *Play moves* to *the cut, c*".
- CUT line 67 and table of letters, OVL table of letters: "$c$ | the commission of an
  exchange, as a share of your winnings". `sheet.md`: "the *commission* $c$".
- These are different things. A cut of $c$ divides the odds by $1 + c$. A commission of $c$
  turns odds of $o$ into $1 + (1 - c)(o - 1)$.

Fix: in the lab of P2 name the slider "the cut" without a letter, and drop the ", c" in P2
line 556. (If the widget label cannot change, CUT must say: "In the lab of Part 2 the letter
$c$ stood for the cut. Here it is the commission.")

### A4. The one claim is stated too strongly in five places

The agreed sentence (landing page, P1 line 418, P3 line 9, P7 line 397, P9 line 13, P10
line 738): "No way of betting has more than a small chance of ending up far ahead of the
Kelly gambler."

1. MV line 232: "Parts 3 to 5 proved that in the long run nobody's money gets far ahead of
   the Kelly gambler's, whatever they like." Two faults. "Nobody gets far ahead" is false:
   the all-in-once gambler of P3 line 419 ends 67% richer with a chance of 60%. And the
   proof is in Parts 3 and 4 (P1, P7 and P9 all say so), not 3 to 5.
   Fix: "Parts 3 and 4 proved that no way of betting has more than a small chance of ending
   up far ahead of the Kelly gambler, whatever the bettor likes."
2. `landing.md` line 38: "They show why nobody gets far ahead of Kelly". The same page says
   it correctly four paragraphs earlier.
   Fix: "They show why nobody has more than a small chance of getting far ahead of Kelly".
3. P2 line 518: "Could one of them leave a Kelly gambler further and further behind? Leo
   Breiman, whose 1961 paper this series follows, proved that nobody can." This is a third
   wording, and "nobody can" is the form that `sheet.md` forbids for a chance of 0.
   Fix: "Could one of them end up far ahead of a Kelly gambler? Leo Breiman, whose 1961
   paper this series follows, proved that no way of betting has more than a small chance of
   that."
4. P1 line 9: "Leo Breiman proved which share is best in the long run". Best for what is not
   said, and it is not what Breiman proved (Kelly found the share, P1 line 418 says so).
   Fix: "In 1961 the statistician Leo Breiman studied the share that makes your money grow
   fastest. He proved that no other way of betting has more than a small chance of ending
   up far ahead of it."
5. P6 `favorable-games-race`: heading "## Nobody beats Kelly by more than a few tosses",
   line 329 "Nobody beats Kelly by more than a fixed number of tosses.", line 356 "no
   strategy beats Kelly by more than $\alpha$ tosses", line 373 "nobody beats Kelly by more
   than one overshoot", and the closing line "Nobody. Saves. Much." All four are true only
   of the mean. The same part says that one race takes 690 tosses give or take 260, so
   single races beat Kelly's by hundreds. P10 line 740 and `parts.yml` say it correctly
   ("on average").
   Fix: heading "## On average, nobody beats Kelly by more than a few tosses". Line 329:
   "On average, nobody beats Kelly by more than a fixed number of tosses." Line 373: add
   "on average". The closing line can stay.

### A5. Bets That Overlap quotes a remedy that Many Horses never gave

- OVL line 255: "The remedy is the same as in *Many Horses, One Wallet*: test your chances
  on races that they have not seen, before any money follows them."
- MH has no such advice. Its only remedy is at line 304: "stake less than the rule says."
  The word "test" appears in MH only for a horse and for a program.

Fix, in OVL: "The remedy of *Many Horses, One Wallet* was to stake less than the rule says.
There is a second one. Test your chances on races that they have not seen, before any money
follows them."

### A6. Kelly and Markowitz gives the brink to the wrong part

- MV line 214: "Part 2 found where that ends for the coin, and called it the brink".
- The brink is named in P1 line 432: "This is the **brink** that the simulation hinted at".
  Part 2 found the rule of "about twice".

Fix, in MV: "Part 1 called the stake where that ends the brink. Part 2 found the rule: at
about twice Kelly's stake the growth is gone."

### A7. Part 7 promises two tools for Part 8, and Part 8 names neither

- P7 `favorable-games-sawtooth` line 564: "Two tools come along. One is the rule of Part 2:
  look at the bet in front of you, work out its best stake, and bet that. The other is from
  Part 5: if you have to guess a chance, your mistakes have a price, and the prices add up."
- P8 opens with a new rule ("On every horse, bet its chance"). Part 2's rule comes only in
  half a sentence (line 91) and in a closed box (line 614). Part 5 is named once, for the
  learner (line 9). The word "shortfall" is not in Part 8 at all. So the reader waits for
  two tools and never meets them.

Fix, in P8 (two reminders, where the tools are in fact used):
- After the rule at line 13: "Part 5 gave every wrong stake a price, the shortfall, and the
  prices added up. The log-loss does the same for a forecast. What you lose against a
  gambler who knows the true chances is your log-loss minus theirs."
- At line 127, after the coin as a race: "So the rule of Part 2 is still here. For a coin,
  to bet the chances and to stake the edge over the profit are the same bet."

### A8. Part 7 says the paper is finished, and Part 10 says its real game is still to come

- P7 line 560: "With this theorem we have read the whole paper."
- P10 `favorable-games-spy-leaps` line 19: "This is the game that Breiman's paper is really
  about. We have kept it for the last part." OVL line 70 says the same.
- The link is only in footnotes (P3 line 450, P4 line 483).

Fix, in P7: "With this theorem we have read the whole paper, for a coin. Breiman's own game
has more outcomes, and several bets at once. Part 10 plays it."

### A9. Part 9 introduces the variance as a new word

- P9 `favorable-games-sp500` line 101: "The square of the standard deviation has a name of
  its own. It is called the **variance**."
- The variance is defined in bold in P1 line 501, and it has a column in every table of
  random variables since Part 1.

Fix, in P9: "The square of the standard deviation is the variance, which you know from
Part 1."

### A10. The page that gathers the fourteen tables has broken text and two broken links

`_series/variables.md` (written by `rv_tables.py`):
- line 254: `../../../posts/../../posts/kelly-overlapping-bets/#tbl-orders`, and line 258:
  `../../../posts/../../posts/kelly-overlapping-bets/#fig-hold`. Every other link on the
  page is `../../../posts/<slug>/`. These two leave the site.
- line 75: "in several forms. the table lists them." Line 178: "the *usual move*. the table
  lists the random variables of this part." A sentence starts with a small letter where
  `@tbl-rv` was replaced.
- line 127 opens Part 6 with "All of them belong to the Kelly gambler." The sentence that
  said what "them" is was cut.
- line 22 defines the mean as "the average over very many repeats". Part 1 line 715 defines
  it as "each value times its chance, added up". Use Part 1's words.

Fix in the generator: start the replaced reference with a capital after a full stop, keep
the noun in Part 6 ("All the random variables of this part belong to the Kelly gambler"),
and build the two links like the others.

---

## B. The pattern of a part (lens 6)

Expected order: box of random variables, lab box, table of letters, closing line.

1. **Parts 8, 9 and 10 have no table of letters.** P8 goes from the lab (line 690) to the
   closing line (692). P9 and P10 the same. Yet Part 8 brings $p_i$, $o_i$, $I$, $D_i$,
   $Q_k$, $U_k$, $\overline{w}_n$. Part 9 brings $Y_d$, $C_d$, $\overline{y}$, $s$. Part 10
   brings $\lambda_j$, $\boldsymbol\lambda$, $o_{ij}$, $D$, $\overline{d}$. Parts 2 to 7 and
   all four companions have the table. Fix: add "The letters of this part, in one table" to
   P8, P9 and P10.
2. **Part 9: the paragraph about Part 10 stands after the lab.** Line 585 ("There is one
   bet in this part that nobody can avoid …") sits between the lab box and the closing line.
   In every other part this paragraph closes the last main section, before the box of random
   variables. Fix: move it to the end of "Stay on the left side of the hill".
3. **Part 10: a whole section stands after the lab.** "## Ten parts in ten sentences" (line
   731) comes after the lab box. So the two boxes cut the argument in two. Fix: move the
   section up, before "Try it yourself", or before the box of random variables.
4. **Part 4's table of random variables has no column for the standard deviation.** It has
   four columns. All thirteen others have five, and `landing.md` promises "its mean, its
   variance and its standard deviation". Fix: add the column.
5. **Part 1's titles differ.** "Press play, and every row of the table moves" against
   "Press play: …" in thirteen posts. "Every letter so far, in one table" against "The
   letters of this part, in one table". Small. Either is fine if it is a choice.
6. **Where the paragraph about the next part sits.** P1, P2, P3, P5: last main section.
   P4 (line 557): a loose paragraph after "Answers". P6, P7, P8: before "Try it yourself".
   P9: after the lab. Choose one place.
7. Table-of-letters opening line. P2 to P7 say which letters keep their meaning. MH says
   "The letters of the series keep their meaning." CUT, OVL and MV say nothing.

---

## C. One word, one meaning (lens 1)

1. **P9: "the risk" and "the usual move" are one number with two names.** Line 19: "The
   other number is the risk." Line 49 names it "**The usual move.**" Line 103 calls its
   square the variance. "Risk" then runs through 27 places and two headings. It is never
   said that the risk is the usual move. P10 lines 213 and 527 inherit "the risk". Fix at
   P9 line 49: "**The usual move.** This is our measure of the risk."
2. **P10: "prize" is Part 2's "odds", and the word "odds" is never used.** Line 96: "Only
   the prize gets larger and larger. … a winning dollar brings back $11." Line 116: "For a
   prize of $20 it is $0.1 - 0.9/19$". So the prize counts your own dollar, exactly like
   the odds $o$ of Part 2. Line 637: "its price divided by its prize". Fix at line 96: "In
   the words of Part 2 these are odds of 11. In this part we call what a winning dollar
   brings back the prize."
3. **P10 line 275: "the payouts $o_{ij}$".** `sheet.md` rules out "payout". The same box
   defines $o_{ij}$ as "what $1 in bet $j$ becomes". Fix: "the amounts $o_{ij}$".
4. **MH line 456: "The edge is small, and the luck is large."** The number that follows is
   the growth rate, 0.0040 per race. Byte's edge in this post is 0.14. CUT line 291 says it
   correctly ("The cut shrinks the growth more than the luck"). Fix: "The growth is small,
   and the luck is large."
5. **"Fortune" and "money".** P1 line 267 defines $S_n$ in bold as "your **fortune**" and
   uses the word 34 times. Parts 2, 3 and 7 to 10 never use it. P3's table of letters has
   "$S_n$ | the money of the gambler". P4 line 487 has to translate Breiman's "fortune".
   Fix: P3's table: "$S_n$ | the gambler's money after $n$ tosses (the fortune of Part 1)".
6. **"Bookmaker" and "the Market" in P8.** Line 29 "A bookmaker pays odds", line 70 "this
   bookmaker", line 133 "the bookmaker's odds", then line 135 "the **Market's chance**" and
   "The Market" from there on. It is never said that they are the same party. MH then mixes
   both. Fix at P8 line 135: "From here on we call whoever offers the odds the Market, with
   a capital M."
7. **"Bet half" is explained twice in different words, with no link.** P8 line 530: "If you
   bet half, you bet as if your forecast were the average of your model's and the Market's."
   P9 line 283: "If you bet half of Kelly's stake, you bet as if your edge were only half as
   large as in the past." Both are true and they are the same fact, but Part 9 never names
   Part 8. P8 calls it "half Kelly", P9 "the half stake", MV line 121 "Half Kelly" with a
   pointer to Part 9 only. Fix at P9 line 283: "Part 8 called this half Kelly. There it
   meant: bet on the average of your forecast and the Market's. That forecast has half your
   edge, so it is the same rule."
8. **"Challenger" and "rival".** P3 line 166: "From now on you are the challenger". The
   word never comes back. P3's own exercise (line 426), P4 (59 times) and P6 say "rival",
   and there the rival is a third person, not "you". Fix at P3 line 166: "From now on you
   are Kelly's rival".
9. **"Kelly's rule" is never introduced.** The landing page says "known today as Kelly's
   rule". Part 1 names the "**Kelly fraction**" (used three times in the series). The first
   "Kelly's rule" in a part is P7 line 13. Fix at P1 line 418: "Staking it on every toss is
   called Kelly's rule."
10. **"The Kelly gambler" before its definition, and of two parts.** P1 line 418 uses it.
    P2 line 498 defines it in bold. P3 line 21: "the Kelly gambler of Part 2, who stakes
    20%". P8 line 127: "the Kelly gambler of Part 1". Fix at P1 line 418: "It compares the
    gambler who stakes the Kelly fraction, the Kelly gambler, with everybody else". P3 line
    21: "the Kelly gambler, who stakes 20% on this coin".
11. **A friend who bets.** CUT line 11: "You and a friend each put $10 on the table".
    `sheet.md`: "a *friend* only takes the bets". Fix: "You and a classmate".
12. Small. "long shot" (P2 line 46, P10 line 94, MH line 424) against "longshot" (MH line
    257, CUT, OVL). "peak" in Part 1 (five times) against "top" everywhere else. Lab tiles
    "Growth per race" / "growth per toss" (P8 line 689, CUT line 306, MV line 281) for what
    the text calls the growth rate. "The gap" is Part 5's fixed word, and CUT lines 79 to 92
    use it for the distance between two prices. Landing page: "a best bet", "the best bet
    for one coin", where the series says "best stake".

Checked and found consistent: stake (fraction) against bet (dollars), edge (one meaning,
apart from MH line 456), growth rate (never a total), "typical", "on average" against "the
mean", "share" (never a piece of the fund), the rule for bets on tails, the upside-down
"gap" of Part 5, "shortfall", "stepping stones" (Part 7 gives the word to Part 6 correctly).

---

## D. Reminders that do not match (lens 2, lesser)

1. P10 line 527: "Part 9 called the past a good teacher of the risk." P10 line 213: "The
   past can teach you the risk". Part 9 says the opposite of the old past (line 295: "So an
   old decade is no good teacher of the risk either") and its heading says "The last
   month". Fix: "Part 9 called the last month a good teacher of the risk."
2. P8 line 506: "In Part 2 we had a cure for stakes that are too large: bet less." Part 2
   has no cure. It has a warning ("Do not stake much more than that", line 516). Fix: "Part
   2 warned against stakes that are too large. So bet less."
3. P6 line 286: "We know from Part 5 that no stake has a better growth rate than Kelly's."
   Parts 1 and 2 found that. Part 5 gave the difference a name. Fix: "We know from Part 2
   that no stake has a better growth rate than Kelly's, so a shortfall is never below 0."
4. P9 line 563: "the weighted average of Part 1". Part 1 never says "weighted average". Its
   words are "each value times its chance, added up". Fix: use those words.
5. P10 line 125 and summary line 744: "the best stake is never larger than your chance of
   winning". The condition "as long as you don't borrow" is only in the footnote. One part
   earlier the best stake was 265% on a coin with 51.6%. Fix: put "if you don't borrow" in
   the bold sentence.
6. P3's closing heading says "Breiman's theorem" with no number. Part 4 calls it Theorem 2,
   Part 5 has "the third theorem", Part 6 "Theorem 1". Fix: "Breiman's Theorem 2, and the
   half that is still missing".

Checked and kept: every other "Part N showed / will show" in the digest (about 150). In
particular P1→P2 (brink, binary search), P1→P4 (fair coin, P4 line 481), P2→P3 (the puzzle,
6.19 and 0.6%), P3→P4 (the proof, the swinging), P4→P5 (Theorem 3), P5→P6, P6→P7, P8→P9,
P9→P10 (the Market's forecast in the price), all numbers quoted across parts (0.0201, 7.49,
38.9%, 0.0054, 686.13, 690, 265% and 270%, 9.3% and 18.6%, 0.375/1.5 = 25%), and the ten
sentences of Part 10 against `parts.yml`.

---

## E. The road (lens 4)

1. **No part links to the four companion posts.** The only way in is the landing page. Part
   8 ends its closed box on the cut (line 623) without a pointer, and Part 10 offers "three
   good roads" (line 746) that leave them out. Fix: P8 line 623, add "The post *Many Horses,
   One Wallet* shows how to bet when there is a cut and you may keep money in your pocket."
   P10: a fourth road, "Real odds", naming the four posts.
2. **The companions do not say what the reader must know.** The landing page gives only the
   order. Each post's opening line names some parts and the body uses others:
   - MH names Parts 8, 1, 2. It also uses Part 3 (line 194) and Part 9 (line 304).
   - CUT names MH, Parts 2, 8. It also uses Parts 9 and 10 (lines 21, 79).
   - OVL names MH, CUT, Part 1. It also uses Part 2 (line 70) and Part 9 (line 255).
   - MV names Part 1, Part 9, MH. It also uses Part 2 (lines 95, 214), Part 3 (line 182),
     Part 8's "half Kelly", Part 10 (line 186) and "Parts 3 to 5" (line 232).
   Fix: one sentence on the landing page ("They need Parts 1 to 8. The last one also needs
   Part 9.") and the same sentence in each opening line.
3. **MH and OVL do not say what the next post does.** CUT points on to OVL (line 75). MH
   never names CUT, and OVL never names MV. Fix: one closing sentence in each.
4. **Length is uneven.** Rough count of words outside closed boxes, code and tables: Parts
   2, 3, 4, 6, 7 have about 4,200 to 4,800. Parts 1, 5, 8, 9 have 6,200 to 6,600, and Part
   10 about 7,000. `sheet.md` sets 4,200 to 5,600. (My count is rough. UNSURE of the exact
   numbers, sure of the order.)
5. Every opening starts where the last closing stopped, except the two points above (A7,
   A8). The closings of Parts 1 to 6, 8 and 9 say truly what the next part does.

---

## F. Headings as a table of contents (lens 5)

1. P6 "Nobody beats Kelly by more than a few tosses": claims more than the section shows
   (see A4.5).
2. Style. Parts 1 to 4, 8 and 9 state results ("Betting everything makes the average rich
   and nearly everyone broke", "The past is a bad teacher of the edge"). Parts 5, 6 and 7
   mostly label: P5 "The theorem", "Costs that shrink", "Both gamblers in the lab", "Where
   the 1.92 comes from". P6 "The bill of a race", "And what about the coin?". P7 "The
   staircase", "The triangles", "The mystery solved", "Stepping stones", "Between the
   stones". "## The test" is the same label in P9 and P10.
3. No two headings contradict each other once the stated conditions are read. Two pairs
   look like it in a sidebar: P1 "The best stake is your edge" against P2 "The best stake
   is your edge divided by the profit on a winning dollar" (P2 line 9 repairs it), and P8
   "On every horse, bet its chance" against MH "With a cut, betting your chances loses
   money" (MH line 11 repairs it).

---

## G. UNSURE

- P9 text line 183: "at a stake of 530% you are back where you would be with the savings
  account". P9 lab (line 582): "Its top is at 265%, and from a stake of 555%
  on it is below 0." Same hill, two brinks. The series rule is "about twice the best
  stake", and both fit it loosely. I could not see from the page which bag the lab draws.
- P1's closing line and P2's closing line both contain "Never. Double. It." P2 line 516
  itself softens the rule ("By about twice the best stake the growth is gone, and on a
  strong favourite it goes sooner"). Not wrong, but the same three words close two parts.
