#!/usr/bin/env python3
"""Leads lab, lead 3 step 1: the Year 2-3 model's own frame (scripts/y2/y2_model.py), from a temporary copy that also
keeps each checkpoint's last team week (wlast) and stops before it writes anything. Anchors must exist, or this stops.
usage: python3 -I dump_y2.py REPO RAW_DIR OUT_PKL
"""
import os, subprocess, sys, tempfile, shutil
REPO, RAW, OUT = map(os.path.abspath, sys.argv[1:4])
s = open(os.path.join(REPO, "scripts/y2/y2_model.py")).read()
A1 = "        rows.append(dict(base, k=k, gp=gp,"; A2 = '\nout = {"built"'
assert s.count(A1) == 1 and s.count(A2) == 1, "anchors"
s = s.replace(A1, "        rows.append(dict(base, k=k, wlast=ws[-1], gp=gp,").replace(A2, f'\nF.to_pickle({OUT!r}); raise SystemExit(0)   # lab hook' + A2)
d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "scripts/y2")); shutil.copytree(os.path.join(REPO, "data"), os.path.join(d, "data"))
for f in os.listdir(os.path.join(REPO, "scripts/y2")):
    if f.endswith(".py"): shutil.copy(os.path.join(REPO, "scripts/y2", f), os.path.join(d, "scripts/y2"))
open(os.path.join(d, "scripts/y2/y2_model.py"), "w").write(s)
r = subprocess.run([sys.executable, os.path.join(d, "scripts/y2/y2_model.py"), RAW, os.path.join(d, "data", "rookie-y2.json")], capture_output=True, text=True, timeout=3600, env=dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.join(REPO, "scripts"), os.environ.get("PYTHONPATH", "")])))   # model_facts.py
print(r.returncode, r.stdout[-600:], r.stderr[-1500:]); shutil.rmtree(d, ignore_errors=True)
