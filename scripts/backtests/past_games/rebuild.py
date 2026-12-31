#!/usr/bin/env python3
"""Every game he played, in the finished seasons too (Dec 31 2026). Rebuilds the players' games in data/stats/1999-2025.json with today's build_stats.py and
leaves the rest of each file (kickers, team defense) as it is: those, and the Role Forecast's inputs, change with the January rebuild (NOTES.md).

    python3 rebuild.py RAW REPO [--write] [--python PY]

RAW: build_stats.py's own download folder, filled (stats_player_week_, snap_counts_, play_by_play_, pbp_participation_, ep_weekly_, stats_team_week_, games,
players, db_playerids). Nothing is downloaded: a file that isn't there counts as not published. Prints old against new, season by season; --write puts the
files in REPO/data/stats with players.json and index.json. This season's file isn't touched. Raises if a game or a player would be lost."""
import concurrent.futures as cf
import json
import os
import shutil
import subprocess
import sys
import tempfile

raw, repo = (os.path.abspath(p) for p in [a for a in sys.argv[1:] if not a.startswith("--") and a != (sys.argv[sys.argv.index("--python") + 1] if "--python" in sys.argv else None)][:2])
PY, WRITE = sys.argv[sys.argv.index("--python") + 1] if "--python" in sys.argv else sys.executable, "--write" in sys.argv
STATS, FIRST, LAST = os.path.join(repo, "data/stats"), 1999, 2025
NO_NET = """import urllib.request, urllib.error
def _no(req, *a, **k): raise urllib.error.HTTPError(getattr(req, 'full_url', req), 404, 'not here', {}, None)
urllib.request.urlopen = _no
"""
PTS = dict(py=.04, ptd=4, int=-2, p2=2, ry=.1, rtd=6, r2=2, rec=1, cy=.1, ctd=6, c2=2, fl=-2, sttd=6, frtd=6)   # full PPR, for the printout only
load = lambda p: json.load(open(p, encoding="utf-8"))


def standby(folder, skip=()):
    """The season files as they are, all marked final so the builder leaves them be, but the ones to build taken out."""
    os.makedirs(folder)
    for f in os.listdir(STATS):
        if f.endswith(".json") and not (f[:4].isdigit() and int(f[:4]) in skip):
            d = load(os.path.join(STATS, f))
            if f[:4].isdigit(): d["final"] = True
            json.dump(d, open(os.path.join(folder, f), "w"))


def builder(folder, tmp):
    r = subprocess.run([PY, "-W", "ignore", os.path.join(repo, "scripts/build_stats.py"), raw, folder], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": tmp})
    if r.returncode: raise SystemExit(r.stdout[-2000:] + r.stderr[-2000:])
    return r.stdout


def main():
    tmp = tempfile.mkdtemp(prefix="past_games_"); open(os.path.join(tmp, "sitecustomize.py"), "w").write(NO_NET)
    years = list(range(FIRST, LAST + 1)); parts = [years[i::4] for i in range(4)]

    def one(i):
        f = os.path.join(tmp, f"part{i}"); standby(f, parts[i]); builder(f, tmp); return {y: load(os.path.join(f, f"{y}.json")) for y in parts[i]}
    new = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for d in ex.map(one, range(4)): new.update(d)
    out, tot = os.path.join(tmp, "out"), {}; standby(out)
    for y in years:
        a, b = load(os.path.join(STATS, f"{y}.json")), new[y]; ca, cb, A, B = a["cols"], b["cols"], a["players"], b["players"]
        if cb[:len(ca)] != ca: raise SystemExit(f"{y}: the columns moved")
        pts = lambda r, c: sum(PTS[k] * (r[i] or 0) for i, k in enumerate(c) if k in PTS); wk = lambda p: {r[0]: r for r in p["rows"]}
        c = dict(players=len(B), new_men=len(set(B) - set(A)), men_with_more=0, games_added=0, ppg_off=0, of_10=0, ppg_off_10=0, lost_fumbles=0, recovery_tds=0 if "frtd" in ca else sum(r[cb.index("frtd")] for p in B.values() for r in p["rows"]))
        for g, p in A.items():
            ra, rb = wk(p), wk(B.get(g) or {"rows": []})
            if set(ra) - set(rb): raise SystemExit(f"{y}: {p['n']} would lose Week {sorted(set(ra) - set(rb))}")
            pa, pb = (sum(pts(r, cc) for r in q.values()) / len(q) for q, cc in ((ra, ca), (rb, cb)))
            c["men_with_more"] += len(rb) > len(ra); c["games_added"] += len(rb) - len(ra); c["ppg_off"] += abs(pa - pb) >= .5; c["of_10"] += pa >= 10; c["ppg_off_10"] += pa >= 10 and abs(pa - pb) >= .5
            c["lost_fumbles"] += sum(ra[w][ca.index("fl")] != rb[w][ca.index("fl")] for w in ra)
        print(y, " ".join(f"{k} {v}" for k, v in c.items()))
        for k, v in c.items(): tot[k] = tot.get(k, 0) + v
        for p in B.values(): p.pop("rf", None)      # the Role Forecast's inputs: a finished season without them stays on the older forecast until January
        json.dump({**a, "built": b["built"], "cols": cb, "players": B}, open(os.path.join(out, f"{y}.json"), "w"), separators=(",", ":"), allow_nan=False)
    print(f"{FIRST}-{LAST}", " ".join(f"{k} {v}" for k, v in tot.items()))
    builder(out, tmp)       # every file is final here, so this only writes players.json and index.json from them
    if WRITE:
        for f in [f"{y}.json" for y in years] + ["players.json"]: shutil.copy(os.path.join(out, f), os.path.join(STATS, f))
        ix, was = load(os.path.join(out, "index.json")), load(os.path.join(STATS, "index.json")); now = {s["season"]: s for s in was["seasons"]}
        ix["seasons"] = [s if s["season"] <= LAST else now[s["season"]] for s in ix["seasons"]]; ix["cols"] = was["cols"] if was["seasons"][0]["season"] > LAST else ix["cols"]
        json.dump(ix, open(os.path.join(STATS, "index.json"), "w"), separators=(",", ":"), allow_nan=False); print("written to", STATS)
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
