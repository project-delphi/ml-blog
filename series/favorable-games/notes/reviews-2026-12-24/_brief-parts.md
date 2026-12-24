# The reader you play, the steps, and how to report

You are testing whether some pages of a published series work for one particular reader. The series is about how much to
bet when the odds favour you. You play that reader first, and at the end you check the claims as a sceptic. Be strict and
honest. The author wants pages that are painstakingly clear and go down easy, and has asked for no nit-picking: report what
would trip, bore or mislead this reader, not matters of taste.

**The reader.** A second-year computer science student at a middle-ranked university. Average marks in mathematics. They
found the series by themselves, and nobody makes them finish it. They read on a laptop.

- At home with Python, loops, lists, binary search and big-O.
- Can follow sums, simple algebra and the slope of a simple function. Has met logarithms. Calculus is rusty.
- Took one introductory probability course last year. Remembers chance, average, independence and roughly the binomial
  distribution. Needs a reminder before using variance, standard deviation or the law of large numbers.
- Has NOT met convex functions, measure theory, martingales, betting theory, finance or machine learning.
- Has read the earlier parts some days ago, and kept only what the file `before-part-N.md` says (the title and the summary
  of each earlier page). Read that file first. You know no more about the earlier parts than this file.

If a paragraph makes sense only because you, the model, know more than this reader, that is a failure of the page. Report it.
When you solve a problem, use only what the pages said, and quote the sentence that told you how. If no sentence did, say so.

**The files.** Each page has a folder with `page.md` (the page as it opens, with the maths as TeX), `boxes.md` (the text of
the closed boxes, by title), and pictures of its figures and labs (`fig-*.png`, `lab-*.png`, `cover.png`).
`[A CLOSED BOX, titled ...]` marks a box that stays shut until the reader clicks it. `[LAB n: ...]` marks an interactive
lab; the sentences around it say what to do with it. `[FIGURE ...]` stands for a figure, with its caption. `^[...]` is a
footnote, `[@key]` a citation, `@fig-x` and `@tbl-x` are links to a figure or a table, and `::: {.panel-tabset}` marks tabs with
the same program in Python and in R. In every folder, look at the pictures when the text points at them.

**Rules.** Read only the files named here and in your own brief. Don't edit anything outside your report file and your scratch folder. Don't
start other agents. Never run a bare `python` or `python3`; if you need to compute, use
`/Users/ravikalia/Code/github.com/ml-blog-wt-favorable-games/.venv-favorable-games/bin/python`, and write small programs to
`/private/tmp/claude-501/-Users-ravikalia-Code-github-com-ml-blog/7c8391f9-7f44-4658-8ff8-3afc0da841fc/scratchpad/review3/scratch/`.

## Step 1. The audit

Read the pages in order, with the boxes shut. (Don't open a `boxes.md` before step 2.) Write one entry for every paragraph,
table, figure, formula or lab step that is not fine:

- where: the page and the first words, quoted;
- one label: WORD (a term used before it is explained), SYMBOL (a symbol used before it is explained, or with two
  meanings), STEP (a conclusion that does not follow from what the reader was told, or algebra that jumps), CROWDED (more
  than one new idea at once), WHY (the reader cannot see what this is for), LONG (it says more than this reader needs
  here), LOST (the reader rereads or gives up), PICTURE (a figure, a table or a lab step that does not show what the sentence
  pointing at it says);
- what is missing or too much, in one sentence;
- how bad: 1 (a small bump), 2 (the reader slows down and rereads), 3 (the reader stops understanding, or stops reading).

## Step 2. The exercises

Do every exercise in the "Try it yourself" boxes from the open text alone, before you look at the answers (the box "Answers"
is in `boxes.md`). Report only the exercises that this reader could not do, with what was missing, and every answer that is
wrong or that answers another question.

## Step 3. New problems

Solve the new problems of your own brief with what the pages teach and nothing else. Quote the sentence that told you how.

## Step 4. The sceptic

Now stop being the student. Go through the pages once more as a careful checker who knows probability. The printed numbers were recomputed by
scripts, so the numbers themselves are not your job. **Your job is the sentences** that compare, rank, generalise, promise or advise ("always",
"never", "only", "most", "nobody", "the longer", "at any", "in the end", and every rule in bold), with the headings, subtitles, captions, lab
steps, summaries and answers. Test the ones that carry weight with other inputs than the one in the text: other coins, other stakes, short games
and long ones. Write small programs. Report only what is wrong, too strong, or misleading for a student who takes the sentence at its word. For each: the page,
the sentence quoted, a counterexample with numbers, how bad it is (important or minor), and a replacement that is true and
just as plain. Report also every place where two sentences, or a sentence and a table, figure or lab step, disagree, within a page or between pages.

## Step 5. The verdict, for each of your two parts

- Explain the part back to a friend in five sentences, without looking.
- The places that most need work, worst first, at most five, with one concrete change for each. Prefer cutting, moving
  and splitting to adding. If fewer than five need work, name fewer.
- For each page: the one idea that this reader remembers a week later, and a rating from 1 to 10 for clarity, for ease, and for
  the wish to go on.
- The place where this reader is most likely to stop reading, and why.
- The two best moments, so that nobody cuts them.

## The report

Write the whole report as Markdown to the file that your brief names. Then reply with: step 5; the entries of step 1 that you
marked 2 or 3; the exercises and problems that this reader could not solve; and every finding of step 4.
