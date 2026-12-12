"""Lab 50 shared code: veteran seasons from nflverse weekly stats (regular season), the shipped sell table's cells,
and the WR next-year formula's fit. Usage: imported by l50.py. RAW = folder of stats_YYYY.csv + players.csv."""
import json, os
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TAB = json.load(open(os.path.join(ROOT, "data", "age-curves.json")))["sell"]["table"]
WRF = json.load(open(os.path.join(ROOT, "data", "age-curves.json")))["nextYear"]["WR"]
COLS = ["player_id", "player_display_name", "position", "season", "week", "season_type", "fantasy_points_ppr", "receptions",
        "receiving_yards", "receiving_tds", "carries", "rushing_yards", "rushing_tds", "passing_tds", "attempts",
        "sacks_suffered", "passing_epa"]


def seasons(raw, first=1999, last=2025):
    wk = pd.concat([pd.read_csv(os.path.join(raw, f"stats_{y}.csv"), low_memory=False, usecols=COLS) for y in range(first, last + 1)])
    wk = wk[(wk.season_type == "REG") & wk.position.isin(["QB", "RB", "WR", "TE"])].copy()
    for c in COLS[6:]:
        wk[c] = wk[c].fillna(0)
    ss = wk.groupby(["player_id", "season", "position"]).agg(
        gp=("week", "count"), pts=("fantasy_points_ppr", "sum"), rec=("receptions", "sum"), ryd=("receiving_yards", "sum"),
        rtd=("receiving_tds", "sum"), car=("carries", "sum"), rush=("rushing_yards", "sum"), rutd=("rushing_tds", "sum"),
        ptd=("passing_tds", "sum"), att=("attempts", "sum"), sk=("sacks_suffered", "sum"), pepa=("passing_epa", "sum"),
        name=("player_display_name", "first")).reset_index()
    pl = pd.read_csv(os.path.join(raw, "players.csv"), low_memory=False)[["gsis_id", "birth_date"]]
    pl = pl.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id")   # as next_year_wr.py: a repeated id must not count a season twice
    ss = ss.merge(pl, left_on="player_id", right_on="gsis_id", how="left")
    ss["age"] = [(pd.Timestamp(year=int(s), month=9, day=1) - pd.Timestamp(b)).days / 365.25 if isinstance(b, str) else np.nan
                 for s, b in zip(ss.season, ss.birth_date)]
    return ss


def cell_groups(pos):
    """the shipped table's pooled cells: (side, age indexes) -> [hits, players]"""
    t = TAB[pos]; out = {}
    for side in ("top", "bot"):
        for i, c in enumerate(t[side]):
            out.setdefault((side, tuple(c)), []).append(i)
    return {(side, tuple(ix)): list(c) for (side, c), ix in out.items()}


def cell_key(pos, age, ppg):
    t = TAB[pos]
    i = sum(age >= a for a in t["ages"])
    side = "top" if ppg >= t["med"] else "bot"
    for (sd, ix) in cell_groups(pos):
        if sd == side and i in ix:
            return (sd, ix)


def logit_fit(X, y):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    m = LogisticRegression(C=1.0, max_iter=4000).fit((X - mu) / sd, y)
    return lambda Z: m.predict_proba((Z - mu) / sd)[:, 1]
