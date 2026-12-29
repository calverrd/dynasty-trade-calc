# J72. The draft list again, on real prices, and the draft-night list with real errors

Owner, Dec 29 2026: "Have we tried to re-optimize our 'draft list'. Now that we are using t3 code, you've been coming up with better solutions. Make sure to try making that better, as well as the draft night version."

J65 (../draft_list) closed its weight on Dec 24 until the 2024 test. The owner's request opens it. Today's list and its locked 2024 list stay as they are; anything new is locked beside them and both are read once in January.

## Step 0. Real prices (prices.py; done before this plan was filed; where men were taken, no result read)
J65's room for 2011-2018, eight of its thirteen classes, drafted by a stand-in (NFL pick, RBs up, QBs down). MyFantasyLeague's public feed has the real thing: rookie-only drafts for 2013-2017 (18 to 61 a class) and dynasty and keeper drafts for 2011, 2012 and 2018 (5,000 to 7,400), both without drafts begun after the season's start.
out/prices.txt: the stand-in was 9.0 places off the real order over the first 36; the dynasty order is 2.9 off where both exist (5 of 5). Superflex for those years is the one-QB order with QBs moved up by a fit on 2021-2026, where both are real (1.9 places off, the stand-in 6.7, 6 of 6). 2019-2023 keep J65's orders.

## Step 1. Today's list on real prices (a record, not a choice)
J65's own `gains`, orders swapped, everything learned again on the new orders, the class itself always left out: weights 1/4, 1/2, 3/4 on the market, Years 1-3, thirteen classes, four leagues; the same with his NFL pick in place of our odds. If 3/4 comes out at or below 0 in a kind of league, the page's note has to say so before anything else is done.

## Step 2. Four ways to do better (looks; superflex = A, B and one QB = C, D judged apart)
- **H:** half and half.
- **P:** each position its own curve by place in the market's half (Fable's untried idea): Poisson, log worth = one curve for all + a shift and a slope for each position, the last two held back by a ridge. In a league with a tight end premium a TE at a given place returns more, so this is also how league settings reach that half.
- **S:** a fit on top of today's formula: Poisson with today's value as the offset and small corrections on log curve, log our worth, log what his NFL pick alone says he's worth, and position, held back by a ridge. A strong ridge is today's list exactly.
- **A:** today's values, but looking one pick ahead: take the man with the best (his value + the value of the best man likely left at your next pick), chances from the board's own race (N214). "Who to take when."
Ridge strengths come from 0.3, 1, 3, 10, 30, 100, 1000 by leaving one more class out inside the training classes (Poisson deviance), never from the class graded.
**Passes** if over today's list it is above 0 on average, ahead in 9 of 13 classes or more, the low end of its one-sided bootstrap range at 1.25% (four looks) is above 0, and its 2021-2023 average isn't below today's.
**If nothing passes in a kind of league,** the best average among those ahead in 8 of 13 or more and by a point or more is **January's challenger**: its 2024 list is locked beside today's, and it replaces today's if over fourteen classes it is ahead on average and in 9 or more, and 2024 itself isn't 5 points or more under. No such form: today's list stays and the search is over until there is new data.
If A and a value form both qualify, the two together are run once and used only if better than either.
**Reported:** Years 1-5 (classes 2011-2021); each form with the NFL pick in place of our odds; real drafts of 2021-2023 begun 5 to 21 days after the NFL draft (the owner's other leagues) and within 3 days, replayed; TEs in the first 24 of League A's list at premium 0, 0.5 and 1.

## Step 3. The night, with real errors in place of random ones (Fable's F1, F2, F5)
J71 gave our seat a randomly wrong price. The real estimate errs toward the men our odds already like (−0.36), which flatters "half". Here the room drafts by the real order and our seat by the estimate itself: J71's P4 for 2021-2023; for 2011-2020, with no experts' file, his NFL pick, position and the QB slope, fit on the other classes' real orders. One error a class, so no draws and no seed.
Forms 3/4, 1/2, 1/2 with the slide. **Rule, by kind of league:** 1/2 stays that evening's list if it's ahead of 3/4 on average here too; if not, 3/4. The slide is used only if it beats plain 1/2 on average, in 9 of 13 or more, with the low end at 5% above 0. Whatever wins, the page's "what to expect" comes from this table.

## Self-tests
Each form must change today's first 36 in at least one class. The strongest ridge must give today's order. A man with a drafted-out seat, a class with a missing order, and a league whose next pick doesn't exist are fed to the look-ahead. J65's own numbers (A +8.2, B +8.3, C +11.1, D +16.3) are rebuilt on the old orders first, or the run stops.

## Hand-set
A draft that skipped a man counts as 1.25 x its length (N215's). Rookie-only drafts from 18 a class. The ridge grid. 12 candidates looked at a pick in A. Bars as in J71.

## Where I'd look hardest for my own error
1. **These classes have been looked at many times** (J65, J71). The new prices are new; the results aren't.
2. **2011, 2012 and 2018** go by dynasty and keeper drafts, in which rookies wait behind veterans, and keeper leagues want points now.
3. **Superflex prices of 2011-2018** use today's taste for quarterbacks. Superflex rooms of 2012 may have cared less.
4. **All summer's drafts are in the averages,** August news included. The owner drafts in May.
5. **The odds were designed on these classes.** 2024 is the first clean one.

## Runs
- Before filing: prices.py (places only). smoke.py, the whole lab on results shuffled inside each class, three times (two stopped, one through); its numbers are noise by construction.
