#!/usr/bin/env python3
"""Active-odds lab inputs: nflverse injury reports and weekly rosters, 2019 on (game-day INA statuses start 2019),
cut to QB / RB / WR / TE regular-season rows and the columns the lab uses. Each raw file is deleted once read (disk).
usage: prep_inputs.py WORK_DIR FIRST LAST   -> WORK_DIR/inj_rows.csv.gz, roster_rows.csv.gz, snap_rows.csv.gz
(Dec 20, amended: the label is "played an offensive snap" from nflverse snap counts, joined to gsis ids through the
DynastyProcess id file, the same files the live build uses. The weekly roster's ACT was wrong for 77 of 79 Out
players it marked active, none of whom played a snap.)"""
import os, sys, subprocess, pandas as pd
WD, FIRST, LAST = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(WD, exist_ok=True)
REL = "https://github.com/nflverse/nflverse-data/releases/download"
POS = ["QB", "RB", "WR", "TE"]
def get(url, f):
    subprocess.run(["curl", "-sSfL", "-o", f, url], check=True); return f
IDS = "https://raw.githubusercontent.com/dynastyprocess/data/master/files/db_playerids.csv"   # build_proj.py IDS_URL
I, R, SN = [], [], []
for y in range(FIRST, LAST + 1):
    f = get(f"{REL}/injuries/injuries_{y}.csv", os.path.join(WD, "_inj.csv"))
    i = pd.read_csv(f, low_memory=False); os.remove(f)
    I.append(i[(i.game_type == "REG") & i.position.isin(POS)][["season", "week", "team", "gsis_id", "position", "full_name",
        "report_primary_injury", "report_status", "practice_status"]])
    f = get(f"{REL}/weekly_rosters/roster_weekly_{y}.csv", os.path.join(WD, "_ros.csv"))
    r = pd.read_csv(f, low_memory=False, usecols=["season", "week", "game_type", "gsis_id", "position", "status"]); os.remove(f)
    R.append(r[(r.game_type == "REG") & r.position.isin(POS)].drop(columns="game_type").drop_duplicates(["season", "week", "gsis_id"]))
    f = get(f"{REL}/snap_counts/snap_counts_{y}.csv", os.path.join(WD, "_snap.csv"))
    sn = pd.read_csv(f, low_memory=False, usecols=["season", "week", "game_type", "pfr_player_id", "offense_snaps"]); os.remove(f)
    SN.append(sn[sn.game_type == "REG"].drop(columns="game_type"))
    print(y, len(I[-1]), len(R[-1]), len(SN[-1]), flush=True)
I, R = pd.concat(I), pd.concat(R)
f = get(IDS, os.path.join(WD, "_ids.csv")); ids = pd.read_csv(f, low_memory=False)[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id"); os.remove(f)
SN = pd.concat(SN).merge(ids, left_on="pfr_player_id", right_on="pfr_id").groupby(["season", "week", "gsis_id"], as_index=False).offense_snaps.max()
SN.to_csv(os.path.join(WD, "snap_rows.csv.gz"), index=False); print("snap rows", len(SN))
I.to_csv(os.path.join(WD, "inj_rows.csv.gz"), index=False); R.to_csv(os.path.join(WD, "roster_rows.csv.gz"), index=False)
print("wrote", len(I), "injury rows,", len(R), "roster rows")
