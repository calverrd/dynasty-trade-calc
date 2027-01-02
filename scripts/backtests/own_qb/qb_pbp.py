#!/usr/bin/env python3
"""One row a quarterback a game from the public play-by-play (PLAN.md): how often he drops back, is sacked, scrambles and is sent on a run, what his dropbacks are worth, how deep he throws, and his runs near the goal line.
usage: RAW_DIR=~/dec22_raw python3 qb_pbp.py OUT_FOLDER YEAR [YEAR ...] [--jan]      2026 only with --jan (PLAN.md, January), and then nothing of it is printed but how many rows"""
import os, sys
import numpy as np, pandas as pd
RAW, OUT = os.path.expanduser(os.environ["RAW_DIR"]), sys.argv[1]; K = ["season", "week", "posteam", "defteam"]
USE = ["season", "week", "season_type", "posteam", "defteam", "play_type", "qb_dropback", "qb_scramble", "qb_kneel", "qb_spike", "sack", "pass_attempt", "two_point_attempt", "epa", "qb_epa", "cpoe", "air_yards", "yardline_100", "yards_gained", "rushing_yards", "passer_player_id", "rusher_player_id", "wp", "down", "success"]
JAN = "--jan" in sys.argv
for y in (int(a) for a in sys.argv[2:] if a != "--jan"):
    assert y <= 2025 or JAN, "2026 isn't read"
    d = pd.read_csv(f"{RAW}/pbp/pbp_{y}.csv.gz", usecols=USE, low_memory=False); d = d[(d.season_type == "REG") & d.posteam.notna() & d.play_type.isin(["pass", "run"]) & (d.two_point_attempt.fillna(0) == 0) & (d.qb_spike.fillna(0) == 0)]
    b = d[d.qb_dropback == 1].copy(); b["pid"] = b.passer_player_id.fillna(b.rusher_player_id); b = b[b.pid.notna()]; thrown = (b.sack == 0) & (b.qb_scramble == 0); b["ay"] = b.air_yards.where(thrown); b["deep"] = (b.ay >= 20).where(b.ay.notna()).astype(float); b["cp"] = b.cpoe.where(thrown)
    b["scr_y"] = b.yards_gained.where(b.qb_scramble == 1, 0); g = b.groupby(K + ["pid"]); a = g.agg(db=("qb_dropback", "size"), sacks=("sack", "sum"), scr=("qb_scramble", "sum"), scr_y=("scr_y", "sum"), epa=("qb_epa", "sum"), good=("success", "sum"), cpoe=("cp", "sum"), n_cp=("cp", "count"), ay=("ay", "sum"), n_ay=("ay", "count"), deep=("deep", "sum"))
    a["rz_db"] = b[b.yardline_100 <= 20].groupby(K + ["pid"]).size(); q = set(b.pid); r = d[(d.qb_dropback != 1) & (d.qb_kneel.fillna(0) == 0) & d.rusher_player_id.isin(q)]; r = r.rename(columns={"rusher_player_id": "pid"}); h = r.groupby(K + ["pid"])
    a = a.join(h.agg(des=("play_type", "size"), des_y=("rushing_yards", "sum")), how="left"); a["des_gl"] = r[r.yardline_100 <= 5].groupby(K + ["pid"]).size(); a = a.fillna(0).reset_index()
    t = d[d.qb_kneel.fillna(0) == 0].groupby(K).agg(plays=("play_type", "size"), t_db=("qb_dropback", "sum")).reset_index(); a = a.merge(t, on=K).rename(columns={"posteam": "team", "defteam": "opp", "pid": "player_id"}); a["season"], a["week"] = a.season.astype(int), a.week.astype(int); a.to_pickle(f"{OUT}/qbg_{y}.pkl")
    if y > 2025: print(y, len(a), "rows"); continue
    m = a[a.db >= 15]; print(y, len(a), "rows |", len(m), "with 15+ dropbacks: sacked", round(m.sacks.sum() / m.db.sum(), 3), "scrambles", round(m.scr.sum() / m.db.sum(), 3), "sent runs a game", round(m.des.mean(), 2), "worth a dropback", round(m.epa.sum() / m.db.sum(), 3))
