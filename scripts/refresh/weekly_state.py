#!/usr/bin/env python3
"""Tuesday refresh: do the projections steps need to run this time?

Usage: python scripts/refresh/weekly_state.py REPO_DIR [--today YYYY-MM-DD]

proj=true when any of these holds:
  - data/rookie-y2.json stops before the last stats week built (data/stats/<current>.json "weeks"), or is for another
    season: the Weekly Report can't publish until the Year 2 odds catch up
  - data/proj.json was not built today (UTC): the old Tuesday projections run refreshed the week's lines once a day,
    whether or not nflverse had the new week yet
  - a file is missing or unreadable (never blocks a refresh)
proj=false otherwise: a backup run later the same day skips the projections steps.
Prints one line and writes proj=true|false to $GITHUB_OUTPUT when it is set.
"""
import json
import os
import sys
from datetime import datetime, timezone


def state(repo, today):
    try:
        cur = int(json.load(open(os.path.join(repo, "data/stats/index.json")))["current"])
        weeks = int(json.load(open(os.path.join(repo, f"data/stats/{cur}.json")))["weeks"])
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


def main():
    args = sys.argv[1:]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if "--today" in args:
        i = args.index("--today"); today = args[i + 1]; del args[i:i + 2]
    proj, msg = state(args[0] if args else ".", today)
    print(msg)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"proj={'true' if proj else 'false'}\n")


if __name__ == "__main__":
    main()
