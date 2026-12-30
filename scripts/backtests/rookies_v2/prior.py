"""Amendment 10 (PLAN.md): the odds over Years 2-4 on draft-day odds at all six marks against the same on one mark. Filed with the plan before either was compared.

    python3 ahead.py --mark DIR; python3 ahead.py; python3 prior.py DIR      # prior.txt
"""
import json, os, sys; DIR = sys.argv[1]
import numpy as np, pandas as pd
import forms as F, grade as G
from nextup import LEARN, against, future, pairs
L = []; ALL = []; E = {}; HERE = G.HERE; SPAN = {"draft day": [0], "games 1-3": [1, 2, 3], "games 4-15": list(range(4, 16)), "season end": ["e"]}
def say(s=""): print(s); L.append(s)
def load(where, pos, S, start): C = pd.read_csv(os.path.join(where, f"{pos.lower()}_ahead.csv")); g = lambda k: C[[f"{'d' if k == 0 or start == 17 or (k != 'e' and k < start) else k}_{r}" for r in S["rungs"]]].values / 100; return C, {k: g(k) for K in SPAN.values() for k in K}
new, old = (json.load(open(os.path.join(w, "ahead.json"))) for w in (HERE, DIR)); assert new["start"].keys() == old["start"].keys(); bad = []; O = {s: ([], []) for s in SPAN}
say(f"Draft-day odds at six marks (new) against one mark (old), the odds as the page shows them. Classes 2011-{LEARN}, each by fits that never saw it. Error: log loss over the six marks, 90% ranges; order: pairs right by six-mark points, 95%. First game that counts, new {new['start']}, old {old['start']}")
for pos, S in F.SPEC.items():
    (C, a), (C0, b) = load(HERE, pos, S, new["start"][pos]), load(DIR, pos, S, old["start"][pos]); assert (C[["yr", "pick"]].values == C0[["yr", "pick"]].values).all(); v = future(pos, C.merge(pd.read_csv(os.path.join(HERE, f"{pos.lower()}_rookies.csv"))[["yr", "pick", "y2", "y3"]], on=["yr", "pick"], how="left", validate="1:1"))[1]; ok = ~np.isnan(v); yr = C.yr.values[ok]; Y = (v[ok][:, None] >= np.array(S["rungs"]) - 1e-9) * 1; o = np.r_[S["rungs"][0], np.diff(S["rungs"])]; moved = np.mean(np.abs(a["e"] - b["e"]).max(1) > .01); assert np.abs(a[0] - b[0]).max() > 1e-4, pos
    say(f"\n{pos} ({ok.sum()} rookies; {moved:.0%} of them a point or more apart at the season's end)")
    for s, K in SPAN.items():
        d = np.mean([F.ll(Y, a[k][ok]).mean(1) - F.ll(Y, b[k][ok]).mean(1) for k in K], 0); lo, hi = F.boot(d, yr); ALL.append((s, d, yr)); q = [[pairs(x[k][ok] @ o, v[ok], yr, np.ones(ok.sum(), bool)) for k in K] for x in (a, b)]; O[s][0].extend(q[0]); O[s][1].extend(q[1]); x = against(*q, .025); E[pos, s] = (d.mean(), lo, hi, x["now"] - x["was"])
        say(f"  {s:10s} error {np.mean([F.ll(Y, b[k][ok]).mean() for k in K]):.4f}, change {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]; order {x['was']:.1%} to {x['now']:.1%} ({100 * (x['now'] - x['was']):+.2f} [{100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}])")
        if lo > 0: bad.append(f"{pos}, {s}: shown worse")
say("\nAll four together"); tot = 0
for s in SPAN: d, y = (np.concatenate([z[j] for z in ALL if z[0] == s]) for j in (1, 2)); lo, hi = F.boot(d, y); x = against(*O[s], .025); tot += d.mean() * len(SPAN[s]) / 17; say(f"  {s:10s} error {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]; order {100 * (x['now'] - x['was']):+.2f} [{100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}]")
R = {f"1 all four together, from the draft to the season's end, error no higher ({tot:+.5f})": tot <= 0, f"2 no position shown worse in any span ({', '.join(bad) or 'none is'})": not bad, f"3 the receivers' draft-day order is better ({100 * E['WR', 'draft day'][3]:+.2f})": E["WR", "draft day"][3] > 0, "4 rules 1 to 3 of Amendment 6 hold on the new run": all(x for n, x in new["rule"].items() if n[0] in "123"), "5 Amendment 9's rule still opens the tab on the projection": new["opens"] == "p"}
say("\nTHE RULE"); [say(f"  {n}: {'holds' if x else 'FAILS'}") for n, x in R.items()]; say("  " + ("the six marks take over" if all(R.values()) else "the one mark stays")); open(os.path.join(HERE, "prior.txt"), "w").write("\n".join(L) + "\n")
