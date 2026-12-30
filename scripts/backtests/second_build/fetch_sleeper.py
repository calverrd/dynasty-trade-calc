"""Sleeper's public API, into SB_RAW/sleeper: weekly projections 2018 on (QB RB WR TE K DEF) and this season's box scores. Then the 50+ yard touchdowns of the season, counted from nflverse's play-by-play. usage: python3 fetch_sleeper.py"""
import csv, gzip, io, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from common import RAW, NOW, WEEK
D = os.path.join(RAW, "sleeper"); os.makedirs(D, exist_ok=True); P = "&".join("position%5B%5D=" + x for x in ("QB", "RB", "WR", "TE", "K", "DEF"))


def one(a):
    kind, y, w = a; p = f"{D}/{kind}_{y}_{w:02d}.json.gz"
    if os.path.exists(p) and os.path.getsize(p) > 50: return
    for k in range(5):
        try: b = urllib.request.urlopen(urllib.request.Request(f"https://api.sleeper.com/{kind}/nfl/{y}/{w}?season_type=regular&{P}", headers={"User-Agent": "second-build"}), timeout=90).read(); break
        except Exception as e:  # noqa: BLE001
            if k == 4: raise
            time.sleep(3 * (k + 1))
    with gzip.open(p, "wb") as f: f.write(b)

if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, [("projections", y, w) for y in range(2018, NOW + 1) for w in range(1, 19 if y >= 2021 else 18)] + [("stats", NOW, w) for w in range(1, WEEK)]))
    out = [("week", "player_id", "kind")]
    with gzip.open(os.path.join(RAW, f"pbp_{NOW}.csv.gz"), "rt", encoding="utf-8", newline="") as h:
        for r in csv.DictReader(h):
            if r["season_type"] != "REG" or r["touchdown"] not in ("1", "1.0") or float(r["yards_gained"] or 0) < 50: continue
            w = int(float(r["week"]))
            if r["pass_touchdown"] in ("1", "1.0"): out += [(w, r["passer_player_id"], "pass"), (w, r["td_player_id"], "rec")]
            elif r["rush_touchdown"] in ("1", "1.0"): out.append((w, r["td_player_id"], "rush"))
    with open(os.path.join(RAW, f"long_td_{NOW}.csv"), "w", newline="") as h: csv.writer(h).writerows(out)
    print(len(out) - 1, "credits for touchdowns of 50+ yards")
