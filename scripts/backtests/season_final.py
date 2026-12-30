"""The January guard (Dec 23 2026): a lab that scores anything real stops here until the 2026 regular season is final. "Final" = every regular-season game of that season has a score in
the schedule file, the same rule as build_pick_odds.py. Tests and --prep / --step0 modes don't call it."""
import sys

import pandas as pd

SEASON = 2026


def is_final(games, season=SEASON):
    g = games[(games.game_type == "REG") & (games.season == season)]
    return len(g) > 0 and bool(g.home_score.notna().all())


def require_final(path, season=SEASON):
    if not is_final(pd.read_csv(path, low_memory=False), season):
        sys.exit(f"The {season} regular season isn't final in {path}: this lab doesn't score anything before then (PLAN.md).")
