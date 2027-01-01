# J129: college conference, program and schedule

Filed Dec 31, 2026, with its code, before any of its numbers was looked at.

**Why.** The owner, Dec 31, after hearing that Prospects 2.0 makes no allowance for competition: "Look into competition more. Things like [college] conference. I find it hard to believe that better players aren't coming out of better programs and conferences."

**What was tested before, on the same classes.** Schedule strength for backs and tight ends (R63: 0 of 6 pass); receivers', backs' and tight ends' best seasons adjusted for the schedule (`p2_refine`: no gain); "a big conference or not" and how many players his school sends to the NFL, all four positions (slightly worse). Not tested: each conference for itself, how good the conference was, how good his own team was, how well it recruits (only as a guide to where a player gets *drafted*, where it helps: the 2028 list, Look 2), schedule for receivers and quarterbacks, and the four positions together. The register calls these classes closed for 2027; this is opened at the owner's request, and it is one more family on classes that have had hundreds of looks.

**Players.** Every receiver, back, tight end and quarterback drafted 2011 to 2023 (the floor, and the last class with three finished seasons): 1,019. Results are 2.0's: best two seasons of Years 1 to 3 averaged, a quarterback's best one. No later class is read.

**Part A, counts, no test.** The question as asked: how many players each conference sends, where they are picked, how many hit, next to what the pick alone and 2.0 said (held out), by position, by round, and by how well the program recruits.

**Six signals**, from the season before his draft:
- `sec`: his conference was the SEC. `big2`: the SEC or the Big Ten.
- `conf`: how good his conference was: its teams' ratings over three seasons, averaged. A team in no conference (Notre Dame, BYU) gets the average of the teams it faced. Ratings are the site's own (`wr_model.schedule_ratings`). 2020 is left out of every average: teams hardly left their own conference, so the ratings of that year can't be compared; the class of 2021 gets 2018, 2019.
- `team`: how good his own team was over those seasons.
- `sched`: how good the teams he faced were, that season (2019's for the class of 2021).
- `talent`: his team's place in recruiting among the top division's teams.
- A school below the top division gets the weakest value of each.
- Conferences: from the schedules' own mark from 2014; typed for 2010 to 2013, where that mark is empty, and checked against the games played (`conferences.py`).

**Parts B and C: does it add to 2.0?** B: its odds at the starter, hit and top marks (log loss). C: its projected points (squared miss, in spreads of the position). One weight for all four positions, beside 2.0's own number, which stays as it is; each position's own average is taken out of the signal first. 2.0's number for a player always comes from a fit without his class, and the weight is learned on numbers made the same way.

**Pass rule (k = 2, B and C; each at 97.5%).** All three:
1. Of the six signals, the one the misses lean on most does so more than 97.5% of made-up runs without any effect (odds: results drawn from 2.0's own odds; points: the misses dealt again within a position). Either direction counts.
2. Held out: for each class the other twelve choose the signal and its weight; over all classes that lowers the error, and in at least 8 of 13.
3. The same with earlier classes only, 2016 to 2023, lowers it too.

**What this can and can't see** (`out/selftest.txt`, made-up results). With no effect it passes 1% (odds) and 3% (points) of the time. An effect of 0.13 spreads of points for a step of one spread in the signal (about two thirds of a point a game for a receiver) is found 9 times in 10 by C. B needs a larger one: odds half again as high for one step are found 6 to 7 times in 10. An effect half that size would mostly be missed by both. So C is the better witness, and "no pass" means "no large effect", not "none".
(A first rule, 15 separate looks with a range for each, found an effect of that size only 1 time in 6. It was dropped before any real result was read.)

**Part D: the one place schedule is in 2.0.** The Breakout Score, in the receivers' projected points, gives 0.15 a point of schedule, a number with no source (N52, R29). Against it: 0, 0.055 (measured on receivers who changed schools, no NFL results) and 0.30. Squared miss of the projected points, k = 3, 98.33% ranges: an amount passes when its range is all below 0, it is better in at least 9 of 13 classes, and with earlier classes only.

**What follows.** A pass changes nothing by itself: it goes on January's list for one read on the class of 2024 and then to the owner. No pass: 2.0 stays as it is. Either way the owner gets the counts of Part A.

**One run.** No other signals, seasons, averages or definitions of a conference afterwards.

**Where I'd look hardest for my own error.**
- 2.0's odds already hold the pick, and the pick holds what the league thinks of his school. This asks what is left, not whether good programs send good players.
- Only drafted players. A conference whose late picks are weaker could look bad here and still be where the good ones come from.
- The misses are taken as independent between players. Teammates share a school and a conference; if that matters, rule 1 is a little too easy.
- His conference is that of his last season. A player who moved up for one year counts as from there.
- `out/selftest.txt`'s made-up runs take 2.0's odds as right. Where they aren't, rule 1 is a little too easy.

Run: `python conferences.py RAW`, `python lab.py RAW --selftest`, then `python lab.py RAW > out/run.txt`.

## Result (Dec 31, 2026, one run; `out/run.txt`): nothing to add, and the pick is the reason

**Good programs do send the better players.** Of 119 hits among the 1,019, 100 came from the five big conferences, the Big East and Notre Dame. Schools in the top tenth of recruiting hit 18% of the time, those in the bottom half 7%.

| Last college season | Drafted | Middle pick | Hit | The pick alone said |
|---|---|---|---|---|
| SEC | 218 | 106 | 31 (14%) | 32 |
| Big Ten | 140 | 130 | 22 (16%) | 17 |
| Big 12 | 104 | 112 | 15 (14%) | 15 |
| ACC | 131 | 135 | 15 (11%) | 16 |
| Pac-12 | 128 | 122 | 14 (11%) | 16 |
| Other top-division schools | 199 | 142 | 13 (7%) | 15 |
| Below the top division | 63 | 168 | 6 (10%) | 5 |

(Big East, 14 players, and Notre Dame, 22, are left out of the table.)

**The draft has already counted it.** Once the pick is known none of the six signals leans further than luck does: the largest on the odds is 1.22 times its usual luck (luck alone does that 60% of the time), on the points 1.03 (72%). Picked and weighed on the other classes they make both a little worse: log loss +0.0025 [97.5% -0.0003, +0.0055], better in 6 of 13 classes; squared miss +0.0045 [+0.0023, +0.0068], 2 of 13. **No pass, B or C.**

**Part D:** no other credit for the schedule passes: 0: +0.0040, 0.055: +0.0017, 0.30: +0.0003, every range across 0. 0.15 stays; it now has a comparison on record (N52).

**Not to be made into a rule:** 1 of 113 SEC players picked in rounds 4 to 7 hit, where the pick said 4. One of some 30 slices printed; no test was filed for it and these classes are used up. It can be counted again on the classes of 2024 and later.

**Fable, Dec 31 (high): READY, "no pass" is the right call.** Its own typed list of conferences agrees for all 1,019; the counts and every lean rebuild exactly; by position the largest of 24 leans is 1.16 on the odds, where luck's middle value is 2.0, so pooling hides nothing. Part D: "0.15 stays" means not beaten, not confirmed: no credit at all isn't shown worse either (+0.0040 [-0.0028, +0.0100]).
