#!/usr/bin/env python3
"""Downloads everything the three Dec 22 labs read (stack_lab, role_v3, sched_edge_v2) into RAW_DIR; files already there are kept, except this season's.
nflverse weekly stats, snap counts, injuries, players and schedules; ffopportunity expected points; DynastyProcess ids and its archive of weekly consensus
ranks; Sleeper's archived weekly projections (2018 on: the first season it serves), saved as sleeper_all.pkl.
usage: RAW_DIR=~/dec22_raw python3 fetch.py [last season, default this one's]"""
import gzip, json, os, sys, time, urllib.request
import pandas as pd
RAW = os.environ.get("RAW_DIR", os.path.expanduser("~/dec22_raw")); os.makedirs(os.path.join(RAW, "sleeper"), exist_ok=True)
REL = "https://github.com/nflverse/nflverse-data/releases/download"; DP = "https://raw.githubusercontent.com/dynastyprocess/data/master/files"
now = time.localtime(); LAST = int(sys.argv[1]) if len(sys.argv) > 1 else (now.tm_year if now.tm_mon >= 9 else now.tm_year - 1)


def get(url, name, fresh=False, optional=False):
    p = os.path.join(RAW, name)
    if os.path.exists(p) and os.path.getsize(p) and not fresh:
        return p
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "dynasty-trade-calc-labs"}), timeout=180) as r:
                b = r.read()
            with open(p, "wb") as f:
                f.write(b)
            return p
        except Exception as e:  # noqa: BLE001
            if getattr(e, "code", None) == 404 and optional:
                print("  none:", url); return None
            if k == 3:
                raise
            time.sleep(3 * (k + 1))


get("https://github.com/nflverse/nfldata/raw/master/data/games.csv", "games.csv", True); get(f"{REL}/players/players.csv", "players.csv", True)
get(f"{DP}/db_playerids.csv", "db_playerids.csv", True); get(f"{DP}/db_fpecr.parquet", "fpecr.parquet", True)
for y in range(2010, LAST + 1):
    fr = y == LAST
    get(f"{REL}/stats_player/stats_player_week_{y}.csv", f"stats_{y}.csv", fr); get(f"{REL}/injuries/injuries_{y}.csv", f"inj_{y}.csv", fr, True)
    get(f"https://github.com/ffverse/ffopportunity/releases/download/latest-data/ep_weekly_{y}.csv", f"ep_{y}.csv", fr)
    if y >= 2012:
        get(f"{REL}/snap_counts/snap_counts_{y}.csv", f"snaps_{y}.csv", fr, True)
rows = []
for y in range(2018, LAST + 1):
    for w in range(1, 19 if y >= 2021 else 18):
        n = os.path.join("sleeper", f"{y}_{w:02d}.json.gz"); p = os.path.join(RAW, n)
        if not os.path.exists(p) or y == LAST:
            q = "&".join(f"position[]={x}" for x in ("QB", "RB", "WR", "TE", "K", "DEF"))
            with urllib.request.urlopen(urllib.request.Request(f"https://api.sleeper.com/projections/nfl/{y}/{w}?season_type=regular&{q}".replace("[]", "%5B%5D"), headers={"User-Agent": "dynasty-trade-calc-labs"}), timeout=60) as r:
                b = r.read()
            with gzip.open(p, "wb") as f:
                f.write(b)
            time.sleep(0.2)   # well under Sleeper's 1,000 calls a minute
        for x in json.load(gzip.open(p)):
            st, pl = x.get("stats") or {}, x.get("player") or {}
            if st:
                rows.append({"season": y, "week": w, "sid": str(x.get("player_id")), "spos": pl.get("position"), "steam": x.get("team"), "sopp": x.get("opponent"), "sdate": x.get("date"),
                             "upd": x.get("updated_at"), "inj": pl.get("injury_status"), **{f"s_{k}": v for k, v in st.items() if not k.startswith(("adp_", "pos_adp"))}})
D = pd.DataFrame(rows); D.to_pickle(os.path.join(RAW, "sleeper_all.pkl")); print("Sleeper projections:", D.groupby("season").size().to_dict())
