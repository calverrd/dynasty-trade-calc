# Reply on R69, D/ST against an offense that gives up QB hits (Dec 26 2026)

Answers the Dec 26 review brief. Nothing was scored: `hits.py` reads QB hits, sacks and dropbacks, no D/ST points, and stops at Week 15 of 2026. No live file changed.

## One fault to fix before any test: the source has no QB hits before 2006

nflverse play-by-play, regular season, a team-game (`out.txt`):

| Seasons | `qb_hit` a game | Sacks a game | What the column holds |
|---|---|---|---|
| 1999–2002 | 1.9 to 2.1 | 2.3 to 2.5 | sacks only (hits that weren't sacks: 0.00 to 0.01) |
| 2003–2005 | **0.0** | 2.1 to 2.3 | **nothing** |
| 2006–2013 | 3.8 to 5.0 | 2.0 to 2.5 | hits and sacks, the count still climbing |
| 2014–2026 | 5.0 to 5.6 | 2.2 to 2.6 | hits and sacks, level |

What that touches:
- The "2002–2017" screen (t +2.7) holds four seasons with no real hits in them.
- The "2004–2017" walk-forward scored 2004 and 2005 on an empty input, and fit its first weights on sacks or zeros. The rating's pull was picked on 2002–2017 as well.
- 2006 starts from a last-season rating and a league average of zero.
- So **2007–2017** is the clean older window: 2007 is the first season with a real season before it. The 2018–2025 screen (t +3.5) isn't affected.
- Which way this moved the older numbers isn't known. They need a rerun, not a correction by eye.

## The five questions

**1. Which control?** The live formula, with one weight added for the rating. The spread is already accounted for: it was in the base of the screen that gave t +3.5, so it does not absorb the signal.
Don't build on live + spread. That form was scored Dec 22, failed (2018–2025 −0.05 pairs, 3 of 8 seasons) and is marked stopped in REGISTER.md. Bundled with the rating, a pass couldn't be credited to either one.
Print live + spread + rating as report only.

**2. Is 2018–2025 a fair test?** No. The signal was found there, so a pass there confirms little. By luck alone the best of 77 inputs clears |t| 3.5 about 3.5% of the time, the best of 167 about 7.5% (independent inputs assumed).
New seasons can't settle it soon either: if the effect is as big as it looked on 2018–2025, 2026 Weeks 3–18 would give t of about 1.3 and 2026 plus 2027 about 1.8. At the older size, half that. So:
- **Gate:** 2007–2017 walk-forward. Pairs gain above 0, at least 7 of 11 seasons, squared error and matched miss not worse. If it fails, stop, and don't open 2018–2025 again.
- **Then** 2018–2025, labelled "found here": range above 0, at least 6 of 8 seasons, squared error not worse. The brief's bar says a range *or* a season majority; ask for both.
- **2026 as a veto only,** and counted once. The brief has it inside "6 of 9" and again as the veto. Weeks 3–15 have already been used for D/ST; only Weeks 16–18 are unseen, 96 team-weeks at most.

**3. The guard and the tests.** Use the pass/run and not-two-point guard. It hardly matters: since 2006 it drops 4 hits in all, each on a play wiped out by a penalty. No two-point play carries a hit in any season.
No test pins the length or order of `DEF_COLS`. With the column added in a scratch copy, `test_kdst.py` passes 10 of 10 and `test_dec22_fixes.py` 8 of 8, and the site's count matches the lab's in all 1,600 team-games checked (2003, 2024, 2025).
Three things the brief's steps leave out:
- **The row itself.** `build_def()` writes each row by position (line 271). Without `a["qbh"]` at the end of that list, every row is one value short of its column names, and nothing complains: the readers pair them up and drop the new name.
- **It must go last,** after `stop4`: `backfill_def.py` compares columns in order.
- **Old seasons won't backfill as they are.** `--redo` refused 2003, 2024 and 2025, because those files predate the Dec 22 points-allowed and fumble fixes (24, 17 and 14 rows differ). January's planned rebuild clears that, so add the column before it runs. Seasons before 2006 should hold a blank, not a 0.

**4. Which form?** Total hits a game, exactly as screened. Yes, `qb_hit` includes sacks: 94 to 95% of sacks carry it since 2018, and about 2.3 of the 5.4 hits a game are sacks.
The three forms are about equally steady, so there is no input-side reason to switch (odd weeks against even weeks, 2018–2025, 256 team-seasons):

| Form | A game | A dropback |
|---|---|---|
| All hits | +0.63 | +0.63 |
| Hits that weren't sacks | +0.61 | +0.60 |
| Sacks alone | +0.41 | +0.42 |

That also says why hits might help where sacks didn't: they repeat more. Skip the brief's optional comparison of forms on 2004–2017. It adds looks and could only tempt a switch.

**5. The rest of the brief.** Its quoted numbers match the printouts. Two notes:
- "Improved squared error by 0.018 to 0.026" is one printed difference taken from another, with no range of its own. Read it as no change.
- Leave R70's narrower spread out of this test. The Dec 25 refit that narrowed the numbers failed on 2018–2025 (REGISTER.md).

## What I'd do in January

Add the column before the rebuild (data only, no number moves). File one plan and its code together, k = 1, pull picked on 2007–2017. Run the gate first. My guess is it stops there: on 2004–2017 the rating moved pairs +0.08 with one base and −0.07 with the other.
If it passes, the page needs last season's hits too, for the rating's starting point; today it reads only this season's D/ST rows.

## Where I'd look hardest for my own error
- The odd/even figures are for raw averages, not the opponent-adjusted rating the test would use.
- The chance figures treat the inputs as independent and t as normal. Many of the 77 are close cousins, so the real chance is somewhat lower.
- The t expected from new seasons scales the screen's t by the square root of the rows. It assumes the effect is real at that size, which favors the idea.
- 7 of 11 and 6 of 8 seasons are my choices, set near the share the earlier plans asked for (9 of 14, 15 of 22); the second is stricter.
- The season table ends at 2026 Week 15; I didn't open Weeks 16–18.
