# Series review A: letters, tables and numbers across the fourteen posts

Scope: `_series/digest.md` (read whole), `variables.md`, `landing.md`, `parts.yml`, `sheet.md`, and
Grep over the fourteen `page.md` files. Line numbers are lines of `page.md`. Posts: P1 to P10 are
the parts, C1 `kelly-many-horses`, C2 `kelly-where-the-cut-hides`, C3 `kelly-overlapping-bets`,
C4 `kelly-and-mean-variance`. Scripts: `_series/work/a2_defs.py`, `a2_cells.py`, `a2_formulas.py`
(and the earlier `a_check.py`, which recomputes the doubtful cells of Parts 1, 4, 5, 6, 7).

Every finding below needs a change. Worst first inside each section.

## A. Two posts contradict each other

**A1. Parts 1 and 2 promise a capital letter that Part 5 does not use.**
- P1 `favorable-games-wealthy-friend` l.696: "(Part 5 has a growth rate that is random, and it gets a capital Greek letter.)"
- P2 `favorable-games-fractions` l.481: "Part 5 meets one, and gives the random growth rate a capital letter."
- P5 `favorable-games-magnitude` l.420 to 426 writes $\mu(2G_n - 1)$ and says "This one is random, and still it needs no new letter." The sheet says "No capital mu."
- Fix P1: "(Part 5 has a growth rate that is random. It keeps the letter $\mu$. The random stake goes into the brackets.)"
- Fix P2: "Part 5 meets one. There the stake is random, and it stands in the brackets of $\mu$."

**A2. "The cut" has two sizes, and the post about the cut uses both.**
- P2 l.385: "With a cut of 5%, they hand over \$1 for every \$1.05 that they owe you", so odds of 2 become 1.905. The P2 widget says "The cut c divides the odds by 1 + c". P8 l.606: "it takes a cut of 5%. Then it divides its odds by 1.05." C1 l.69: "The extra 0.054 is the cut." All three mean the book minus 1.
- C2 l.38 defines "the cut = 1 − 1/β", and its coin with a cut of 5% has odds of 1.9, not 1.905. By C2's formula the cut of Part 2 is 4.8%, and the cut of C1's race is 5.1%.
- C2 breaks its own definition: l.179 caption "Three ways to take a cut of 5.4% out of the odds 1.95, 3.80 and 3.60" (1 − 1/1.054 = 5.1%).
- C2 l.41 "A book of 1.40 is a cut of 29%" against C2 l.59 "A book of 1.40 is a cut of 28%" (1 − 1/1.40 = 28.6%).
- Fix, in C2 only. After the formula add: "Parts 2 and 8 and the last post measured the cut in the first way, as the book minus 1. Their cut of 5% is a book of 1.05. By the second measure it is 4.8%." Change the caption to "out of a book of 1.054". Make l.59 say 29%, or print the book with one more digit.

**A3. The letter $c$ is the cut in Part 2 and the commission in the companions.**
- P2 lab l.556: "Set *Play moves* to *the cut, c*". Widget: "The friend's cut, c" and "The cut c divides the odds by 1 + c."
- C2 l.67 to 70 and C3 l.170: "with a commission $c$, odds of $o$ become $1 + (1 - c)(o - 1)$". Both letters tables: "$c$ | the commission of an exchange".
- Two quantities, two formulas, one letter. Part 2's body never uses a letter for the cut, and its letters table has no $c$.
- Fix P2: drop the letter in the lab. Label "The friend's cut", option "the cut", note "The cut divides the odds by 1 plus the cut."

**A4. The share of your money on horse $i$ has two letters, and no post says so.**
- P8 l.110 to 122: "any split with the shares $\lambda_1, \lambda_2, \lambda_3$". P10 l.269: "The share of your money in bet $j$ is $\lambda_j$", with $i$ for outcomes.
- C1 letters table: "$f_i$ | your stake on horse $i$, as a share of your money", plus the reserve $b$. C4 table: $f_i$ and $f_{\text{Ada}}$.
- Fix C1, where $f_i$ first appears: "Part 8 wrote $\lambda_i$ for the share on horse $i$, because all the money was on the horses. Here some money stays in your pocket. So each horse gets a stake $f_i$, and the reserve is $b$."
- Same passage of P8, l.116: "With $x = \lambda_j / p_j$ it gives" but every sum runs over $i$. Write $\lambda_i / p_i$.

**A5. The stock sentence "$P(X = x)$ …" collides with the post's own $x$ or $X$ in three boxes.**
- P4 l.562: "…$X$ takes the value $x$. So the first row says: the chance that your ratio after the next toss is $x\,(1 + f)/(1 + f^*)$ is $p$." Here $x$ is the present ratio (P4 letters table).
- P6 l.587: same sentence, then the rows $T(x)$. P6 letters: "Here $x$ is the goal".
- C4 l.253: same sentence, and in C4 "$X$" is "your return", with $X_i$ two rows down.
- Fix in P4, P6 and C4: "As in Part 1, an equation $P(\ldots = \ldots)$ gives the chance that the random variable on the left takes the value on the right."

**A6. The letter $d$ has five meanings.**
- P2 l.228: "Write $d$ for the edge", then l.234 "write $x$ for that stake, so $x = 2d$". The same post has $D_k$, and by the series' rule a small $d$ is a value of $D$. Neither $d$ nor this $x$ is in P2's letters table.
- P5 l.118 "$d$ is the distance from the top", l.261 "Call this distance $d$" (from $m$). P6 lab "*the doublings, d*", "$3d$". P9 table "$Y_d$, the extra of day $d$", "$C_d$, toss $d$". P10 "$d_1, \dots, d_{18}$", "$\overline{d}$".
- Fix P2: use $f^*$. "At even money the edge is $p - q$, and it is also the best stake $f^*$. So $p = (1 + f^*)/2$ and $q = (1 - f^*)/2$. Now stake twice the best, $2f^*$."
- Fix P9: write $Y_k$ and $C_k$, "day $k$". Part 1 fixed $k$ for "which toss", and Part 8 already has "half-hour $k$".
- P10 keeps $d_i$ and $\overline{d}$: there they are values of $D$, as the rule wants.

**A7. In Part 6, $t$ and $m$ break the rule for small letters.**
- P6 l.430: "Let $t$ be the mean number of plays from \$14." In P5 and P7 $t$ is the number of tails, and P6 itself has the random $T(x)$, so $t$ reads as a value of $T$.
- P6 l.31 "$m$" is the mean number of plays for one doubling. P6 l.517 "Call this number $m$" is the mean number of tosses for one step. P4 has $m$ as a value of $M$, P5 as the helper's number.
- Fix P6: write $m_{14}$ for $t$ ("the mean number of plays from \$14"). In the answer at l.517 call the new number $m_1$ or say "the mean for one step".

**A8. C3: the lab plays another split than the table, and says it is the same.**
- C3 table: "$V$, your factor for the race with the best split", growth rate 0.0064. That split is 2.4% Ada, 3.7% Byte to win, 10.1% Byte to place (l.90).
- C3 lab: "The lab starts with 2.5% on Byte to win, 11% on Byte to place", and step 4 gives "0.62" for 100 races, which is 0.0062 per race. The opening says "This is the same lab with the random variables of @tbl-rv".
- Fix C3 lab: "The table's last two rows also have 2.4% on Ada. The lab has no bet on Ada, so its growth rate is 0.0062 and not 0.0064."

**A9. C4 gives Part 2 the word that Part 1 fixed.**
- C4 l.214: "Part 2 found where that ends for the coin, and called it the brink". P1 l.432: "This is the **brink** …, and we write it $f_c$".
- Fix C4: "Part 1 called that point the brink. Part 2 showed that it lies at about twice Kelly's stake."

**A10. Two posts state a rule for Greek letters that the series does not follow.**
- P7 l.104: "The number of tickets is a fixed number, so it gets a Greek letter." C2 l.27: "A book is a fixed number, and in this series fixed numbers get Greek letters".
- But $p$, $q$, $f$, $o$, $n$, $r$, $a$, $b$, $c$, and P7's own $w$, are fixed numbers with Latin letters. P1 l.696 only says "Small Greek letters are fixed numbers."
- Fix P7: "(The letter $\kappa$ is the Greek k. Breiman writes a capital $K$. In this series a capital is a random variable, and the number of tickets is fixed.)"
- Fix C2: "We write it $\beta$, the Greek b. (The Latin $b$ is the reserve of the last post.)"

**A11. The star.**
- P1 l.696: "a star marks the best". P3 l.25: "A star marks what belongs to the Kelly gambler". P7 l.524: "The star is Kelly's, as always. Here it does not mark the best". Variables page l.32: "a star marks the Kelly gambler".
- Fix P1 l.696: "A star marks the best stake, and everything that belongs to the gambler who stakes it."

**A12. C1 l.205: a printed sum that does not work out.**
- "they add up to 0.937" (the printed 0.476 + 0.238 + 0.222 make 0.936) and "\$1/0.937 = 1.068\$" (it is 1.067). The exact numbers are 0.9365 and 1.0678.
- Fix C1: print "0.9365" in both places.

## B. The fourteen tables as one design

**B1. Empty cells that no box accounts for.** Only P8 and C1 explain one ("The winner of a race is a name, so it has a distribution but no mean").
- P4: largest ratio (mean, variance). P5: splitter (all three). P6: overshoot (variance, SD). P7: $(H_1, H_2, H_3)$ (all three). P8: $U_k$. P9: both "$Y_d$ after …" rows (mean). C1: $(N_1, N_2, N_3)$. C3: $(I_1, I_2, I_3)$.
- The P4 widget already has the sentence: "The largest ratio and the climbs have no simple formula, so their formula cells are empty."
- Fix: put a dash in every such cell, and one line under each caption: "A dash means that the values are names and not numbers, or that there is no short formula."

**B2. Cells with numbers only or words only although a formula exists** (the author's ruling). Formulas checked in `a2_formulas.py`.
- P1 $S_n$: "about 81,000", "\$285". Formula: $S_0^2\,\bigl[(1 + 2(p - q)f + f^2)^n - (1 + (p - q)f)^{2n}\bigr]$.
- P2 $W_k$, P5 rows 1 to 3, C2 $W_k$, C4 $W$: "$pq$ times the squared distance between its two values". P1 has the same variable as $\sigma(f)^2$. Settle on a formula in letters, for example $pq\,\bigl[\log\tfrac{1 + (o - 1)f}{1 - f}\bigr]^2$. C4's row is P1's row with the same numbers: write $\sigma(f)^2$ and $\sigma(f)$ there.
- P3 row 3: "1 plus the variance of the first row, to the power $n$, minus 1". Formula: $\bigl(1 + \tfrac{(f - f^*)^2}{4pq}\bigr)^n - 1$.
- P6 $T(x)$ mean: "the distance $\log x$ plus the mean overshoot, divided by $\mu^*$". Formula: $(\log x + \mathbb{E}[\text{overshoot}])/\mu^*$.
- P7 $S_3$: "about 228,000", "\$478". Formula: $1{,}000^2\,P(1 - P)$ with $P = p^3 + 3p^2q$. $S_3^*$: "about 34,900", "\$187". Formula: $500^2\,\bigl[(4p^3 + 4q^3)^3 - (1 + (p - q)^2)^6\bigr]$.
- P8 $V_k$: "0.0196", "0.14". Formula: $\sum_i p_i (p_i o_i)^2 - (\sum_i p_i^2 o_i)^2$. $W_k$ mean: "the growth rate". Formula: $\sum_i p_i \log(p_i o_i)$. $Q_k$: "the log-loss", "0.0097", "0.098": needs a letter for the model's chance, see B5.
- P9 $C_d$: all four cells are numbers. Formula: $P(C = +s) = \tfrac12 + \tfrac{\overline{y}}{2s}$, $P(C = -s) = \tfrac12 - \tfrac{\overline{y}}{2s}$, mean $\overline{y}$, variance $s^2 - \overline{y}^2$.
- P10 rows 3 to 5: numbers only. The body has the letters (l.269): $P(D_{\text{stocks}} = o_{i2}) = p_i$, mean $\sum_i p_i o_{i2}$, and $V = \lambda_1 + \lambda_2 D_{\text{stocks}} + \lambda_3 D_{\text{option}}$.
- C1 $V_k$: "1.008", "0.0084", "0.092". Mean: $b + \sum_i f_i\,p_i\,o_i$. $W_k$ mean: "the growth rate". Formula: $\sum_i p_i \log(f_i o_i + b)$.
- C3: every mean, variance and SD is a number only ("\$1.14 | 3.03 | \$1.74", …), and this is the one box that says "Each row gives the general case first". Rows 2 and 3 are $o\,P$, $o^2 P(1 - P)$, $o\sqrt{P(1 - P)}$ with $P$ the chance that the bet pays. Row 1 in letters: $p_i \times \tfrac{p_j}{1 - p_i}$.
- C4 last row: "0.0077 | 0.0077 | 0.088". Mean: $\sum_i f_i\,(p_i o_i - 1)$.

**B3. Part 4's table has no SD column.** The other thirteen have five columns, and P4's own lab shows an SD. Add it: $x\,\lvert f - f^* \rvert / (2\sqrt{pq})$, 0.88 for $F_{10}$, 1.18 for $M$, $\sqrt{q/p}$ for the all-in-once gambler.

**B4. One letter, three ways to index it.**
- Factor and log factor: $V_k$, $W_k$ (P1, P2, P8, C1). $V$, $W$ (P10, C3, C4). $D$ beside $W_k$ in one table (C2). And P5, P6 tell the reader that a bare $W$ is Breiman's $\mu^*$. Settle on $V_k$, $W_k$ everywhere.
- Horse: $D_i$, $N_i$ in the tables of P8 and C1, but $D_{\text{Byte}}$, $N_{\text{Byte}}$ in their labs (C1 step 2) and $f_{\text{Ada}} X_{\text{Ada}}$ in C4's table. Keep both, and say once in each box: "$D_{\text{Byte}}$ is $D_i$ for Byte."
- C3 writes one $o$ for two different odds ("at odds of $o$" in the win row and the place row). Write $o_{\text{win}}$, $o_{\text{place}}$.
- C1: "$P(N_i = j)$", "$j_1, j_2, j_3$". By the rule the value of $N_i$ is $n_i$, with $n_1 + n_2 + n_3 = n$.
- $D$: $D_k$ (toss, P2), $D_i$ (horse, P8, C1), $D$ (C2), $D_{\text{win}}$ (C3), $D_{\text{option}}$ (P10). Fine, if each box says what the index counts. P2 and P8 do. C2 does not.
- C2 mean cell "$\mu(f^*)$". P1, P5, P6 write $\mu^*$.

**B5. A chance in different forms.**
- "$P(I = i) = p_i$" (P8, C1) against "$P(\text{horse } i \text{ wins}) = p_i$", "$P(\text{Ada wins}) = 0.5$" (C4) and "$P(\text{Byte is first})$" (C3, where $I_1$ exists: $P(I_1 = \text{Byte})$).
- P8 $Q_k$: "$P\bigl(Q_k = -\log(\text{your chance of heads})\bigr) = p$". Words inside the equation, because the model's chance has no letter in the series. Give it one (the sheet has none; $g$ is the learner's guess in P5 and would fit).
- P3 and P4: "$P(\text{final ratio} = 0) = 1$". P3's box has $X_\infty$. Either is fine, but say "final ratio" in both captions.

**B6. One variable, different words.**
- $\overline{W}_n$: "the average step after $n$ tosses" (P1 table), "the average of your first $n$ log factors" (P2 table, and the lab rows of P2 and P8). The fixed word is *average step*.
- $W_k$: "the log factor of toss $k$" (P1, P2, C2, C4), "the log of that factor" (P8, C1, C3). The fixed word is *log factor*.
- $D$: "brings back" (P2, P8, C1, C2, C3), "becomes" (P10).
- P8 mean of $Q_k$: "the log-loss". P8 l.186 defines the log-loss as "the average of all your penalties", a number from data. The mean of $Q_k$ is what that average closes in on. Write "the mean penalty".
- P10: the body calls what a dollar becomes $o_{ij}$, the table calls it a value of $D_{\text{stocks}}$. Tie them (see B2).

**B7. One symbol for several random variables inside one table.**
- P9: "$Y_d$" is the draw from the whole bag, "$Y_d$ after one of the quietest months" and "$Y_d$ after one of the wildest months". Three distributions, one symbol.
- P10: "$D_{\text{option}}$" and "$D_{\text{stocks}}$" each stand for a bag of 18 slips and for the small world.
- Fix: mark them, for example $Y_k^{\text{quiet}}$, $Y_k^{\text{wild}}$, and "in the small world" as a superscript or a second letter.

**B8. Opening lines and captions.**
- Order: P8 and C4 say "So the first row says" before they name the letters. The other twelve name the letters first. C3 says "So the second row says".
- P1 and P2 use $q$ in the table and never say $q = 1 - p$ in the opening. P3 to P7 do.
- "…the square root of the variance and the usual distance from the mean" (P2, P3, P5 to P8, P10, C1). The last five words are missing in P9, C2, C3, C4. P4 has "the square of its standard deviation".
- Captions: "Every random variable of Part 1/2", "The ratio to Kelly as a random variable" (P3), "The random variables of Part N" (P4 to P10), "of this post" (C1 to C4). Settle on the third.
- C4's caption has no sentence on squared units. Its returns are per dollar, so say so.

**B9. Tables of letters.**
- P8, P9 and P10 have none. P1 to P7 and C1 to C4 have one. P8 needs it most: $\lambda_i$, $p_i$, $o_i$, $I$, $D_i$, $Q_k$, $U_k$, $\overline{w}_n$.
- C1's omits the capitals of its own table ($I$, $N_i$, $D_i$, $V_k$, $W_k$). C2 and C3 list theirs.
- Missing rows: P2 $d$, $x$. P5 $c$ and the first $d$ (l.118). P6 $d$. P7 $t$.
- "The letters of … keep their meaning" opens P2 to P7 and C1. C2, C3, C4 have no such line. C1's is not true for $b$ (the upper level in P4).

**B10. The gathered page `variables.md` (generated by `rv_tables.py`).**
- l.75 "in several forms. the table lists them." and l.178 "the *usual move*. the table lists" start a sentence with a small letter.
- l.254 and l.258: links "../../../posts/../../posts/kelly-overlapping-bets/#tbl-orders" and "…/#fig-hold". On a site served from a subfolder these climb above the site. UNSURE: not tested in a browser.
- l.236: C2's opening has lost the sentence that names $p$, $q$, $o$. Only "The numbers under the formulas are for the coin that you believe…" is left.
- l.17 "A *random variable* is a number that chance has not decided yet." P8 and C1 have winners that are names.

## C. Numbers that come back

Checked and consistent: the 60% coin, 20%, 0.0201 (0.02014, 0.0201355), 7.49, the brink (38.9%, 39%, 0.389), 0.0054, 690.27, 686.13, 8,516 days, 8,264 years, 252, 9.3% and 18.6%, 265% and 270%, 630%, the race (0.5, 0.3, 0.2 at 2, 4, 4 and at 1.95, 3.80, 3.60), 0.0101, 4.2% / 6.5% / 89.3%, 0.0040, −0.0340, 43 tournaments, 7,836 races. `a_check.py` reproduces the doubtful cells of P1, P4, P5, P6, P7. Every row whose chances can be added adds up to 1.

- **C-1. P9, 530% against 555%.** l.183: "at a stake of 530% you are back where you would be with the savings account". Lab step 3: "from a stake of 555% on it is below 0". Both are right, because the lab's curve counts the interest. They read as a conflict. Fix the lab step: "from a stake of 555% on it is below 0. (It falls below the savings account at 530% already, as in @fig-hill.)"
- **C-2. P3, 0.094 against 0.0937.** Table: "0.094". Lab step 1: "the variance 0.0937". The exact number is 0.09375. Print 0.0938 in both, or 0.094 in both.
- A2 and A12 above are number conflicts too.

## D. The lab boxes as one set

**D1. Realised values written with capitals.** P1's box says "These are the small letters of this part: $h_k$, $v_k$, $w_k$". Then P1 step 1: "In your game $H_k$ jumps between 0 and 1, $V_k$ between 0.8 and 1.2, and $W_k$ between −0.223 and +0.182." P2 step 1: "In your game $D_k$ is \$0 each time, $V_k$ is 0.9 and $W_k$ is −0.105." Write the small letters, or no letters.

**D2. $L_n$ in boxes whose post never has it.** "The total growth $L_n$" stands in the lab steps of P2, P8, P9, C1 and C2. None of these has $L_n$ in its table or its body, and P8 and P9 have no table of letters. Add to the stock opening: "Every lab also has two rows from Part 1: $L_n$, your total growth, which is the log of what your dollar has become, and $S_n$, your fortune."

**D3. "This is the same lab with the random variables of @tbl-rv" is not true in five posts.** P4 (no row for the final ratio), P6 (no $T(1{,}024)$, no overshoot), P8 (no $I$, $Q_k$, $U_k$), C1 (no $I$, no triple), C3 (see A8). Write: "This is the same lab, with those random variables of @tbl-rv that a game can show."

**D4. Is the stock opening enough for a reader who arrives cold?** Yes for the controls, because each of the seven widgets that I opened prints its own legend under its table (lines, dots, amber line and band). One thing is missing: the steps say "read the tiles" (P2, P4, P5, P7, P8, C2, C4) and no opening says what a tile is. Add: "The tiles over the table show a few numbers of your game."

**D5. Steps without a reason.** The pattern is what to do, what you see, why. No "why" in P2 step 2, P5 steps 1 to 3, P8 steps 2 and 3, P10 steps 1 and 2, C2 steps 1 and 3.

**D6. Names.** Consistent: *One step*, *Play*, *Play moves*, "the amber line/curve", "your own green dots", "the hundred's average". Three small things. P9 names no slider for "let the days run to 1,260", where the others name "*Tosses so far*". "Hill" (P1, P2, P9, C4) and "valley" (P5) are both right. The button is "New coins" in P1, P2, P4 and P5, "New luck" in P6 and "New races" in P8 and C1, and no box mentions it. (I opened seven of the fourteen screenshots: P1, P2, P4, P5, P6, P8, C1.)

## E. The list of letters with more than one meaning (for the author's own table)

| Letter | Meanings, and where |
|---|---|
| $x$ | a value of $X$ (P1). A stake of twice the best (P2 l.234). The ratio now (P4). The goal (P6). A slip (P10 l.665). The argument of a log (P2, P8, C4). |
| $X$ | any random variable (all boxes). $X_n$, a quantity in Fatou's box (P3). Your return, and $X_i$ (C4). |
| $d$ | the edge (P2). Two distances (P5). Doublings (P6 lab). A day (P9). Values of $D$ (P10). |
| $m$ | a value of $M$ (P4). The helper's number (P5). Two means (P6). |
| $t$ | the number of tails (P5, P7). A mean number of plays (P6). |
| $c$ | the cut (P2 lab). A curvature (P5 l.118). The commission (C2, C3). |
| $b$ | the upper level (P4). The reserve (C1). |
| $j$ | halvings (P6). An allowance of tails (P7). A bet (P10). A number of wins (C1). A slip (P9). A horse, once (P8 l.116). |
| $i$ | a horse (P8, C1, C4). An outcome (P10). A slip (P9, P10). |
| $w$ | winning sequences (P7). In $w_k$, $\overline{w}_n$ a value of $W$ (P1, P8). |
| $n$ | tosses so far (P1 to P6, P8 on). Tosses left (P7, declared). |
| $W$ | Breiman's best growth rate (P5, P6 boxes). The log factor without an index (C3, C4). |
| star | the best (P1). Kelly's (P3 on). |
