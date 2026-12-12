# Fable brief 41 lab scripts (Dec 11 2026, committed in patch 124)

Rules for the timeline and Waivers tests were written before the first run: PREREGISTERED_brief41.txt.
- ladder41.py REPO: the "Projected best season" ladder (WR / RB) and 15 nearest neighbours (TE), walk-forward 2019-2023
  from the rookie pages' DATA (ladder41_out.txt). Backs bucket-explorer.html's "Backtested Nov 2026" note.
- repro41.py REPO: Year 2-3 odds' season-end AUC from data/rookie-y2.json, and every BUY / MISSED TIME / JUMPED rate on
  the rookie pages re-counted from their DATA (repro41_out.txt). The rookie rates are counts on the same rookies.
- wv41.py REPO: Scout -> Waivers "Strong role" (was "Role change"), "Box-score fluke?", "1-game spike" on data/stats
  2016-2025, next four weeks against matched untagged players (wv41_out.txt).
- tl41.py REPO RAW (nflverse stats_YYYY.csv 2010-2025, players.csv) then tl41_teams.py: the League team timeline's
  curve for single players, then team order in made-up leagues (tl41_out.txt, tl41_teams_out.txt, tl41_2yr_out.txt).
  Re-graded each January (NOTES J10).
ladder41.py, repro41.py and wv41.py reproduce their printouts exactly from the repo (checked Dec 11).
