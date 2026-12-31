#!/usr/bin/env python3
"""The live Year 2-3 model's own frame (scripts/y2/y2_model.py, from a copy that stops before writing), with classes back to 1999. Classes after 2023 are
dropped before anything is saved. usage: LAB_DIR=... python3 -I rookie_frame.py REPO RAW_DIR OUT_PKL"""
import os, subprocess, sys, tempfile, shutil
REPO, RAW, OUT = map(os.path.abspath, sys.argv[1:4])
s = open(os.path.join(REPO, "scripts/y2/y2_model.py")).read()
TGT = os.path.join(os.environ["LAB_DIR"], "targets.pkl")   # 2003-2008's targets, from the play text (targets.py)
HOOK = 'wk["tep"] = wk.fantasy_points_ppr'
FILL = f'_t = pd.read_pickle({TGT!r}); _t = _t[_t.season.between(2003, 2008)]; wk = wk.merge(_t, on=["player_id", "season", "week"], how="left"); wk["targets"] = np.where(wk.season.between(2003, 2008), wk[["tgt_x", "receptions"]].max(axis=1).fillna(0), wk.targets)\n'
for a, b in (('FIRST, FIRST_SNAP = 2011, 2013', 'FIRST, FIRST_SNAP = 1999, 2013'), (HOOK, FILL + HOOK),
             ('\nout = {"built"', f'\nF[F.yr <= 2023].to_pickle({OUT!r}); raise SystemExit(0)   # lab hook\nout = {{"built"')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "scripts/y2")); os.makedirs(os.path.join(d, "scripts/refresh")); shutil.copytree(os.path.join(REPO, "data"), os.path.join(d, "data"))
for q in ("y2", "refresh"):
    for f in os.listdir(os.path.join(REPO, "scripts", q)):
        if f.endswith(".py"): shutil.copy(os.path.join(REPO, "scripts", q, f), os.path.join(d, "scripts", q))
open(os.path.join(d, "scripts/y2/y2_model.py"), "w").write(s)
r = subprocess.run([sys.executable, os.path.join(d, "scripts/y2/y2_model.py"), RAW, os.path.join(d, "data", "rookie-y2.json")], capture_output=True, text=True, timeout=3600, env=dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.join(REPO, "scripts"), os.environ.get("PYTHONPATH", "")])))   # model_facts.py
print(r.returncode, r.stdout[-600:], r.stderr[-1500:]); shutil.rmtree(d, ignore_errors=True)
