# Part 10 design, "Asymmetric Bets With SPY LEAPS"

Slug `favorable-games-spy-leaps`. Designed on 2026-12-18 and changed the same day, after the data refuted the
first version of idea 3. The post is the source of truth.

Option prices: `SPY_options.parquet`, release `data-v1` of lambdaclass/options_portfolio_backtester (2008-01-02 to
2025-12-12, not committed, its origin is not documented, "research and educational" use). Stocks and savings account:
Part 9's daily series. `favgames/runs/leaps_years.py` computes everything (pipeline venv, 5 s).

Question: an option can bring many times its price, and it can bring nothing. How much of your money should you bet
on such a thing? It is the last part, so it also has to close the series.

## The story

18 times in a row, from January 2008 to January 2025, somebody buys the one-year option at the price of the day. On
average $1 became $1.75. Five times it became nothing. All the money every January: broke after the first year.

## The three ideas, in order

1. **However large the prize, the best stake is never larger than the chance of winning.** The hill over 18 slips has
   its top at 48% and a hole at 100%. Long shots with a chance of 10%: 1, 5.3, 9.1, 9.9, 10%. Twice the stake wins
   twice as much, whatever the prize, so the prize can't pay for the nine losses. The proof for any list of prizes is
   Part 8's "the truth has the smallest log-loss". In letters: p − (1 − p)/(o − 1). 18 slips are a bad teacher
   (9% to 81%, from 200,000 draws; the 11% of the first draft came from one seed).
2. **An option is stocks with a hidden loan** (two ends, $120 or $80, half a piece and $40 of debt, so it costs $10),
   and it is the friend's coin of Part 1. The price never asks for the chance: it tells you how wild the Market thinks
   the year will be, and your edge you have to bring yourself. A real option has an insurance on top.
3. **Several bets at the same time: for every outcome add up what all your bets bring, then the log, then the mean.**
   Breiman's game in full. A small world with three ends ($75, $100, $125, option $10) has exact best splits: savings
   100%, then 50/50, then stocks 100%, then 90/10, 80/20. Then 8,264 real years, 252 days in a row each, with the
   edge that you believe in. **Don't ask whether an option is cheap. Ask whether it costs more than its
   right price, for the years that you expect.** At a price like $8, if you don't know how deep the crashes
   will be, buy no options, or very few.

## What the data refuted

The first plan said "options are for people who want more stocks than they can pay for", from a bag of years made of
252 single days each, stretched until $8 was the fair price. That holds only because such years are symmetric.

| The bag, with half of the past's edge | fair price without an edge | best split savings/stocks/options |
|---|--:|---|
| single days, stretched to $8 | $8.00 | 0/100/0 |
| real years as they were (in the post) | $5.57 | 0/100/0 |
| real years, moves 1.47 times as large | $8.00 | 80/0/20 |
| the Market's own chances of a January, moved up | $8.00 | about 70/5/25 |

So the split depends on how often crashes come, and the post says so in the open text ("What if the years get
wilder?"). At the mean price the option is too dear for the past's years: the insurance costs more than it paid.

## The price against the right price

The rule went through three versions. "If its insurance is cheap" fell in the second review, because in the wilder
bag the option has its *right* price and the program still puts 20% into it. "If you need its loan, or if its
insurance is worth its price" fell in the third one: with an edge of 4.7% the best stake in stocks alone is 150%, so
you need the loan, and the program still buys none at $8. What holds in both bags for every edge from 1 to 12%: at
the right price the program buys some options. Above it, it pays more than the right price only for a large edge. The
highest price at which it still buys, as a multiple of the right price:

| Edge | 1% | 2% | 3% | 4% | 4.7% | 6% | 8% | 10% | 12% |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| real years | 1.01 | 1.07 | 1.12 | 1.23 | 1.30 | 1.44 | 1.66 | 1.89 | 2.11 |
| wilder years | 1.00 | 1.02 | 1.06 | 1.10 | 1.12 | 1.17 | 1.30 | 1.44 | 1.57 |

The $8 of the post are 1.44 times the right price of the real years, so there the options come in at 6%. The splits
at an edge of 4.7%:

| Bag (right price), edge 4.7% | Price | savings/stocks/options |
|---|--:|---|
| real years ($5.57) | $8.00 | 0/100/0 |
| | $7.00 | 0/95/5 |
| | $6.50 | 5/80/15 |
| | $6.00 | 50/25/25 |
| | $5.57 | 70/0/30 |
| wilder years ($8.00) | $9.10 | 15/85/0 |
| | $9.00 | 5% in options |
| | $8.50 | 45/45/10 |
| | $8.00 | 80/0/20 |
| | $5.45 | 35% in options |

The right price itself moves with the years that you expect. Take only the years that began after the quietest third
of all years, and it is $3.66. So the $5.45 of January 2018, after the quietest year of all, was no bargain.

Why the option wins in the wilder bag, year by year (12% in options against 100% in stocks, both bring $4.70): in the
11% of the years in which stocks lose more than a quarter it gains 0.041 of growth, and in the other 89% it loses
0.031.

## Why the wilder bag wants options at their right price
 Other bags that swing just as widely as the wilder one, each with the option at its right price and an edge of 4.7%:

| The bag | Best split savings/stocks/options |
|---|---|
| the wilder bag (right price $8.00) | 80/0/20 |
| a bell curve in logs with the same spread (right price $9.47) | 20/80/0 |
| the wilder bag with its ups and downs exchanged | 25/75/0 |
| small worlds with three ends, at any width | never an option |

So it is the rare, deep crashes, and not the width alone. The test in the post: stocks lose more than half in 1.9% of
the wilder bag's years. With them the option bet grows by 0.0302 and stocks by 0.0201, without them it is 0.0333
against 0.0365. Both bags poured together: 100% stocks. The program buys its first options when the wilder bag
has a chance of 60% (5% in options), and 10% at a chance of 75%.

No bag can tell you how often a year like 1931–32 comes (−62% with dividends, Shiller's monthly averages), because
34 years hold none. That is why the answer is "none, or very few", and not a number.

The careful gambler's answer, "none, or very few", rests on what a mistake costs (edge 4.7%, growth a year against the savings
account): 100% stocks grow by 0.034 in the bag of real years and by 0.020 in the wilder one; 80/0/20 by −0.004 and
0.035. So stocks are the smaller mistake (0.015 against 0.038). 95/5 gets 0.029 and 0.024, as good as none. It does
not rest on "there is a loan in every option": 20% in options with 80% in savings is no loan at all. An edge of 2% is the limit: in the wilder bag stocks then lose 0.006.

That holds at $8. The price decides: with an edge of 4.7% the program buys options in the real bag at $7.00 (5%),
$6.50 (15%), $6.00 (25%, and 50% stay in savings) and $5.45 (30%, the rest in savings). Seven of the 18 Januaries
were below $7. So the doubter bought options mostly when they were cheap, and the takeaway names the price.

The bag of real years moves 16.2% a year, and Part 9's single days make 18.6%: many falls are made good within the
year. With years of single days the option pays $7.36 without an edge, not $5.57. The box about the numbers says so.

Dividends: the fund paid 1.9% a year in the 18 years, and the savings account 1.3%; in the bag 1.8% and 2.6%. (The 1.3% of the first draft
were the dividends that put–call parity implies against Treasury bills, and not what the fund paid.)

## The test

Each January (April, July, October) the program gets the years so far and that day's price. Believer: the whole edge;
doubter: half of it. $1 becomes 25.37/10.19/13.67/36.72 and 8.03/6.73/7.08/11.47; holder 6.58/6.68/8.07/9.12. One
history is one game: a believer who starts in January 2000, with options for $10 (our guess), puts 90, 80 and 15% into
them, all three end at nothing, and one cent is left in January 2003 (with $8 or $12: less than five cents).

## The lab

Strike (90, 100, 110%), the share in options, where the rest goes, and the starting month. The best lesson in it: a
strike of 110% brings $57.26 at its top if you buy in January, and $2.94 if you buy in April.

## Left out

SVI fits and Breeden–Litzenberger densities (the box uses plain differences of neighbouring prices, 2013); the option's
lever during the year; `part10-seed-cash-rule.md`, the house cut with cash, is still unused.
