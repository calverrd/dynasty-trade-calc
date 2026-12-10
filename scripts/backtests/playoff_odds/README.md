# Playoff odds backtest (League tab)

`playoff_odds_backtest.py` (Claude Fable 5.2, Dec 10 2026, round-5 lab 3a) ports the League tab's playoff simulation
(index.html playoffModel / runPlayoffSim, without the Win Now lineup term, which needs past roster values) and grades it
on finished seasons, following each league's `previous_league_id` chain: Brier scores for playoffs / bye / title from
Week 3 on against a records-only baseline (the same simulation with every team scoring the league average), by weeks
left, and a calibration table. It prints pooled numbers only: no league id, league name or team name.

It needs Sleeper's API, so it runs in GitHub Actions: Actions → "Backtest playoff odds" → Run workflow. That reads the
built-in leagues' ids from index.html (DEFAULT_LEAGUES, already public) and prints the result in the run's log; nothing
is committed. `--selftest` runs it on 12 made-up leagues (an end-to-end check only).

## Result (Dec 10 2026, run in the browser)

`playoff_odds_backtest_browser.js` is the version Fable actually ran: the same model as the Python file, pasted into the
browser console on the hub page, reading the leagues saved in that browser (pooled output only, nothing stored).
10 finished league-seasons (2023–2025), 1,716 team-weeks, Week 3 to the second-to-last regular-season week, 3,000
simulations each. Brier score, lower is better:

| | model | records only | skill | beat it in |
|---|---|---|---|---|
| Playoffs, all 10 | 0.1047 | 0.1109 | +5.6% | 7 of 10 seasons |
| Bye | 0.0242 | 0.0260 | +7.1% | |
| Title | 0.0546 | 0.0546 | −0.1% | |
| Playoffs, 6 seasons without divisions | 0.0866 | 0.1019 | +15.0% | 5 of 6 |
| Playoffs, 4 seasons with divisions | 0.1202 | 0.1187 | −1.3% | 2 of 4 |

By games left: 1–3 left 0.0749 vs 0.0771; 4–7 left 0.0952 vs 0.1005; 8–11 left 0.1366 vs 0.1467. Calibration
(playoffs): said 3% → 5% happened (716 team-weeks), 30% → 36% (157), 50% → 46% (166), 71% → 70% (194), 95% → 92% (483).

Read: the Playoffs and Bye odds hold up; Title is no better than records alone (10 champions, a small sample), so the
page says to read it loosely. The division leagues aren't a fair test: this port seeds the top teams overall and leaves
out the division quotas and fixed brackets the page applies (its high odds ran hot there, said 94%, 85% happened). A
fair test of those leagues has to run inside the page's own playoffModel, which already takes an "as of" week.
The Actions workflow runs the Python twin with a fixed seed (4,000 simulations), as a check on this run.
