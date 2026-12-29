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
**If nothing passes in a kind of league,** the best average among those ahead in 8 of 13 or more and by a point or more is **January's challenger**: its 2024 list is locked beside today's, and it replaces today's if over fourteen classes it is ahead on average and in 9 or more, and 2024 itself isn't 5 points or more under (for one QB, superseded by the stricter rule in "After Fable's check", point 3). No such form: today's list stays and the search is over until there is new data.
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
- Dec 29, 4:25 pm: the run, once (out/run.txt, 07d2913). No result of 2024-2026 was read.

# Results
**Step 1. Today's list on real prices: it holds in superflex and halves in one QB.** Over drafting by the real price, Years 1-3, thirteen classes: superflex +7.3% [+3.7, +10.9], ahead in 10 (J65 had +8.2 on the stand-in); one QB +6.4% [+1.1, +11.5], ahead in 9 (J65 had +13.7). With his NFL pick in place of our odds: +1.7% each.
**Step 2. Nothing passes.** Superflex: half and half -0.1, own curves by position -4.0, the fit on top -3.5, looking a pick ahead +0.0; no challenger, today's list stays. One QB: half and half +10.5 over today's list, ahead in 9 of 13, but its low end is -1.8 and 2021-2023 are 7.0 under: fails, and by the rule it is **January's challenger in one QB**. Own curves -1.8, the fit -7.1, looking ahead -0.2.
So straight down the list is as good as planning around the next pick, and league settings are best left in our half: the own-curve list took more tight ends in a premium league (3.5 of the first 24 against 1.9) and gave less.
Real drafts of 2021-2023, today's list against the managers' own picks: superflex begun 5 to 21 days after the NFL draft +9.2% (163 drafts, +8/+3/+17), within 3 days +16.1% (123).
**Step 3. The evening.** Superflex half and half (+1.3 over three quarters, 8 of 13); one QB half and half with the slide (+7.5, then +5.4 for the slide with its low end at +2.5, ahead in 9). That is what J71 built, and the slide in one QB has now passed on real errors, which Fable's check asked for (worded down below: "After Fable's check", point 2).
**What to expect that evening** (worded down below, point 1: behind more often than ahead)**:** against a seat that already knew the real order: superflex +1.5% [-14, +23], ahead in 4 of 13 classes, and one class (2014) carries the average; one QB -2.8% [-18, +12], 6 of 13. Drafting by the estimate alone: -1.3% and -21.7%. J71's "+4%" and "+19%" are withdrawn. For 2011-2020 the estimate had no experts' order and was 4.5 to 9.8 places off; on 2021-2023, with it, 3.0 to 5.0.
The loss is the price, not the list, so what helps is a real price sooner. That is step 4.

# Step 4 (filed Dec 29 2026 with after.py, before its run; where men were taken only)
**Why.** In the 600 leagues on file 2 to 6 superflex drafts a year had begun by 5 pm Central on the draft's last day, and the board's reader looks at about five times as many leagues. By 7 pm there should be real drafts under way. Today the page drops the estimate the moment three drafts are on file, finished or not, and a man those drafts haven't reached falls back on the old stand-in.
**Test.** Superflex classes 2021-2026: k drafts (1, 3, 6) begun within a day, cut off after 6, 12 or 24 picks, drawn 60 times a class; the board's own mix (N215's average, N214's 1.08) on top of (a) the estimate, (b) the stand-in, which is what the page does now; against the order of the drafts left out, over the first 36.
**Rule.** (a) is used if it misses by less than the estimate alone and than (b), on average and in 4 of 6 classes, at 3 drafts and 12 picks. The evening's list (half and half) then stays until three drafts are FINISHED, J71 look 4's own condition.
**Also in after.py, reported:** today's live file learned what a pick returns from the stand-in orders; the same list with that old curve on real prices. And the 2024 lists are locked: today's formula relearned on real prices (all four leagues) and the one-QB challenger, half and half (C, D). Their prices and odds only; no result.
**January, one QB (this paragraph was rewritten Dec 29 after Fable's check, before any 2024 result was read; as filed it asked for nine classes of fourteen and 2024 not 5 points or more under, which left 2024 almost nothing to decide):** the challenger replaces today's list only if 2024 itself is ahead. The exact rule and its code: "After Fable's check", point 3, and jan_oneqb.py.
**Where I'd look hardest here:** drafts that begin that afternoon may differ from the owner's room, and their first picks come before Rounds 4 to 7.

- Dec 29, 4:29 pm: after.py, once (out/after.txt). **Step 4 passes:** at 3 drafts and 12 picks in, 3.94 places missed against the estimate's 4.26 (6 of 6) and the stand-in's 6.06 (6 of 6). **Today's live curve is as good as the relearned one on real prices:** superflex +7.9% (11 of 13) against +7.3%, one QB +6.3% (8) against +6.4%: the live list isn't touched. `locked_2024_v2.csv` sha256 `83c2a567def626fdf21629f2da9e8690e6082aa429322b48d4940070838f860a`.

# Step 5. Our model alone (filed Dec 29 2026 with ours.py, before its run)
Owner, that afternoon: "Do we need those drafts since we use part of the market to decide our draft order? There isn't a way to optimize draft picks based purely on our model and hit rates?"
**Forms,** the room by the real order, thirteen classes, Years 1-3:
- **O:** our value alone (odds x what each outcome is worth in the league), straight down. No price of any kind.
- **OA:** our value alone decides who; the room's order only says who is likely to be left at your next pick (step 2's look ahead).
- **HA:** half and half with the look ahead.
On the evening the same with the look ahead reading the estimate in place of the real order; O needs neither, so its number is the same on any evening.
**Rule.** Against today's list, by kind of league: the bars of step 2, three looks (low end at 1.67%). For the evening, against the evening's own form (step 3): the same bars. A form that fails but is ahead on average and in 8 or more is named as such, not used.
**Reported:** real drafts of 2021-2023 (O straight down); O with the NFL pick in place of our odds; Round 1 alone, and Rounds 2 on.
**Seen before:** J65 looked at our value alone on stand-in prices (about even in superflex, ahead in one QB with a range that crossed 0); step 1 here had a quarter market at +1.0% and +14.4%.
**Where I'd look hardest:** the odds were designed on these classes, so the more weight they get, the more this flatters them. The NFL-pick line is the check on that.

- Dec 29, 4:33 pm: ours.py, once (out/ours.txt), after a dry run on shuffled results.

**Step 5's result. Our model alone can't be told apart from the market; the list beats the market; the list against our model alone isn't settled** (worded down after Fable's check, below).

| Over drafting by the real price | Superflex | One QB |
|---|---|---|
| Our model alone | +0.2% [-15, +18], ahead in 4 of 13 | +0.3% [-20, +23], 5 of 13 |
| Our model alone, waiting when he'll last | +4.2%, 6 of 13 | +10.6%, 6 of 13 |
| Today's list, three quarters price | +7.3% [+4, +11], 10 of 13 | +6.4% [+1, +12], 9 of 13 |

Nothing passes against today's list or the evening's. In Round 1 our model alone was 5.8% behind the price in superflex; today's list was 5.1% ahead. Our model gives more than the NFL pick alone (-2.3%, -13.9%).
**On the evening itself** the price is only an estimate, and our model alone does about as well as the evening's list (superflex +0.2 against +1.5, one QB +0.3 against -2.2). Nothing here shows that waiting for drafts is needed that night, or that it isn't: the ranges are 30 points wide. On real prices the list does beat the market.
Looking ahead is worth more the less the price is in the list (+4 and +10 on our model alone, nothing on today's list), because today's list already takes the market into account.

# Where this leaves the page
1. The usual list: unchanged. Its note quotes its record at real prices (record.py).
2. The evening: half and half, the slide in one QB, as J71 built. The estimate with real drafts mixed in as they come; the usual weights at three finished.
3. January: the 2024 class, today's list by J65's rule, and one QB's challenger by "After Fable's check", point 3.
Fourteen looks here (four in step 2, two in step 3, one in step 4, three forms against two lists in step 5, one regrade), on J65's thirteen classes.

# After Fable's check (Dec 29 2026: "confirmed with changes": every number reproduces, no rule moved after a run, four readings too strong)
1. **The evening (step 3) was graded mostly on a rougher estimate than the page's.** Ten of the thirteen classes have no experts' file; their error is 0.50 (superflex) and 0.54 (one QB) in log places against 0.39 and 0.31 for 2021-2023, and it leans the way our own value leans more often (correlation 0.61 and 0.67 against 0.45 and 0.37), so our half corrects less of it. (out/after_check.txt; Fable's own measure, sign turned: 0.54, 0.59, 0.35, 0.30.) The averages rest on 2014: the median class is -8 and -12. On the three classes with the page's estimate: superflex -4.5, one QB -23.0 (-25, +10, -54). So: behind more often than ahead of a room that already knows the real prices, and too wide to call. The page says that, with the last three beside the average. (No room knows them that evening, so this is a hard opponent. Both forms still beat drafting by the estimate alone.)
2. **The one-QB slide** passed with the spread that fits these thirteen classes' errors (about 0.51). The page's is 0.306, its own estimate's. At 0.306 on the same errors (out/after_check.txt, same as Fable's): +6.2, low end +1.9, ahead in 8 of 13, one short of the bar; on 2021-2023 it adds -0.2 and -0.5. It stays on the page as borderline: when the class of 2027 has results it is graded again, and it goes if it is under plain half and half over fourteen classes.
3. **January, one QB, tightened.** Half and half is already ahead in 9 of 13 at +10.5, so the rule as filed left 2024 almost nothing to decide. Now: the challenger replaces today's list only if **2024 itself is ahead**; the average over fourteen has to be above 0 and it has to be ahead in 10 or more, but with the thirteen fixed both follow unless 2024 is below -137. So the sign of 2024 decides, and that is one class. What is counted: half and half's haul less today's list's, in per cent of the price's usual haul (the mean of the thirteen classes), Years 1-3, leagues C and D averaged, 2,000 draws of relist.py's `haul` with its fixed seed; ahead means above 0, and 0 is not ahead. **jan_oneqb.py does all of it,** checks the locked file's sha, and refuses until the 2026 regular season is final; its dry run on 2023 gives -24.7 against -23.1 on record (400 draws there). Before either run it checks that the thirteen classes' usual haul is still 167.70 (C) and 157.03 (D), so the 2026 season can't move what the per cents are of (Fable's note, added Dec 29). Against: today's formula relearned on real prices, the rows with form `today` of leagues C and D in locked_2024_v2.csv (form `half`, the same leagues, is the challenger). The thirteen are the ones in out/run.json (`by_class`, `oneqb|0|H` less `oneqb|0|now`), not run again. Without 2020 (+66) the gain is +5.9; one class swings 23 points; the last three were -6, +8, -23.
4. **Step 5.** Our model alone: +0.2 and +0.3, but the median class is -7 and -6. Today's list over our model alone: +7.2 in superflex (10 of 13) and +6.0 in one QB (7 of 13), one-sided 5% low ends -8.9 and -14.5: not proven.
5. **Step 4's mix isn't quite the site's.** Here a man taken in one of three drafts counts; rookie_adp.py needs two. By that rule 4.00 places missed instead of 3.94 (out/after_check.txt), still closer in 6 of 6; Fable's other draws 3.92 to 4.00, once in 5 of 6. The gain over the estimate alone is a quarter to a third of a place.
6. **Prices.** MyFantasyLeague's after-the-start files of rookie-only drafts list no men for 2013 (2 drafts of 23) and 2015 (3 of 63), so those five drafts could not be taken out; the other years have none. Its files list only men taken in 5% of the drafts or more. "1.25 x its length" is here 1.25 x the deepest average pick among men taken in half of the drafts.
7. The one-QB evening is -2.2 in out/ours.txt (400 draws) and -2.8 in out/run.txt (2,000 draws). "Rounds 2 on" was promised in step 5 and isn't printed. Real one-QB drafts within 3 days, only 12: today's list -6.1% against the managers' own picks; 5 to 21 days after, 12: +29.7%. The fourteen looks were each judged in two kinds of league, with no correction for that.
Other seeds (Fable, three): today's list +7.3 to +7.5 in superflex, ahead in 10 or 11, and +6.4 to +6.9 in one QB, ahead in 9; no verdict moves.
