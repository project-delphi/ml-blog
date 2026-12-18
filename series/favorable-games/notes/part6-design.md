# Part 6 design, "The Race to $1,000,000"

Slug `favorable-games-race`. Redesigned on 2026-12-18 for the clarity pass (decision 18). The
first version (2026-12-17) is in git at `0f729b8b`, with the checks that went with it.

Question: how many tosses turn $1 into $1,000,000? Answer: the distance divided by the speed. Kelly
needs 690 on average, nobody can need fewer than 686, and everybody else pays for betting
differently.

## The order

1. **By hand.** The *doubling game*: win with chance 2/3, a win brings $2 for every $1 staked, and
   Kelly stakes half. m = 1 + (1/3)(2m), so one doubling takes 3 plays. The same number again as
   distance / speed = 10 / (1/3) = 30.
2. **The coin.** 13.8155 / 0.0201355 = 686.13, but the true mean is 690.27. The missing 4.14 tosses
   are the *overshoot*: the distance ends where you land.
3. **The bill of a race.** Follow a crowd through one toss, not one gambler through all tosses.
   Mean tosses = (way to the goal + mean overshoot + mean sum of the shortfalls) / mu*. Breiman's
   (3.7). The box shows that adding up endlessly many tosses is safe. The program counts the crowd.
4. **Nobody beats Kelly by more than a few tosses.** Items two and three are never below 0, and
   Kelly's overshoot is below log 1.2, which is 9.05 tosses.
5. **How late does a rival arrive?** Up to a few tosses, by the sum of their shortfalls / mu*. The
   splitter 34, the learner 82 to 145, always 30% another 42 for every zero on the goal. That is
   Theorem 1; his words are in a box. The lab, "The bill of a race".
6. **The fastest strategy looks at the goal.** The *bet to the goal*, and Breiman's guess of a
   *threshold rule*. Hayes' game with whole dollars (goal $36, start $14): both threshold bets take
   14/3 plays, a stake of $5 takes 13/3. *Stepping stones*: ask where a loss leaves you.
7. **The 60% coin by computer** (policy iteration, 8,000 amounts): the guess is wrong by at most 0.13
   of a toss. As a theorem it is wrong, as advice it is excellent.

## What was cut, and where it is

All of it is in git at `0f729b8b` (`posts/favorable-games-race/index.qmd`, `widgets/favkit.js`,
`checks/part6_prose.py`). It could carry a post of its own about ladders and renewals.

- **Where the mean overshoot settles**: the ladder heights, and the formula of renewal theory for the
  limit (0.0830 on the 60% coin). The new version keeps one picture in words, the bus stop.
- **The proof that the rival's overshoot is squeezed** between two of Kelly's.
- **The golden coin**, p = (1 + sqrt 5)/4, on which a head climbs one rung and a tail falls two. The
  figure showed the splitter's delay jumping for ever between one rung and two. The new version
  keeps the coin only as the example at even money against Breiman's guess, in a box. The proof
  that every threshold rule takes at least 3.70 tosses there is now a table of four cases.
- **"A little number-theoretic juggling"**: the proof that the chance of a head is irrational for
  every lattice coin.
- **The old lab "Where Kelly lands"** with its ladder of first passages (`favkit.js`, block "First
  passage"; its checks in `widgets/check_favkit.mjs`).

## Names

*distance*, *speed*, *overshoot*, *the bill of a race*, *the floor*, *bet to the goal*, *threshold
rule*, *stepping stones*, *doubling game*. From Part 5: *shortfall*, *Kelly's lead*, *the splitter*
(code `twocoin`), *the learner* (code `plugin`). T is the number of tosses of one race and x the goal
in dollars; m is the mean number of plays that we look for in the races by hand.
