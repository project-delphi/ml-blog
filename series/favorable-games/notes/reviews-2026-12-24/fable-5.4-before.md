# Reader report: Part 5.4, "A List Without End" (before)

Read as a second-year CS student with average maths. Files read: the brief, `page.md`,
`cover.png`, `lab-1.png`. Nothing else.

**First stumble:** the italic subtitle and the first paragraph. "The splitter", "the
learner", "the gap" and "list" are all used before the recap box, which comes three blocks
later, and the first paragraph adds "falls another 17 tosses behind whenever the game
doubles" and "why does it stop".

**Where the reader most likely stops:** the first paragraph of the closed box, "Every
splitter's gap has the same shape, and the learner's has it too…". The main text sends the
reader there with a link at the exact moment they want the reason ("That is not only a
picture. The closed box works it out."), and the box opens with five steps of algebra in one
paragraph and four undefined letters.

---

## Step 1. The audit

Severity: 1 a bump, 2 slows down and rereads, 3 stops understanding.

### Top of the page

1. **"*The splitter's gap to Kelly stops at 2, and the learner's goes on. A program shows
   why…*"** — WORD — 2.
   Splitter, learner, gap and list are used here and in the next two paragraphs; the box
   that says what they are comes after. I kept none of them from last week. Also "A program
   shows why" promises a reason, and the program later shows only that two numbers agree.

2. **"Kelly never gets to be twice as rich as the splitter of Part 5.2…"** — CROWDED — 2.
   Three facts from two other pages and a question, in four sentences. "Whenever the game
   doubles": the number of tosses doubles, or the money? "So why does it stop": "it" has no
   noun. And "the splitter" here is one particular splitter, with two candidates; the page
   does not say so, so I take "2" for a fact about all splitters and am thrown by "101" later.

3. **"**The shortfall** of a stake is what one toss with that stake adds to the log of the
   gap on average."** — LOST — 2.
   Which log (I know base 2), and why a log at all? This is the hardest line in the box and
   the lab's whole lower panel stands on it.

4. **"**The splitter** has a list of coins, the *candidates*, and gives each candidate's
   Kelly gambler…"** — WORD — 1.
   "Each candidate's Kelly gambler" is three ideas packed in four words (a gambler who bets
   as Kelly would if that candidate were the true coin). The reason for "the gap never
   passes the length of the list" is not given here or anywhere in the main text (see 14).

5. **"**Two names from the program of Part 5.2.**"** — WORD — 2.
   "Strategy" is never said to be a function from the tosses so far to a stake. "Returns
   the strategy that they play together" does not say how the stakes of several gamblers
   become one stake. I need exactly that for the code section and for the exercises.

### The splitter's gap stops at 2, and the learner's goes on

6. **"In the lab, the splitter and the learner play against Kelly for 100,000 tosses."** —
   STEP — 2.
   Which splitter? Its list (this coin, and the same coin with heads and tails swapped) is
   told only in the small print under the chart and, in passing, in step 3. It belongs in
   this sentence.

7. **"The lower panel shows what the shortfalls have added up to so far, on average."** —
   WHY — 2.
   I am not told what the sum of the shortfalls *is* (the log of the gap, on average), or
   why I should look at it. Nothing later on the page uses this panel; it only comes back in
   the teaser for Part 5.5.

8. **Lab picture: the two dashed lines** — WORD — 1.
   The caption says "the most that the gap can be after that many tosses". The text never
   mentions them, and for the learner that is a new idea.

9. **Lab picture and cover: thin lines below 1** — STEP — 1.
   Single games go down to 0.2, so the learner is sometimes five times richer than Kelly.
   I remember "nobody grows faster than Kelly". No sentence says that a single game may sit
   below 1.

10. **"2. Look at the sums. … Why 0.69? Because the splitter's gap comes closer and closer
    to 2, and $\log 2 = 0.69$."** — SYMBOL — 2.
    For me log 2 is 1. The page nowhere says the log is the natural one. And once I accept
    "lower panel = log of the upper thick line", I test it on the learner and it fails: the
    readouts say 21 and 2.75, but the natural log of 21 is 3.04. (See Step 4.) Also "it goes
    up by about the same amount with every factor of ten" is described and then dropped: so
    what?

11. **"3. Change the coin. … Now the splitter's two candidates, 52% and 48%…"** — STEP — 2.
    First time the main text says that the splitter has two candidates, and it turns out
    they move with the slider. So this splitter always has the true coin on its list. That
    is the point of the whole section and it arrives as a subordinate clause in the last
    step. "It takes thousands of tosses to find the right one": who finds what, and how?

### The learner bets like a splitter with 101 candidates

12. **"Is the learner so different from a splitter? … (It runs again here, out of
    sight.)"** — WHY — 2.
    `split` and `kelly_for` are hidden. I see three numbers come out of a black box, and two
    of them agree. I cannot see why they agree, so the program shows *that*, not *why*.

13. **"The first line is the splitter that we know. Heads are four ahead, as after toss 8
    in the splitter's table in Part 5.2…"** — LOST — 1.
    I do not have that table in my head, and "heads are four ahead" as the only thing that
    matters is a fact from Part 5.2 that the recap does not give. The output says 0.134 and
    the sentence says 13.4%, then 0.333 again.

14. **"And they go on like that for a long time."** — STEP — 1.
    Jumps from stakes after one chosen run of ten tosses to typical gaps after 1,000 and
    20,000 tosses. One sentence is doing two jumps: one run to all runs, and stakes to gaps.

### With the true coin on the list, the gap has a limit

15. **"But then their ways part. The splitter finds the right coin on the list, and the gap
    never gets above 101…"** — STEP — 2.
    "Finds" is a figure of speech. The real reason is one line and is missing: one of my
    101 gamblers *is* Kelly, playing with 1/101 of my dollar, so I always hold at least
    1/101 of Kelly's money. Without it "the length of the list" is a rule to memorise.

16. **"With 1,001 candidates the limit is 1,001, and so on. The longer the list…"** —
    CROWDED — 2 (and it is the main claim of the page).
    Four new ideas in six sentences: the limit grows with the list; a longer list copies the
    learner for longer; the true coin's gambler starts with a smaller share (why that
    matters is not said, because 15 is missing); and the learner is the list with *every*
    number on it. The last is a leap. If every number between 0 and 1 gets a share, each
    share is nothing: so who is betting, and with what? "That is not only a picture": I did
    not know I was being shown a picture.

17. **"**If the true coin is on your list, the gap has a limit. The learner splits the
    money evenly between all the coins there are…**"** — WORD — 1.
    "Limit" is used on this page both for a ceiling (never above 101) and for what the gap
    creeps up to (closes in on 101). The phrasing changes every time: stops at, never
    passes, never gets above, stays below, has a limit.

### What if the true coin is not on the list?

18. **"Take a short list of five candidates…"** — CROWDED, STEP — 2.
    (a) Why is the fair-coin gambler the one who falls behind most slowly? The 75% gambler
    at least bets on heads. That betting far too much is worse than not betting is not said.
    (b) "With a fifth of your dollar left": I have to work out that four gamblers have lost
    everything and one never bet. (c) Four numbers in three sentences: $556 million, 20
    cents, 2.8 billion, 1,080. (d) "1,080 tosses behind" after 1,000 tosses reads like a
    mistake until I work out that never playing would be exactly 1,000 behind.

19. **"Now take the long list of 101 candidates… In its first row is a short list that does
    hold the 60% coin."** — WHY — 1.
    The last sentence is stuck on the end and does not say why that row is there.

20. **The table "Four lists and the learner"** — STEP — 1.
    Two coins are mixed in one table, and the learner's row is for the 60% coin only, so
    row 3 has no fair partner. Reading rows 2 and 3 at 10,000 tosses, the list that *misses*
    the coin has the smaller gap (65.1 against 66.0). "6.0" and "101" equal the limits that
    the text says are never reached; only the lab step says "it is rounded".

21. **"A short list does best if the true coin is on it, or very close to something on
    it."** — STEP — 2.
    No row of the table shows a short list with the coin "very close". "You notice it only
    after tens of thousands of tosses": notice how, when I never see Kelly's money? And
    "(If the coin nearly always lands on the same side, you notice it much sooner.)" has no
    support anywhere on the page; I cannot see why it would be so.

22. **"**So leave no large hole in your list. A long list is cheap, and a hole can cost you
    everything.**"** — STEP — 2.
    How large is "large"? The page shows a hole of 1 point (harmless for 10,000 tosses) and
    a hole of 25 points (ruin), and nothing between. "A long list is cheap" sits oddly
    beside "the limit is the length of the list": 101 against 6.

### The closed box (the reader clicks it, because the text links to it)

23. **"Every splitter's gap has the same shape, and the learner's has it too. Take a
    candidate…"** — LOST, CROWDED — 3.
    One paragraph: why a head multiplies by $2 \times 0.37$ (the step from stake
    $2c - 1$ to factor $1 + \text{stake}$ is skipped); $N_n$; the share; Kelly's
    $(2p)^{N_n}(2q)^{n-N_n}$; "the average of these multipliers"; "every factor 2 cancels".
    $p$ and $q$ are not defined on this page. I stop here.

24. **"with $N_n$ the number of heads as in Part 1.1"** — SYMBOL — 2.
    The recap box calls the number of heads $h$, and the last row of the box's own table
    uses $h$ again. Two letters for one thing on one page.

25. **"**Who decides what.** … Chance decides each toss $H_k$…"** — WHY, SYMBOL — 2.
    $H_k$ appears once and is never used. I cannot tell what this paragraph is for.

26. **The displayed fraction, "$\frac{S_n^*}{S_n} = \dots$"** — SYMBOL — 2.
    $S_n^*$ and $S_n$ are not defined on this page.

27. **"For the learner, the bottom is the average over *every* number between 0 and 1,
    which is an integral, and it comes to $N_n!\,(n - N_n)!/(n + 1)!$."** — STEP — 3.
    This is the sentence the main text promised would "work it out". It states an integral
    and its answer. $\operatorname{binom}$ is used here and defined only in a table caption
    further down. And it shows that the *gap* matches Part 5.3, not that the *stake* is
    Laplace's rule, which is what the page claimed.

28. **"When the true coin is on the list. Then one term of the bottom is the top itself…"**
    — STEP, WORD — 2.
    The good idea (gap = length × the true coin's share) is here, in the closed box, in its
    hardest form. "Fall behind by a factor of $e$": $e$ is not introduced on this page.
    "Kelly pulls away from a steady stake at the rate of its shortfall" needs a reread.

29. **"The race between the 101 candidates and the learner."** — CROWDED — 2.
    Rectangles under a curve, 100/101, 1% larger, a chance that is 0 then goes to 1, and
    three more chances, in one bullet.

30. **The box's table** — SYMBOL — 1.
    Column heads "After $n$ tosses | With $N_n$ heads" label the row names and the formulas;
    they read as if they were conditions.

31. **"1. Slide $n$ from 1,000 to 100,000. The typical gap with the list reads 21.1, 66.0,
    91.0, then $101 - 0.066$ at 50,000…"** — LOST — 1.
    Five readings and only two are tied to a toss count. (I have no picture of this lab.)

### The end of the page

32. **"1. The learner stakes what a splitter with 101 candidates stakes, to three decimals
    after ten tosses…"** — STEP — 1.
    Shown for one run of ten tosses. The page's own Answer 1 gives 34.0% against 33.3%
    after one toss.

33. **"Try it yourself", question 4** — STEP — 2.
    "Kelly's growth rate there is 0.0823" and the answer's "$0.7 \log 1.5 + 0.3 \log 0.5$"
    need the growth-rate formula, the natural log and $e^{6.4}$. None of the three is on
    this page.

34. **"Next comes Part 5.5. The splitter's costs add up to a limit…"** — WORD — 1.
    "Costs" is a new word for the shortfalls.

---

## Step 2. Problems

**1. Eleven candidates, 0% to 100% in steps of 10; coin 70%.**
70% is on the list. The recap box says "If the true coin is on the list, the gap never
passes the length of the list", so the gap is never above 11. In the long run it creeps up
to 11 and stays just under it. I get the second half from lab step 2 ("comes closer and
closer to 2") and the table rows that read 6.0 and 101; the main text never says in words
that the gap *closes in on* the length. That sentence is only in the closed box.

**2. The same list on a 65% coin.**
65% is not on the list, so by summary sentence 3 and the section "What if the true coin is
not on the list?" the gap has no limit. What decides how fast: how slowly the best candidate
falls behind Kelly, that is, how near its stake is to Kelly's ("A stake that is nearly right
costs next to nothing"). Kelly stakes 30%; the neighbours 60% and 70% stake 20% and 40%, so
each is 10 points off. The page's two cases are 1 point off (harmless for 10,000 tosses) and
20 or 30 points off (ruin by toss 1,000). Ten points is in between, and **the page does not
equip me to say which side it falls on**. It gives no way to turn "10 points off" into a
shortfall: no formula for the growth of a stake, and no rule for how the cost grows with the
miss. (Outside the reader's reach: the cost grows with the square of the miss, so 10 points
costs about 100 times what 1 point costs and about a quarter of what the five-candidate list
pays. That makes the gap roughly a thousand or two after 1,000 tosses, against the learner's
21. So this list is much more like the short one. That is my own rough sum; the author
should compute it.)

**3. "The learner has no holes, so the learner always has the smallest gap."**
No. From the table: the six candidates that hold the 60% coin have a gap of 6.0 at every
length of game, against the learner's 20.9, 64.8 and 205. The 101 candidates that hold the
coin are a hair worse than the learner early (21.1 against 20.9, 66.0 against 64.8) and
better late (101 against 205). The learner wins only against a list with a hole: 205 against
2,095 for the 101 candidates on the 60.5% coin, and 205 against $10^{875}$ for the five
candidates. So the learner is never a disaster, and never the best once a list that holds
the coin has had time. Passage: the table and "You pay with a gap that passes every limit,
but it grows slowly."

**4. After H, H, T.**
*Learner:* the recap box gives the guess $(h + 1)/(n + 2) = (2 + 1)/(3 + 2) = 0.6$ and the
stake $2 \times 0.6 - 1 = 0.2$. The learner stakes 20% on heads.

*Splitter with 60% and 40%:* the 60% gambler stakes 20% on heads, so (from what I remember)
heads multiplies by 1.2 and tails by 0.8: $0.5 \times 1.2 \times 1.2 \times 0.8 = 0.576$.
The 40% gambler's stake is $2 \times 0.4 - 1 = -0.2$. I have to guess that a negative stake
means 20% on tails; the page says so only for the 0% coin, inside Answer 1. Then
$0.5 \times 0.8 \times 0.8 \times 1.2 = 0.384$. Together $0.96.

For the stake on toss 4, **the page does not tell me how two gamblers' bets become one
stake.** The only worked case is Answer 1, where a single gambler bets. Copying it: the
first puts $0.2 \times 0.576 = 0.1152$ on heads, the second $0.2 \times 0.384 = 0.0768$ on
tails; I assume opposite bets cancel, leaving 0.0384 on heads out of 0.96, which is 4% on
heads. I cannot check this against the page.

---

## Step 3. Explain it back (without looking)

A splitter writes down a list of coins it thinks possible, gives each one's Kelly gambler an
equal share of the money, and lets them all play. If the real coin is on the list, Kelly is
never ahead by more than the number of coins on the list: 2 for a list of two, 101 for a
list of 101. The learner has no list and guesses the coin from the tosses so far; it bets
almost exactly like a splitter with a coin at every percent, and for about 20,000 tosses the
two fall behind Kelly equally. After that the splitter's gap stops at 101 and the learner's
keeps growing, slowly, like the square root of the number of tosses. The page says the
learner is a splitter with every possible coin on the list, so the real coin gets no share
of its own; I can repeat that but not explain it. If the real coin is not on your list, the
gap grows for ever: slowly if a neighbour is close, ruinously if the list has a big hole, so
use a long list or bet like the learner.

(What I could not say back: what the sum of the shortfalls is, and why the fair-coin gambler
beats the 75% gambler on the five-candidate list.)

---

## Step 4. Errors, conflicts, things that mislead

1. **Subtitle against the program.** "A program shows why." The program shows one agreement
   (0.333 and 0.333 after one run of ten tosses). The why is in prose, two sections later,
   and the proof is in the closed box.

2. **Summary sentence 1 generalises from one run.** "The learner stakes what a splitter with
   101 candidates stakes, to three decimals after ten tosses." That is true of HHTHHHTHTH.
   The page's own Answer 1 has 34.0% against 33.3% after one head, and the closed box says
   the list plays all-heads and all-tails games differently from the learner. (Beyond the
   reader: by my hand calculation ten heads in a row give about 0.842 for the list against
   0.833 for the learner, so the three decimals depend on a mixed run. Worth confirming with
   the program.) "After these ten tosses" would be safe.

3. **The lab's own readouts contradict the explanation of 0.69.** Step 2 explains the lower
   panel by "the gap comes closer to 2, and log 2 = 0.69", which reads as "lower panel = log
   of the upper thick line". For the learner, on the same picture, the typical gap is 21 and
   the sum is 2.75; the natural log of 21 is 3.04. At 100,000 tosses it is 205 against a
   line at about 5.05; the log of 205 is 5.32. The cause is that the upper panel shows the
   middle game and the lower panel the average over all games. The caption says each of
   those separately; no sentence says they differ, and the explanation offered works for
   only one of the two lines.

4. **"log" is the natural log and the page never says so.** For this reader $\log 2 = 1$.
   The same goes for "a factor of $e$" in the box and "$\log 1.5$" in Answer 4.

5. **"The splitter" means two different gamblers.** In the heading, the opening and the lab
   it is the two-candidate splitter whose list moves with the coin. From the second section
   on, it is any splitter. "The splitter's gap stops at 2" and "the gap never gets above
   101" sit two screens apart with nothing between them but the recap bullet.

6. **"Stays below the length" against the table.** Summary sentence 2 says "the gap stays
   below the length of the list"; the table prints 6.0 and 101. The rounding is confessed
   only for the 2.0 in lab step 1.

7. **Table rows 2 and 3.** "For a long time this list does as well as one that holds the
   true coin", and the table has it doing slightly better at 10,000 tosses (65.1 against
   66.0). The rows are on different coins, so they are not a fair pair, and the learner's
   row is given for the 60% coin only.

8. **"You can read on without it" against exercise 4 and the main text.** The box is marked
   optional, but the main text's central claim points into it for its support, and exercise
   4 needs the box's method (best candidate's shortfall, times a fifth) plus a growth-rate
   formula that is not on the page at all.

9. **"A long list is cheap" against "the limit is the length of the list".** By the page's
   own rule the long list's worst case is 101 and the short one's is 6. "Cheap" is true only
   compared with a hole; the sentence does not say so.

10. **Unsupported sentence.** "(If the coin nearly always lands on the same side, you notice
    it much sooner.)" Nothing on the page shows or explains it.

11. **Answer 4, false precision.** "$5 \times e^{6.4} = 3{,}009$" after "about 0.0064". The
    arithmetic is right; four figures from a two-figure input is not. "About 3,000."

Checked and found consistent: every number in lab step 1 and 2 against `lab-1.png` (21,
2.0, 2.75, 0.69, the flat line from about toss 200, the even rise per factor of ten); the
cover's title against its section; 34 and 17 tosses; 556 million, 20 cents, 2.8 billion and
1,080; the table's five rows against $0.65\sqrt{n}$ and the five-candidate formula; all four
answers; headings against their sections apart from point 5.

---

## Step 5. Verdict

### The three places that most need work, worst first

**1. The central claim and its hand-off: "With 1,001 candidates the limit is 1,001, and so
on…" and the closed box behind its link.**
The page's one big idea, the learner as a list without end, rests on an assertion, a figure
of speech ("finds the right coin") and a pointer to a box this reader cannot read.

- Put the one-line reason in the main text, in place of "The splitter finds the right coin":
  one of your 101 gamblers is Kelly with 1/101 of your dollar, so you always hold at least
  1/101 of what Kelly holds. Then "a longer list means a smaller share and a higher ceiling"
  and "every number on the list means no share and no ceiling" follow in one sentence each.
- Split the paragraph in two: lists of 101 and 1,001; then the learner.
- Cut "(That is not only a picture. The closed box works it out.)" from the middle of the
  argument. Mention the box once, after the bold sentence.
- In the box: break the first paragraph into numbered steps; say what $p$, $q$, $S_n^*$ and
  $S_n$ are; use $h$ or $N_n$, not both; cut the "Who decides what" paragraph and $H_k$.

**2. The lab section, above all the lower panel and "log 2 = 0.69".**
- Say before the lab which splitter this is: two candidates, the coin and its mirror image,
  so the true coin is always on the list. Move that out of step 3 and the caption.
- The lower panel is used by nothing else on this page. Either cut it and step 2 here and
  let Part 5.5 introduce it, or keep it and say in one sentence what the sum is, that the
  log is the natural one, and that it is an average while the upper panel shows the middle
  game. As it stands the explanation fits one line and not the other.
- Move the recap box above the opening paragraph, so that splitter, learner and gap are
  explained before they are used.

**3. "What if the true coin is not on the list?": the five-candidate paragraph and the
advice.**
- Split the paragraph. First: who ends up with the money and why (two are ruined at once,
  one bets on tails, one bets far too much, one never bets). Then: what that costs.
- Cut two of the four numbers. "Kelly has $556 million and you have 20 cents" is enough;
  2.8 billion is in the table, and 1,080 needs its own explanation.
- Cut "(If the coin nearly always lands on the same side, you notice it much sooner.)" and
  "or very close to something on it", or back them with a row.
- "Leave no large hole" needs a scale. Swap one table row for a middle case (for example
  11 candidates on a 65% coin), so the reader sees a hole of 1, 10 and 25 points side by
  side. As it is, the page's advice cannot be applied to any list it has not shown.

Smaller, and cheap: change "A program shows why" in the subtitle; change summary sentence 1
to "after these ten tosses"; cut "as after toss 8 in the splitter's table in Part 5.2".

### Ratings for this reader

- Clarity of the ideas: **6 / 10**
- Ease of reading: **5 / 10**
- Wish to read the next part: **6 / 10**

The main text outside the box is mostly plain and the table carries the last section well.
The marks are lost at the two places where the page explains *why*: the lower panel, and the
step from 101 candidates to a list without end.
