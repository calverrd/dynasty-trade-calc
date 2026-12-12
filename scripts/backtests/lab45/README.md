# Lab 45: four one-column swaps for the WR early-breakout flag (Dec 11 2026)

Gemini's list (filed before the run). Each variation replaces early_breakout in the shipped WR fit
(scripts/predraft/wr_model.py's own fit function; the replica reproduces data/predraft-wr.json's held-out odds
exactly), each draft class held out and walk-forward from 2016, 5,000 class resamples, bar at the 98.75th
percentile (four tests).

- l45_seasons_wr.py SCRATCH_ROOT CACHE_DIR: build.py's own college match in a scratch copy, saving each WR's college
  seasons (career_rows for a transfer, as the shipped breakout age) to seasons45_wr.pkl (not committed).
- l45_run.py: step 0, then V1-V4 and the diagnostic against log_rank + early_declare alone. Printout: l45_out.txt.

Result: none passes. V3 (breakout age as a number, "none found" and "no data" at zero, one column) went the right way
at every view: a February candidate beside F2 (NOTES).

Follow-ups the owner asked for after seeing V3 (exploratory, not tests):
- l45_v3_more.py: V3 against the single-test 90% bar, as of each past draft, class by class (l45_v3_more_out.txt).
- l45_v3_players.py: what V3 would change for the 2025, 2026 and 2027 WRs (l45_v3_players_out.txt).
- l45_breakout_evidence.py: what breakout age predicts on its own, inside each draft band, and the shipped flag's
  value by era (l45_breakout_evidence_out.txt).
