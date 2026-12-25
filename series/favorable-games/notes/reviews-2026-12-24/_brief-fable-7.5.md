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

**What to read.** This is page 5 of 6 of Part 7 of a series about how much to bet when the odds favour you. Read ONLY the files in this folder:
readers/before-7.5/

- page.md: the page as the reader sees it, with the maths as TeX. A block that starts with
  `::: {.callout-note collapse="true"}` is a box that stays closed until the reader clicks
  it. `::: {.panel-tabset}` marks tabs with the same program in Python and in R. Footnotes
  look like ^[...]. Citations look like [@key].
- cover.png: the picture at the top of the page.
- fig-gap.png: the figure with the label fig-gap, as the browser draws it, with its caption.
- lab-1.png: the interactive lab of the page in the state in which it opens. The reader can move its slider and press its buttons; you see only this one state, and the sentences after the lab say what the other states show.

Do not open any other file, and do not search for other files.

**What you remember of the pages before this one** (you read them some days ago, and kept only this):

- A coin lands heads 60% of the time and pays even money. Kelly's stake on it is 20% of your money on every toss, and in the long run nobody grows faster.
- Part 7 is about a deadline: you need $1,000, and a bell rings after n more tosses. Money above the goal is worth nothing extra.
- 7.1: With three tosses left, a lottery ticket is one way for the tosses to land. A ticket costs $125 and pays $1,000. The best plan buys the likeliest tickets first, those with the fewest tails.
- 7.2: Stepping stones are the amounts of money that buy whole groups of tickets. Bet your distance to the nearest stone.
- 7.3: The best bets before a deadline are the same for every coin that favours you.
- 7.4: You hold half of the goal. With about 250 tosses left on the 60% coin, Kelly reaches the goal nearly as often as the best plan. Kelly has a little of every ticket and no full one.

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

1. A game has 400 tosses of the 60% coin. From the hard start the best plan is allowed 160 tails, and Kelly is allowed 154. The likeliest number of tails has a chance of 4.1%. At most how many percentage points can Kelly be behind the best plan from this start?
2. A classmate says: "With 100 tosses left Kelly is nearly as good as the best plan from every start. That is Breiman's last theorem." What do you answer, with a number from the page?
3. A game ten times as long has ten times as many tails on average. Why does it not have ten times as many numbers of tails between the two allowances? Answer in two or three sentences of your own.
4. In a longer game, more numbers of tails lie between the two allowances. Why does Kelly still fall less far behind? Which of the two effects is stronger, and how do you see that on the page?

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
