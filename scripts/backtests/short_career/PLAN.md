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
