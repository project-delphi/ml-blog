# Part 8 design, "Betting on Boosted Trees"

Slug `favorable-games-boosted-trees`. Designed on 2026-12-18 and rewritten in large parts after its
first review. The pipeline `favgames.runs.elec_bets` recomputes every number.

Question: your model says 70%, and the Market says 60%. Both may be wrong. When do you make money with
your model, and how much?

## The order: three ideas

### 1. On every horse, bet its chance

- Ada, Byte and Cobol win 50%, 30% and 20% of the races, at odds of 2, 4 and 4. All the money has to go
  on the horses. Four ways to split $100; the split 50/30/20 grows fastest (0.0101 per race).
- Why bet on Cobol, where a dollar brings back 80 cents? Because $80 of the $100 are a bet that always
  comes back unchanged. That is pocket money, so the strange rule costs nothing.
- Why are the odds not in the rule? The log of share times odds is a sum, and the part with the odds
  is the same for every split.

### 2. Your average step is the Market's log-loss minus yours

- At fair odds, the odds are 1 divided by the Market's chance. So your factor is your chance for what
  happened divided by the Market's chance for it. Five bets by hand: $100 become $126.
- The penalty of a forecast is minus the log of the chance it gave to what happened. The average is the
  log-loss, the number that such models are trained on. No true chances and no long run are needed.

### 3. Right more often than the Market, and broke

- ELEC2: 27,263 half-hours, "will the price be above its 24-hour average?" The Market is a small program
  with the last day's results (right in 86.4%, log-loss 0.3348). It is ours, not a real market.
- 100 trees: right in 87.5%, log-loss 0.3038, +0.0310 per bet. 1,000 trees: 86.7%, 0.3695, −0.0347. The
  model is too sure. Ten bets by hand show it: one bet at 99.9% that goes wrong takes everything that
  eight good ones brought.
- Where the false confidence comes from: the training days get better and better, the new days don't.
- Bet half, and you bet as if your forecast were the average of your model's and the Market's. Then
  1,000 trees earn +0.0252. The share can be learned from the past (0.0241).

## The lab

The number of trees, and the share of the full bet. Above: the money, week by week. Below: the average
step for every share. To try: add trees; pull the share down to 50%; go to 0%; find the best share of
the model with 10 trees.

## Boxes

The proof that no split grows faster; how the Market makes its forecast; translating the chances
(Platt, isotonic regression); when the Market takes a cut.

## Left out

Side information as mutual information (Kelly 1956), several bets at the same time, CatBoost, and the
seed-cash rule of `part10-seed-cash-rule.md`. Trial scripts: `part8-trials/`.
