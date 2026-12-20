# Ranges in other scoring (Dec 19 2026)

The page hid weekly ranges in every league that doesn't score exactly full PPR (N137). This checks moving a full-PPR range
into another scoring by ratio (× league Proj / PPR Proj) or by shift (+ league Proj − PPR Proj), on Sleeper's archive
2023–2025 (11,826 player-weeks, PPR projection 3+). Run: `python3 run_scoring_rescale.py <repo> <f2013 frame> <db_playerids.csv> out`.

**Result: ratio holds for half PPR and for PPR + 6-point pass TDs + yardage bonuses + TE premium (within 3 points of 20% /
20% overall and by position, apart from QB's upper tail, which the PPR band itself already shows at 25%). Standard scoring
runs a little low with ratio (24–27% of weeks under the floor for RB / WR / TE). The page uses ratio (N153).**

Where I'd look hardest: the ranges here are the `scaled` band around Sleeper's number, not the live `qgbm_swap` ranges
around the blend; Sleeper projects no yardage bonuses, so bonus leagues are tested as the page sees them.
