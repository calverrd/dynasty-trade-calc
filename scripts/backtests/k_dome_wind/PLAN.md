# Kicker dome and wind lab (shadow) — plan filed before any run, Dec 18 2026

Owner (Dec 18): run the kicker dome bonus and nflverse wind tests ahead of R12. Source of the ideas: the streaming site's
kicker articles (owner's uploads, read in chat; their member rankings stay out of the repo). Their claims: a dome adds
little or nothing for a kicker; high wind matters (lower accuracy).

## Model under test
The live K projection (index.html `kProjector`, scripts/proj/kdst_log.py `ours`):
`pts = lgK + 0.396 (own - lgK) + s (0.155 (implied - league implied) + 0.573 dome - 0.28)`, s = lgK / 7.81.
Roof as the site sees it before kickoff (`dome` / `closed` from the lines file; a retractable roof is blank before the
game, so no credit: N144, roof lab Dec 18). No wind term today.

## Data and window
- Kicker team-weeks from data/stats (1999-2026; 2026 through Week 14), Weeks 3+, standard kicker scoring (K_STD_SC).
- Roof, wind (mph, as recorded for the game) and lines from nflverse games.csv (REG).
- Scored: 2002-2026, 25 seasons, the same window as the roof lab. Walk-forward fits use every season from 1999 up to
  the one scored, so 2002 is the first scored season with three seasons to fit on. Rule 5: all seasons the stats files
  carry.
- Wind coverage: 93-100% of outdoor games most seasons; 2022 51%, 2023 79%, 2026 24%. A game with no wind on file gets
  no wind term (failure injection below checks this path).

## Variants (k = 4, Bonferroni)
1. `nodome`: the dome term set to 0.
2. `dome_wf`: the dome coefficient refit walk-forward (OLS of actual - nodome projection on s x dome, seasons before).
3. `wind_lin`: live + a walk-forward coefficient on s x wind mph (outdoor / open-roof games with wind on file).
4. `wind15`: live + a walk-forward coefficient on s x [wind >= 15 mph] (15: a common rule of thumb, no source; if it
   ships it gets a NUMBERS row).

## Pass bar (Lab F's, as the roof lab)
Against the live projection on all scored rows: the MAE difference's 90% week-cluster bootstrap range (3,000 draws,
Bonferroni k = 4) entirely below 0, better in at least two-thirds of seasons (17 of 25), and Spearman within week not
worse.
- Dome: if `nodome` passes, the dome term comes out. If `nodome`'s range sits above 0, the dome term has earned its
  place. If it crosses 0, the data can't tell; the owner decides (the default is no change).
- Wind: wind is as recorded for the game, not a forecast, so this is an upper bound on what a forecast could add. A pass
  means a forecast-wind test is worth building (it needs a weather source; the sandbox blocks open-meteo, Actions doesn't).

## Checks
- The variant copy of kdst_log.py returns the live K projection exactly (parity).
- Non-degenerate: every variant moves at least one row; the fitted coefficients printed per season.
- Failure injection: a row with no wind on file gets a wind term of exactly 0 in both wind variants.
- Counts: rows, seasons, dome rows, outdoor rows with wind, printed with the window.

## Forecast step (filed Dec 18, after the run above; owner and Gemini: log forecast wind first, then test dome + wind together)
- Result that set this up: wind15 passed on wind as recorded (about −0.5 pt x scale at 15+ mph, 20 of 25 seasons).
- Logging: the weather job (weather-shadow.yml, scripts/proj/weather.py) already writes each outdoor game's kickoff-window
  forecast `wind_mph` and lead time to data/weatherlog and keeps each game's last pull before kickoff. It now also runs on
  a schedule (5 slots a week before kickoffs), which starts once the file is on main.
- Grader: `grade_forecast_wind.py` (forecast vs recorded wind; wind15 with forecast wind vs recorded wind vs live, the
  coefficient refit walk-forward on recorded wind). Checks: parity (a log of recorded wind scores exactly like recorded
  wind), failure injection (failed / unknown-roof / indoor / no-wind games give no number: tests/proj/test_forecast_wind.py).
- Bar to ship: one full logged regular season (2027 Weeks 3-18 at the earliest), wind15 on forecast wind passing the
  same bar as above against live (k = 1 then: one pre-registered variant). Until then report only.
- Then the joint fit: dome and wind15 refit together (the dome coefficient may shrink once wind is in), on recorded
  wind 2002+, checked on the logged forecast season.
