"""Dec 22 2026 (owner): a finished game whose stats aren't posted yet must not reach the Year 2-3 odds. Failure injection: copy
the projections' download folder, take the newest finished game's rows out of this season's stats, and run both stages
(y2_model.py, y2_stage2.py). The result has to be what they give when that game hasn't been played: no score, no rows. Then half
of its rows go back in, which has to change nothing.
The code before the check fails this: on the real gap of Dec 21 (NE at KC, Week 15) five players' odds were off, one by 7 points.

Usage: python3 -I tests/refresh/check_late_game.py <proj_raw> [repo root]     exit 1 on a problem. About a minute a run, three runs.
proj_raw: the folder build_proj.py / y2_model.py fill (games.csv, stats_YYYY.csv, snaps_YYYY.csv, players.csv, draft_picks.csv).
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

RAW, ROOT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else ".")


def table(path):
    with open(path, newline="", encoding="utf-8") as f:
        r = list(csv.reader(f))
    return r[0], r[1:]


def save(path, head, body):
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([head] + body)


def no_dates(o):
    if isinstance(o, dict):
        return {k: no_dates(v) for k, v in o.items() if k != "built"}
    return [no_dates(x) for x in o] if isinstance(o, list) else o


tmp = tempfile.mkdtemp(prefix="late_game_")
try:
    gh, games = table(os.path.join(RAW, "games.csv"))
    G = {c: gh.index(c) for c in ("game_id", "season", "game_type", "week", "gameday", "home_score", "away_score", "home_team")}
    done = [g for g in games if g[G["game_type"]] == "REG" and g[G["home_score"]] not in ("", "NA")]
    last = max(done, key=lambda g: (int(g[G["season"]]), int(g[G["week"]]), g[G["gameday"]], g[G["game_id"]]))
    season, week, gid = int(last[G["season"]]), int(last[G["week"]]), last[G["game_id"]]
    sh, stats = table(os.path.join(RAW, f"stats_{season}.csv"))
    i = sh.index("game_id")
    his = [r for r in stats if r[i] == gid]
    if len(his) < 30:
        sys.exit(f"{gid} has {len(his)} stat rows in this folder: it needs a folder with every game in")
    out = {}
    for name in ("late", "unplayed", "half in"):
        raw, site = os.path.join(tmp, name, "raw"), os.path.join(tmp, name, "data")
        os.makedirs(raw)
        for f in os.listdir(RAW):
            if f not in ("games.csv", f"stats_{season}.csv"):
                shutil.copy(os.path.join(RAW, f), raw)
        shutil.copytree(os.path.join(ROOT, "data"), site, ignore=lambda d, fs: [f for f in fs if not (f.startswith("predraft-") or f == "rookie-y2.json")])
        body = [list(g) for g in games]
        if name == "unplayed":
            for g in body:
                if g[G["game_id"]] == gid:
                    g[G["home_score"]] = g[G["away_score"]] = ""
        save(os.path.join(raw, "games.csv"), gh, body)
        save(os.path.join(raw, f"stats_{season}.csv"), sh, [r for r in stats if r[i] != gid] + (his[::2] if name == "half in" else []))
        for f in os.listdir(raw):
            os.utime(os.path.join(raw, f))          # fresh, so the scripts download nothing
        o = os.path.join(site, "rookie-y2.json")
        for s in ("y2_model.py", "y2_stage2.py"):
            p = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "y2", s), raw, o], capture_output=True, text=True)
            if p.returncode:
                sys.exit(f"{name}: {s} exited {p.returncode}: {(p.stdout + p.stderr).strip().splitlines()[-1]}")
        out[name] = no_dates(json.load(open(o)))
    bad = [f"'{n}' differs from the game not played yet" for n in ("late", "half in") if out[n] != out["unplayed"]]
    whole = [w for w in {int(g[G["week"]]) for g in games if g[G["season"]] == str(season) and g[G["game_type"]] == "REG"}
             if w != week and all(g[G["home_score"]] not in ("", "NA") for g in games if g[G["season"]] == str(season) and g[G["game_type"]] == "REG" and int(g[G["week"]]) == w)]
    bad += [f"'{n}' says it runs through Week {out[n]['through']}, not {max(whole)}" for n in ("late", "half in") if out[n]["through"] != max(whole)]
    print(f"check_late_game: {gid} with no stats, and with half of them: "
          + (f"both stages give what they give before it is played (through Week {max(whole)})" if not bad else "PROBLEMS:\n  " + "\n  ".join(bad)))
    sys.exit(1 if bad else 0)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
