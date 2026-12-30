#!/usr/bin/env python3
"""scripts/refresh/build_missed.py on made-up files (nothing is downloaded): why a player has no stat line in a week.
  1. each roster code reads as the week it says, from 2016; before 2016 the season-end status is never read as the week's;
  2. byes, a canceled game, a trade, a man cut, the last week with no roster file yet, a man with no stat line all season;
  3. the injury carries through one absence and no further; "not injury related" isn't an injury;
  4. a season that comes out too small, 15% smaller than its old file, or against the stat lines is not written.
  5. the files in data/stats/missed agree with data/stats: no man has a reason for a week he has a stat line in, every week he hasn't has one.
Usage: python tests/site/check_missed.py [repo root]"""
import csv
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
sys.path.insert(0, os.path.join(ROOT, "scripts/refresh"))
import build_missed as bm  # noqa: E402

good = bad = 0


def ok(name, cond, detail=""):
    global good, bad
    good, bad = good + bool(cond), bad + (not cond)
    if not cond:
        print(f"FAIL {name}  [{detail}]")


RF = ["season", "team", "position", "status", "full_name", "gsis_id", "sleeper_id", "week", "game_type", "status_description_abbr"]
IF = ["season", "game_type", "team", "week", "gsis_id", "report_primary_injury", "report_secondary_injury", "report_status", "practice_primary_injury"]


def put(path, fields, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in fields} for r in rows)


def season(y, weeks, lines, off, snaps=True, final=True):
    """A made-up season: teams AA and BB play every week but the ones in off; lines = {id: {week: team}}."""
    d = [[w, t, "ZZ"] for t in ("AA", "BB") for w in range(1, weeks + 1) if w not in off.get(t, ())]
    return {"season": y, "final": final, "weeks": weeks, "cols": ["w", "tm", "opp", "snp"], "def": {"cols": ["w", "tm", "opp"], "rows": d},
            "players": {g: {"n": g, "pos": "WR", "sl": "", "rows": [[w, t, "ZZ", 30 if snaps else None] for w, t in ws.items()]} for g, ws in lines.items()}}


def run(y, weeks, lines, off, ros, inj=(), **k):
    with tempfile.TemporaryDirectory() as t:
        rp, ip = os.path.join(t, "r.csv"), os.path.join(t, "i.csv")
        put(rp, RF, [{"season": y, "team": tm, "position": k2.get("pos", "WR"), "status": s, "full_name": g, "gsis_id": g, "sleeper_id": k2.get("sl", ""), "week": w,
                      "game_type": k2.get("gt", "REG"), "status_description_abbr": d} for g, w, tm, s, d, *x in ros for k2 in [x[0] if x else {}]])
        put(ip, IF, [{"season": y, "game_type": "REG", "week": w, "gsis_id": g, "report_primary_injury": a, "report_secondary_injury": b, "report_status": s, "practice_primary_injury": p}
                     for g, w, a, b, s, p in inj])
        rost, ended = bm.read_rosters(rp, y)
        F = season(y, weeks, lines, off, **k)
        return bm.build(F, rost, ended, bm.read_injuries(ip), {}), F


reg = {w: "AA" for w in range(1, 9)}                                     # a regular who plays every week, so AA's games have snap counts
everyone = [("reg", w, "AA", "ACT", "A01") for w in range(1, 9)] + [("regb", w, "BB", "ACT", "A01") for w in range(1, 9)]
R = lambda out, g: out.get(g, {}).get("r")  # noqa: E731

# 1. codes, 2016 on
codes = [("RES", "R01", "ir"), ("RES", "R48", "ir"), ("RES", "R04", "pup"), ("RES", "R05", "nfi"), ("RES", "R27", "nfi"), ("RES", "R59", "cov"), ("RES", "R40", "sus"), ("RES", "R06", "away"),
         ("RES", "R77", "res"), ("EXE", "E02", "ex"), ("SUS", "", "sus"), ("PUP", "", "pup"), ("INA", "A01", "ina"), ("INA", "I02", "ina"), ("ACT", "I01", "ina"), ("DEV", "P01", "ps"),
         ("ACT", "A01", "ns"), ("CUT", "W03", "none"), ("QQQ", "", "")]
out, _ = run(2024, 3, {"reg": reg, "regb": {w: "BB" for w in reg}, **{f"m{i}": {1: "AA", 3: "AA"} for i in range(len(codes))}}, {},
             everyone + [(f"m{i}", w, "AA", *(("ACT", "A01") if w != 2 else (s, d))) for i, (s, d, _) in enumerate(codes) for w in (1, 2, 3)])
for i, (s, d, want) in enumerate(codes):
    r = R(out, f"m{i}")
    ok(f"code {s} {d or '-'} reads {want or 'unknown'}", r and r[0][:3] == [2, 2, "AA"] and (r[0][3] if len(r[0]) > 3 else "") == want, r)
# 2016-2018: ACT with no stat line can't be told from inactive, unless the report had him Out
out, _ = run(2017, 3, {"reg": reg, "a": {1: "AA"}}, {}, everyone + [("a", w, "AA", "ACT", "A01") for w in (1, 2, 3)], [("a", 3, "Knee", "", "Out", "Knee")])
ok("2017: active with no snaps is 'did not play'; ruled out is 'out'", R(out, "a") == [[2, 2, "AA", "dnp"], [3, 3, "AA", "out", "knee", "Out"]], R(out, "a"))
# no snap counts for the team that week (2011, or a Monday game whose counts aren't in): no claim about snaps
out, _ = run(2024, 3, {"reg": {1: "AA"}, "a": {1: "AA"}}, {}, everyone + [("a", w, "AA", "ACT", "A01") for w in (1, 2, 3)])
ok("active, and no snap counts for the team that week: unknown, not 'no snaps'", R(out, "a") == [[2, 3, "AA"]], R(out, "a"))

# before 2016: the status is where he ended the season
out, _ = run(2010, 8, {"reg": {w: t for w, t in reg.items() if w != 5}, "ended": {1: "AA", 2: "AA"}, "mid": {1: "AA", 6: "AA"}, "cut": {1: "AA"}}, {"AA": [5]},
             everyone + [("ended", 1, "AA", "RES", "A01"), ("ended", 2, "AA", "RES", "A01"), ("ended", 3, "AA", "RES", "I01"),
                         ("mid", 1, "AA", "ACT", "A01"), ("mid", 6, "AA", "ACT", "A01"), ("mid", 7, "AA", "ACT", "I01"), ("mid", 8, "AA", "ACT", "I02"), ("cut", 1, "AA", "CUT", "A01")],
             [("ended", 3, "Knee", "", "Out", "Knee")])
ok("before 2016: inactive while listed, then the reserve list he ended on, his bye still a bye", R(out, "ended") == [[3, 3, "AA", "out", "knee", "Out"], [4, 4, "AA", "res", "knee", "", 3], [5, 5, "AA", "bye"], [6, 8, "AA", "res", "knee", "", 3]], R(out, "ended"))
ok("before 2016: a gap he came back from isn't called injured reserve", R(out, "mid") == [[2, 4, "AA", "off"], [5, 5, "AA", "bye"], [7, 8, "AA", "ina"]], R(out, "mid"))
ok("before 2016: cut and gone has no team and no bye", R(out, "cut") == [[2, 8, "", "off"]], R(out, "cut"))

# 2. byes, a canceled game, a trade, the last week not out yet, a whole season missed
L = {"reg": {w: "AA" for w in range(1, 9) if w not in (4, 7)}, "regb": {w: "BB" for w in range(1, 9) if w != 5}}
out, _ = run(2022, 8, {**L, "t": {1: "AA", 2: "AA", 3: "AA", 6: "BB", 7: "BB", 8: "BB"}}, {"AA": [4, 7], "BB": [5]},
             [r for r in everyone if (r[2], r[1]) not in {("AA", 4), ("AA", 7), ("BB", 5)}] + [("t", w, "AA", "ACT", "A01") for w in (1, 2, 3)] + [("t", w, "BB", "ACT", "A01") for w in (6, 7, 8)]
             + [("ir", w, "AA", "RES", "R01", {"sl": "77"}) for w in (1, 2, 3, 5, 6, 8)] + [("ps", w, "AA", "DEV", "P01") for w in (1, 2, 3, 5, 6, 8)] + [("ln", w, "AA", "RES", "R01", {"pos": "OL"}) for w in (1, 2)]
             + [("pre", 2, "AA", "RES", "R01", {"gt": "POST"})])
ok("a bye, then a second week off is a game not played", R(out, "reg") == [[4, 4, "AA", "bye"], [7, 7, "AA", "nog"]], R(out, "reg"))
ok("traded across both teams' byes: the first team's bye, then the second's", R(out, "t") == [[4, 4, "AA", "bye"], [5, 5, "BB", "bye"]], R(out, "t"))
ok("out all season: his weeks, name, position and Sleeper id", out.get("ir", {}).get("n") == "ir" and out["ir"]["pos"] == "WR" and out["ir"]["s"] == "77" and R(out, "ir")[0] == [1, 3, "AA", "ir"], out.get("ir"))
ok("no file entry for a practice-squad man who never played, a lineman, or a playoff roster row", not {"ps", "ln", "pre"} & set(out), sorted(out))
out, _ = run(2024, 4, {"reg": reg, "a": {1: "AA", 2: "AA"}}, {}, [r for r in everyone if r[1] < 4] + [("a", w, "AA", "ACT" if w < 3 else "RES", "A01" if w < 3 else "R01") for w in (1, 2, 3)])
ok("the roster file isn't out for the newest week: his team, no reason", R(out, "a") == [[3, 3, "AA", "ir"], [4, 4, "AA"]], R(out, "a"))
out, _ = run(2024, 4, {"reg": reg, "a": {1: "AA"}, "b": {1: "AA", 4: "AA"}}, {}, everyone + [("a", 1, "AA", "ACT", "A01"), ("b", 1, "AA", "ACT", "A01"), ("b", 4, "AA", "ACT", "A01")])
ok("not in the file any more: not on a roster, no team", R(out, "a") == [[2, 4, "", "none"]] and R(out, "b") == [[2, 3, "AA", "none"]], [R(out, "a"), R(out, "b")])
# the same man twice in a week: the active row wins
out, _ = run(2012, 2, {"reg": reg, "a": {1: "AA"}}, {}, everyone + [("a", 1, "AA", "ACT", "A01"), ("a", 2, "AA", "TRC", "A01"), ("a", 2, "AA", "ACT", "I01")])
ok("listed twice, active and inactive: active", R(out, "a") == [[2, 2, "AA", "ns"]], R(out, "a"))

# 3. the injury
out, _ = run(2024, 8, {"reg": reg, "a": {1: "AA", 5: "AA"}}, {}, everyone + [("a", w, "AA", *(("ACT", "A01") if w in (1, 5) else ("INA", "A01") if w in (2, 8) else ("RES", "R01"))) for w in range(1, 9)],
             [("a", 2, "Quadricep", "Achilles", "Out", ""), ("a", 5, "Knee", "", "Questionable", "")])
ok("the injury he went out with carries through that absence", R(out, "a")[:2] == [[2, 2, "AA", "out", "quad, Achilles", "Out"], [3, 4, "AA", "ir", "quad, Achilles", "", 2]], R(out, "a"))
ok("... and not into the next one, or to a week he was only inactive", R(out, "a")[2:] == [[6, 7, "AA", "ir"], [8, 8, "AA", "ina"]], R(out, "a"))
ok("'not injury related' and long sentences aren't injuries; personal is kept", [bm.body("Not injury related - resting player"), bm.body("Coach's Decision", ""), bm.body("Player was ill this morning. Fully expected to play."), bm.body("Not injury related - personal matter"),
                                                                              bm.body("Knee", "knee")] == ["", "", "", "personal", "knee"])
out, _ = run(2024, 3, {"reg": reg, "a": {1: "AA"}}, {}, everyone + [("a", 1, "AA", "ACT", "A01"), ("a", 2, "AA", "RES", "R40"), ("a", 3, "AA", "DEV", "P01")], [("a", 2, "Knee", "", "Out", ""), ("a", 3, "Knee", "", "Out", "")])
ok("a suspension or the practice squad isn't given an injury", R(out, "a") == [[2, 2, "AA", "sus"], [3, 3, "AA", "ps"]], R(out, "a"))

# 4. what isn't written
F = season(2024, 3, {"a": {1: "AA"}}, {})
many = {f"g{i}": {"r": [[2, 2, "AA", "ir"]]} for i in range(400)}
ok("a full season passes", bm.check(2024, many, None, F) == "")
ok("too few players in a finished season", "only 10" in bm.check(2024, dict(list(many.items())[:10]), None, F))
ok("... but not in Week 1 of one being played", bm.check(2024, dict(list(many.items())[:10]), None, {**F, "final": False}) == "")
ok("15% fewer than the old file", "the old file has 500" in bm.check(2024, many, {"weeks": 3, "p": dict.fromkeys(range(500))}, F))
ok("a reason for a week he has a stat line in", "stat line" in bm.check(2024, {**many, "a": {"r": [[1, 2, "AA", "ir"]]}}, None, F))
with tempfile.TemporaryDirectory() as t:   # the whole script: a roster file cut short keeps the old file, and the run ends 1
    raw, st = os.path.join(t, "raw"), os.path.join(t, "stats")
    os.makedirs(raw), os.makedirs(os.path.join(st, "missed"))
    json.dump({"current": 2024, "seasons": [{"season": 2024, "weeks": 3}]}, open(os.path.join(st, "index.json"), "w"))
    json.dump(season(2024, 3, {"a": {1: "AA"}}, {}), open(os.path.join(st, "2024.json"), "w"))
    put(os.path.join(raw, "roster_weekly_2024.csv"), RF, [{"week": 1, "game_type": "REG", "gsis_id": "a", "team": "AA", "status": "ACT", "status_description_abbr": "A01", "position": "WR"}])
    put(os.path.join(raw, "injuries_2024.csv"), IF, [])
    old = '{"season":2024,"weeks":3,"built":"2024-01-01","p":{}}'
    open(os.path.join(st, "missed/2024.json"), "w").write(old)
    p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/refresh/build_missed.py"), raw, st], capture_output=True, text=True)
    ok("a roster file cut short: the old file is kept and the run says so", p.returncode == 1 and "::error::" in p.stdout and open(os.path.join(st, "missed/2024.json")).read() == old, p.stdout + p.stderr)

# 5. the files in the repo
D = os.path.join(ROOT, "data/stats")
idx = json.load(open(os.path.join(D, "index.json")))
n = gaps = clash = odd = 0
for y in [s["season"] for s in idx["seasons"] if s["season"] >= bm.FIRST and s["weeks"] > 0]:
    p = os.path.join(D, "missed", f"{y}.json")
    if not os.path.exists(p):
        ok(f"{y} has a file", y == idx["current"], p)
        continue
    M, F = json.load(open(p)), json.load(open(os.path.join(D, f"{y}.json")))
    ok(f"{y}: {bm.FEWEST}+ players", len(M["p"]) >= bm.FEWEST or not F["final"], len(M["p"]))
    iw = F["cols"].index("w")
    upto = min(M["weeks"], F["weeks"])   # this season's stats can be a day ahead
    for g, pl in F["players"].items():
        n += 1
        has, why = {r[iw] for r in pl["rows"]}, {w for r in M["p"].get(g, {"r": []})["r"] for w in range(r[0], r[1] + 1)}
        if y != idx["current"] or M["built"] >= F["built"]:
            clash += bool(has & why)
        gaps += bool(set(range(1, upto + 1)) - has - why) and y != idx["current"]
        odd += any(len(r) > 3 and r[3] not in set(bm.RES.values()) | set(bm.STATUS.values()) | {"", "res", "off", "out", "ns", "dnp", "bye", "nog"} for r in M["p"].get(g, {"r": []})["r"])
ok(f"{n} player-seasons: no reason given for a week with a stat line", n > 10000 and not clash, clash)
ok("... every other week has an entry (finished seasons)", not gaps, gaps)
ok("... and every code is one the page knows", not odd, odd)
print(f"{good} passed, {bad} failed")
sys.exit(1 if bad else 0)
