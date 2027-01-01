"""Dec 22 2026 (owner): the Rookies 2.0 Beta's weekly run, replayed over last season with the real code (season.py, current.py --season, make_beta_json.py and refresh.py's weekly()) on the real files, cut at each week.
Weeks 7 and 8 have byes, so teams stand at different games. After Week 17 the receivers, backs and tight ends have finished the weeks their hit counts, and the quarterbacks haven't. After Week 18 every one of last season's rookies has to
read exactly as the page shows him now, which a full build worked out a year later. The version before this one failed there: a week behind after Week 17, and an error after Week 18.

Usage: python3 tests/refresh/check_rookies_weekly.py RAW [repo root]     exit 1 on a problem. About a minute; needs pandas, numpy, scikit-learn
RAW: a folder with last season's nfl_week_, snaps_, roster_week_ and injuries_ files and games.csv, players.csv, draft_picks.csv (what rookies_v2/refresh.py RAW fills when run by hand)
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

RAW, ROOT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else ".")
WANT = json.load(open(os.path.join(ROOT, "data", "rookies-beta.json"), encoding="utf-8"))
YEAR, WEEKS = WANT["season"] - 1, [7, 8, 15, 16, 17, 18]
tmp = tempfile.mkdtemp(prefix="rookies_weekly_")
bad = []


def table(path):
    with open(path, newline="", encoding="utf-8") as f:
        r = list(csv.reader(f))
    return r[0], r[1:]


def save(path, head, body):
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([head] + body)


def cut(week):
    """the files as they were after that week: no later rows, no later scores"""
    d = os.path.join(tmp, f"raw{week}")
    os.makedirs(d)
    h, games = table(os.path.join(RAW, "games.csv"))
    c = {k: h.index(k) for k in ("season", "game_type", "week", "home_score", "away_score")}
    for g in games:
        if (int(g[c["season"]]), g[c["game_type"]] != "REG", int(g[c["week"]])) > (YEAR, False, week):
            g[c["home_score"]] = g[c["away_score"]] = ""
    save(os.path.join(d, "games.csv"), h, games)
    for f, kind in (("nfl_week", "season_type"), ("snaps", "game_type"), ("roster_week", "game_type"), ("injuries", "game_type")):
        h, body = table(os.path.join(RAW, f"{f}_{YEAR}.csv"))
        k, w = h.index(kind), h.index("week")
        save(os.path.join(d, f"{f}_{YEAR}.csv"), h, [r for r in body if r[k] == "REG" and int(float(r[w])) <= week])
    for f in ("players.csv", "draft_picks.csv"):
        shutil.copy(os.path.join(RAW, f), d)
    return d


try:
    # a copy of the repo that stands in last season: this season's class out of its files, and the builder's own constant a year back
    site, lab = os.path.join(tmp, "site"), os.path.join(tmp, "site", "scripts", "backtests", "rookies_v2")
    shutil.copytree(os.path.join(ROOT, "scripts"), os.path.join(site, "scripts"), ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(os.path.join(ROOT, "data"), os.path.join(site, "data"), ignore=shutil.ignore_patterns("archive", "stats"))
    shutil.copy(os.path.join(ROOT, "model-facts.js"), site)   # the marks the builders read
    p = os.path.join(lab, "build.py")
    s = open(p, encoding="utf-8").read()
    old = re.search(r"FIRST, LAST, NOW, SHUT = 1999, (\d+), (\d+), (\d+)", s)
    open(p, "w", encoding="utf-8").write(s.replace(old[0], f"FIRST, LAST, NOW, SHUT = 1999, {YEAR}, {YEAR}, {old[3]}"))
    for pos in ("wr", "rb", "te", "qb"):
        for kind in ("rookies", "weeks", "current"):
            f = os.path.join(lab, f"{pos}_{kind}.csv")
            h, body = table(f)
            save(f, h, [r for r in body if int(r[h.index("yr")]) <= YEAR])
    page = os.path.join(site, "data", "rookies-beta.json")
    first = "g = R.gaps(raw, y); assert not g[2] and not g[3], g[2:]; R.run('season.py', raw); R.stamp(y, g[1], g[0]); R.run('current.py', '--season'); R.run('make_beta_json.py')"    # the first week has nothing to be compared with
    for n, week in enumerate(WEEKS):
        code = f"import sys; sys.path.insert(0, {lab!r}); import refresh as R; raw, y = {cut(week)!r}, {YEAR}; " + (first if n == 0 else "R.weekly(raw, y, False)")
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"Week {week}: {(r.stdout + r.stderr).strip().splitlines()[-1]}")
        D = json.load(open(page, encoding="utf-8"))
        say = []
        for pos, v in D["pos"].items():
            L = [dict(zip(v["fields"], x)) for x in v["rows"] if x[1] == YEAR]
            over = week >= (18 if pos == "QB" else 17)
            most = min(week, 18 if pos == "QB" else 17)    # one fewer after his bye
            ok = (D["through"], v["over"]) == (week, over) and all(most - 1 <= x["k"] <= most and x["g"] + x["os"] + x["hu"] + x["be"] == x["k"] for x in L)
            ok = ok and all(x["h"] is not None and len(x["v"]) == (16 if over else min(x["k"], 16 if pos == "QB" else 15)) for x in L)    # every drafted rookie, every game from the first
            # (Dec 22, Gemini) 100% is for what's done: odds that round to 100 have to stop short of it. Years 2-4: never, from a rookie year (Dec 28). Career: Week 18 is in, or that
            for x in L:
                y1 = (x["y"] or [0])[0] if over else 0
                sure = lambda g: y1 >= (g if pos == "QB" else 2 * g) - 0.1
                early = [("Years 2-4", g) for g, q in zip(v["marks"], x["m"]) if q >= 100]
                early += [("career", g) for g, q in zip(v["marks"], x["a"] or []) if q is not None and q >= 100 and week < 18 and not sure(g)]
                early += [("line", "")] if any(q is not None and q >= 100 for q in x["v"]) else []
                bad += [f"Week {week}, {x['n']}: 100% with games left ({k} {g})" for k, g in early]
            say.append(f"{pos} {min(x['k'] for x in L)}-{max(x['k'] for x in L)} games{', the end' if over else ''}")
            if not ok:
                bad.append(f"Week {week}, {pos}")
        print(f"Week {week}: {'; '.join(say)}")
    n = 0
    for pos, v in D["pos"].items():
        now, page_ = ({r[2]: dict(zip(q["fields"], r)) for r in q["rows"] if r[1] == YEAR} for q in (v, WANT["pos"][pos]))
        for pk, x in page_.items():
            y = {**now[pk], "k": None, "v": [None if q is None else int(q) for q in now[pk]["v"]]}    # only the season going on has a count of team games, and a decimal in its line of odds
            n += 1
            bad += [f"{x['n']} {f}: {y[f]} here, {x[f]} on the page" for f in x if x[f] != y[f]]
    print(f"check_rookies_weekly: after Week 18, {n} rookies of {YEAR} " + ("read exactly as the page has them" if not bad else "\n  ".join(["PROBLEMS:"] + bad[:12])))
    sys.exit(1 if bad else 0)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
