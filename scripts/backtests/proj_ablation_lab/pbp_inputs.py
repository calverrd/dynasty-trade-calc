#!/usr/bin/env python3
"""Stage 2.5 inputs from nflverse play-by-play (PLAN.md; regular season only). Per player-game: red-zone targets
(yardline_100 <= 20) and inside-10 carries; per team-game: pass rate over expected (mean pass_oe on plays that have
it), and as a defense the EPA allowed per dropback and per rush. All raw game values: the ablation script lags them
(only weeks before the game). A season file that's missing leaves its rows missing, never zero.
usage: python3 -I pbp_inputs.py PBP_DIR FIRST LAST OUT_DIR
"""
import os, sys
import numpy as np, pandas as pd
PBP, FIRST, LAST, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
COLS = ["game_id", "season", "week", "season_type", "posteam", "defteam", "yardline_100", "play_type", "pass_attempt", "rush_attempt",
        "qb_dropback", "two_point_attempt", "pass_oe", "epa", "receiver_player_id", "rusher_player_id"]
TF = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}
P, T, missing = [], [], []
for y in range(FIRST, LAST + 1):
    f = os.path.join(PBP, f"play_by_play_{y}.csv.gz")
    if not os.path.exists(f): missing.append(y); continue
    d = pd.read_csv(f, usecols=COLS, low_memory=False)
    d = d[(d.season_type == "REG") & (d.two_point_attempt.fillna(0) == 0)]
    for c in ("posteam", "defteam"): d[c] = d[c].replace(TF)
    tgt = d[(d.pass_attempt == 1) & d.receiver_player_id.notna()]
    car = d[(d.rush_attempt == 1) & d.rusher_player_id.notna()]
    rz = tgt[tgt.yardline_100 <= 20].groupby(["game_id", "season", "week", "posteam", "receiver_player_id"]).size().rename("rz_tgt")
    i10 = car[car.yardline_100 <= 10].groupby(["game_id", "season", "week", "posteam", "rusher_player_id"]).size().rename("i10_car")
    rz.index.names = i10.index.names = ["game_id", "season", "week", "team", "player_id"]
    p = pd.concat([rz, i10], axis=1).fillna(0).reset_index()
    tm = p.groupby(["game_id", "team"])[["rz_tgt", "i10_car"]].transform("sum"); p["rz_tgt_team"], p["i10_car_team"] = tm.rz_tgt, tm.i10_car
    P.append(p)
    off = d[d.posteam.notna()].groupby(["game_id", "season", "week", "posteam"]).agg(proe=("pass_oe", "mean")).reset_index().rename(columns={"posteam": "team"})
    db = d[d.qb_dropback == 1].groupby(["game_id", "defteam"]).epa.mean().rename("def_epa_db")
    ru = d[(d.rush_attempt == 1) & (d.qb_dropback != 1)].groupby(["game_id", "defteam"]).epa.mean().rename("def_epa_rush")
    de = pd.concat([db, ru], axis=1).reset_index().rename(columns={"defteam": "team"})
    T.append(off.merge(de, on=["game_id", "team"], how="outer"))
    print(y, len(p), "player-games", len(T[-1]), "team-games", flush=True)
pd.concat(P).to_csv(os.path.join(OUT, "pbp_player_games.csv.gz"), index=False)
pd.concat(T).to_csv(os.path.join(OUT, "pbp_team_games.csv.gz"), index=False)
print("missing seasons:", missing or "none")
