#!/usr/bin/env python3
"""J24 (NOTES; leads lab, Dec 19): ESPN's public weekly projections for past seasons, for the third-source backtest.

One request per season to ESPN's public fantasy API (no login, no cookie):
  GET https://lm-api-reads.fantasy.espn.com/apis/v3/games/ffl/seasons/<Y>/segments/0/leaguedefaults/3?view=kona_player_info
with an X-Fantasy-Filter header asking for every QB / RB / WR / TE / K / D/ST. Each player's `stats` rows with
statSourceId 1 and statSplitTypeId 1 are weekly projections (scoringPeriodId = week); statSourceId 0 rows are actuals.
Writes espn_proj_<Y>.csv.gz per season: season, week, espn_id, name, pos, team, proj (appliedTotal, ESPN's default PPR
scoring), actual (appliedTotal of the actual row, the same scoring), and the projected raw stat ids as JSON (for
rescoring later). Also espn_fetch_report.csv: per season the HTTP status, players, projected rows and an error text.
Fails soft: a season that errors is reported and skipped, never written as zeros.
Snapshot mode (--snapshot): the current season's projections for weeks not yet played, saved with the fetch time, so a
later run can tell whether ESPN keeps a pregame projection or rewrites it after the games (the J24 pre-kickoff check).
usage: python3 fetch_espn.py OUT_DIR FIRST LAST [--snapshot]
"""
import csv, gzip, json, os, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
OUT, FIRST, LAST = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); SNAP = "--snapshot" in sys.argv
os.makedirs(OUT, exist_ok=True)
URL = "https://lm-api-reads.fantasy.espn.com/apis/v3/games/ffl/seasons/{y}/segments/0/leaguedefaults/3?view=kona_player_info"
SLOTS = [0, 2, 4, 6, 17, 16]   # ESPN slot ids: QB, RB, WR, TE, K, D/ST
# (Dec 19, run 1: this exact filter got HTTP 400 for every season) filters tried in order; the first that returns players
# is used and named in the report. The last is no filter at all (ESPN's default page: fewer players, but it answered
# the Dec 19 web probe for 2018, 2019 and 2024).
FILTERS = [("slots_owned", {"players": {"filterSlotIds": {"value": SLOTS}, "limit": 2000, "sortPercOwned": {"sortPriority": 1, "sortAsc": False}}}),
           ("owned", {"players": {"limit": 2000, "sortPercOwned": {"sortPriority": 1, "sortAsc": False}}}),
           ("none", None)]
POS = {1: "QB", 2: "RB", 3: "WR", 4: "TE", 5: "K", 16: "DST"}

def get(y):
    tried = []
    for name, flt in FILTERS:
        status, d = get_one(y, flt)
        tried.append(f"{name}:{status}")
        if d is not None and d.get("players"):
            return f"{status} ({name}; tried {' '.join(tried)})", d
    return " ".join(tried), None


def get_one(y, flt):
    h = {"Accept": "application/json", "User-Agent": "Mozilla/5.0"}
    if flt is not None: h["X-Fantasy-Filter"] = json.dumps(flt)
    req = urllib.request.Request(URL.format(y=y), headers=h)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 2: time.sleep(10 * (attempt + 1)); continue
            return e.code, None
        except Exception as e:   # network, timeout, bad JSON
            if attempt < 2: time.sleep(10); continue
            return str(e)[:80], None

report = []; now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
for y in range(FIRST, LAST + 1):
    status, d = get(y); rows = []
    if d is None or "players" not in d:
        report.append(dict(season=y, status=status, players=0, proj_rows=0, error="no players in the response")); print(y, status, "no players", flush=True); continue
    for e in d["players"]:
        p = e.get("player") or {}; pos = POS.get(p.get("defaultPositionId"))
        if not pos: continue
        act = {s["scoringPeriodId"]: s.get("appliedTotal") for s in p.get("stats", []) if s.get("seasonId") == y and s.get("statSourceId") == 0 and s.get("statSplitTypeId") == 1}
        for s in p.get("stats", []):
            if s.get("seasonId") != y or s.get("statSourceId") != 1 or s.get("statSplitTypeId") != 1: continue
            wk = s.get("scoringPeriodId")
            if not wk: continue
            rows.append([y, wk, p.get("id"), p.get("fullName"), pos, p.get("proTeamId"), s.get("appliedTotal"), act.get(wk), json.dumps(s.get("stats") or {}, separators=(",", ":"))])
    name = f"espn_snapshot_{y}_{now[:13].replace(':', '')}.csv.gz" if SNAP else f"espn_proj_{y}.csv.gz"
    with gzip.open(os.path.join(OUT, name), "wt", newline="") as f:
        w = csv.writer(f); w.writerow(["season", "week", "espn_id", "name", "pos", "team_id", "proj", "actual", "proj_stats"] + (["fetched"] if SNAP else []))
        for r in rows: w.writerow(r + ([now] if SNAP else []))
    weeks = sorted({r[1] for r in rows})
    report.append(dict(season=y, status=status, players=len(d["players"]), proj_rows=len(rows), error="" if rows else "no projection rows"))
    print(y, status, len(d["players"]), "players,", len(rows), "projected rows, weeks", weeks[:1], "-", weeks[-1:], flush=True)
    time.sleep(3)
with open(os.path.join(OUT, "espn_fetch_report" + ("_snapshot" if SNAP else "") + ".csv"), "w", newline="") as f:
    w = csv.DictWriter(f, ["season", "status", "players", "proj_rows", "error"]); w.writeheader(); w.writerows(report)
print("report:", report)
