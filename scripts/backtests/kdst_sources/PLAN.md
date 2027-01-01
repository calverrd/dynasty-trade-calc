# J136: kickers and D/ST with ESPN's, Sleeper's and the experts' numbers mixed in

Filed Dec 31 2026 with its code, before any ESPN kicker or defense number is set against a result. Two looks: one form, kickers and D/ST each judged alone.

**Where it comes from.** The owner, tonight: "Don't forget kickers and dst when I mention projection models." An hour earlier the same third source (ESPN) passed for quarterbacks, backs, receivers and tight ends (third_source/, J24). Kickers and defenses are still our formula alone.

**Seen before.** kdst_v2's mix (2018-2021): no fixed weight on Sleeper or the experts put pairs in better order at either position; for D/ST a small weight on either made squared error lower. kdst_new: a plain average with Sleeper didn't pass. bench.txt (2018-2025): ours orders pairs better than Sleeper (kickers 56.0 to 53.9, D/ST 60.3 to 59.6) and about level with the experts (55.8 to 55.4, 59.9 to 59.4). ESPN's numbers at these two have never been looked at.

**The form.** Within a week, each team's distance from the average team: ours, ESPN's, Sleeper's, the experts' rank (each put on ours' spread; a team without one gets ours). Weights by least squares with none below 0, learned on 2018 up to the season before. The week's level stays ours. Scored on 2021-2025, Weeks 3 on. Ours = the kicker form K2 and the live D/ST formula. The kickers' small wind step isn't in either side.

**Against what.** Our number with its own size learned the same way. Our D/ST number is spread a little wide (slope 0.76 on old seasons); a mix would be paid for shrinking it, and that isn't what is asked.

**The rule,** each position alone: squared error lower with the whole 95% range (whole weeks drawn, 3,000) below 0; lower in at least 4 of 5 seasons; and pairs in the right order more often. Anything else is no pass.

**The trial (made-up results).** No news in ESPN: 0 of 40 pass at either. ESPN's gap from ours 30% true: 2 of 40 kickers, 5 of 40 D/ST. 60% true: 16 of 40 and 32 of 40. So a no here only rules out a big gain, kickers least of all. It is run anyway because it is one look on data that is in hand, and says what it can't see.

**What a pass means.** Held. 2026 Weeks 16-18 (Weeks 3-15 have been used once) in January, then ESPN's number in the daily build and the owner's word.

**Hand-set numbers.** None that reach the page: the seasons (ESPN and Sleeper start in 2018; three to learn from), ESPN's top projected kicker over half a point as the team's kicker, as mixdata.py does for Sleeper.

**Where I'd look hardest for my own error.** ESPN scores defenses its own way (yards allowed count); only the order and the gaps inside a week are used. ESPN has no kicker for 4 to 10 in 100 team-weeks; such a team gets ours, so nothing is gained from it. (Put right after Fable's read: that isn't news. The file holds one team a season for each kicker, so one who moved sits on the wrong team, 227 of 2,398. By the weekly rosters ours leads ESPN's by 1.69 pairs in 100 [+0.38, +3.01] and the mix still doesn't pass, +0.047 [-0.005, +0.102].) The number on file is the last before kickoff.

## Result (Dec 31 2026, one run; `out/run.txt`): no pass at either

2021-2025, 2,398 team-weeks a position. **Kickers:** squared error +0.032 [-0.011, +0.076], 1 of 5; pairs -0.07. **D/ST:** -0.034 [-0.168, +0.115], 4 of 5; pairs +0.04. The weights settle near 0.5 to 0.8 on ours, 0.02 to 0.25 on ESPN's, nothing on Sleeper's, about 0.2 on the experts'. A gain the size the trial could see (0.10 and 0.46) isn't there; a smaller one can't be ruled out.

**Report only, each number by itself, same team-weeks, pairs in 100:** kickers ours 56.0 to ESPN's 54.3 (+1.76 [+0.30, +3.25]), 55.7 to Sleeper's 54.2 (+1.52 [+0.29, +2.77]), 55.5 to the experts' 55.2 (+0.31 [-0.68, +1.26]). D/ST ours 60.7 to ESPN's 59.5 (+1.19 [+0.46, +1.90]), 60.7 to Sleeper's 60.0 (+0.68 [-0.02, +1.36]), 60.3 to the experts' 59.5 (+0.73 [-0.07, +1.47]). The live D/ST weights were fit on 2016-2025, so its lead is flattered a little; the kickers' are refit each season on the ones before.
