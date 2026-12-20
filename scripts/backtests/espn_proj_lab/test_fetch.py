#!/usr/bin/env python3
"""Offline test of fetch_espn.py's parser (rule 4 failure injection): a fake response keeps the weekly projection and
its actual, drops season rows and non-fantasy positions, and a season that answers 401 is reported, never written.
usage: python3 test_fetch.py   (runs in a temp folder)"""
import csv, gzip, os, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, "fetch_espn.py")).read()
fake = {"players": [{"player": {"id": 1, "fullName": "A QB", "defaultPositionId": 1, "proTeamId": 3, "stats": [
    {"seasonId": 2020, "statSourceId": 1, "statSplitTypeId": 1, "scoringPeriodId": 1, "appliedTotal": 18.5, "stats": {"3": 250}},
    {"seasonId": 2020, "statSourceId": 0, "statSplitTypeId": 1, "scoringPeriodId": 1, "appliedTotal": 21.0},
    {"seasonId": 2020, "statSourceId": 1, "statSplitTypeId": 0, "scoringPeriodId": 0, "appliedTotal": 300}]}},
    {"player": {"id": 2, "fullName": "A Punter", "defaultPositionId": 8, "stats": []}}]}
assert src.count("def get(y):") == 1
src = src.replace("def get(y):", "def get(y):\n    return (200, FAKE) if y == 2020 else (401, None)\ndef _live_get(y):")
os.chdir(tempfile.mkdtemp()); sys.argv = ["fetch_espn.py", "out", "2019", "2020"]
exec(compile(src, "fetch_espn.py", "exec"), {"FAKE": fake, "__name__": "__main__"})
r = list(csv.DictReader(gzip.open("out/espn_proj_2020.csv.gz", "rt")))
assert len(r) == 1 and r[0]["proj"] == "18.5" and r[0]["actual"] == "21.0" and r[0]["pos"] == "QB", r
assert not os.path.exists("out/espn_proj_2019.csv.gz"), "an errored season was written"
rep = list(csv.DictReader(open("out/espn_fetch_report.csv"))); assert rep[0]["status"] == "401" and rep[0]["proj_rows"] == "0"
print("ok: projection kept, season row and punter dropped, a 401 season reported and not written")
# (Dec 19, after run 1's HTTP 400s) the filter fallback: the first two filters answer 400, the bare request answers
src2 = open(os.path.join(here, "fetch_espn.py")).read()
assert src2.count("def get_one(y, flt):") == 1
src2 = src2.replace("def get_one(y, flt):", "def get_one(y, flt):\n    return (200, FAKE) if flt is None else (400, None)\ndef _live_get_one(y, flt):")
os.chdir(tempfile.mkdtemp()); sys.argv = ["fetch_espn.py", "out", "2020", "2020"]
exec(compile(src2, "fetch_espn.py", "exec"), {"FAKE": fake, "__name__": "__main__"})
rep = list(csv.DictReader(open("out/espn_fetch_report.csv"))); assert "none" in rep[0]["status"] and rep[0]["proj_rows"] == "1", rep
print("ok: filter fallback reaches the bare request and names it in the report")
