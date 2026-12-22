# Role Forecast v3 and the usage score, on one definition of a game (frozen Dec 22 2026, before any 2020+ score)

## What was wrong (found Dec 22, not in the notes before)
- **Two definitions of a game are live at once.** Since early December `scripts/build_stats.py` adds a row for every game a player was
  on the field with no touch, and drops special-teams-only rows. The 2026 file has them (1,000 zero-touch RB / WR / TE rows through Week
  14), and so do 2013-2015 (built Dec 15). **2016-2025 were built Nov 29 and never rebuilt** (a final season is only rewritten with
  `--rebuild`): 295-477 such rows a season, the ones that happened to have a raw stat row.
- `UTIL_W` / `UTIL_W2` (Role Fcst, ≈ PPG, the 0-100 score, the Weekly Report's role score) were fit and tested on 2016-2025, the old
  definition, and are applied to 2026, the new one.
- **They were also graded on a friendlier crowd than the page shows:** seasons of 8+ games, from the 4th game, with 4 games still to
  come. The page shows the forecast from a player's first game, for everyone.
- Measured on 2016-2025 (role_build.py): as tested, bias is +0.04 RB / -0.01 WR / 0.00 TE. As used, on every forecast the page shows, it
  runs high: **+0.28 RB, +0.13 WR, +0.25 TE PPG.**

## Rows
Every RB / WR / TE game from 2013 (snap counts start then) with 1+ offensive snap, or a touch or points. A forecast after every game
from his first. Target: PPR a game over his next 1-4 games that season, weighted by how many there are.

## Development (2013-2019, each season held out; role_dev1-3.py)
Tried: the two reads refit; the 10 raw averages (last 4 and season); a "thin season" term; last season's PPG; draft slot; role trend (last 2
games and last game against his season); xFP; games missed; age; team implied total; curves; weighted averages in place of last 4;
boosting. What earned its place: thin, last season, draft slot, trend. The rest moved nothing or tied.

## Frozen forms (ridge, penalty 30 on standardized inputs, one fit per position; thin = 4 / (games + 4))
- **RF3, the forecast (≈ PPG):** snap share, rush share, target share, air-yard share and PPG, over his last 4 and his season; the same ten x
  thin; thin; last season's PPG (4+ games) and x thin; no-last-season flag and x thin; Years 1-3 flag and x thin; log draft slot (undrafted
  262) for Years 1-3 and for players with no last season, each also x thin; last-2 minus season and last-game minus season for snap, target
  and rush share. 37 inputs.
- **US3, the usage score (0-100): this season only.** RF3 without last season, Years 1-3 and draft slot (27 inputs). It stays a read of his
  role, as the outside score it is modeled on is. 100 = its 99th percentile.

## Confirmation: 2020-2025, walk-forward (fit on 2013 to S - 1), once. Then 2026 Weeks 1-15 once, as a veto. k = 2
Against the live formula exactly as the page applies it (which was fit on 2016-2025, so it has seen most of these seasons). Passes if:
1. average miss lower with its 95% range (3,000 draws, clustered by player) below 0, at each position for RF3;
2. squared error lower too, and better in 5 of 6 seasons at each position;
3. rank order (Spearman) not lower;
4. bias closer to 0;
5. on the earlier labs' windows (8+ games, 4th game on, 4 left) not worse;
6. 2026 doesn't go the other way with its range clear of 0.
US3 passes on 1-4 pooled over the three positions. J17's own January check on 2026 isn't touched by this: its candidate is already
frozen; if RF3 ships it replaces J17's refit and its WR curve.

## Where I'd look hardest for my own error
- Draft slot and last season make the ≈ PPG part track record. The owner chose on Dec 13 to keep the 0-100 score on its own linear scale when
  the ≈ PPG got its curve; this follows the same split.
- A player who changes teams keeps his season's shares from both.
- 2020-2025 were scored by many earlier Role Forecast looks (none of these forms). 2013-2015 never were; 2026 never was.

## Result, 2020-2025 (scored once, Dec 22; out/confirm_2020_2025.txt), written before 2026 is opened
- **RF3 against the live formula:** miss RB 3.328 -> 3.207 (-0.120 [-0.170, -0.071]), WR 3.061 -> 2.918 (-0.143 [-0.173, -0.113]), TE 2.092 ->
  1.966 (-0.125 [-0.160, -0.091]); better in 6 of 6 seasons at each; rank order +0.018 to +0.021; also better on the earlier labs' windows.
- RB and TE pass every condition. **WR misses condition 4:** its bias goes from +0.12 to +0.18 PPG (closer to 0 was the rule). Every fit on
  2013 to S - 1 runs a little high on recent WRs (the plain refit +0.16): WR scoring has slipped since the 2010s. The miss is still much smaller.
- **US3** passes pooled (its rule): 2.855 -> 2.801 (-0.054 [-0.068, -0.040], 6 of 6), bias +0.18 -> +0.08.

## 2026 veto (Weeks 1-15, opened once, Dec 22; out/veto_2026_w1_15.txt)
4,330 forecasts, 502 players. **RF3:** miss RB 3.280 -> 3.130 (-0.151 [-0.266, -0.028]), WR 2.929 -> 2.744 (-0.184 [-0.274, -0.084]), TE 2.024 -> 1.871 (-0.153
[-0.214, -0.090]); rank order up at each. Nothing goes the other way: condition 6 holds. TEs still run high (+0.39 PPG, from +0.52). **US3** pooled 2.735 -> 2.679 (-0.056
[-0.090, -0.021]). Weeks 16-18 weren't touched.

## What ships
- RF3 as the ≈ PPG and US3 as the 0-100 score, fit on 2013-2025 (role_export.py), on seasons whose file has "rf". RB and TE passed every condition; **WR ships with
  condition 4 missed** (bias +0.12 -> +0.18 on 2020-2025, -0.08 in 2026): its miss is 4.7% smaller, better in 6 of 6 seasons, and the bias is a drift in WR scoring that every fit on past
  seasons shares.
- **100 on the score stays at v2's marks** (20.75 / 18.24 / 15.05), not US3's own 99th percentile (20.3 / 18.4 / 14.5 over every forecast): the plan said its own; the old marks keep
  a "65" meaning the same PPG, and 0.7-1.2% of forecasts reach 100. A display choice; no score depends on it.
- Checked against the site's own file (role_site_parity.py): 4,330 forecasts, average gap 0.005 PPG, largest 0.42 (return fumbles, which the page counts and nflverse's
  PPR doesn't).
- **Finish odds: a change made and taken back the same day.** finish-ranges.json was built from the old files, so this season's players land lower in it than on touch games alone (half a
  point or more for 186 of 452; rf_check.py). The branch first read them on touch games only. Checked later (finish_lookup.py, no plan filed first; it checks a change, and its answer is the
  live page's behaviour): on 2013-2015, unseen by formula and table, players whose odds move finished top 24 4.7% of the time (5.2% counting touch games); every game says 4.8%, touch
  games only 7.9%. 2026 agrees: 3.3% (3.8%), said 4.3% and 7.5%. So the lookup is v2 on every game again. The older forecast itself also misses by more on touch games only (out/finish_lookup.txt).
  The share who "missed half" depends on which file counts his games (17% or 44% on 2013-2015, said 35%): that waits for the January rebuild of the 2016-2025 files.

## How this squares with Dec 21's role_inputs lab
It tried last season's PPG, draft slot and "silent games" one at a time on windows from the 4th game of 8+ game seasons: last season passed at WR, the rest didn't. v3
fits them together, on every forecast from a player's first game (31,385 in 2020-2025, against 15,495 on that lab's kind of window), and lets a short season lean on them (thin). That's where they earn their place: after 1-3
games the miss falls RB 0.10, WR 0.22, TE 0.16. On that lab's kind of window the gain is smaller but still there (RB 0.108, WR 0.118, TE 0.112).
