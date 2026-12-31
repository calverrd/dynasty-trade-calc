# J107. "Short college career": the site miscounts it for one receiver in six (filed Dec 31 2026 with its code, before any result was scored)

Owner, Dec 30: "There are a lot of things that I don't know of they are actually accurate" and "Those are the kinds of things we need to be catching."

**How it was found.** The college numbers behind Prospects 2.0 were held against a second source on Dec 31: the site reads play-by-play, prospects_v3 built the same numbers from the box scores. Drafted players since 2011:
backs' share of catches (337 players, half within 0.03 points, one of them 3 or more apart), tight ends' share of yards (227, half within 0.5, nine 3 or more apart, all but one Day 3 or late Day 2 picks), early breakout (508 of 518 the same). **The receivers' "early declare" isn't the same for 93 of 550.**

**What is wrong.** `early_declare` (NUMBERS N50) is "3 or fewer college seasons with 6 or more games, or under 21.5 at the draft". The count of games takes only games in which he touched the ball, and only one school's seasons. So a quiet first year, or a first school, isn't a season. It says yes for 88 receivers with four seasons or
more, seniors among them (Jordan Matthews, Zay Jones, Chase Claypool, Rome Odunze, Emeka Egbuka), and no for five with three or fewer (Will Fuller, Marquise Brown). January's list had this for 15 who changed schools (NOTES F8, "fixed and the model regraded"); it is six times as many.
The live pages call it "early declare"; Prospects 2.0 calls it "Short college career (3 seasons or fewer, or under age 21.5)". For these 93 both are false.

## What is asked
Prospects 2.0's receiver model reads log rank, this flag and early breakout. Swap only the flag for the right count: seasons, at any school, in which he played in 5 or more of his team's games (prospects_v3/wr_build_inputs.py `flag_early_declare`, built Dec 22), or under 21.5. Same code, same strength, same marks.

## The rule
This is a mistake to mend, not an idea to try, so the burden is turned round: **the right count goes in with January's refit unless it makes the odds worse:** log loss on the classes of 2011-2023, each held out, best two seasons of Years 1-3, may not rise by more than 0.0010 over the nine marks (4 to 20) or at 14+
(0.0010 is 0.4% of the tab's own error, 0.2519; NUMBERS N311). If it does rise by more, the site's number says something real ("three or fewer seasons as a regular"): it stays in the model and every page says that instead.
Either way "early declare" comes off the live pages, and a page that says yes or no to seasons uses the right count.

Printed, no rule: the range over whole classes, forward in time, 2005-2010, and the two groups that change. One look at receivers.

## Already seen
p2_refine (Dec 27) added the count of seasons beside the flag: no pass. The flag's slope was fitted on the wrong count, on these classes, so the wrong count has the home advantage. No result of the 2024-2026 classes is read (the run stops if one is there).

## Where I'd look hardest for my own error
1. **The "right" count is right for what I could check by hand** (the names above). A man who redshirted but played four games, or a school outside the top division, can still be miscounted; both counts share the under-21.5 half.
2. It uses 5 games where the site used 6. That is prospects_v3's own rule, not chosen here.
3. 58 of the 93 are in the graded classes. A difference under about 0.002 can't be told from none.

## Result (Dec 31 2026, once, commit 927dbef3; out/lab.txt, out/after.txt)
414 drafted receivers of 2011-2023, each class held out, best two seasons of Years 1-3; log loss, right count less the site's, full-sample point differences; the bracket is the 90% range over 20,000 redraws of whole classes.

| | Site's count | Right count | Difference |
|---|---|---|---|
| Every mark, 4 to 20 | 0.2994 | 0.2970 | **-0.0024** [-0.0044, -0.0003], better in 10 of 13 classes |
| 14+ | 0.2519 | 0.2455 | **-0.0064** |
| Forward in time, 2016-2023, every mark | | | -0.0025 |
| 2005-2010, every mark | | | +0.0011 |
| Right order at 14+ (AUC) | 0.822 | 0.836 | |

**The right count goes in with January's refit.** It is the largest gain a receiver input has shown on these classes, and nobody looked for it: it is a mistake mended.
- Without the three men who gain most (after the run, no rule): -0.0016 and -0.0050.
- **None of the 53 finished receivers the site wrongly called short was a hit.** The site said 7%, the right count says 3%. Receivers with a short career hit 16% of the time (216), the rest 2% (198); by the site's count 13% and 3%.
- The five who go the other way (Will Fuller, Marquise Brown among them) didn't hit either; the right count is further off on those.
- 2005-2010 gets a little worse. Both fits read the right count there, so it says nothing about the count; it is one fit against another on classes neither has seen.
- The four in Round 1 can't tell anything (21% said, 22%, none hit).

**What it changes** (out/after.txt, odds only): 35 counts and 38 tiers among the 136 receivers of 2024-2027. Four-year men fall, some a long way (Rome Odunze 26% to 9%, Emeka Egbuka 37% to 14%); others rise a point or two. **out/locked_2024_2027.csv holds these odds, written before any result of those classes was read.**

**It carries into Rookies 2.0** (carry.py, out/carry.txt; after the run, no rule: that page starts from these odds and was not refitted any other way). 381 receivers of 2011-2022, best two seasons of **Years 2-4**, over its six marks, log loss, full-sample point differences: draft day 0.2213, -0.0036 [90% -0.0058, -0.0018], better in 11 of 12 classes; games 1-3 -0.0024; games 4-8 -0.0016; games 9-15 -0.0010; season end 0.1478, -0.0007 [-0.0012, -0.0002], 9 of 12. It fades as his own games take over, as it should.

**January** (JANUARY_PLAN.md): the class of 2024 is read once with both sets, the locked one of before and this one; the right count is taken out again only if it is worse there by more than 0.0010 over every mark **and** the owner says so. In place of NOTES F8 for receivers.
Where: `scripts/backtests/prospects_v3/live_on_b2s.py` `frame("WR")`: the flag from `wr_inputs.csv` (`flag_early_declare`) wherever it has one. Everything that reads the receivers' odds is built again after it (the points order, projected B2S, the Rookies 2.0 starting odds, the Draft Board list, the facts on the page).
**The checker hasn't read this yet.** It changes a model, so Fable reads it on high before anything is built.
