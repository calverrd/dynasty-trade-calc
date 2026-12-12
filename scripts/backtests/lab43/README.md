# Lab 43: grading the forecasts nobody had graded (Dec 2026)

From Fable's brief 41 registry (45 forecasts on the site; about 20 never tested on seasons or classes they weren't
built from). The plan and every pass rule were written before any run (lab43_plan_pass_rules.txt, outside the repo;
the NOTES entry quotes the rules); Gemini reviews each result; Fable spot-checks L1, L6 and L7.

- l1_pick_odds_loco.py RAW_DIR: rookie pick odds (scripts/build_pick_odds.py) with each draft class held out, the 1QB
  shift re-chosen inside each fold; plus walk-forward and class-by-class views. RAW_DIR = the nflverse files
  build_pick_odds.py reads (draft_picks.csv, games.csv, stats_player_week_YYYY.csv). Printout: l1_out.txt. KEEP.
