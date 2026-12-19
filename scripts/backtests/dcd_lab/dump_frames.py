#!/usr/bin/env python3
"""Draft-capital delta lab, step 1 (PLAN.md): each prospect builder's own frame, taken right before it writes its file.
Runs a temporary copy of the repo (scripts/predraft and data only) with one hook per builder, so nothing in the repo
is written. The hook's anchor must exist in each builder, or this stops.
usage: python3 -I dump_frames.py REPO OUT_DIR [CACHE_DIR]
"""
import os, shutil, subprocess, sys, tempfile
REPO, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); CACHE = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(OUT, exist_ok=True)
ANCHOR = "    new = json.dumps(out, separators=(\",\", \":\"), allow_nan=False)"
JOBS = [("wr_model.py", [], '"WR"'), ("rbte_model.py", ["RB", "TE"], "pos"), ("qb_model.py", [], '"QB"')]
tmp = tempfile.mkdtemp()
for d in ("scripts/predraft", "data"): shutil.copytree(os.path.join(REPO, d), os.path.join(tmp, d))
for f in ("draft_latest.json",):
    if os.path.exists(os.path.join(REPO, f)): shutil.copy(os.path.join(REPO, f), tmp)
for script, args, name in JOBS:
    p = os.path.join(tmp, "scripts/predraft", script); s = open(p).read()
    assert s.count(ANCHOR) == 1, f"{script}: hook anchor not found"
    hook = (f"    import pickle as _pk; _pk.dump(w, open(os.path.join(os.environ['DCD_OUT'], 'frame_' + {name} + '.pkl'), 'wb')); return   # lab hook\n")
    open(p, "w").write(s.replace(ANCHOR, hook + ANCHOR))
env = dict(os.environ, DCD_OUT=OUT, **({"WRM_CACHE": CACHE} if CACHE else {}))
for script, args, _ in JOBS:
    r = subprocess.run([sys.executable, os.path.join(tmp, "scripts/predraft", script)] + args, env=env, capture_output=True, text=True, timeout=3600)
    print(f"{script} {' '.join(args)}: exit {r.returncode}", r.stdout[-400:].strip().replace("\n", " | "), r.stderr[-800:].strip())
shutil.rmtree(tmp, ignore_errors=True)
print("frames:", sorted(f for f in os.listdir(OUT) if f.startswith("frame_")))
