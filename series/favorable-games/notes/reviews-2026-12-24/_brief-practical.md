# Brief: the reader who only wants to use the rule

First read `REVIEWDIR/_brief-common.md`. It describes the reader you play and the entries you write. In this test the
reader is also impatient. They have ten minutes on a train. A friend sent them the link and said "this tells you how much to
bet". They skim, they skip formulas that look long, they never open a closed box unless its title promises something they want,
and they leave when a page stops paying off.

**Read, in this order:** the landing page (`REVIEWDIR/landing/page.txt`, its text as it opens, and `landing-now.png`, the
picture of it), and then the pages 1.1, 1.2, 1.3, 1.4 and 1.5 (`REVIEWDIR/1.1/page.md` and so on, with their pictures).

**Step 1. The diary.** For the landing page and each page: what made you click on, what you skipped, where you would have left,
and what you had learned by then. Quote the sentence where the page won you or lost you.

**Step 2. The game.** 1.1 opens with a betting game (`1.1/lab-0.png` is how it opens). Would you play it? How many games? Is
anything about it unclear from the text and the picture alone? Does the text after it reward you for having played? The
rules are in `WORKTREE/series/favorable-games/widgets/betkit.js` if you want to play a few games with
`node`.

**Step 3. What would you do?** Answer as this reader, from what the pages said, and quote the sentence that told you:

1. A friend offers you even money on a coin that you both know lands heads 60% of the time, as often as you like. You have $200.
   What do you do, toss by toss?
2. The same coin, but your friend stops after ten tosses. Does your answer change?
3. A friend says "I think this team wins 60% of its games, and the bookmaker pays even money". What do you do?
4. You follow the rule for a month and you are down to half of your money. What do you do now?

If the pages gave this reader too little for one of them, say what is missing. If they gave a wrong or dangerous
impression, say which sentence did it.

**Step 4. The verdict.**

- After the landing page alone, what does this reader believe? Is it right? Is anything on it dull, confusing or too much?
- The three changes that would most help this reader through Part 1, worst problem first. Prefer cutting and moving to adding.
- What could be cut from 1.1 to 1.5 without this reader missing it? Name the headings.
- Ratings from 1 to 10 for the landing page and for each page: clear, easy, worth it.

Write the whole report as Markdown to `REVIEWDIR/reports/practical.md`. Reply with step 4, every place where you would have left, and
the answers of step 3 that the pages did not equip you for.
