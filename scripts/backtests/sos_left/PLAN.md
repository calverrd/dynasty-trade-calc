# J151: who has the hardest schedule left: opponents by points so far, or by the playoff odds' number?

Filed Jan 1 2027 with its code, before the run. Builder: Opus 5.6.

**The gap.** The redraft standings rank each team's remaining schedule ("SOS left", 1 = hardest) by its opponents' average points so far. The playoff odds on the same row, and since J150 the power rankings, know more about those opponents.

**The test**, on J149's 1,179 leagues after Weeks 6, 8, 10 and 12. What really happened: the average its opponents scored against it in the regular-season weeks left, above the league's average of the same week. For every two teams of a league that differ on it: which had the harder schedule? Share called right by **A**, opponents' points so far (today), and **B**, opponents by 0.5 x points so far (pulled by 4 games) + 0.57 x lineup now, as in J150.

**Pass, all three:** B over A with the 95% range (draws of leagues) above 0; in at least 4 of 5 seasons; the number off by less too (average miss of opponents' points above the league's average).

**What it decides.** On a pass the column takes B from Week 4 on, held. On a fail it stays.

**What I have already seen:** J150, on the same leagues: B orders teams better than A by 0.52 pairs in 100. A schedule is an average of teams, so a small gain is expected here. That makes this a check of size more than of direction.

**Hand-set numbers:** none new.

**Where I'd look hardest for my own error.** A team never meets itself, so a good team's schedule is easier by a little; both sides have that alike. Opponents' real scores hold one-week luck no number can see: shares will be far nearer 50 than J150's.

---

**Result (run once, Jan 1 2027, 5:04 am; out/run.txt): no pass.** The harder of two schedules called right 64.3 in 100 by the odds' number, 63.9 by points so far: +0.37 [+0.22, +0.53], 5 of 5 seasons. But it isn't closer on the number (off by 11.35 points a game against 11.34; every schedule alike 12.85), and the rule asked for both. The column stays on points so far. Not asked again on these leagues. (In the code the page's number is column C and the lineup alone A.)
