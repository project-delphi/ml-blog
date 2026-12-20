**Your lens: words, promises and the road through the series.**

1. **One word, one meaning.** `sheet.md` lists the words that each part fixed. With Grep,
   follow each of them through all fourteen pages and report: a fixed word used for
   something else (a "stake" that is dollars, a "bet" that is a fraction, "growth rate" for
   a total, "edge" with two definitions, "share" for a piece of the fund); two words for
   one thing ("fortune", "money", "wealth", "capital", "bankroll"; "odds" and "payout";
   "average" and "mean" used against the sheet's rule; "typical"); a word from a later part
   that an earlier part uses without explaining it; a definition that is given twice in
   different words, so that a reader would think two things are meant.
2. **Promises and reminders.** `digest.md` lists every paragraph that names another part.
   For each "Part N showed", "as we saw in Part N", "Part N will show": go to Part N with
   Grep and check that it does what is claimed, in the words that are claimed. Report every
   promise that is not kept, every reminder of something the earlier part did not say or
   said differently, and every wrong part number. Also report the reverse: a later part
   that uses an earlier result without a reminder, where a reader who met it weeks ago
   would be lost. Check the landing page and `parts.yml` against what each part does.
3. **The one claim.** The sheet says the main claim is the same sentence on the landing
   page, in Part 1 and in Part 7: no way of betting has more than a small chance of ending
   up far ahead of the Kelly gambler. Find every statement of what Kelly's rule achieves or
   what Breiman proved, in all the posts, and report any that says more than that, less
   than that, or something that conflicts with another post (for example "always wins",
   "beats every strategy", "the best stake" without saying best for what).
4. **The road.** Read the opening and the closing section of every post (the first
   screen, and from the last main heading to the end). Does each part start from where the
   last one stopped? Does each closing say truly what the next part does? Is the level
   even, or does one part ask much more of the reader than its neighbours? Is something
   explained from scratch three times, or never? Do the four companion posts say clearly
   what the reader must know already, and do they agree with Parts 1 to 8 on it?
5. **Headings as a table of contents.** Read the headings of all fourteen posts alone, as
   the reader would in the sidebar. Report a heading that claims more than its section
   shows, two posts whose headings contradict each other, and a set of headings that is in
   a different style from the rest (a label where the others state a result).
6. **The pattern of a part.** Each post should close with the same furniture in the same
   order: the box of random variables, the lab box, the table of letters, the closing
   line. Report every post where the order or the titles differ, and every post where the
   lab box or the table interrupts the argument instead of following it.
