#!/usr/bin/env python3
"""Download the nflverse files refresh_rookies.py needs. Usage: python fetch_nflverse.py OUT_DIR [--from YEAR]

--from: the first season of weekly stats (2015 if not said). The pick odds on 2.0's label need 2011 (build_pick_odds.py --two). Snap counts always start in 2015: only the rookie tabs read them."""
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

OUT = sys.argv[1]
FIRST = int(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 2015
os.makedirs(OUT, exist_ok=True)
REL = "https://github.com/nflverse/nflverse-data/releases/download"
now = datetime.now(timezone.utc)
cur = now.year if now.month >= 8 else now.year - 1   # NFL season label

files = {
    "games.csv": "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv",
    "players.csv": f"{REL}/players/players.csv",
    "draft_picks.csv": f"{REL}/draft_picks/draft_picks.csv",
}
for y in range(FIRST, cur + 1):
    files[f"stats_player_week_{y}.csv"] = f"{REL}/stats_player/stats_player_week_{y}.csv"
    if y >= 2015:
        files[f"snap_counts_{y}.csv"] = f"{REL}/snap_counts/snap_counts_{y}.csv"


# The current season's weekly files don't exist until Week 1 is played (August and early September runs);
# the scripts read seasons only through the last one with a game played, so a missing file there is fine.
OPTIONAL = {f"stats_player_week_{cur}.csv", f"snap_counts_{cur}.csv"}


def get(url, path, optional=False):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dynasty-trade-calc-refresh"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            with open(path, "wb") as f:
                f.write(data)
            return True
        except Exception as e:  # noqa: BLE001
            if optional and getattr(e, "code", None) == 404:
                print(f"not published yet (404): {url}")
                return False
            if attempt == 3:
                raise
            print(f"retry {url}: {e}")
            time.sleep(5 * (attempt + 1))


for name, url in files.items():
    if get(url, os.path.join(OUT, name), optional=name in OPTIONAL):
        print("ok", name)
