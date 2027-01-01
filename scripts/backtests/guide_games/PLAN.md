# J110: the pre-season guide was taught on season files with games missing

Filed Dec 31 2026 with its code, before the run.

**What is wrong.** The Pre-Season tab's model (the redraft site, and the guide built on it) is fitted on this site's season files. Those of 2016-2025 leave out a game a man was on the field for without touching the ball (found Dec 31; mended on branch `past-seasons`; a second source agrees with the mended ones). 2009-2015 and 2026 are whole. So for the guide:
- **Going in:** games he missed the year before is wrong for 114 of 1,353 players (top 200, 2017-2025). His share of targets, his last six games and first downs per route are off for about as many.
- **Coming out:** a game on the field with nothing in it was counted as a game missed, and a missed game is filled with a waiver player's points. So 248 of 2,165 results are too kind, 0.13 points a week on average and 4.1 at most (Ben Sinnott 2024), nearly all of them late picks that failed.
- In August 2027 the board will ask about 2026, a whole file, with weights learned on files with holes.

## The test
Each season 2016-2025 is called from the seasons before it, by the site's own code, about players as they really stood, against what they really did (the mended files). Once with the model taught on the old files, once on the mended ones.

## The rule
A mistake to mend, so the burden is turned round, as in J107 to J109: the mended files go in with the spring refit unless the calls and the results fall out of step by more than 0.010 (N312; the site's own measure, a correlation of about 0.2). If they do, stop and look for a mistake in the mending first. Printed, no rule: the three odds, the lists, and the record as the site has it now.
One look. No signal, weight setting or list size is changed. Nothing about the guide's plans (tiers, darts, J87 to J93) is chosen again on it.

## Already seen
Made-up results that follow games missed exactly: the mended files gain only 0.001 of correlation. So even if everything hung on this, little would move, and the run is mostly there to say that nothing breaks. The size of the mistake was counted before the plan was written (the numbers above); no call was graded.

## Where I'd look hardest for my own error
1. The mended files are mine and the checker hasn't read them (branch `past-seasons`). Sleeper's own weekly lines agree with them for 2018-2025.
2. 2016-2025 is ten seasons; what the calls are worth differs from season to season far more than this could change it.
3. The record on the live page is for 2016-2026. This leaves 2026 out: its file is whole, and Weeks 16 on stay shut.

## Result (Dec 31 2026, once, commit 4f947c87; out/lab.txt)
2016-2025, each season called from the seasons before it, the same players and the same true results on both sides; full-sample point differences, 90% ranges over 20,000 redraws of whole seasons.

| | Taught on the old files | On the mended ones |
|---|---|---|
| Calls and results in step (correlation) | 0.178 | 0.177 (-0.0003 [-0.0012, +0.0007]) |
| Targets that beat their price | 129 of 222 | 130 of 222 (59%) |
| Avoids that didn't | 137 of 222 | 136 of 222 (61%) |
| Dart throws that became starters | 39 of 160 | 38 of 160 (24%) |

Log loss of the three odds: beats his price +0.0004, flops -0.0003, a starter's points +0.0001.

**The mended files go in with the spring refit, and nothing that was said about the guide changes.** The mistake was real and it didn't fool the model. On the old files, graded on themselves as the page has it now, the record reads 126 of 222, 136 of 221 and 36 of 160: a hair lower than it should.
**To do:** the redraft site's refit (`fit_model.py --stats-dir`) points at this site's `data/stats` only after `past-seasons` is live. The comparison with the paid guides (J87) had the same slip on both sides and isn't run again.
