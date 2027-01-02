# J170: how many seasons should the draft guide's ADP points line use?

Filed Jan 1 2027 with its code (`lab.py`), before its one run. The owner asked "How many years did you go back to determine the adp ppg?" The answer was fifteen, 2012-2026, and that a shorter stretch would be tested:
if receivers or backs score differently now than in 2012, the last five seasons could give a better number.

**What the line does.** One straight line in log ADP per position: the points a week players drafted there have given (a missed week counts as a waiver player's, Weeks 1-15). It is the "ADP average 18.6 points" on a
man's card, the 2-point lines for beats and busts, and how far a call moves him in the order.

**The look.** For each season from 2017 to 2026 (the first with five earlier seasons of ADP), two lines: all earlier seasons from 2012, and the last five. Each says what every man in that season's top 200 should give;
men known to be out before Week 1 aren't counted (they count in neither line's grade; the lines are fitted as the site fits them, on everybody to ADP 250). The error is the squared miss a man, full PPR.

**The rule.** The last five seasons replace all of them only if the squared miss is smaller with a 95% range by season (ten seasons) above 0, and smaller in 7 or more of the ten. Otherwise the line stays as it is. A change would
go in with the spring refit, with the calls and odds refitted on it, and after Fable's check.

Printed beside it, deciding nothing: the last three and the last eight; half PPR; how far each position's line has been off on average since 2022 (too high or too low).

**Hand-set (N358):** five seasons (the owner was told "the last five or so"), 7 of 10.

**Where I'd look hardest for my own error:** one man's season is off by 4 to 5 points whatever the line says, so a difference between two lines is small beside it; the grade is paired, man by man, and the range is by season.
2020's ADP comes from another source than 2021's on. The result can say "can't tell", and then the longer line stays.

**Before the run.** The self-test uses made-up results only: a jump of 3 points a week from 2020 on is found; results that never changed leave all seasons ahead or level.

## Result (one run, Jan 1 2027; `out/lab.txt`)

**Not shown better: the line stays on all seasons from 2012.** 1,694 player seasons, 2017-2026, each season from earlier ones only. All seasons miss by 2.32 points a week on average, the last five by 2.34. By squared miss
the last five are level (-0.008 [95% -0.156, +0.141], better in 6 of 10). The last three (+0.085 [-0.124, +0.294]) and the last eight (+0.060 [-0.029, +0.149]) lean the other way without showing it; they decide nothing.
Since 2022 the line has been half a point low for backs and half a point high for receivers; the last five seasons mend the backs, not the receivers. (The plan said one man is off by 4 to 5 points whatever the line says; it is 2.3.)
