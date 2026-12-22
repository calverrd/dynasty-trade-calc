"""Sleeper's own weekly K and DEF box scores and points (public API), 2018 on -> RAW_DIR/sleeper_stats/<y>_<ww>.json.gz. usage: RAW_DIR=... python3 fetch_sleeper.py"""
import gzip, os, sys, time, urllib.request
OUT = os.path.join(os.environ["RAW_DIR"], "sleeper_stats"); os.makedirs(OUT, exist_ok=True); CUR, LAST = 2026, 15
for y in range(2018, CUR + 1):
    for w in range(1, (LAST if y == CUR else 17 if y < 2021 else 18) + 1):
        f = f"{OUT}/{y}_{w:02d}.json.gz"
        if os.path.exists(f): continue
        with urllib.request.urlopen(f"https://api.sleeper.com/stats/nfl/{y}/{w}?season_type=regular&position[]=K&position[]=DEF", timeout=120) as r: b = r.read()
        with gzip.open(f, "wb") as g: g.write(b)
        time.sleep(0.2)
print(len(os.listdir(OUT)), "weeks")
