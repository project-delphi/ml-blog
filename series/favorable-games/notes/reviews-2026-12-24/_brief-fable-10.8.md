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

**What to read.** This is page 8 of 8 of Part 10 of a series about how much to bet when the odds favour you. Read ONLY the files in this folder:
<the reader's folder>/

- page.md: the page as the reader sees it, with the maths as TeX. A block that starts with
  `::: {.callout-note collapse="true"}` is a box that stays closed until the reader clicks
  it. `::: {.panel-tabset}` marks tabs with the same program in Python and in R. Footnotes
  look like ^[...]. Citations look like [@key].
- cover.png: the picture at the top of the page.
- lab-1.png: the interactive lab of the page in the state in which it opens. The reader can move its sliders and press its buttons; you see only this one state, and the steps after the lab say what the other states show.

Do not open any other file, and do not search for other files.

**What you remember of the pages before this one** (you read them some days ago, and kept only this):

- From the early parts: a bet multiplies your money by a factor. The growth rate of a way to bet is the average of the log of that factor, and the best stake (Kelly's stake) is the one with the largest growth rate. A growth rate of 0.03 a year means that your money is multiplied by about 1.03 in a typical year.
- Part 10 is about options. An option is the right to buy a piece of a fund at the end of the year for a fixed price, the strike. It pays what the fund ends above the strike, and nothing if the fund ends below it. The option of these pages costs $8 for a fund of $100.
- 10.1: In 18 real Januaries a dollar in such an option became $1.75 on average, and nothing in five of them.
- 10.2: However large the prize, the best stake is never larger than your chance of winning. The 18 Januaries say that 48% is the best stake, but 18 slips are too few to trust that.
- 10.3: An option is stocks with a hidden loan.
- 10.4: The price of an option is half of the move that the Market expects for the fund. A real option also has an insurance inside: you can't lose more than its price.
- 10.5: With several bets at the same time, add up for every outcome what all your bets bring, then take the log and the mean. A small world has three outcomes: stocks fall, stay or rise.
- 10.6: Two bags of years. One has 8,264 years cut from 34 real ones (the years as they were). The other has wilder years, with deeper crashes. In the first bag the option is worth $5.57, its right price; in the wilder bag $8 is the right price.
- 10.7: A believer took their stake from the past and won with the real prices. But 18 years can't tell a good gambler from a lucky one. The doubter of Part 9.7 doesn't trust a large edge, and bets as if the edge were half as large.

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

1. An option costs $5 for a fund of $100. Which move does this price pay for? You expect the fund to move by about $11 in a year, with the edge taken out. Does the page tell you to leave this option alone? And what is the most that you may ever stake on it, if it pays anything at all in 7 years out of 10?
2. A friend keeps 30% of their money in options like the page's and the rest in a savings account. "A small bet," they say, "most of my money is safe." What do you answer, with numbers from the page?
3. You can't tell whether the years will stay as they were or get wilder. Which split of the table of six splits do you take? What does it cost you in each of the two cases, compared with the best split of that case, and what is the worst that one year can do to it?
4. In the small world of the lab a year multiplies your money by 1.325 if stocks rise, by 0.725 if they fall, and by 0.90 if they stay. What has a dollar become after five years with two rises, two falls and one year in which stocks stay? And another option pays $3 for every winning dollar, with a chance of 40%: which stake is best for it alone, by the rule that the page quotes, and how far is that from its ceiling?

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
