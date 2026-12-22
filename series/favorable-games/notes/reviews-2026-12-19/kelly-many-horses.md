# Review: "Many Horses, One Wallet" (companion post)

Read: `page.md` whole, `../sheet.md`, `cover.png`, `fig-hill.png`, `fig-hk-back.png`, `tbl-rv.png`,
`play-5.png`, `play-sweep.png`. Numbers recomputed with `work/check.py` (found in the folder, rerun, exit 0)
and `work/check2.py` (mine, exit 0). Natural logs throughout, which is what reproduces the page.

Quotes are the first words of the paragraph, exactly as in `page.md`.

---

## Step 1. The reader's audit

| # | First words | Label | What is missing | Sev |
|---|---|---|---|:-:|
| 1 | "This post answers that question in four steps." | STEP | The list under it has three items. The two-bookmaker section and the real-odds section are not in it. | 2 |
| 2 | "1. A race is a toss with more than two sides. We look at what many such tosses do" | WHY | "so that the growth rate of Part 1 still works" does not say what could stop working. The reader cannot tell what the first section is for. | 1 |
| 3 | "How likely is it that the counts are exactly 5, 3 and 2?" | WHY | The 0.085 and the 2,520 orders are never used again in the body. The reader works through a count of orders that the argument does not need. Also "the same ten letters": no letters were introduced, only winners. | 2 |
| 4 | "- **The counts are not independent.** They always add up" | STEP | "the other two win fewer" holds for the two together, not for each of them (Ada 6, Byte 3, Cobol 1: Byte is at its mean). | 1 |
| 5 | "The growth rate comes out in the same way as well." | STEP | The step from counts to "mean of the log" is skipped: log of your money after n races = each count times the log of its factor, added up; divide by n; the counts over n go to the chances. One line each. No formula in letters follows, here or anywhere in the open text (see 5b). | 2 |
| 6 | "**The growth rate of a split is the mean of the log" | WORD | "a split" is used as a noun here for the first time. Its definition (a stake on every horse, and what stays in your pocket) comes one paragraph later. | 1 |
| 7 | "Now follow the rule of Part 8, and bet your chances" | WORD | The page writes "log" throughout and never says which one. This reader knows log base 2, and gets −0.0563, not −0.0391. UNSURE whether Part 1 settled "log means natural log" for the whole series (the sheet writes both `ln V_k` and `log Z_n`). One reminder at the first number costs six words. | 2 |
| 8 | "Without the cut the same split had a growth rate" | STEP | "the best one only for the game of Part 8" is taken back two sections later. See Step 4, E3. | 1 |
| 9 | "Why does a losing bet help? The bet on Ada" | STEP | "With it you can afford a larger stake on Byte" is asserted. The reader is not told what held the stake on Byte at 5% before (the 95 cents you are left with in seven races of ten), so cannot see why covering half of those races lifts the limit. This is the idea of the post and it rests on the word "afford". | 2 |
| 10 | "2. **Go down the list, and let in every horse" | STEP | The formula for the new reserve arrives as a recipe. No sentence in the open text says why it is this fraction. The reason is two lines long and already on the page as a "check" (see verdict, place 2). | 2 |
| 11 | "Look at step 2 of the table once more." | STEP | It compares 97.5 cents, an average over all races, with 95 cents, what you hold in the races that Byte loses. These are not the same kind of number, and Ada pays nothing in the 20% of races that Cobol wins. The reader who checks gets stuck. | 2 |
| 12 | "The rule has a simple result. After the race" | STEP | "@fig-hill shows that no other pair of stakes does better." The picture has nothing on Cobol, so it cannot show that a bet on Cobol does not help. The body never says how to read the picture (lines of equal height, as on a map, and the dot is the top). Dashed lines are not explained in the caption. | 1 |
| 13 | "Number the horses with $i$. Your chance for horse" | LOST | "A horse is in if $p_i\,o_i$ is more than the reserve", while the reserve is a sum over the horses that are in. Say "more than the reserve that the rule ends with". | 1 |
| 14 | "- **One horse.** A coin is a race with a single horse" | STEP | The last equals sign uses $p + q = 1$ ($po - p - q = po - 1$). Not said. | 1 |
| 15 | "- **No horse beats a dollar.** Then no horse gets in" | WORD | "nothing to insure": the bet on Ada has not been called insurance anywhere above. | 1 |
| 16 | "- **No cut.** With the odds of Part 8" | STEP | The reader who follows the three steps does not get 0 divided by 0. See Step 4, E4. | 2 |
| 17 | "Say that after the race you hold $v_i$ for every dollar" (closed box) | STEP | "raises the log of your money by about $o_i/v_i$ cents" needs the fact that the log of $v$ rises by about (the rise)/$v$. Calculus is rusty for this reader. A log is not in cents. "The cent is worth" is used before "worth" is said to mean "what it adds to the growth rate". | 2 |
| 18 | "Now use one fact: if you add up the worth" (closed box) | LOST | "worth exactly 1 per cent" reads as "1 percent". The jump "no place is worth more than another, so every place with money is worth exactly 1" needs its middle: all places with money are worth the same, the money adds up to 1, the worth adds up to 1. The box also never writes the line that gives the stake ($f_i o_i + b = p_i o_i$, so $f_i = p_i - b/o_i$; the identity $v_i = f_i o_i + b$ is only in the footnote), and never says why going down the ranked list finds the right horses. | 2 |
| 19 | "Something new can happen when you shop around" | STEP | 0.476 + 0.238 + 0.222 = 0.936. The page says 0.937. | 1 |
| 20 | "Split a dollar by these chances, and you get back" | CROWDED | Five ideas: the sure 1.068, the pocket is now the bad deal, the reserve drops to 0, the factors, 0.0727 against 0.0656. "So the reserve drops to 0" is asserted, the rule is not run (Byte in, 0.919. Ada in, 0.700. Cobol in, (1 − 1)/(1 − 0.937) = 0). The 0.0656 is log 1.068, which is not said. | 2 |
| 21 | "Is this race unusual? No." | STEP | It has 7 runners and the usual race has about 12. "No" is true only of the sum. | 1 |
| 22 | "What does such a cut do to a gambler who knows nothing?" | STEP | The club takes 17.5%, yet 25 cents are lost. The reader cannot see where the other 7.5 cents went. See E9. | 2 |
| 23 | "A dollar on the favourite of a race brings back 83 cents." | WORD | "favourite" is not said to be the horse with the largest Market's chance. The 83 cents is not a bar that the reader can find as "the favourite" (UNSURE: the 30% to 45% bar happens to say 83¢, the bar above 45% says 85¢). | 1 |
| 24 | "Now use the rule. It needs your chances, and we have none." | CROWDED | Four new things: build chances from the Market's, correct for the bias, fit one number on half of the years, test on the other half. "fits best" in the footnote has no measure (Part 8's log-loss?). "the best chances that these numbers alone can give" claims more than a one-number correction can. | 2 |
| 25 | "**The first thing the rule decides is whether to bet at all." | WORD | "the crowd's chances" is a second name for the Market's chances. It appears here and in the next paragraph and nowhere else. | 1 |
| 26 | "These cuts are small. The file holds 15,673 matches" | WORD | "The file": no file has been mentioned in the open text. | 1 |
| 27 | "Pinnacle takes the smaller cut. So let us borrow its opinion." | STEP | Why does a smaller cut make an opinion better? Not said. The paragraph then holds four more ideas (scale to 1, call them yours, the short rule, the worked case). Sinner is not checked (0.519 × 1.83 = 0.950, also no bet). | 2 |
| 28 | "Your chances had promised something else. Add up the growth rates" | LOST | Six ideas and three private words. "the plan was a factor of 5.0" (plan meant a split until now). "The log of your money … is the plan" (a log set equal to a factor). "give or take 1.64" (where from?). "1.8 such steps" (a step is a log factor in this series, here it means a usual distance). None of log 5.0 = 1.61, log 0.26 = −1.35, 1.61 + 1.35 = 2.96, 2.96/1.64 = 1.8 is printed. The reader cannot rebuild one number. | 3 |
| 29 | "**The rule is only as good as your chances. With an edge" | STEP | The paragraph above used the seven years to conclude that the edge "was probably never there". This line says seven years cannot tell. And "a cent or two in the dollar" is printed nowhere before. See E8. | 2 |
| 30 | "Part 9 found the same thing in the stock market" | WORD | This reader has not read Part 9. | 2 |
| 31 | "On paper this turns $1 into $65 in seven years." | LOST | "this": the 521 matches alone, or all bets at the better odds? | 1 |
| 32 | "A golf tournament is a race with a very large field." | WORD | "shortest odds" is not explained (lowest odds, largest Market's chance). | 1 |
| 33 | "Why is the cut so large? A bookmaker shaves a little" | STEP | A bookmaker who cuts every price by the same share has the same sum with 3 prices or with 156. The sum grows with the field only if a little is *added to every Market's chance*. Then four numbers in two sentences (3,081, 251, 3.9, 1). | 2 |
| 34 | "So the rule keeps nearly everything, and that is right." | STEP | "that is right" is asserted. "The odds of 7.5 stand for 13.3%": in a market whose chances add up to 1.30 they stand for 10.3% once scaled, as the post scaled Hong Kong and tennis. | 1 |
| 35 | "2. The new reserve is $(1 - 0.16)/(1 - 0.133)$" | STEP | The 77 cents does not go with a 16% for McIlroy. See E6. | 1 |
| 36 | "The rule fits into a few lines. The function below" | SYMBOL | In `by_trying` the loop variable `b` is the number of half-percent steps on Byte. In the text $b$ is the reserve. "a second function" is the third. The comment on `if markets >= 1` is wrong (E4). | 1 |
| 37 | "2. Which horses are worth a dollar on their own?" | LOST | Unclear question. Meant: on which horses does a dollar bring back more than a dollar on average? | 2 |
| 38 | "3. The fourth horse comes first, because 1.20 is the largest." (Answers) | STEP | Two printed results do not follow from their printed inputs (E5). | 1 |
| 39 | "- **The two bets are not independent either, and that is the point" | STEP | "takes away more spread than it costs in mean" is not true against the plan the body compared with (E7). | 2 |
| 40 | "[Part 1 of the series] has a lab that plays the rows" | CROWDED | One paragraph explains the table's five groups of columns, the Play moves switch and the row click. Split into three short lines. | 1 |

The three code cells that build the tables (`race`, `race_book`, `match`, `ps_book`, `masters`) use names that
are defined nowhere on the page. If they render as folded code, a reader who opens one cannot run it. UNSURE how
they render.

---

## Step 2. The table of random variables

No symbol of the table's first four rows appears in the body. The body says "the winner", "the counts", "what a
dollar brings back", "your factor", "the log of its factor". $I$, $N_i$, $D_i$ are born in the table. $V_k$ and
$W_k$ are Part 1's letters, but the body of this post never writes them. The closed box writes $v_i$, the value of
$V_k$ when horse $i$ wins, and the table does not make that link.

The box's opening lines name $p_i$, $o_i$ and the example. They do not name $n$ (number of races), $k$ (which
race) or $j$. $n$ and $j$ are defined in their rows, $k$ only by "in race $k$".

**Row $I$, the winner.** Words: yes. Body: "the winner", no symbol. Equation correct, chances add up to 1.
The body says the values are names "and not numbers, so this random variable has no mean". The table writes the
values as $i$, and the letters table says $i$ is a number (1 for Ada). The empty mean, variance and SD cells are
not explained in the table. Put "none: the values are names" in the mean cell.

**Row $N_i$.** Equation correct and complete. Mean 30, variance 21, SD 4.58 → 4.6: reproduced. 4.58² = 21. Agrees
with the body ("30, give or take 4.6"). "For Byte, ${p_i = 0.3}$" mixes the general index with one horse: it is
$p_2 = 0.3$. The body calls these "counts", the row calls them "the number of races that horse $i$ wins", the
bullet under the table says "counts" again. One word.

**Row $(N_1, N_2, N_3)$.** Equation correct, chances add up to 1, 0.085 reproduced (0.08505). The row is fixed at
three horses while every other row is for any number. The body counted the 2,520 orders as
$\binom{10}{5}\binom{5}{3}$. The row uses $n!/(j_1!\,j_2!\,j_3!)$ and nothing says that
$10!/(5!\,3!\,2!)$ is the same 2,520. The reader cannot connect the two. Empty cells unexplained (each count has
the mean $n p_i$ of the row above).

**Row $D_i$.** Equation correct and complete. Byte: mean 1.14, variance 3.0324, SD 1.7414. Ada: mean 0.975,
variance 0.9506, SD 0.975. All reproduced, and 1.74² = 3.03, 0.975² = 0.951. For Ada the SD equals the mean
because $p = 0.5$. The reader will take the second "$0.975" for a copying slip. Say so in four words. The numbers
are given in the order Byte, Ada. The letters table numbers Ada 1 and Byte 2.

**Row $V_k$.**
- **The equation is wrong when two horses give the same value.** "${P(V_k = f_i\,o_i + b) = p_i}$ for each horse
  $i$" says, for the post's own first plan (5% on Byte), that $P(V_k = 0.95)$ is 0.5 and also 0.2. It is 0.7. The
  same happens in the exercise race (two horses without a bet, both at 0.9398) and in every race with more than
  one horse without a bet, which is every real race in the post. Correction: write $V_k$ through the winner,
  "$V_k = f_I\,o_I + b$: if horse $i$ wins, $V_k = f_i\,o_i + b$, and that has chance $p_i$. Horses that give the
  same value share it, and their chances add."
- Mean 1.00805 → 1.008, variance 0.008427 → 0.0084, SD 0.0918 → 0.092: reproduced. (0.092² = 0.0085, a rounding
  matter only. 0.0918 would close it.)
- Mean, variance and SD are numbers only. Formulas exist (Step 5b).
- Nothing says how $V_k$ comes from the row above: $V_k = b + \sum_i f_i D_i$. That one line is what the second
  bullet under the table argues from.

**Row $W_k$.**
- Values −0.0253, +0.1310, −0.1134: reproduced. Same tie problem as $V_k$.
- Mean 0.003965 → 0.0040, variance 0.008028 → 0.0080, SD 0.0896 → 0.090: reproduced.
- From the three printed values the mean is 0.5 × (−0.025) + 0.3 × 0.131 + 0.2 × (−0.113) = **0.0042**, not
  0.0040. Print −0.0253, +0.1310, −0.1134 (gives 0.0040).
- The mean cell says "the growth rate" and no symbol. $\mu$ appears nowhere on the page.
- Numbers only. Formulas exist (Step 5b).

**The bullets under the table.**
- "We write the counts as $\text{Multinomial}(n;\, 0.5, 0.3, 0.2)$": numbers before letters, and the notation is
  never used again.
- "In the split it takes away more spread than it costs in mean": see E7.
- "(0.090/0.0040)² … about 500": 506 from the printed numbers, 511 unrounded. Fine.

**`tbl-rv.png`.** No formula is broken in a bad place. The mean column is too narrow: "30 in 100 races" stands on
four lines, "$1.14 and $0.975" on three, "the growth rate 0.0040" on four. The first column breaks
"$(N_1, N_2, N_3)$, the three numbers of wins together, in $n$ races" over five lines. The third row is about
twice as tall as the others. The rows $V_k$ and $W_k$ show bare numbers under rows that show formulas, which looks
like an unfinished table.

---

## Step 3. The lab box

- **Opening.** Can be followed, but it is one crowded paragraph (audit 40). It says the lab has "the random
  variables of @tbl-rv". The lab's table has $N_{\text{Byte}}$, $D_{\text{Byte}}$, $D_{\text{Ada}}$, $V_k$, $W_k$,
  $L_n$, $S_n$. $L_n$ and $S_n$ are not in @tbl-rv and not in the letters table. $I$ and the triple are in
  @tbl-rv and not in the lab.
- The box is headed "Press play: two bets and a reserve, race by race". The lab itself is headed "Play it: two
  bets and a reserve, race by race".
- The lab shows $D_{\text{Ada}}$ with mean "$0.98" and SD "$0.98". The whole post turns on 97.5 cents. The lab
  rounds away the number that the reader is looking for.
- **Step 1.** Agrees with `play-5.png` (fifth race Cobol, 0.893³ × 0.975 × 1.14 = 0.79, the tile says $0.79). It
  does not say where to look: the tile "Your race just now" and the row $V_k$, column "its value now".
- **Step 2.** Says what to do and three numbers, and draws no moral. The moral is on the page already, in the
  third bullet above: the mean 1.98 is as large as the give or take 2.00, so after 500 races growth and luck are
  level, and 12 gamblers in a hundred have lost money. Say it. "Byte wins 150 of your 500 races" equals the mean
  150 by the luck of this seed, and placed next to "the mean 150" it reads as if it had to. Cut the sentence about
  $N_{\text{Byte}}$, or add "exactly its mean, by luck".
- **Step 3.** Clear, and it agrees with @fig-hill (at 4.2% on Ada the bold line is crossed near 1.2% and near 12%).
  "past the brink" is Part 1's word, used correctly. It does not say "leave the races at 500". `play-sweep.png`
  shows a sweep at 5 races, where the amber curve is 100 times lower and looks flat.
- **Step 4.** The moral is supported (1.56 → 1.98, recomputed: 500 × 0.003116 and 500 × 0.003965). Two gaps. It
  should say "look at the amber curve, not at the dots": the rise of 0.42 is small against the band of ± 2.00, and
  in `play-sweep.png` your own green dots fall steeply while the curve is nearly level. And "so it works as
  insurance" is the first time the open text calls the bet on Ada insurance.
- **`play-sweep.png`.** The note "the picture is cut off at the bottom" runs into the green dots, and the tick
  "40.0%" runs into "6 below, 6 above".
- No step states something false. No step needs to be cut. Step 2 needs its moral more than its first sentence.

---

## Step 4. Errors and conflicts

**E1. "This post answers that question in four steps."** Three are listed. Six sections follow. Correction: list
what the post does (race as a toss, the cut, the reserve rule, shopping around, real odds), or write "three".

**E2. Heading "## With a cut, betting your chances loses money", and list item "2. With a cut, the rule of Part 8
loses money."** True for this race, false as a rule. Same chances, odds 1.95, 4.40, 3.60: the Market's chances add
up to 1.018, and betting your chances grows at +0.0049. Odds 1.60, 6.00, 4.00: sum 1.042, growth +0.0201. What a
cut always does is make the rule of Part 8 no longer the best (a reserve is then always better, which I checked by
argument: take the smallest factor out of every bet and put it in your pocket, and money is left over).
Correction: "With a cut, betting your chances is no longer the best", and in the list "With a cut, the rule of
Part 8 is no longer the best, and in our race it loses money."

**E3. "So the rule of Part 8 is the best one only for the game of Part 8."** Two sections later: "So the reserve
drops to 0, and the old rule of Part 8 is back." Correction: "So the rule of Part 8 is not the best one in every
game."

**E4. "- **No cut.** … Let all three horses in, and the rule divides 0 by 0."** Followed as written, the rule does
not let Cobol in. Byte: 1.20 beats 1, reserve 0.7/0.75 = 0.933. Ada: 1.00 beats 0.933, reserve 0.2/0.25 = 0.800.
Cobol: 0.80 is not more than 0.80, stop. The rule gives a reserve of 0.80 with 10% on Ada and 10% on Byte, which
pays $1.00, $1.20 and $0.80 and has the growth rate 0.0101 (computed in exact fractions). So this check passes
with a plain answer, and the 0/0 appears only if you let Cobol in against the rule's own test. Correction: "Follow
the rule. Byte gets in, then Ada, and the reserve is 0.80. Cobol brings back 0.80. That is a tie. Leave Cobol out,
and you keep 80% and bet 10% on Ada and 10% on Byte. Let Cobol in, and the formula divides 0 by 0. The tie is the
sign that there are many best splits."

The program has the mirror of this. `if markets >= 1:` carries the comment "the Market's chances leave a gap: bet
everything". A gap is a sum *below* 1, and that case never reaches this line: in the "shopping around" race
`markets` ends at 0.937 and the formula itself gives (1 − 1)/(1 − 0.937) = 0. In exact arithmetic the branch is
never reached at all (a horse that got in with the Market's sum at 1 or more would need a chance larger than what
is left; 0 hits in 200,000 random races). It is reached only by rounding: on the no-cut race, `1 - 0.8` is
0.19999999999999996, the reserve comes out as 0.7999999999999998, Cobol's 0.8 "beats" it, and the function returns
reserve 0 and stakes 0.5, 0.3, 0.2. That is a best split, by accident. Correction: change the comment to "a tie
that rounding let through: with no cut, betting your chances is one of the best splits", or test the tie with a
small tolerance.

**E5. Printed results that do not follow from their printed inputs** (the sheet: "A printed sum must work out from
its printed inputs").
- "Now the Market's chances are 0.476, 0.238 and 0.222, and they add up to 0.937": they add up to 0.936. Print
  0.4762, 0.2381, 0.2222, or say "0.937 before rounding".
- @tbl-hk-race, row "all seven": the column adds up to 1.220, the row says 1.221.
- Answers 3: "$(1 - 0.1)/(1 - 0.083) = 0.982$" gives 0.981. Use 0.0833.
- Answers 3: "$0.4 - 0.940/2.60 = 3.9\%$" gives 3.8%. The printed split then adds up to 94.0 + 3.9 + 2.2 = 100.1%.
  Use the reserve 0.9398, which the next answer uses anyway: 0.4 − 0.9398/2.60 = 3.9%.
- Answers 4: "$0.1 \log 1.2 + 0.9 \log 0.982 = 0.0017$" gives 0.0019. With 0.9818 it gives 0.0017. The remark
  "(Here the reserve needs a fourth digit …)" stands after the other sum. It is needed for this one.
- @tbl-rv, row $W_k$: see Step 2 (0.0042 from the printed values).

**E6. "a dollar on such a player brings back 77 cents on average, because of the cut."** 77 cents is 1/1.30, the
return when your chances are the Market's chances scaled to add up to 1. With 16% for McIlroy those chances add up
to 1.057. If the others share the 84% that is left, in the Market's proportions, a dollar on them brings back
0.84/(1.30 − 0.133) = **72 cents**. The conclusion stands (72 is below 0.969). Correction: "brings back 72 cents".

**E7. "In the split it takes away more spread than it costs in mean."** Against the plan that the body compares
with, 5% on Byte, the best split has a *higher* mean factor (1.0081 against 1.0070) and *more* spread (SD 0.0918
against 0.0871). The sentence is true only against a plan that the body never shows, 6.5% on Byte with nothing on
Ada (mean 1.0091 → 1.0081, SD 0.113 → 0.092). And "more spread than mean" sets two unlike amounts against each
other without saying how. Correction: "Take the stakes of the best split and leave out the bet on Ada. The mean of
your factor rises a little, from 1.0081 to 1.0091. Its usual distance rises a lot, from 0.092 to 0.113. The growth
rate falls from 0.0040 to 0.0031." (These are also the numbers of lab step 4: 1.56 and 1.98 after 500 races.)

**E8. Tennis: the worked example against its conclusion.** "So some of the edge was probably never there" draws a
conclusion from the seven years. The bold line under it says "seven years of bets cannot tell you whether you have
one". What supports the bold line is a fact that the page does not state: the plan is log 5.0 = 1.61 and the usual
distance is 1.64, so even with true chances about one gambler in six ends below $1 (computed: 16.3%). State that,
and call the 1-in-28 result a warning, not a verdict.
"With an edge of a cent or two in the dollar": no edge is printed. From what is printed (plan 5.0, 2,440 bets,
1.8% average stake) the stake-weighted edge is about 2 × 1.61/(2,440 × 0.018) = 7 cents in the dollar. UNSURE: a
plain average over bets can be much lower than a stake-weighted one. Print the number that the sentence means.
Recomputed and correct: 2.96/1.64 = 1.80, and once in 28.

**E9. "Put $1 on every horse of every race. Then 75 cents of each dollar come back."** This is offered as what
"such a cut" does. A cut alone, with chances that add up to 1.23, returns 1/1.23 = 81 cents on a dollar on every
horse. The other 6 cents are the bias, which the next paragraph has not yet introduced: equal dollars put most
money on long shots. The same in golf: "Put $1 on every player, and 30 cents of each dollar come back" stands
right after "the chances add up to 1.40", and 1/1.40 is 71 cents. In golf the cut explains 29 of the 70 lost cents.
Correction: one sentence each. "The cut alone would leave 81 cents. The rest goes missing because a dollar on
every horse puts most of the money on horses that seldom win, and those are the worst bets, as the picture shows."

**E10. Headings against their sections.**
- "### Golf: a race with more than a hundred horses": the race that the section works through, the Masters of
  2025, has 95 players with odds.
- "### Hong Kong: seven horses, and chances that add up to 1.22", then "Is this race unusual? No.": the usual race
  has about 12 runners and 1.23.
- "## Two bookmakers and one horse": from the third paragraph on it is three bookmakers and three horses.

**E11. "In three real markets the Market's chances add up to about 1.03, 1.23 and 1.40."** The order is tennis,
Hong Kong, golf. The sections ran Hong Kong, tennis, golf. The 1.03 is Pinnacle's. Every tennis bet in the post was
placed at Bet365, where the sum is 1.055. "The larger that number, the more often the best split is to keep
everything" rests on two counts (0 bets in 3,853 races, a bet in 2,440 of 15,673 matches) made with two different
kinds of "your chances". Golf has no count. Correction: "about 1.05, 1.23 and 1.40", in the order of the sections,
and "In Hong Kong the rule never bet. In tennis it bet in one match of six."

**E12. Figures.**
- `fig-hill.png`: the dot "only Byte" sits on the left axis and is cut in half. Its label runs through a line.
  "@fig-hill shows that no other pair of stakes does better" is true only with nothing on Cobol (the caption says
  so, the sentence does not). The caption does not say that dashed lines mean a growth rate below 0.
- `cover.png`: the legend covers the label of the second "Byte wins" bar ("$1.14" with the last digit hidden).
- `fig-hk-back.png` against "People pay too much for the small chance of a large win": the picture supports it
  with one bar (36¢). From 1% upward the bars run 76, 78, 80, 77, 81, 86, 84, 83, 85, which is not a steady rise.
  The text does not claim a steady rise, so this is not an error. "A dollar on the favourite of a race brings back
  83 cents" cannot be read off the picture (UNSURE, audit 23).

**E13. "- **The counts are not independent.** … the other two win fewer."** Together, not each. Correction: "the
other two together win fewer".

**E14. "So let us build the best chances that these numbers alone can give."** One fitted number is not the best
that the numbers can give. Correction: "So let us build chances from these numbers alone."

**E15. "The function below returns the reserve and the stakes. To test it, we let a second function try every
split"**: there are three functions, and the tester is the third. `by_trying` uses `b` for a count of steps on
Byte while the text uses $b$ for the reserve. Rename the loop variables.

**E16. "Why is the cut so large? A bookmaker shaves a little off every price, and … there are 156 prices."** A
shave of the same share off every price gives the same sum for any number of prices. Correction: "A bookmaker adds
a little to every Market's chance, and in most of these tournaments there are 156 of them."

**E17. "The odds of 7.5 stand for 13.3%."** Scaled as the post scales every other Market's chance, they stand for
10.3%. Your 16% is then half as much again as the Market's opinion, not a fifth more. Say which one is meant.

Checked and correct: 0.0000338, 2,520, 0.085, 4.6, the three Market's chances and 1.054, −0.0391, 0.68, +0.0101,
5%, 0.0034, 0.0040, $30 and $53, 0.950 and 0.893 in @tbl-steps, 6.5% and 4.2%, the one-horse algebra, 1.068,
0.0727, 0.0656, 1.221 unrounded, "four times as large", 12 runners, 1/0.825 = 1.21, 3,983 + 3,853 = 7,836, 1.025
and 1.046, 0.481, 0.962, 3.3%, the golf Market's chances, 1.20, 0.969, 3.1% twice, the exercise's 1.051, the four
returns, 0.940, 2.2%, 1.8%, 0.0029 and "about 40%". The bold rule "more than 1, keep a reserve; less than 1, bet
everything, and bet your chances" holds in general.

---

## Step 5. The series' rules

- **A later part used as if read.** "Part 9 found the same thing in the stock market, where ten years of days were
  too short to learn the edge. And it gave the same advice". The reader has read Parts 1 to 8. Write "Part 9 will
  find".
- **"step" for a usual distance.** "The log of what you got is 1.8 such steps below the plan." In this series a
  step is one log factor (Part 1: the *average step*). Write "1.8 usual distances".
- **"the plan" with two meanings.** "The obvious plan", "A better plan", "the first plan": a way to split. "the
  plan was a factor of 5.0", "is the plan, give or take 1.64", "below the plan": what the strategy was worth
  (Part 2's words, and $\overline{\mu}_n$).
- **A second name for the Market's chances.** "With the crowd's chances", "better than the crowd's".
- **The growth rate has no letter.** $\mu$ is not on the page. The mean cell of $W_k$ says "the growth rate". The
  lab uses $L_n$ and $S_n$, which neither table of this post lists.
- **The sum of the Market's chances has no name.** The page says "the Market's chances add up to" more than a dozen times.
  The sheet has the *book* $\beta$ for it. UNSURE whether this post is meant to come before the post that names it.
- **General case first.** "We write the counts as $\text{Multinomial}(n;\, 0.5, 0.3, 0.2)$". The rows $V_k$ and
  $W_k$ (Step 5b).
- **Index.** "For Byte, ${p_i = 0.3}$" is $p_2$. The lab writes $N_{\text{Byte}}$, $D_{\text{Ada}}$, the tables
  write $i$ = 1, 2, 3.
- **Words of later parts, used without a first definition here.** "nothing to insure" and "works as insurance"
  (Part 10's *insurance*; the companion word on the sheet is *hedge*). "At the top of a hill" in the closed box
  (Part 9's *hill*, *top*), where the growth rate has not been called a hill. "long shot" (Part 10), spelled three
  ways: "longshots", "favourite–longshot", "the long shot".
- **A printed sum must work out from its printed inputs.** Six cases, E5.
- **Headings must match their sections. Round claims in the safe direction.** E2, E3, E10.
- **A loop variable in a printed program.** `b` in `by_trying`.
- **The closed table of the letters** lists none of the random variables ($I$, $N_i$, $D_i$, $V_k$, $W_k$, $L_n$,
  $S_n$) and not $n$, $k$, $j$, $p$, $q$, $o$, $f$ (used without index in "One horse").
- Not broken: capital for random and small for a value ($I$ and $i$, $V_k$ and $v_i$), $b$, $f_i$, "on average",
  "give or take", "the gambler in the middle", "vig" only once, the closer (11 words). No short bar, no "in the
  mean", no "typical".

## Step 5b. The general case first

**Rows of the table given only as numbers.** Each formula was tried on the post's race and on the four-horse race
of the exercise (0.4, 0.3, 0.2, 0.1 at 2.60, 3.00, 4.00, 12.00 with the best split), against a direct count.

| Row | Cell | Formula in the post's letters | Post's race | Exercise race |
|---|---|---|:-:|:-:|
| $V_k$ | mean | $b + \sum_i p_i f_i o_i$ | 1.0081 | 1.0059 |
| $V_k$ | variance | $\sum_i p_i\,(f_i o_i + b)^2 - \mathbb{E}[V_k]^2$ | 0.00843 | 0.00642 |
| $V_k$ | SD | the square root of that | 0.0918 | 0.0801 |
| $W_k$ | mean | $\mu = \sum_i p_i \log(f_i o_i + b)$ | 0.00396 | 0.00285 |
| $W_k$ | variance | $\sum_i p_i\,\bigl(\log(f_i o_i + b)\bigr)^2 - \mu^2$ | 0.00803 | 0.00586 |
| $W_k$ | SD | the square root of that | 0.0896 | 0.0766 |
| $(N_1, N_2, N_3)$ | mean | each count has the mean $n p_i$ of the row above (a pointer is enough) | | |

For the best split the mean of $V_k$ is also $\sum_{\text{in}} p_i^2 o_i + b\,(1 - \sum_{\text{in}} p_i)$ (same
two numbers).

**In the body.**
- "**The growth rate of a split is the mean of the log of its factor**": words, then only numbers, in the whole
  open text. General form: $\mu = \sum_i p_i \log(f_i o_i + b)$. It is the one formula that the post is about, and
  it appears only as the Python line `sum(p * math.log(reserve + f * o) …)`.
- "Now follow the rule of Part 8, and bet your chances": the factors are $p_i o_i$ and the growth rate is
  $\sum_i p_i \log(p_i o_i)$. Given as 0.975, 1.14, 0.72 and −0.0391.
- "Put 51.3 cents on Ada, 26.3 cents on Byte and 27.8 cents on Cobol": put $1/o_i$ on every horse, pay
  $\sum_i 1/o_i$, get $1 back. Exercise race: 0.385 + 0.333 + 0.250 + 0.083 = 1.051 for a sure dollar.
- "Split a dollar by these chances, and you get back $1/0.937 = 1.068$ dollars": $1/\sum_i (1/o_i)$ for every
  dollar. Exercise race: 1/1.051 = 0.951.
- "Look at the last column of @tbl-race. Byte is the only horse": the stake $(po - 1)/(o - 1)$ is shown as
  $(0.3 \times 3.80 - 1)/(3.80 - 1)$ here and in letters sixty lines later. McIlroy: 0.20/6.5 = 3.1%, the same
  form.
- "- **The edge is small, and the luck is large.**": level after $(\operatorname{SD}[W_k]/\mu)^2$ races. Post's
  race 511, exercise race 719.
- "The log of what you got is 1.8 such steps below the plan": (log of the plan − log of what you got) divided by
  the usual distance.

---

## Step 6. Verdict

### The five places that most need work, worst first

**1. The tennis result ("Your chances had promised something else." to "With half of every stake, the $1 becomes
71 cents.").** Audit 28, 29, 30, E8. Replace the paragraph with a four-row table and three plain sentences.

| | |
|---|:-:|
| What your chances promised, as a log: log 5.0 | 1.61 |
| What you got, as a log: log 0.26 | −1.35 |
| The usual distance of that log | 1.64 |
| The gap, 2.96, in usual distances | 1.8 |

"Luck that bad comes about once in 28 tries. That is a warning, and no proof. But look at the first and the third
row. The promise is no larger than the usual distance. So even with true chances, one gambler in six would have
lost money in these seven years." Then the bold line follows. Print the edge that "a cent or two" means. Write
"Part 9 will find".

**2. The rule arrives as a recipe ("2. **Go down the list…" and "Look at step 2 of the table once more.").** Audit
10, 11. The reason is short and already on the page. Give it before the three steps, in this order. First the
result: "If a horse with a bet wins, you hold your chance times the odds." Then the stake: "So your stake times
the odds, plus the reserve, is your chance times the odds. That gives the stake: your chance minus the reserve
times the Market's chance." Then the reserve: "The stakes and the reserve add up to 1. That fixes the reserve."
The line "Check that nothing is missing: 0.893 + 0.065 + 0.042 = 1" is then where the reserve comes from, and no
longer a check. Cut the comparison of 97.5 cents with 95 cents, or say plainly what it compares.

**3. The third check and the program's comment ("- **No cut.**", `if markets >= 1:`).** E4. Use the wording given
there. A reader who tests the rule on the game of Part 8 gets a clean answer, and the post tells them that they
should have got 0 divided by 0.

**4. The table's rows $V_k$ and $W_k$, and the second bullet under it.** Step 2, E7, 5b. Write $V_k$ through the
winner so that ties are right. Add the line $V_k = b + \sum_i f_i D_i$. Put the six formulas in. Print the three
log values with four digits. Replace the "spread" sentence with the three numbers of E7. Widen the mean column.

**5. The cut and the bias are mixed in the real-odds section.** E9, E6, E16, E11, audit 22 and 33. Four numbers
are blamed on the cut that it does not explain: 75 cents, 30 cents, 77 cents and "156 prices". Add the one
sentence of E9 in Hong Kong and in golf, change 77 to 72, change "shaves a little off every price" as in E16, and
quote 1.05 for tennis.

Cheap and worth doing on the same pass: "four steps" (E1), the heading and the "only" of section 2 (E2, E3), the
six printed sums (E5). To make room, cut the count of orders from the first section (audit 3): keep "only the
counts matter", move 2,520 and 0.085 into the table's row, and use the space for the missing line of audit 5 and
the formula for $\mu$.

One optional change to the exercise: no horse that loses on average gets in, so the exercise does not practise the
idea in the post's last line. With odds of 3.20 in place of 3.00 on the second horse it does. Checked: returns
1.04, 0.96, 0.80, 1.20; reserves 0.982, 0.940, 0.911; the second horse gets in at 0.96 against 0.940; stakes 5.0%,
1.5%, nothing and 2.4%; growth rate 0.0030.

### Ratings for this reader

- Clarity of the ideas: **6**
- Ease of reading: **6**
- Wish to read the next part: **7**
