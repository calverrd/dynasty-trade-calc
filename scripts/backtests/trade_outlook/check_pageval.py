"""pageval.edge against the page's own edges in the made-up trades: ~/draft_lab/venv/bin/python check_pageval.py [TRADE_LAB]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, pandas as pd; from pageval import edge
lab = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/trade_lab"); d = pd.read_csv(f"{lab}/prices.csv"); bad = 0
for k in ("1", "2t", "2tx"):
    v = d[f"v{k.replace('x', '')}"].values; p = d[f"p{k.replace('x', '')}"].values; E = json.load(open(f"{lab}/even_{k}.json")); m = []
    for y, tr in E.items():
        h = (d.yr == int(y)).values & (p <= (320 if "x" in k else 260)); top = v[h].max(); m += [abs(-edge([v[i] for i in t[0]], [v[i] for i in t[1]], top) - t[2]) for t in tr[::37]]
    ok = max(m) < .0051; bad += not ok; print(("ok   " if ok else "FAIL ") + f"{k}: {len(m)} trades of all six shapes, largest difference from the page {max(m):.4f} points of a per cent")
one = edge([9999], [5624, 5101], 9999); print(("ok   " if one > 0 else "FAIL ") + f"KeepTradeCut's own reference: 9,999 beats 5,624 + 5,101 ({one:+.1f}%)"); bad += one <= 0; z = edge([5000], [], 9999); bad += z != 100; print(("ok   " if z == 100 else "FAIL ") + "a side left with nothing is 100% behind")
print("all passed" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
