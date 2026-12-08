#!/usr/bin/env python3
"""Tuesday refresh: which of its optional parts need to run this time?

Usage: python scripts/refresh/weekly_state.py REPO_DIR [--today YYYY-MM-DD]
       python scripts/refresh/weekly_state.py REPO_DIR --mark-rookies [--today YYYY-MM-DD]

proj=true (the projections steps) when any of these holds:
  - data/rookie-y2.json stops before the last stats week built (data/stats/<current>.json "weeks"), or is for another
    season: the Weekly Report can't publish until the Year 2 odds catch up
  - data/proj.json was not built today (UTC): the old Tuesday projections run refreshed the week's lines once a day,
    whether or not nflverse had the new week yet
  - a file is missing or unreadable (never blocks a refresh)
rookies=true (the rookie tabs: refresh_rookies.py + build_context.py) when any of these holds:
  - data/refresh-state.json has no rookies entry, or it is for another season or an older stats week
  - the rookie tabs were not built today (UTC): the old Tuesday rookie run rebuilt them once a day
  - a file is missing or unreadable
Otherwise false: a backup run later the same day skips that part.
Prints one line per part and writes proj=… and rookies=… to $GITHUB_OUTPUT when it is set.

--mark-rookies records that the rookie tabs were just built from this stats week: data/refresh-state.json
{"rookies": {"built": today, "season": current, "stats_weeks": weeks}}. The rookie files carry no date or week of
their own, and the Actions checkout has no history to look one up, so this file is the record the gate reads.
"""
import json
import os
import sys
from datetime import datetime, timezone

STATE = "data/refresh-state.json"


def stats_now(repo):
    cur = int(json.load(open(os.path.join(repo, "data/stats/index.json")))["current"])
    weeks = int(json.load(open(os.path.join(repo, f"data/stats/{cur}.json")))["weeks"])
    return cur, weeks


def proj_state(repo, today):
    try:
        cur, weeks = stats_now(repo)
        y2 = json.load(open(os.path.join(repo, "data/rookie-y2.json")))
        y_season, y_thru = int(y2["season"]), int(y2["through"])
        built = str(json.load(open(os.path.join(repo, "data/proj.json"))).get("built", ""))[:10]
    except Exception as e:  # missing or unreadable file: treat as behind
        return True, f"could not read the stats / Year 2 / projections files ({e.__class__.__name__}: {e}); running projections"
    if y_season != cur:
        return True, f"Year 2 odds are for {y_season}, stats for {cur}; running projections"
    if y_thru < weeks:
        return True, f"Year 2 odds through Week {y_thru}, stats through Week {weeks}; running projections"
    if built != today:
        return True, f"Year 2 odds current (Week {y_thru}), projections last built {built or 'never'}; running projections for today's lines"
    return False, f"Year 2 odds through Week {y_thru} cover the stats (Week {weeks}) and projections were built today; skipping projections"


def rookie_state(repo, today):
    try:
        cur, weeks = stats_now(repo)
    except Exception as e:
        return True, f"could not read the stats files ({e.__class__.__name__}: {e}); running the rookie tabs"
    try:
        r = json.load(open(os.path.join(repo, STATE)))["rookies"]
        r_season, r_weeks, r_built = int(r["season"]), int(r["stats_weeks"]), str(r["built"])[:10]
    except Exception:
        return True, "no record of the last rookie tabs build; running the rookie tabs"
    if r_season != cur or r_weeks < weeks:
        return True, f"rookie tabs built from {r_season} Week {r_weeks}, stats now {cur} Week {weeks}; running the rookie tabs"
    if r_built != today:
        return True, f"rookie tabs cover Week {r_weeks} but were last built {r_built}; running the rookie tabs"
    return False, f"rookie tabs built today from Week {r_weeks} (stats Week {weeks}); skipping the rookie tabs"


def mark_rookies(repo, today):
    cur, weeks = stats_now(repo)
    path = os.path.join(repo, STATE)
    try: d = json.load(open(path))
    except Exception: d = {}
    d["rookies"] = {"built": today, "season": cur, "stats_weeks": weeks}
    with open(path, "w") as f:
        json.dump(d, f, indent=1)
        f.write("\n")
    print(f"recorded the rookie tabs build: {today}, {cur} Week {weeks}")


def main():
    args = sys.argv[1:]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if "--today" in args:
        i = args.index("--today"); today = args[i + 1]; del args[i:i + 2]
    mark = "--mark-rookies" in args
    args = [a for a in args if a != "--mark-rookies"]
    repo = args[0] if args else "."
    if mark:
        mark_rookies(repo, today)
        return
    proj, pmsg = proj_state(repo, today)
    rook, rmsg = rookie_state(repo, today)
    print(pmsg)
    print(rmsg)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"proj={'true' if proj else 'false'}\n")
            f.write(f"rookies={'true' if rook else 'false'}\n")


if __name__ == "__main__":
    main()
