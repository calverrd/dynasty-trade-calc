# Fable's read of the disagreement test (Dec 24 2026)

Fable's own code behind "Fable's read" in `../PLAN.md`. It rebuilds the test from `rows_disagreement_test.csv` (this lab's rows, as sent in the review zip) and nothing here is the lab's code, except `coef.py`, which uses `lab.py`'s `X_`.
**No script computes or prints a result of a 2024, 2025 or 2026 rookie class.** The odds files hold 2011-2023 only.

Set `RAW` (nflverse `stats_player_week_2011.csv` on and `draft_picks.csv`) and `DP` (a clone of github.com/dynastyprocess/data with its history). Run each with `python3 -I` from this folder; the `.pkl` files pass rows from one script to the next and aren't kept.

| Script | What it prints (`out/`) | Finding |
|---|---|---|
| `t1.py rows_disagreement_test.csv T/t1.pkl` | both mains, rebuilt with separate fits | both mains rebuild |
| `t1b.py T/t1.pkl` | B added up other ways, without each man, by chance, other cuts and price lines | receivers; the range |
| `t1c.py T/t1.pkl` | who is flagged, the price the September before, plain rules, slopes | not a markdown under way |
| `t1d.py T/t1_c.pkl` | box-score and usage stand-ins, walk-forward and class left out | the stand-in |
| `t1e.py T/t1_c.pkl` | forms.py's live inputs refit on finished classes only | hindsight in the fit |
| `t1f.py T/t1_c_d.pkl` | A by position, the receivers by name, one class at a time, targets per team game | the plain rule; A by position |
| `t1g.py T/t1_c_d.pkl` | what one, two or three new classes can decide | one class can't confirm |
| `t1h.py T/t1_e.pkl T/t1_c_d.pkl` | receivers without each class; NFL pick and targets per team game alone | the plain rule |
| `coef.py` | the two fits on all six classes, for the rule on B alone | the rule |

Dealt-again and resampled figures use fixed seeds, so a rerun prints the same numbers. Not stamped by `../../stamp.py`: these are a review's checks, not a filed test.
