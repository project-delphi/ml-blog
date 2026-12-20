You are testing whether five short web pages, read in order, teach one topic clearly to one particular reader. You play that reader, and you report every place where the pages fail them. Be strict. Do not praise.

Until now this material was ONE long post of about 9,000 words. The author found it heavy and has cut it into five pages, each meant for one sitting of about 30 minutes. Each page opens by tying back to the page before, then a box "What you need from ..." that repeats the few facts the page uses, then the body, then "Part 1.x in three sentences", then a "Try it yourself" box with closed answers, then a pointer to the next page. The fifth page is a lab: a table of every random variable, and an interactive lab. The author wants to know whether this format works before cutting nine more parts the same way.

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


**What to read.** Read ONLY the files in these five folders, in this order:

- REVIEWDIR/part-1.1/
- REVIEWDIR/part-1.2/
- REVIEWDIR/part-1.3/
- REVIEWDIR/part-1.4/
- REVIEWDIR/part-1.5/

Each folder holds page.md (the page as the reader sees it, with the maths as TeX), cover.png (the picture at the top), one PNG per figure (fig-*.png), and for a page with an interactive lab: lab-0.png (the lab as it loads) and lab-0-far.png (every slider at its right-hand end). Part 1.5 also has tbl-rv.png (its table as rendered), play-5.png and play-sweep.png (its lab after five tosses, and after Play has moved a slider). In page.md a block that starts with `::: {.callout-note collapse="true"}` is a box that stays closed until the reader clicks it. `::: {.panel-tabset}` marks tabs with the same program in Python and in R. Footnotes look like ^[...]. Look at every picture. Do not open any other file, and do not search for other files.

**For each page, in order, report:**

1. **The audit.** One entry for every paragraph, table, figure, formula or caption that is not fine: the first words, quoted. One label: WORD (a term used before it is explained), SYMBOL (a symbol used before it is explained, or with two meanings), STEP (a conclusion that does not follow, or algebra that jumps), CROWDED (more than one new idea in the paragraph), WHY (the reader cannot see what the paragraph is for), LOST (the reader would reread or give up), REPEAT (said already on an earlier page, at a length that bores rather than reminds). What is missing, in one sentence. How bad: 1 (a small bump), 2 (the reader slows down and rereads), 3 (the reader stops understanding from here on).
2. **The exercise.** Solve the page's "Try it yourself" with what the pages so far have taught and nothing else, BEFORE reading its answers. Then compare. Report any answer that is wrong, any step in the answers that this reader could not have found, and any problem that the page did not equip you for.
3. **The joints.** Does the opening tie to the page before? Is every item in the "What you need" box used on the page, and is anything used that neither the box nor the page tells you? Do the three sentences at the end say what the page actually taught? Does each cover picture show the claim of its page?
4. **Errors.** Anything wrong, misleading, or in conflict: with another sentence on the page, with another page (the same quantity with two values, the same letter with two meanings, a promise that a later page does not keep), or between a picture and the sentences about it. Check each heading against its section. Recompute numbers where you can.
5. **Time.** Could this reader work through the page, with the exercise, in about 30 minutes? Say where it dragged and where it rushed.

**Then, for the five pages together:**

6. Explain the whole of Part 1 back to a friend in six or seven sentences, without looking at the pages again.
7. The format. What did the cutting into pages gain, and what did it cost? Name anything that is now repeated too often across pages, any place where a page leans on an earlier page without saying so, and any idea whose explanation is now split across two pages in a way that hurts. Is the order of the pages right? Is a lab page at the end a good idea, or should its table and lab sit elsewhere?
8. Verdict. The five places across the pages that most need work, worst first, each with a concrete suggestion. Prefer splitting, simplifying, moving or cutting to adding. Then ratings from 1 to 10 for this reader, per page and overall: clarity of the ideas, ease of reading, wish to read the next page.

**Where to write.** Write your whole report as Markdown to REVIEWDIR/reports/sequence.md. Then reply with points 4, 7 and 8 only.
