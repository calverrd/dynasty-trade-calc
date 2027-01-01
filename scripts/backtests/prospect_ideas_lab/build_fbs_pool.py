#!/usr/bin/env python3
"""All-FBS receiver pool for the WR EPA input (JANUARY_SPEC.md step 1; label-free). One row per player-season, every
position group, from sportsdataverse espn_cfb_usage_players (the file the dataset build reads). Each raw file is read and
deleted (disk). usage: build_fbs_pool.py WORK_DIR FIRST LAST [CACHE_DIR]   -> WORK_DIR/fbs_usage.csv.gz"""
import os, sys, subprocess, pandas as pd
WD, FIRST, LAST = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); CACHE = sys.argv[4] if len(sys.argv) > 4 else None
URL = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_cfb_usage_players/usage_players_{}.csv"
KEEP = ["season", "pos_team_id", "player_id", "player_name", "position_group", "games", "targets", "receptions", "receiving_yards", "target_epa", "team_targets"]
out = []
for y in range(FIRST, LAST + 1):
    c = os.path.join(CACHE, f"usage_players_{y}.csv") if CACHE else None
    f = c if c and os.path.exists(c) else os.path.join(WD, "_u.csv")
    if f.endswith("_u.csv"): subprocess.run(["curl", "-sSfL", "-o", f, URL.format(y)], check=True)
    d = pd.read_csv(f, low_memory=False, usecols=lambda x: x in KEEP)
    if f.endswith("_u.csv"): os.remove(f)
    miss = [k for k in KEEP if k not in d.columns]
    assert not miss, f"{y}: missing {miss}"
    out.append(d[KEEP]); print(y, len(d), "rows,", int((d.position_group == "WR").sum()), "WR", flush=True)
pd.concat(out).to_csv(os.path.join(WD, "fbs_usage.csv.gz"), index=False)
