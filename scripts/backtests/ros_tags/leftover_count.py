"""Injury tags still on from the last game: how many of those players play the next one, and what they score against Sleeper's number (Dec 22 2026; NUMBERS N196, PLAN_2.md).

Counted from this site's own files; no fit, and nothing is chosen here. These are the counts behind the half on the Cheat Sheet, and the January window can run them on more weeks.
  1. data/projlog: the first projection run of a week, when it is a Tuesday. Sleeper's tag and points that morning, and who has stats from the week after (data/stats).
  2. DIR (optional): copies of data/depth-chart.json as it was on Tuesday mornings, named dc_YYYY-MM-DD.json (git show COMMIT:data/depth-chart.json), and games.csv (nflverse) for who
     plays when. It lists players Sleeper gives no points too, so it has more of the ones hurt in their last game.
Usage: python3 scripts/backtests/ros_tags/leftover_count.py [SEASON] [DIR GAMES_CSV]
       python3 scripts/backtests/ros_tags/leftover_count.py --jan       # J29 (PLAN_3.md): one rule for both places, read once after Week 18
"""
import csv
import glob
import json
import os
import re
import sys
from datetime import datetime

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
JAN = "--jan" in sys.argv
S = int(sys.argv[1]) if len(sys.argv) > 1 and not JAN else 2026
FIX = {"LA": "LAR", "JAC": "JAX", "WSH": "WAS"}
st = json.load(open(f"{ROOT}/data/stats/{S}.json"))
C = {c: i for i, c in enumerate(st["cols"])}
PTS = {}                                                               # Sleeper id -> {week: PPR points}: every week he has stats from
PPR = {"py": .04, "ptd": 4, "int": -2, "ry": .1, "rtd": 6, "rec": 1, "cy": .1, "ctd": 6, "fl": -2, "p2": 2, "r2": 2, "c2": 2, "sttd": 6}
assert set(PPR) <= set(C), sorted(set(PPR) - set(C))
for p in st["players"].values():
    if p.get("sl"):
        PTS.setdefault(str(p["sl"]), {}).update({int(r[C["w"]]): sum((r[C[k]] or 0) * v for k, v in PPR.items()) for r in p["rows"]})
done = max(st["weeks"]) if isinstance(st["weeks"], list) else int(st["weeks"])
def verdict(q):
    """PLAN_3.md, filed Dec 30 2026 (NUMBERS N286): q = [(week, Sleeper's points that Tuesday, points scored)], old Out or Doubtful tags at MOST points and more. One rule for the Cheat Sheet and the other three places"""
    MOST, FRESH, MEN, TURN, NEW = 3, 17, 30, .75, 10                   # 3+ points; weeks nobody has read; fewest men in all; full from here up, half under it; fewest men from the unread weeks (Fable, Dec 30)
    q = [r for r in q if r[1] >= MOST]; new = [r for r in q if r[0] >= FRESH]
    if len(q) < MEN or len(new) < NEW:
        return f"{len(q)} men, {len(new)} of them in Weeks {FRESH} on: too few, both places stay as they are"
    a, b = (sum(r[2] for r in x) / sum(r[1] for r in x) for x in (q, new))
    say = f"{len(q)} men scored {a:.0%} of Sleeper's number; the {len(new)} of Weeks {FRESH} on {b:.0%}. "
    if (a >= TURN) != (b >= TURN):
        return say + "The unseen weeks and the whole don't agree: both places stay as they are"
    return say + ("FULL in both places" if a >= TURN else "HALF in both places")


share = lambda q: f"{sum(r['w'] in PTS[r['sid']] for r in q)} of {len(q)}"
hurt = lambda r: (r["w"] - 1 if r.get("last") is None else r["last"]) in PTS[r["sid"]]
rows, left = [], 0
for f in sorted(glob.glob(f"{ROOT}/data/projlog/{S}-w*.json")):
    if not re.search(r"-w\d+\.json$", f):
        continue
    d = json.load(open(f)); w, s = int(d["week"]), d["snaps"][0]
    if datetime.strptime(s["run"], "%Y-%m-%dT%H:%MZ").weekday() != 1 or w > done:
        if JAN:
            print(f"Week {w}: left out, " + ("no stats yet" if w > done else f"its first run was {s['run']}, not a Tuesday"))
        continue
    i = {k: d["fields"].index(k) for k in ("sleeper_ppr", "status", "team", "pos")}
    for sid, x in s["p"].items():
        if x[i["team"]] in s["teams"] and x[i["status"]]:              # his team plays this week
            if sid in PTS:
                rows.append(dict(w=w, sid=sid, tag=x[i["status"]], sl=x[i["sleeper_ppr"]] or 0))
            else:
                left += 1
if JAN:
    assert done >= 18, f"stats end at Week {done}: once, after Week 18"
    TXT = f"{ROOT}/scripts/backtests/ros_tags/out/jan29.txt"
    if os.path.exists(TXT): sys.exit("out/jan29.txt is there already: read once")
    say = verdict([(r["w"], r["sl"], PTS[r["sid"]].get(r["w"], 0)) for r in rows if r["tag"] in ("Out", "Doubtful")]) + f"\n{left} tagged men with no stats all season are left out"
    sys.path.insert(0, f"{ROOT}/scripts/backtests"); from season_final import tell; tell(TXT, [say]); sys.exit()
out, res = [r for r in rows if r["tag"] in ("Out", "Doubtful")], [r for r in rows if r["tag"] in ("IR", "PUP", "NFI", "Sus")]
avg = lambda q: (sum(r["sl"] for r in q) / len(q), sum(PTS[r["sid"]].get(r["w"], 0) for r in q) / len(q)) if q else (0, 0)
print(f"{S}. Sleeper's tags on the first Tuesday run of Weeks {sorted({r['w'] for r in rows})}: players with stats this season ({left} without any left out), whose team plays that week.")
print("Out or Doubtful, played that week:", share(out))
for lo, hi in ((0, 1), (1, 3), (3, 99)):
    q = [r for r in out if lo <= r["sl"] < hi]
    a, b = avg(q)
    print(f"  Sleeper {f'{lo} to {hi}' if hi < 99 else f'{lo} or more'} PPR points: {share(q):>9}   projected {a:4.1f}, scored {b:4.1f} (0 if he sat)" + (f" = {100 * b / a:.0f}%" if a > .5 else ""))
a, b = avg(out)
print(f"  all of them: projected {a:.2f}, scored {b:.2f} = {100 * b / a:.0f}%")
print("  stats from the week before (HURT):", share([r for r in out if hurt(r)]), "| none (DNP, or a bye):", share([r for r in out if not hurt(r)]))
q = [r for r in res if r["sl"] >= 1]
a, b = avg(q)
print(f"On IR, PUP, NFI or suspended with 1+ points from Sleeper: {share(q)}   projected {a:.1f}, scored {b:.1f}")
if len(sys.argv) > 3:
    T = {}
    for r in csv.DictReader(open(sys.argv[3])):
        if r["season"] == str(S) and r["game_type"] == "REG":
            for t in (r["home_team"], r["away_team"]):
                T.setdefault(FIX.get(t, t), {})[r["gameday"]] = int(r["week"])
    al, W = [], []
    for f in sorted(glob.glob(f"{sys.argv[2]}/dc_*.json")):
        day = re.search(r"dc_(\S+)\.json", f).group(1)
        for t, L in json.load(open(f))["teams"].items():
            g = sorted(T.get(FIX.get(t, t), {}).items())
            last, nxt = max([w for d_, w in g if d_ < day], default=0), min([w for d_, w in g if d_ >= day], default=99)
            slate = min(w for x in T.values() for d_, w in x.items() if d_ >= day)
            if nxt != slate or nxt > done:                            # on a bye, or not played yet
                continue
            W.append(nxt)
            al += [dict(w=nxt, last=last, sid=str(x[0]), nm=x[1]) for x in L if x[4] in ("Out", "Doubtful") and str(x[0]) in PTS]
    al = list({(r["w"], r["sid"]): r for r in al}.values())
    print(f"Out or Doubtful on the Tuesday depth charts, Weeks {sorted(set(W))}, stats this season: hurt in the last game {share([r for r in al if hurt(r)])}; missed it {share([r for r in al if not hurt(r)])}")
    sl = {(r["w"], r["sid"]): r["sl"] for r in out}
    for nm, ok in (("3+ points from Sleeper that morning", lambda v: v >= 3), ("less, or none", lambda v: v < 3)):
        print(f"  hurt in it, Weeks with a Tuesday run, {nm}: {share([r for r in al if hurt(r) and r['w'] in {x['w'] for x in rows} and ok(sl.get((r['w'], r['sid']), 0))])}")
