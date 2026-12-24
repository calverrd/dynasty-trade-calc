# Value calendar (Dec 23 2026, shadow): is there a best time of year to buy and sell? No

Plan and pass rule: PLAN.md, filed with calendar_lab.py before the one scored run (commit 014447d; 65f2f6d only made the FantasyCalc
fetch retry). Output: calendar_out.txt. Self-test: 7 of 7.

**Result: no.** For twelve position-and-age groups and four stretches of the year, knowing how a group moved at the same time in other
years saved **0.0%** of the error over assuming it gains or loses at a steady rate; shuffled calendars did as well 9.1% of the time
(5% allowed). It was better in 4 of 7 years (5 needed). Learned on 2020–2025 and read against FantasyCalc's own 2026 prices it saved
1.9%, and shuffled calendars did as well 24.7% of the time (10% allowed).

So the site says nothing about timing, and the rules people trade on ("sell older backs before the season", "buy veterans in spring") aren't
a pattern that repeats. Backs of 26 and over lose ground in every stretch at about the same pace (−2%, −1%, −3%, −2% against the market).
The age curve already says how much; there's no special month.

**Seen in the table, not tested here:** rookies gained on the market in every stretch, 6 of 7 summers, 6 of 6 seasons and 5 of 5 winters
(+3%, +8%, +4% on expert ranks; −3% and +5% on FantasyCalc in 2026). That's a steady gain, not a timing pattern, so it isn't what this look
asked. It is filed as its own question on KTC's prices (hold_read/KTC_PLAN.md, revision 3).

**Where I'd look hardest for my own error:** expert ranks follow the market with a lag, so a sharp move in one month is smeared over two
stretches; and seven years is few, so a small real pattern could be missed. The held-back source has no lag, but only one year.
