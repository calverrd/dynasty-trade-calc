# Lab 52: Weekly Report 5-week starter odds with xFP inputs (Dec 12 2026)

Plan filed first: `lab52_plan_weekly_starter_odds.txt` (12:05pm Central, sha256 72fd66b20c79518d). Spec from Gemini's
Track 3 workshop. One change from that spec: the main bound uses every season (each of 2016-2025 held out), per
CLAUDE.md rule 5, and walk-forward 2019-2025 is a second condition. Run: `python3 l52.py <repo> step0_starter_odds_role_out.txt`,
printout `l52_out.txt` (about 7 seconds).

Rows: bt_odds.py's mover rows, 2016-2025, recap weeks 5-13 (RB 2,178, WR 3,920, TE 1,670). Window: the site's stats
files start in 2016; 2026 is unfinished and is January's confirmation season.

**Step 0:** exact. starter_odds_role.py's three lines were recomputed from the lab's own rows, and the all-season refit
equals write_column.py ODDS (b0, weights, n).

## Results (gain = Brier shipped minus challenger; skill points = gain / no-skill Brier)

| | W1: season xFP for season PPG | W2: last-3 xFP + season xFP | W3: add PPG minus xFP |
|---|---|---|---|
| RB | -3.5 pts, worse in 9 of 10 | -4.0 pts, worse in 9 of 10 | **+0.7 pts, 1.67th pct +0.00001, 7 of 10; walk-forward +0.5 (5 of 7); split +; PASS** |
| WR | -1.1 pts | -1.5 pts | -0.1 pts; a calibration band off 9 points: no |
| TE | +0.0 pts; walk-forward and split worse | +0.3 pts; walk-forward and split worse | +0.1 pts; walk-forward 3 of 7: no |

- **Replacing actual points with expected points makes the odds worse at every position**, most at RB. Over the next 5
  weeks, what a player actually scored tells more than what his usage says he should have scored.
- **RB W3 passes, but only just and for the opposite reason to the idea.** The bound clears zero by 0.00001. And the extra
  input's weight is positive (+0.25): RBs who score more than their xFP keep doing so over the next 5 weeks. It is not
  touchdown luck that fades. At WR it adds nothing; at TE it fails walk-forward.
- January candidate (per the plan): RB odds with points over xFP added, refit on 2016-2025, confirmed once on 2026 weeks 5-13
  after the season is final. A 0.7-point gain is small, and this is 1 pass out of 9 tries.
