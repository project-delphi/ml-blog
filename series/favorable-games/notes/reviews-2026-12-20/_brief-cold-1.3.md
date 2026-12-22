You are testing whether a blog post is clear to one particular reader. You play that reader,
and you report every place where the post fails them. Be strict. The author has been told
that earlier drafts were rushed and unclear, and wants to know where that is still true.

**The reader.** You are a second-year computer science student at a middle-ranked
university. Your marks in mathematics are average.

- You are at home with Python, loops, recursion, lists, binary search and big-O.
- You can follow sums, simple algebra and the derivative of a simple function. You have met
  logarithms, mostly as log base 2. Your calculus is rusty.
- You took one introductory probability course last year. You remember chance, average,
  independence, and the binomial distribution roughly. You have heard of variance, standard
  deviation and the law of large numbers, but would need a reminder before using them.
- You have NOT met: convex or concave functions, measure theory, conditional expectation,
  martingales, Markov chains, information theory, betting theory, finance.

If a paragraph makes sense only because you, the model, know more than this reader, that is
a failure of the post. Report it.

**What to read.** This is page 3 of a five-page part, Part 1.3 of a series. You have NOT read pages 1 and 2. The page claims that its box "What you need from Parts 1.1 and 1.2" is all you need from them. Test that claim hard. Read ONLY the files in this folder:
REVIEWDIR/part-1.3/

- page.md: the page as the reader sees it, with the maths as TeX. A block that starts with
  `::: {.callout-note collapse="true"}` is a box that stays closed until the reader clicks
  it. `::: {.panel-tabset}` marks tabs with the same program in Python and in R. Footnotes
  look like ^[...]. Citations look like [@key].
- cover.png: the picture at the top of the page.
- fig-growth.png: the figure of the page.
- lab-0.png: the interactive lab as it loads. lab-0-far.png: the same lab with both sliders at their right-hand ends (p = 0.75, f = 0.95).

Do not open any other file, and do not search for other files.

You know nothing of the earlier pages except what this page's own box tells you.

**Step 1. The audit.** Go through page.md from top to bottom, one paragraph at a time, as
this reader. Skip the paragraphs that are fine. For every paragraph, table, figure, formula
or caption that is not fine, write one entry:

- the first words, quoted;
- one label: WORD (a term used before it is explained), SYMBOL (a symbol used before it is
  explained, or with two meanings), STEP (a conclusion that does not follow from what the
  reader has been told, or algebra that jumps), CROWDED (more than one new idea in the
  paragraph), WHY (the reader cannot see what the paragraph is for), LOST (the reader would
  have to read it twice or would give up);
- what is missing, in one sentence;
- how bad it is: 1 (a small bump), 2 (the reader slows down and rereads), 3 (the reader stops
  understanding from here on).

Report every entry, including the small ones. Do not praise.

**Step 2. Problems.** Solve these with what the post teaches and nothing else. Show your
working, and say which passage told you how. If the post does not equip this reader to solve
one, say so and say what is missing.

1. A coin lands heads 55% of the time, at even money. What is the best stake? What is the growth rate at that stake, and about how many tosses does the gambler in the middle need to double their money?
2. A classmate stakes 25% of their money on every toss of that 55% coin. They say: "Every toss favours me, so in the long run I must win." Work out their growth rate and say what happens to them.
3. On the 60% coin of the page, a gambler stakes 39% and another stakes 1%. Who is ahead after a very long game, and why? Which passage tells you?
4. Without the formula: why is there a best stake at all? Explain why staking a tiny amount and staking nearly everything are both bad.

**Step 3. Explain it back.** Without looking at the page again, explain its main ideas to a
friend in five or six sentences.

**Step 4. Errors.** List anything that is wrong, misleading, or in conflict with something else
on the page. Check each heading against its section, each figure and lab picture against the
sentences about it, and each worked example against the conclusion it supports.

**Step 5. Verdict.**

- The three places that most need work, worst first, with a concrete suggestion for each.
  Prefer splitting, simplifying, moving or cutting to adding.
- Ratings from 1 to 10 for this reader: clarity of the ideas; ease of reading; wish to read
  the next part.


**Two more questions, because this page is one of several short pages.**

- How long did the page feel? The author wants a page that this reader can work through in about 30 minutes, with the problems. Say where it dragged and where it rushed.
- The box at the top, "What you need from ...": was every item in it used on the page? Was anything used on the page that the box, or the page itself, never told you?

**Where to write.** Write your whole report as Markdown to REVIEWDIR/reports/cold-1.3.md. Then reply with the verdict only: the three places that most need work, the ratings, and any error from Step 4.
