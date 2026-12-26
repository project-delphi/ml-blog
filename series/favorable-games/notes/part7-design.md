# Part 7 design, "The Sawtooth Triangle Mystery"

Slug `favorable-games-sawtooth`. Designed on 2026-12-18. Breiman's Section 5 up to Theorem 4 (the
guess at the end of that section is in Part 6). All numbers below are checked with exact fractions.

Question: you hold $500, you need $1,000, and there is time for three more tosses of the 60% coin. How
do you bet? The obvious answer, everything on the next toss, works with a chance of 60%. The best way
has 64.8%. The Kelly gambler has no chance: three heads give $864. And the mystery: the best stakes
do not depend on the coin. Why?

## The order: three ideas

### 1. Your money is a number of lottery tickets

- A *ticket* on one sequence of three tosses pays $1,000 if exactly that sequence comes up. Work
  backwards for HTH: $1,000, $500, $250, $125. (Bets on tails are allowed, as for the splitter of
  Part 5.) Any sequence costs $125, an eighth of the goal, because the money has to double three times.
- $500 buys four tickets. Same price, so take the likeliest: HHH (.216) and the three sequences with
  one tail (.144 each). Chance .648. "Everything on the first toss" wins on four sequences too, HHH,
  HHT, HTH and HTT, but HTT has .096 and THH would have had .144 for the same price.
- *Nobody does better.* Use any strategy with a fair coin instead. Every bet is fair, so the mean
  stays $500 (Part 3). Each sequence has the chance 1/8, so k winning sequences need k x $125 <= $500.
- The staircase (Breiman's Figure 1): $300 buys two tickets, $50 is left over, chance .36, the same as
  from $250. $375 .504, $625 .744, $750 .84, $875 .936. More tosses, cheaper tickets: from $500 the
  best chance is .683 with 5 tosses, .733 with 10, .814 with 20, .922 with 50. From $300: .36, .441
  (5), .539 (10), .644 (20), .815 (50).
- Formula (5.8): n tosses left, xi = money as a share of the goal, K = floor(2^n xi) tickets,
  phi_n(xi) = P_1 + ... + P_K, the K largest chances.

### 2. From tickets to stakes, and the mystery solved

- Bet the worth of the tickets that begin with H, minus the worth of those that begin with T. From
  $500: $375 on heads, $125 on tails, together a stake of $250 on heads. A head leads to $750 with two
  tosses left (three tickets), a tail to $250 (one ticket).
- Say it shorter: $500 lets you win with at most one tail, an *allowance* of one tail. A head keeps
  the allowance, a tail uses one up.
- *Stepping stones* (Part 6's word) are the amounts that pay for an allowance exactly. Three tosses
  left: $125, $500, $875. Two: $250, $750. One: $500. None: $1,000 (and $0). Each stone lies in the
  middle between two stones of the next row, and the stake is the distance to them. Four tosses left:
  $62.50, $312.50, $687.50, $937.50 with stakes $62.50, $187.50, $187.50, $62.50.
- Between the stones: stake just enough to land on the *nearest stone of the next row*, by a win or
  by a loss. From $300: $250 is $50 away, so stake $50. A tail leaves $250 (needs HH). A head makes $350,
  then stake $150. It wins on HHH and THH, chance .36.
- Draw the stake against the money: triangles that stand on the next row's stones. Breiman's Figure 2.
- *The mystery.* The price of a ticket comes from the odds, and the order of the shopping list from
  the number of tails. Neither depends on the coin, as long as heads are likelier than tails. So the
  bets are the same, and the coin only decides how often they work: from $500 51.5% on the 51% coin,
  64.8%, 97.2% (90%), 99.97% (99%).
- The program tries every stake in whole dollars and knows nothing about tickets. Best stakes on all
  four coins: from $500 only $250; from $300 $0 to $50 and $200 to $300. Several stakes are best because the
  second ticket can be any of three. Breiman picks the rule with the simplest picture.

### 3. Kelly buys a little of every ticket

- Kelly spreads the money over all eight tickets, each in proportion to its chance: of $500, $108 on
  HHH, $72 on each sequence with one tail, $48, $32. Each pays 8 times its price: $864, $576, $384,
  $256, and these are just Kelly's amounts. With three tosses the pieces are too small. (In general:
  Kelly's money after a sequence = start x its chance on your coin / its chance on a fair coin.)
- In a long game the pieces are large enough for the likeliest sequences. So Kelly too has an
  allowance of tails. $1 to $1,000,000 in 690 tosses (Part 6's race with a bell): the best strategy allows
  282 tails (and some sequences with 283), Kelly 276 ($1,081,116 after 276 tails, $720,744 after 277). The
  coin typically gives 276, give or take 13. Best .699, Kelly .517. With 1,000 tosses 424 and 415, .946
  and .841. With 1,500 tosses 657 and 640, .999 and .983.
- *Theorem 4.* The hardest starts, where the best strategy allows exactly 40% tails:

  | tosses | best allows | Kelly allows | luck moves the tails by | best chance | Kelly's | Kelly needs |
  |---:|---:|---:|---:|---:|---:|---:|
  | 100 | 40 | 36 | 5 | .543 | .239 | 4.7 times the money |
  | 1,000 | 400 | 393 | 15 | .514 | .338 | 13 times |
  | 10,000 | 4,000 | 3,990 | 49 | .504 | .423 | 41 times |

  Kelly needs about .41 sqrt(n) times the money, but one tail is worth a factor of 1.5. So the gap is
  4, 7, 10 tails, and luck grows faster. The largest gap in the chance over all starting amounts: .648
  (3), about .60 (10), .366 (100), .187 (1,000), .082 (10,000). Breiman: "not without gratification".

For a fair coin all the tickets are alike, and the best chance is just your share of the goal
(Breiman's remark on Dubins and Savage): a one-line aside.

## The lab, "Three tosses left"

Sliders: the money, the tosses left (1 to 8), the coin (51% to 95%), and the reader's own stake now.
Upper panel: the staircase of the best chance. Lower panel: the sawtooth of Breiman's stakes, with the
reader's point. Tiles: the best chance, Breiman's stake, and the chance with your stake if you play
perfectly afterwards. Tasks: (1) move the coin: the staircase moves, the triangles do not; (2) from
$300 try your own stakes: .36 up to $50, .216 from $51 on, .36 again from $200; (3) more tosses.

## Try it yourself

Goal $1,600, four tosses, the 60% coin: a ticket costs $100. $500 buys HHHH and the four sequences with
one tail, .4752; stake $300; a head leads to $800, a tail to $200. On a 75% coin .7383 with the same
stakes. $450 buys four tickets, .3888; the nearest stone of the next row is $200, so stake $250.

## Warnings

`dp.sup_gap` is off for small n (use `sup_gap_exact`, slow from n = 1,000) and overflows from n =
30,000. "At the bell" and "by the bell" are different chances for Kelly (.517 and .575 at 690).
Letters taken: a, b, c, m, r, x (Part 6: the goal in dollars), g, T (length of a race). Breiman's are
phi_n, xi, z_n, I_k.
