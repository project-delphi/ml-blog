# Reader report: Part 10.8, "Press Play: Savings, Stocks and an Option"

Read as a second-year CS student with average maths. Files read: the brief, `page.md`,
`cover.png`, `lab-1.png`. Nothing else.

**First stumble:** rule 1, third sentence: "Compare this with the move that you expect
yourself, with the edge taken out: how far the fund ends from $100 in a year, up or down, if
on average it ends where it began."

**Most likely place to stop reading:** the heading "Six random variables of Part 10, side by
side" with its sentence "Three more closed boxes are for looking things up". It is the second
heading in a row that announces reference material, so the reader closes the tab there and
never reaches "Up to now you were the buyer", which holds the conclusion and the hand-over
to Part 11. (Understanding thins earlier, at the lab's opening screen, but the three steps
keep the reader clicking.)

## Step 1. The audit

Severity: 1 a small bump, 2 the reader rereads, 3 the reader stops understanding.

### Top of the page and the five rules

| # | First words | Label | What is missing | How bad |
|---|---|---|---|:-:|
| 1 | cover.png, "Part 10 in one table, and in a hundred games" | WHY | The page says "five rules", not "one table"; the picture shows the small world at 0.053 a year, a number the body never mentions outside the lab tile and a closed box. | 1 |
| 2 | "**Turn the price into a move.** An option that costs $8…" | WORD | "pays for a move of $16" is a new phrase; I remember "the price is half of the move that the Market expects". The closer uses a third one, "what the price expects". | 1 |
| 3 | same rule, "Compare this with the move that you expect yourself, with the edge taken out…" | CROWDED, WORD | "Edge" is defined only under the list (4.7%). The colon sentence stacks three conditions. I am asked for "the move that you expect yourself" and given no way to get one except the $11 of 1993 onwards. "Much larger" has no threshold: is $12 against $11 much? | 2 |
| 4 | "**Never stake more than your chance of winning.**" | STEP | "69% and 64%": which bag is which is left to the order of the words. | 1 |
| 5 | "**Count the stocks inside.**" | WHY | The rule tells me to count and never says what to do with the count: when is 120% to 140% too much? | 1 |
| 6 | "**Don't take your stake from a good run of years.** … With half the edge of the past" | WORD | "Half the edge of the past" comes two paragraphs before the edge is given as a number. | 2 |
| 7 | "**If you can't say how deep the crashes will be, buy none, or very few.**" | STEP | "The costlier mistake": costlier than which other mistake? "None": and put the money where, savings or stocks? "Very few": the page never says that this is the 5% row. Rule 1 spoke of "a move", this rule of "how deep the crashes will be"; nobody tells me that these are the same question. | 2 |

### The table of six splits and the paragraphs under it

| # | First words | Label | What is missing | How bad |
|---|---|---|---|:-:|
| 8 | "@tbl-six-splits tries six splits in both bags. Your edge is 4.7%…" | CROWDED | The definition of the edge arrives here, after rules 1 and 4 have used it. It belongs above the list. | 1 |
| 9 | the table, header "Growth per year…" and the cell "$50, or $35" | STEP | That growth is "measured against the savings account" and what the second number means are both only in the caption, under the table. Why the option-and-savings rows have one number is not said. | 1 |
| 10 | "So compare the two mistakes of rule 5." | STEP, CROWDED | Rule 5 names one mistake. The two subtractions (0.034 − (−0.004) = 0.038 and 0.035 − 0.020 = 0.015) are not shown. The "too few" split is stocks alone, so the comparison changes stocks and options at once. Then a third idea (the 5% row) is added in the same paragraph, without saying "this is the 'very few' of rule 5". | 2 |
| 11 | "The last row is rule 4. With 48% your money shrinks…" | STEP | "6 cents … after 34 years": no working. With what I remember (0.03 means ×1.03) I get 0.916³⁴ ≈ 5 cents, not 6. Why 34 years is not said. | 2 |
| 12 | "And what is an option good for?" | CROWDED | Eight sentences: hidden loan, insurance, an edge that I don't trust, the $80 floor, the best split in wilder years, the limit of the insurance, $47 against $50. The last two sentences turn against the first six without a signal. | 2 |
| 13 | "**Never more than your chance of winning, nothing if…**" | WHY | Five rules become three clauses; rules 3 and 4 are gone. I can't tell which list is the one to keep. | 1 |

### The lab

| # | First words | Label | What is missing | How bad |
|---|---|---|---|:-:|
| 14 | "The lab plays the small world of Part 10.5." | STEP | The option costs $10 here and $8 above; no word on the change. | 1 |
| 15 | "You start with $20 in savings, $70 in stocks…" | STEP | Where 87.50 and 52.50 come from (70 × 1.25, 70 × 0.75) is not shown. | 1 |
| 16 | "One warning before you play. This world is kinder…" | STEP | "No year is worse than a quarter down", one sentence after my factor was 0.725, which is 27.5% down. "Stocks gain 7.5%" is not worked out. "Larger shares … than the five rules do": the rules give no share but the ceiling. | 2 |
| 17 | "The lab follows 100 gamblers, and you are gambler number 1. In the table under the picture, every row is a random variable." | WORD | "What the formulas give" turns out to be mean, variance and SD. I need a reminder for both, and the only one is in a closed box further down. | 2 |
| 18 | lab-1.png, the table and the caption "Play moves what you choose under…" | SYMBOL, LOST | $L_n$, $S_n$ and "your multiple" appear here for the first time. The caption is about 200 words in one block. The line "the picture draws the same random variable after n years against the slider" took me three readings. Dollars are per $1 here ("$1.25", "$2.50") and per $100 in the text above. | 2 |
| 19 | "Try three things. Each step starts with what to do, in bold. Do it, guess what you will see, and only then read on." | LOST | In steps 2 and 3 the bold words are a title; the real instructions come after them, unbolded. The answer follows in the same paragraph, so I can't guess before I read it. | 1 |
| 20 | "**Let Play move the share in options.** Drag *Years so far* to 50…" | WORD, CROWDED | "Total growth" is defined only inside the lab. What "below 0" means for my money is not said. Three actions, two results, a parenthesis about a loan and a conclusion in one step. | 2 |
| 21 | "**Now take the stocks away.**" | SYMBOL, STEP | $f^*(p, o)$ is written as a function without a word. "Because the option and the stocks win in the same years" is asserted in the last clause and carries the whole lesson of the step. | 1 |

### The lookup sections and the ending

| # | First words | Label | What is missing | How bad |
|---|---|---|---|:-:|
| 22 | box "One line for each page", line 2: "they leave the best stake anywhere from 9% to 81%" | STEP | 81% is above the 72% ceiling of rule 2; "either of the two" does not tell me that the ceiling itself is unsure. | 1 |
| 23 | same box, line 3: "its price doesn't ask for your chance" | LOST | I can't say what this means. | 1 |
| 24 | "## Six random variables of Part 10, side by side" / "Three more closed boxes are for looking things up" | WHY | The heading names one of three boxes, and the lab just showed a different six. Two reference headings in a row stand between me and the ending. | 2 |
| 25 | box "The letters of this part": "$H_k$, $N_n$" and, lower, "$H_i$" | SYMBOL | $H$ is "1 if year $k$ is of the kind…" and "1 if outcome $i$ happens". $o$ is "what a winning dollar becomes" and "the whole menu". $O$ and $D_{\text{option}}$ are both "what $1 in the option becomes", from the bag of 18 Januaries. $L_n$, $S_n$ and $Z_n$, which this page uses, are not in the table; $a$, $p_{\text{wild}}$, $V^{\text{believer}}$, which it doesn't use, are. | 2 |
| 26 | box "The random variables of this part", "As in Part 1, a distribution lists…" through "The first column also writes…" | CROWDED, LOST | Five paragraphs of notation before the table. $i$ numbers a slip in row 1 and an outcome in rows 3 to 6. "$o_{ij}$" and "row $i$ of the table of the split on Part 10.5" need a page that I don't have in front of me. | 3 |
| 27 | tbl-rv, row "$D_{\text{option}}$ in the small world … so ${o = o_{33}}$" | SYMBOL | In this row $o$ is one number; two rows down, in $\mu(\vec\lambda; \vec p, o)$, it is the menu. | 2 |
| 28 | box "Six things", "**Stocks and options are not independent, so only their means add.**" | STEP | "The rule of Part 1" is used without being restated; where 0.044 and 1.55 come from is not said. | 2 |
| 29 | same box, "…and at 100% a single slip with $0 makes the hole." | WORD | "Makes the hole" is not an expression that I know. | 1 |
| 30 | same box, "Together they hold 34 years of days, and they tell you no more than 33 separate years would." | STEP | Why 33 and not 34. | 1 |
| 31 | same box, "**As the years go on, your money is a function of counts.**" | LOST, CROWDED | $Z_n$, $z_n(N_n; f, o)$, the binomial, "multinomial", $N_{n,1}$, "its luck only like $\sqrt{n}$", 4,200 years and 50 years, in one bullet. I gave up at "multinomial". | 3 |
| 32 | "Never. Mind. The. Prize. Ask. What. The. Price. Expects." | WORD | A third phrase for rule 1 ("pays for", "the Market expects", "the price expects"). The nine full stops read as a typing accident at first. | 1 |

## Step 2. Problems

**Problem 1.** Rule 1: a price pays for a move of twice the price, so $5 pays for a move of
$10. I expect $11. $10 is not "a much larger move than you expect" (it is smaller), so the
page does **not** tell me to leave the option alone. Rule 2: the most that I may ever stake
is my chance of winning, 70%, "a ceiling, and not a target".
*Gap:* the page has no rule for a price that pays for a smaller move than I expect, and no
threshold for "much".

**Problem 2.** From rule 3: 30% in options is a bet as large as 30 × 6 = 180% to
30 × 7 = 210% in stocks, so it is not small. The friend is right about one thing: the worst
year leaves $70 (the table's pattern: $90, $80, $52). But the table's rows on each side of
30% say: with 20% the money grows at −0.004 a year if the years stay as they were, with 48%
at −0.084, so 30% shrinks in such years; if the years get wilder it lies between +0.035 and
−0.021. And in the lab's kinder world the option alone is best at 25%, so 30% is past the
top even there. "The costlier mistake" of rule 5 is too many options.
*Gap:* there is no 30% row, so I can only place the friend between two rows.

**Problem 3.** I take 95% in stocks and 5% in options: "you grow at 0.024 a year or more in
both bags, and no other split in the table does that."
- Years as they were: best is stocks alone, +0.034. Cost: 0.034 − 0.029 = **0.005** a year.
- Wilder years: best is 20% in options, +0.035. Cost: 0.035 − 0.024 = **0.011** a year.
- Worst year: **$47** of $100, or **$33** if the years are wilder.

*Gaps:* the page never says "take this one"; rule 5 says "none, or very few" and I have to
match "very few" to this row. The page works out the costs of two other splits (0.038 and
0.015) and not of this one. And this split has the worst year of the whole table, which the
page mentions only for $47, not for $33.

**Problem 4.** Step 1 of the lab shows the method: multiply the factors.
1.325² × 0.725² × 0.90 = 1.7556 × 0.5256 × 0.90 = **0.83** dollars.
Second half, with the formula of step 3, $f^* = (po - 1)/(o - 1)$, $p = 0.4$, $o = 3$:
(1.2 − 1)/(3 − 1) = 0.2/2 = **10%**. The ceiling is 40%, so the best stake is 30 points
below it, a quarter of the ceiling.
*Gap:* that $o$ includes my own dollar is said only in the closed box of letters; step 3 says
"a winning dollar becomes $o = 2.5$ dollars", which was just enough.

## Step 3. Explain it back

An option's price tells you how large a move it is priced for (twice the price); if that is
much more than the move you expect, don't buy. You should never put a larger share of your
money in it than your chance that it pays at all, and that is a limit, not a goal. A small
share in options is a large bet in stocks, six or seven times its size. The share that the
past recommends (48%) shrinks your money once you believe only half of the past's edge. A
table of six splits shows that stocks alone are best if the years stay as they were and 20%
in options if they get wilder, and that guessing "wilder" wrongly costs more than guessing
"as they were" wrongly, so when in doubt buy none or about 5%. Then a lab lets me play a
small world with three kinds of year, where the best share in options is 14% next to stocks
and 25% without them, both well under the 55% ceiling.

## Step 4. Errors, conflicts, things that mislead

1. **The table supports rule 5 only on one reading of "none".** "Between our two bags, too
   many options was the costlier mistake" is shown by 20% in options and savings (0.038
   behind) against 100% in stocks (0.015 behind). Compare the rows that differ only in
   options, and the table says the opposite. All in savings: 0 and 0. 20% in options, the
   rest in savings: −0.004 and +0.035. So next to savings, buying none costs 0.035 a year
   if the years get wilder, and buying 20% costs 0.004 a year if they don't. A reader who
   takes "buy none" to mean "keep it in savings" finds the table against the rule. The page
   has to say that "none" here means "stocks instead".
2. **"If an option earns a place in your split, it is by its insurance"** against the split
   that the page singles out for the undecided, 95% and 5%. There, by the page's own words,
   the insurance does not help: "$47 in the worst year, where stocks alone leave $50". So in
   the recommended split the option has earned its place by something else, and the page
   doesn't say by what.
3. **"No year is worse than a quarter down"** stands one paragraph under "your factor is
   0.725". It is true of stocks, not of the reader's money in the lab's opening split.
4. **"The bag is the whole distribution here, and not a sample from a larger one"** (box of
   random variables) against "the $1.75 is itself only known give or take $0.32" (box of six
   things), which treats the same 18 slips as a sample.
5. **Rule 2 against line 2 of the seven lines:** "never stake more than your chance of
   winning … 72%" and "they leave the best stake anywhere from 9% to 81%". Not a real
   conflict if the chance itself is unsure, but it reads as one.
6. **Letters.** $O$ and $D_{\text{option}}$ are the same random variable under two letters.
   $H$ has two meanings and $o$ has two meanings inside one table. The lab calls the fortune
   from $1 $S_n$; the box of six things calls it "your multiple $Z_n$".
7. **Heading against section.** "Six random variables of Part 10, side by side" heads three
   boxes, of which one is that table; its six (two from the bag, four from the small world)
   are not the six in the lab (which has $L_n$ and $S_n$ and no bag). "Part 10 in seven
   lines": lines 2, 5 and 7 are two sentences each.
8. **Lab text against lab.** "Each step starts with what to do, in bold": in steps 2 and 3
   the bold is a title and the instructions follow. The callout is titled "Press play: …",
   the lab itself "Play it: …". Nothing in lab-1.png contradicts the three steps; I could
   not check the states after the first.
9. **"6 cents … after 34 years"** is right only with $e^{-0.084 \times 34}$; the rule of
   thumb that the series gave me (0.03 means ×1.03) gives 5 cents.
10. **Cover.** The title promises "one table"; the picture is the lab's world, which the
    table of six splits (the two bags) does not cover. "10 of the hundred end below $1" is
    not taken up anywhere in the text.

Arithmetic that I checked and found right: 0.038, 0.015, "0.024 or more in both bags", $47
and $33, 0.63 dollars, $f^* = 0.25$, the mean 1.09, the lab's +0.0533.

## Step 5. Verdict

**The three places that most need work, worst first**

1. **Rule 5 and "So compare the two mistakes of rule 5."** Say in rule 5 what "none" means
   ("buy none and hold stocks instead"), name both mistakes in the rule, and say that "very
   few" is the 5% row. Split the paragraph in two: one for the two mistakes, with the two
   subtractions written out, one for the 5% row with its own costs (0.005 and 0.011) and its
   worst year. Then cut or reword "if an option earns a place in your split, it is by its
   insurance", which the 5% row contradicts.
2. **Rule 1.** Move "Your edge is 4.7%: …" from under the list to above it. Cut "with the
   edge taken out: how far the fund ends from $100 in a year, up or down, if on average it
   ends where it began" down to one plain sentence, or move it to a footnote and keep "the
   years since 1993 moved the fund by about $11". Use one phrase throughout for what a price
   does ("the Market expects"), not "pays for" here and "the price expects" in the closer.
3. **Everything after the lab.** Move "Up to now you were the buyer" directly under the lab,
   and put the four closed boxes last under one heading ("For looking things up"). In the
   letters box, cut the rows that this page doesn't use, add $L_n$, $S_n$ and $Z_n$ (or drop
   one of the last two), and give $H$, $o$ and $O$/$D_{\text{option}}$ one meaning each.
   Split the last bullet of "Six things" in three or cut it to its last two sentences. In
   the lab, break the caption into a short list, and in steps 2 and 3 put the real
   instruction in the bold.

**Ratings for this reader**

- Clarity of the ideas: **6**
- Ease of reading: **5**
- Wish to read the next part: **6**
