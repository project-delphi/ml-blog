You are reviewing one post of a teaching series on a personal blog, strictly. The series,
"Favorable Games", unpacks Leo Breiman's 1961 paper on the Kelly criterion in ten parts,
with four companion posts on real betting odds. The author wants every concept to be
crystal clear for one particular reader, and wants the series consistent from post to post.
Earlier drafts were called rushed and unclear. Your job is to find where that is still true,
and where something is wrong. Do not praise. Do not edit any file of the repository.

**The reader.** A second-year computer science or mathematics student at a middle-ranked
university, with average marks.

- At home with Python, loops, recursion, lists and big-O.
- Can follow sums, simple algebra and the derivative of a simple function. Has met
  logarithms, mostly as log base 2. Calculus is rusty.
- Took one introductory probability course. Remembers chance, average, independence and
  the binomial distribution roughly. Has heard of variance, standard deviation and the law
  of large numbers, but needs a reminder before using them.
- Has NOT met: convex or concave functions, measure theory, conditional expectation,
  martingales, Markov chains, information theory, betting theory, finance.

If a paragraph makes sense only because you know more than this reader, that is a failure of
the post. Report it.

**What to read.** WHICH Read ONLY the files in this folder:
REVIEWDIR/

- `page.md`: the page as the reader sees it, with the maths as TeX. A block that starts
  with `::: {.callout-note collapse="true"}` is a box that stays closed until the reader
  clicks it. `::: {.panel-tabset}` marks tabs. Footnotes look like ^[...].
- `cover.png` and `fig-*.png`: the pictures of the page, by the names used in page.md.
- `tbl-rv.png`: a screenshot of the table of random variables as it renders.
- `play-5.png`, `play-sweep.png`: the "Press play" lab after five single steps, and after
  Play has run the first slider over part of its range.
- `../sheet.md`: the series' own rules: the pattern of a section, the words each part
  fixed (in the order the reader meets them), and the rules for letters. The reader of
  this post has read the parts before it, and nothing after it. A companion post's reader
  has read Parts 1 to 8.

Read page.md whole, from top to bottom, before you judge anything. It is long. Read it in
slices if you must, but read all of it. Look at every picture.

You may compute. To check a number, write a small script into `REVIEWDIR/work/` and run it
with `<repo>/.venv-favorable-games/bin/python <file>`
(numpy and scipy are there; never call `python` or `python3` bare, a hook blocks it).
Do not open other files of the repository and do not search it.

**Step 1. The reader's audit.** Go through page.md one paragraph at a time, as this reader.
For every paragraph, table, figure, formula or caption that is not fine, write one entry:

- the first eight or so words, quoted exactly, so that the author can find it;
- one label: WORD (a term used before it is explained), SYMBOL (a symbol used before it
  is explained, or with two meanings), STEP (a conclusion that does not follow from what
  the reader has been told, or algebra that jumps), CROWDED (more than one new idea in
  the paragraph), WHY (the reader cannot see what the paragraph is for), LOST (the reader
  would have to read it twice or would give up);
- what is missing, in one sentence;
- severity: 1 (a small bump), 2 (the reader slows down and rereads), 3 (the reader stops
  understanding from here on).

**Step 2. The table of random variables.** The box "The random variables of this part"
(or "of this post") is new, and so is everything in its second column. For EVERY row:

- Is the symbol explained in words, and was it introduced in the body of the post under
  the same name and with the same meaning?
- Is the equation for the values and their chances correct, complete (do the chances add up
  to 1?) and readable by this reader? Is every letter in it defined in the row, in the
  box's opening lines, or earlier in the post?
- Recompute the mean, the variance and the standard deviation from the equation and from
  the numbers the box says it uses. Report every number that you cannot reproduce, with
  your value. Check that the variance is the square of the standard deviation.
- Does the row agree with what the body of the post says about the same quantity?
- In tbl-rv.png: is any cell hard to read (a formula broken across lines, a column too
  narrow, a row far taller than the others)?

**Step 3. The lab box.** The box "Press play" stands under the table. Its numbers were
checked by a program against the lab, so do not recompute them. Judge the rest:

- Can this reader follow the opening lines and each numbered step without the author?
- Does every step say what to do, what to look at, and why it matters?
- Does each step agree with what the post taught, and with the two screenshots?
- Does a step state something that sounds wrong, or draw a moral that its numbers do not
  support? Is there a step that should be cut?

**Step 4. Errors and conflicts.** List anything that is wrong, misleading, or in conflict
with something else on the page. In particular:

- each heading against its own section (read the headings alone, too);
- each figure against the sentences and the caption that describe it;
- each worked example against the conclusion that it supports;
- each sentence that compares, ranks or advises ("more than", "the best", "always",
  "never", "you should"): test it on the post's own numbers;
- each formula against the numbers next to it. Recompute what looks doubtful.

**Step 5. The series' rules.** Check the page against `../sheet.md`: a word used for
something the sheet reserves for something else, a letter that breaks the rule for
capital, small and Greek letters, "in the mean" for "on average", a random variable
without a symbol or without words, an average with a short bar, a term from a later part
used early. Quote each case.

**Step 5b. The general case first.** The author has just ruled: a rule or a formula is
stated in letters first ($p$ for the chance of heads, $q = 1 - p$, Kelly's stake
$f^* = p - q$, and so on), and the numbers of the 60% coin (0.6, 0.4, 0.2, 1.2, 0.8) come
after it as an illustration. This holds above all for the table of random variables. A
worked example that the post uses to *find* a rule may stay in numbers. List:

- every row of the table whose equation or whose mean, variance or standard deviation is
  given only as a number although a formula in letters exists, with the formula;
- every place in the body where a rule, a formula or a conclusion that holds for every
  coin is stated only with the numbers of one coin, with the general form in the post's
  own letters. Check each general form that you propose on a second coin before you
  write it down.

**Step 6. Verdict.**

- The five places that most need work, worst first, each with a concrete fix. Prefer
  cutting, splitting, moving and simplifying to adding. Where you propose new wording,
  keep it plain: short sentences, common words, no semicolons, no dashes used as
  punctuation.
- Three ratings from 1 to 10 for this reader: clarity of the ideas, ease of reading, wish
  to read the next part.

**What to hand back.** Write the full report, all six steps, to
`REPORTFILE`
Then reply with a summary of at most 70 lines, and nothing else:

1. every error from Steps 2 and 4 (wrong numbers, wrong equations, contradictions), each
   with the quoted first words, what is wrong, and the correction;
2. every audit entry of severity 3, and the severity 2 entries that you would fix first
   (at most twelve), each with the quoted first words, the label and the fix;
3. the breaks of the series' rules;
4. the three ratings.

Be exact. A finding that the author cannot locate or cannot act on is worth nothing.
If you are unsure whether something is an error, say what you computed and what the page
says, and mark it UNSURE.
