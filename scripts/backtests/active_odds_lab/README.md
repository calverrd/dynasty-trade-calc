# Game-day active odds (January lab, pre-registered Dec 20 2026)

PLAN.md is the plan, filed before any real run. The Dec 20 smoke runs shuffled the labels / odds, so no result exists yet.

## January run (after Week 18 is final, on swarm/dec-updates)
1. `python3 prep_inputs.py <work> 2019 2026` downloads nflverse injury reports and weekly rosters (about 400 KB kept).
2. `python3 run_active_odds.py <work> <frame>/D.pkl 2026 out` runs Stage A, scored 2020–2026. Writes `out/p_active.csv.gz`
   and `out/active_odds_out.txt`. The frame is the weekly lab frame from 2013 (`pl_base.py`'s D).
3. Run from the frame folder:
   `python3 run_proj_effect.py <pl_base.py> out/p_active.csv.gz "<Stage A's winner>" <sleeper pkl> 2026 out`.
   This is Stage B. The Sleeper pkl is (player_id, season, week, position, sl) from the ESPN lab's rows
   (te_own_fit_lab README).
4. If Stage A has no winner, Stage B doesn't run.
5. Either way, log the results in SWARM_BOARD and the NOTES January list. A pass goes to the owner before any live change.

`--smoke` on either script checks the code without producing results: Stage A shuffles the labels and scores LAST
only, and Stage B shuffles the odds and scores 2024 only.

## Dec 28: Stage A runs now (PLAN.md, Amendment 3)
The owner asked for the worth-the-time items now. Stage A is scored on 2020-2025 and 2026 Weeks 1-15; Weeks 16-18 are cut from the inputs and kept as the fresh check.
1. `python3 prep_inputs.py <work> 2019 2026`, then cut 2026 past Week 15 from `inj_rows.csv.gz`, `roster_rows.csv.gz` and `snap_rows.csv.gz` (the run stops if any is left).
2. `python3 run_active_odds.py <work> <lab>/xframe.pkl 2026 out` (the role input is stack_lab's `xframe.pkl`).
Stage B waits for an amendment of its own (it was written against the fixed blend).

