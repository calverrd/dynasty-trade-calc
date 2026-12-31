# J97 results (run once, Dec 30 2026, on f2f6ef81; `out/run.txt` is the printout)

Points are a game, less similar men. Prices are the share that beat similar men, less 50. Ranges are the strict ones (0.26% each end) unless it says 90%.

| Look | Result | Seasons | Verdict |
|---|---|---|---|
| 1. TD-lucky scores less | -1.26 [-1.92, -0.57], 1,068 places, 367 men | 15 of 15 | **HOLDS** |
| 2. Due for TDs scores more | +0.87 [+0.26, +1.54], 1,361 places, 422 men | 15 of 15 | **HOLDS** |
| 3. TD-lucky's price falls behind ("sell") | 53% beat similar men after 6 weeks, 54% after 6 months | 4 of 6, 1 of 6 | can't tell |
| 4. Due's price gets ahead ("buy") | 45%, then 36% (90% range 27 to 47) | 1 of 6, 1 of 6 | can't tell |
| 5. ▲ Over scores less | -1.40 [-2.38, -0.24]: WR -2.09, TE -1.65, QB -0.25, RB +0.08 | 12 of 13 | **HOLDS** |
| 6. ▼ Under scores more | +0.81 [-0.33, +1.99]: WR +0.98, QB +0.83, RB +0.80, TE -0.17 | 10 of 13 | can't tell, leans its way |
| 7. ▲ Over's price falls behind | 62%, then 67%: it gets ahead | 0 of 6, 0 of 6 | can't tell, leans against |
| 8. ▼ Under's price gets ahead | 29%, then 29%: it falls behind | 1 of 6, 0 of 6 | **RUNS AGAINST** |
| 9. Cheap gains on men at his price | 60% after 6 weeks [50, 70], 53% after 6 months | 6 of 6, 4 of 6 | **HOLDS**, barely |
| 10. Pricey loses to men at his price | 48%, then 58% | 4 of 6, 1 of 6 | can't tell |
| 11. Cheap scores more than men at his price | +2.11 [+0.76, +3.61] | 6 of 6 | **HOLDS** (points a game do this alone) |
| 12. Pricey scores less than men at his price | -0.41 [-1.50, +0.87] | 4 of 6 | can't tell |
| 13. Rising roles score more | +0.68 [+0.03, +1.39], next 4 games | 13 of 15 | **HOLDS**, barely |
| 14. Fading roles score less | -0.42 [-1.20, +0.28] | 11 of 15 | can't tell |
| 15. Waiver Breakouts beat other free men | +0.86 [-0.01, +1.83], 347 places, 196 men | 14 of 15 | can't tell, leans its way (misses by a hair) |
| 16. WOPR is the best | worse than points and xFP over 4 weeks; the biggest miss of the five | 1 to 3 of 12 | **NOT THE BEST** |
| 17. Target share is the best | beats only WOPR, and only over 4 weeks | 2 to 4 of 12 against the others | **NOT THE BEST** |
| 18. ≈ PPG closer than his points a game | RB +0.38, WR +0.42, TE +0.24 closer | 10 of 10 each | **HOLDS** |
| 19. ≈ PPG closer than a line on his points a game | RB +0.30, WR +0.29, TE +0.26 closer | 10 of 10 each | **HOLDS** |

## The reports (90% ranges, no verdict)
- **The TD view beside ± xFP:** against men with the same points and the same xFP a game, TD-lucky still scores less (-0.72 [-1.33, -0.11]). Due adds nothing (+0.03 [-0.48, +0.57]).
- **Cheap and pricey beside points:** at the same price and points a game, neither differs (+0.21 [-0.95, +1.30], +0.56 [-0.19, +1.38]).
- **Rising beside his last four games' points:** +0.32 [-0.08, +0.74]. Not shown to add.
- **Waiver Breakouts in deeper leagues:** -0.16 [-1.19, +1.05], 46 places. Can't say.
- **Average miss, points a game, next 4 weeks (WR and TE):** points 3.47, xFP 3.47, targets 3.51, target share 3.52, WOPR 3.57. The gaps are small.
- **≈ PPG, 2020-2025:** RB 3.21 against 3.57 for his points a game, WR 2.92 against 3.32, TE 1.95 against 2.17. The gain is biggest after 1 to 3 games. My fit and the page's weights agree at 0.9996, and the misses match role_v3's (3.21, 2.92, 1.97).

## What to do with each number (recommendations; nothing changed)
- **TD regression: tuck away, and drop "sell" and "buy".** It is right about points and says nothing about price. "Should score less" and "should score more" are true. The Due half is already in ± xFP.
- **± xFP with ▲ / ▼: keep.** Its tooltip checks out: points one way, prices the other. ▲ is right for WRs and TEs; for RBs and QBs it shows nothing. "▼ will score more" is a lean, not a finding.
- **Dynasty value vs opportunity: cut.** The filed rule asked for both halves and only "cheap" held, for six weeks. Points beside price say as much about his scoring.
- **Role momentum: cut.** Rising is right by 0.7 points a game, but his last four games' points say most of it, and fading isn't shown.
- **Waiver Breakouts: tuck away.** It leans the right way and missed the bar by 0.01. The name promises more than is shown. It wasn't compared with Scout's waiver order.
- **WOPR vs PPG and Target share vs PPG: cut both, and the "best predictor" lines first.** xFP a game does the same job at least as well (clearly better than WOPR over 4 weeks; level with target share).
- **≈ PPG: keep.** The page may say it is closer than his season average.
- **KTC against FantasyCalc: can't be tested.** FantasyCalc's history starts Nov 25 2026. Fine as a fact in one place, not as a signal.

## After the run (`after.py`, no verdict changed)
- **Three looks sit on the bar.** With five other sets of draws the strict end is +0.1 to +0.4 of a point of % for look 9, -0.00 to +0.02 for look 13 and -0.02 to -0.06 for look 15. Treat all three as "about there", not as two passes and a fail.
- **Counted a second way** (a line on points a game inside each week and position, no matching) the points looks come out the same: TD-lucky -1.39, due +0.93, over -1.44, under +1.10, rising +0.55, fading -0.35, waivers +0.86.

## Early read (Dec 31 2026; a second Opus, own code; not the official check)
TD-lucky and due rebuilt: -1.25 and +0.84, 15 of 15 seasons each. WOPR's miss rebuilt: 3.578, the other four 3.474 to 3.531. No leak found. What it corrects:
- **"TD-lucky says something beyond ± xFP" is shakier than written.** Mine is -0.72; it gets -0.51 [-1.13, +0.12] by matching and -0.48 [-0.87, -0.19] by a line. "Should score less" stands; that it adds to ± xFP is a lean.
- **"Early season."** The page's words are "best early-season predictor". After Week 4 alone target share does beat points a game (3.575 against 3.598 over four weeks, 2.862 against 2.901 over the rest); the printout has it and I left it out. Expected points a game leads both there too (3.517, 2.826), so "best" is still false.
- **Four looks sit on the bar, not three:** look 8, the only "runs against", rests on 63 men and its strict end is -0.7 to -2.8.

## Where I'd look hardest for my own error
1. **Look 9.** It holds by a fraction of a point, on six seasons, one thin. The prices are expert ranks, and six weeks is about how long a slow expert takes to catch up. By six months it is 53%.
2. **Looks 7 and 8 have few men** (96 and 63), and most of the marked men with no similar man are the dearest.
3. **The expected points model has seen later seasons,** which flatters looks 1, 2, 5 and 6 a little.
4. **Due and ▼ men drop out more** (13% and 15% play too few games after, against 10 to 11% of the rest). Those who stay may be the healthier ones.
5. **Waiver Breakouts:** 347 of 856 listed places could be graded, nearly all WR and TE. At QB and RB most of the list comes from the page's fallback steps.
6. **Seen that needn't have been:** while checking the file's shape I counted 2026's rows by week, Week 16 among them. A count only: no points, no names, and 2026 isn't in any test here.
