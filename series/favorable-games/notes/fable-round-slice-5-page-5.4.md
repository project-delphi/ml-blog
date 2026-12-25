# The Fable round, slice 5: page 5.4, lighter (2026-12-25)

These are the notes for PR #365. They stand here and not at the end of `notebook.md`, because PR #364 (page 10.8)
changed the end of the notebook and its "Now" at the same time, and the two would have collided. The notebook's
section "The Fable round" points here.

- **Where.** `posts/favorable-games-endless-list/`, PR #365, branch `feat/favorable-games-lighter-5-4`, cut from
  `origin/main` (`517189ef`) and not stacked on 10.8. The page, `checks/part5_prose.py` and the page's line in
  `parts.yml` changed, so the landing page is rendered again. The address, the anchors, the program in Python and R,
  both labs, the closed box's formulas and the exercises are as they were.
- **One round, by the clock**, as on 10.8. With one brief and the same four new problems (clarity, ease, wish to go on,
  out of 10): the five readers of the morning 6/5/7; a fresh reader of the page as on `main` 6/5/6; a fresh reader of
  the first commit, `785f56f6`, **7/6/7**, and no wrong number. The brief and the reports are in
  `notes/reviews-2026-12-24/`: `_brief-fable-5.4.md` and `fable-5.4-before.md` (both came in with PR #364) and
  `fable-5.4-after.md`. Nobody read the page after the fix `ff71097e`.
- **What the reader of `main` named, and what was done.**
  1. The main claim rested on "the splitter finds the right coin on the list" and on a pointer into the closed box, at
     the moment the reader wanted the reason. The reader would have stopped at the box's first paragraph. The reason is
     one sentence, and it is in the open text now: one of the 101 gamblers is Kelly, who started with 1/101 of your
     dollar, so you always hold at least 1/101 of what Kelly holds. The pointer to the box comes after the bold
     sentence.
  2. The lab. The text now says before the lab which splitter plays (the coin and its mirror image, so the true coin
     is always on its list), and that the lower panel is the log of the gap on average over all games. Step 2 says that
     the log is the natural one. The reader had tested "0.69 is the log of 2" on the learner and found 2.75 against
     $\log 21 = 3.04$: the lower panel is an average, and the thick line above is the gap in the middle. Step 2 says
     so now. The difference is 0.024 to 0.40 at all 520 settings of the lab's two sliders, and the checker computes
     all of them.
  3. "Leave no large hole" had no scale: the table showed a hole of half a point and one of 10 points. It has a middle
     row now, 21 candidates on a coin with 62.5% heads (24.4, 0.4 million, $3.1 \times 10^{54}$), and its rows say how
     far the coin is from a candidate. The reader's own problem, 11 candidates on a 65% coin, is not on the page, so
     that it stays a test: there the typical gap is 286 after 1,000 tosses and $7.8 \times 10^{21}$ after 10,000.
  4. The paragraph on the five candidates packed four numbers and never said why the gambler for the fair coin ends
     up with the money. It says now what each of the five does, and keeps "\$556 million" and "20 cents".
- **Cut for the word budget.** The second paragraph of the opening. "34 tosses behind" and "17 tosses behind" in the
  opening (they are on 5.2 and 5.3). The table of Part 5.2 in the program's section, with its "13.4%". "So Kelly has
  2.8 billion times as much as you. That is 1,080 tosses behind, worse than if you had never played." "(If the coin
  nearly always lands on the same side, you notice it much sooner.)", which is true (the checker had computed it) and
  which nothing on the page showed. "From toss 10 on, it goes up by about the same amount with every factor of ten",
  which the page stated and never used; no other page points back at it. In the fix: ", next to four other lists" and
  ", and so on".
- **The review at high effort, on `785f56f6`: three important findings, and no wrong number.** All three are fixed in
  `ff71097e`.
  1. The bold line said "A longer list only raises the limit." That is false without a condition (see the list
     below). It says "Adding candidates only raises the limit." now, and the checker computes it on four pairs of
     lists, three coins and three lengths of game.
  2. **A cut took a rule that other places of the page use**, the same mistake as on 7.5 and 10.8, in a third form.
     The cut sentence was "the money gathers with the one who falls behind most slowly". Summary sentence 3 ("as fast
     as the best candidate falls behind Kelly") and problem 4 ("Which candidate's gambler ends up with practically all
     of the splitter's money?") rest on it, and after the cut it stood only in a closed box that says "You can read on
     without it." It is back in the open text, in the paragraph after the table. So after a cut, also ask: **which
     summary line and which problem used this sentence?**
  3. Sentences that no check would have caught, and checks that could not fail. The reviewer changed the page 47
     times and ran the checker each time. Checks that compare the checker with itself, or that compute something
     other than the sentence they carry, pass on a wrong page. Each of them now reads the page or computes its
     sentence, and 13 trial changes to the page each fail a check.
- **The second review at high effort, on the fix `ff71097e` only: no important finding, nine nits.** The three
  findings are closed. With code of their own the reviewer found "Adding candidates only raises the limit" true in
  434 nested cases and 400 random ones, over every number of heads. Of 45 trial changes to the page, 42 fail the
  checker. Of the three that pass, one is in a sentence of the fix ("@tbl-lists shows how long."), and it has a check
  since `72c095d5`.
- **`72c095d5` came after the second review, and no fresh agent read it.** It changes one line of
  `widgets/check_nlab.mjs` and three places of `part5_prose.py`, and no page. `run_all.sh` had failed on `ff71097e`
  in three lanes, all from that one line: the lab checker reads the page for "With 1,001 candidates the limit is
  1,001, and so on.", and the fix had cut ", and so on". **So after cutting words from a sentence, grep
  `widgets/check_*.mjs` for it as well**: they read the pages too, not only `checks/partN_prose.py`. And run
  `run_all.sh` before asking for a review, not while it reads.
- **Sentences that are not true, so don't write them.**
  - "A longer list only raises the limit." A longer list of the same kind can lose the coin: 7 evenly spread
    candidates on the 60% coin have a typical gap of 65,000 after 1,000 tosses, where 6 candidates have 6.0. True:
    *adding* candidates to the list that you have. Then the gap is at most (longer / shorter) times what it was, in
    every game.
  - "The thick line is the game in the middle." It is the middle gap at each toss, and a different game may be in
    the middle each time. The page says "the gap in the middle".
  - "The learner falls further behind at every doubling", said of the typical gap: it dips once, from 1.20 after one
    toss to 1.08 after two. It is true of the log of the gap on average, at every doubling from one toss on, and of
    the typical gap from two tosses on. The page's sentence names no measure, and the checker tests both readings.
  - "Five lists" for `#tbl-lists`: it has four different lists, and the list of 101 stands there on two coins.
  - "What counts is how far the coin is from the nearest candidate", at the ends of the list. A candidate of 0% or
    100% does not count as near: its gambler loses everything at the first toss that goes against it. With five
    candidates on a coin with 10% heads the typical gap after 1,000 tosses is $1.5 \times 10^{32}$, not "in the
    billions". **The page still has this sentence without that condition.** The rule stands before it ("the money
    gathers with the gambler who falls behind Kelly most slowly"), and the paragraph on 0% and 100% stands above, but
    the edge itself is not said. Both reviewers called it a nit. I left it for the word budget. The second reviewer
    adds: close to the middle between two candidates the further one can be the slower, on about 1% of coins. On
    every coin that the page uses, the slowest is the nearest.
  - "The money gathers with the gambler who falls behind most slowly" is slow where two candidates nearly tie. On
    the 60.5% coin the gamblers for 60% and 61% share the money for a long time. So the recipe of Answer 4
    (the best gambler's shortfall times the tosses, as a power of $e$, times the length of the list) gives 18,700
    for the list of 101 after 100,000 tosses, or 9,400 if the two neighbours share, and the table says 2,095: where
    two candidates nearly tie, the typical gap is not the gap of the game with the typical number of heads. The
    after-reader found this with Answer 4 and the closed box, which I did not change. I checked the 18,700 and the
    9,400 by hand; the 2,095 is the checker's exact value. The second reviewer's numbers for the same thing: on the
    60.5% coin the gamblers for 60% and 61% hold 51% and 49% of the money after 100,000 tosses; with 21 candidates
    on the 62.5% coin the gamblers for 60% and 65% hold 62% and 38% after 10,000 tosses and 99% and 1% after
    100,000. The open text says "the money gathers" and not "in the long run"; the closed box says it.
- **Words.** 5.4 has 1,779 open words (1,779 on `main`), and the series 134,683 on this branch (134,683 on `main`
  before #364, which took one word away).
- **Open on this page.** Not done, because the round was one round:
  1. The after-reader's three places. First: "The learner is what you get when *every* number between 0 and 1 is on
     the list" reads as a contradiction next to the bold rule, because the learner's list holds the true coin and
     still has no limit. Say that the limit is the length of the list, and that this list has no end; "no share of
     its own" can go. Second: the table and the paragraph after it. Three coins, and lists that the text does not
     announce before the table (the fix cut the half-sentence that tried, so the caption alone does it now); "hole"
     is never defined; 2,095 is never read out. Third: the lower panel. The sentence on the average and the middle
     costs a reread, and the open page never uses the panel again.
  2. The first stumble was the recap box's bullet on the shortfall. The likeliest place to stop is the first
     paragraph of the closed box "The long run", for a reader who opens it. With the box shut the reader reached the
     end.
  3. Answer 4's recipe against the table's 2,095 (above).
  4. `$10^{875}$` in the table stands for $1.5 \times 10^{875}$, and its neighbours print the number in front.
  5. The scores are for `785f56f6`. Nobody read the page after the fix.
- **Decided for Ravi, and easy to change.** The middle row is a coin of 62.5% on a list of 21, because it lies 2.5
  points from two candidates and sits between "half a point" and "10 points". The caption counts lists ("Four lists
  and the learner"), not rows. The table is announced by its caption alone.
