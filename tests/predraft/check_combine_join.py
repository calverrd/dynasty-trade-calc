#!/usr/bin/env python3
"""Regression check for the combine join in scripts/predraft/build.py (the no_forty root cause, Dec 17;
scripts/backtests/p04_years13/PLAN.md "Decisions").

Runs build.py's own pool code (its source up to the pool frame, from a temporary folder, on the real nflverse
draft / combine / players files) twice: as it is, and with the old position filter put back (failure injection).
  1. fixed: the 11 drafted players who worked out at another position (7 RBs as FB, 3 TEs as FB, 1 WR as CB/WR) have
     their combine row: combine = 1 and a weight for all 11, a forty for those who ran (9 per the Dec 17 run);
  2. their drafted position is kept, and no undrafted player outside WR / RB / TE enters the pool;
  3. the pool's other rows are identical between the two runs (only these players gain fields);
  4. failure injection: with the old filter the same players lose their combine row, so the check would catch it.
Writes nothing in the repo. Usage: python3 tests/predraft/check_combine_join.py
"""
import os, sys, tempfile
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = open(os.path.join(ROOT, "scripts/predraft/build.py")).read()
fails = []
def ok(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  [{detail}]" if detail and not cond else "")); cond or fails.append(name)

STOP = 'df["combine"] = df["combine"].fillna(0)\n'
FIXED = "        & (cb.pos.isin(POSS) | cb.pfr_id.astype(str).isin(drafted_pfr))].copy()\n"
OLD = "        & cb.pos.isin(POSS)].copy()\n"
ok("build.py anchor present: pool frame", SRC.count(STOP) == 1)
ok("build.py anchor present: fixed combine filter", SRC.count(FIXED) == 1)
if fails: sys.exit(1)

def pool(src):
    head = src[:src.index(STOP) + len(STOP)]
    d = tempfile.mkdtemp(); cwd = os.getcwd(); os.chdir(d)   # OUT = "data" lands in the temp folder
    try:
        ns = {"__name__": "pool_check", "__file__": os.path.join(ROOT, "scripts/predraft/build.py")}
        exec(compile(head, "build.py (pool)", "exec"), ns)
    finally:
        os.chdir(cwd)
    df = ns["df"].copy(); df["no_forty"] = df.forty.isna().astype(int)
    return df, ns["norm"]

new, norm = pool(SRC)
old, _ = pool(SRC.replace(FIXED, OLD))

NAMES = ["Owen Marecic", "Anthony Sherman", "Shaun Chapas", "Stanley Havili", "Bradie Ewing", "Tommy Bohanon",
         "Nick Bawden", "Charles Clay", "Evan Rodriguez", "Drake Dunsmore", "Travis Hunter"]
POS = {"Charles Clay": "TE", "Evan Rodriguez": "TE", "Drake Dunsmore": "TE", "Travis Hunter": "WR"}
def pick(df, n):
    m = df[(df.name.map(norm) == norm(n)) & df.pick.notna()]
    return m.iloc[0] if len(m) == 1 else None

found = {n: pick(new, n) for n in NAMES}
ok("all 11 players are in the pool as drafted rows", all(v is not None for v in found.values()),
   ", ".join(n for n, v in found.items() if v is None))
if fails: sys.exit(1)
ran = [n for n, r in found.items() if pd.notna(r.forty)]
print(f"     with a forty: {len(ran)} of 11 ({', '.join(n for n in NAMES if n not in ran)} did not run)")
ok("fixed: combine = 1 and a weight for all 11", all(r["combine"] == 1 and pd.notna(r.wt) for r in found.values()),
   "; ".join(f"{n} combine={r["combine"]} wt={r.wt}" for n, r in found.items() if not (r["combine"] == 1 and pd.notna(r.wt))))
ok("fixed: at least 9 of 11 have a forty (the Dec 17 run's count)", len(ran) >= 9, str(len(ran)))
ok("fixed: drafted position kept (RB, or TE / WR as listed)",
   all(r.pos == POS.get(n, "RB") for n, r in found.items()), str({n: r.pos for n, r in found.items()}))
ok("no undrafted player outside WR / RB / TE in the pool", not ((new.pick.isna()) & ~new.pos.isin(["WR", "RB", "TE"])).any())
ok("pool size unchanged (the fix only fills fields)", len(new) == len(old), f"{len(new)} vs {len(old)}")

key = lambda df: df.assign(k=df.name.map(norm) + "|" + df.yr.astype(str)).set_index("k").sort_index()
a, b = key(new), key(old)
cols = ["pos", "yr", "pick", "ht", "wt", "forty", "combine"]
diff = [k for k in a.index if k in b.index and not a.loc[[k], cols].fillna(-1).equals(b.loc[[k], cols].fillna(-1))]
moved = {k.split("|")[0] for k in diff}
ok("only the 11 players' rows changed", moved == {norm(n) for n in NAMES}, f"{len(diff)} rows: {sorted(moved)[:20]}")

lost = [n for n in NAMES if (r := pick(old, n)) is not None and r["combine"] == 1]
ok("failure injection: the old filter drops all 11 combine rows (the check catches it)", not lost, ", ".join(lost))
ok("failure injection: old filter gives no_forty = 1 to all 11", all(pick(old, n).no_forty == 1 for n in NAMES))

print("\n## Combine join check: " + ("all passed" if not fails else f"{len(fails)} FAILED: " + "; ".join(fails)))
sys.exit(1 if fails else 0)
