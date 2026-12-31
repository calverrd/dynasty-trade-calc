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


SF = ["game_type", "week", "pfr_player_id", "position", "team", "offense_snaps", "offense_pct"]
WF = ["player_id", "week", "season_type", "targets", "carries", "receiving_yards"]


def snap_files(t, rows):   # rows: (id, week, team, snaps, share, he has a target); the ids go through players.csv, as nflverse's do
    put(os.path.join(t, "c.csv"), SF, [{"game_type": x[0] if x else "REG", "week": w, "pfr_player_id": f"pfr-{g}", "position": "WR", "team": tm, "offense_snaps": n, "offense_pct": pct} for g, w, tm, n, pct, _, *x in rows])
    put(os.path.join(t, "w.csv"), WF, [{"player_id": g, "week": w, "season_type": "REG", "targets": 1 if box else 0, "carries": "", "receiving_yards": 0} for g, w, *_, box in [r[:6] for r in rows]])
    put(os.path.join(t, "players.csv"), ["gsis_id", "pfr_id"], [{"gsis_id": g, "pfr_id": f"pfr-{g}"} for g in dict.fromkeys(r[0] for r in rows)] + [{"gsis_id": "noid", "pfr_id": ""}])
    return bm.read_snaps(os.path.join(t, "c.csv"), os.path.join(t, "w.csv"), bm.pfr_ids(t))


def run(y, weeks, lines, off, ros, inj=(), late=(), on=(), **k):   # late: (team, week) on the schedule with no stats in; on: men with snaps and no stat line, as snap_files has them
    with tempfile.TemporaryDirectory() as t:
        rp, ip = os.path.join(t, "r.csv"), os.path.join(t, "i.csv")
        put(rp, RF, [{"season": y, "team": tm, "position": k2.get("pos", "WR"), "status": s, "full_name": g, "gsis_id": g, "sleeper_id": k2.get("sl", ""), "week": w,
                      "game_type": k2.get("gt", "REG"), "status_description_abbr": d} for g, w, tm, s, d, *x in ros for k2 in [x[0] if x else {}]])
        put(ip, IF, [{"season": y, "game_type": "REG", "week": w, "gsis_id": g, "report_primary_injury": a, "report_secondary_injury": b, "report_status": s, "practice_primary_injury": p}
                     for g, w, a, b, s, p in inj])
        rost, ended = bm.read_rosters(rp, y)
        F = season(y, weeks, lines, off, **k)
        gp = os.path.join(t, "g.csv")
        put(gp, ["season", "game_type", "week", "home_team", "away_team"], [{"season": y, "game_type": "REG", "week": w, "home_team": tm, "away_team": "ZZ"} for tm, w in
            {(r[1], r[0]) for r in F["def"]["rows"]} | set(late)] + [{"season": y - 1, "game_type": "REG", "week": w, "home_team": "AA", "away_team": "BB"} for w in range(1, 18)]
            + [{"season": y, "game_type": "WC", "week": w, "home_team": "AA", "away_team": "BB"} for w in range(1, 18)])   # last season's games and the playoffs aren't this schedule
        played, counted = snap_files(t, [(g, w, tm, 30, .5, True) for g, ws in lines.items() for w, tm in ws.items()] + list(on)) if y >= bm.FIRST_SNAP and k.get("snaps", True) else ({}, ())
        return bm.build(F, rost, ended, bm.read_injuries(ip), {}, bm.read_sched(gp, y), played, counted), F


reg = {w: "AA" for w in range(1, 9)}                                     # a regular who plays every week, so AA's games have snap counts
everyone = [("reg", w, "AA", "ACT", "A01") for w in range(1, 9)] + [("regb", w, "BB", "ACT", "A01") for w in range(1, 9)]
R = lambda out, g: out.get(g, {}).get("r")  # noqa: E731

# 1. codes, 2016 on
codes = [("RES", "R01", "ir"), ("RES", "R48", "ir"), ("RES", "R04", "pup"), ("RES", "R05", "nfi"), ("RES", "R27", "nfi"), ("RES", "R49", "nfi"), ("RES", "R59", "cov"), ("RES", "R62", "opt"),
         ("RES", "R30", "sus"), ("RES", "R33", "sus"), ("RES", "R40", "sus"), ("RES", "R02", "away"), ("RES", "R03", "away"), ("RES", "R06", "away"), ("RES", "R09", "away"), ("RES", "R77", "res"),
         ("EXE", "E02", "ex"), ("SUS", "", "sus"), ("PUP", "", "pup"), ("RSN", "", "nfi"), ("RSR", "", "cov"), ("NWT", "", "away"), ("RET", "R02", "away"), ("INA", "A01", "ina"), ("INA", "I02", "ina"),
         ("ACT", "I01", "ina"), ("DEV", "P01", "ps"), ("ACT", "A01", "ns"), ("CUT", "W03", "none"), ("UFA", "", "none"), ("RFA", "", "none"), ("TRD", "A01", "off"), ("TRC", "P01", "off"), ("TRT", "", "off"), ("QQQ", "", "")]
ok("... and that is every code in the script", {d for s, d, _ in codes if s == "RES"} - {"R77"} == set(bm.RES) and {s for s, _, _ in codes} - {"RES", "QQQ"} == set(bm.STATUS) | bm.MOVED)
out, _ = run(2024, 3, {"reg": reg, "regb": {w: "BB" for w in reg}, **{f"m{i}": {1: "AA", 3: "AA"} for i in range(len(codes))}}, {},
             everyone + [(f"m{i}", w, "AA", *(("ACT", "A01") if w != 2 else (s, d))) for i, (s, d, _) in enumerate(codes) for w in (1, 2, 3)])
for i, (s, d, want) in enumerate(codes):
    r = R(out, f"m{i}")
    ok(f"code {s} {d or '-'} reads {want or 'unknown'}", r and r[0][:3] == [2, 2, "" if want == "none" else "AA"] and (r[0][3] if len(r[0]) > 3 else "") == want, r)
# 2016-2018: ACT with no stat line can't be told from inactive, unless the report had him Out
out, _ = run(2017, 3, {"reg": reg, "a": {1: "AA"}}, {}, everyone + [("a", w, "AA", "ACT", "A01") for w in (1, 2, 3)], [("a", 3, "Knee", "", "Out", "Knee")])
ok("2017: active with no snaps is 'did not play'; ruled out is 'out'", R(out, "a") == [[2, 2, "AA", "dnp"], [3, 3, "AA", "out", "knee", "Out"]], R(out, "a"))
ok("Questionable, and nothing else, isn't ruled out", R(run(2024, 2, {"reg": reg, "a": {1: "AA"}}, {}, everyone + [("a", 1, "AA", "ACT", "A01"), ("a", 2, "AA", "INA", "A01")], [("a", 2, "Knee", "", "Questionable", "")])[0], "a") == [[2, 2, "AA", "ina", "knee", "Questionable"]])
ok("... and an active man listed Questionable who didn't get on the field isn't 'out' either", R(run(2024, 2, {"reg": reg, "a": {1: "AA"}}, {}, everyone + [("a", 1, "AA", "ACT", "A01"), ("a", 2, "AA", "ACT", "A01")], [("a", 2, "Knee", "", "Questionable", "")])[0], "a") == [[2, 2, "AA", "ns", "knee", "Questionable"]])
# where the years change: 2015 reads the week's own flag, 2016 the status; 2018 can't tell a man who dressed, 2019 can; RES with no code is injured reserve to 2019
for y, res, act in ((2015, "ns", "ns"), (2016, "ir", "dnp"), (2018, "ir", "dnp"), (2019, "ir", "ns"), (2020, "res", "ns")):
    out, _ = run(y, 3, {"reg": reg, "a": {1: "AA"}}, {}, everyone + [("a", 1, "AA", "ACT", "A01"), ("a", 2, "AA", "RES", ""), ("a", 3, "AA", "ACT", "A01")])
    got = [(r[3] if len(r) > 3 else "") for r in R(out, "a") for _ in range(r[0], r[1] + 1)]
    ok(f"{y}: a reserve row with no code is {res}, dressed with no snaps is {act}", got == [res, act], got)
# no snap counts for the team that week (2011, or a Monday game whose counts aren't in): no claim about snaps
out, _ = run(2024, 3, {"reg": {1: "AA"}, "a": {1: "AA"}}, {}, everyone + [("a", w, "AA", "ACT", "A01") for w in (1, 2, 3)])
ok("active, and no snap counts for the team that week: unknown, not 'no snaps'", R(out, "a") == [[2, 3, "AA"]], R(out, "a"))

# on the field with no stat line (the 2016-2025 files list a man only in games he has a stat in): his share of the snaps, whatever the roster file calls him
act = lambda g, *ws: [(g, w, "AA", "ACT", "A01") for w in ws]  # noqa: E731
for y, was in ((2017, "dnp"), (2024, "ns")):
    out, _ = run(y, 5, {"reg": reg, "a": {1: "AA"}}, {}, everyone + act("a", 1, 2, 3, 4, 5), on=[("a", 2, "AA", 14, .22, False), ("a", 3, "AA", 0, 0, False), ("a", 4, "AA", 1, .004, True)])
    ok(f"{y}: played with no stats, no snaps, played with stats the file leaves out", R(out, "a") == [[2, 2, "AA", "np", 22], [3, 3, "AA", was], [4, 4, "AA", "pk", 1], [5, 5, "AA", was]], R(out, "a"))
out, _ = run(2024, 6, {"reg": reg, "a": {1: "AA"}, "b": {1: "AA"}, "c": {1: "AA", 3: "AA"}}, {}, everyone + act("a", 1) + [("a", 2, "AA", "INA", "A01"), ("a", 3, "AA", "RES", "R01"), ("a", 4, "AA", "RES", "R01")] + act("b", 1, 2)
             + [("b", w, "AA", "RES", "R01") for w in (3, 4)] + act("c", 1, 3) + [("c", 2, "AA", "CUT", "W03"), ("n", 1, "AA", "ACT", "A01"), ("k", 1, "AA", "ACT", "A01")],
             [("a", 2, "Knee", "", "Out", "")], on=[("a", 3, "AA", 9, .15, False), ("b", 5, "AA", 9, .15, False), ("n", 1, "AA", 9, .15, False), ("k", 1, "AA", 9, .15, True), ("b", 6, "AA", 9, .15, False, "POST")])
ok("the snap counts win over the roster file, and the injury he was out with ends when he plays", R(out, "a")[:3] == [[2, 2, "AA", "out", "knee", "Out"], [3, 3, "AA", "np", 15], [4, 4, "AA", "ir"]], R(out, "a"))
ok("... in a week the roster file leaves him out too; a playoff game's snaps are no week of the season", R(out, "b") == [[2, 2, "AA", "ns"], [3, 4, "AA", "ir"], [5, 5, "AA", "np", 15], [6, 6, "", "off"]], R(out, "b"))
ok("cut for a week between two stints with one team: no team, so no opponent", R(out, "c")[0] == [2, 2, "", "none"], R(out, "c"))
ok("a man with no stat line all season who got on the field is in the file; one whose stats are left out isn't", R(out, "n")[0] == [1, 1, "AA", "np", 15] and "k" not in out, [R(out, "n"), R(out, "k")])
# a team that hasn't played yet (Week 1 called off, Miami and Tampa Bay in 2017): no crash, no claim
out, _ = run(2024, 1, {"regb": {1: "BB"}, "x": {1: "BB"}}, {"AA": [1]}, everyone[:1] + everyone[8:9] + [("h", 1, "AA", "RES", "R01"), ("x", 1, "BB", "ACT", "A01")])
ok("a team with no game yet doesn't stop the season", R(out, "reg") is None and (R(out, "h") is None or R(out, "h")[0][3] in ("bye", "nog")), [R(out, "reg"), R(out, "h")])

# before 2016: the status is where he ended the season
out, _ = run(2010, 8, {"reg": {w: t for w, t in reg.items() if w != 5}, "ended": {1: "AA", 2: "AA"}, "mid": {1: "AA", 6: "AA"}, "cut": {1: "AA"}}, {"AA": [5]},
             everyone + [("ended", 1, "AA", "RES", "A01"), ("ended", 2, "AA", "RES", "A01"), ("ended", 3, "AA", "RES", "I01"),
                         ("mid", 1, "AA", "ACT", "A01"), ("mid", 6, "AA", "ACT", "A01"), ("mid", 7, "AA", "ACT", "I01"), ("mid", 8, "AA", "ACT", "I02"), ("cut", 1, "AA", "CUT", "A01")],
             [("ended", 3, "Knee", "", "Out", "Knee")])
ok("before 2016: inactive while listed, then the reserve list he ended on, his bye still a bye", R(out, "ended") == [[3, 3, "AA", "out", "knee", "Out"], [4, 4, "AA", "res", "knee", "", 3], [5, 5, "AA", "bye"], [6, 8, "AA", "res", "knee", "", 3]], R(out, "ended"))
ok("before 2016: a gap he came back from isn't called injured reserve", R(out, "mid") == [[2, 4, "AA", "off"], [5, 5, "AA", "bye"], [7, 8, "AA", "ina"]], R(out, "mid"))
ok("before 2016: cut and gone has no team and no bye", R(out, "cut") == [[2, 8, "", "off"]], R(out, "cut"))

out, _ = run(2010, 6, {"reg": reg, "a": {1: "AA", 4: "AA"}}, {}, everyone + [("a", 1, "AA", "RES", "A01"), ("a", 4, "AA", "RES", "A01")])
ok("before 2016: ended on a reserve list: only the weeks after his last one are that, not the gap he came back from", R(out, "a") == [[2, 3, "AA", "off"], [5, 6, "AA", "res"]], R(out, "a"))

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
ok("not in the file any more: not on the active roster (never 'not on a roster'), no team", R(out, "a") == [[2, 4, "", "off"]] and R(out, "b") == [[2, 3, "AA", "off"]], [R(out, "a"), R(out, "b")])
# the 2020 opt-outs: one reason all season; a man who was only away stays that
out, _ = run(2020, 3, {"reg": reg}, {}, everyone + [("o", 1, "AA", "NWT", ""), ("o", 2, "AA", "RES", "R62"), ("o", 3, "AA", "RES", "R62"), ("h", 1, "AA", "NWT", ""), ("h", 2, "AA", "NWT", ""), ("h", 3, "AA", "RES", "R01")])
ok("opted out: the same words before the file had a code for it", R(out, "o") == [[1, 3, "AA", "opt"]] and R(out, "h") == [[1, 2, "AA", "away"], [3, 3, "AA", "ir"]], [R(out, "o"), R(out, "h")])
# 2020's RSR: the COVID list, or a man already on a reserve or PUP list (his practice window, or a move the file can't tell from it); rows out of order, two in a row, a week he isn't listed between
A = lambda g, *ws: [(g, w, "AA", "ACT", "A01") for w in ws]  # noqa: E731
out, _ = run(2020, 6, {"reg": reg, "c": {1: "AA", 6: "AA"}, "i": {6: "AA"}, "p": {6: "AA"}, "z": {6: "AA"}, "n": {6: "AA"}, "v": {6: "AA"}}, {}, everyone + A("c", 1, 2, 6) + [("c", w, "AA", "RSR", "A01") for w in (5, 4, 3)]
             + A("i", 6) + [("i", w, "AA", "RSR", "") for w in (5, 4)] + [("i", w, "AA", "RES", "") for w in (3, 2, 1)] + A("p", 6) + [("p", 1, "AA", "PUP", ""), ("p", 3, "AA", "RSR", ""), ("p", 5, "AA", "RSR", "")]
             + A("z", 6) + [("z", 1, "AA", "RSR", "")] + A("n", 6) + [("n", 1, "AA", "RES", "R01"), ("n", 2, "AA", "RES", "R05"), ("n", 3, "AA", "RSR", "")] + A("v", 3, 6) + [("v", 1, "AA", "RES", ""), ("v", 4, "AA", "RSR", "")])
codeat = lambda g, w: next((r[3] if len(r) > 3 else "" for r in R(out, g) if r[0] <= w <= r[1]), None)  # noqa: E731
ok("RSR after an active week is the COVID list, every week of it", [codeat("c", w) for w in (3, 4, 5)] == ["cov"] * 3, R(out, "c"))
ok("RSR after a reserve list is a reserve list", [codeat("i", w) for w in (1, 3, 4, 5)] == ["res"] * 4, R(out, "i"))
ok("... after PUP or the non-football list too, with weeks off the file between", [codeat("p", 3), codeat("p", 5), codeat("n", 3)] == ["res"] * 3, [R(out, "p"), R(out, "n")])
ok("RSR with nothing before it, or active since his reserve list: the COVID list", [codeat("z", 1), codeat("v", 4)] == ["cov", "cov"], [R(out, "z"), R(out, "v")])
# a run that goes ahead without a game (Wednesday's): its two teams aren't on a bye, before their bye or after it
L = {"reg": {w: "AA" for w in range(1, 7) if w not in (3, 6)}, "regb": {w: "BB" for w in range(1, 7) if w != 5}}
out, _ = run(2024, 6, L, {"AA": [3, 6], "BB": [5]}, [r for r in everyone if r[1] < 7], late=[("AA", 3), ("BB", 5)], final=False)
ok("a game on the schedule with no stats in is 'late', not a bye, and doesn't use his bye up", R(out, "reg") == [[3, 3, "AA", "late"], [6, 6, "AA", "bye"]] and R(out, "regb") == [[5, 5, "BB", "late"]], [R(out, "reg"), R(out, "regb")])
# the same man twice in a week: the active row wins
out, _ = run(2013, 2, {"reg": reg, "a": {1: "AA"}}, {}, everyone + [("a", 1, "AA", "ACT", "A01"), ("a", 2, "AA", "TRC", "A01"), ("a", 2, "AA", "ACT", "I01")])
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
def snap_csvs(raw):   # the snap counts and what goes with them, under the names the script asks for
    snap_files(raw, [("a", 1, "AA", 30, .5, True)])
    os.rename(os.path.join(raw, "c.csv"), os.path.join(raw, "snap_counts_2024.csv")), os.rename(os.path.join(raw, "w.csv"), os.path.join(raw, "stats_player_week_2024.csv"))


with tempfile.TemporaryDirectory() as t:   # the whole script: a roster file cut short keeps the old file, and the run ends 1
    raw, st = os.path.join(t, "raw"), os.path.join(t, "stats")
    os.makedirs(raw), os.makedirs(os.path.join(st, "missed"))
    json.dump({"current": 2024, "seasons": [{"season": 2024, "weeks": 3}]}, open(os.path.join(st, "index.json"), "w"))
    json.dump(season(2024, 3, {"a": {1: "AA"}}, {}), open(os.path.join(st, "2024.json"), "w"))
    put(os.path.join(raw, "roster_weekly_2024.csv"), RF, [{"week": 1, "game_type": "REG", "gsis_id": "a", "team": "AA", "status": "ACT", "status_description_abbr": "A01", "position": "WR"}])
    put(os.path.join(raw, "injuries_2024.csv"), IF, [])
    snap_csvs(raw)
    put(os.path.join(raw, "games.csv"), ["season", "game_type", "week", "home_team", "away_team"], [])
    old = '{"season":2024,"weeks":3,"built":"2024-01-01","p":{}}'
    open(os.path.join(st, "missed/2024.json"), "w").write(old)
    p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/refresh/build_missed.py"), raw, st], capture_output=True, text=True)
    ok("a roster file cut short: the old file is kept and the run says so", p.returncode == 1 and "::error::" in p.stdout and open(os.path.join(st, "missed/2024.json")).read() == old, p.stdout + p.stderr)

# ... and so does an injury report that can't be fetched: without it every "Out" would turn into "Inactive"
class NoNet:   # every download fails
    class request:
        Request = staticmethod(lambda *a, **k: None)
        @staticmethod
        def urlopen(*a, **k):
            e = OSError("made up")
            e.code = 404
            raise e
for gone, says in (("injuries_2024.csv", "2024"), ("roster_weekly_2024.csv", "2024"), ("snap_counts_2024.csv", "2024"), ("stats_player_week_2024.csv", "2024"), ("players.csv", "2024"), ("games.csv", "no schedule")):
    with tempfile.TemporaryDirectory() as t:
        import contextlib
        import io
        raw, st = os.path.join(t, "raw"), os.path.join(t, "stats")
        os.makedirs(raw), os.makedirs(os.path.join(st, "missed"))
        json.dump({"current": 2024, "seasons": [{"season": 2024, "weeks": 3}]}, open(os.path.join(st, "index.json"), "w"))
        json.dump(season(2024, 3, {"a": {1: "AA"}}, {}, final=False), open(os.path.join(st, "2024.json"), "w"))
        put(os.path.join(raw, "roster_weekly_2024.csv"), RF, [{"week": w, "game_type": "REG", "gsis_id": "a", "team": "AA", "status": "ACT", "status_description_abbr": "A01", "position": "WR"} for w in (1, 2, 3)])
        put(os.path.join(raw, "injuries_2024.csv"), IF, [])
        snap_csvs(raw)
        put(os.path.join(raw, "games.csv"), ["season", "game_type", "week", "home_team", "away_team"], [])
        open(os.path.join(st, "missed/2024.json"), "w").write(old)
        net, argv, bm.urllib, sys.argv = bm.urllib, sys.argv, NoNet, ["build_missed.py", raw, st]
        o, codes_ = io.StringIO(), []
        for cut in (False, True):   # the same files with nothing missing are written, so it is the missing one that stops it
            if cut:
                open(os.path.join(st, "missed/2024.json"), "w").write(old)
                os.remove(os.path.join(raw, gone))
            with contextlib.redirect_stdout(o):
                try:
                    bm.main()
                    codes_.append(0)
                except SystemExit as e:
                    codes_.append(e.code)
            codes_.append(open(os.path.join(st, "missed/2024.json")).read() == old)
        bm.urllib, sys.argv = net, argv
        ok(f"no {gone} and it can't be fetched: the old file is kept, the run ends 1 and says so", codes_ == [0, False, 1, True] and says in o.getvalue().split("::error::")[-1], [codes_, o.getvalue()[-200:]])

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
        odd += any(len(r) > 3 and r[3] not in set(bm.RES.values()) | set(bm.STATUS.values()) | {"", "res", "off", "out", "ns", "dnp", "np", "pk", "bye", "nog", "late"} for r in M["p"].get(g, {"r": []})["r"])
ok(f"{n} player-seasons: no reason given for a week with a stat line", n > 10000 and not clash, clash)
ok("... every other week has an entry (finished seasons)", not gaps, gaps)
ok("... and every code is one the page knows", not odd, odd)
# men on the field without a stat line: fullbacks and the like, whom data/stats leaves out. Until Dec 31 2026 the 2016-2025 files also left out 7,875 games of everybody else's
M = {y: json.load(open(os.path.join(D, "missed", f"{y}.json")))["p"] for y in range(2013, 2026)}
on = {y: [(g, r) for g, o in m.items() for r in o["r"] if len(r) > 3 and r[3] in ("np", "pk")] for y, m in M.items()}
with tempfile.TemporaryDirectory() as t_:   # the snap counts spell three teams the old way (10,146 rows)
    got_ = snap_files(t_, [(f"p{i}", 1, old, 30, .5, True) for i, old in enumerate(("STL", "SD", "OAK", "AA"))])
ok("an old team code in the snap counts is read as today's", ([v[0] for v in got_[0].values()], got_[1]) == (["LA", "LAC", "LV", "AA"], {("LA", 1), ("LAC", 1), ("LV", 1), ("AA", 1)}), got_)
S_ = {y: json.load(open(os.path.join(D, f"{y}.json")))["players"] for y in on}
ok("2013-2025: a man in the stats file has a row there for every game he was on the field in", not any(g in S_[y] for y, v in on.items() for g, _ in v), [(y, S_[y][g]["n"], r) for y, v in on.items() for g, r in v if g in S_[y]][:5])
ok("... and the men who aren't in it (2016 on) are still said to have played", all(v for y, v in on.items() if y > 2015), {y: len(v) for y, v in on.items()})
ok("... each with his team and a share from 1 to 100", all(r[2] and isinstance(r[4], int) and 1 <= r[4] <= 100 for v in on.values() for _, r in v))
who = {p["n"]: g for g, p in json.load(open(os.path.join(D, "2025.json")))["players"].items()}
ok("2025: Adam Thielen's Weeks 5 and 9 and Brandin Cooks's Weeks 10 and 14, on the field without a target, are games of theirs", [[r[0], r[31]] for n in ("Adam Thielen", "Brandin Cooks") for r in S_[2025][who[n]]["rows"] if r[0] in ((5, 9) if n == "Adam Thielen" else (10, 14))] == [[5, 22], [9, 6], [10, 50], [14, 36]], [S_[2025][who[n]]["rows"] for n in ("Adam Thielen", "Brandin Cooks")])
print(f"{good} passed, {bad} failed")
sys.exit(1 if bad else 0)
