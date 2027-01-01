# Playoff odds backtest (League tab)

`playoff_odds_backtest.py` (Claude Fable 5.2, Dec 10 2026, round-5 lab 3a) ports the League tab's playoff simulation
(index.html playoffModel / runPlayoffSim, without the Win Now lineup term, which needs past roster values) and grades it
on finished seasons, following each league's `previous_league_id` chain: Brier scores for playoffs / bye / title from
Week 3 on against a records-only baseline (the same simulation with every team scoring the league average), by weeks
left, and a calibration table. It prints pooled numbers only: no league id, league name or team name.

It needs Sleeper's API, so it runs in GitHub Actions: Actions → "Backtest playoff odds" → Run workflow. That reads the
owner's leagues from the secret MY_LEAGUES (scripts/my_leagues.mjs; they were in index.html until Dec 30 2026) and prints the result in the run's log; nothing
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

## Standalone function (J8 prep, Dec 13 2026)

- **`po_core.mjs`:** the page's own playoff odds as a standalone function. It reads `playoffModel`, `runPlayoffSim`,
  `playoffSeeds`, `mulberry32`, `hashStr` and `ptsOf` verbatim from index.html at run time (its own copy of `rebuildRecords`, which left the page Dec 31) and closes
  them over explicit inputs: league settings, teams, divisions, Win Now values, matchups, rules and "as of" week.
  - Unlike the Dec 10 port, it applies the division quotas and fixed brackets the page uses (LEAGUE_RULES).
  - It can't drift from the site, because it runs the site's code.
  - The site itself is unchanged.
- **`po_core_step0.mjs`:** checks the function against the page in headless Chromium on the made-up 12-team league.
  - Scenarios: the league as is; League B-style division quotas; a League C-style fixed division bracket; and median game +
    two-week rounds + reseeding + Max PF order. Each runs live and "as of" Weeks 3, 6 and 9.
  - Every scenario matches exactly, and a control with the Win Now term zeroed differs, so the check isn't blind.
  - Printout: `po_core_step0_out.txt`.
  - Run: `OFFLINE=1 PW_MODULE=<playwright index.mjs> CHROME_PATH=<chrome> node scripts/backtests/playoff_odds/po_core_step0.mjs .`

Found while preparing J8: the page applies division rules only for leagues listed in LEAGUE_RULES (the two built-in
leagues with custom rules). Any other Sleeper league with divisions is seeded by overall record. Sleeper's own rule:
division winners make the playoffs automatically, and in a 4-division league the top 4 seeds go to division winners
(support.sleeper.com, "How do playoff teams get determined").
