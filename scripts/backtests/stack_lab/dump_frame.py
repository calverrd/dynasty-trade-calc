#!/usr/bin/env python3
"""Dump the live builder's own training frame (scripts/proj/build_proj.py, unchanged up to the fit) so labs refit
exactly what ships. One anchor, matched once, or it stops. usage: python3 -I dump_frame.py REPO RAW OUT.pkl"""
import os, subprocess, sys, tempfile
REPO, RAW, OUT = sys.argv[1:4]
SRC = open(os.path.join(REPO, "scripts/proj/build_proj.py")).read()
HOOK = '    test["proj"] = predict_ppr(train, test); test["proj6"] = np.nan\n'
DUMP = '    import pickle; pickle.dump(dict(train=train, test=test, F=F, F_COMP=F_COMP, F_TIER=F_TIER, df=df[df.fut == 0], cur=cur, wk=wk), open(os.environ["LAB_OUT"], "wb")); return\n'
P = [(HOOK, DUMP), ('fresh=(y == cur))', 'fresh=False)'), ('get(GAMES_URL, "games.csv", fresh=True)', 'get(GAMES_URL, "games.csv", fresh=False)')]
for a, b in P:
    assert SRC.count(a) == 1, a[:60]
    SRC = SRC.replace(a, b)
d = tempfile.mkdtemp(); f = os.path.join(d, "build_proj.py"); open(f, "w").write(SRC)
for m in ("weather.py", "ranges.py", "stadiums.json"):
    p = os.path.join(REPO, "scripts/proj", m)
    if os.path.exists(p): open(os.path.join(d, m), "wb").write(open(p, "rb").read())
env = dict(os.environ, LAB_OUT=os.path.abspath(OUT), PROJ_LOCAL_IDS="1", PROJ_OFFSEASON="1", PROJ_RANGES_OFF="1")
r = subprocess.run([sys.executable, f, os.path.abspath(RAW), os.path.join(d, "proj.json")], env=env, capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-2500:])
