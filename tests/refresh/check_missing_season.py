"""RT-A3 (Gemini, Dec 18): refresh_rookies.py must not crash when games.csv shows a new season's first game before
nflverse publishes that season's weekly stats and snap counts. Failure injection: copy RAW, add one played game in
the next season (no weekly files for it), run the refresh on both, and require identical outputs.
The old code exits 1 with FileNotFoundError on the injected copy.

Usage: python3 -I tests/refresh/check_missing_season.py <RAW dir from fetch_nflverse.py> [repo root]   exit 1 on a problem
"""
import filecmp
import os
import shutil
import subprocess
import sys
import tempfile

import pandas as pd

RAW = os.path.abspath(sys.argv[1])
ROOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else ".")
OUTS = ["rookie-wr-tracker.html", "rookie-rb-tracker.html", "rookie-te-tracker.html", "ppg.json", "signals.json", "bf.json"]
SCRIPT = os.path.join(ROOT, "scripts", "refresh", "refresh_rookies.py")

tmp = tempfile.mkdtemp(prefix="rt_a3_")
try:
    inj = os.path.join(tmp, "raw_inj")
    shutil.copytree(RAW, inj)
    g = pd.read_csv(os.path.join(inj, "games.csv"), low_memory=False)
    played = g[g.home_score.notna() & (g.game_type == "REG")]
    nxt = int(played.season.max()) + 1
    r = played.iloc[0].copy()
    r["season"], r["week"], r["game_id"], r["home_score"], r["away_score"] = nxt, 1, f"{nxt}_01_INJECTED", 24, 17
    pd.concat([g, pd.DataFrame([r])]).to_csv(os.path.join(inj, "games.csv"), index=False)
    for f in (f"stats_player_week_{nxt}.csv", f"snap_counts_{nxt}.csv"):
        if os.path.exists(os.path.join(inj, f)):
            os.remove(os.path.join(inj, f))
    runs = {}
    for name, raw in (("normal", RAW), ("injected", inj)):
        site = os.path.join(tmp, f"site_{name}")
        os.makedirs(site)
        for f in OUTS:
            shutil.copy(os.path.join(ROOT, f), site)
        p = subprocess.run([sys.executable, "-I", SCRIPT, raw, site], capture_output=True, text=True)
        runs[name] = (p.returncode, site, p.stdout + p.stderr)
    bad = []
    for name, (code, _, log) in runs.items():
        if code != 0:
            bad.append(f"{name} run exited {code}: {log.strip().splitlines()[-1] if log.strip() else ''}")
    if "not published yet" not in runs["injected"][2]:
        bad.append("the injected run didn't print the missing-files warning")
    if not bad:
        for f in OUTS:
            if not filecmp.cmp(os.path.join(runs["normal"][1], f), os.path.join(runs["injected"][1], f), shallow=False):
                bad.append(f"{f} differs between the normal and the injected run")
    print(f"check_missing_season: injected one played {nxt} game with no {nxt} weekly files; "
          + ("all six outputs identical to the normal run" if not bad else "PROBLEMS:\n  " + "\n  ".join(bad)))
    sys.exit(1 if bad else 0)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
