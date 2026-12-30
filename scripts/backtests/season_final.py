"""The January guard (Dec 23 2026): a lab that scores anything real stops here until the 2026 regular season is final. "Final" = every regular-season game of that season has a score in
the schedule file, the same rule as build_pick_odds.py. Tests and --prep / --step0 modes don't call it.
And the files the lab grades from have to hold that whole season (Dec 30, Fable): the lab folders on this Mac were cut to Week 15 by hand, and a cut file beside a finished games.csv would have spent the test's
one run without a word. So each season file in the same folder that is there has to have rows for both teams of every game played.
  python3 season_final.py RAW [REPO]     step 1b of JANUARY_PLAN.md: says what is short, in RAW and in REPO/data/stats; stops with an error if anything is"""
import json
import os
import sys

import pandas as pd

SEASON = 2026
FILES = {"stats": "team", "ep": "posteam", "snaps": "team", "snap_counts": "team"}      # RAW's season files that have a row for each team in each game it plays, and the column with the team
SAME = {"LA": "LAR", "JAC": "JAX", "WSH": "WAS", "OAK": "LV", "SD": "LAC", "STL": "LAR"}


def is_final(games, season=SEASON):
    g = games[(games.game_type == "REG") & (games.season == season)]
    return len(g) > 0 and bool(g.home_score.notna().all())


def played(games, season=SEASON):
    """(team, week) of every game that has been played"""
    g = games[(games.game_type == "REG") & (games.season == season) & games.home_score.notna()]; c = lambda t: SAME.get(t, t)
    return {(c(t), int(w)) for a in ("home_team", "away_team") for t, w in zip(g[a], g.week)}


def short(have, want, name):
    """what a file is missing, in words; "" if nothing. have, want: sets of (team, week)"""
    no = sorted(want - have, key=lambda x: (x[1], x[0]))
    return "" if not no else f"{name} has nothing for {len(no)} of {len(want)} team games ({', '.join(f'{t} Week {w}' for t, w in no[:4])}{' ...' if len(no) > 4 else ''})"


def holes(raw, games, season=SEASON):
    """RAW's season files against the games played"""
    out = []
    for f, col in FILES.items():
        p = os.path.join(raw, f"{f}_{season}.csv")
        if os.path.exists(p):
            d = pd.read_csv(p, usecols=[col, "week"], low_memory=False).dropna(); out.append(short({(SAME.get(t, t), int(w)) for t, w in zip(d[col], d.week)}, played(games, season), os.path.basename(p)))
    return [x for x in out if x]


def site_holes(repo, games, season=SEASON):
    """the page's own season file"""
    d = json.load(open(os.path.join(repo, "data", "stats", f"{season}.json"))); w, t = d["cols"].index("w"), d["cols"].index("tm")
    x = short({(SAME.get(r[t], r[t]), int(r[w])) for p in d["players"].values() for r in p["rows"]}, played(games, season), f"data/stats/{season}.json"); return [x] if x else []


def require_final(path, season=SEASON, repo=None):
    """path: RAW/games.csv. repo: for a lab that grades from the page's own stats file"""
    g = pd.read_csv(path, low_memory=False)
    if not is_final(g, season):
        sys.exit(f"The {season} regular season isn't final in {path}: this lab doesn't score anything before then (PLAN.md).")
    bad = holes(os.path.dirname(os.path.abspath(path)), g, season) + (site_holes(repo, g, season) if repo else [])
    if bad:
        sys.exit("Not the whole season: " + "; ".join(bad) + ". Get the files again (JANUARY_PLAN.md, step 1a).")


def last_week(raw, season=SEASON):
    """how far the December labs that stop at Week 15 may read that season: 18 once RAW has it final and whole, else 15 as filed. No RAW: 15"""
    p = os.path.join(raw or "", "games.csv")
    if not raw or not os.path.exists(p):
        return 15
    g = pd.read_csv(p, low_memory=False)
    return 18 if is_final(g, season) and not holes(raw, g, season) else 15


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    raw, repo = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None; no = [f for f in ("stats", "ep") if not os.path.exists(os.path.join(raw, f"{f}_{SEASON}.csv"))]
    if not any(os.path.exists(os.path.join(raw, f"{f}_{SEASON}.csv")) for f in ("snaps", "snap_counts")): no.append("snaps")
    if no: sys.exit(f"Not in {raw}: " + ", ".join(f"{f}_{SEASON}.csv" for f in no))
    require_final(os.path.join(raw, "games.csv"), repo=repo); print(f"{SEASON} is final and whole in {raw}" + (f" and in {repo}/data/stats" if repo else ""))


if __name__ == "__main__":
    main()
