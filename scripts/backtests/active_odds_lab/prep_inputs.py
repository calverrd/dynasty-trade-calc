#!/usr/bin/env python3
"""Active-odds lab inputs: nflverse injury reports and weekly rosters, 2019 on (game-day INA statuses start 2019),
cut to QB / RB / WR / TE regular-season rows and the columns the lab uses. Each raw file is deleted once read (disk).
usage: prep_inputs.py WORK_DIR FIRST LAST   -> WORK_DIR/inj_rows.csv.gz (one row per injury-report entry, with the
game-day roster status and the player's roster status in every earlier week of that season)"""
import os, sys, subprocess, pandas as pd
WD, FIRST, LAST = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(WD, exist_ok=True)
REL = "https://github.com/nflverse/nflverse-data/releases/download"
POS = ["QB", "RB", "WR", "TE"]
def get(url, f):
    subprocess.run(["curl", "-sSfL", "-o", f, url], check=True); return f
I, R = [], []
for y in range(FIRST, LAST + 1):
    f = get(f"{REL}/injuries/injuries_{y}.csv", os.path.join(WD, "_inj.csv"))
    i = pd.read_csv(f, low_memory=False); os.remove(f)
    I.append(i[(i.game_type == "REG") & i.position.isin(POS)][["season", "week", "team", "gsis_id", "position", "full_name",
        "report_primary_injury", "report_status", "practice_status"]])
    f = get(f"{REL}/weekly_rosters/roster_weekly_{y}.csv", os.path.join(WD, "_ros.csv"))
    r = pd.read_csv(f, low_memory=False, usecols=["season", "week", "game_type", "gsis_id", "position", "status"]); os.remove(f)
    R.append(r[(r.game_type == "REG") & r.position.isin(POS)].drop(columns="game_type").drop_duplicates(["season", "week", "gsis_id"]))
    print(y, len(I[-1]), len(R[-1]), flush=True)
I, R = pd.concat(I), pd.concat(R)
I.to_csv(os.path.join(WD, "inj_rows.csv.gz"), index=False); R.to_csv(os.path.join(WD, "roster_rows.csv.gz"), index=False)
print("wrote", len(I), "injury rows,", len(R), "roster rows")
