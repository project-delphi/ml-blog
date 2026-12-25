# Favorable Games: working notebook

**Read this first in a new session.** It holds the state of the work, the next action, the
commands, and the facts that no other file has. Keep it short: replace lines, don't pile them
up. Decisions and their reasons go in `progress.md`. The plan of record is `next-steps.md`.

## Now

**The Fable round ran on the evening of 2026-12-24** (Ravi, 14:17: "improve the hell out of the series … ship to live
site in the next 8 hours at most"). It made three things: the distribution lab on the variables page (PR #354 and #359,
merged), the page Count the Heads (PR #360, merged as `8710867b` at 20:18), and a lighter page 7.5 (PR #362, merged
as `ea1b6e0e`, live since 21:02). After midnight it went on with the two pages that were left (the supervisor at 0:11
on 25 December: "Ravi answered just now: go on with pages 10.8 and 5.4"). Page 10.8 is lighter in PR #364, handed over
for landing at about 1:10: look at its state before you believe this line. Page 5.4 was to follow on a branch of its
own, `feat/favorable-games-lighter-5-4`: look whether it exists. What each one shipped, what was measured and what is
left (the next group of pages, the pictures and the entrance) is under "The Fable round" at the end of this file.

**The lighter pass is live** (Ravi on 2026-12-24: "Looks good"). It was PR #352, from the branch
`feat/favorable-games-lighter`, head `26c1ea37`, reviewed in five rounds, and it was merged to `main` as `6f462ce9` at
14:38 on 2026-12-24. Its `render` job never got a Mac runner at GitHub, so it went in on Ravi's word for that one
merge. Read "The lighter pass" at the end of this file before you edit a page: it has the page shape, the fixed words,
and the claims that are not true. The series was published on 2026-12-22; the list that follows is how it got there.

The clarity pass (decision 18): rewrite Parts 1–6 and the landing page for a second-year
computer science student at a middle-ranked university. Ravi: "The concepts should be
painstakingly clear"; on Part 1's new style: "looks decent, keep going in this style."

- [x] Part 1 `favorable-games-wealthy-friend`, commit `5eb12892`
- [x] Part 2 `favorable-games-fractions`, commit `c43bbfdc`
- [x] Part 3 `favorable-games-fatou`, two review rounds, ratings 8/7/7
- [x] Part 4 `favorable-games-martingales`, commit `4923eed9`, two review rounds, 7/6/7 before the
      last fixes
- [x] Part 5 `favorable-games-magnitude`, three review rounds, 7/7 before the last fixes ("Why good luck
      can't save you" is new, with the *helper* who stakes the middle)
- [x] Part 6 `favorable-games-race`, one review round, 7/7/8 before the fixes
- [x] Part 7 `favorable-games-sawtooth`, one review round, 7/7/8 before the fixes; its last third
      was written again afterwards
- [x] Landing page and `parts.yml` in plain words
- [x] One fresh reviewer has read Parts 1–7 in order (`review/series-r1.report.md`): every number
      right; clarity 9 9 8 7 6 7 8, ease 8 8 7 6 4 6 7
- [x] The series round (decision 18): all points of that report worked into Parts 1–7, and all seven
      parts and the landing page rendered again. **The posts are the source of truth now**: edit
      `posts/<slug>/index.qmd`, not a draft in a scratchpad
- [x] Part 8 `favorable-games-boosted-trees`: two review rounds (7/6/7, then 8/7), all points worked in
- [ ] **Checkpoint B:** Ravi reads Parts 1–7, the landing page and the edition
- [x] **The split into pages** (2026-12-20): Part 1 was the pilot, in five pages. Ravi approved the format
      ("So much better, keep going like this"), so every part is cut the same way, one commit each. See
      "The split into pages" at the end of this file. All ten parts are cut (last: Part 10, `459fc196`),
      and one reader has reviewed each part's pages, with every finding worked in (Parts 9 and 10 in the
      two commits after it). **Next: the second pass below**
- [x] **Second pass: all ten parts done (Part 10 on 2026-12-21); the variables page rebuilt with
      `rv_tables.py write` and rendered in the notation pass** (see "The second pass: as n grows" at the end of this file; Ravi, 2026-12-20: "Let's put expressions and their limits as
      number of tosses goes large in the prose. For example the mean and median in part 1. Do this for each
      part. Add some interactivity in each decimal post. Clarity is vitally important. You can do this after
      the first pass is done."). Two jobs, page by page, once every part is cut:
      1. For each quantity a page follows over the tosses, write its expression in $n$ in the prose and say
         what it does as $n$ grows. Part 1's pair is the model: the mean of the all-in crowd is $(2p)^n$ and
         grows without limit, while the gambler in the middle holds $e^{n\mu(f)}$ and the chance of holding
         anything is $p^n$, which shrinks to 0. General case in letters first, then the 60% coin.
      2. Every page N.M gets something to play with. Pages with a lab already have it. The others need a
         small one that fits the page's one idea (my reading: a slider or a play button on that page's own
         picture, not a second copy of the part's play lab). Page 10.4 needs it most: its title's claim, that the
         price follows how wild the year will be, has no picture on the page yet (Part 10 review, finding 19).
- [x] **Notation pass, after Part 10's second pass** (Ravi, 2026-12-21: "make the variable symbols chosen
      consistent", the general case with $K$ classes and bets that change, function notation). The scheme and the
      steps are in "The notation pass" at the end of this file. Part 10's second pass is written in the
      current letters ($Z_n = g(N_n)$ with $g(h) = \dots$, bold $\boldsymbol\lambda$, 10.5's $o_{ij}$), so it is
      converted with the rest. Two rules of 2026-12-21 go into every part in the same pass: the
      symbols-only letters column and the "Who decides what" paragraph (see "The notation pass").
      - [x] Part 1, with the general-case box on 1.1 and the new 1.3 section `#stake-not-coin` and its
            count lab (Ravi's "median and mean", 2026-12-21)
      - [x] Part 2: the cut is now $\gamma$, because $c(f; o)$ is the share of wins that keeps you level
      - [x] Part 3: Kelly's money is $g_n(h; f^*)$, and 3.1's coin is the coin of the ratio's mean
      - [x] Part 4: the outcomes that depend on the order (quitter, lead at some time, climbs) say so
      - [x] Part 5: the learner's random stake sits before the semicolon, $\mu(2G_n - 1; p)$; the
            splitter links back to 1.3; three press-play-5 table cells wrap at the minus sign
      - [x] Part 6: the race, the bill, the goal and the overshoot are functions of the whole record, so
            their chances are no binomial sums, and each page says why
      - [x] Part 7: Kelly's money is $g_n(h; f^*)$; a stepping stone wins on $N_n$ alone, the best bet
            away from one depends on the order; floor brackets in Kelly's allowance
      - [x] Part 8: the horses are the general case with $K = 3$; 8.5's dot height is a function of $N$
            alone, while $g$ sets the rest; 8.1's n table got its last column back (separator dashes)
      - [x] Part 9: the coin's toss is $H_k$ with the move $s(2H_k - 1)$; the real stretches and the
            look-backs depend on the order of the days, the coin model on $N_n$ alone
      - [x] Part 10: $\vec\lambda$ for the split, $o$ for the whole menu; 10.1's paragraph carries the label
            and 10.7 gains one (the bag of 18 slips is the general case with $K = 18$); check_nlab's quotes
            of 8.2–10.3 brought up to date; 10.6's exponent written as $\exp$ so it wraps
      - [x] `rv_tables.py write` with the "How to read a function" header, and the variables page
      - [x] Two companions: the cut post writes $f^*(p, o)$ and $\mu(f^*; p, o)$, mean–variance
            $\mu(f; p)$. **Open for Ravi:** the cut post's $c$ is an exchange's commission and
            mean–variance's $\gamma$ is risk aversion, while the series uses $c(f; o)$ for the level share
            and $\gamma$ for the cut. Renaming either is his call.
      - [ ] A reader agent reads Parts 1 and 2 in the new letters
- [ ] **A new sequence, after the notation pass** (Ravi, 2026-12-21: "Maybe an additional post sequence
      to cover the case of multi-class outcomes, multiple fractions, keeping some in cash, commission, and
      also when offered both sides of the market, both buying and selling bets on the outcomes."). Ask
      Ravi where it goes, a Part 11 or a series of its own, before writing any of it.
- [ ] **Third job, after the second pass** (Ravi, 2026-12-20: "After the planned work is done, can you add in
      some examples of the wealth distribution over different values of n,p,o,f. Interactive, with button
      options and the distribution properties, such as mean, median, mode, support, iqr, sd, variance,
      coefficient of variation, kurtosis etc." and then "Not just S_n, also L_n, W_k, V_k, etc. This could
      also inspire you to make tests for how good the process is doing, as in when to reject the underlying
      assumed probabilities"). Two things:
      1. A distribution explorer: pick the random variable ($V_k$, $W_k$, $L_n$, $S_n$ and the others of the
         tables), set $n$, $p$, $o$, $f$ with buttons, see the distribution drawn and its properties listed
         (mean, median, mode, support, IQR, SD, variance, coefficient of variation, skewness, kurtosis).
         General case in letters first, as in the tables.
      2. Tests of the assumed chances: given the tosses so far and the fortune so far, when should a gambler
         stop believing the $p$ that the stakes were built on? Which test (a binomial tail, a likelihood
         ratio that is itself a fortune) is open.
      Where both go is mine to decide (Ravi, 2026-12-20: "You decide where to put it, and if it's needed in
      more than on place."). My first thought, not yet tested against the pages: the explorer on each lab
      page, set up for that part's random variables, and the tests with Part 5's learner and Part 8.
- [x] Part 9 `favorable-games-sp500`: one review round (7/8), all points worked in; then five passages made
      clearer after Part 10's reviewers had read it too. Checks 356/356, lab 14,262/14,262
- [x] Part 10 `favorable-games-spy-leaps`: three review rounds (7/8 each time), all points worked in. The rule is now
      *don't ask whether an option is cheap, ask whether it costs more than its right price, for the years that you
      expect*. Both earlier rules ("you need its loan", "its insurance is cheap") were refuted by the post's own
      program. Checks 551/551, lab 10,976/10,976, page clean
- [x] The edition and the three-ways post are on the landing page (Ravi, 2026-12-19); Parts 1 and 10 link to the
      edition
- [x] Fresh read of Parts 2–9 and the landing page from top to bottom (2026-12-19): nothing to change. The
      links between the parts work, and all numbers, labs and tests pass (`checks/run_all.sh`)
- [x] Every worked-out number in the prose of all ten parts was traced (2026-12-19): a checker holds it, or it
      was recomputed by hand. No wrong one was found
- [x] Shipping rehearsed on copies of the branch outside this checkout, as drafts and published
      (`next-steps.md` section 4). It works, and no post has to run again
- [x] Afterwards: `make lint`, `make spell`, `make check-posts` and a last `run_all.sh` all pass (2026-12-19)
- [ ] **Checkpoint C:** Ravi reads Parts 8–10. Then the word to push (`next-steps.md` section 4)
- [x] Random variables in the style of Berkeley's Stat 20 notes (Ravi, 2026-12-19: "I just want to understand
      the distributional property of each in the series, and noted in stat20 style"). Part 1 now teaches a random
      variable, its distribution table, $\mathbb{E}$, Var and SD, and the rules for sums. Every part ends with an
      open box, "The random variables of this part, and how each one is distributed" (`@tbl-rv`). Each number in
      a box is in that part's `partN_prose.py`
- [x] The edition has two downloads, `breiman-1961.pdf` and `breiman-1961.qmd` (Ravi, 2026-12-19).
      `make edition-downloads` builds both from `edition/index.qmd`; run it after every edit to that file. The
      PDF needs TinyTeX. Both files are committed, so a project render needs no LaTeX
- [x] Every row of a `@tbl-rv` starts with a symbol and then says in words what it is (Ravi, 2026-12-19: "every
      random variable should [have] a suitable symbol (with appropriate subscripts or arguments) and a word
      explanation"). New letters: $D$ = what a dollar on a bet brings back, $I$ = the winner, $L_k$ = the penalty,
      $U_k$ = UP or not, $Y_d$ = the extra of day $d$, $C_d$ = the coin that looks like the market, $M$ = the
      number of climbs, $F_n$ = the frozen ratio. Part 3 keeps the limit sign inside the Fatou box, so its last
      row says "in the long run"
- [x] An average is drawn with a full bar, `\overline{W}_n` and `\overline{\mu}_n`, never `\bar` (Ravi,
      2026-12-19: "it looks weird, not really like the average symbol")
- [x] Four companion posts with real odds (Ravi, 2026-12-19), all `draft: true`, listed on the landing page under
      "More posts" in reading order: `kelly-many-horses`, `kelly-where-the-cut-hides`, `kelly-overlapping-bets`,
      `kelly-and-mean-variance`. Their numbers come from `cache/betting-{hk,tennis,golf}.json` and
      `cache/options-spread.json`, which `favgames/runs/betting_tables.py` and `options_spread.py` write from
      `data/betting/` (not committed: no licence on the Hong Kong collection, and the tennis and golf sites give
      no leave to redistribute). Checks: `many_horses_prose.py`, `the_cut_prose.py`, `companion_claims.py`
      (the last one runs the posts' cells). They are Python only, with no R tabs, no lab and no student review

- [ ] **The play pass (Ravi, 2026-12-19, in progress):** "add in a table with every random variable introduced
      in each of the posts, noting its mean, variance and distribution. Also some interactivity, where the user has
      controls for f, p, o, commission and such, and then we see with a play button what happens with simulations,
      and also has values of variables change. You might want to use three.js where it helps." My reading (not
      confirmed): (1) every `@tbl-rv` gets a **Variance** column between the mean and the SD; (2) one page,
      `series/favorable-games/variables/`, gathers every part's table, written by `checks/mk_variables.py` from
      the posts; (3) a **play lab** under each `@tbl-rv`, "the table, live": sliders, Play / One toss / New
      coins, 100 gamblers' paths, and the table's rows with the value in your game now, the mean, the variance,
      the SD, and the hundred's own average and variance. Model in `widgets/playkit.js` (pure, checked by
      `widgets/check_play.mjs`), drawing in `widgets/playlab.js`, one short OJS cell per post. Parts 1 and 2
      also get a 3D view (stake × tosses × total growth). State of this pass: see "Play pass log" at the end.

The main claim, the same sentence on the landing page, in Part 1 and in Part 7: *no way of betting has
more than a small chance of ending up far ahead of the Kelly gambler* (a small lead is for sale).

**Waiting on Ravi:** the read of the eleven parts (Checkpoints B and C).
Defaults in use until Ravi says otherwise: the horse race opens Part 8; proofs sit in closed boxes.

## Rules that are easy to break

- Nothing is pushed or merged until Ravi says so.
- Another session shares the main checkout, so work in a worktree. Not mine there, never stage or revert:
  `posts/gamblers-fortune-three-ways/` with its `_freeze/` and `docs/` output,
  `checks/steps-three-ways.json`, `checks/three_ways_prose.py`, its notes in `next-steps.md`,
  the root `docs/index.html`, `index.xml`, `search.json`, `sitemap.xml`, and `/cover.png`.
  No branch switch, stash, reset or project render. Stage by path.
- `next-steps.md` carries the other session's uncommitted notes. Stage only my lines: edit
  HEAD's copy in a temporary file, then `git hash-object -w` and
  `git update-index --cacheinfo 100644,<blob>,series/favorable-games/next-steps.md`.
- `ruff format` the checker before committing, or the hook stops the commit.
- Never open `docs/` or `_freeze/` files; ask the page through `page_shots.sh`.

## How a part gets done

1. Design: two or three ideas. Save what is cut in `notes/` if it could seed another post.
2. Write the post, then its numbers check (`checks/partN_prose.py`, built on
   `checks/prosecheck.py`), its lab check (`widgets/check_partN.mjs`) and its page steps
   (`checks/steps-partN.json`).
3. `series/favorable-games/checks/run_part.sh N <slug>` runs everything and renders.
4. `SHOTS=<folder> series/favorable-games/checks/page_shots.sh
   series/favorable-games/checks/steps-partN.json http://localhost:8765/posts/<slug>/`
   checks the page and takes the pictures. Serve `docs/` on 8765 first.
5. Look at every picture. Read the page once from top to bottom.
6. One independent reviewer plays the reader: a paragraph audit, new problems, an error list.
   Fix the errors first. Every comparison or piece of advice in the prose gets a test.
7. `make check-posts`, a note under decision 18 in `progress.md`, tick the box above, commit.

## The pattern Ravi approved

Plain question → tiny case worked in full → table or picture → the rule in words → bold
one-line takeaway → formula with every symbol named → check with numbers. One new idea per
paragraph. Every step of algebra has its reason. Theorem numbers in footnotes; proofs and
side material in closed boxes. A visible "Try it yourself" box on a *new* case, with closed
"Answers". A closed table of the letters. The one-word closer of 8–12 words stays.

## Words the series has fixed, in the order the reader meets them

- **Part 1:** *stake* = the fraction f, *bet* = the dollars; factor V_k, log factor W_k = ln V_k,
  *average step* W̄_n = what happened, *growth rate* μ(f) = its mean; *on average* (adverb), *the
  mean* (noun); best stake or Kelly stake f*, μ*; *the brink* f_c (39% on the 60% coin); heads H_k;
  *the usual distance* = the standard deviation; *typical* only for the middle gambler or game;
  "with probability 1". *Favorable* is the defined word; elsewhere British *favour*.
- **Part 2:** odds o count the stake; break-even chance 1/o; edge po − 1; gain and *drag*; a
  *strategy*; p_k, q_k, o_k, f_k, μ_k; W̄_n (what happened to you) against μ̄_n (what your strategy
  was worth); *the Kelly gambler*.
- **Part 3:** ratio to Kelly S_n/S_n*; 𝔼[X]; *fold*; Fatou's lemma (letters only in the box); *fair*
  bet; Markov's inequality; stakes that look back. "From now on you are the challenger."
- **Part 4:** *freeze* a lead, the *frozen version*; buy low, sell high; the ratio *settles*; the word
  martingale only in a box. `ratio_path` is the program's helper.
- **Part 5:** *the gap* = Kelly's money divided by the gambler's; *shortfall*; the slow and the fast
  gambler; the *splitter* and the *learner*; *interest* and *helper* (proof box). From "What it costs
  to learn the coin" on, everybody may bet on tails, Kelly too. Before that: heads only.
- **Part 6:** the *two-thirds game* (Hayes), *distance covered*, *floor*, *wasted* distance.
- **Part 7:** *lottery ticket*, *stepping stones*, *the bell*.
- **Part 8:** *the Market*, *log-loss*, *a share of the full bet*.
- **Part 9:** *stocks* (the fund), *savings account*, *edge*, *usual move*, *extra* (of a day), *bag* of days,
  *hill, top, left side, brink*, *full/half stake*, *saver, holder, believer, doubter, careful doubter*,
  *worst fall*.
- **Part 10:** *option*, *strike*, *a piece of the fund* (never a "share" of it), *long shot*, *the hole*, *hidden
  loan*, *insurance*, *bag of years*, the *split* **λ** between savings, stocks and options.
- **Exercises:** a *classmate* bets or makes a claim; a *friend* only takes the bets.
- **Random variables (all parts):** *random variable*, *distribution* (values with their chances), $P(X = x)$,
  $\mathbb{E}[X]$, $\operatorname{Var}[X]$, $\operatorname{SD}[X]$, $\sim$ "is distributed as"; *the miss* = value
  minus mean; the standard deviation is also the *usual distance*, read as *give or take*; *independent*;
  a *shift* and a *stretch*. A new random variable goes into its part's `@tbl-rv` with a symbol, what it is in
  words, its values, chances, mean and SD.
- **Capital or small (all posts; Ravi, 2026-12-19):** a capital letter is a random variable, something chance has
  not decided yet ($Y_d$, $\overline{W}_n$, $G_n$). The same letter written small is a known number: a value
  it took, or a statistic worked out from data ($y_d$, $\overline{w}_n$, $\overline{y}$, $s$, $\overline{d}$,
  the learner's $g$). Greek is a fixed number ($\mu$, $\sigma$, $\gamma$, the book $\beta$). Part 7's ticket count and sorted chances are
  fixed, so they are $\kappa$ and $\pi_1, \pi_2, \dots$ (Breiman has $K$ and $P_i$).
- **Two named random variables (Ravi, 2026-12-19):** $Z_n = S_n/S_0$ is the *multiple*; $L_n = \log Z_n =
  W_1 + \cdots + W_n$ is the *total growth* (so Part 8's penalty is $Q_k$, not $L_k$). $\mu$ is always the
  mean of one step, never the total. Its argument is the stake $f$ (or the split), and since the notation pass $p$ and $o$
  stand after a semicolon, $\mu(f; p, o)$. **No capital mu.** Part 5's learner has a growth rate that is random because its stake is,
  and it is written as what it is, $\mu(2G_n - 1; p)$: the mean of the learner's next log factor $W_{n+1}$, worked
  out when the stake is chosen. Ravi: "Does M make sense for mu? … I mean W or something else is representing
  Mu?" $M$ is the number of climbs in Part 4, and $W_k$, $\overline{W}_n$ are the variables whose mean is $\mu$.
- **The general case first (Ravi, 2026-12-19):** "throughout use p and q and (p-q) instead of 0.6, 0.4, 0.2. As
  illustrations, we can use those numbers." "The general case should come first. More so for the Random Variable
  tables." Every `@tbl-rv` cell gives the formula in letters ($p$, $q$, $f^* = p - q$; $p_i$, $o_i$, $f_i$, $b$ for
  horses; $\overline{y}$, $s$ for the bag), then `<br>` and the numbers of the post's example ("On the 60% coin:
  …"). The box's opening lines name the letters and the example. Useful forms: Kelly's factors are $2p$ and $2q$;
  one toss of the ratio to Kelly has the variance $(f - f^*)^2/(4pq)$; one doubling takes $1/(p - q)$ plays with
  the variance $4pq/(p - q)^3$. `rv_tables.py` tries each formula on a grid of coins. Open: whether the body
  sections should also lead with the general case (they go tiny case, rule, formula, as approved earlier).
- **Companion posts:** the *cut* (never "vig" after the first mention), the *book* $\beta$ = the Market's chances
  added up, the *reserve* $b$ = the share in your pocket, a horse is *let in*, a bet to *win* and to *place*,
  an *order of arrival*, the *commission* $c$, *return* $X$ = factor minus 1, *risk aversion* $\gamma$, a *hedge*.
- ε is the estimation error; entropy must not be written H(·).

## Facts for the parts still to come

- **Parts 4 and 5:** designs in `notes/part4-design.md` and `notes/part5-design.md`; the proofs in the
  posts are simpler than in those notes.
- **Part 6:** design and what was cut in `notes/part6-design.md`. Key numbers: floor 686.13; fastest 686.19; best threshold rule 686.28; Kelly 690.27;
  two-coin 724.69; plug-in 818.76; 30% stake 944.80.
- **Part 7:** design in `notes/part7-design.md` (lottery tickets, stepping stones, Kelly buys a
  little of every ticket). $300 → $1,000 in three tosses: best chance 0.36, the same as from $250, and
  Kelly tops out at $518; $375 gives 0.504; $500 gives 0.648. φ₂ = .36/.6/.84;
  φ₃ = .216/.36/.504/.648/.744/.84/.936/1. Ticket idea: a ticket on one sequence of n tosses
  costs 2⁻ⁿ of the goal, so ξ buys ⌊2ⁿξ⌋ tickets; hold the likeliest. The tent stake is such
  a portfolio for n = 1..8; the triangles do not move with p. A shorter proof of Theorem 4
  goes through an "allowance of tails" (gap ~ log n/√n). Largest gap at p = 0.6: 0.648
  (n = 3), ~0.60 (10), 0.366 (100), 0.187 (1,000), 0.082 (10,000). `dp.sup_gap` is off for
  small n (use `sup_gap_exact`). $1 → $1M in 690 tosses: best
  0.699, Kelly at the bell 0.517, Kelly reaching it by then 0.575.

- **Part 8:** odds are 1 divided by the Market's chance, so your factor is your chance for the winner
  divided by the Market's, and *your average step is the Market's log-loss minus your log-loss*. Horses
  Ada, Byte, Cobol. 27,263 bets on ELEC2: Market 86.4% right, log-loss 0.3348; 100 trees 87.5%, 0.3038,
  +0.0310; 1,000 trees 86.7%, 0.3695, −0.0347, and +0.0252 with half of the bet. A share κ of the full
  bet is the average of the two forecasts with the weights κ and 1 − κ.

- **Part 9:** 8,516 days, 1993-02-01 to 2026-11-30: edge 9.3% a year, usual move 18.6%, top of the hill
  265%, growth 0.1505 (stocks only 0.1011, savings 0.0252). Best stakes by decade 630, none, 585, 295%.

## Lessons, so that no one learns them twice

- A clarity review found statements in Parts 1 and 2 that were wrong and that every number
  check had passed: rules of thumb stated without their limits, sentences about what a lab
  shows, closing claims. Test each sentence that compares, ranks or advises.
- Round claims in the safe direction. Headings must match their sections.
- "Cannot" is wrong for something that has chance 0: write "with probability 1 it does not".
- Keep a proof in one piece, and never put its last link in a closed box. Say the plan
  before the characters come on. Define the verb of a method (*fold*) before using it.
- A lab task may only name what the picture shows.
- Say "on average", never "in the mean". The noun is "the mean" (Part 1 defines both).
- Start a hard proof from its result (1.0833 = 1.04222² × 0.99733), say what each part
  means, and put the way to find it in the box.
- A printed sum must work out from its printed inputs. Use fractions or one more digit.
- A statement about the mean over all games says nothing about single games: say which.
- Never compress half of a proof into "from this it follows". Give its idea in two sentences and
  the whole of it in a box, or give all of it.
- Say what you are looking for before you show the numbers that do it. Show them in a small table.
- Don't turn a quantity upside down in the middle of a part.
- Let each character play one short game toss by toss before any table of averages.
- Compare lengths with prose words only. The parts have 4,200 to 5,600 words in the open.
- Check exit codes, not the last line of a log.
- Keep one example through a whole part. A new example, a new goal and a new way to count in each
  paragraph lost the reviewer of Part 7.
- A loop variable in a printed program can hide a name that a later figure needs. Run all cells with
  `run_cells.py` before a render.
- A wide pipe table wraps a formula unless its column gets wider dashes.
- A gambler in a test must be described so that a reader can rebuild them from the text alone.
- Text about a random experiment quotes the seeded draw that its figure shows.
- Before you blame the past, ask what luck alone would have done: draw the same bag again.
- Test the claim that a part is built on with data of another shape, before you write. "Options are for people who
  want more stocks than they can pay for" held for artificial, symmetric years and failed for real ones.
- When the answer depends on something nobody can know, compare what each mistake costs.
- Before you print a rule, let the post's program answer a whole grid of cases (every edge, every price), and not
  only the case in the text. Both wrong rules of Part 10 were right for the case in the text.
- A cause is tested by taking it away: give the wild days the edge of the others, and the follower of Part 9 wins.
- A number taken from prices (expected dividends) is not the number that came true. Say which one it is.

## Play pass log

- **What exists (2026-12-19).** Every `@tbl-rv` of the fourteen posts (Parts 1–10, four companions) has a
  Variance column, and its second column gives the values and their chances as equations (Ravi: "For value and
  chances, can you provide equation for all the random variables?"). Under each table stands the box
  `[]{#play-lab}` "Press play": a callout, not a `##` section, so the letters box and the closer keep their place.
  It holds two OJS cells (`import {playLab}` and `playLab("partN")`; Part 9 passes its `market`) and three to six
  numbered steps with seeded numbers.
- **Files.** `widgets/playkit.js` (pure model: `PLAY.part1` … `PLAY.part10`, `horses`, `cut`, `overlap`,
  `meanvar`), `widgets/playlab.js` (drawing, own CSS, test hook `root.fgPlay`), `widgets/check_play.mjs` (every
  formula against 20,000 simulated gamblers, every slider corner, every sentence of the fourteen boxes),
  `checks/rv_tables.py` (each row has a symbol, words and an equation; Var = SD²; writes and checks
  `series/favorable-games/variables/index.qmd`, the page with all fourteen tables), `checks/steps-play.json`
  (browser steps for any post: maths typeset, no wide table, lab present, five steps, a sweep).
  `run_all.sh` runs the play check and the table check too.
- **Seeds.** Gambler g uses `mulberry32(seed + 7919 g)`, seed 1961. Part 4 uses 1963: on 1961, 54 of 100 reach
  twice Kelly, above the bound of 50 on the chance. A slider change keeps the coins.
- **Layout.** MathJax 4 breaks inline maths at any top-level sign, so a formula in a narrow cell breaks in odd
  places. A formula wrapped in braces, `${...}$`, never breaks. The second column of every `@tbl-rv` is braced,
  and long equations are split by hand with `<br>`. Fractions inside `P(...)` use a slash.
- **Letters that the equations added.** $j$ counts things in place (halvings in Part 6, wins in Many Horses:
  $m$ was taken, it is the mean number of plays in Part 6 and the number of climbs in Part 4, and $b$ is the
  reserve). "Final ratio" stands for the limit: Part 3 keeps the limit sign inside its Fatou box.
- **Reviews.** Ravi asked for one deep review per post and a connecting review (2026-12-19). Briefs and reports
  are in the session's scratchpad, not in the repo. `mk_review.py` marks the play lab's place in `page.md`.
- **The binomial probability is a named function (Ravi, 2026-12-19).** Ravi on Part 1's table: improve "which
  has the same chance", "make a function of n,h,p and note the function below as the binomial probability".
  So $\operatorname{binom}(n, h, p) = \binom{n}{h} p^h (1 - p)^{n-h}$ is defined under Part 1's table, and every
  table that needs it uses the name and says in one line under its caption what it is (Parts 3, 5, 7, Many
  Horses; tails are `binom(n, t, q)`, a horse's wins `binom(n, j, p_i)`). A row never says "with the same chance".
- **What the sixteen reviews found, and what was done (2026-12-19).** No reviewer found a wrong number in a
  table or a body, apart from rounding. The errors were in sentences. Fixed: the promise of a capital Greek
  letter for Part 5 (Parts 1, 2); "the same lab with the random variables of @tbl-rv" (false in most posts);
  capitals for values that happened in lab steps; the mean-variance post's "long odds are not small bets"
  (wrong: at Kelly's stake a win adds exactly the edge, so the misfit follows the edge, and the odds only decide
  its sign); claims true only on the 60% coin or only from $500 (Parts 6, 7); "nobody gets far ahead" without
  "more than a small chance" (landing page, mean-variance); two measures of the cut (the cut post now says which
  it uses); $\lambda_i$ against $f_i$ (Many Horses now bridges); links on the variables page that left the site.
- **The general case leads in the bodies too (Ravi, 2026-12-20).** Asked whether the bodies should lead with
  letters as the tables do, Ravi said: "lead with general case, the issues you found are good." So in all
  fourteen posts every rule is stated in $p$, $q$, $f$, $o$, $f^*$, $\mu^*$ first, and the 60% coin (or the
  post's race, bag or fund) follows as the illustration. Part 1 says so once: "This part states every rule with
  $p$ and $q$ first", and calls the example "the 60% coin, or our coin". A table found by trying numbers
  (`@tbl-longshots`, `@tbl-lens`, `@tbl-growth`) may keep its numbers, but the rule in letters stands before it.
- **One style for every table of random variables.** `series/favorable-games/_rv-table.qmd` is a raw `<style>`
  block scoped to `[id^="tbl-rv"] table`. Each post includes it on the line before the table's callout, and the
  variables page includes it through `HEAD` in `rv_tables.py`. The narrow first column was not a matter of
  column percentages: the site gives every cell 17px of padding on all sides, and the header words forced the
  last two columns wide. The include cuts the padding and gives the first column 9rem. Every table must stay at
  778px or less (`play_shots.sh` prints `width` and `col_widths`). A cell that pushes it wider is split by hand:
  `<br>` and a continuation line `${{} - \dots}$`.
- **Letters that the general case added.** $g$ is the model's chance of heads in Part 8 (as in Part 5), with the
  stake $2g - 1$. $v_i$ is your factor in outcome $i$ (Part 10, Many Horses), and $v_r$ in row $r$ of the orders
  (overlap post, with $P(r)$ for the chance of the row). $a$ is how far the fund moves in Part 10's world with
  two ends: the option costs $a/2$ and magnifies the stocks' edge $100/a$ times. $p_{\text{win}}$,
  $o_{\text{win}}$, $p_{\text{place}}$, $o_{\text{place}}$ are only in the pair's row of the overlap post.
  The mean-variance post calls putting the variance in place of the mean of the square "the swap", and its bold
  rule now says "half the mean of its square".
- **Review items closed on 2026-12-20.** (1) The first column: the include above. (2) Cells with numbers or
  words only: every cell that has a formula now shows it (Part 4 has "no formula" where there is none, Part 7
  and the overlap post say "none" for a sequence and an order). (3) Part 4 has its SD column. (5) Parts 8, 9
  and 10 have a table of letters. (7) Part 5 defines the typical gap as the gap of the game in the middle, and
  has a row for the learner's gap. (8) The mean-variance post keeps the mean of the square and names the swap.
  Part 2's letters table lists the $d$ and $x$ of its closed box.
- **The larger rewrites (Ravi, 2026-12-20: "do everything you suggested").** Part 5: "Why good luck can't save
  you" asks about the 30% gambler from the start, shows the line of one toss and the line of ratios, and names
  the interest. Its second half has its own heading, "Why a finite sum does only finite damage", and opens with
  the plan. "Stakes that close in on 20%" is in the first proof box. "A growth rate that is random" is two short
  paragraphs, `@tbl-learner-game` has a column "Your guess before it", and the rest is a bullet under `@tbl-rv`.
  Part 9: the follower's money is `@tbl-follower` (stake, usual move, growth rate), and a closed box,
  "The follower's accounts", adds up interest, edge and drag (`@tbl-follower-accounts`). The gambler with 132.5%
  every day is the *steady gambler*. Part 1: the run of new letters is `@tbl-names`. Part 8: the coin paragraph
  has its bridge (the Market's log-loss settles at 0.6931, the average step at the difference), and the stake
  has a paragraph of its own.
- **One letter, one meaning.** Part 2's closed box uses $f^*$ and $x = 2f^*$ (no $d$). Part 5's first distance is
  written $f - f^*$, so $d$ is only the distance to the helper's number. Part 6 writes $m_{14}$, $m_{20}$ and
  $m_{\text{step}}$ for its mean numbers of plays (no $t$), and its letters table has the lab's $d$. Part 9
  counts days with $k$: $Y_k$, $V_k$, $C_k$, in the lab too (`playkit.js`). Part 10 keeps $d_i$ and
  $\overline{d}$, which are values of $D$.
- **The lab boxes open with two short paragraphs** in thirteen posts (Part 1 keeps the long form, because it
  explains the lab). The tiles get a sentence where the steps use them. No checker reads these lines.
- **Crowded paragraphs.** 21 paragraph breaks in nine posts, at sentences that start a new thought. No sentence
  changed. `scratchpad/g/longpars.py` listed them. What is left over 130 words is a footnote or a bullet.
- **Still heavy (Ravi, 2026-12-20).** The parts have 5,750 to 9,390 words in the open, and 600 to 2,800 more in
  closed boxes. Ravi: "It feels heavy, I'd like it read well in self contained well illustrated and clear
  sections … each section to be parsed in say 30 minutes at a time." See "The split into pages" below.
  The sixteen reports, with the briefs that produced
  them, are in `notes/reviews-2026-12-19/`. Each lists its findings with the first words of the paragraph.

## The split into pages

Ravi, 2026-12-20: the series "feels heavy", and each section should be "parsed in say 30 minutes at a time",
"self contained well illustrated and clear". Then: "let's do it. Important to do it well and have the
concepts super clear with wonderful pedagogy." The ten parts stay, as chapters. Each is cut into pages,
numbered Part 1.1, 1.2 and so on, so that every "Part 3 showed" in the series stays true. Part 1 was the
pilot. **Ravi on the pilot, 2026-12-20: "So much better, keep going like this."** So the format is approved,
and Parts 2 to 10 are cut the same way, one commit for each part. The list of what is cut is under
"Progress of the split" below.

**Part 1, in five pages** (six since 2026-12-24, see "The lighter pass"; words from `scripts/wordcount.py`: the body, then the boxes with the captions,
open and closed, then the total):

| Page | Slug | Title | Body | Boxes | Total |
|---|---|---|---|---|---|
| 1.1 | `favorable-games-wealthy-friend` | My Infinitely Wealthy Friend, the Market | 2,781 | 345 | 3,126 |
| 1.2 | `favorable-games-growth-rate` | One Number for Every Stake | 1,921 | 408 | 2,329 |
| 1.3 | `favorable-games-stake-your-edge` | Stake Your Edge | 1,413 | 414 | 1,827 |
| 1.4 | `favorable-games-growth-beats-luck` | Growth Beats Luck, but It Takes Time | 1,737 | 649 | 2,386 |
| 1.5 | `favorable-games-press-play` | Press Play | 636 | 2,125 | 2,761 |

**The shape of a page.** Each line is there because a reviewer missed it.

1. An opening that ties to the page before and asks this page's one question. A page is cut by idea, not by
   length. Page 1.3 is the model: one hill, one top, one brink.
2. A box "What you need from Parts …". It starts with one paragraph, "The game has not changed", and then
   lists **only the facts that this page uses**, as the formulas it will use. A cold reader of page 1.3 was
   stopped because the box gave $W_k$, which the page never used, and left out $e^{n\mu(f)}$, which the page
   runs on. The box ends with a link to the table of letters (`#letters` on the lab page).
3. The body, in the pattern Ravi approved.
4. "Part N.M in three sentences."
5. "Try it yourself" on the part's exercise coin (70% in Part 1), with closed answers. Where a lab is on
   the page, the last lab step sends the reader to the exercise, and the answers say what the lab shows.
6. One line that points to the next page. The conclusion of a part goes on its **last** page. Page 1.4 closed
   Part 1 a page early, and two reviewers took page 1.5 for an appendix.

**The last page of a part is its lab.** It holds the table of random variables (`_rv-table.qmd`), the play
lab under `{#play-lab}`, the conclusion of the part ("What to do"), the part in one line per page, the
closed table of letters under `#letters`, and the one-word closer. Its lab steps are stock text. One
sentence asks the reader to guess before reading on.

**Plumbing.**

- `parts.yml` has one entry per page, `part: 1.1`. `series-nav.lua` prints "Part 1 of 10 in Favorable
  Games, page 2 of 5" for such an entry, and counts whole parts for the others. `parts.ejs` puts a part's
  pages under one line on the landing page. The extension is shared with three other series, which have
  no dotted parts.
- `widgets/coinlab.js` is Part 1's lab "One coin, a hundred gamblers" as a module. `coinLab({curve:
  false})` on page 1.1 hides the growth curve, which that page has not met yet.
- `checks/part1_prose.py` reads the five pages as one text. `rv_tables.py` reads Part 1's table from
  `favorable-games-press-play`. `run_part.sh 1 <slug>` works for each of the five slugs.
- `checks/page_steps.py <slug>` writes the browser steps for a page that has no table of random variables:
  maths, cross-references, widths, the two lines of navigation, every image, every lab at its defaults and
  with each slider at its far end, and a picture of the cover, each figure and each lab.
- Each new post folder needs its own `requirements.txt`, and its own cover drawn in its last cell.
- Thirteen posts still link to `../favorable-games-wealthy-friend/#play-lab`. Page 1.1 keeps that anchor on
  a line that sends the reader on to page 1.5. Change each link when its post is next rendered.

**The review of the pilot** (`notes/reviews-2026-12-20/`): one reader went through the five pages in order,
and two read pages 1.3 and 1.4 cold. They recomputed every number and found none wrong. What they found,
and what was done:

- Page 1.4 was two sittings. Done: the route to $\sigma(f)$ now goes through the count of heads, which the
  page already has, and the stretch-and-shift rule is a footnote. The closed box on the log of the fortune
  is gone, because the lab page says it. "What to do" moved to page 1.5.
- "Level" had no chance attached. Done: about one gambler in six is still behind at 97 tosses, and one in
  77 after 500.
- The lab on page 1.3 repeated the lesson of page 1.1. Done: its steps now read the new panel (the dot on
  the hill), and its last step sets up the exercise.
- The pair argument "proved too much". Done: the same six heads and four tails at 20% stand beside 50%.
- Not done: the reviewer would drop $Z_n$ from Part 1 and turn the six lab steps into questions with
  closed answers. Both are stock across the series. The covers of pages 1.1 to 1.4 repeat a figure of
  their page, which is by design, since a cover shows the claim of its page.
- The sequence reader's times before the fixes: 40 to 45 minutes for 1.1, 30 to 35 for 1.2, 20 to 25 for
  1.3, 45 for 1.4, 40 for 1.5. Page 1.1 is still the longest. Nobody has timed the pages after the fixes.

**For Parts 2 to 10:** two or three story pages and a lab page each. Cut by idea. Write the "What you need"
box last, from what the page uses. Give the cold-reader test to the page that leans most on the pages
before it. Commit one part at a time.

**Conventions that Part 2 added.**

- The lab page of Part N has the slug `favorable-games-press-play-N` (Part 1's is
  `favorable-games-press-play`) and a title "Press Play: …". Its cover is "Part N in one table, and in a
  hundred games": a hundred paths drawn every fifth toss, so the file stays under the 500 kB cap, with
  the mean as an amber line.
- The first page of a part keeps the part's old slug, so links from other posts still land in the part.
- `parts.yml` takes `part-title` on a part's first page, and `parts.ejs` prints it on the landing page:
  "Part 2: The Bet, the Best and the Brink, in 4 pages." Part 1's name there, "One Coin at Even Money",
  is mine. Ravi has not seen it.
- The first page of a part lists the part's questions and says which page answers each.
- The exercises of a part use one coin on every page (Part 2: heads half the time at odds of 3), and an
  answer may quote the page before ("That is the $1.80 of Part 2.1's exercise").
- A split is built with `splitlib.py` (class `Source`, `piece`, `front`, `write`) and one `splitN.py` in
  the session's scratchpad. Once the pages are installed in `posts/`, the posts are the source of truth.
- `checks/partN_prose.py` reads a part's pages as one text (`PAGES`, `POSTS`, `RAW` joined). For Parts 3
  to 10 the checker goes through `prosecheck.Checker(slug)`, which has to take several slugs.
- Look at every new figure and cover in the browser shots before the commit. Two labels sat on their
  curves in Part 2 (the figure of stakes, and the cover of page 2.3).

**Progress of the split.**

| Part | Pages | Commit |
|---|---|---|
| 1 | 1.1 `favorable-games-wealthy-friend`, 1.2 `favorable-games-growth-rate`, 1.3 `favorable-games-stake-your-edge`, 1.4 `favorable-games-growth-beats-luck`, 1.5 `favorable-games-the-ride` (since 2026-12-24), 1.6 `favorable-games-press-play` | `f7c1c466` |
| 2 | 2.1 `favorable-games-fractions` (Edge Over Profit), 2.2 `favorable-games-the-brink` (Twice the Best Stake Is Too Much), 2.3 `favorable-games-one-bet-at-a-time` (One Bet at a Time), 2.4 `favorable-games-press-play-2` (Press Play: Any Odds, with a Cut) | `2dc00c45` |
| 3 | 3.1 `favorable-games-fair-against-kelly` (Against Kelly, No Bet Is Better Than Fair), 3.2 `favorable-games-big-lead` (A Big Lead over Kelly Is Always Unlikely), 3.3 `favorable-games-fatou` (A Mean in Fewer and Fewer Hands), 3.4 `favorable-games-no-debt` (Without Debt, the Long Run Cannot Beat the Mean), 3.5 `favorable-games-press-play-3` (Press Play: Your Ratio to Kelly) | `e4a4d357` |
| 4 | 4.1 `favorable-games-martingales` (Quit While You Are Ahead?), 4.2 `favorable-games-freeze-a-lead` (Freeze a Lead), 4.3 `favorable-games-the-trader` (A Trader Who Buys Low and Sells High), 4.4 `favorable-games-ratio-settles` (So the Ratio Settles), 4.5 `favorable-games-press-play-4` (Press Play: Leads, Freezes and Climbs) | `797b4f1f` |
| 5 | 5.1 `favorable-games-magnitude` (What a Small Mistake Costs), 5.2 `favorable-games-the-splitter` (The Splitter: One of Two Coins), 5.3 `favorable-games-the-learner` (Learning the Coin from Nothing), 5.4 `favorable-games-endless-list` (A List Without End), 5.5 `favorable-games-shortfalls-add-up` (Add Up the Shortfalls), 5.6 `favorable-games-the-helper` (Why Good Luck Cannot Save You), 5.7 `favorable-games-press-play-5` (Press Play: The Gap and the Guess) | `c5833a4c` |
| 6 | 6.1 `favorable-games-race` (Time Is Distance Divided by Speed), 6.2 `favorable-games-the-bill` (The Bill of a Race), 6.3 `favorable-games-the-floor` (Nobody Beats Kelly by Ten Tosses), 6.4 `favorable-games-bet-to-the-goal` (The Bet to the Goal), 6.5 `favorable-games-nearly-right` (A Guess That Is Nearly Right), 6.6 `favorable-games-press-play-6` (Press Play: The Race to a Goal) | `3a856739` |
| 7 | 7.1 `favorable-games-sawtooth` (Your Money Is a Number of Lottery Tickets), 7.2 `favorable-games-nearest-stone` (Bet to the Nearest Stepping Stone), 7.3 `favorable-games-the-triangles` (The Triangles, and the Missing Coin), 7.4 `favorable-games-kelly-catches-up` (With More Time, Kelly Catches Up), 7.5 `favorable-games-last-theorem` (Breiman's Last Theorem), 7.6 `favorable-games-press-play-7` (Press Play: A Few Tosses to the Goal) | `b5414f81` |
| 8 | 8.1 `favorable-games-boosted-trees` (On Every Horse, Bet Its Chance), 8.2 `favorable-games-log-loss` (The Market Is a Forecaster Too), 8.3 `favorable-games-electricity` (Boosted Trees Bet on Electricity), 8.4 `favorable-games-too-sure` (Right More Often Than the Market, and Broke), 8.5 `favorable-games-check-the-chances` (Do the Chances Come True?), 8.6 `favorable-games-bet-half` (Bet Half, and Average the Two Forecasts), 8.7 `favorable-games-press-play-8` (Press Play: Three Horses, and How You Split) | `785b9f35` |
| 9 | 9.1 `favorable-games-sp500` (A Day on the Stock Market Is a Toss), 9.2 `favorable-games-best-stake` (The Best Stake Is the Edge Divided by the Variance), 9.3 `favorable-games-six-tosses` (A Year of the Stock Market Is Worth Six Tosses), 9.4 `favorable-games-wrong-belief` (What a Wrong Belief Costs, and Why You Bet Half), 9.5 `favorable-games-wild-days` (The Last Month Is a Good Teacher of the Risk), 9.6 `favorable-games-follow-the-risk` (Twice as Wild, Half the Stake), 9.7 `favorable-games-the-test` (One History Is One Game), 9.8 `favorable-games-press-play-9` (Press Play: Thirty-Four Years of Wall Street) | `6b74b83e` |
| 10 | 10.1 `favorable-games-spy-leaps` (An Option Can Pay Many Times Its Price, or Nothing), 10.2 `favorable-games-the-ceiling` (However Large the Prize, the Stake Has a Ceiling), 10.3 `favorable-games-hidden-loan` (An Option Is Stocks With a Hidden Loan), 10.4 `favorable-games-how-wild` (The Price Is the Market's Forecast of How Wild the Year Will Be), 10.5 `favorable-games-several-bets` (Several Bets at the Same Time), 10.6 `favorable-games-worth-its-price` (Is the Option Worth Its Price? It Depends on the Crashes), 10.7 `favorable-games-options-test` (Four Gamblers Meet the Real Prices of Options), 10.8 `favorable-games-press-play-10` (Press Play: Savings, Stocks and an Option) | `459fc196` |

**Conventions that Part 3 added.** (Page numbers in this list are the old ones. Since 2026-12-24 old 3.3 is 3.1,
old 3.4 is 3.2, old 3.1 is 3.3 and old 3.2 is 3.4, as in the table.)

- A lab that two pages use lives in its own module. Part 3's crowd lab is `widgets/crowdlab.js`
  (`crowdLab({doubling, kind})`): page 3.1 shows the all-in crowd alone, and page 3.2 opens on the
  doubling crowd with the switch. `checks/page_steps.py` counts it as a lab.
- A figure that moved to another page takes its anchor with it. Part 3's tree (`#fig-tree`) is now on
  page 3.3, so Part 4's link to `../favorable-games-fatou/#fig-tree` is stale until Part 4 is cut.
  When a part is cut, grep the later parts for links to its anchors.
- Every new page slug needs a `skip: true` entry in `scripts/cover_sources.yml`, because the cover is
  drawn by the page's last cell.
- A page that needs a function from an earlier page's program defines it again in its own cell (page
  3.4 defines `chase`, `ride` and `ratios` for its figure). Asserts in that cell hold the numbers that
  the prose quotes.
- Part 3 has five pages, not the three first proposed: the debt and Fatou's lemma got a page of their
  own (3.2), and so did Markov's bound (3.4).
- A cover's labels must not sit on its lines. Look at every new cover and figure in the browser shots
  before the commit (two covers of Part 3 needed a label moved or an axis renamed).

**Conventions that Part 4 added.**

- The part keeps its old name as `part-title` ("Buy Low, Sell High"), so no page has that title. The
  trader's page is "A Trader Who Buys Low and Sells High".
- A program that grows over several pages: each later page opens with one hidden cell that defines the
  functions of the pages before (`mean_ratio`, `always_half`, `ratio_path`, `KELLY`, and the R strings
  `R_FOLD`, `R_RATIOS`). The page's box names them under "functions of the program", and the text
  says which page each one is from.
- A figure that a page needs from an earlier page is drawn again, with a caption that says so (the
  tree of `favorable-games-fair-against-kelly` on page 4.1).
- Old H3 sections become H2 on their page, and a long section gets two or three H2 headings that
  each state a claim.
- A story page that runs long gives its lab to the lab page. The reader's report judged page 4.4 at 40
  to 45 minutes, so the section with the climb lab moved to page 4.5 (`{#climb-lab}`), between the
  table and the play lab, and page 4.4 points at it. A lab page may hold two labs.
- After each part is cut, one reader agent reads its pages in order and writes a report to
  `notes/reviews-2026-12-20/split-partN-reader.md`. The reports for Parts 2 and 3 found five wrong
  statements between them (a summary that held only among bets with the same edge, a lab step that
  said the lucky gamblers never turn up while one did) and about twenty stumbles. All were worked in.

**Conventions that Part 5 added.** (Page numbers in this list are the old ones. Since 2026-12-24 old 5.4 is 5.2,
old 5.5 is 5.3, old 5.6 is 5.4, old 5.2 is 5.5 and old 5.3 is 5.6, as in the table.)

- Seven pages, because Part 5 had six questions. A part gets as many story pages as it has ideas, and
  the first page says which page answers which question.
- Box items that several pages need are written once in the builder (the gap, the typical gap, the
  shortfall, the rule with the square, the theorem) and put into each box that uses them, so a fact
  reads the same on every page.
- Four story pages got a figure that the old part did not have (`fig-sums`, `fig-interest`,
  `fig-stake`, `fig-learner`). A page whose claim had only a table before gets a picture of it.
- The old part's table of all the gamblers (`tbl-all`) closed the lab page. Since 2026-12-24 its content is
  `#tbl-verdict` on 5.5, and 5.7 has `#tbl-costs`, the price of each piece of advice in tosses.
- A toss grid on a log scale must hold the tosses that an assert or a label names. `np.logspace(0, 5,
  160)` has no 1,000 in it, and the page died in the render. `np.logspace(0, 5, 161)` has every power
  of ten.
- The cover of the lab page was 512 kB with a hundred paths at `lw=0.8`. At `lw=0.6, alpha=0.35` it is
  486 kB. Check the size of every cover after the render.
- When a part is cut, render the lab page of the part before once more, so that its "Next" line names
  the new first page (4.5 now says "Next: Part 5.1").

**Conventions that Part 6 added.**

- The builders share two helpers from Part 6 on. One holds the slugs of every page, the boxes, the
  line of letters and the links between pages. The other installs a cut part: it copies the pages,
  and rewrites `parts.yml`, `rv_tables.py`, `cover_sources.yml`, the landing sentence and the
  checker's `PAGES`.
- `c.prose` finds the first match in the joined pages of a part. A new sentence (an exercise, an
  answer) must not match the pattern of an older check, or the older check reads the wrong numbers.
  Reword the new sentence.
- Displayed arithmetic holds to the last printed digit. $3 \times 0.356 = 1.07$, not
  $3 \times 0.36$. If a product needs a third digit to come out, print the third digit.
- The bill lab stays on the story page that needs it (6.3), not on the lab page. The lab page has the
  play lab only. `check_part6.mjs` reads the story page.
- A label that sits over a dotted line gets a white box behind it (`bbox`), so the line does not run
  through the words.
- A cover that asserts simulated numbers must not depend on the order of the draw. Compare
  `sorted(...)`.
- Say "0.13 of a toss", not "an eighth of a toss", when the number comes from a search on a grid. The
  words must not be more exact than the number.
- The old part's computer search sat in a closed box. On 6.5 it is the body, with its figure, because
  the page's claim rests on it.

**Conventions that Part 7 added.**

- Check the shape of a curve against its numbers before an assert or a sentence claims it. The largest
  difference between the best chance and Kelly's is 64.8 points with 3 tosses, 69.1 with 4 and 67.4 with
  5, so it peaks at 4. `all(later < earlier)` killed the render of 7.5, and the caption had said "falls
  from 65 points". The fix then said "climbs to 67 with 5 tosses", because the list of lengths skipped
  4, and the reader's review of 2026-12-20 caught it. A sampled curve hides its top between samples:
  compute every length up to the first one that clearly falls.
- A checker's helper can carry an assumption of the worked example. `by_tickets` orders the tickets by
  their number of tails, which is right only for a coin that favours heads. The 40% coin of the 7.3
  exercise needs the tickets sorted by their chance.
- In a new answer, name the gambler ("Kelly ends with", "Kelly is allowed") rather than "they". The old
  `c.prose` patterns that said "they" were rewritten with the sentences.
- A goal line drawn with `axhline` runs under the labels at the right edge of a cover. Draw it only as
  far as the data. A sentence set over crossing lines gets a white box, like the labels of Part 6.
- A label beside the first dot of a curve that rises can sit on the line. Put it under the dot.
- The staircase lab moved with its figure to 7.3. `check_part7.mjs` reads the widget data, not the post,
  so it did not need a new path.

**Conventions that Part 8 added.**

- Ravi, 2026-12-20: "I feel like Brier penalties and calibration plots would be good to see how well the
  models estimate when calculating class probabilities, and maybe similar for regressions." He then
  pasted a guide to checking calibration (reliability diagrams with bin counts, Brier and log-loss as
  proper scores, ECE and its blind spot, held-out data only). With all of that 8.4 would have passed
  5,000 words, so calibration got its own page, 8.5 `favorable-games-check-the-chances`: a calibration
  plot of the Market, 100 trees and 1,000 trees (ten groups by the chance of UP, bars of bet counts
  under the dots), a luck test for a dot (the give-or-take of a share), the calibration error (ECE)
  with the constant forecaster that scores 0 on it, and the Brier score next to the log-loss. The
  point it teaches: the Brier score puts 1,000 trees level with the Market (0.1024 against 0.1022),
  because a sure mistake costs at most 1 there, while the log-loss and the money see the 337 sure
  mistakes. Left out on purpose: ROC-AUC (on these pages "right" already plays the ranking role) and
  ACE, TCE and ECI (too much for the reader). The lab table has a Brier row, $B_k$. The regression version belongs
  on 9.5 (the wild days): a calibration plot of the forecast of the usual move against the move that
  came, and how often a day stays inside one usual move.
- 9.5 does it so. The forecast is $R_k$, the usual move of the 21 days before day $k$. Ten groups of
  the 8,495 days by $R_k$; each dot is the group's average $R_k$ against the standard deviation of its
  days, on log axes. Only the three quietest groups miss (0.41% said, 0.58% came, a bootstrap
  give-or-take of 0.028 with 20,000 redraws). The tails are counted in units of $R_k$ against a bell
  curve (139 days beyond three, 23 expected), and a closed box scores the forecast with the Gaussian log
  penalty $\log r + y^2/2r^2 + \frac12\log 2\pi$ (month −3.207, all-so-far −3.027, hindsight 1.17%
  −3.029). The lab table of 9.8 has a row for $Y_k/R_k$. Bootstrap give-or-takes print only the
  digits that 20,000 redraws pin down: 2,000 moved the second group's 0.023 to 0.024.
- A sentence that points at a mark on a figure has to find it there. "A short line" at the lowest dot of
  1,000 trees was hidden under the dot, so the sentence now says the dot hides the gap.
- `fix8check.py` found two old checks that never matched: a `\times` in a string that was not raw (a
  tab), and a number spelled as a word ("about six times"). Write such checks as `c.holds`.

**Conventions that Part 10 added.**

- Part 10 has eight pages: the option (10.1), the ceiling on the stake (10.2), the hidden loan (10.3),
  the price as a forecast of the risk (10.4), several bets at once (10.5), when the option is worth
  its price (10.6), the test at the real prices (10.7) and the lab (10.8). The program of 10.5
  (`growth_rate`, `best_split`, `R_RULES`) opens 10.6 to 10.8 in one hidden cell.
- The last part has no part after it, so the install script reads to the end of `parts.yml` instead of
  to the next `- part:`. The landing sentence now says "All ten parts come in short pages."
- The lab page's summary of the series links the first page of each earlier part. The checker no
  longer lists the links. It asks that nine first pages are linked and that every linked page exists.
- On a cover, a legend over bars goes below the axes, and a note goes in the corner that no path
  crosses. A negative tick needs the minus formatter, or Matplotlib prints a hyphen.
- A number the prose rounds must round from the exact value: 10.2 said "about 0.020" for 0.0207. It
  says "about 0.02" now.
- No dollar sign in a title, subtitle or description. YAML rejects `\$` in a double-quoted string
  ("unknown escape sequence"), and Quarto dies before it runs a cell. The front matter says "9.01
  dollars". No earlier page had a dollar there, so the split builder never met it before Part 10.
  The same goes for `parts.yml`: `series-nav.lua` parses it on every page of the series, so one `\$` in a
  description there fails every render at the filter stage, after all the cells have run ("YAML parse
  exception … unknown escape character" under `main.lua`). Batch J lost five renders to it.

**What the reader reviews of Parts 9 and 10 taught.** Five wrong statements and ten stumbles between
the two reports (`split-part9-reader.md`, `split-part10-reader.md`), all worked in.

- A rule that a later page refutes survives on the summary surfaces. "You need the option's loan"
  was refuted on 10.6 by the post's own program, yet it was still in 10.5's subtitle, description,
  cover title and three sentences, and in 10.8's eight lines. When a part's conclusion changes, grep
  every summary: subtitle, description, cover title, "in three sentences", the eight lines, the ten
  sentences.
- A conclusion needs a home. Part 10 ended on the lab with no page that said what to do; 10.8 now has
  "Stay below the ceiling, and compare the price with the right price", linking 10.2, 10.6 and 10.7.
- A claim about a calibration plot needs its give-or-take. "From the fifth group on, the dots lie
  close to the diagonal" failed at the seventh group with a fixed 6%; with the bootstrap give-or-take
  (2,000 redraws, seed 1961), none of groups 5 to 10 is two away, and group 4 is 2.5 away.
- One quantity, one number, across pages. 9.7 worked with a variance of a year that was not 9.2's.
  It now uses 0.0344 everywhere, so its best stakes (87%, 145%) agree with the formula of 9.2, and the
  program's grid answer (85%) is named as such.
- A gambler keeps the name of the page that introduced them: the doubter of 9.7, not "a careful
  gambler" on 10.6 and 10.7.
- Each lab step says what the reader should see (9.8: 96%, less than a hundredth of a cent, a top
  between 0% and more than 500%). `check_part9.mjs` asserts those outcomes.
- Why half the stake doesn't halve the fall: say it in logs. A fall of 86% takes 1.98 off the log;
  half of that is a fall of 63%, and the smaller drag takes it to 55%.

## The second pass: as n grows

Ravi, 2026-12-20, after the split was pushed: "yes, push. And do the second pass, expression in n and
probs, add something to play with in every page." Part 1 is the pilot.

**The shape, on every story page.** One new section, just before "Part N.M in three sentences", with a
heading that states what happens as $n$ grows ("As the tosses go on, …"). It holds:

1. `@tbl-n`: *After $n$ tosses | In letters | On our coin | As $n$ grows*. One row per amount the page
   follows, general case first. Most rows are one number raised to the power $n$, so the question for
   each is whether that number is above 1 or below it.
2. The chances that depend on $n$, written as binomial sums over a share of heads
   ($\sum_{h > c\,n} \operatorname{binom}(n, h, p)$), with what each does as $n$ grows. The law of large
   numbers turns each into a comparison of two shares: the share you need against the $p$ the coin gives.
   Quote values at 100, 1,000 and 10,000 tosses.
3. A lab, `nLab("N.M")`, then four numbered steps whose numbers are tiles of the lab.

**Your multiple as a function of the number of heads.** Ravi, 2026-12-20: "One key note is that
E[g(H_i)] where H_i is the [number] of heads, and g(H_i) = (1+f)^H_i(1-f)^(n-H_i) and H_i~Bernoulli(p_i),
also how the number of heads can be binomial [i]f all p_i are the same. Use for the expression of S_n/S_0.
This and similar should be shown and used." Page 1.1 (`#heads`) now defines $H_k \sim
\text{Bernoulli}(p_k)$, $N_n = H_1 + \cdots + H_n$ (a new letter: $H_k$ was already one toss, and $N_n$
was free), $Z_n = S_n/S_0 = g(N_n)$ with $g(h) = (1+f)^h(1-f)^{n-h}$, $N_n \sim \text{Binomial}(n, p)$
when every $p_k = p$, and derives $\mathbb{E}[g(N_n)] = [1 + (p-q)f]^n$ by the binomial theorem, and
$\prod_k [1 + (p_k - q_k)f]$ when the chances differ. The other pages use it: the middle is $g(np)$
because $g$ rises with $h$ (1.1); $L_n$ is a straight-line function of $N_n$, so $\mathbb{E}[L_n] = n\mu$,
and $g$ is curved, so $\mathbb{E}[g(N_n)] > g(np)$ (1.2); Kelly's lead is a function of $N_n$ (1.3);
$\operatorname{SD}[L_n] = \sqrt{npq}\log\frac{1+f}{1-f} = \sigma\sqrt n$ (1.4); 1.5's tables carry $N_n$
and $g$. **Every later part does the same with its own $g$**: at odds $o$,
$g(h) = (1 + (o-1)f)^h (1-f)^{n-h}$ and $\mathbb{E} = [1 + (po - 1)f]^n$; when the bets change (2.3), the
product over $k$ with $p_k$, $o_k$, $f_k$; with several outcomes (Part 5's horses), counts
$N_{n,i}$ with a multinomial distribution. Part 7.5's "$n - (H_1 + \cdots + H_n)$" becomes $n - N_n$
when Part 7 is done.

A lab page (N.last) has its play lab already. It gets a bullet in its table box instead ("As $n$ grows,
…"), and the count of "things worth knowing" goes up by one.

**Files.** `widgets/nkit.js` holds one spec per page (sliders, panels against $n$ on a log axis, tiles
with "as n grows: …" under each) as pure functions. `widgets/nlab.js` draws any spec.
`widgets/check_nlab.mjs` checks the chances against brute-force sums, and holds a table of every step:
the tile at those settings must read what the step says, and the page must say it. Each
`checks/partN_prose.py` gets a block that recomputes every new number with scipy, independently.

**Ideas that Part 1 found, for later parts to reuse.**

- The share of heads that leaves a stake where it started, $c(f) = \log\frac{1}{1-f} / \log\frac{1+f}{1-f}$
  (52.5% at 10%, 55.0% at 20%, 60.3% at 40%), rises with the stake, and equals $p$ exactly at the brink.
- The mean needs a larger share of heads than $p$ at every stake, because the log of the mean factor
  beats the mean of the log. So the chance of reaching the mean goes to 0 while the mean grows.
- Growth and luck are level sooner at a smaller stake: 43 tosses at 10%, 97 at 20%, 423 at 30%, though
  10% and 30% grow at nearly the same rate.
- At the level point about one gambler in six is behind, on any coin (0.16 at 97 tosses on ours, and at
  10,000 on the 51% coin at 2%).

**Fortunes no one could pay.** Ravi, 2026-12-20, mid-pass: "We should [say] that some of these
exponentials of wealth numbers are impossible, because it's more than the GDP of big countries.
Particularly for the real world data as well." The yardstick is the world's GDP in 2025, about \$117
trillion (a secondary source citing the IMF's October 2025 outlook; 2024 was about \$111 trillion), and
the United States' share, about \$31 trillion (BEA via FRED, GDPA 2025 = 30,861 billion). It is
`WORLD_GDP = 1.17e14` in `nkit.js`, drawn as a dotted line on every money panel (`world: true`), and a
money tile (`log:`) says "Already more than the world's GDP for a year" once a dollar passes it. Page 1.1
says it once in prose (a dollar at 10% passes it after 1,636 tosses, the middle after 2,154, all in
after 178); later pages point back rather than repeat. Page 8.3 now measures the electricity fortune
against it. The pages on real prices (Parts 9 and 10, and 8.3) need it most: when their second pass
asks what a growth rate does as the years go on, say when a fortune would pass the United States' or
the world's GDP, and that the market would stop paying long before.

**Pitfalls met.** A five-decimal print (−0.00245) misled a four-decimal claim: the growth rate at 40% is
−0.0024469, so −0.0024. The money tiles use no-break spaces, so the checker normalises them. A step said
"past the best stake, Kelly pulls ahead faster"; that held only because 40% is further from 20% than 10%
is, so it now says so with the two gaps. The first screenshots showed four faults that no check
catches: notes named colours that the tokens don't draw (c2 is teal, not amber), so the notes now say
solid and dashed or nothing; a mix of superscripts and carets ("ᵖⁿ … ^qn"), now carets throughout; a
money axis drawn to $n = 10{,}000$ at once, which at a stake of 100% ran to $10^{800}$ and flattened
everything, so a log panel now fits the curves up to the $n$ on the slider and clips the rest; and the
last tick label cut off at the right edge. Look at every lab before committing it.

**Progress.**

| Part | Pages | State |
|---|---|---|
| 1 | 1.1 to 1.4 a section and a lab each, 1.5 a bullet; $N_n$ and $g(N_n)$ on all five; the world's GDP on 1.1 | done |
| 2 | 2.1 any odds (the 40% coin grows at half the rate), 2.2 the brink (the middle stands still, chance → ½), 2.3 two coins in turn ($N_n = A + B$ is not binomial; the mean is a product), a lab and an exercise 4 each; 2.4 a bullet; labs checked against brute-force sums at five other odds and for two coins | done |
| 3 | the ratio as $g(N_n)/g^*(N_n)$, and $\operatorname{binom}(n,h,p) \times$ ratio $= \operatorname{binom}(n,h,\frac{1+f}{2})$ (the coin of the mean) used on every page: 3.1 the crowd at or above Kelly → 0 while its part of the mean → 1; 3.2 doubling, mean $1-(2q)^n$ on three coins, a debt past world GDP after 47 losses; 3.3 your mean ÷ Kelly's mean against the mean of the ratio against the middle; 3.4 Markov proved with the binomial sum, and the chance of a lead of ten rises then fades; a lab and an exercise 4 each; 3.5 a bullet | done |
| 4 | one rule on three pages: freeze, keep a mean of 1, let the rest sink to 0, and *chance = 1 / (mean ratio at the moment)*. 4.1 the quitter on a fair coin, $P(\text{never ahead}) = \operatorname{binom}(n, \lfloor n/2 \rfloor, \frac12) \approx 0.8/\sqrt n$ by reflection (a box), mean \$0 at every $n$, so the rest lose $\approx 1.25\sqrt n$; other coins by $(p - q) \times$ tosses played and $p/q$; 4.2 a lead at the end → 0 while a lead at some time levels off at 1 / (mean ratio when first reached), below $1/r$ by the overshoot (25%: 0.4908, needs 40,000 tosses to pin); 4.3 $P(M_n \ge m)$ rises to 1 / (trader's mean ratio after climb $m$) (50%: 0.382 = 1/2.62); 4.4 Ville started again at toss $n$, $\le P(R_n \ge \varepsilon) + \frac1\varepsilon P_{(1+f)/2}(R_n < \varepsilon)$, 1% after 461 tosses at 50%, 4,759 at 10%; a lab and an extra exercise each; 4.5 a bullet and the letters $M_n$, $\varepsilon$ | done |
| 5 | every gap as a function of the heads, and its mean as a product of one mean a toss: 5.1 the sitter-out $\prod_{k = 1, 2, 4, \dots} (2p)^{H_k}(2q)^{1-H_k}$, mean $1.04^{\lfloor \log_2 n \rfloor + 1}$, typically $n^{0.029}$, below 1% ahead for good only from miss 548 (toss $2^{547}$), against $1.011^n$ at 30%; 5.5 (old 5.2) the stakes $f^* + 0.4/k^a$: variance ≈ twice the sum, mean gap ≈ $e^{2 \times \text{sum}}$, the mean log $\sqrt{\text{sum}/2}$ SDs above 0, chances by exact enumeration to toss 20 and Edgeworth after (a fine numpy grid in the checker agrees); 5.6 (old 5.3) interest, helper² and ratio as powers of the heads, Ville gives $(1.56/1.5625)^{n/2}$; 5.2 (old 5.4) $2/(1 + (q/p)^{2N_n - n})$, the wrong gambler's money keeps mean 1 and sinks like $e^{-0.0811n}$; 5.3 (old 5.5) $(n+1)\operatorname{binom}(n, N_n, p)$: ceiling $0.399\sqrt{n/pq}$, mean $0.28\sqrt{n/pq}$ below the typical $0.32\sqrt{n/pq}$; 5.4 (old 5.6) a list's gap is the true coin's chance of the tosses over the list's average chance: with the coin on it the gap is the length times the true gambler's share, without it the log grows by the smallest shortfall (5 candidates ≈ sitting out, $2.8 \times 10^9$ at 1,000); a lab and an exercise each; 5.7 a sixth bullet. No GDP note: Part 5's gaps are ratios, not money | done |
| 6 | the race as $n$ grows, with $S_n = (2p)^{N_n}(2q)^{n - N_n}$ throughout: 6.1 the share of heads that the goal needs at toss $n$, $(\log x/n + \log\frac{1}{2q})/\log\frac pq$, falls to 55.0% (exactly $p$ at the floor), so every race ends; holding the goal by the binomial sum, the race being over by the crowd program; 6.2 a referee at toss $n$: $\mathbb{E}[\min(T, n)] = \sum_{k < n} P(T > k)$, and the bill holds at every $n$; the share of heads in finished races falls to 60% as the goal moves away; 6.3 the sums of shortfalls to toss $n$ by the binomial: the splitter's settle at $\log 2$, the learner's grow like $\frac12\log n$, a steady stake's like $n$; 6.4 the two-thirds game play by play: $P(T \le n)$ by hand, $\mathbb{E}[T]$ as a sum, the first bet of \$5 is ahead from play 3 and has the smaller sum so far from play 17; 6.5 a race whose floor is $n$: Kelly's tosses above it settle at $\mathbb{E}[H^2]/(2\mathbb{E}[H])/\mu^* = 4.12$ (a bus-stop box), never on the golden coin; a lab and an exercise each; 6.6 a bullet (SD/mean 53% to 9.2%). GDP notes on 6.1, 6.3 and 6.5. Pitfalls: on the 60% coin a goal $e^{n\mu^*}$ is hit exactly when $0.6n$ is whole, so ties must count as arrivals ($S \ge x$, `y - 1e-9`); a referee cut at 10,000 leaves 944.79 against the race's 944.80, so the limit tiles use `raceBill`; rounding the two-thirds game's amounts to 1e-9 made spurious states, so the map keys on the exact float | done |
| 7 | $n$ counts the tosses *left*, $N_n$ the heads among them: 7.1 from \$500 you buy half the tickets, so $\phi_n(\frac12) = P(N_n > \frac n2) + \frac12 P(N_n = \frac n2)$ (the tie term for even $n$), and an even $n$ is worth the odd $n$ below it; from any money the allowance's share → ½ and the best chance → 1 (\$1 at 1,000 tosses: 450 tails, 99.95%); 7.2 a stone costs \$1,000 × a *fair* coin's chance of its allowance and wins with your coin's, so an allowance between the shares $q$ and ½ ($\tau$, a new letter: $s$ is Part 9's SD) gets cheap and sure; 7.3 a triangle's height is \$500 binom($n-1, j, \frac12$), the tallest ≈ \$399/√n, below Kelly's \$100 from 16 tosses, and \$500 is a top for odd $n$, a foot for even; 7.4 $S_n^* = 500\,g^*(N_n)$, mean $500(1+f^{*2})^n$ (past world GDP from 668 tosses, the middle game from 1,301), Kelly's allowance $\lfloor (n\log 2p - \log 2)/\log(p/q)\rfloor$ → 45.0% of the tosses; 7.5 the hard start in letters, between ~ log n, top ≈ 0.399/√(npq), and the 51% coin (70 numbers, 17.5% at 100,000); a lab and an exercise each; 7.6 a bullet, $N_n$ and $\tau$ in the letters, and its tails row as $n - N_n$. Pitfalls: the float `dp.sup_gap` is only within $p^n$ at small $n$, so the lab counts whole tickets up to 60 tosses; "more tails than that in 26 games out of a million" was the miss of the best chance, which also wins some 463-tail games (P(tails > 462) is 31 in a million); two printed equations failed to round-trip with four-decimal logs. Open: `rv_tables.py` reports the variables page out of date; rebuild it (`write`) and render it once at the end of the second pass | done |
| 8 | $n$ counts races or bets, and every money is a function of the counts: 8.1 $Z_n = \prod_i (\lambda_i o_i)^{N_{n,i}}$ with multinomial counts $N_{n,i}$ (a new letter), mean $(\sum_i p_i\lambda_i o_i)^n$, middle $e^{n\mu}$; betting the chances is Kelly's 60% coin in the races Ada doesn't win ($\mu = \frac12 \times 0.0201$), ahead 0.76 / 0.99 / $1 - 5.4\times10^{-13}$, and all on Byte passes world GDP at 178 races with $0.3^{178}$ left; 8.2 $Z_n = (2g)^{N_n}(2(1-g))^{n-N_n}$ is stake $2g - 1$, the log-loss $\overline{Q}_n$ (a new letter) is a straight line in $N_n/n$ with SD $\sqrt{pq}\lvert\log\frac{g}{1-g}\rvert/\sqrt n$, and the truth (0.82 at 100 tosses) is below the Market less often than the 55% model (0.94); 8.3 every stretch of $n$ real bets (table built from `cache/elec-bets.csv.gz`, slider stops at a day, a week, 30 days): shrank 13.3% of weeks against the bag's 5.4%, none from 1,995 half-hours; 8.4 the 50% Market as the coin with $N_n$ right bets, brink $1 - g = 0.099\%$ at $p = 0.9$ (bisected on the log, $7.9\times10^{-31}$ at 0.99); 8.5 one dot, $N \sim \text{Binomial}(n, p)$ with $p$ the true chance (was $t$, which is Part 7's tails), the miss in give-or-takes grows like $\sqrt n$; 8.6 the ten bets drawn on and on with share $\theta$ (a new letter): mean $(1 + 0.499\theta)^n$, the ten bets *are* the gambler in the middle ($e^{10\mu}$ gives \$14.77, \$385, \$243), top of the hill 65.1%, brink 96.8%, the full bet's mean passes world GDP at 81 bets with 97% of it on 0.02% of gamblers; 8.7 a fifth bullet and rows for $N_{n,i}$, $\overline{Q}_n$, $\theta$. Checks: `part8_prose.py` sums every multinomial count by enumeration; `check_nlab.mjs` rebuilds the stretch table from the CSV. Pitfalls: nkit's `normalBelow` is good to 1e-7 relative, not 1e-12; "27%" printed whole needs `about`; the 33.33% split of tbl-n is unreachable on a 1% slider (33/33/34 gives other numbers), so no step uses it | done |
| 8.3 | the electricity fortune measured against the world's GDP | done |
| 9 | $n$ counts trading days or years of real prices (`cache/sp500-days.csv.gz`): 9.1 $Z_n = V_1 \cdots V_n$; drawn from the bag the mean is $\mathbb{E}[V_k]^n$ (1.0004696 a day) and the middle $e^{n\mu}$ ($\mu = 0.000401$), 0.017 a year apart, half the variance 0.0344 of the factor; every real stretch against the bag's bell curve: behind savings in 20.8% of years against 34%, 24.1% of five years against 18%, none from 3,569 days (the worst 14-year stretch, 1997 to 2011, 0.7% behind), but 34 years hold two such stretches; GDP in about 307 (US) and 320 (world) years; 9.2 against savings the market is Part 1's coin with the stake $fs$: $g(N_n) = (1+fs)^{N_n}(1-fs)^{n-N_n}$, $c(fs)$ 50.79% at 270% against $p$ = 51.58%, brink 540%, ahead after ten years 0.90 at 100% and 0.79 at 270%; 9.3 the past's stake is off by $1/(0.1856\sqrt n) \approx 539\%/\sqrt n$, at or below 0% or past 540% with $2\Phi(-0.502\sqrt n)$, and costs $1/(2n)$ a year (a closed box), so with fewer than ten years the holder wins on average; 9.4 at a true edge of 3% the believer's chance → 0, the half-believer's and the holder's → 1, slowly (0.31 / 0.59 / 0.66 after 34 years); 9.5 the look-back from a week to all the days: best at 23 days, the month within 0.002, all the days −3.027; the edge stays $18.56\sqrt{252/n}$ points off (86 years for 2 points); 9.6 the follower's lead 0.0137 a year against a luck of 0.137, all real stretches ahead from 5,959 days but they overlap, drawn pasts 77% at 30 years; 9.7 every stake from 100% to about 430% beats the holder in the end, 95% sure after 106 years at 265% and 33 at 132.5%, Kelly's dollar past the world's GDP in about 215 years; 9.8 a bullet and an $N_n$ row. Checks: `check_nlab.mjs` rebuilds every Part 9 lab table from the CSV in JavaScript (stretches, the moved bag, the look-back penalties with two-pass variances for short windows, the follower, the stake grid) and redraws the pasts with another seed; `part9_prose.py` recomputes every new number with pandas and scipy. Pitfalls: logs at four decimals moved a three-figure money (×0.651 for ×0.652), so the tables carry six; the drawn pasts' decimals were seed noise (±0.7 points at 20,000 draws), so 200,000 draws and whole percents; $18.6\sqrt{252/n}$ didn't round-trip to 131.8 and 64.3, $18.56$ does; the drag is half the variance of $V_k$ (0.0344), not of $\log V_k$ (0.0345); the stake grid must match the slider's 2.5% steps (132.5% had read the 135% row); "after 307 years" for a crossing at 307.25 became "in about" | done |
| 10 | $n$ counts years (bets on 10.2), and every money is a function of counts: 10.1 the bag of the 18 Januaries, $Z_n = O_1 \cdots O_n$, $\mathbb{E}[Z_n] = 1.75^n$, $P(Z_n > 0) = P(N_n = n) = (13/18)^n$, so the middle holds \$0 from year 3, and the mean passes the world's GDP after 58 years when $6.4 \times 10^{-9}$ hold anything (about 50 of 8 billion, each more than $10^{22}$ dollars); stocks' middle $e^{0.1047n}$; 10.2 the long shot $p = 0.1$, $o = 100$ with $g(h) = (1+(o-1)f)^h(1-f)^{n-h}$, 9% against 50% (the 50% mean passes the world's GDP after 20 bets while its middle holds under a cent), no win yet $q^n$; 10.3 $f$ in options and $5f$ in stocks are the same $g$, the brink about 39% (195% in stocks), no edge gives $\mu = \frac12\log(1-f^2)$; 10.4 the seller holds $5n - 15N_n$, a sum, ahead when $N_n < n/3$, and a price $a/2$ pays for a move of $a$; 10.5 three multinomial counts, the quotient of stocks over options gains 0.0013 ± 0.052 a year, 95% only from 4,168 years (an exact double sum), the mean past the world's GDP at 2,608; 10.6 a mistake costs $e^{-n\Delta\mu}$, the old bag 0.0378 ± 0.125 (96 in 100 see it in 34 years), the wilder 0.0154 ± 0.171 (70 in 100); 10.7 the believer's log lead 0.07495 ± 0.322, ×3.85 after 18 years (what happened), 95% after about 50 years, April 334, a deep year $1 - (17/18)^n$; 10.8 a sixth bullet and four letter rows. Every section has a "Who decides what" paragraph, and the letters column holds symbols only. Checks: `check_nlab.mjs` rebuilds JAN10 from the CSV, WILDER10 from the days and GAMES10 from leaps.json, and brute-forces every chance; `part10_prose.py` recomputes every new number with scipy (1,069 checks in all). Pitfalls: printed numbers that didn't round-trip, all fixed: $e^{0.075 \times 18} = 3.857$ against the true ×3.85 (now 0.07495), April's 0.023 and 0.26 gave 346 years, not 334 (now 0.0234 and 0.260), \$25.37/\$6.58 = 3.856 (dropped), $0.96^{14} = 0.565$ called "about 57 cents" (56.5: now "a little more than half"), and 68% from a cost printed 0.0116, which gives 67.4% (now "about two thirds"); $5.5^{19}$ is \$116.6 trillion, so "after 20 bets" rests on the \$117 trillion yardstick; 10.4's `WILD10` clashed with 10.6's table (now `WILDER10`); 10.1 wrote $\Pr$, every other page $P$ | done |

## The notation pass: one scheme, the general case first

Ravi, 2026-12-21, during Part 9's second pass: "After can you go and make the variable symbols chosen
consistent. N_n is really a function of N(\vec(H)). Also I'd like to cover the general case with K
classes, C_1 to C_K, with probs p_1 to p_K, odds o_1 to o_K and fractions f_1 to f_K, then that these
change over bet to bet too (a time variable). Using function notation, with what is given and fixed,
maybe with g(f; p) type notation would be good. Take your time and make this clear and consistent
through the posts and the random variable page."

The rules of "Words the series has fixed" stay: a capital Latin letter is random, a Greek letter fixed,
a bar an average over plays, a star the best, a hat an estimate, a small letter a known value. Two
rules are new: **an arrow is a list**, and **a function shows its arguments: what varies before the
semicolon, and what is held fixed after it.** So $g_n(h; f)$ takes the count $h$ that chance fills in, with
the stake $f$ fixed before the game, and $\mu(f; p)$ takes the stake $f$ that we try one after another,
with the coin's $p$ fixed. (The first draft said "what you choose before, what is given after"; that
fails for $g_n(h; f)$, where you choose $f$ and it stands after.)

### The scheme

| What | General case: $K$ classes, bet $k$ | The coin (Part 1) |
|---|---|---|
| the classes | $C_1, \dots, C_K$: the ways bet $k$ can end (horses, heads or tails, up or down) | $C_1$ = heads, $C_2$ = tails |
| the chances, given | $p_{k,i}$ = chance that bet $k$ ends in $C_i$; $\vec p_k = (p_{k,1}, \dots, p_{k,K})$, adding to 1 | $p_{k,1} = p_k$, $p_{k,2} = q_k$; one coin: $p$, $q$ |
| the odds, given | $o_{k,i}$ = what \$1 on $C_i$ brings back if $C_i$ comes, stake included; $\vec o_k$ | $o_{k,1} = o_k$; even money $o = 2$ |
| the stakes, chosen | $f_{k,i}$ = the share of your money on $C_i$; $\vec f_k$; the rest, $1 - \sum_i f_{k,i}$, stays in your pocket | $f_{k,1} = f_k$, $f_{k,2} = 0$ (heads only until Part 5) |
| when nothing changes | drop the $k$: $p_i$, $o_i$, $f_i$, $\vec p$, $\vec o$, $\vec f$ | $p$, $o$, $f$ |
| how bet $k$ ends, random | $H_{k,i}$ = 1 if bet $k$ ends in $C_i$, else 0; $\vec H_k = (H_{k,1}, \dots, H_{k,K})$ has one 1 | $H_k = H_{k,1} \sim \text{Bernoulli}(p_k)$ |
| the record of $n$ bets | $\vec H = (\vec H_1, \dots, \vec H_n)$ | $\vec H = (H_1, \dots, H_n)$ |
| the counts, functions of the record | $N_{n,i} = N_i(\vec H) = H_{1,i} + \cdots + H_{n,i}$, multinomial when nothing changes | $N_n = N(\vec H) = H_1 + \cdots + H_n \sim \text{Binomial}(n, p)$ |
| the factor of bet $k$ | $V_k = v(\vec H_k; \vec f_k, \vec o_k)$, where $v(\vec h; \vec f, \vec o) = 1 - (f_1 + \cdots + f_K) + \sum_i h_i\, o_i f_i$ (the pocket is written out, so that $j$ stays free for a menu bet) | $v(h; f, o) = (1 + (o - 1)f)^h (1 - f)^{1 - h}$ |
| the multiple | $Z_n = S_n/S_0 = V_1 \cdots V_n$; when nothing changes, a function of the counts: $Z_n = g_n(N_{n,1}, \dots, N_{n,K}; \vec f, \vec o) = \prod_i v_i^{N_{n,i}}$, with $v_i = 1 - \sum_j f_j + o_i f_i$ | $Z_n = g_n(N_n; f, o) = (1 + (o-1)f)^{N_n}(1 - f)^{n - N_n}$ |
| its mean | $\mathbb{E}[Z_n] = \prod_k \mathbb{E}[V_k]$, $\mathbb{E}[V_k] = 1 - (f_{k,1} + \cdots + f_{k,K}) + \sum_i p_{k,i}\, o_{k,i} f_{k,i}$ | $[1 + (po - 1)f]^n$; even money $[1 + (p - q)f]^n$ |
| the growth rate, a number | $\mu(\vec f; \vec p, \vec o) = \sum_i p_i \log v_i$; bet $k$: $\mu_k = \mu(\vec f_k; \vec p_k, \vec o_k)$; $\overline{\mu}_n$ the average of $\mu_1, \dots, \mu_n$ | $\mu(f; p, o) = p \log(1 + (o-1)f) + q \log(1 - f)$; even money $\mu(f; p)$ |
| the best | $\vec f^{\,*}(\vec p, \vec o)$, $\mu^*(\vec p, \vec o) = \mu(\vec f^{\,*}; \vec p, \vec o)$ | $f^*(p, o) = (po - 1)/(o - 1)$; even money $f^* = p - q$ |
| other functions of a stake | the share that keeps you level $c(f; o)$, the brink $f_c(p, o)$, the usual move $\sigma(f; p, o)$ | $c(f) = c(f; 2)$, $f_c(p)$ |

So the bridge from the general case to the coin is a substitution ($K = 2$, $f_{k,2} = 0$, nothing changes
with $k$), never a change of letters.

### Two rules for every part (Ravi, 2026-12-21)

- **The letters column holds symbols only.** "In the tables for expressions, let's leave out specific
  values, only the equations in symbols please." A cell of the *In letters* column of a `{#tbl-n}` table
  is an expression and nothing else; the values it takes go in the caption and in the value columns.
  Part 10 is written this way. Parts 1 to 9 still have numbers there (9.1: "with $\mu = 0.000401$",
  "below $-0.0258\sqrt{n}$"); they are fixed in this pass.
- **Say who decides what, and what is a function of what.** "Carefully check the equations, with
  clarity on what can be decided and what is given, when random variables are functions of other
  random variables, Like Z_n is a function of the number of Heads (or Wins)." Every Part 10 section
  has a paragraph **Who decides what.**: you decide $f$ or $\boldsymbol\lambda$; the bet or the world
  gives $p$, $o$ and the prices; chance decides the $H_k$; $N_n = H_1 + \cdots + H_n$ is a function of
  the $H_k$; $Z_n = g(N_n)$ is a function of $N_n$. Every other part gets the same paragraph where a
  page first follows a quantity over $n$.

**A menu of bets.** 10.5 writes $o_{ij}$ for what \$1 in bet $j$ (savings, stocks, options) brings back
in outcome $i$, and $v_i = \sum_j \lambda_j o_{ij}$. In the scheme this is the general case with a
menu: $j$ names a menu bet (decision 3), and when the menu is one bet per class, $o_{ij} = o_i$ if
$j = i$ and 0 otherwise, plus the pocket. Add it to the scheme's table as a row when the pass starts.

### Decisions

1. **$g$ stays the multiple as a function of the counts**, as Ravi introduced it ("g(H_i) = (1+f)^H_i
   (1-f)^(n-H_i)"), and gets its subscript $n$ and its parameters: $g_n(h; f, o)$. His "g(f; p) type
   notation" is read as the style, a function with its fixed arguments after a semicolon, and it lands
   on every function the series has: $g_n(h; f, o)$, $v(\vec h; \vec f, \vec o)$, $\mu(f; p, o)$,
   $c(f; o)$, $f^*(p, o)$, $\sigma(f; p, o)$. Where the odds are even and the page says so once, $o$ may
   be left out: $\mu(f; p)$, $g_n(h; f)$.
2. **Arrows for lists, everywhere.** Ravi wrote $\vec H$; the split of Part 8 and Part 10, bold $\boldsymbol\lambda$
   until now, becomes $\vec\lambda$, so there is one sign for a list.
3. **$k$ counts bets, $i$ names a class, $j$ a menu bet.** $K$ is the number of classes. Part 9's
   $C_k$ (a toss of the coin that looks like the market) becomes $H_k$, as on Part 1, since $C_i$ now
   names a class.
4. **Part 8's horses and races** are the general case with $K = 3$ and nothing changing: $N_{n,i}$
   stays, $\lambda_i$ is $f_i$ with $\sum_i f_i = 1$ (no pocket money), and $Z_n = \prod_i (\lambda_i o_i)^{N_{n,i}}$
   is $g_n(N_{n,1}, N_{n,2}, N_{n,3}; \vec\lambda, \vec o)$.
5. **Where the general case is first said.** Page 1.1 (`#heads`) gets the general case in one short
   box after the coin ("Many classes, and bets that change"), with the table above, so that every
   later part can point to it. Part 2.3 (bets that change), 5.x (tails too) and 8.1 (horses) then use
   it in its letters.

### Steps

1. Page 1.1: the box, $\vec H$, $N(\vec H)$, $g_n(h; f)$, $\mu(f; p)$; its checks and lab tiles.
2. Every other page in reading order: grep its symbols, convert, re-run its `partN_prose.py` (many
   checked sentences carry the notation), render.
3. `_rv-table.qmd`, `rv_tables.py write` and the variables page, rendered once.
4. The nkit tile labels and notes that print a function ("μ(f)", "g(N_n)").
5. A reader agent reads Parts 1 and 2 in the new letters before the rest is converted.

### Conventions settled on Part 1 (2026-12-21)

- A function is written in full where it is defined and in every formula: $\mu(f; p)$, $\sigma(f; p)$,
  $g_n(h; f)$, and with numbers $\mu(0.1; 0.7)$, $g_{100}(60; 0.1)$. A best or a brink is a function of the coin
  where it is defined, $f^*(p) = p - q$, $f_c(p)$, $\mu^* = \mu(f^*; p)$, and then "$f^*$ for short", since it
  has nothing left that varies. $c(f)$ keeps its one argument at even money.
- The general case is a closed box on 1.1, `#general-case`, with `@tbl-general`; the pocket is
  $1 - (f_{k,1} + \cdots + f_{k,K})$. Later parts link to it instead of restating it.
- Widget labels follow: "μ(f; p)", "σ(f; p)√n", "Nₙ", "Zₙ = gₙ(Nₙ; f)" (Unicode subscripts, not "N_n").
  `playlab.js` takes `spec.growthName`, default "μ(f; p)"; give the labs at other odds "μ(f; p, o)" in Part 2.
- `part1_prose.py` now fails on any old form left on a Part 1 page (`\mu(f)`, `g(N_n)`, `\mu(0.1)`) and on a
  decimal in a `tbl-n` letters cell. Give every part's checker the same two guards.

### Conventions settled on Part 2 (2026-12-21)

- At any odds: $\mu(f; p, o)$, $g_n(h; f, o)$, $f^*(p, o)$, $f_c(p, o)$, $\sigma(f; p, o)$; at toss $k$ the same
  functions with the bet's numbers put in, $\mu_k = \mu(f_k; p_k, o_k)$, $f_k^* = f^*(p_k, o_k)$. $\mu(f; p, 2)$ is
  Part 1's $\mu(f; p)$, and 2.1 says once that the 2 is left out at even money.
- **The cut is $\gamma$**, not $c$: Part 2.2 had both the cut $c$ and the share of wins $c$ that keeps you level,
  on one page. The level share is $c(f; o)$ (it does not depend on the coin), and 2.1's share that reaches the mean
  is $d(f; p, o)$ (it does). The 3D scene's slider, the play lab's control and `steps-part2.json` say "γ".
- Kelly's money is the same function at Kelly's stake, $g_n(h; f^*)$, never a second letter $g^*$ (Part 3 on).
- `make render-post` can fail once for no reason that a second run shows (2.3 on 2026-12-21: exit 2, then a
  clean render). page.sh's logs are overwritten by the next page, so re-render the page alone to see why.

### What a stake changes (Ravi, 2026-12-21)

"Also can you make the part on median and mean having different distributions, and they are affected
differently when optimizing by changing f. Also that the underlying distribution of the events doesn't
change." Then: "Might be good to show how the number of wins distribution is fixed, but the distribution
of from Z_n = S_n/S_0, changes depending on how we fraction or kelly bet." Page 1.3 has a new section,
`#stake-not-coin`, between the coin lab and the n section:

1. `@tbl-stakes`: five tosses, one row of chances $\operatorname{binom}(5, h, 0.6)$ that never changes, and one
   row of values of $Z_5$ per stake (half Kelly, Kelly, twice Kelly, all in). Each row is a distribution of
   $Z_5$: same chances, new values. The middle reads the column $h = 3$ (1.08, 1.11, 0.99, 0); the mean
   reads every column (1.10, 1.22, 1.47, 2.49). Chances are printed to four decimals so that the printed
   cells give the printed mean (0.078 × 32 gave 2.50).
2. $P(Z_n = g_n(h; f)) = P(N_n = h) = \operatorname{binom}(n, h, p)$ for $0 < f < 1$; the middle is $g_n(m; f)$ with
   $m$ the middle count, whose top is at $f = 2m/n - 1$ ($= p - q$ when $m = np$); the mean is
   $[1 + (p - q)f]^n$, rising to $f = 1$.
3. **The coin of the mean** of your multiple: $\operatorname{binom}(n,h,p)\,g_n(h;f)/\mathbb{E}[Z_n] =
   \operatorname{binom}(n, h, t)$ with $t = p(1+f)/[1 + (p-q)f]$ (64.7% at 10%, 69.2% at 20%, 77.8% at 40%).
   Part 3 (`favorable-games-fatou`) already has a *coin of the mean* for the ratio to Kelly, $(1 + f)/2$: when Part 3 is converted,
   call that one the coin of the ratio's mean and point back to 1.3. The gamblers who hold half the mean:
   65+ heads, 18% of the crowd after 100 tosses at 10%; 647+, 0.13% after 1,000.
4. `widgets/countlab.js` (`countLab()`), numbers in `nkit.js` (`countView`, `countTiles`, `meanCoinOf`,
   `middleAt`, `middleTop`): the bars of $N_n$ (fixed height scale, so they do not move), the coin of the mean
   over them, the distribution of $Z_n$ as one stick per count at its worth with the same heights, and the
   mean and the middle against the stake. `check_nlab.mjs` checks it by brute force, with its own step table.
5. Page 1.5 got an eighth bullet, "A stake changes the values in a row, never the chances". The same
   idea fits Part 2 (odds), Part 5 and Part 8 (the horses: the counts are multinomial and no split moves
   them); say it there in one line and link to `#stake-not-coin`.

### Conventions settled on Parts 3 to 10 (2026-12-21)

- **The level share** is $c(f; o)$ wherever a page names it, $c(f)$ at even money; Part 8's share for the
  stake $2g - 1$ is $c(2g - 1)$, and Part 10's long shot and small world write $c(f; o)$ and $c(f)$ in the
  text, the table and the caption. A caption with numbers writes the function with numbers:
  $\mu(0.09; 0.1, 100) = 0.1445$ and $c(0.09; 100) = 3.95\%$.
- **Order or count.** Every "Who decides what" says whether the quantity is a function of $N_n$ alone or of
  the whole record $\vec H$. Of the record: Part 4's quitter, lead at some time, climbs and trader; Part 5's
  sitter-out and slow gambler; every race of Part 6 ($T(x)$, the overshoot); Part 7's best strategy away from
  a stepping stone; the real stretches of 8.3, 9.1 and 9.6 and the look-backs of 9.5. Of $N_n$ alone: the
  helper, the splitter, the learner, the list, Kelly in every part, a stepping stone.
- **A stake moves values, not chances.** The line of 1.3's `#stake-not-coin` is said in 5.2 (old 5.4), 8.1, 8.4, 8.6 and
  9.2, each time with a link.
- **Part 8.** $Z_n = g_n(N_{n,1}, N_{n,2}, N_{n,3}; \vec\lambda, \vec o)$, $\mu(\vec\lambda; \vec p, \vec o)$; the
  horses are the general case with $K = 3$ and no pocket. The model's chance $g$ stays; 8.2 and 8.7 say once
  that the function $g_n$ always carries its $n$. 8.4's growth rate is $\mu(2g - 1; p)$. 8.6 names the full
  bet's factors $v_1, v_2, v_3$ and writes $\mu(\theta; \vec p)$. 8.3 writes $\overline{w}$ and $s$ for the
  average step of all 27,263 bets and its standard deviation.
- **Part 9.** $C_k$ is gone: the coin's toss is $H_k$ and its move $s(2H_k - 1)$. 9.1's gain over savings is
  $\overline{a}$, $s_a$ ($a$ for *ahead*); 9.2's money over savings is $g_n(N_n; fs)$ with $\mu(fs; p)$; 9.3's
  letters use $s\sqrt{252}$, $252\,\overline{y}$ and "top"; 9.4 and 9.6 define a gambler's $\mu$ and $\sigma$ per
  year in the caption.
- **Part 10.** $\vec\lambda$ replaces the bold $\boldsymbol\lambda$. $o$ without subscripts is the whole menu
  of the $o_{ij}$, so the growth rate is $\mu(\vec\lambda; \vec p, o)$; a menu with one bet per outcome is the
  general case of 1.1, and 10.5 and 10.8 say so. 10.1's "Three kinds of things meet here" carries the
  bold label. 10.7's bag of 18 slips is the general case with $K = 18$: the lead depends on how many times
  each slip comes out, $N_{n,1}, \ldots, N_{n,18}$, and the deep years are the count of 2018's slip.
- **Press-play pages** carry no "Who decides what"; their parts' pages do.
- **Batches.** A render batch in the background is stopped after 30 minutes unless it is given a longer
  timeout, and an idle Mac sleeps under it (the-helper hung for an hour on 2026-12-21). Start every batch
  under `caffeinate -i -s` with a two-hour timeout. One part per batch keeps a failure easy to place.
- **Wide tables.** The longer function forms pushed press-play-5's `#tbl-rv` 6 px past the main column. A
  long formula cell splits into two math spans at a minus sign, `${n\mu^*}$ ${{} - n\,\mu(f; p)}$`, so it
  can wrap; `rv_tables.py` reads the spans joined. A long exponent cannot wrap at all, so a table writes
  $\exp\bigl(\dots\bigr)$ instead (10.6). A pipe table with long lines takes its column widths from the
  separator's dashes: 8.1's `|:---------|…|---|` left "As n grows" 3/17 of the room. Each batch now measures
  every table for a column under 110 px holding more than 45 characters, a browser step beside the
  `wide` check. A hit inside a collapsed callout has width 0 and is no hit, and neither are the mean,
  variance and SD columns of a `tbl-rv` table, which `_rv-table.qmd` keeps near 100 px by design.

### Letters fixed (2026-12-21)

Ravi: "Fix the letters as you see best and consistent." Four letters meant two things each, and
each clash is settled one way across the posts, the labs, the checkers and the variables page.

- **$z_n$, not $g_n$.** The multiple's function is $z_n(h; f, o)$, so $Z_n = z_n(N_n; f, o)$: the
  small letter of the capital, as $h$ is a value of $N_n$. $g$ stays the model's chance of Part 8. The
  notes above still write $g_n$ where they record what was done before this fix.
- **$\delta$ is the commission.** $c$ stays the level share $c(f; o)$ of the second pass. Every
  commission (the overlap lab, Part 8, Part 11) is $\delta$.
- **$\eta$ is the risk aversion** of Part 7's utilities. $\gamma$ stays the cut of the companion
  posts, with $\beta = 1 + \gamma$.
- Batch L re-rendered the 34 pages, the 3 companions and the variables page; 4.1 failed once
  (render exit 2) and rendered alone afterwards.

### Every random variable as a function of the outcomes (2026-12-21)

Ravi: "V_k and W_k can be expressed as functions of H_k … In the tables, let's not ever have specific
cases of numbers", and "Can we express Z_n, S_n as a function of H_k (k=1,..,n) too."

- **The function of the outcomes.** Every table of random variables writes each variable as a function
  of what chance decides: $H_k$, $H_{k,i}$ or the counts $N_n$, $N_{n,i}$. So
  $V_k = (1 + f)^{H_k}(1 - f)^{1 - H_k} = 1 - f + 2fH_k$, $W_k = \log(1 - f) + H_k \log\frac{1 + f}{1 - f}$
  and $S_n = S_0 (1 + f)^{N_n} (1 - f)^{n - N_n}$. Part 1.1 says that $p_k = p$, $o_k = o$ and
  $f_k = f$ unless a page says otherwise.
- **Letters only** in the tables of random variables and of letters: `rv_tables.py` fails a decimal, a
  percent or a dollar amount in them. The tables "as $n$ grows" and the worked examples keep their
  numbers (my reading; Ravi has not confirmed it).
- **Five columns, not six.** A sixth column for the function made the tables 840 to 1001 px wide in the
  799 px column. The function now sits under the variable's name, after a `<br>`, and the header reads
  "Random variable, as a function of the tosses". A formula wider than its share splits into two maths
  spans at a top-level $=$, $+$ or $\times$, `${V_k = (1 + f)^{H_k}}$ ${{} \times (1 - f)^{1 - H_k}}$`,
  so it can wrap.
- **Measure before rendering.** `checks/rv_fit.py` cuts each table out of its .qmd, runs the pinned
  pandoc on it, drops the HTML into a rendered page, typesets it with that page's MathJax and measures
  it: twenty seconds for every table, against two minutes a page for a render. The budget: the variance
  and SD headers hold their columns at 114 and 118 px, every cell pads 34 px, so the widest formulas of
  the first three columns may add up to about 460 px.
- **Two flukes in batch N.** 8.7's render died at once (quarto globbed `.git/objects` while a git temp
  folder vanished) and rendered alone afterwards. kelly-overlapping-bets measured 1045 px once, when a
  DNS failure kept MathJax from loading and the raw TeX set the widths; its page check passes.

### Part 11: both sides of the market (2026-12-21)

Ravi queued a sequence on "multi-class outcomes, multiple fractions, keeping some in cash, commission,
and also when offered both sides of the market", then said "do a part 11". Many outcomes, money kept
back and the cut already had companion posts; what was new is the exchange, so Part 11 is built on it.

- **Pages.** 11.1 a lay is a back of the other side (Bea at 2.25 is Ana at 1.80; Kelly's lay share
  $1 - p_i o_i^{\text{lay}}$; the long shot laid at 8). 11.2 the band $1/o_i^{\text{lay}} \le p_i \le 1/o_i$,
  never both sides, the commission $\delta$ on winnings ($o_\delta = 1 + (1 - \delta)(o - 1)$). 11.3 the
  football match (back 2.10/3.40/3.80, lay 2.20/3.60/4.00, chances 0.5/0.22/0.28), seven bets, Cover's
  update $\lambda_j \leftarrow \lambda_j \sum_i p_i o_{ij}/v_i$; the best split lays the draw with 20.8% and
  grows at 0.0087 against 0.0045 for backs only. 11.4 press play.
- **Labs.** 11.1 to 11.3 are n-lab specs in `nkit.js`; 11.4 is `PLAY.part11` in `playkit.js`, with
  commission charged on the net win of the match. `check_part11.mjs` runs `check_nlab.mjs` and
  `check_play.mjs`, since Part 11 has no lab file of its own. The chance that both sides are ahead
  at $n = 10{,}000$ is $1 - 1.6 \times 10^{-30}$: `bothAhead113` walks out from the mode of the log
  quotient in both directions, because a one-sided sum cut at the peak lost 30 orders of magnitude.
- **Letters.** $o$ in a lay is the odds of the other side, $o_i^{\text{lay}}/(o_i^{\text{lay}} - 1)$.
  $H_i$ is outcome $i$ in one round (as in Part 8), $H_k$ the layer's win of lay $k$, $H_{k,i}$ outcome
  $i$ in match $k$. $\delta$ is the commission, as fixed in the letters pass.
- **"Part N of 10".** The series-nav shortcode counts the parts from `parts.yml` at render time, so the
  57 pages rendered before Part 11 still say "of 10" until a project render, which reads them from
  the freeze without executing anything. Do that render before the branch merges.
- **After the first render.** 11.3's `tbl-n` was 820 px in a column of 799: the mean is now
  $\bigl(\sum_i p_i v_i\bigr)^n$ in the table, tied to the long form in the bullet above it, and the
  chance splits into two math spans. 11.1's "As $n$ grows" column was squeezed to 104 px; a longer
  separator dash gives it 123. The 11.4 lab spelled the plural of "match" with a bare "s": `playlab.js` adds "s" or "es" only after
  an "s", so `PLAY.part11` sets `roundWords`. The last row of the 11.4 rv table gave its values in
  words, which `rv_tables.py` rejects; it now writes the value and points at the chance above it.
- **`page_steps.py` counts `nLab(`.** It counted `coinLab`, `playLab`, `crowdLab` and `WK.frame`
  only, so no "As $n$ grows" lab on any page was ever photographed by `page.sh`. The browser checks
  of `check_nlab.mjs` covered their numbers; the pictures were missing.

### Review of PR #350, the merge (2026-12-21)

`/code-review high` over the site-wide code (series-nav, `widget-kit/stage.js`, Makefile,
`_quarto.yml`, `.gitignore`). None of its findings breaks a page today. Left for later:

- **`series-link` and paged parts.** `find_part` matches `tonumber(part) == n`, so
  `{{< series-link 2 >}}` finds no entry in a paged series, and 2.10 would land on 2.1. No
  Favorable Games page uses `series-link`. Fix it before one does: match the whole part and
  link its first page.
- **Decimal labels are pages.** A label like 2.5 meant to be an interlude would now read
  "page 5". No other series uses decimal labels.
- **Ten pages.** YAML reads 9.10 as 9.1, as the note at the top of `parts.yml` says.
- **`.gitignore`.** `!series/favorable-games/data/**` and `cache/**` also re-include
  `.DS_Store`, `__pycache__/`, `.ipynb_checkpoints` and `.env` there. None is tracked.
- **Price data, for Ravi.** `cache/sp500-days.csv.gz` and the served `widgets/sp500-lab.json`
  carry 8,516 daily SPY returns derived from Yahoo prices, and `cache/leaps-bets.csv` rows
  derived from the option data. The raw files stay ignored, but the daily returns rebuild the
  price series up to scale. Is that redistribution under Yahoo's terms? It was public from the
  push of Part 9.

### Published (2026-12-22)

Ravi, 2026-12-22: "The un-drafting is good. SP500 data is fine. Those are fine tables as is."

- **Un-drafted.** `draft: true` is gone from the 65 pages, the four companions and the
  edition; every entry of `parts.yml` reads `status: published`. The three-ways post links to
  Part 1 again, after "about 24,000 times the start".
- **The splice took 55 of the 70 records.** The 11 lab pages and the 4 companions refused it:
  each has prose right after a cell's output, and Quarto drops the blank line there, so
  `freeze_realign.py` cannot place the segment. Any edit to those 15 needs `make render-post`,
  which runs their code. The rehearsal of 2026-12-19 spliced the ten parts as they were before
  the split, not these pages or the companions.
- **Price data.** The daily SPY returns and the LEAPS rows stay as they are (Ravi: "SP500 data
  is fine").
- **Tables with numbers.** The "as $n$ grows" tables and the worked examples keep their numbers;
  only the defining tables (rv tables, letters columns) are letters-only (Ravi: "fine tables as
  is").

## The lighter pass (Ravi, 2026-12-24)

Ravi: "Can you see ways to improve the series … give me a plan. Don't nit-pick." The plan had five
steps: one entrance; advice that agrees with the numbers; one idea per page; let the reader bet;
payoff first. Ravi approved it: the "As the tosses go on" sections may fold, and the home page gets
one row for the whole series. No students are available, so simulated readers take their place.

**Where.** Branch `feat/favorable-games-lighter`, in the worktree `../ml-blog-wt-favorable-games`. One
local commit per step or part. Nothing is pushed until Ravi says so.

- [x] Step 1, one entrance (`a8a12653`): one home-page row, a landing page that opens with the coin, three
      routes with their hours, one plain answer per part (`part-answer` in `parts.yml`)
- [x] Step 2, advice (`4cc038dd`): Part 9's bold lines say what its numbers say
- [x] Steps 3 to 5 on Part 1, the pilot. Open prose 13,600 words, from 17,800. New: the betting game that opens
      1.1 (`betgame.js`, `betkit.js`), and *the ride* on 1.4 with its proof on 4.2 (`favgames/ride.py`): how deep
      the money falls on the way up, and why half of the best stake is so much calmer
- [x] Simulated readers on the pilot, reports in `notes/reviews-2026-12-24/`
- [x] Part 1, version 2, from their findings: six pages. 1.5 `favorable-games-the-ride` is new, with the ride lab
      (`ridelab.js`, `ridekit.js`, `check_ridelab.mjs`)
- [x] Part 2: the shape below on all four pages. New in the open text: 2.1 "what one win pays for" (a win pays for 1.73 losses, so 37
      wins in 100 are enough) and "the edge alone does not tell you how good a bet is"; 2.2 half of the best stake (`#half-the-stake`)
      and the bookmaker's cut (`#the-cut`); 2.4 opens with the recipe in five steps (`#what-to-do`)
- [x] Part 4 is about timing (see "Part 4 is about timing")
- [x] Part 5 in a new order, with one unit for every cost (see "Part 5 prices a coin that you don't know")
- [x] Part 6 ends with a plan for a race (see "Part 6 plans a race")
- [x] Part 7 says when to count tickets and when to bet like Kelly (see "Part 7 has a rule of thumb")
- [x] Part 8 ends with half of the bet (see "Part 8 listens to the Market")
- [x] Part 9 gives five rules for the stock market (see "Part 9 stays on the left side of the hill")
- [x] Part 10 says how much of your money belongs in an option (see "Part 10 turns a price into a move")
- [x] Part 11 bets on both sides and says goodbye (see "Part 11 bets on both sides")
- [x] Part 3 in a new order, and its answer comes first: 3.1 `favorable-games-fair-against-kelly`, 3.2 `favorable-games-big-lead`,
      3.3 `favorable-games-fatou`, 3.4 `favorable-games-no-debt`, 3.5 the lab page (see "Part 3 in its new order")
- [x] The farewell moved from 10.8 to 11.4
- [x] Five fresh readers for Parts 2 to 11, and their findings worked in (see "What the five readers of Parts 2 to 11
      found"). One table of all the letters replaces up to ten links on every page

### The shape of a page now

This replaces "The shape, on every story page" of the second pass.

- **The n section is a closed box:** `::: {#long-run .callout-note collapse="true"}`, titled "The long run: … after
  $n$ tosses". Its first paragraph says what the box holds and ends "You can read on without it." It keeps
  `@tbl-n`, the binomial sums, "Who decides what", the derivations and, if the page has another lab, its `nLab`.
- **The open text keeps one sentence with the limit** where each quantity first appears ("As the game goes on, the
  chance goes to 1").
- **One open lab per page, with three or four short steps.** On a page whose only lab is its `nLab`, the lab stays open.
- **Every box has a name** (`#long-run`, `#general-case`, `#coin-of-the-mean`, `#every-stake`, `#half-stake`), and a link
  to it, or to anything inside it, opens it (`openCallout` in `widget-kit/kit.js`).
- **"What you need" stands on its own.** A letter that an earlier page keeps in a closed box is defined again there,
  because many readers never opened that box.
- **The exercises can be solved from the open text.**
- **A part's last page starts with its answer:** what to do, then the part in five lines, then the table, then the lab.
- `x` is a value of a random variable. On 1.5 and 4.2 it is a share of the starting money that your money may fall to.

### Part 3 in its new order (2026-12-24)

Slugs stay, numbers move: old 3.3 → 3.1, old 3.4 → 3.2, old 3.1 → 3.3, old 3.2 → 3.4. Part 3 is now called "You Against Kelly".

- **3.1 gives the part's answer in its second paragraph** (at most one gambler in ten can hold ten times Kelly's money) and says what
  each page adds. The argument for a fixed number of tosses is complete after 3.2. Pages 3.3 and 3.4 ask whether it still holds
  in the long run, which gives the escape of the mean and Fatou's lemma a reason to be there. 3.4 closes the question.
- **Words:** *ceiling* for the limit on a chance (never "limit", which clashes with $n \to \infty$), *the bound* for $1/r$, and
  *the mean is a budget*: a lead costs its size times its chance.
- **3.5 opens with four questions** for someone who claims to beat Kelly (`#what-to-ask`): lead times chance, what happens the rest
  of the time, mean or middle, how many tried.
- **What a change of order touches:** YAML titles and `order:`, `parts.yml`, the `nLab("N.M")` calls, the keys of `SPECS` in `nkit.js`, the
  map and the rows of `check_nlab.mjs`, `partN_prose.py`, every "Part N.M" in the later posts, the landing page and this file, the
  line at the end of each page and the opening of the next. Then compare the number in each link's text with its slug.
- **The edition's link to "Part 3"** goes to 3.1 now (`favorable-games-fair-against-kelly`). It stands in `edition/index.qmd`, and
  `make edition-downloads` writes `breiman-1961.qmd` and the PDF from that file.

### Part 4 is about timing (2026-12-24)

Slugs and numbers stay. The question of the part is now "What does good timing do for you?", because "fold a tree" and "freeze a
ratio" answered a question that no reader had asked.

- **4.1 is the quitter** ("Quit While You Are Ahead?"): \$1 a toss on a fair coin, stop at \$1 ahead. 92 wins in 100, and nothing on
  average. The tree holds dollars, and the fold is $\frac12(x + s) + \frac12(x - s) = x$. Then the same fold on the ratio to Kelly
  proves what 3.1 promised: the mean is at most 1.
- **4.2 keeps a lead.** New at its end: *once you are down to a share $x$ of Kelly's money, the chance of ever being level again is
  at most $x$* (Ville's inequality in a game that starts now; 4.4 and 4.5 use it).
- **4.3 has the climb lab** (`#climb-lab`), which stood on 4.5, and a section on the last purchase: the trader wins on every climb and
  loses it all in the end, *measured against Kelly*. In dollars both may still grow.
- **4.4 has the whole argument for settling:** two ways not to settle, both with a chance of 0. The first half stood on 4.3.
- **4.5 opens with five points of advice** (`#what-timing-can-do`) and one rule: time your bets by the coin, and not by your luck.
- **Words:** "holds twice as much as Kelly" (never "twice as rich"), *the quitter*, *freeze*, *frozen version*, *rival*, *trader*, *climb*.
- `nkit.js`: `quitterCurve` keeps the chances of those who are not ahead as shares of what is left. Before, the last tile said "0" on
  a good coin with many tosses.

### Part 5 prices a coin that you don't know (2026-12-24)

Slugs stay, numbers move: old 5.4 → 5.2, old 5.5 → 5.3, old 5.6 → 5.4, old 5.2 → 5.5, old 5.3 → 5.6. The part is now called
"When You Don't Know the Coin". Before, two pages of sums and a proof stood between the reader and the splitter, and nobody had
said what the sums were for.

- **One unit for every cost: tosses behind Kelly.** It is the log of the typical gap divided by $\mu^*$ (0.0201 on the 60% coin), so
  "268 tosses behind" means that you hold now about what Kelly held 268 tosses ago. 5.1 defines it (`#costs-add-up`), and every page after it uses it: 30% on
  every toss 268 behind after 1,000 tosses, the splitter never more than 34, the learner 151, a sitter-out one for each miss.
- **5.1 what a small mistake costs.** Five tosses that cost 2.7%, the shortfall as the price of one toss, half the error for a
  quarter of the cost, and the costs add up. The sitter-out is the second half of the story: few mistakes, and still no limit.
- **5.2 the splitter, 5.3 the learner, 5.4 lists.** 5.3's payoff comes first: in a long game, somebody who counts the heads
  beats somebody who knows the coin and stakes ten points too much. 5.4 has a new section on a list that misses the true coin
  (`#not-on-the-list`): leave no large hole in your list.
- **5.5 is where the theorem belongs,** because the reader has now met one gambler whose costs stop and two whose costs do not.
  `#tbl-verdict` applies it to all six. 5.6 answers one question, "can't one very lucky gambler escape?", and puts a number on
  luck: after 10,000 tosses at 30%, at most 1 in 3,000 (`#how-long`).
- **5.7 opens with five points of advice** (`#what-to-do`) and `#tbl-costs`, which prices each of them. "So do not ask how small your
  mistakes are. Ask what they add up to."
- **Words:** *tosses behind*, *costs* for the shortfalls ("your costs add up to"), *sitter-out*, *splitter*, *learner*, *candidates*, *the
  list*, *helper*, *interest*. The typical gap is the gap of the gambler in the middle by gap.
- **Kelly's stake in "What you need"** reads "$f^*(p) = p - q$, or $f^*$ for short". The checkers of Parts 4 to 10 reject "$f^* = p - q$".
- **A check on the checks.** Run the prose checker with the sentences that it matched marked, and list the numbers in the open
  text that no sentence covers. On Part 5 the list held inputs only (stakes, coins, numbers of tosses).

### Part 6 plans a race (2026-12-24)

Slugs, titles and numbers stay. Open prose 11,960 words, from 16,273. The story: how long Kelly takes (6.1), how long everybody else
takes (6.2), whether anybody can be faster (6.3), whether the last four tosses can be saved (6.4 and 6.5), and how to plan a race of
your own (6.6).

- **6.1 counts in zeros** (`#zeros`): every zero on the goal costs 114 tosses on the 60% coin, 460 on the 55% coin and 28 on the 70% coin. Half
  the edge makes a race four times as long. Every race ends, because the goal asks for a smaller and smaller share of heads.
- **6.2 opens with somebody in a hurry.** 30% on every toss takes 945 tosses and not 690, and 10% takes 921, about as late but calm.
  After that the bill, for gamblers who have no steady speed. `#tbl-bill` has a row for 10%.
- **6.3 reads the bill twice:** what is there to win (never ten tosses), and what is there to lose (34 tosses behind means 34 tosses late).
- **6.4 opens with Breiman's own words**, "a moderate faith in the simplicity of things" (p. 66), and with Hayes, who showed in 2011 that
  the guess is wrong. New: `#soon`, the fastest bet is not the one that is most likely to be there soon. It leads to Part 7.
- **6.5 gives its answer first:** wrong here too, by at most 0.13 of a toss. It ends with everybody in one list (`#four-tosses`).
- **6.6 opens with a plan in five points** (`#what-to-do`, `#tbl-plan`). "A larger stake than Kelly's does not get you there sooner. A
  better bet does."
- **Conditions that a scan forced.** For a goal of \$1.25 a stake of 25% beats Kelly (one head is enough), and in the race to
  \$1,000,000 a stake of 19.9% is 0.05 of a toss faster than 20%, because its steps happen to land better. So the text says "in a
  long race" and "no stake *on the slider* beats Kelly's 20%". `check_nlab.mjs` holds the second for all 12 goals.
- **Words:** *the floor*, *the bill*, *overshoot* or "the way past it", *rival*, *the crowd*, *referee*, *threshold rule*, *bet to the goal*,
  *stepping stones*, *two-thirds game*.

### Part 7 has a rule of thumb (2026-12-24)

Slugs, titles and numbers stay. Open prose 12,305 words, from 17,943. The story: your best chance before a deadline (7.1), the bet that
gets it (7.2, where the reader plays), why the coin is not in it (7.3), when the deadline is so far away that Kelly will do (7.4),
the worst start (7.5), and five points of advice (7.6).

- **7.1 opens with a real deadline**, the last flight home: \$999 is as bad as nothing. Its ten-toss, hundred-toss and one-dollar
  numbers stand in the open text (`#more-time`), and the reason why a dollar is enough waits on 7.2 (`#one-dollar`).
- **7.2 has a game of its own:** three tosses, the ladder of stepping stones, eight ticket boxes that fill when the bet owns them
  (`widgets/ticketgame.js`, `ticketkit.js`, `check_ticketgame.mjs`, and `checks/steps-ticketgame.json` with real clicks). Two bold
  lines are new: a stone costs the goal times a fair coin's chance of its allowance, and the tickets that you buy are rare on a
  fair coin and common on yours.
- **7.3 has the height of the triangles in the open text** (`#lower`), and points forward to 10.3 (`#no-coin`): prices that don't ask for your
  chance. Link back from 10.3 when Part 10 is edited.
- **7.4 is new in its second half.** *Kelly who stops at the goal* stands beside *Kelly who plays on* everywhere: with 100 tosses 91.2% and
  76.3%, against 97.8% for the best plan. So most of the difference is in the stopping (`#stop-at-the-goal`). And a rule of thumb
  (`#how-many-tosses`, `#tbl-enough`): from half of the goal, 98 games out of 100 take at most $5/f^{*2}$ tosses with the best plan, $10/f^{*2}$ with
  Kelly who stops, and $20/f^{*2}$ with Kelly who plays on. `check_nlab.mjs` holds it for every coin of the slider and
  `part7_prose.py` for ten coins from 51% to 95%. The remarks on the world's GDP and the 51% table are gone.
- **7.5** keeps Kelly who plays on, as in the paper, and says so. The proof sketch and Breiman's letters are boxes.
- **7.6 opens with five points** (`#what-to-do`): ask first whether it is a real deadline; count tickets if few tosses are left; the coin
  doesn't matter for that; bet like Kelly if many are left; stop at the goal. `#tbl-four-ways` prices four ways to bet.
- **Say "the best plan"**, never "the best strategy", on these pages. Say "Kelly who stops at the goal" and "Kelly who plays on (until
  the bell rings)".
- **`nkit.js`, SPECS["7.4"]** has three curves and new tiles; `stopsLogMiss` runs to 100,000 tosses without losing digits.

### Part 8 listens to the Market (2026-12-24)

Slugs, titles and numbers stay. Open prose 16,143 words, from about 21,300. The story: the best split when you know the chances (8.1), what a
better forecast is worth (8.2), a real test (8.3), right more often and still broke (8.4), how to see it before it costs you
money (8.5), the cure (8.6), and five points of advice (8.7).

- **8.1** keeps the proof in a box (`#the-proof`). Three reasons stand in the open text: pocket money, one more dollar, and the hidden
  coin. The sum in the proof is what 10.2 needs; "moving a dollar" on 10.5 can link to `#one-more-dollar`.
- **8.3** has the Market's program in a box (`#the-market`), and its lab is about bad half-hours that come in clusters (`#clusters`).
- **8.4 has a new middle** (`#how-sure`, `#tbl-how-sure`): right 90% of the time against a Market that says 50%, you may say 99.9% but not
  99.99%. The ten bets come before it and the trees after it. The lab moved there from the end of the page.
- **8.5** defines the Brier penalty in words, as (1 − the chance that it gave to what happened)², and has the $u_k$ form in a footnote. The test
  for luck has two warnings: one group in twenty misses by luck, and a small miss needs a large group.
- **8.6 opens with the coin of Part 1.** Half of the stake of a 60% coin is the stake of a 55% coin, and 55% is halfway to the Market's 50%. So
  to bet half is to average the two forecasts. Then the share is chosen from the past (`#fig-shares`). Three boxes: how to translate
  a forecaster (`#translate`), a Market that takes a cut (`#market-cut`), and the ten bets on and on (`#long-run`).
- **8.7 opens with five points** (`#what-to-do`) and a table of three models with three shares (`#tbl-three-shares`). Its bold line:
  "Bet what you believe, but listen to the Market."
- **Words:** say "give the other side x%", never "leave". "Your share of the full bet" is $\theta$, and "half of the bet" is not "half Kelly" until
  8.6 has shown that the two are the same thing.
- **Not true, so don't write it:** that less than the full bet is always better (half of it earns less with 100 trees, 0.0302 against
  0.0310), or that half of the bet saves every model (ten trees lose at half, too, −0.0187).
- **The GDP comparison** of Part 8 stands on 8.3 (why $10^{367}$ dollars are not a promise), and the lab of 8.6 points to it.

### Part 9 stays on the left side of the hill (2026-12-24)

Slugs, titles and numbers stay. Open prose 15,745 words, from 22,553. The story: the game (9.1), its best stake (9.2), the past
teaches you nearly nothing about the edge (9.3), so bet half (9.4), but a lot about the risk (9.5), so let the stake follow it (9.6),
a fair test (9.7), and five rules (9.8).

- **9.1** asks one new question in the open text: how often do stocks lose to savings (`#stretches`, `#tbl-stretches`)? The bell curve and the
  bag are in the box. Every losing stretch of five years meets one of the two crashes of 2000 to 2009, every one of ten years both.
- **9.3** has the years lab now (`widgets/yearslab.js`, moved from 9.8), and a new section, `#too-short`: with less than about nine years of the past, the
  program's own stake grows more slowly on average than 100%. The numbers of `#tbl-cost` come from
  `runs/sp500_short_pasts.py` (100,000 drawn pasts for each length). The rule 1/(2n) is in the box: it holds from 15 years on, and it is far off for a
  short past, because the program never bets against stocks.
- **9.4** has the ride of the half stake as a table (`#tbl-fall`) and says how long a wrong belief can hide (`#lifetime`). The half-believer is
  the *doubter* here too, as on 9.7.
- **9.5** merges the edge into the table of quiet and wild months, and has one box (`#long-run`) for the penalty's formula.
- **9.6** keeps its accounts in a box (`#accounts`). The years lab stands here again, with the switch that makes you the follower.
- **9.7** ends with two sections of advice (`#left-side`, `#dont-borrow`), and the bank's 60/40 is the last paragraph of the second.
- **9.8 opens with five rules** (`#what-to-do`) and a table of five stakes (`#tbl-four-stakes`): what they grow at if the past was right, and if the
  edge is only 3%. Its two boxes on the data and on the table's rows are closed.
- **The bag of days** is first explained in the open text of 9.2, so a link that means the bag goes to 9.2.
- **Say** "the usual move" and not "the standard deviation" after 9.1, "the extra" of a day, "worst fall". The follower's
  rule makes the ride calmer. Whether it makes you richer, 34 years can't tell.
- **Not true, so don't write it:** that seven years of the past cost $1/14$ a year (that is the rule, and the program's own number is 0.011
  less than the holder), or that wild months have a larger edge (15%, give or take 12).
- **The GDP comparisons stay on the real-data pages.** Ravi asked for them there above all ("Fortunes no one could pay", 2026-12-20). The lighter
  pass had dropped them and put them back: on 9.1 (in the box, under the table that says "grows without limit"), 9.7, 10.1 and 10.7 (all
  three in the open text), and 8.3. The page on 10.7 gives no rate, because exercise 1 asks for it. All money labs still draw the line.
- **One limit in the open text** for every quantity that a page follows, as the plan promised. The last ones went in with the GDP comparisons:
  8.5, 8.6, 9.1, 9.3, 9.6, 10.7 and 11.1.

### Part 10 turns a price into a move (2026-12-24)

Slugs, titles and numbers stay. Open prose 15,747 words, from 22,117. The question of the part: how much of your money belongs in an
option? The rule that ties 10.4, 10.6 and 10.8 together: **the right price is half of the average move**. (Without an edge
$\mathbb{E}[x - 100] = 0$, so $\mathbb{E}[(x - 100)^+] = \mathbb{E}|x - 100|/2$, for every distribution of the end $x$.) So a price of $c$ pays for a move of $2c$.

- **10.2** has the lab with the real options now (it stood on 10.8), under "Eighteen slips are too few to trust the 48%". Its `nLab` is in the box.
- **10.4** reads the price as the Market's forecast (`#the-forecast`), and the seller has an open section (`#the-seller`): the seller keeps the price
  and loses half of the move. Part 11 can lean on that page.
- **10.6** checks the right price by the average move (\$11.13 in the old bag, half of it is \$5.57). The recipe of the wilder bag is a footnote.
- **10.7** ends with "Eighteen years can't tell a good gambler from a lucky one". Its advice went to 10.8.
- **10.8 opens with five rules** (`#what-to-do`) and a table of six splits in the two bags (`#tbl-six-splits`). The table prints growth rates and no
  dollars, because the lab of 10.6 uses the factor 1.47 where the bag has 1.4724.
- **The farewell moved to 11.4**: the ten sentences and "If you want to go on from here".
- **Not true, so don't write it:** that the Market's forecast was too high in the real 18 Januaries. The fund moved \$17.39 on average and the prices
  paid for \$15.98. Also not "buy an option only if it costs no more than its right price": in the old bag the program still buys some
  at \$6.50 and \$7, so write "if it costs much more than its right price, leave it alone".
- **Say** "the move", "half of the move", "right price", "the wilder bag", "the seller", "empty January", "long shot", "the hole".

### Part 11 bets on both sides (2026-12-24)

Slugs, titles and numbers stay. Open prose 8,667 words, from 9,580, although the farewell is new here.

- **11.1 a lay is a bet on the other side.** The derivation starts with a stranger who puts down \$1. New: `#tbl-make-up` counts how many
  won lays make up for a lost one. At a true chance of 10% there are nine won lays for each lost one. Who believes 10%, 7.5% or 5% needs
  7.9, 9.2 or 11.1. So a mistake of 2.5 points about a long shot already turns a good lay into a losing one. The advice: put up half.
- **11.2 the band and the commission.** `#tbl-commission` shows why 5% of the winnings take half of the growth: 70% of the edge is left
  and 74% of the stake, and the growth is their product. The general formulas and the program are in a box (`#the-formulas`), so the
  letter $\delta$ is not in the open text.
- **11.3 has a puzzle now.** Three of the seven bets have an edge, and the best split takes one, the lay of the draw (`#three-edges`). Two
  reasons: the price (`#either-team`), and that a bet counts less if it pays when you have won already (`#already-won`: divide what a dollar
  brings by what you hold there; the back of the home team counts as $1.05/1.08 = 0.97$, a kept dollar as 1). Those are the conditions for
  a best split, without their name. All three bets, each at its own Kelly stake, grow at 0.0061, the lay alone at 0.0087.
- **11.4 opens with five rules** (`#what-to-do`) and `#tbl-half`: Kelly's stake and half of it, if you are right and if you are off by 2.5 points.
- **The farewell** (`#farewell`): eleven sentences, one line to keep ("Work out Kelly's stake, and if you are not sure of your chances, bet
  half of it"), four roads, the closer. The first road is now the companion posts, from `kelly-many-horses` on.
- **The landing page** has a paragraph "Only want the advice?" with a link to the list of rules of every part.
- **Words:** *exchange*, *back* and *lay*, *backer* and *layer*, *liability*, *lay odds*, *the band*, *spread*, *commission*, *prediction market*,
  *Yes* and *No*, "backs only" (not "backs alone").

### Numbers of the ride (60% coin)

| | 10% | 20% | 30% |
|---|---|---|---|
| in 100 tosses, down to half of the most held | 0.43 | 0.99 | 1.00 |
| ever down to half of the start | 0.10 | 0.46 | 0.77 |
| ever down to a tenth of it | 0.0008 | 0.09 | 0.46 |

At the best stake the chance of ever being down to a share $x$ is at most $x$, and at half of it at most $x^3$ (4.2 proves
both). Exact recursion, simulation and the lab agree.

### Working in the worktree

After a change to the callout with `@tbl-rv` on a press-play page: render that page first, then `rv_tables.py write`, then render the
variables page. The script reads the tables from the frozen records.

`favgames` is installed from the main checkout, so set
`PYTHONPATH=series/favorable-games/python:series/favorable-games/checks` for every render and check here.
`checks/run_all.sh` also runs the n labs and the betting game. `checks/page_steps.py` tests every link into a closed box
and measures the page again with all boxes open. The game with real clicks: `checks/steps-betgame.json`.

### What the four readers of the pilot found, and what follows (2026-12-24)

Reports and briefs: `notes/reviews-2026-12-24/`. One read 1.1 to 1.5 in order with the boxes shut, one read 1.4 cold, one only
wanted to use the rule, and one checker tried to break every sentence that compares, ranks or advises. The open text stands on
its own as an argument: every exercise and all seven new problems could be done with the boxes shut. What failed:

1. **1.4 was two pages in one**, and its best advice (half of the best stake) came after the algebra. All three readers said
   so. Part 1 gets six pages: 1.4 keeps growth against luck, the new **1.5 `favorable-games-the-ride`** ("How Deep You Fall, and
   What to Do") has the ride and the four rules, and Press Play is **1.6**, a workbench. Every later page says "Part 1.5" once, for
   the table of letters: change it to 1.6 when that page is edited, and grep at the end.
2. **The lesson on random variables stopped 1.1.** It moves to 1.2, on that page's own example, with the plank redrawn for the
   log factor at two stakes.
3. **"What you need" was a wall of symbols.** At most about 130 words, only what the open text uses, words before letters.
4. **The coin lab came three times.** One open lab a page: the game on 1.1, the coin lab on 1.3, the ride lab on 1.5.
5. **Advice without its conditions.** "Three quarters of the growth" is the growth *rate* (after 500 tosses the middle holds
   ×1,846 at half the stake against ×23,571). "The brink is at twice your edge" holds only near a fair coin. "About a hundred tosses" is our
   coin's number. "Judge a plan by the middle" is not enough: ask also how deep it falls. A stake of 100% has no growth rate.
   *The same wording still stands in Parts 8 and 9*: `log-loss` ("earns three quarters"), `wrong-belief`, `follow-the-risk`, `the-test`,
   `press-play-9`, and in `parts.yml` for 9.4 ("halves the ride"). Fix each when its part is done.
6. **The landing page gave an unsafe rule**: no word that the chances must be known, none on the ride, and an "edge" that is wrong
   at other odds.

**What version 2 of Part 1 did about it.**

- **One question a page.** 1.1 whom to ask (play, the crowd, the gambler in the middle, why good bets can lose). 1.2 one number
  for a stake (logs, then random variable, distribution and mean on that page's own example). 1.3 the hill and its brink. 1.4
  growth against luck and nothing else. 1.5 the ride, half the stake, the four rules. 1.6 the workshop.
- **A pair of a head and a tail costs $f^2$** is the reason for the brink on 1.3, and the billionaire in the café is the reason
  to leave the average on 1.1. The readers liked both best, so they stay in the open text.
- **Open labs:** the game (1.1), the average steps (1.2), the coin lab with the hill (1.3), growth and luck (1.4), the ride (1.5), the
  play lab (1.6). The coin lab without the hill and without the mean is on the landing page only.
- **The lab of the ride** opens with the game of the figure: NumPy's draws, cut to four digits (cut and not rounded, because
  rounding moved a toss across a multiple of 0.01). `part1_prose.py` checks that the two are the same.
- **A fifth reader read version 2 in order** (`sequence-v2.md`): every exercise and every new problem solved, no wrong number.
  Clarity, ease and the wish to go on: 1.1 8/8/8, 1.2 7/5/5, 1.3 8/8/8, 1.4 7/6/7, 1.5 9/8/9 (the old page of the ride and the rules had
  5/4/5). So 1.2 was rewritten once more. What it taught, for the parts still to come:
  1. *A section needs a question that the reader has at that point.* "One toss is enough" came after the answer and asked nothing.
     It is now "Why this average can be trusted": log factors add up, factors multiply.
  2. *A letter that the open text of the next pages does not use belongs in the box.* $V_k$, $W_k$, $S_n$ and $L_n$ moved there.
  3. *The average of a real crowd dies.* 1,000 gamblers who bet everything are probably all broke after 15 tosses. "Grows without
     limit" is true of the mean only, which counts every way that the tosses can land.
  4. *A fall by half says next to nothing about the coin,* because it comes on a good coin and on a bad one. Count the heads.
  5. *The rule before its reason.* 1.4's "4 divided by the square of your edge" stands right after the example, and the reason is a footnote.
- **Say "grows about three quarters as fast"**, and never "keeps three quarters of the growth". Say "in a long game" with the
  brink and with the best stake, and "at even money" with the two ceilings $x$ and $x^3$.

### What the five readers of Parts 2 to 11 found, and what follows (2026-12-24)

Five fresh readers took two parts each (reports `parts-2-3.md` to `parts-10-11.md`, briefs beside them). Every exercise and every
new problem could be solved from the open text, and no printed number was wrong. What failed was the same on every part: a bold
sentence that had lost its condition, and a wall at the end.

- **The table of random variables is closed on the last pages of Parts 2 to 11**
  (`::: {#random-variables .callout-note collapse="true"}`). All five said that the student stops there. The table is
  the same, one click away, and on 1.6 it stays open, because Part 1 teaches how to read it. Its lead-in: "The closed box has a
  table with a row for each. This is where the rows came from:". **Close the box with `:::` after the caption**: on 4.5 it
  was missing, and the closed box swallowed the lab and the end of the page. `reading_time.py` checks the pairs now, and
  `run_all.sh` runs it.
- **One table of all the letters**, `letters/index.qmd`, written by `checks/letters.py` from the eleven `#letters` boxes. Edit a box, then run
  `letters.py write`. Every page of Parts 2 to 11 links to it once, in place of up to ten links. A row of a box must
  stand on its own ("their average" means nothing in a table sorted by letter), and no two parts may have the same row.
- **Every claim carries its condition:** "on average" with every "nobody is faster than Kelly", "in a very long game" with
  "Kelly nearly keeps up", "far enough above the best stake" with "even a good bet makes you poorer", "where one year in
  five is quiet" with the small world of 10.5, "would have" with the start in 2000. When a conclusion changes, grep the subtitle, the
  description, `parts.yml`, `part-answer`, the landing page, the three sentences, the part's last page and the farewell.
- **A lab shows something that the text has not printed.** Steps that only repeat a number of the text are gone.
- **What moved or is new:** 6.5 reordered. 7.4 has the rule of thumb first, and three ways to bet in the closed box
  `#three-rules`. The lab of 7.6 makes Breiman's bet. 8.5 has the Brier score in the closed box `#brier`. 9.3 has a second row for a
  true edge of 6% (`runs/sp500_short_pasts.py`): the program needs about nine years if the edge is 9.3%, and about fifty if it is 6%.
  9.5's lab compares a look-back's penalty with the month's. 9.7 gives its answer before the section on patience. 10.6 answers "why
  not sell the option?" and says at which wildness its two mistakes change places. 11.2 has the prediction market in a
  closed box. 11.4 has the four roads before the farewell.
- **Hours:** the open prose of all 66 pages is 134,000 words, 11.2 hours at 200 words a minute, about ten minutes a page
  (6 to 15). The published version, counted the same way, has 187,000 words, 15.6 hours. The route "use the rule" is
  15 pages and 2.9 hours.

### One toss has no number (Ravi, 2026-12-24)

Ravi: "Z and V could be explained a bit more. V_k can become V if there's no k dependence."

- **The rule.** Every toss is the same bet, so one toss is like another, and a letter without a number stands for any one of
  them: $H$, $V$, $W = \log V$, and also $D$, $Q$, $B$, $Y$, $O$ and $H_i$. The number comes back in two cases. A formula has to
  tell the tosses apart ($N_n = H_1 + \cdots + H_n$, $Z_n = V_1 V_2 \cdots V_n$, sums, records, paths). Or the bet itself changes ($p_k$,
  $o_k$, $f_k$, $V_k$). This replaces "never drop an index" of the notation pass.
- **What keeps its $k$ on purpose.** 2.3 and the last row of 2.4, where the bets change. 5.1, 5.5, 7.4 and 9.6. $U_k$. The box of
  the general case on 1.1. "Let $H_k$ be 1 if year $k$ …; $N_n$ counts them" on 10.2, 10.3, 10.4 and 10.7. The definitions of a
  sum on 4.1 to 4.3, 4.5, 6.1 to 6.3 and 7.6. All of `gamblers-fortune-three-ways`, where the bets change.
- **The words, the same on every page.** $V$ is "the factor of a toss, the number by which it multiplies your money". $Z_n$ is
  "your multiple, what every dollar that you started with has become after $n$ tosses". $S_n = S_0 Z_n$ is "your fortune, the money
  that you hold". The example is a stake of 20% and heads, tails, heads: $1.2 \times 0.8 \times 1.2 = 1.152$, and \$25 become \$28.80.
- **Where they are taught.** 1.1 has the anchors `#factor` and `#multiple` in the box `#long-run`. 1.2 has them in `@tbl-names`, next
  to the columns of a real game. 1.6 explains them again in front of the table, which has eight rows now: $Z_n$ got its own.
- **Two letters that could collide.** Breiman's bare $W$ is a fixed number, our $\mu^*$. 5.5, 6.3 and the letters of 5.7 and 6.6
  say so. And the small number beside $H$ counts tosses in most of the series, but outcomes in 8.7, 11.3 and
  `kelly-many-horses` ($H_i$). Those pages say what it counts.
- **The lab** (`widgets/playkit.js`) has the same labels. Its last row in Part 1 is $S_n = Z_n$, because everybody starts with \$1.

### A button that did nothing (2026-12-24)

*One step* of the play lab did nothing while Play moved the tosses, which is how all fifteen labs open. Ten pages tell the reader
to press it first. The line was `midSweep = playVar !== "n" && !advance(1)`: when the first half is false, `advance` never runs.
It was wrong from the first version of the lab, and it was live from 2026-12-22. No check saw it, because the checks in node and
`steps-play.json` called `fgPlay.advance` and never the button.

`checks/controls.js` is now the last step of `page_steps.py`, which loads the page again for it. It opens every box, presses every
button, takes every choice and moves every slider of every lab. It names the ones that change nothing, and the ones that were
switched off all the time. It fails on the old file and passes on the new one. A new kind of control needs nothing special, as
long as it sits in a `.widget-container`. A control that may rightly change nothing goes into its list `QUIET`. One gap is left:
the buttons are pressed one after the other, so only the first button of a lab finds it as the page opens it. *One step* has its
own test in `steps-play.json`.

### What the review of PR #352 found in the labs (2026-12-24)

Nine findings, all on the code, and two of them important. Both were in labs. Both came with the branch of this PR, so no reader
ever saw them.

- **Part 7: the best plan stopped betting.** After a tail it could hold \$499.99999999999994. That buys no ticket for \$1,000 with
  one toss to go, so the plan bet nothing. From \$550 with two tosses it won 36 of 100 games, next to a tile that promised 60. It
  happened from 17 of the 165 starts and deadlines. `cents()` in `favkit.js` now rounds each bet of the plan, as the ticket game
  always did. `check_play.mjs` plays the plan from every start, with every deadline, on four coins, and compares its chance with
  `bestChance`.
- **5.5 on a fair coin.** The tile *The same in tosses* said "grows without limit, by about 0". Now it says "Kelly does not play
  this coin", as on 5.1, 5.2 and 5.3. `check_nlab.mjs` asks this of every tile that turns a gap into tosses.
- **The lesson.** Both numbers were right on the setting in which the lab opens, and wrong elsewhere. A check of a lab has to go
  over the whole range of its controls.

## The Fable round (2026-12-24)

Ravi, 14:17: "use a Fable 5.2 max agent to improve the hell out of the series until the Fable tokens are exhausted … ship to
live site in the next 8 hours at most." The rule of the round: a change counts if a reader feels it. Everything is live by
22:15, or is left on its branch and named.

**Slice 5, page 5.4 (2026-12-25), has its notes in a file of its own:** `notes/fable-round-slice-5-page-5.4.md`, with
PR #365. PR #364 changed the end of this section and "Now" at the same time, so the notes are not there, and "Now" does
not know about #365.

**How the list was made.** I read the landing page, 1.1 and 1.6 as a reader sees them, with their labs. The entrance reads
well now (five readers gave 1.1 8/8/8), so it is last on the list. What is missing is what Ravi asked for on 2026-12-20 and
never got, the "third job". After that, the pages with the lowest scores of the five fresh readers, which nobody has
measured again. The slices, by what a reader gains for an hour of work:

- [x] **1. The distribution explorer** (the third job, first half). Branch `feat/favorable-games-explorer`. Pick a random
      variable ($H$, $N_n$, $V$, $W$, $\overline{W}_n$, $L_n$, $Z_n$, $S_n$), set $n$, $p$, $o$ and $f$ with buttons, and see its
      whole distribution with mean, median, mode, support, quartiles, variance, SD, coefficient of variation, skewness and
      kurtosis, each with its formula in letters. It stands on the variables page, and 1.6, 2.4 and the landing page link to it.
- [x] **2. Count the heads** (the third job, second half), PR #360: how do I notice that my chances are wrong? The test is already in
      the series, in three pieces. If your chance is right, you are the Kelly gambler. The learner of 5.3 holds
      $1/((n+1)\operatorname{binom}(n, h, p))$ times your money after $h$ heads in $n$ tosses. And nobody has more than a 1 in 20
      chance of ever holding 20 times Kelly's money (4.2). So stop believing $p$ when the learner is 20 times ahead. A new
      page outside the numbers, with a lab, and the "count the heads" of 1.5 links to it.
- [ ] **3. The three hardest pages, measured again and made lighter:** 7.5 (6/5/5), 10.8 (6/5/6), 5.4 (6/5/7). Fresh readers
      before and after. **7.5 is done** (PR #362, merged as `ea1b6e0e`, "Slice 3" below). **10.8 is done** (PR #364,
      "Slice 4" below). For 5.4 a fresh reader of the page as on `main` gave 6/5/6 (`fable-5.4-before.md`, with the three
      places that need work most); its round belongs on `feat/favorable-games-lighter-5-4`, cut from `origin/main`.
      Slice 2 added no counted word, and 7.5 gave 15 back.
- [ ] **4. The next group, the same way,** as far as the clock allows: 1.2, 2.4, 3.5, 5.3, 8.5, 10.6, 11.3 (all 7/5/x).
- [ ] **5. One picture at a glance** on each page whose open text has none (count them first).
- [ ] **6. The entrance,** only if a fresh reader finds a stumble on the landing page, 1.1 or 1.2.

### Slice 1: the distribution lab

- **Where.** `variables/index.qmd`, the section "See one random variable whole" (`#whole-distribution`), at the end of the
  page's head and before the tables. The page is written by `checks/rv_tables.py write`, so the section's text is in that
  script's `HEAD`. Never edit the page by hand.
- **Files.** `widgets/distkit.js` is the model, `distlab.js` the drawing, `check_distlab.mjs` the check. The check goes
  over all 15,680 settings of the buttons (8 variables, 10 numbers of tosses, 7 coins, 4 odds, 7 stakes): a plain count
  for games of up to 20 tosses, sums in logs for money, and every number and comparing sentence of the five steps.
  `checks/run_all.sh` runs it.
- **Money is drawn on a log scale, and there is no switch to a plain one.** On a plain scale the picture of $Z_{100}$ is one
  bar at the left edge. What shows the lopsided money is the mean far to the right of the median, the row "the chance of
  the mean or more", the skewness and the kurtosis.
- **A sentence that the picture contradicted.** The first draft of step 2 said that a click on $L_n$ turns "the lopsided
  fortune" into "a bell". The bars do not move at all, because $Z_n$ is on a log scale already. What moves is the mean.
  The step now says that, and the check holds it: the same bars, the same chances.
- **A sentence that was true only on part of the buttons.** "The longer the game, the less the mean says about your own
  game." The chance of the mean or more does not fall from every $n$ to the next: with few tosses it jumps about (0.34
  after 5 tosses, 0.42 after 20). From 20 tosses on it falls. The step now compares 100 tosses with 1,000, and the check
  holds the fall from 20 on.
- **Words.** The 66 pages have 134,685 words, one fewer than before. The two link sentences on 1.6 and 2.4 are paid for on
  those pages. The variables page is outside the count; its new section has about 540 words.
- **`checks/page_steps.py` takes a page that is no post,** named by its folder: `page_steps.py series/favorable-games/variables`.
  The address for `page_shots.sh` is then `http://localhost:8766/series/favorable-games/variables/`.

### Slice 2: Count the Heads

- **Where.** `count-the-heads/index.qmd`, a page outside the numbers, like the variables page. The words "count the heads"
  on 1.5 link to it, and so do the closed box `#exact-gap` on 5.3 and a paragraph on the landing page. Its lab is
  `widgets/headslab.js` on `headskit.js`. `check_headslab.mjs` holds the model over all 54 settings and every number and
  comparing sentence of the page. `checks/heads_page.py` runs the page's Python block. `run_all.sh` runs both.
- **The letters of the page.** $g$ is the chance of heads that you believe in, and $p$ is the coin's chance in truth, as
  in Part 8, where $g$ is the chance that a forecaster names. In the box on 5.3 the letter $g$ is the learner's guess; the
  page says so at its link, and writes the learner's guess as the fraction $(h + 1)/(n + 2)$, without a letter.
- **The rule has a condition, and the first draft lost it.** "If the learner ever holds 20 times your money, stop
  believing your number" is right only when "your money" is the money of Kelly's full stake for $g$. The page also sends
  an unsure reader to half of that stake. A gambler who is right about the 60% coin and stakes 10% sees the learner hold
  20 times their own money in 52 games in 100 within 1,000 tosses. The review found it. The page now says it under the
  rule, with that number, and the subtitle, the three sentences and the limits carry the condition.
- **Sentences that are not true, so don't write them.** "The rule of two standard deviations stops 5 games in 100": only
  for one look after a number of tosses that was fixed before the game. Looked at after every toss it stops 34 in 100
  within 100 tosses and 50 in 100 within 1,000, on the coin that you believe in. "The test is the same whatever you
  stake": the arithmetic is, but the comparison is with a gambler on paper who stakes the whole of Kelly's stake.
  "A small mistake costs little": on a 55% coin a stake of 20% is twice Kelly's, and the gambler in the middle no
  longer grows.
- **A step that the picture contradicted.** Step 4 said that a small mistake is hard to see, while the reader's own game,
  the green line, was the first of the hundred to be stopped (toss 19; the next at toss 45). The step now names it.
- **None of it is Breiman's.** The page says so, and cites Ville 1939 and Shafer 2021 ("testing by betting").
- **Words.** The page is outside the count of `reading_time.py`, like the variables page. Its open text has about 1,700
  words. The link on 1.5 adds no word, and the sentence on 5.3 is in a closed box.
- **In the browser.** `page_steps.py series/favorable-games/count-the-heads` makes the generic steps. The page's own four
  steps were pressed on the real buttons, from the opening state, in light and dark.

### Slice 3: page 7.5, lighter

- **Where.** `posts/favorable-games-last-theorem/`, PR #362, branch `feat/favorable-games-lighter-7-5`. Only the page and
  `checks/part7_prose.py` changed. The address, the anchors, the table, the lab and the three sentences are as they were.
- **Measured, with one brief and the same four new problems each time** (clarity, ease, wish to go on, out of 10). The
  five readers of the morning: 6/5/5. One fresh reader of the page as on `main` tonight: 6/6/7. After the first round:
  7/6/7. After the third: 7/6/7, and no wrong number found. After the fourth, the final state: 7/6/7 again. The brief and the
  reports are in `notes/reviews-2026-12-24/`: `_brief-fable-7.5.md` and `fable-7.5-*.md`. `checks/mk_review.py` builds a
  reader's page from the frozen record.
- **What the readers named, and what was done.**
  1. The reader of `main` would have stopped at "Kelly buys a little of every ticket … 123 times as much money". That
     paragraph is word for word in the closed box `#why-so-close` now.
  2. Their first stumble was the paragraph with three tosses. The page now opens with that game worked out: a ticket costs
     \$125, \$500 buy four, the best chance is 64.8% and Kelly's is 0. So the reader sees a worst start before the theorem
     uses the word.
  3. The second reader stopped at "a hundred times as much money", which came from nowhere. The third round answered
     with a mechanism ("a third of the chance means a third of the money"), and the third reader stopped there: the open
     text can't carry it, because the start is another one in every row. The fourth round gives facts that a calculator
     checks. 40 tails leave Kelly with $28.44 \times 1.2^{60} \times 0.8^{40} \approx 213$ dollars, 4.7 times too little;
     three tails less are not enough ($1.5^3 \approx 3.4$), four are. In the next two rows Kelly needs 13 and 41 times as
     much, and seven and ten tails are enough (17 and 58 times). The mechanism stays in the closed box. **It did not move the
     scores.** The fourth reader gave 7/6/7 as well and named the same paragraph, with the one on the race after
     it: "a wall of numbers". Prose has now failed three times at this place. The next try is the small table
     that the third reader proposed, in place of the prose: what the usual number of tails leaves Kelly (\$213,
     \$76, \$24), how many times as much the goal is (4.7, 13, 41), and the tails that make up for it (4, 7, 10).
  4. 32% at the hard start against 37 points in the first figure looked like a contradiction. The open text now says that
     the 37 points belong to another start, about \$59. ("Five numbers count there" was cut again: its footnote named four,
     and the fifth was a part of the tickets with 42 tails.) The hard start says why it is hard: its four numbers are
     among the likeliest of all.
  5. `fig-between` is new: three bells, for 100, 1,000 and 10,000 tosses, with the numbers of tails where only the best
     plan wins in amber. Its titles are whole per cents like the table, and its caption says what the eye sees: more
     amber numbers, and a thinner slice. It also says that the titles are exact and the table's column is a bound (30%
     against 32%).
  6. The race of $\log n$ against $1/\sqrt n$ stood before its two reasons and spoke of "the first number" and "the
     second one". It comes after them now and says what each means: about three more numbers for every tenfold, as
     binary search takes one more step for every doubling, and a third of the chance, because $\sqrt{10} \approx 3.2$.
- **What the reviews found.** No wrong number, and three checks that would have let one through; all three are fixed
  in `57689d89`. `c.prose` reads the first match only, so a sentence that moves into a box and is said again in the open
  text is checked once: give each its own words in its own check. A `holds` that computes the right thing pins nothing
  unless the sentence is in it. And the asserts of a figure cell must test the bars and not only the titles: the cell of
  `fig-between` now computes the allowances from the hard start, where they had been typed in. The second review, on
  `57689d89`, found those three closed and one sentence that had lost its condition in the cutting: "another start,
  about \$59, where the argument is the same". At that start four numbers are between the two allowances (38 to 41), and
  $4 \times 8.1\% \approx 32\%$ does not reach the 37 points. The best plan also holds a part of the tickets with 42
  tails, and that fifth number makes the bound 41%. The words "five numbers count" are back, with a check that four are
  too few and five are enough. A cut for the word count must not take a condition with it.
- **Sentences that are not true, so don't write them.** "Each row adds three numbers": the three rows of the table do (4,
  7, 10), but 100,000 tosses have 12, so write "about three". "Kelly needs a hundred times as much money": 123 times is
  the bound for 10,000 tosses, and counted out 41 times are enough. "The worst start is the hard start": with 100 tosses
  the worst start is about \$59 and the hard start is \$28.44. "From \$900 the best chance is 94.9%": a part of a ticket
  wins nothing, so it is 93.6%, the chance from \$875.
- **Words.** 7.5 has 1,865 open words (1,867 before), and the series 134,683 (134,685 before).
- **Open on this page, from the third and the fourth reader** (`fable-7.5-round3.md` and `fable-7.5-round4.md` have
  every place). "Worst start" and "hard start"
  sound alike, and the paragraph on the other starts does not say why \$500, with six numbers in between (44 to 49
  tails, 21% together), is not worse. The closing section gives no number for "near" and "far enough", and the fact that
  a single dollar is enough in 98 games of 100 with 1,000 tosses left is in a footnote. The first figure says 19 points
  for 1,000 tosses and the table "at most 18%"; only a closed box says why. The lab's tile "All of them together, at
  most" is easy to take for the dashed line's value (30.5%), its axis runs from 0 to 1, and the text writes differences
  in "points" and the lab in "%". The cover is the first figure again. On the 51% coin the counts go up by 16 and then
  by 26, which does not look like $\log n$.
- **A second worktree.** From 20:03 Ravi's thread "Preview Draft Posts Locally" landed PR #360 from
  `ml-blog-wt-favorable-games` (a merge of `main` and a project render, on Ravi's "get this shipped"). Two sessions
  can't switch branches in one checkout, so this slice was finished in `../ml-blog-wt-fg-7-5`, with the three
  environments linked in as in the first worktree. It was removed after the merge, and the branch is kept.

### Slice 4: page 10.8, lighter (2026-12-25)

- **Where.** `posts/favorable-games-press-play-10/`, PR #364, branch `feat/favorable-games-lighter-10-8`, cut from
  `origin/main` (`517189ef`) and not stacked. The page, `checks/part10_prose.py` and the page's line in `parts.yml`
  changed, so the landing page is rendered again. The address, the anchors, the table of random variables, the lab and
  its three steps are as they were.
- **One round, by the clock.** The order for the night was one round for a page: the places that the readers named, one
  measurement, and stop there whatever the score is. With one brief and the same four new problems (clarity, ease, wish
  to go on, out of 10): the five readers of the morning 6/5/6; a fresh reader of the page as on `main` 6/4/6; a fresh
  reader of the first commit, `1282f4fe`, 6/5/6. **Nobody has read the final state** (`0ac5ec6b`): what the review and
  that second reader named went in after the measurement. The brief and the reports are in `notes/reviews-2026-12-24/`:
  `_brief-fable-10.8.md`, `fable-10.8-before.md` and `fable-10.8-after.md`.
- **The order now.** The five rules. The table of six splits, with four paragraphs that try the rules on it. The lab,
  with its small world built in dollars and a warning before it. The ending ("Up to now you were the buyer" and the
  closer). Then four closed boxes for looking things up: Part 10 in seven lines, the letters, the random variables, six
  things. On `main` "Part 10 in seven lines" and "Six random variables" stood between the rules and the lab, and the
  first reader would have stopped there. In `1282f4fe` the boxes stood between the lab and the ending, and the second
  reader would have stopped there. So on this page the closer is not the last line before the navigation.
- **What the readers named, and what was done.**
  1. Both stumbled first at rule 1, "the move that you expect yourself, with the edge taken out". The rule now says what
     that is (how far the fund ends from \$100, if on average it ends where it began), gives the \$11 of the years since
     1993, and draws the conclusion for the \$8. It is still the first stumble.
  2. The rules were stated and never tried. The paragraphs under the table do that: the two mistakes of rule 5 with
     their sums (0.038 a year behind with too many options, 0.015 with stocks alone), the 5% row as the rule's "very
     few", and the last row as rule 4.
  3. Rule 5 said "the costlier mistake" and named one. It ends "a costlier mistake than stocks alone" now. That also
     says what "buy none" means: next to savings the table says the opposite, since 10% in options and the rest in
     savings beat savings alone in both bags.
  4. "It is by its insurance" stood against the row with 95% in stocks, where 5% in options make the worst year worse.
     The paragraph turns there with a "But", and gives the reason: the stocks fall as before, and the options are gone
     as well (\$47.41 is 0.95 times \$49.90).
  5. The lab's world came as three factors. It is built in dollars now (\$20, \$70 and \$10 become \$132.50, \$90 or
     \$72.50), and step 3 works the option's 25% out with the rule of Part 2.1.
- **What the reviews found.** The first one, at high effort on `1282f4fe`, found five important things.
  (1) The warning before the lab named causes that were not the causes. (2) "The one in the middle holds 49 cents" was
  $e^{34 \times \text{rate}}$, and not the middle. (3) The last section had become a flat ban, "but not if its price pays
  for a much larger move", which is false with the edge of the past. That is the mistake of 7.5 again, a lost condition,
  this time made in a rewrite and not in a cut. (4) Eight new sentences that no check would catch. (5) The description
  and `parts.yml` still gave the old order. All five are fixed in `0f265684`. The second review, on that commit, found
  the five closed, no false sentence and no wrong number, and five words without a check. Those are pinned in
  `0ac5ec6b`, which also gives the ending its link to Part 11 back and makes one condition exact ("with 40% each for a
  rise and a fall"). **No fresh agent has read `0ac5ec6b`.** Both reviews are on the pull request.
- **Sentences that are not true, so don't write them.**
  "The lab's world is kinder than the real years, because stocks gain 7.5%": the bag of real years gains 9.4%, and 7.5%
  is more than the doubter's 4.7% only.
  "No year is worse than a quarter down, so the option gets more": the option alone gets 25% however deep the fall is.
  "The gambler in the middle holds $e^{34\mu}$": the sum of 34 logs is skewed, so the median is lower, 5.5 and not 5.7
  cents, and 46 to 47 and not 49.
  "An option has no place if its price pays for a much larger move": only for somebody who doesn't trust a large edge.
  With the edge of the past the best split of the same bag has 31% in options.
  "The option of the lab is cheap": by Part 10.5's own construction (40% each for a rise and a fall) \$10 is exactly
  its right price. If you scale the three ends to an average of \$100 instead, the average move is \$17.90 against the
  \$20 that \$10 pays for.
  "If the fund rose as often as it fell, the option would pay back \$10": only with the quiet year kept at 20%. Without
  quiet years it is \$12.50.
  "Buy none" in rule 5 means stocks alone. Next to savings a few options are better than none in both bags.
- **Words.** 10.8 has 1,544 open words (1,545 on `main`), and the series 134,682.
- **Open on this page.** Rule 1's third sentence is still the first stumble: a small picture of "the move with the edge
  taken out" would do more than a fourth wording. The heading "Six random variables of Part 10, side by side" stands
  over three boxes, and the letters come first. The sixth bullet of "Six things" is one sentence of about 90 words. The
  cover's title, "Part 10 in one table, and in a hundred games", still has the old order. The lab's small print "Moving
  a slider keeps the coins." is shared lab code. The check of "a much larger move" asks for 1.3 times, and it is 1.44
  times: the first review found 1.4 too near, the second found 1.3 too loose.
