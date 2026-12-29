# Rookies 2.0: the receiver model at every position

Filed Dec 22 2026, 7:17 am Chicago, before any RB, TE or QB class of 2011–2023 was scored with it. Side project. Nothing on the January list moves: the frozen Year 2–3 challenger isn't
rerun, the 2024 class stays shut, and 2025–2026 aren't scored.

**Owner, Dec 22:** "We are going to put these new rookie models on the website as a Nesta tab under the current rookies page. We will call our rookies 2.0 beta." And: "I want the model based on B2S, but I
also like to include a career hit rate to add more context to a player and their career."

## The model
The receiver model of ../wr_rookie_b2s (its plan, test and red team are there), **unchanged**. Nothing is chosen or tuned on RB, TE or QB. Only the facts of a position differ:

| | Hit | Points | A season counts | Shown as a rookie |
|---|---|---|---|---|
| WR, RB | B2S 14+ | PPR | 7+ games, weeks 1–17 | points per healthy game |
| TE | B2S 12+ | PPR, 1.5 a catch | 7+ games, weeks 1–17 | points per healthy game |
| QB | best single season of Years 1–3, 20+ | 6-point passing touchdowns | 8+ games | points per game played |

QB is per game played because a rookie who sits behind a starter isn't being judged. On 1999–2010 the two ways score about the same everywhere (dev.txt).
Draft-day odds are the Prospects 2.0 Beta tab's, held out twice, as in the receiver test.

## Graded against, classes 2011–2023, rookies with 2+ games, each class held out
- **R, the live rookie page's model converted to the same target:** its own inputs, shape and strength at each position (TE from 2013, where its snap counts start).
- **The fair rival (Fable's point on the receiver test):** a plain logistic on draft-day odds, points a game, and Year 1 as the target counts it. R never sees Year 1's points at WR and TE, so beating R alone doesn't show the form is better.
- Draft-day odds alone.

## Rule, one test a position (k = 3; the receivers' test is already in)
Log loss at the hit mark, season end, new minus R:
- **Better:** lower, its 90% range (classes redrawn) below 0, better in more than half the classes, and lower on average over Games 4–15 and season end.
- **Leaning better:** lower in both, with the range through 0. Anything else is level or worse.
- Any claim also states the result against the fair rival.

**What the tab shows:** the new model where it is better or leaning better, otherwise R. Either way the tab says which, and how it did.

## Beside the B2S odds
- **The next two years alone** (Years 2 and 3 averaged; QB: the better of the two), from the same paths.
- **His career number:** the chance of a hit season (8+ games) at any point. It is the chance he has done it by the end of Year 3, from the same paths, plus the chance that someone who hasn't does it later: a
  logistic on draft-day odds and points shown, fit on players of classes 2011–2020 who hadn't hit by Year 3 (later classes haven't had the time). Checked on classes 2011–2020. Shown only if what it said adds up to
  within 20% of the players who did it.

## The locked file
The 2024–2026 rookies' odds are locked when the tab is built, **for the record only**: whatever they show, no model changes because of it (Fable's caution on the receiver file, which this note covers too).

## Where I'd look hardest
1. QB: 30 hits, and Year 1 can settle the answer alone. A good score there may be mostly that.
2. TE: 14 hits, 11 classes for R.
3. The career number leans on classes whose careers are still going.

## Amendment 1 (Dec 22, 7:19 am Chicago): the career number
The four tests ran once and stand. The career number as filed failed its own check: on classes 2011–2020 it said 45 receivers and 20 tight ends would have a hit season, and 58 and 26 did (RB 48 against 50, QB 30
against 33). The owner asked for the number, so it's made a plainer way instead: an ordinary logistic on draft-day odds and points shown, fit on classes 2011–2020 with the graded class out, or 100% once a finished
rookie year was already a hit. Same check. It is context beside the B2S odds, no verdict uses it, and the tab never shows it below them (two seasons averaging the mark means at least one reached it).

## Amendment 2 (Dec 22, 8:43 am Chicago): QB shows the live model
Made after the results were in, so it is the owner's call and not the filed rule's. He made it on Fable's review of the graded run. The verdicts and the scorecard stand as graded.
- **Why:** a 20+ rookie season is already the QB hit. For those quarterbacks nothing is left to predict: the new model says 100% and the live one, a logistic, said 54% to 96%.
- **What changes:** the comparison that picks the model for the tab counts only rookies whose answer is still open at season end. At WR, RB and TE that is everyone, because B2S needs a second season. At QB it leaves out 11 of 84,
  and on the other 73 the new model is behind (error 0.4424 against 0.4240, +0.0184 [90% -0.0423, +0.0779]; after_review.txt).
- **So QB shows the live model, converted,** and a finished 20+ rookie year is marked as done.
- **TE stays on the new model** (the owner's answer the same morning): its lead isn't proven, and none of it comes from settled players.

## Amendment 3 (Dec 22, 1:35 pm Chicago): the career number during a season
Filed with its code (`career.py`, `career_test.py`) before the new number is scored on any class of 2011–2023. The owner asked for it ("correct it and then push").
- **What's wrong.** Amendment 1's number is one logistic on draft-day odds and points shown. It doesn't know that a season is about to end as a hit, and a rookie season at the mark is a career hit already.
- **What I had seen, on 2011–2020, before writing this:** rookies at the mark with 6+ games played. After team games 14 and 15 it said 84% and all 44 did it; after 12 and 13, 84% and 99%; after 8 to 11, 85% and 95%. Below the mark it was about right (26% to 29%, against 27% to 32%).
- **The new number:** the chance this season becomes a hit, plus the chance it doesn't times the chance a later one does.
  - *This season:* the points he has are known; only the team games left are open. Does he play each one: a logistic on whether he played the last one and the share he has played, on every rookie game of the other classes. How many points: his average, pulled toward his draft-day odds as in the
    model, with a spread that grows with it. Nothing in it is set by hand: every rate comes from the other classes.
  - *A later one:* Amendment 1's logistic, fit on classes 2011–2020 whose rookie year wasn't a hit.
  - After the season it is Amendment 1's number exactly, so no past class's career line on the page changes.
- **Worked out on classes 1999–2010** (one form, no choice between versions; draft slot stands in for draft-day odds there): error 0.3391 to 0.3379, better in 5 of 12 classes. Where it said 90% or more that this season would be a hit, it said 98% and 96% did; at 75–90%, 84% and 82%.
  A game's spread per point of average is about the same from 3 points a game to 20, which the form needs.

**Rule, one test, each class held out, team games 4–15:**
1. All positions together, classes 2011–2020, every rookie counting once: its error is lower than Amendment 1's.
2. At every position what it says adds up to within 20% of the players who did it (Amendment 1's check).
3. Rookies at the mark with 6+ games played, after team games 12–15: what it says is within 10 points of what happened.
4. The part for this season alone, classes 2011–2023: where it says 90% or more, at least 85% did; where it says under 10%, at most 10% did.

If all four hold, the page shows it. Otherwise Amendment 1's number stays and the README says where it runs low. The B2S odds, tiers and verdicts don't use it, so they can't move.

## Amendment 4 (Dec 22, afternoon, Chicago): what an opened rookie shows
The owner asked for the colored row of marks in place of the list of facts under a rookie's name, and for his projected B2S. Written with `ladder.py`, before either new number was seen. No model changes and no verdict is touched.
- **His own odds, not his tier's.** The screenshot he sent is the A tier's record from the bottom of the page. The opened row uses the same marks and colors with this rookie's odds, from the model his position already shows.
- **Career at every mark:** Amendment 1's model fit at each mark instead of only the hit. A mark is shown only if, on classes 2011-2020, the number of players it said is within 20% of the number who did, or within 3 players. A mark that fails is blank at that position.
- **Projected B2S** (QB: best season): the middle of the model's outcomes, the number he is as likely to beat as to miss. So it agrees with his odds: at the mark or above exactly when they are 50% or more. It is fixed as the middle, not the average, before any score.
  It is shown whatever the test says, because he asked for it, with its average miss beside it. The test says how far off it is, class held out, and whether it beats a straight line on rookie points a game.
- Trial runs before filing: `--shuffle` once (whole outcomes dealt to the wrong rookies, Year 1 with them): it runs, and most career marks fail the check, as they should. No real number was seen.
- Changed after the first run (Dec 22): the career marks are six separate fits and can cross for one player (a 7th-round back read 6.9% at 12+ and 8.2% at 14+). The first code pulled the hit's number down to fix it, which moved a number already on the page.
  Now the hit's number stays put and the other marks give way to it. Nothing else changed, and the projections are untouched.
- Changed after the second build (Dec 22): `../beta_confirm/rookies.py` put Jeremiyah Love at 13.3 where this said 15.6. At RB and QB the live model is a separate fit at every mark, and neighbouring marks jump (Love: 72% at 13+, 34% at 13.5+, 56% at 14+), so the projection hung on
  which in-between marks were asked. Now RB and QB use even marks only, the six on the page among them, with straight lines between. So the projection can be read off the row. WR and TE are untouched: their model gives one whole set of outcomes. The reason was the jump, not the score; both scores are in the README.
- Moved onto Amendment 3 (Dec 22): it was filed as Amendment 3 the same hour as the one above, on its own branch. The career marks are now that amendment's number at each mark, not Amendment 1's. The check is asked twice: at the season's end as before, and after team games 4-15 on average, for rookies with 4+ games.
  Written before the new in-season totals were seen.

## Amendment 5 (Dec 28, evening, Chicago): What's next, a second way to sort
The owner asked for the order from the Rookies 2.0 order lab (`../rookies_v5`, branch `swarm/dec-updates`) on the tab now. Filed with its code (`nextup.py`) before this code has scored anything. No odds, tier or projection changes, and the tab still opens on the odds.
- **The number:** the B2S he is expected to put up over Years 2-4: his best two of those seasons, averaged. A straight line on his draft-day odds and his points a game pulled toward them. A year that doesn't count is a 0. WR, RB and TE only: at QB it ordered worse.
- **What I had seen before writing this:** the same line at the end of the rookie year, classes 2011-2023, graded on Years 2-4: WR +0.7, RB +1.4, TE +4.1 more pairs right in 100. By the lab's filed rule TE passed, barely, and WR and RB did not. **Its form was picked after those results.**
- **What nobody has seen:** how it does during the season, which is what the tab shows now.
- **The test here:** after each of team games 4-15, against the tab's own odds at the same game. Rookies with 2+ games so far, each class by a fit without it, graded on the best two of Years 2-4 (class of 2023: Years 2 and 3, and no fit learns from it). 90% ranges by redrawing classes.
- **The rule, at each position:** it is shown during the season if (1) it puts more pairs in the right order than the odds over games 4-15 together, (2) and over games 12-15 together, and (3) the low end of its 90% range over games 4-15 is above -1 pair in 100. Otherwise this season's class gets it only once the rookie year is over.
- This shows it isn't worse than the odds at its own question. It does not prove it better. The 2024 class grades it once in January, by a rule filed first; if it fails there, it comes off.
- No result of the 2024 class or later is read.
- **Changed once, before the full run (Dec 28, night).** The first version aimed at the average of Years 2 and 3. Its run stopped after the receivers, on a check that a coin's order is right half the time: one coin is too few with this many backs (it can read 61%), so now it is the average of 60.
  What it had shown, receivers only, Years 2-3: +0.7 at the end of the rookie year, +0.1 over games 4-15, +0.4 over games 12-15, and it met the rule. Then the owner asked for a number that lines up with the Late-Round Year 2 Model, whose 2026 guide says it predicts B2S over Years 2-4. So the target is now that.
  The reason is the comparison, not the score: the order lab had already found the two targets give almost the same order. The rule is the same.

## Amendment 6 (Dec 28, late, Chicago): the odds over Years 2-4, from the first game
Owner: "When it says 80%, I expect that the player has an 80% chance at a particular points threshold in years 2-4." And: "Ours is weekly. Technically it starts week 4 but there wasn't a particular reason for that. We could start it in week 1 if you can find supporting data. Week 1 would start at what their prospect model predicts and it would adjust from there."
Filed with its code (`ahead.py`) before any real outcome is scored by it. Trial runs before filing: outcomes dealt to the wrong rookies only (`--shuffle`).
- **The question:** the chance his best two of Years 2-4, averaged, reach each of the position's six marks (QB: his best season of Years 2-4). The Late-Round Year 2 Model's target since its 2026 guide. His rookie year is what the odds learn from; it doesn't count toward them.
- **When:** at the draft, after each of his team's games 1-15 (QB 16), and at the end of the season. Every drafted rookie, played or not.
- **How:** draft-day odds, and points a game pulled toward them. The pull is learned from finished rookie years, so one game moves him little and fifteen a lot. One fit for the whole season. Three forms, each plain or stretched to match what happened; picked on the other classes only.
- **Classes:** 2011-2023, each by fits that never saw it. Graded on 2011-2022: 2023 has no Year 4. 2024 on is not read.
- **Against:** draft-day odds alone, and a plain rival (a logistic on draft-day odds and raw points a game).

**The rule**
1. All positions and marks together, games 1 to the end: in every band with 20 or more rookies (under 10%, 10-30, 30-50, 50-70, 70-90, 90+), what it said is within 8 points of what happened.
2. In the 70-90% band, the 90% range of what happened takes in what it said.
3. At every position the slope of what happened on what it said is between 0.8 and 1.25 (1 is right).
4. At every position it beats draft-day odds alone over games 4-15, and is not more than 0.002 behind the plain rival.
5. **The first week:** it starts moving after the first game from which every later week beats draft-day odds alone, all positions together. Before that the page shows the draft-day number.

If 1-4 hold, these become the tab's odds, tiers and results; the Years 1-3 odds leave the tab, and so does Amendment 5's separate number. If a position fails 3 or 4 alone, the owner is shown it before anything changes. If 1 or 2 fails, nothing is swapped.
**Weak spots, said now:** few rookies ever stand at 80%, so that claim rests on few players. These classes have been used many times. The six marks and the weeks of one rookie move together, so the counts are smaller than they look; the ranges redraw whole classes.

### What the first run found (kept in `ahead_first.txt`)
Rules 1, 2, 3 and 5 held. **Rule 4 failed** at WR (0.0027 behind the plain rival, the bar was 0.002), TE (0.0076) and QB (0.0114); RB held. So nothing was swapped.

## Amendment 7 (Dec 28, late): the plain form becomes one of the choices
**Written after that result, so this is a second look at the same classes and is weaker evidence than a first one.** The rival beat my forms because they pull his points toward his draft-day odds and then let the fit do it again. *(Wrong: see the result below.)*
- **One change:** a fourth form, `raw`: draft-day odds, plain points a game, the share of the season he has played and how much is gone. A rookie with no game to judge him by gets his draft-day points instead of a zero (the rival gave him a zero). Still picked on the other classes only.
- **The rule:** 1, 2, 3 and 5 as filed. 4 becomes: beats draft-day odds alone over games 4-15 at every position (being measured against the rival means little once it is a choice; the gap is still printed). New 6: a position that is more than 0.002 worse than draft-day odds alone over games 1-3 shows its draft-day number until game 4.
- If they hold, the odds go on the branch for Fable and Gemini, and the owner decides. No third version will be tried on these classes. January's 2024 class is the first fresh look.

### The second run (`ahead.txt`): the rules hold, and the reason above was wrong
The plain form was never picked, at any position, so the odds are the first run's to the digit. Compared form by form, each held out: the plain form is no better than the others (WR 0.1769 against 0.1749 for `three`, RB 0.2707 / 0.2656 for `points`, TE 0.2430 / 0.2410 for `two`, QB 0.3267 / 0.3244 for `three`; the rival 0.1775, 0.2716, 0.2426, 0.3223).
**The gap to the rival is the price of picking a form class by class,** which sometimes picks the worse one. It is small, it is real, and Amendment 6's rule 4 stays failed at WR, TE and QB: rule 4 passes here only because Amendment 7 asks less. One fixed form might avoid it; that would be a third look, and none is taken on these classes.
What holds either way: the odds say what happens (rules 1-3), and they beat draft-day odds alone from the first game with the positions together. At QB they don't until game 12, and are worse over games 1-3, so a quarterback shows his draft-day number until game 4 (rule 6).

## Amendment 8 (Dec 28, night, Chicago): the draft-day number, and when each position starts
From Fable's check of Amendments 6 and 7 (8cfd02c: the numbers reproduce, not ready for Gemini). Filed with its code before this code scores a real outcome; a trial on shuffled outcomes only. **What is already known** (Fable's figures and `ahead.txt`): the draft-day number the tab shows is the model's own at game 0, and against plain draft-day odds it is worse at QB (+0.0158 [+0.0054, +0.0249]) and TE (+0.0059 [+0.0007, +0.0109]); QB doesn't beat plain draft-day odds until game 12; its game 4 came from the old tab. So this is a repair, not a test, and the numbers it moves can't be called confirmed on these classes.
- **The draft-day number** is his draft-day odds with nothing else in them, refit to each mark over Years 2-4 (`plain`): the thing every week was measured against. One rule for all four positions, on one principle: before a game counts there is nothing else to know. It also stands until a position's odds start to move. If the model's own number is shown better at WR or RB (its 90% range wholly below 0), that is put to the owner.
- **When a position starts:** rule 5 read position by position: after the first game from which every later one beats draft-day odds alone at that position. It replaces rule 6. From the filed table that is WR, RB and TE after game 1, QB after game 12.
- Rules 1 to 3 are read again on the odds **as the page shows them**. If one fails, nothing is swapped.
- `ahead.txt` now also prints rule 4 as first filed. It failed at WR, TE and QB, and this doesn't change that.
- The 80%+ group is printed with its count by position. No bend or cap is fitted: Fable tried one and it didn't help.

## Amendment 9 (same filing): which number the tab opens sorted by
The owner: "Optimize our rookie 2.0 and prospect 2.0. I want to be able to check it with draft capital and JJ to see how we compare." The tab opens on the odds of one mark, while each rookie's place in his class is by the projection (the middle of his odds). On Prospects 2.0 sorting receivers by one mark cost about 3 pairs in 100.
- **Read:** pairs of one class in the right order (`nextup.pairs`), classes 2011-2022, every drafted rookie: the projection against the odds at the hit mark; both against draft order, at the draft, after games 1, 4, 8, 12, and at the season's end. Six-mark points too, reported only.
- **The rule:** the tab opens on the projection unless it is shown worse than the odds at any position (95% range wholly below 0) over games 4-15 or at the season's end, or comes out below them there with the four positions together. No odds, tier or projection changes either way.
- **Shown on the page:** how the order does against draft order, better or worse, by position, and each rookie's place by us beside his place in the draft.

## Amendment 10 (Dec 28, night, Chicago): the draft-day odds behind these odds use all six marks
**How it came up.** Amendment 9's run printed something new: on draft day the tab's receiver order is **worse than draft order** (80.0% of pairs against 81.5%, -1.5 [95% -3.1, -0.1]). The cause is known. Everything here starts from one number, his Prospects 2.0 odds of 14+ in Years 1-3, and that single mark is the one that orders receivers badly (`../prospects_v3/plans/order.md`: six marks are 3.2 pairs in 100 better).
- **One change:** that number becomes his chances at all six marks: the points they add up to as a share of the top mark, as log-odds (`draft_day`). Same prospect models, same held-out-twice rule, same forms and pull. Nothing new is learned about him.
- **Read** (`prior.py`): the new odds against the present ones as the page shows them, at the draft, over games 1-3 and 4-15, and at the season's end.
- **The rule, all of it:** (1) the four positions together, from the draft to the season's end, error no higher; (2) no position shown worse in any of the four spans (90% range wholly above 0); (3) the receivers' draft-day order better than now; (4) rules 1 to 3 of Amendment 6 hold on the new run; (5) Amendment 9's rule still opens the tab on the projection. If any fails, the one mark stays and the page keeps saying how the order does on draft day.
- **What to expect, said now:** receivers better at the draft and in the first games, little after that; running backs unchanged (one score sets every mark).
- One look, no second version on these classes. The fault was found on the same classes it is mended on, as at Prospects 2.0.

## Amendment 11 (Dec 29, morning, Chicago): average the forms instead of picking one
The owner, Dec 29: "find ways to make our rookie 2.0 and prospect 2.0 models better. I don't want theories, I want things that actually make our model better." This overrides the line above that no more looks are taken on these classes; it doesn't make them fresh. **It is a further look at used classes, so weaker evidence than a first one.**
- **What is known:** `learn` picks one of eight ways for each held-out class. A plain rival beats the picked one by 0.0037 at WR, 0.0100 at TE and 0.0112 at QB over games 4-15 (Amendment 10's run), though each form by itself is as good as the rival. So the price is in the picking. The same rival would beat draft-day odds at TE and QB, where the page now holds still.
- **`mean`:** the plain average of the four forms' odds, then the same one stretch as now, learned on classes the fits hadn't seen. Nothing is picked and there is no new number to set.
- **`shared`:** the same with a fifth form: one fit for all four positions together. Marks and points are counted from each position's own hit mark (TE 12, WR and RB 14, QB 20); each position keeps its own level and shares what a draft-day chance and a point a game are worth. The reason: 20 tight ends and 29 quarterbacks are few to learn that from.
- Everything else is as it was: draft-day number, pull, classes, held-out rule, and Amendment 8's rule for when a position starts, read again on the new odds.
- **Read** (`mean.py`): the odds as the page would show them against the odds as it shows them now.
- **The rule, for each of the two (two looks, so 97.5% ranges in 1):** (1) four positions together, Game 1 to the season's end, error lower with its range wholly below 0; (2) no position shown worse (90% range wholly above 0) over games 1-3, 4-15 or at the end; (3) rules 1 to 3 of Amendment 6 hold on its own run; (4) order by six-mark points, four together, no lower over games 4-15 and at the end; (5) Amendment 9's rule still opens the tab on the projection; (6) better in 8 or more of 12 classes. If both pass, `mean` is used unless `shared` is shown better than it (90%). If neither passes, nothing changes.
- **The hold.** The owner chose this morning to hold tight ends all season and quarterbacks to Game 12 because their games hadn't been shown to help. If the winner's start comes earlier by the same rule, that goes back to the owner with the numbers.
- **Trial before filing:** one class at TE on dealt-out outcomes (`--shuffle`'s), to see it run. No real outcome was scored by either.

### What the run found (`mean.txt`, `mean_run/`): neither passes, both by a hair
`mean`, four together, Game 1 to the season's end: error -0.0044 [97.5% -0.0091, **+0.0003**], better in 11 of 12 classes, so **rule 1 fails**. **Rule 5 fails** too: over games 4-15 the projection orders 0.04 pairs in 100 worse than the odds, so by Amendment 9's rule the tab would open on the odds. Rules 2, 3, 4 and 6 hold. `shared` is the same story (-0.0046 [-0.0097, +0.0002], 9 of 12) and no better than `mean`, so the fifth form is dropped.
By the filed verdict nothing changes. What it did find, for the owner to weigh:
- At the end of the rookie year the error is lower at WR (-0.0101 [90% -0.0129, -0.0075]), TE (-0.0201 [-0.0322, -0.0110]) and QB (-0.0153 [-0.0367, +0.0018]) and the same at RB (+0.0005); four together -0.0096 [-0.0127, -0.0070]. Order +0.64 pairs [95% +0.28, +1.00].
- RB is where it doesn't help in season (+0.0027 [-0.0027, +0.0079] over games 4-15). There every class had picked the same form, so there was no price to win back. **Said after the result.**
- Rule 4 as first filed in Amendment 6 (no more than 0.002 behind the plain rival), which has failed at WR, TE and QB since then, holds at all four.
- By Amendment 8's rule tight ends would move from Game 1 and quarterbacks from Game 3. Moving beats draft-day odds at TE by 0.0107 over games 4-15, but its range is [-0.0301, +0.0080]: leaning, not shown. Quarterbacks' Game 3 isn't steady: chosen without the class it is graded on it lands anywhere from 2 to 12, and over games 1-15 it is worth -0.0004.

**Corrected after Fable's check (Dec 29). The verdict above stands as filed; rule 1 asked two questions at once.** The averaged run started tight ends at Game 1 and quarterbacks at Game 3, the picked run held them, so -0.0044 mixes "average or pick" with "move or hold". With both on one start (`mean.py --like mean_run`, `like.txt`; said after the result, no rule hangs on it):
| Averaged against picked, Game 1 to the season's end | Error [97.5%] | Classes lower |
|---|---|---|
| both from Game 1 | -0.0053 [-0.0079, -0.0029] | 12 of 12 |
| both on the holds (TE all season, QB to Game 12) | -0.0023 [-0.0039, -0.0008] | 10 of 12 |
| both by the averaged run's own starts | -0.0051 [-0.0076, -0.0029] | 12 of 12 |

Fable reproduced the run, found no leak, and tested the plain doubt that averaging only makes odds more careful: the averaged odds also beat a shrunk version of the picked ones (-0.0053 [-0.0085, -0.0022]).

## Amendment 12 (Dec 29, morning): one fresh read, the class of 2023
Filed with its code (`fresh23.py`) before this error has been read. The class of 2023 has no Year 4, so Amendments 6 to 11 graded nothing on it but the season-end order in `ahead.txt` (13 classes, 2023 among them). It has two finished seasons after its rookie year.
- **Read:** the averaged forms (`mean`, all four positions, as run) against the odds the page shows now, error over the six marks from Game 1 to the end, on Years 2 and 3. A mark not reached yet can still be reached in Year 4, so whichever form says less is favoured a little; what each said is printed.
- **The rule:** higher error with the four together, and the averaged forms are dropped. Lower, and they go to the owner with Amendment 11's two misses stated. About 80 rookies can contradict it; they can't prove it.

**Result (`fresh23.txt`): lower, so they go to the owner.** 80 rookies: error -0.0014 [90% -0.0095, +0.0067], order +0.64 pairs in 100. TE was worse (+0.0096) and WR better (-0.0077). It doesn't contradict the averaging and is far too small to confirm it.

## Amendment 13 (Dec 29, morning): the averaged odds go behind the beta page on this branch, with the owner's two holds
**This isn't a pass.** Amendment 11's rule failed by a hair (0.0003 in rule 1, 0.04 pairs in rule 5) and that verdict stands. It is a choice made after the result, written down as one:
- **The averaged odds** (`SHIP = "mean"` in `ahead.py`). Fable, asked for a view after the check: use them. The like-for-like rows above are the reason. **The owner said yes** (Dec 29, 7:22 am, told that it missed its rule by a hair). `SHIP = "pick"` and `HOLD` as it is give the page as it was planned the night before.
- **The holds** (`HOLD`): tight ends show their draft-day number all season and after it, quarterbacks until Game 12. The owner's word this morning ("hold"), said before the averaged run was in. Fable: keep both. The averaged odds lean toward moving tight ends (-0.0076 over games 1-15; -0.0138 [90% -0.0345, +0.0065] at the end; the start is Game 1 in the full sample, 1 to 7 without a class), which isn't shown, so that also goes back to the owner.
- **Not position by position.** The averaging helps WR, TE and QB and not RB (+0.0025 over the season). Taking it only where it helped would be picking by the result.
- **The list opens on the odds,** by Amendment 9's rule as filed, read on this run: the projection is 0.02 pairs in 100 behind over games 4-15.
- **What tests it:** the class of 2024, once, in January, by a rule filed first (Amendment 14): averaged against picked, both on one start, and tight ends moving against tight ends held. In January it has Years 2 and 3 only, not Year 4. Until then every number here comes from classes used many times.
- **The start rule also reads the season's end** (Fable): a position starts after the first game from which every later one *and the end* beat draft-day odds alone. It changes no start here.

## Amendment 14 (Dec 29, morning): tight ends move once, after the season; and the class of 2024 locked for one read in January
**The tight end call is the owner's** ("Go with Geminis opinion", Dec 29, 7:31 am, after seeing three choices). `HOLD["TE"] = AFTER`: a tight end shows his draft-day odds all season and moves once, when his rookie year is over. This replaces "tight ends never move" in Amendment 13. Quarterbacks still wait for Game 12.
- **For it:** tight ends' gain sits at the season's end. Over games 1-3 the order gets no better with his games (83.4% of pairs to 83.2%), at the end it does (six-mark points 83.4% to 86.2%), error -0.0138.
- **Against it:** it isn't shown. The end's error range is [90% -0.0345, +0.0065], it rests on 20 hits in 168 tight ends, and the choice was made after the numbers were seen. Fable said hold (asked before this middle choice was on the table); Gemini Neon said move once, at about 60%.
- **The page after it:** season-end order 85.8% against the draft's 82.9% (+2.8 pairs in 100 [95% -0.6, +6.2], better in 8 of 12). 199 of 221 tight end rows change, no 2026 rookie among them. Averaged against picked on these starts (`like.txt`): -0.0025 [97.5% -0.0042, -0.0009], 10 of 12 classes.

**The January read** (`january24.py`, filed here with the odds it will grade: `locked24.csv`, `locked24.sha256`). Every drafted QB, RB, WR and TE of 2024, his draft-day odds and his odds after each game of 2024 and at its end, by the averaged forms and by the picked ones, from fits on 2011-2022. No 2024 result has been read past the rookie year.
- **What can be graded:** in January the class of 2024 has Years 2 and 3 (2025 and 2026), not Year 4. So this grades his best two of Years 2-3 averaged (QB: his better one) against odds made for Years 2-4. Odds that say less are favoured a little, and that is the same for both sides of each comparison. The class of 2023 is read the same way beside it, on its held-out odds (it was read once, Amendment 12).
- **Half of it can be read already** (Fable's point, Dec 29; written here before January). By these same rules the class of 2023 alone (80 rookies, 15 tight ends) gives: rule 1 -0.0039, averaged stays; rule 2 split, error +0.0019 worse and order 82.9% to 85.9% better. So 2023 already leans rule 1 toward "stays", and rule 1 has no range: if there were no real difference it would be a coin flip with that lean. Only the 77 rookies of 2024, 12 of them tight ends, are fresh. What they say alone is printed beside the pooled answer and is told to the owner with it.
- **When:** after Week 18 is final and the 2026 season is in `<pos>_rookies.csv`. Once.
- **Rule 1, averaged or picked,** both from Game 1 to the season's end, 2023 and 2024 together, every rookie counting once: averaged error lower, it stays; not lower, the picked form goes back (`SHIP = "pick"`).
- **Rule 2, tight ends at the season's end,** moving against held, 2023 and 2024 together: error and order both worse, they are held all season and after (`NEVER`); both better, they go on moving once, after the season; split, the owner's choice stands.
- **Report only:** tight ends moving from Game 1, quarterbacks from Game 3 and from Game 12, and the class of 2024 alone. Neon said it would go back to holding if 2024's end showed error worse by about 0.015 with no better order; that line gets printed, no rule hangs on it.
- **How much this can tell** (`--power`: the same rules on every two past classes, 66 pairs of 2011-2022, on Years 2 and 3; those classes picked these forms, so real odds are lower): the averaged form stays in 63 of 66. Tight ends come out "move" in 44, split in 22, "hold" in none. 157 rookies (80 of 2023, 77 of 2024), 27 of them tight ends, can contradict a choice. They can't prove one.
- **After it:** the class of 2023 has its Year 4 in January, so it is also reported on the full Years 2-4, no rule hanging on it, before `LEARN` moves to 2023.
