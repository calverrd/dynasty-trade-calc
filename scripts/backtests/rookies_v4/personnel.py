#!/usr/bin/env python3
"""Rookies' yards a route, plain and set right for how many receivers were on the field (the owner's list of Year 2 ideas, Dec 30 2026). Not a look: a man's later seasons count only toward the league's rate by number of receivers (2016-2023), never as his result. It only asks whether
the second number says anything the first doesn't, because the first was already tested and added nothing (README.md).
    python3 personnel.py PART PBP      PART: nflverse pbp_participation_YYYY.csv saved as p_YYYY.csv; PBP: pbp_YYYY.csv.gz; 2016-2023, the seasons that say who was on the field
A route = on the field for a dropback, so a tight end who stays in to block is counted."""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); FEW = (100, 250)      # routes a rookie needs to be read (judgement)


def year(a):
    part, pbp, y = a; p = pd.read_csv(f"{part}/p_{y}.csv", usecols=["nflverse_game_id", "play_id", "offense_personnel", "offense_players"], low_memory=False).dropna()
    b = pd.read_csv(f"{pbp}/pbp_{y}.csv.gz", usecols=["game_id", "play_id", "season_type", "qb_dropback", "receiver_player_id", "receiving_yards"], low_memory=False); b = b[(b.season_type == "REG") & (b.qb_dropback == 1)]
    d = b.merge(p, left_on=["game_id", "play_id"], right_on=["nflverse_game_id", "play_id"]); d["nwr"] = pd.to_numeric(d.offense_personnel.str.extract(r"(\d+) WR")[0], errors="coerce").fillna(0).clip(1, 4); d["pid"] = d.offense_players.str.split(";")
    e = d[["nwr", "receiver_player_id", "receiving_yards", "pid"]].explode("pid"); e["y"] = np.where(e.pid == e.receiver_player_id, e.receiving_yards.fillna(0), 0.); return e.groupby(["pid", "nwr"]).agg(r=("y", "size"), y=("y", "sum")).reset_index().assign(yr=y)


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: G = pd.concat(ex.map(year, [(sys.argv[1], sys.argv[2], y) for y in range(2016, 2024)]))
    for pos in ("wr", "te"):
        R = pd.read_csv(os.path.join(HERE, "..", "rookies_v2", f"{pos}_rookies.csv"), usecols=["gsis", "yr"]).dropna().drop_duplicates(); L = G[G.pid.isin(set(R.gsis))]; s = L.groupby(["yr", "nwr"])[["r", "y"]].sum(); rate = s.y / s.r; n = L.groupby("nwr")[["r", "y"]].sum()
        print(pos.upper(), "yards a route by receivers on the field:", ", ".join(f"{int(k)}{'+' if k == 4 else ''}: {v.y / v.r:.2f} ({v.r / n.r.sum():.0%} of routes)" for k, v in n.iterrows()))
        q = G.merge(R, left_on=["pid", "yr"], right_on=["gsis", "yr"]); q["ey"] = [rate[(y, k)] * r for y, k, r in zip(q.yr, q.nwr, q.r)]; t = q.groupby("pid").agg(r=("r", "sum"), y=("y", "sum"), ey=("ey", "sum"), yr=("yr", "first")); lg = L.y.sum() / L.r.sum()
        for m in FEW:
            u = t[t.r >= m]; a, b = u.y / u.r, lg * u.y / u.ey; assert (a - b).abs().max() > 0, "the adjustment moved nobody"
            print(f"  rookies of {int(t.yr.min())}-{int(t.yr.max())} with {m}+ routes: {len(u)}; the two go together {np.corrcoef(a, b)[0, 1]:.3f} (places {a.rank().corr(b.rank()):.3f}); it moves a man {abs(a - b).mean():.2f} yards a route on average, {abs(a - b).max():.2f} at most; men differ by {a.std():.2f}")
