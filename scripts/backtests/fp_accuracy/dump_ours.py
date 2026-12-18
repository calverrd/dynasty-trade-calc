#!/usr/bin/env python3
"""Step 1 of the FantasyPros accuracy lab (shadow): our weekly PPR projection for every QB / RB / WR / TE player-week,
2021 to the current season, out of sample (each season from a fit on the seasons before it).

Runs scripts/proj/build_proj.py's own code from a temporary copy with two patches (each anchor must exist): no fresh
downloads (the cache in RAW_DIR), and, right after the live projection, a loop over seasons with the builder's own
predict_ppr that dumps the projections and stops. Writes only OUT_FILE.
usage: python3 -I dump_ours.py REPO RAW_DIR OUT_FILE [FIRST_SEASON]
"""
import os, subprocess, sys, tempfile

REPO, RAW, OUT = sys.argv[1:4]; FIRST = int(sys.argv[4]) if len(sys.argv) > 4 else 2021
src = open(os.path.join(REPO, "scripts/proj/build_proj.py")).read()
HOOK = '    test["proj"] = predict_ppr(train, test); test["proj6"] = np.nan\n'
DUMP = HOOK + f'''    _h = []
    for _S in range({FIRST}, cur + 1):   # fp_accuracy lab: out-of-sample projections, each season from the seasons before
        _tr, _te = train[train.season < _S], train[train.season == _S]
        if len(_tr) and len(_te):
            _h.append(_te[["player_id", "season", "week", "position", "team", "ppr"]].assign(proj=predict_ppr(_tr, _te)))
            print(f"  lab: season {{_S}}: {{len(_te)}} rows", flush=True)
    pd.concat(_h).to_pickle(os.environ["LAB_OUT"]); return
'''
PATCH = [(HOOK, DUMP), ('fresh=(y == cur))', 'fresh=False)'), ('get(GAMES_URL, "games.csv", fresh=True)', 'get(GAMES_URL, "games.csv", fresh=False)')]
for a, b in PATCH:
    if src.count(a) != 1:
        sys.exit(f"builder anchor missing: {a.strip()[:70]}")
    src = src.replace(a, b)
d = tempfile.mkdtemp(); f = os.path.join(d, "build_proj.py"); open(f, "w").write(src)
for m in ("weather.py", "ranges.py", "stadiums.json"):
    p = os.path.join(REPO, "scripts/proj", m)
    if os.path.exists(p): open(os.path.join(d, m), "wb").write(open(p, "rb").read())
env = dict(os.environ, LAB_OUT=os.path.abspath(OUT), PROJ_LOCAL_IDS="1", PROJ_OFFSEASON="1", PROJ_RANGES_OFF="1")
r = subprocess.run([sys.executable, f, os.path.abspath(RAW), os.path.join(d, "proj.json")], env=env, capture_output=True, text=True)
print("\n".join(l for l in r.stdout.splitlines() if "lab:" in l or "Projecting" in l))
if not os.path.exists(OUT):
    print(r.stdout[-2000:], r.stderr[-3000:]); sys.exit("the builder stopped before the dump")
print(f"wrote {OUT}")
