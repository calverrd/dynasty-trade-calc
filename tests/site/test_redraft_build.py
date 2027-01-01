#!/usr/bin/env python3
"""The redraft pages' daily build asks FantasyCalc for each list at most every 3 hours (its terms), whatever starts it: a day can have two runs here, the clock's and, after a red one, GitHub's own late
start (Fable, Jan 1 2027). No network: every answer is made up, and every ask is counted. Usage: python3 tests/site/test_redraft_build.py"""
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for k in ("FC_FILES_DIR", "SLEEPER_PLAYERS_FILE", "DP_IDS_FILE"): os.environ.pop(k, None)
sp = importlib.util.spec_from_file_location("brd", os.path.join(ROOT, "redraft/scripts/build_redraft_data.py")); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
bad, asked = 0, []


def ok(what, good):
    global bad
    bad += not good; print(f"{'ok  ' if good else 'FAIL'} {what}")


def answer(url, *_):
    asked.append("fantasycalc" if "fantasycalc" in url else "other")
    if "fantasycalc" not in url: raise OSError("not in this test")      # Sleeper's list: a red run
    if down: raise OSError("FantasyCalc is down")
    return json.dumps([{"player": {"id": i, "sleeperId": str(1000 + i), "position": "WR"}, "value": price + i, "trend30Day": 0, "maybeAdp": None} for i in range(1, 400)]).encode()


def run(d):
    """(asks at FantasyCalc, the values file) of one build"""
    asked.clear(); sys.argv = ["x", d]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try: B.main()
        except SystemExit: pass
    return asked.count("fantasycalc"), json.load(open(os.path.join(d, "values_redraft.json")))


B.read_local_or, B.FC_DELAY_S, B.dynasty_rows = answer, 0, lambda key: [[str(1000 + i), 500 - i] for i in range(1, 400)]
back = lambda h: (datetime.now(timezone.utc) - timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")
with tempfile.TemporaryDirectory() as d:
    def put(hours, ids=True, drop=()):
        v = {"updated": back(hours), "fields": ["sleeperId", "value", "trend30", "adp"], "formats": {k: [["1001", 7, 0, None]] for _, _, k in B.FORMATS if k not in drop}}
        json.dump(v, open(os.path.join(d, "values_redraft.json"), "w"))
        if ids: json.dump({"fields": ["name", "pos", "team", "espn", "fc", "gsis"], "p": {"1001": ["A", "WR", "X", None, 55, None], "1002": ["B", "WR", "X", None, None, None]}}, open(os.path.join(d, "players.json"), "w"))
        elif os.path.exists(os.path.join(d, "players.json")): os.remove(os.path.join(d, "players.json"))
        return v["updated"]
    down, price = False, 1000
    put(20); n, v = run(d); ok(f"the day's first run asks for all six lists ({n})", n == len(B.FORMATS) == 6 and len(v["formats"]["1qb-ppr1"]) == 399)
    at = put(1); n, v = run(d); ok("a second run an hour later asks for none, keeps the lists and the time they were asked for", n == 0 and v["updated"] == at and v["formats"]["1qb-ppr1"] == [["1001", 7, 0, None]])
    ok("and the dynasty rows, this repo's own, are fresh", len(v["dynasty"]["1qb-ppr1"]) == 399)
    ok("the players keep their FantasyCalc ids", B.asked_lately(d, datetime.now(timezone.utc))[1] == {"1001": 55})
    put(2.9); ok("2.9 hours: none", run(d)[0] == 0); put(3.1); ok("3.1 hours: all six", run(d)[0] == 6)
    put(-1); ok("a time still to come (a clock that is off): all six", run(d)[0] == 6)
    put(1, ids=False); ok("no list of players to take the ids from: all six", run(d)[0] == 6)
    put(1, drop=("sf-ppr1",)); ok("a list missing from the last run: all six", run(d)[0] == 6)
    put(20); down = True; n, v = run(d); ok("FantasyCalc down on the first run: the old lists stay", n == 6 and v["formats"]["1qb-ppr1"] == [["1001", 7, 0, None]] if v else False)
print("all passed" if not bad else f"{bad} failed"); sys.exit(1 if bad else 0)
