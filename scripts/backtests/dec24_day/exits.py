#!/usr/bin/env python3
"""In-game injuries from play-by-play text (2009 on): "PHI-11-A.Brown was injured during the play", and "has returned to the game" where the feed says it.
One row a player-game: at (share of the game gone when he was last hurt), back (a return note after that). Names are matched by team + jersey + week on the
weekly rosters, with the last name checked. Writes LAB_DIR/exits.pkl. usage: RAW_DIR=... LAB_DIR=... python3 exits.py"""
import os, re
import numpy as np, pandas as pd
RAW = os.environ["RAW_DIR"]; LAB = os.environ["LAB_DIR"]
TEAM = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "LA"}
P = re.compile(r"\b([A-Z]{2,3})-(\d{1,2})-([A-Za-z][\w\.\'\- ]*?) (was injured|has returned to the game)")
norm = lambda s: re.sub(r"(jr|sr|ii|iii|iv|v)$", "", re.sub(r"[^a-z ]", "", str(s).lower().replace("-", "")).replace(" ", ""))
rows = []
for y in range(2009, 2027):
    d = pd.read_parquet(f"{RAW}/pbp/pbp_{y}.parquet", columns=["week", "season_type", "desc", "game_seconds_remaining", "qtr", "play_id"])
    d = d[(d.season_type == "REG") & d.desc.fillna("").str.contains(r"was injured|has returned to the game")]
    for r in d.itertuples():
        el = 1.0 if r.qtr and r.qtr >= 5 else 1 - (r.game_seconds_remaining if r.game_seconds_remaining == r.game_seconds_remaining else 1800) / 3600
        for t, j, n, w in P.findall(r.desc):
            rows.append((y, int(r.week), TEAM.get(t, t), int(j), n, w == "was injured", el, r.play_id))
E_ = pd.DataFrame(rows, columns=["season", "week", "team", "jersey", "nm", "hurt", "at", "pid"])
ro = pd.concat([pd.read_csv(f"{RAW}/ros_{y}.csv", low_memory=False, usecols=["season", "team", "position", "jersey_number", "full_name", "last_name", "gsis_id", "week", "status"]) for y in range(2009, 2027)])
ro["team"] = ro.team.replace(TEAM); ro["jersey"] = pd.to_numeric(ro.jersey_number, errors="coerce"); ro = ro.dropna(subset=["gsis_id", "jersey"])
ro["jersey"] = ro.jersey.astype(int)
M = E_.merge(ro[["season", "week", "team", "jersey", "last_name", "full_name", "position", "gsis_id"]], on=["season", "week", "team", "jersey"], how="left")
ok = [bool(isinstance(f, str) and norm(n.split(".")[-1]) and norm(n.split(".")[-1]) in norm(f)) for n, f in zip(M.nm, M.full_name)]
M = M[ok]
print("notes", len(E_), "matched to a player", len(M.drop_duplicates(["season", "week", "team", "jersey", "pid", "hurt"])))
M = M.sort_values(["season", "week", "gsis_id", "pid"])
out = []
for (s, w, g), d in M.groupby(["season", "week", "gsis_id"]):
    h = d[d.hurt]
    if len(h):
        last = h.iloc[-1]; out.append((s, w, g, last["at"], float(((~d.hurt) & (d.pid >= last.pid)).any()), d.position.iloc[0]))
X = pd.DataFrame(out, columns=["season", "week", "player_id", "at", "back", "pos"])
X.to_pickle(f"{LAB}/exits.pkl")
s = X[X.pos.isin(["QB", "RB", "WR", "TE", "FB"])]
print(s.groupby("season").agg(n=("at", "size"), back=("back", "mean")).round(2).T.to_string())
