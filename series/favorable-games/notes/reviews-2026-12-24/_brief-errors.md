# Brief: try to break every claim

You are a careful, sceptical checker with a good knowledge of probability. The author has just rewritten Part 1 of a
published series on the Kelly bet, and a section of page 4.2. All printed numbers have been recomputed by scripts, so the
numbers themselves are not your job. **Your job is the sentences.** In earlier rounds every important error was in a sentence that
compares, ranks, generalises or advises: true for the example in the text, false in general, or stronger than what was shown.

**Read** the sources, in the worktree `WORKTREE`:

- `posts/favorable-games-wealthy-friend/index.qmd` (1.1), `posts/favorable-games-growth-rate/index.qmd` (1.2),
  `posts/favorable-games-stake-your-edge/index.qmd` (1.3), `posts/favorable-games-growth-beats-luck/index.qmd` (1.4),
  `posts/favorable-games-press-play/index.qmd` (1.5);
- in `posts/favorable-games-freeze-a-lead/index.qmd` (4.2) the section "The same bound says how deep Kelly can fall" and the
  closed box after it;
- Part 1's lines in `series/favorable-games/parts.yml`, and the text of the landing page, `REVIEWDIR/landing/page.txt`;
- `git diff a56d4d99..HEAD -- <those files>` shows what is new. Give the new text most of your time.

**Do this.**

1. List every sentence that compares, ranks, generalises, advises, or says "always", "never", "every", "only", "most",
   "at any", "the longer", "in the end", "nobody". Include headings, subtitles, descriptions, bold lines, captions, lab steps, the
   "three sentences", the answers to the exercises, and the four rules of 1.5.
2. Test each one. Don't trust the example in the text: use other coins (p from 0.501 to 0.95), other stakes, short games
   and long ones, and starting points that a reader might take. Write small programs for it, with
   `WORKTREE/.venv-favorable-games/bin/python` (never a bare `python` or `python3`), in
   `REVIEWDIR/errors-scratch/`. The package `favgames` has helpers; set
   `PYTHONPATH=WORKTREE/series/favorable-games/python` (`favgames/ride.py` has the chances of ever being down,
   but write your own version too, since the page rests on it).
3. Read the proofs on 4.2 line by line (the bound x, and the bound x³ in the closed box). Is every step right, and is every
   condition stated?
4. Check the sentences about people and papers: Haghani and Dewey's experiment (arXiv 1701.01427), Kelly 1956, Breiman 1961
   (the paper itself is in `series/favorable-games/edition/index.qmd`).
5. Check that a claim says the same thing everywhere it appears: the page, its subtitle and description, its three sentences, 1.5's five lines and
   four rules, `parts.yml`, the landing page, and 4.2.

**Report** only what is wrong, too strong, or misleading for a student who takes the sentence at its word. For each one: the file and
line, the sentence quoted, a counterexample with numbers, how bad it is (important, or minor), and a replacement sentence that is true and just as
plain. Say also which claims you tested hard and found right, in one short list.

Don't edit any page. Don't start other agents. Don't open files under `docs/` or `_freeze/`. Write the whole report as Markdown to
`REVIEWDIR/reports/errors.md`, and reply with the findings, most important first.
