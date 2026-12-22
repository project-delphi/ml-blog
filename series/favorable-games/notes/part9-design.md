# Part 9 design, "Testing Breiman Against Wall Street"

Slug `favorable-games-sp500`. Designed on 2026-12-18, after looking at the data. Data: SPY with dividends
(Yahoo, not committed) and the three-month Treasury bill (US Treasury, public domain), 8,516 days from
1993-02-01 to 2026-11-30. Exploration scripts were `p9/look1.py` to `look6.py`; the pipeline recomputes everything.

Question: how much of your money belongs in the stock market? The story that carries it: on January 3, 2000
somebody who has read Breiman looks back at seven wonderful years and asks a program for the best stake. It says
630%. By October 2002 every $1,000 are worth 89 cents. The rule was right and the program was right. The past was a
bad teacher.

## The three ideas, in order

### 1. A day on the stock market is a toss, and the best stake is the edge divided by the variance

- $1 in stocks becomes $30.47, $1 in the savings account (bills) $2.34. 54.0% of the days are up. An up day brings
  0.77% on average, a down day costs 0.81%.
- *Extra return* e = r − b, what a dollar in stocks brings more than a dollar in the savings account. Mean (the
  edge) 0.0370% a day, 9.3% a year. Typical size of a move 1.17% a day, 18.6% a year.
- The same edge and the same move as a coin that lands heads 51.6% of the time and moves the price by 1.17%. On
  that coin Kelly puts 3.2% of the money at risk. But a dollar in stocks risks only 1.17 cents a day. So you need
  3.2/1.17 = 2.7 dollars in stocks for every dollar of your own. That is the edge divided by the variance.
- A stake above 100% is borrowed money. Small case by hand: $100 of your own, $100 borrowed, a day of +1%.
- The bag of days: the program tries every stake f on all days, factor 1 + b + f (r − b). Top at 2.65, growth rate
  0.1505 a year (stocks only 0.1011, savings account 0.0252). At 5.3, exactly twice, you do no better than the
  savings account. That is the brink of Part 2.
- Why is there an edge at all, if everybody knows it? Because stocks can fall by half, and people want to be paid
  for that. One short paragraph, and the hand-over from Part 8, where the Market's odds were fair.

### 2. The past doesn't tell you the edge

- Best stake by decade: 6.3 (1993–1999), none (2000–2009), 5.85 (2010–2019), 2.95 (2020–2026), 2.65 in all.
- *The slow coin.* The 60% coin has an edge of 0.2 of its move, a day on the stock market 0.032 of it. So about 40
  days tell you as much as one toss of the 60% coin, a year as much as six tosses, seven years 44 tosses, and all
  34 years 213 tosses. The learner of Part 5 after 213 tosses: 20%, give or take 7. The stock market: 2.65, give
  or take 0.9. To know the edge to a tenth of its size you need 400 years.
- What a wrong belief costs: the what-if table (stake against true edge, growth above the savings account). With
  2.65 you lose if the edge is 3%. With half of it you win as soon as the edge is above 2.3%.
- **Bet half.** Three quarters of the growth, half of the swings, and you bet as if the edge were half as large
  (Part 8's rule).
- The long run is long: Kelly at 2.65 is ahead of "stocks only" with a chance of 56% after one year, 69% after 10,
  82% after 34, and 95% only after 106 years.

### 3. But the past does tell you the risk

- Days are not all alike. After a wild month comes a wild month. By the typical move of the last 21 days, five
  groups: the next day's move is 9.7, 11.6, 13.7, 18.6, 31.1% a year. The edge of the groups jumps around (3.8, 9.5,
  10.7, 7.7, 14.7).
- The second way to estimate the chances: stretch or shrink every day in the bag to today's wildness. Then **twice as
  wild, half the stake.** Your own money moves by about the same every day.
- With the same average stake of 1.33: 2000–02 −52% instead of −64%, 2007–09 −39% instead of −68%, 2020 −18%
  instead of −43%, 2022 −21% instead of −33%. The growth is a little smaller (0.087 against 0.094), so it makes you
  safer and not richer. Say that.

## The test, with costs (loans at bills + 1%, trades at 0.02%), knowing only the past

| strategy | $1 from January 2000 | worst fall | $1 from January 2003 | worst fall |
|---|--:|--:|--:|--:|
| savings account | 1.70 | 0% | 1.52 | 0% |
| stocks only | 7.98 | 55% | 12.78 | 55% |
| Kelly, learned from the past | 1.05 | 98% | 28.54 | 80% |
| half of it | 3.46 | 75% | 11.90 | 51% |
| half, and less when it is wild | 5.19 | 74% | 18.52 | 42% |

Three years between the two starts, and a factor of 27 for the learner. One history is a short game: 27 years are 170
tosses. So did Breiman pass? The theorem is about somebody who knows the chances and has all the time in the world.
On Wall Street you have neither.

## The lab

First year, last year, stake, and a switch "every day the same" / "less when it is wild". Above: your money, stocks
only, savings account, on a log axis. Below: the hill of the chosen years with your stake on it. Tiles: what $1 became,
growth rate, worst fall, the best stake of these years. To try: move the years and watch the top of the hill wander.

## Boxes

Where the numbers come from and the costs; the formula f·edge − f²·variance/2 and why half gives three quarters
(Merton); every day or every month (best stake 3.55 with monthly changes, because the ups and downs of the days partly
cancel); the letters.

## What the first review changed (2026-12-18, clarity 7, ease 8)

The post is the source of truth. Where this note and the post differ, the post is right.

- **The past is not a bad teacher, seven years of it were.** Luck alone makes the edges of two decades as
  different as 16% and -1%: `fig-decades` draws a thousand decades from one bag. The usual move does change for
  real (17% to 20% by luck, 14.7% to 22.4% in fact), so "the last month is a good teacher of the risk".
- **The careful doubter is a new gambler** (`follow_so_far(days, stake)`): half the stake that was best so far,
  times (usual move so far / usual move of the last 21 days). $3.51 and a worst fall of 64% from 2000, $9.15 and
  32% from 2003. The old one could not be rebuilt from the text.
- **The question of the opening gets an answer:** with an edge that nobody can know, 100% in stocks is a full
  stake for an edge a little above a third of the past. "If you don't know your edge, don't borrow." 60/40 as the
  quieter choice.
- "Half of a wild guess is still a wild guess": half of 630% is still 315%.

## Left out

The options market's own forecast of the risk (VIX): it did no better than the last 21 days (and Part 10 has options);
GARCH; the LightGBM forecasts of the plan; a drawdown-constrained Kelly (Part 10's wrap-up can name it).
