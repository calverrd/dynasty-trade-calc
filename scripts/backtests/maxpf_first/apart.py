#!/usr/bin/env python3
"""J162 (PLAN.md): several sets of saved leagues in one file, every league season once and none that was read before. usage: python3 apart.py OUT.json.gz SET.json.gz[,...] READ_BEFORE.json.gz[,...]
Two entries are the same league season if the year, the number of teams and every score of its first three weeks agree (title_mend's mark; no ids are kept)."""
import gzip, importlib.util, json, os, sys
sp = importlib.util.spec_from_file_location("col", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "title_mend", "collect.py")); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
load = lambda a: [L for x in a.split(",") for L in json.load(gzip.open(x, "rt"))]
out, sets, before = sys.argv[1:4]; old = {C.mark(L) for L in load(before)}; seen, keep, n, o = set(), [], 0, 0
for L in load(sets):
    n += 1; m = C.mark(L)
    if m in old: o += 1; continue
    if m in seen: continue
    seen.add(m); keep.append(L)
fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "wb") as f: f.write(gzip.compress(json.dumps(keep).encode()))
assert keep and len(keep) + o <= n; print(f"{n} league seasons: {len(keep)} kept, {o} read before, {n - o - len(keep)} in there twice")
