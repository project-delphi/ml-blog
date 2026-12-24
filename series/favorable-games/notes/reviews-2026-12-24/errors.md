# The sentences of Part 1, tested

I read the five pages of Part 1, the new section and box of 4.2, Part 1's lines in `parts.yml`, and the landing page. I tested the
sentences that compare, rank, generalise or advise with my own programs, on coins from 51% to 95%, at other stakes, in short games
and long ones. No page was edited.

**Result:** 4 important, 18 minor, and a list of nits. All four important ones stand in lines that a reader takes away: the four rules
of 1.5 and the sentence under them, the bold line and the last sentence of 1.4, and Part 1's row on the landing page. The two ceilings
and their proofs on 4.2 are right.

Files, all under `WORKTREE/`:

| Short name | File |
|---|---|
| 1.1 | `posts/favorable-games-wealthy-friend/index.qmd` |
| 1.2 | `posts/favorable-games-growth-rate/index.qmd` |
| 1.3 | `posts/favorable-games-stake-your-edge/index.qmd` |
| 1.4 | `posts/favorable-games-growth-beats-luck/index.qmd` |
| 1.5 | `posts/favorable-games-press-play/index.qmd` |
| 4.2 | `posts/favorable-games-freeze-a-lead/index.qmd` |
| parts.yml | `series/favorable-games/parts.yml` |
| landing | `series/favorable-games/index.qmd` (the rows of the parts come from `parts.yml`) |

"The middle" below is the gambler in the middle.

---

## Important

### 1. "Judge every plan by the gambler in the middle": bad advice, and against rule 3

**1.5, line 65:** "And judge every plan by the gambler in the middle, because a few lucky gamblers can make the average of a terrible
plan look wonderful."

- **Against the series' own numbers.** After 100 tosses the middle holds ×4.50 at a stake of 10% and ×4.37 at 30%. Judged by the
  middle, the two plans are nearly the same. `tbl-ride` on 1.4 says that 10 gamblers in 100 are ever down to half of their start at 10%, and
  77 in 100 at 30%. Judged by the middle, rule 3 (stake half of your edge) is bad advice too, because 20% beats 10%.
- **The middle can make a terrible plan look good as well.** Take a *fair* coin and \$1. Bet a cent, double the bet after every loss, go
  back to a cent after a win, and if the money runs short bet all of it. (3.2 tells of the same idea on credit.)

  | Tosses | The middle | The average | Share who hold a cent or less |
  |:-:|:-:|:-:|:-:|
  | 60 | \$1.27 | \$1.00 | 0.20 |
  | 100 | \$1.43 | \$1.00 | 0.28 |
  | 150 | \$1.54 | \$1.00 | 0.37 |
  | 300 | \$0.00 | \$1.00 | 0.55 |

  On a 45% coin, which is against you, the middle is still up after 60 tosses, at \$1.14, with a third of the crowd at a cent or less.
- All in on a 95% coin, for 13 tosses: the middle holds \$8,192, against \$4,205 at Kelly's 90%, and 49 gamblers in 100 are broke.

The sentence is older than the rewrite. It went well with "stake your edge", and it no longer fits now that rule 3 stands above it.

**Replace with:** "And judge a plan by the gambler in the middle of a long game, never by the average, because a few lucky gamblers can
make the average of a terrible plan look wonderful. Then ask how deep the plan falls on the way, because the middle does not show you
that."

### 2. "Three quarters of the growth" is three quarters of the growth *rate*, and far less of the money

- **1.4, line 283 (bold):** "Half of the best stake keeps three quarters of the growth, and it cuts your chance …"
- **1.4, line 358 (sentence 3):** "Half of that stake keeps three quarters of the growth, …"
- **1.5, line 62 (rule 3):** "You keep about three quarters of the growth, …"
- **parts.yml, line 21, and so the landing page:** "Half of that stake keeps three quarters of the growth, with a far calmer ride."

A student who takes this at its word reads: when Kelly makes \$100, I make \$75. On the 60% coin the middle holds:

| Tosses | Stake 10% | Stake 20% | What 10% has, as a share of what 20% has |
|:-:|:-:|:-:|:-:|
| 100 | ×4.50 | ×7.49 | 60% |
| 500 | ×1,846 | ×23,571 | 8% |
| 1,000 | ×3.4 million | ×556 million | 0.6% |

The numbers for 500 tosses are the series' own (1.1, lines 338 and 339), and the landing page itself prints the 23,600. So the advice
to stake half hides its price. 1.3, line 150, says it correctly: "you give up about a quarter of the best growth rate". And the share is
three quarters only when the edge is small: it is 72% on an 80% coin and 65% on a 95% coin.

**Replace with:**

- 1.4, line 283: "**On our coin, half of the best stake grows three quarters as fast: the gambler in the middle doubles their money about
  every 46 tosses, and not every 34. And it cuts your chance of ever being down to half of your start from almost one in two to about one
  in ten.**"
- 1.4, line 358: "At half of that stake your money grows about three quarters as fast, and you are far less often down to half of your start."
- 1.5, line 62: "Your money then grows about three quarters as fast, and you are far less often down to half of your starting money."
- parts.yml, line 21: "At half of that stake your money still grows about three quarters as fast, with a far calmer ride."

The same words stand in Part 9: `favorable-games-wrong-belief` (lines 3, 4, 90 and 157), `favorable-games-follow-the-risk` (line 71),
`favorable-games-the-test` (line 61), `favorable-games-press-play-9` (line 270), and parts.yml, line 280. In Part 8,
`favorable-games-log-loss`, line 237, says "earns three quarters of what the truth would earn", which is further off, because it speaks
of earning.

### 3. "It takes about a hundred tosses" holds for one coin, and the line does not name it

**parts.yml, line 21, and so the landing page:** "Stake your edge: the chance of heads less the chance of tails. Growth beats luck at that
stake, but it takes about a hundred tosses."

The first sentence is about any coin, so the second reads as if it were too. At the best stake, growth and luck are level after:

| Coin | 51% | 55% | 60% | 70% | 80% |
|---|:-:|:-:|:-:|:-:|:-:|
| Tosses | 9,997 | 397 | 97 | 22 | 8 |

A reader with a small edge learns here that a hundred bets are enough. On the 51% coin 41 gamblers in 100 are still behind their start
after *500* tosses. And even on the 60% coin the two are only *level* after about a hundred: 18 gamblers in 100 are behind then. 1.4,
line 183, says so itself: "'Level' does not mean safe."

**Replace with:** "Growth beats luck at that stake, but it takes time: about a hundred tosses if the coin lands heads 60% of the time,
and ten thousand if it lands heads 51% of the time."

### 4. Rule 2: the game turns *before* twice your edge, and "on every toss" is not true

**1.5, line 61:** "On every toss, your edge is the share of your money that makes the gambler in the middle grow fastest. A larger stake
grows more slowly and falls deeper. At twice your edge, a winning game becomes a losing one."

**The last sentence** nearly fits the 60% coin, and the better the coin, the worse it fits:

| Coin | 60% | 65% | 70% | 75% | 80% | 90% |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Twice your edge | 40% | 60% | 80% | 100% | 120% | 160% |
| The game turns at | 38.9% | 56.4% | 71.7% | 83.9% | 92.8% | 99.8% |

From a 75% coin on, twice your edge is all your money or more. So there the sentence says that no stake short of everything loses. In
fact, at 90% on the 75% coin, the middle loses 9% a toss. On the 70% coin of the exercises a stake of 75% is below twice the edge, and
after 100 tosses the middle holds 9 cents of each dollar. 1.3, line 174, has it right ("always past the brink"). And 2.2, line 176, says of
the rule of twice the best stake: "It is a poor one for a strong favourite."

**The first sentence:** after one toss the middle has thrown a head, so all in is best for them (\$2, against \$1.20 at the edge). In a
game of three tosses 33% is best. That is 1.3's own footnote, $2m/n - 1$. The edge is best for the middle of a long game.

**Replace with:** "**Never stake more than your edge.** In a long game, your edge is the share of your money that makes the gambler in the
middle grow fastest. A larger stake grows more slowly and falls deeper. And before you reach twice your edge, the winning game has
become a losing one."

---

## Minor

5. **Rule 4 has lost its condition.** 1.5, line 63: "Square your edge, and divide 4 by the result. That is about how many tosses it takes
   until growth is as big as luck." That is the wait *if you stake your edge*. 1.4, line 221, says so ("a rule for small edges: at the
   best stake"). But rule 3, just above, has offered half of it, and there the wait is 43 tosses, not 100 (1.4's own lab, step 2), and
   4,443, not 10,000. → "Square your edge, and divide 4 by the result. If you stake your edge, that is about how many tosses it takes
   until growth is as big as luck. With an edge of 20% it is 100 tosses, and with an edge of 2% it is 10,000. At half of your edge it
   takes less than half as long." (The last sentence is true on every coin from 51% to 95%, and it is one more reason for rule 3.)

6. **"Bet less, and you waste a part of your advantage."** Landing, line 30. Rule 3, and the row for Part 1 on the same landing page,
   recommend betting less. → "Bet less, and your money grows more slowly, though the ride is calmer."

7. **"Every stake has a growth rate."** 1.5, line 74; 1.3, line 66 ("Every stake has one"); 1.2, line 259, heading ("At any stake, …"); 1.1,
   line 519. All in has none: one tail leaves 0, and 0 has no log. That is the first stake of the series, and Python's `math.log` stops
   with an error there. No page of Part 1 says so. → 1.5 and 1.3: "Every stake below 100% has …". And on 1.2, after line 168: "Betting
   everything is the one exception: a tail leaves you with 0, and 0 has no log."

8. **The fall by half comes at half the stake too, only later.** 1.4, lines 227, 273, 279 and 358. The table stops at 100 tosses (0.43
   against 0.99), and "will fall by half, *even* at the best stake" suggests that a smaller stake escapes it. At 10% the chance of a fall
   to half of the most that you have held is 0.43 in 100 tosses, 0.70 in 200, 0.96 in 500 and 0.998 in 1,000. → Add to line 279: "At a
   stake of 10% it only takes longer: 43 gamblers in 100 see such a fall within 100 tosses, and 96 in 100 within 500."

9. **"Your chance of reaching the mean goes to 0."** 1.1, line 344 (bold), and line 498. "Reaching" can mean "at some time", and that chance
   *rises*: at 10% it is 0.60 after the first toss and 0.92 within 100 tosses, because a head at the start puts you above the mean. The
   difference between "at some time" and "at the end" is just what 1.4 and 4.2 teach. And line 498 ("at every stake"), line 440 ("at any
   stake") and line 423 ("above 1 at every stake") have lost the "above 0" of line 344: a gambler who stakes nothing always holds the
   mean. → Line 344: "**At every stake above 0, your chance of ending with the mean or more goes to 0 as the game goes on.**" Line 498:
   "A few lucky gamblers carry the mean, and at every stake above 0 the chance of ending with that much goes to 0, so we follow …"

10. **"The average gambler grows rich."** 1.1, line 3, the subtitle: "Bet everything, and the average gambler grows rich while nearly
    every gambler goes broke." In plain English "the average gambler" is the typical one, and that one goes broke. The page exists to
    pull the two apart. → "Bet everything, and the average fortune grows and grows, while nearly every gambler goes broke."

11. **"See why nobody gets far ahead of it."** Landing, line 70. Go all in for five tosses and win them all, which has chance 0.078, and you
    hold 12.9 times Kelly's money. On 4.2, 43% of the gamblers who stake 50% are at some time twice as rich as Kelly. The page's own
    description has it right ("nobody has more than a small chance"). → "see why hardly anyone gets far ahead of it"

12. **The pairs on 1.3, line 170.** "At 50% a pair costs 25%, and two extra heads cannot pay for that." They can: one pair and two heads
    leave $0.75 \times 1.5^2 = 1.69$. They cannot pay for the *four* pairs in ten tosses, $0.75^4 \times 1.5^2 = 0.71$. → "There a pair
    costs only 4%, and the two extra heads more than pay for all four pairs. At 50% a pair costs 25%, and two extra heads cannot pay for
    four of those."

13. **1.3, line 221:** "So the mean keeps rising, from 1.10 to 1.22, 1.47 and 2.49, while the column that the middle reads falls." That column
    goes 1.08, 1.11, 0.99, 0: from 10% to 20% it rises. The paragraph before says so. → "… while the column that the middle reads rises
    only as far as 20%, and then falls."

14. **1.4, line 296:** "But it levels off, since growth soon lifts you too far up for such a fall." No condition, although the sentence about
    the other chance has one. At 40% this chance goes to 1 (0.84 in 100 tosses, 0.96 in 1,000, 0.99 in 10,000), as the page's own box
    says. And on the 51% coin nothing happens "soon": 0.18 after 1,000 tosses, 0.46 after 10,000. → "At a stake with a growth rate above 0
    it levels off, because in time growth lifts you too far up for such a fall."

15. **4.2, line 181, heading, and line 4, description:** "The same bound says how deep Kelly can fall". It does not. It bounds the *chance* of
    falling to a share of the *start*. How deep Kelly can fall has no bound: from the highest point Kelly falls to any share you name,
    sooner or later. → Heading: "The same bound says how rarely Kelly falls far below the start". Description: "…, and it also says how
    rarely Kelly's own money falls far below the start."

16. **4.2, the closed box (lines 190 to 214).** The proof is right, and three small things are missing.
    - *Even money.* Line 208 says "The same holds for every coin with an edge." The ceiling $x$ holds at any odds. The ceiling $x^3$ does
      not. For a bet that wins once in ten and brings back \$20, half of the best stake is ever down to half of the start with chance
      0.156, above 0.125, and to a tenth with chance 0.0022, more than twice 0.001. Even on Part 2's 40% coin at odds of 3 it fails by a
      hair for a tenth (0.00104). 1.4, line 285, has the condition for both rules. → "The same holds for every coin with an edge, at even
      money. (When a win pays more than even money, it can fail. The first rule holds at any odds.)"
    - *From $n$ tosses to "ever".* The page takes that step for the ratio, in line 175, and the box does not take it. → "This holds for
      every number of tosses, so the chance of *ever* being down to half is at most $1/8$ too."
    - *Why the bottom is larger than the top*, line 214. The last term, $-t^6$, pulls the other way. → "That is larger than the top by
      $5t^4 - t^6$, which is above 0 because $t$ is at most $\frac12$. So the average is below 1."

17. **"This coin ruins you."** 1.3, lines 3, 4 and 156; 1.5, line 75; parts.yml, line 34; landing, lines 5 and 32: "Stake more than 39%, and
    the same coin ruins you." True in the end, but slowly. At 40%, 46 gamblers in 100 are ahead of their start after 100 tosses, 44 after
    1,000, and 28 after 10,000. → "Stake more than 39%, and in a long game the same coin ruins you."

18. **1.1, line 100:** "The coin never changes, so you have no reason to change it." A last toss is a reason, and the game at the top of the
    page has one. If you hold \$50, need \$100, and one toss is left, 20% never gets you there, and all in does with chance 0.6. (That is
    Part 7.) → "The coin never changes, and in a long game you then have no reason to change the stake either."

19. **1.1, line 68:** "People have played this game for real money." The game of the 61 differed in three ways. No one could take home more
    than \$250 (they were told that there was a cap, and how high it was only when they came near it), they could bet on tails, and they
    had half an hour in place of 100 tosses. → "People have played a game like this one for real money."

20. **Landing, line 52:** "John Kelly, who found it in 1956". 1.1 and 1.3 say "published". → "who published it in 1956"

21. **parts.yml, line 48, and so the landing page (Part 2):** "At any odds, … At about twice that, your money stops growing." Not at any
    odds. A bet that wins 9 times in 10 at even money: best stake 80%, brink 99.8%, 1.25 times as far. A bet that wins once in 10 and
    brings back \$20: best stake 5.3%, brink 12.8%, 2.4 times as far. 2.2, line 176, gives the condition. → "At any odds, stake your edge
    divided by the profit on a winning dollar. If both the edge and the stake are small, your money stops growing at about twice that."

22. **Two things that no longer match.** Landing, line 69: a reader who wants to "use the rule" is sent to 1.1 to 1.4, and the four rules now
    stand on 1.5. And parts.yml, line 280, still says that half the stake "halves the ride", where 9.4 says that it "calms the ride" (the
    typical worst fall goes from 86% to 55%).

### Nits

- 1.5, line 136, bold: "As $n$ grows, the log settles". The log spreads out: its standard deviation is 1.99 after 100 tosses and 4.44 after
  500, and the same bullet says so. → "As $n$ grows, the average step settles and the fortune does not."
- 1.2, line 54: "For 1,000 tosses every dollar amount in it would change." Not the \$1.00 at a stake of 0. → "nearly every"
- 1.3, line 219: "More heads always means more money." Not in the last row of that table, all in, where 0 to 4 heads all give 0.
- 1.4, line 285: "Two short rules give such a chance". They give a ceiling for it. → "put a ceiling on such a chance"
- 1.4, line 290: the exact chances are smaller "because the toss that takes you past the line usually takes you some way beyond it". That is
  the whole reason at the best stake. At half of it there is a second one: $1/S_n^3$ also shrinks a little on average (0.9995 a toss).
- 1.5, line 76: "So growth wins". Only at a stake with a growth rate above 0.
- 1.5, line 3, "every random variable of Part 1 in one table", and lines 77 and 81, "seven". The multiple $Z_n$, one of the five letters of
  1.2, has no row.
- 1.5, line 198: "Capital letters other than $S_0$ are random". Not $K$ and $C_i$ in 1.1's box, to which the same paragraph sends the reader.
- 1.1, line 385, and 1.2, line 239: "The series writes every function this way", with a semicolon. Not $\operatorname{binom}(n, h, p)$,
  $f^*(p)$ and $c(f)$.
- 1.3, line 295: the chance of being ahead "goes to 1 below the brink". Not at a stake of 0, where you are never ahead.
- parts.yml, line 39: "ten thousand on a coin with a small edge". → "on a coin with an edge of 2%"
- parts.yml, lines 24 ("grows by 20% a toss") and 161 ("in 690 tosses"), do not name the 60% coin.
- "Any stake" for the labs: the slider stops at 95% on 1.1 (lines 319 and 321), and at 60% on 1.2 (line 261) and 1.4 (line 296).
- 1.1, line 507: "Take your \$25 back to the game, with this coin." The coin of the game is fixed at 60%, so the exercise can only be done
  on paper.

---

## The proofs on 4.2, line by line

**The ceiling $x$ (lines 183 to 187): every step is right.** "Never bet" is a strategy, and its ratio to Kelly is 1 over Kelly's money. Its
mean stays at $p/(2p) + q/(2q) = 1$. Ville's inequality with $r = 1/x$ gives the bound, for every coin and every $x$. The words "at the best
stake" are there, and they are needed.

**The ceiling $x^3$ (the box, lines 190 to 214): right at even money.** I worked out the numbers again (0.7513, 1.3717, 0.9995), and the
algebra: $p(1 - t)^3 + q(1 + t)^3 = 1 - 3t^2 - 2t^4$. The bottom less the top is $5t^4 - t^6 = t^4(5 - t^2)$, which is above 0 for
$0 < t \le \frac12$. What is missing is in item 16.

## People and papers

All right, apart from items 19 and 20. **Haghani and Dewey:** 61 people, \$25 each, 30 minutes, mostly students of economics and finance and
young professionals at finance firms, told that the coin lands heads 60% of the time; 28% went bust (they ended with less than \$2); 18 bet
everything on one toss; five had heard of the Kelly criterion. **Kelly:** Bell Labs, 1956. **Breiman:** the quotation, "What to do?", his
definition of favorable, equation (2.3) with his letter $W_k$, fourteen pages, the credit to Dubins and Savage, and what he proved about
other ways of betting.

## Tested hard and found right

- **The two ceilings, $x$ and $x^3$**, at even money. No violation for 11 coins (51% to 95%) and 6 shares (0.9 to 0.01). My own program
  agrees with `ride.py` to six digits, and a simulation of 200,000 games agrees with both.
- **Every row of `tbl-ride`**, "about half of all games" have a fall as deep (0.509), and four tails in a row in "80 games out of 100"
  (0.801).
- **"When two stakes grow alike, take the smaller one"** and **"a larger stake falls deeper".** True for every coin, every share and every
  length, and game by game: in any run of tosses in which the smaller stake has fallen to a share $x$, the larger one has too.
- **Twice the best stake is always past the brink** at even money.
- **Kelly's chance of being ahead goes to 1 "against this stake and against every other".** True for every steady stake, which is what Part 1
  is about. Close to 20% it is slow: against 19% it is 0.54 after 100 tosses and 0.69 after 10,000.
- **At every stake above 0 the mean needs more heads than the coin gives**, on every coin.
- **Rule 1**, and "a stake that is too small only slows you down".
- **About a quarter of the growth rate is given up** at 10% and at 30%, and the money of the middle doubles every 34 tosses at 20%.
- **The wait is about $4/\text{edge}^2$** at the best stake: 10,000 against 9,997 at 51%, 100 against 97 at 60%, 25 against 22 at 70%. Past that
  it is too long: 11 against 8 at 80%.
- **"A stake never changes the coin"**, the table of five tosses, and the footnote with $2m/n - 1$.
- **1.2:** the average step closes in on the growth rate, what that means above 0 and below 0, and the log of the mean is always the larger one.

The programs are in
`REVIEWDIR/errors-scratch/`:
`ride_mine.py`, `bounds.py`, `falls.py` and `confirm.py` (the falls and the ceilings), `odds.py` (the ceilings at other odds), `middle.py`,
`ahead.py`, `plans.py`, `misc.py` and `last.py`.
