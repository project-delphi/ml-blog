# Report on Parts 10 and 11 (pages 10.1 to 10.8 and 11.1 to 11.4)

**How I worked.** I read the twelve pages in order with the boxes shut, did the exercises from the open text, and only then opened the closed boxes. For step 4 I ran the programs printed on 10.5 and 11.3 with other inputs, and wrote small programs for the rest (`scratch/parts-10-11/`). I did not open the data file of 10.6, because the brief allows only the named files. Where I needed the bag of years, I used a stand-in: a distribution fitted to the numbers that 10.6 and 10.8 print. It gives those numbers back, and every printed split. What rests on it is marked *(stand-in)*.

Quotes are copied from `page.md`, so a dollar sign is written `\$`.

---

## Step 1. The audit

What is not listed here is fine, and that is most of the text. The number is how bad it is. Two entries have a 3, and thirteen have a 2.

### Part 10

**Page 10.1**

- **A1. LONG, 1.** "and we go after it in four steps." The plan names a hidden loan, an insurance and four gamblers before the reader has seen what an option pays. Two clauses would do: first how much, then what is inside.
- **A2. LONG, 1.** "If you forget a letter, look in the table of letters of" (on 10.1 to 10.7 and 11.1 to 11.3). That is nine or ten tables to search for one letter. One link to one table would do.
- **A3. PICTURE, 1.** Lab step 1, "**Start at a year.**" At one year the mean and the gambler in the middle both show ×1.75, just where the reader should see that they are two different things. It is a coincidence, and only the closed box says so.
- **A4. WHY, 1.** The note inside the lab (`lab-0.png`; also on 10.7 and 11.1, and in the closed lab of 10.2) says that the dotted line is what the whole world produced in 2025. The reader wonders what this has to do with an option.

**Page 10.2**

- **A5. WORD, 1.** "pays what the fund ends the year above the *strike*" (also on 10.3 and 10.4, and the heading on 10.1 has the same twist). It has to be read twice. 10.1 itself says it better: "the amount by which the fund ends above the strike".
- **A6. STEP, 1.** "95% of the answers lie between 9% and 81%." The reader is not told why drawing again from their own 18 slips shows how wrong the 48% can be. Half a sentence is missing: with other luck, your 18 years could have been any of these bags.
- **A7. STEP, 1.** "so your edge is 0.1." The chance and the edge are the same number in the first example, so $0.1/10$ can be read as the chance divided by the profit.

**Page 10.3**

- **A8. STEP, 1.** "because a seller has to build it to be able to pay, and that costs \$10." The reader asks why the seller doesn't simply take the risk.
- **A9. STEP, 2.** "What does decide it? Say that the fund rises with chance" The text goes from $1.2\,p + 0.8\,q$ to $1 + 0.2\,(p - q)$, and from $2p$ to $1 + (p - q)$, with "which is the same as". Both steps hide a $p + q = 1$. Put the table with its numbers first, and add "(because $p + q = 1$)".
- **A10. STEP, 2.** "The price of an option is **right** if the option pays back on average what it costs, *as long as stocks have no edge*." The most important definition of the part hides an "imagine". Stocks do have an edge, so the reader asks whether any price can be right. Better: "Imagine that stocks had no edge. The price at which the option would then pay back on average just what it costs is its *right price*."

**Page 10.4**

- **A11. CROWDED, 1.** "And the magnifying glass?" A second formula for the edge, in a section about the price. Only one exercise needs it.
- **A12. CROWDED, 1.** The table row "The seller of a real option is left with". The reader looks for the insurance and gets the seller one section early.
- **A13. PICTURE, 1.** "A real option is the built one with an insurance on top" The picture at the top of the page shows this better than the table, and no sentence points at it.
- **A14. WORD, 2.** The heading "The seller wins if the years move less than the price paid for" (also the bold rule and sentence 3 of the summary). The reader takes "the price paid for" for the price. What is meant is the move that the price pays for. Better: "less than twice the price".
- **A15. STEP, 1.** "And in such years the fund moves by \$20 on average" "Such years" can be read as the wild years. Better: "With one wild year in three, the fund moves by \$20 on average".

**Page 10.5**

- **A16. STEP, 1.** "**With an edge of 7.5% or 10%,**" The edge grows, and the stocks fall from 100% to 90% and 80%. One clause is missing: a dollar in options holds several dollars of stocks.
- **A17. STEP, 2.** "In logs this is the worse deal." The callout has prepared "The log punishes a deep loss", but here the stocks have the deepest loss (\$87.50 against \$90), and still they win. The reason is not given. The option swings more: it ends at \$90 or at \$115, while the stocks end in the middle one year in five.

**Page 10.6**

- **A18. LOST, 2.** "So the rule of the small world doesn't hold here." The bold rule of the page before is taken back in half a sentence, and the reason comes a section later. The reader goes back to 10.5 to see which of the two to keep. (As a rule it was too strong, see S1.)
- **A19. WHY, 2.** "it makes you pay for its fear" The reader has just been the seller, on 10.4, and asks: then why don't I sell it? No later page answers (S5).
- **A20. LONG, 2.** The section "Too many options is the costlier mistake". It is the fourth big idea on the longest page of Part 10, and its table comes back on 10.8 with the same three rows and the same numbers.

**Page 10.7**

- **A21. LONG, 1.** "(The doubter of" The parenthesis sends the reader to two other pages to say why half the edge is like half the stake. The callout has already said who the doubter is.

**Page 10.8**

- **A22. STEP, 2.** "If an option earns a place in your split, it is by its insurance." The reader remembers from 10.5 that the program buys the option "for the loan inside it". Which of the two is it? (S6)
- **A23. LOST, 3.** The open box "The random variables of this part, and how each one is distributed". Six rows of formulas. For four of them the text above the table brings in $p_i$, $\lambda_j$, $o_{ij}$, $v_i$ and $H_i$ all at once, and a reader who left the box on 10.5 shut meets them here for the first time in this part. The letter $o$ is the payoff of the option in row 4 and the whole menu in row 6, and $D_{\text{stocks}}$ and $D_{\text{option}}$ are two different random variables each. This reader scrolls past, and may miss the lab and the last section too.
- **A24. CROWDED, 2.** Lab step 2, "**Let Play move the share in options.**" Nine percentages and three asides (a loan, the program's 10%, the stocks at 70%) in one step. Keep "Its top is at 14%, and from 40% on it is below 0", and drop the rest.

### Part 11

**Page 11.1**

- **A25. CROWDED, 1.** "A *prediction market* shows you the same thing without any odds." A second market with its own words (Yes, No, cents), one paragraph after the first one has been understood. It can go into a closed box.

**Page 11.2**

- **A26. STEP, 2.** "somebody is waiting to lay her at those odds." The reader has to swap roles twice, and the last sentence, "So the odds to back are always below the odds to lay.", is a step too far for somebody who can't see yet what it means that two offers meet. Better: "The best layer offers 1.80, and the best backer holds out for 2.00. If the two met, they would bet with each other, and both offers would be gone."
- **A27. LONG, 1.** "(And Bea? Her screen shows the same two offers, turned around." Three more conversions after the point has been made.
- **A28. SYMBOL, 1.** The slider "Commission, δ" in the lab. The letter is explained only in a closed box. "Commission" is enough.

**Page 11.3**

- **A29. STEP, 2.** "On average it counts as just 1." This 1 is what the two backs are measured against, and the reader has to believe it. One line shows it: $0.78/1.08 + 0.22/0.792 = 1$.
- **A30. CROWDED, 2.** The section "A program finds the best split". A new algorithm, seven beliefs, two growth rates in every line, four things to look for, and then the commission.
- **A31. STEP, 1.** "split = split * ((chances / factor) @ menu)" The text speaks of the part of the money that came from each bet, and this line has no part in it. A comment would help: the part of bet j in outcome i is `split[j] * menu[i, j] / factor[i]`.
- **A32. LONG, 1.** "And the commission? Say that the exchange keeps 5%" The same numbers come again in lab step 3 of 11.4.
- **A33. WORD, 2.** Lab step 1, "Both sides lay the draw with 20.8%. The chance that both sides are ahead is 0.63." "Both sides" is suddenly the name of a gambler. Better: "The gambler with both sides lays the draw with 20.8%, and is ahead of the other one with a chance of 0.63."

**Page 11.4**

- **A34. LOST, 3.** The open box "The random variables of this part, and how each one is distributed". Eight rows of formulas between the rules and the farewell. $V_k$ is one thing in row 2 and another in row 5, and $o$ is the odds of the other side in row 1 and the whole menu in row 6. The farewell of the whole series lies below this wall.
- **A35. LONG, 1.** "If you want to go on from here, there are four good roads." A reading list between the one line to keep and the closing paragraph. It breaks the best moment of the page.

---

## Step 2. The exercises

I could do every exercise from the open text, except where it says otherwise here. No printed answer is wrong, and only one doesn't fit its question (10.6, exercise 5).

- **10.5, exercise 5; 10.3, exercise 5; 10.7, exercise 1.** They need this: with the growth rate $\mu$, the gambler in the middle holds $e^{n\mu}$ for every dollar after $n$ years. No open text of Parts 10 and 11 says it. The callouts tell what a growth rate is, and not how to turn it back into money or years. The only help is a sentence that the reader kept from Part 1, "Growth moves the log of your fortune by $n\,\mu(f; p)$". Without it, this reader takes 0.0533 for 5.33% a year and finds 266 years in exercise 5 of 10.5. The answer says 260, and doesn't say what went wrong. In the same way they find 19.7% in exercise 1 of 10.7, and the answer is 0.180. One line in the callouts of 10.3 and 10.5 would do.
- **10.6, exercise 5.** "Use the losses of exercise 3." The table gives a loss of 0.005 for 5% in options, and with that it takes 139 years. The answer works with 0.0045 and gets 154 years. And the loss for 20% in options is not in exercise 3 at all, but in the text. Give the two losses in the exercise: 0.0378 and 0.0045.
- **10.7, exercise 4.** "Which two questions do you ask yourself?" The reader has to guess which two are meant. After 10.5 the first one would be: do I want more stocks than I can pay for? The answer has two others, from 10.6. Better: "What do you ask about the price?"

---

## Step 3. The new problems

1. **At most 5%.** (With this prize, $0.05 - 0.95/999$, which is 4.9%.) 10.2: "However large the prize is, the best stake is never larger than your chance of winning."
2. **\$15: half a piece of the fund for \$50, with a loan of \$35.** 10.3: "There are two things that have to match." and 10.4: "The option costs half of the move."
3. **It pays for a move of about \$24, up or down.** It tells you nothing about the direction, and nothing about your edge. 10.4: "The price of an option tells you how wild the Market thinks the year will be. Your edge you have to bring yourself."
4. **"You may be good, or you may have been lucky."** 10.7: "Eighteen years are too few to tell.", and ten are fewer. Then I ask what the option costs, and what it would be worth without an edge (10.6).
5. **Only half solved.** The bold rule of 10.5 makes this reader say "No, never." 10.6 takes the rule back ("So the rule of the small world doesn't hold here."), and 10.8 leaves this: not for the loan, but perhaps for the insurance, if the price is right for the years that you expect. If you can't tell, none or very few. So the pages give two answers, and the one that is easier to remember is the wrong one.
6. **At 32% nothing.** The band runs from $1/3.2$, or 31.25%, to $1/3.0$, or 33.3%. 11.2: "Inside the band, do nothing." **At 25% lay the team,** and put up $1 - 0.25 \times 3.2$, or 20% of your money, as your liability. 11.1: "Kelly's share for a lay is".
7. **Half of it, 10%.** 11.1: "Put up half of what the rule says."
8. **Because it is one bet that pays in both cases, and it is often cheaper** (72.2 cents against 73.9 cents for a dollar in the match of 11.3). 11.3: "A lay of one outcome is one bet on all the others. Compare its price with the price of all those backs."

---

## Step 4. The sceptic

### Important

S1, S2, S3 and S5 matter most, because they decide what a student does with their money.

**S1. 10.5, the rule in bold.** "In this small world, the option comes in only when you want more stocks than you can pay for." (Also in the subtitle, in the heading "A program tries every split, and takes options last", in sentence 2 of the summary, and in line 5 on 10.8.)

It holds if at least one year in five is quiet, and it fails as soon as quiet years are rarer. All five beliefs on the page give the quiet year exactly 20%, and with that chance \$10 is just the right price. I ran the page's own program for an edge of 2.5%, where you can pay for all the stocks that you want:

| Chances of \$75, \$100, \$125 | Savings | Stocks | Options |
|:-:|:-:|:-:|:-:|
| 35%, **20%**, 45% (the page) | 50% | 50% | 0% |
| 35.5%, **19%**, 45.5% | 70% | 25% | 5% |
| 36%, **18%**, 46% | 90% | 0% | 10% |
| 40%, **10%**, 50% | 85% | 0% | 15% |

In the last row the options grow at 0.020 a year, and the best that stocks alone can do is 0.006. With no edge at all (45%, 10%, 45%) the program still buys options, for 10%. So in the small world too it is the price that decides, as on 10.6. Better: "In this small world, where one year in five is quiet, the option comes in only when you want more stocks than you can pay for."

**S2. 10.6, 10.8 and 11.4: the rule for buying forgets the edge.**

- 10.6, in bold: "Ask what it is worth for the years that you expect, and compare that with its price." For the doubter, \$1 in options becomes \$1.10. So for the years that they expect the option is worth \$8.80, and it costs \$8. The rule says buy, and the program buys none. Exercise 4 of the same page calls just this reasoning a mistake. Better: "Work out its right price for the years that you expect, with the edge taken out, and compare that with what it costs."
- 10.8, rule 1: "If the price pays for much more than you expect, leave the option alone." Also the bold line there, "nothing if the price is far above the right price", and sentence 10 on 11.4. The right price of \$5.57 is the same for every edge. But at \$8 the output on 10.6 has 30% in options for an edge of 9.4%, which is the edge of the bag itself, and 45% for 12%. At 9.4%, leaving the option alone grows at 0.078 a year, and the program's split at 0.119. The rule holds up to an edge of about 5.5% *(stand-in)*. Better: "If the price pays for much more, and you don't trust a large edge, leave the option alone."
- 10.8, rule 1: "Compare this with the years that you expect." With their edge left in, the years of the bag moved the fund by about \$15.70 on average (from the 1.57 in the output: $2 \times 12.56 - 9.4$), and the 18 Januaries of 10.1 by about \$17. That is about what the \$8 pays for, so a student who compares with real years buys. The words "with its edge taken out" come one sentence too late. They belong in the rule.

**S3. 10.6 and 10.8: "Too many options is the costlier mistake"** (the heading, the cover and sentence 3 of the summary on 10.6; rule 5 and line 6 on 10.8).

True for the two bags of the page, with an edge of 4.7%. It turns round if the years get a little wilder still, or if the edge is larger *(stand-in)*:

| | Only stocks, if the years get wilder, costs | 20% in options, if the years stay, costs |
|:--|:-:|:-:|
| the page: edge 4.7%, wildness ×1.47 | 0.015 | **0.038** |
| edge 4.7%, ×1.7 | **0.041** | 0.038 |
| edge 4.7%, ×2 | **0.075** | 0.038 |
| edge 7%, ×1.47 | **0.036** | 0.026 |
| edge 9.4%, ×1.47 | **0.074** | 0.041 |

At ×1.7 the fund moves by \$18 on average, and the worst year leaves \$29 of \$100. The lab goes "to the wilder bag at ×1.47 and beyond", so its own tiles can show the opposite of the heading. And the page says that nobody knows how wild the years will be. So nobody knows which mistake is the costlier one. Better, as the heading: "Between these two bags, too many options is the costlier mistake". And rule 5 on 10.8: "If you can't say how deep the crashes will be, and you don't trust a large edge, buy none, or very few."

**S4. 11.4, rules 1 and 3, against 11.3.** 11.4: "Back an outcome if you think that it is more likely than its back odds say." and "Between the two, do nothing." (the same rule is in bold on 11.1, 11.2 and 11.4). 11.3: "Don't choose your bets one by one." and "It never backs the home team."

In the match of 11.3 the home team has a chance of 50%, and its back odds say 47.6%. By rule 1 you back it. You also back the away team and lay the draw. Then you are the gambler "All three" of 11.3, who grows at 0.0061 and not at 0.0087. And in two of its seven lines the program holds a lay on an outcome that lies inside its band (the draw at 28%, and the away team in the line for 24%). In money this is small. With half stakes, the gambler who goes bet by bet even grows a little faster (0.0069) than half of the best split (0.0064). But the last page of rules drops the lesson of the page before it. Better, as rule 3: "**Choose all your bets on one match together.** A lay of one outcome is one bet on all the others, and it may cost less than the backs. And a bet that pays only when you have won already counts for less."

**S5. 10.4 and 10.6 together say: sell options.** 10.4, in bold: "The seller of an option wins in the long run if the years move less on average than the price paid for, and loses if they move more." 10.6: the years "move the fund by \$11.13 on average", "But \$8 pays for a move of \$16." So the seller wins in the long run, and no later page takes this back.

Two things are missing. The first is the stake, which is what the whole series is about. Take 10.4's own seller, with one wild year in four. The years move less than the price pays for. But a seller who sells so many options that a wild year costs 60% of their money shrinks by 0.032 a year, and after 200 years they are ahead with a chance of only 0.19. (Kelly would risk 25%.) The second is the crash. If the fund ends at \$35, as in the worst year of the wilder bag, the seller loses \$24.50 on an option sold for \$8, and in that bag they lose \$0.83 a year on average (from the 1.397 on the page). Better, on 10.4: "**The seller of an option has the edge if the years move less on average than twice the price, and the buyer has it if they move more.**" And one more sentence on 10.6, after "it makes you pay for its fear": "Then why not sell it? Because then you bet that the crash never comes: if the fund falls to \$35, you lose \$24.50 on an option that you sold for \$8."

**S6. 10.8, rule 3, against 10.5 and 10.6.** 10.8: "If an option earns a place in your split, it is by its insurance." 10.5, sentence 2 of the summary: "and then it buys the option for the loan inside it." And on 10.6 the program buys options at \$8 for an edge of 6%, 9.4% and 12%, where the insurance is far too dear. There it is the loan. Better: "If you don't trust your edge, an option can earn its place only by its insurance."

**S7. 10.7 and 10.8: the one cent is told as history.** 10.8, line 7: "With the real prices a believer won all four games of 18 years, but started in 2000 the same believer kept one cent" (also the subtitle, the heading and sentence 2 of the summary on 10.7). The text of 10.7 says "We don't have the prices of those options, so let us say that each of them cost \$10". And its closed box says that with the program of Part 10.5 "they would have 15 cents left". Better: "With the real prices a believer won all four games of 18 years. Started in 2000, with options at an assumed \$10, the same believer would have kept one cent".

**S8. 11.3: the start of Cover's program.** "Start with any split, say a seventh of your money in each bet." and "Cover proved that your growth rate never falls from one round to the next, and that the shares close in on the best split." A share of 0 stays 0, because every round multiplies the old share. With everything in the pocket at the start, the page's own program ends with everything in the pocket, and with a growth of 0. The best split of the backs (84.4%, 9.8% and 5.8%) also stays as it is, at 0.0045 and not at 0.0087. That is a trap for a student of computer science, because the answer to exercise 5 ("and the split stays as it is") makes standing still look like the sign of the best split. Better: "Start with a split that puts something on every bet, say a seventh of your money in each."

### Minor

- **S9. 10.2.** "There is one thing, and it holds for every bet." and "*Winning* means here that the bet pays anything at all." Stocks always pay something, so their ceiling would be 100%. But the best stake of Part 9.2 is 270%, with a loan. Better: "it holds for every bet that can lose your whole stake".
- **S10. 10.2.** "A stake far above the ceiling is worse still." That is right for the first row of the table. On the bet of the third row, 20% and 30% still grow (at 0.103 and 0.021), and on the bet of the last row even 50% grows (at 0.688), as the closed box says. Better: "And far above the ceiling even a wonderful bet can ruin you."
- **S11. 10.4, title and bold rule, against 10.6.** 10.4: "The price of an option tells you how wild the Market thinks the year will be." 10.6: the Market "makes you pay for its fear", and the house insurance of exercise 2 costs \$1,000 and pays back \$600, though nobody thinks that one house in 300 burns down. So twice the price is a forecast with a fee on top. One sentence on 10.6 would do: "So twice the price is not a pure forecast. A fee for the fear is in it."
- **S12. 10.5, summary.** "and year after year stocks pull ahead, slowly." In four years out of five the option does better. The chance that stocks are ahead is 0.20 after one year, 0.60 after ten and 0.59 after a hundred, and the closed box says that at first it doesn't climb. Better: "and over very many years stocks pull ahead."
- **S13. 10.6, the \$5.57.** The subtitle, a heading and the summary give it to the cent, and the summary says that \$8 is "far more than its right price". The doubt stands only in a closed box of 10.7: the 8,264 years overlap and tell no more than 33 separate years, and years made of single days (the bag of Part 9.2) give \$7.36, so that \$8 is only 9% too much. If I draw 33 separate years, the right price comes out anywhere from \$3.75 to \$7.63, and in one bag out of six the doubter's program buys options at \$8 *(stand-in)*. After 10.2, the reader takes 8,264 slips for plenty. One sentence on 10.6 would do: "(These years overlap, so they tell us no more than 33 separate years would.)"
- **S14. 10.6, exercise 5.** The table gives 139 years, and the answer says 154 (see step 2).
- **S15. 10.7.** "A low price is no bargain if the Market expects a quiet year, and the Market is right." The example doesn't show this. If the fund had moved by the same 7%, but up, the \$5.45 would have become \$7, and the believer would have won 17%. What hurt them was the direction. Better: "A low price only says that the Market expects a small move. It doesn't say which way."
- **S16. 10.8, rule 3, against the table below it.** "So 20% of your money in options is a bet as large as 120% to 140% in stocks." In the table the worst year leaves \$80 with 20% in options, and \$50 with 100% in stocks. The rule is about the small moves of a day. Add: "(In a crash it is smaller, because you can't lose more than the 20%.)"
- **S17. 10.8, first row of the table of random variables.** "${P(D_{\text{option}} = d_i) = 1/18}$", "for each of the 18 slips". Five slips say \$0, so $P(D_{\text{option}} = 0)$ is $5/18$, and the closed box says so. Say "each slip has the chance 1/18, so \$0 has the chance 5/18".
- **S18. 11.1, closed box, against 10.5.** 11.1: "all of his theorems hold for them." 10.5: "The theorems of Parts 3 to 6 are true for all such games". The theorem about the deadline, in Part 7, is for the coin at even money. Better: "the theorems of Parts 3 to 6 hold for them".
- **S19. 11.4, sentence 2, "Any odds".** "twice the stake brings twice the gain but four times the drag, so at about twice the best stake the growth is gone". Part 2 said "about quadruples". On the long shot of 10.2 (\$100) the drag is 2.3 times as large, and the growth is gone at 3.5 times the best stake. For the lay of 11.1 at a chance of 5%, it is gone at 1.5 times (60% and 90%). Better: "twice the stake brings twice the gain but about four times the drag, so far enough above the best stake even a good bet makes you poorer".
- **S20. 11.4, sentence 6.** "nobody is more than a few tosses faster than Kelly on average". That is 4 tosses on the 60% coin and about 45 on a 51% coin (of 69,000 on the way to \$1,000,000). Better: "nobody saves more than a tiny part of Kelly's time on average".

### Tested, and true

The ceiling of 10.2, also with interest or with stocks in the pocket, and "Twice the stake wins at most twice as much". The same bet of 10.3. Half of the average move on 10.4. On 10.6 the insurance of the house, and that 5% in options costs less than either of the two mistakes. On 10.8 "no other split in the table does that", and both tops in the lab. On 11.1 the rule for lays and the table of won lays. Half the stake helps there if you are off by 2.5 or 5 points. (It doesn't always, as Part 9.4 has said. If you believe 2.5% and the truth is 10%, half of the 80% still loses.) On 11.2 "Never back and lay the same outcome at once" and the half of the growth. On 11.3 the cheaper lay, for each of the three outcomes, the 0.97 and the 0.985, the two or three draws in ten matches, and that both sides are never slower than backs only, for 170 other beliefs. On 11.4 the table with the half stakes and the three lab steps.

---

## Step 5. The verdict

### Part 10

**To a friend, in five sentences.** An option is a ticket that lets you buy a piece of the stock fund at the end of the year for today's price: it is worth nothing if stocks don't rise, and several times your money if they rise a lot. However big the prize is, you never put more into such a bet than your chance that it pays at all. Inside the option there is half a piece of the fund with a hidden loan, and an insurance that helps in wild years and costs you in quiet ones. The price tells you nothing about whether stocks will rise; twice the price is the move that it pays for, and since 1993 that was more than the fund usually moved. A gambler who bought what the program said won four games out of four and would have kept one cent from 2000 on, so if you can't tell how wild the years will be, you buy none, or very few.

**What most needs work, worst first.**

1. **When does an option belong in my split? Three pages give three answers:** for the loan (10.5), if the price is right (10.6), only by its insurance (10.8). Take the bold off the rule of 10.5 and add "where one year in five is quiet". Then 10.6 has nothing to take back, and rule 3 of 10.8 needs one clause more, "If you don't trust your edge" (S1, S6).
2. **The open box of random variables on 10.8.** Close it, like the table of letters below it. Then the lab and "Up to now you were the buyer" come right after the seven lines.
3. **The rule for buying, on 10.6 and in rule 1 of 10.8.** Put "with the edge taken out" into the rule itself (S2).
4. **The last section of 10.6.** Keep the paragraph that starts with "If you buy only stocks, and the years get wilder" and the bold line, and leave the table to 10.8, which has the same rows. Use a part of the space for "Then why not sell it?" (A20, S3, S5).
5. **The seller's rule on 10.4.** "twice the price" for "the price paid for" in the heading, the rule and the summary, and "has the edge" for "wins in the long run" (A14, S5).

**Page by page.**

| Page | The one idea a week later | Clarity | Ease | Wish to go on |
|:--|:--|:-:|:-:|:-:|
| 10.1 | It pays many times its price, or nothing, and if you are all in, one empty January ends it | 9 | 9 | 9 |
| 10.2 | However large the prize, never more than my chance of winning | 9 | 8 | 8 |
| 10.3 | An option is stocks with a hidden loan | 8 | 7 | 8 |
| 10.4 | Twice the price is the move, and not the direction | 8 | 7 | 7 |
| 10.5 | Add up all bets for every outcome, then take the log | 7 | 6 | 6 |
| 10.6 | It costs \$8 and is worth \$5.57, but an insurance can be worth more than it pays back | 7 | 5 | 6 |
| 10.7 | Won four out of four, and one cent from 2000 | 9 | 8 | 8 |
| 10.8 | None, or very few | 6 | 5 | 6 |

(On 10.8 the rules alone are an 8 for clarity, and the box a 3.)

**Where this reader most likely stops.** On 10.8, right after the bold line "Never more than your chance of winning, nothing if the price is far above the right price, and if you can't tell, none or very few." They have the answer. Then come seven lines that repeat it and a wall of formulas, so they never reach "Up to now you were the buyer", the section that leads to Part 11. The second risk is the middle of 10.6, where the last page's rule is taken back.

**The two best moments.** 10.2: "And now look for the prize in these two lines. It isn't there!" And 10.3: "Do you see it? This is what you would have if you had put all your \$100 into stocks."

### Part 11

**To a friend, in five sentences.** On a betting exchange you can take other people's bets, and to take a bet on Bea is to bet on Ana. Your stake is then the money that you can lose, and the best share of it is one minus your chance times the odds. For a long shot that can be most of your money, so a small mistake about the chance is dangerous, and you put up half. The exchange shows two odds, and between them you do nothing, and a commission of 5% can eat half of your growth. On a football match one lay can beat several backs, because it is cheaper, and because a bet that pays when you have won already is worth less to you.

**What most needs work, worst first.**

1. **The order of 11.4.** Give the farewell a page of its own, or at least close the eight-row box above it. Now the end of the series stands below the hardest table of the part.
2. **Rules 1 and 3 of 11.4 against 11.3.** Make rule 3 "Choose all your bets on one match together" (S4).
3. **The second half of 11.3.** Move the paragraph about the commission and the section "After a thousand matches, the lay is ahead" into the closed box about the long run, and change "Start with any split" (A30, S8).
4. **"On average it counts as just 1." on 11.3.** Add the one line $0.78/1.08 + 0.22/0.792 = 1$ (A29).
5. **The screen at the top of 11.2.** Say who offers what: "The best layer offers 1.80, and the best backer holds out for 2.00." (A26)

**Page by page.**

| Page | The one idea a week later | Clarity | Ease | Wish to go on |
|:--|:--|:-:|:-:|:-:|
| 11.1 | To lay Bea is to back Ana | 9 | 8 | 8 |
| 11.2 | Between the two prices do nothing, and 5% can take half | 8 | 8 | 7 |
| 11.3 | A bet counts for less if you have won already | 7 | 5 | 6 |
| 11.4 | Kelly's stake, and half of it if I am not sure | 7 | 5 | 7 |

(On 11.4 the rules are a 9 for clarity, the box a 2, and the farewell an 8.)

**Where this reader most likely stops.** On 11.3, at "A program finds the best split". The lesson has just landed ("An edge is not enough."), and a third program with a new algorithm and seven lines of output looks like more work for the same point.

**The two best moments.** 11.1: "Read that last sentence again, and forget the stranger." And, also on 11.1, the table of the won lays with the sentence after it, "You have nine."

### The farewell, as the end of a long book

It ends well. The one line to keep is the right one: "Work out Kelly's stake, and if you are not sure of your chances, bet half of it." The last paragraph comes back to the friend and the coin of Part 1, and "Enough to grow. And never so much that you can't play on." is the best prose of the page. Nobody should touch it, or the last line.

Three things weaken it.

- **Its place.** It comes after five rules, three lines, eight rows of formulas and a lab, all about an exchange. A reader who has come through eleven parts should find it on a page of its own.
- **Its order.** Eleven sentences, then the one line, then a reading list, and only then the closing paragraph. Put the four roads before the eleven sentences, or into the workshop. Then the one line leads straight to the coin.
- **Three of the eleven sentences say too much:** the second (S19), the sixth (S20) and the tenth (S2).
