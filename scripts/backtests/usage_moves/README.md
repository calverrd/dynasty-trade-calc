# J70: which weekly usage changes last (Dec 29 2026)

What the Weekly Report's movers list is for is usage that lasts. This folder grades it on that, and tests other ways to pick the names. Scored on 2016–2025 (10 seasons, recap
Weeks 6–13, 80 list-weeks, 15 risers and 15 fallers a week), each season forecast from earlier ones only, trained from 2013. Thirteen looks in all. 2026 hasn't been read.
"Moves the right way" = expected points (XFP) a game over a player's next 3 games, beyond what his season average alone predicts, counted in the direction the list says.

| Look | What | Result |
|---|---|---|
| | The live Movers list | +1.04 |
| 1 | The same score without its points term | +1.04: fails (level) |
| 2 | A forecast of usage (list C) | +1.82, 10 of 10 seasons: **passes** |
| 3 | His newest game alone | +1.06: fails (level), only a third of the same names |
| 4 | The forecast with two guards (list E) | +1.63, +0.60 [+0.36, +0.89], 10 of 10: **passes**. Usage 2.0 Beta used it until look 13 |
| 5 | One challenger out of 14 versions tried on 2016–2021 | Usage +0.25 on E, real points −0.37 on 2022–2025: fails |
| 6 | A personal chance that a move lasts | Fails: it adds nothing to what his average says |
| 7 | Quarterbacks by forecast | +0.75 against −0.00, 9 of 10 seasons: **passes** |
| 8 | Look 7 kept to QBs who moved 3+ | +0.59: fails |
| 9 | Garbage-free shares, the best of 8 more versions tried on 2016–2021 (why the work opened up, usage since the change) | +0.006 on E on 2022–2025: fails |
| 10 | Routes run: route share and targets per route added to list E (trained from 2016, scored 2019–2025) | +0.002 [−0.065, +0.078], 3 of 7 seasons: fails |
| 11 | Trade value of risers whose points are there already against those whose points trail their work (2021–2025) | 73% of 134 against 66% of 130 beat similar players, +7 points [−9, +24]: fails |
| 12 | The same for fallers | 49% of 106 against 37% of 167, +12 points [−5, +30], plain 90% [+1, +23], 4 of 5 seasons: a lean, not used |
| 13 | List E with "left early" judged against his recent snaps too (a mend after Gemini's page check) | +1.72 against +1.63; those let out missed the next game 28%, those who stay 49%: **passes**. The one Usage 2.0 Beta uses now |

## Fable's check (Dec 29)
Every filed number reproduces with its own code; no leak; E holds with the live list's candidates and position counts (+0.46 [+0.27, +0.65], 9 of 10 seasons, at the strictest). What it corrected, each looked at again by the builder:
- **Trade values are 2021–2025, not 2020–2025.** The value file has nothing between Nov 7 2020 and Jan 31 2021, so no 2020 week can be graded.
- **out/lab.txt's trade-value counts came from a first run that lost some weeks.** The helper ignored a failed fetch. It stops now (`scout_trade_values/t4_helpers.py`). The full counts, from a rerun (`out/lab_full.txt`): A 67% of 243, B 67% of 203,
  C 70% of 270, D 71% of 204. Nothing else in the output changed.
- **PLAN2 says fallers who left early "mostly bounce back". They don't:** of 617, the 424 with later games averaged 2.05 XFP under their season average. Setting them apart costs the list a little; the reason to do it is that 42% of the 434 who
  played that week missed the next game.
- **"Half of a one-game snap jump is still there" is for jumps up.** Of drops, 39–41% (snaps) and 17–28% (targets) were (Fable's count).
- **"Jumps with a teammate out last longer" (40% against 28%) is too strong.** At the same mix of positions it is 39% against 30%, clear at WR and TE, not at RB (Fable's count).
- **Risers driven by points don't stop scoring.** They end up only 0.23 a game over what their average predicts, against 1.21 for risers driven by usage, but the average already holds the hot games. Against their earlier games both gained about the same.
- **67% and 74% need the base rate beside them:** 46% of all players finish over their season average and 54% under it. On points scored the lists' rates are 58% and 67%.
- **The QB list is a forecast, not a list of changes.** 45% of its risers moved under 2 XFP. Its down side is barely better than any QB (61% against 57%).
- The guards were shaped after seeing one 2026 list (names, no outcomes), so 2027 is a cleaner check than 2026.

## Hand-set numbers in the labs
Penalty 10; jumps of 15 (snaps), 15 (carries) and 8 (targets) in the reports; 5 XFP for a teammate with a role; "back" = 80% of usual snaps; 5 QBs a side; 10 attempts or 50% of snaps for a game he really quarterbacked; look 8's 3. All set in the plans
before scoring, none compared with other values. The ones the page uses are NUMBERS N261–N265 (branch `report-usage`).

## Open
- January: E and the QB list on 2026 (a look each, 2027's budget: 2026's eight are used). Whether Usage 2.0 replaces the Movers list is the owner's call after that.
- Nothing else is waiting: 22 versions of the forecast were tried on 2016–2021, and the two that earned a test on 2022–2025 both failed it. Fable counted look 13 its own way (the same numbers) and read looks 11 and 12 (Dec 29). Look 13's gain comes from the same ten seasons that suggested the mend, so January's 2026 check is the first clean number. It read the code of looks 9 and 10 (Dec 29): no bug that would hide a gain; it didn't rerun their fits. Look 9 says this form doesn't help (the ridge takes the teammate inputs as plain terms), not that the reason never matters. Route share and snap share correlate 0.95 (WR), 0.93 (TE), 0.89 (RB).
- A count for the page (after5.py): risers kept 59% of the extra work when the missing teammate was on injured reserve or gone, 47% when he was still on the active roster (gap 12 points [3, 21]).
- The live report's own trade-value label ("2020–2025", 69% of 220) comes from the same source and probably means 2021–2025 too. Not recounted.
