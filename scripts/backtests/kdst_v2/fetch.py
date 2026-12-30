"""What this lab reads beyond stack_lab/fetch.py's files, into RAW_DIR: play-by-play and team stats 1999 on (nflverse), the kicker rows of stats_player_week, and Sleeper's own weekly K and DEF
box scores with points (public API), 2018 on. Files already there are kept. About 500 MB. usage: RAW_DIR=... python3 fetch.py"""
import gzip, io, os, time, urllib.request
import pandas as pd
RAW = os.environ["RAW_DIR"]; REL = "https://github.com/nflverse/nflverse-data/releases/download"; CUR, LAST = 2026, 15


def get(url, path, keep=lambda b: b):
    if os.path.exists(path) and os.path.getsize(path): return
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kdst-lab"}), timeout=300) as r: b = keep(r.read())
            with open(path + ".tmp", "wb") as f: f.write(b)
            os.replace(path + ".tmp", path); return
        except Exception as e:  # noqa: BLE001
            if k == 3: raise
            print("retry", url, e); time.sleep(3 * (k + 1))


def kickers(b):
    d = pd.read_csv(io.BytesIO(b), low_memory=False); n = lambda c: pd.to_numeric(d[c], errors="coerce").fillna(0); return d[(d.position == "K") | (n("fg_att") > 0) | (n("pat_att") > 0)].to_csv(index=False).encode()


for d in ("pbp", "team", "kstats", "sleeper_stats"): os.makedirs(os.path.join(RAW, d), exist_ok=True)
for y in range(1999, CUR + 1):
    get(f"{REL}/pbp/play_by_play_{y}.csv.gz", f"{RAW}/pbp/pbp_{y}.csv.gz"); get(f"{REL}/stats_team/stats_team_week_{y}.csv", f"{RAW}/team/team_{y}.csv"); get(f"{REL}/stats_player/stats_player_week_{y}.csv", f"{RAW}/kstats/k_{y}.csv", kickers)
for y in range(2018, CUR + 1):
    for w in range(1, (LAST if y == CUR else 17 if y < 2021 else 18) + 1):
        get(f"https://api.sleeper.com/stats/nfl/{y}/{w}?season_type=regular&position[]=K&position[]=DEF", f"{RAW}/sleeper_stats/{y}_{w:02d}.json.gz", gzip.compress)
print({d: len(os.listdir(os.path.join(RAW, d))) for d in ("pbp", "team", "kstats", "sleeper_stats")})
