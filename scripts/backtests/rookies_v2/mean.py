"""Amendment 11 (PLAN.md): averaging the forms instead of picking one, against the odds the page shows now. Filed with the plan before either was compared.

    python3 ahead.py --form mean DIR1; python3 ahead.py --form shared DIR2; python3 mean.py DIR1 DIR2      # mean.txt
"""
import json, os, sys
import numpy as np, pandas as pd
DIRS = dict(zip(("mean", "shared"), sys.argv[1:3]))
import forms as F, grade as G
from nextup import LEARN, against, future, pairs
L = []; HERE = G.HERE; SPAN = {"draft day": [0], "games 1-3": [1, 2, 3], "games 4-15": list(range(4, 16)), "season end": ["e"]}; LIVE = list(range(1, 16)) + ["e"]; A2 = .0125      # NUMBERS.md N256: two looks, so 97.5% ranges
def say(s=""): print(s); L.append(s)
def load(where, pos, S, start): C = pd.read_csv(os.path.join(where, f"{pos.lower()}_ahead.csv")); g = lambda k: C[[f"{'d' if k == 0 or (k != 'e' and k < start) else k}_{r}" for r in S["rungs"]]].values / 100; return C, {k: g(k) for K in SPAN.values() for k in K}
J = {n: json.load(open(os.path.join(w, "ahead.json"))) for n, w in {"now": HERE, **DIRS}.items()}; POOL = {}; OK = {}
say(f"Averaged odds against the picked form. Classes 2011-{LEARN}, every drafted rookie, each class by fits that never saw it. Error: log loss over the six marks, 90% ranges; order: pairs right by six-mark points, 95%\nStarts moving after game: " + "; ".join(f"{n} {j['start']}" for n, j in J.items()))
for n, w in DIRS.items():
    say(f"\n######## {n}"); bad = []; O = {s: ([], []) for s in SPAN}; ALL = {s: [] for s in SPAN}; T = []
    for pos, S in F.SPEC.items():
        (C, a), (C0, b), (_, a0), (_, b0) = load(w, pos, S, J[n]["start"][pos]), load(HERE, pos, S, J["now"]["start"][pos]), load(w, pos, S, 1), load(HERE, pos, S, 1); assert (C[["yr", "pick"]].values == C0[["yr", "pick"]].values).all() and np.abs(a0["e"] - b0["e"]).max() > .01, pos
        v = future(pos, C.merge(pd.read_csv(os.path.join(HERE, f"{pos.lower()}_rookies.csv"))[["yr", "pick", "y2", "y3"]], on=["yr", "pick"], how="left", validate="1:1"))[1]; ok = ~np.isnan(v); yr = C.yr.values[ok]; Y = (v[ok][:, None] >= np.array(S["rungs"]) - 1e-9) * 1; o = np.r_[S["rungs"][0], np.diff(S["rungs"])]; e = lambda x, K: np.mean([F.ll(Y, x[k][ok]).mean(1) for k in K], 0); say(f"\n{pos} ({ok.sum()} rookies)")
        for s, K in SPAN.items():
            d = e(a, K) - e(b, K); lo, hi = F.boot(d, yr); ALL[s].append((d, yr)); q = [[pairs(x[k][ok] @ o, v[ok], yr, np.ones(ok.sum(), bool)) for k in K] for x in (a, b)]; O[s][0].extend(q[0]); O[s][1].extend(q[1]); x = against(*q, .025); u = (e(a0, K) - e(b0, K)).mean(); f = e(a0, K) - e(b, [0]); fl, fh = F.boot(f, yr)
            say(f"  {s:10s} error {e(b, K).mean():.4f} to {e(a, K).mean():.4f}, {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]; order {x['was']:.1%} to {x['now']:.1%} ({100 * (x['now'] - x['was']):+.2f} [{100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}]); both moving from Game 1 {u:+.4f}; moving, against draft-day odds {f.mean():+.4f} [{fl:+.4f}, {fh:+.4f}]")
            if s != "draft day" and lo > 0: bad.append(f"{pos}, {s}")
        T.append((e(a, LIVE) - e(b, LIVE), yr))
    d, y = (np.concatenate([t[j] for t in T]) for j in (0, 1)); lo, hi = F.boot(d, y, A2); c = np.array([d[y == k].mean() for k in np.unique(y)]); POOL[n] = (np.concatenate([t[0] for t in T]), y); say("\nAll four together"); order = {}
    for s in SPAN: g, h = (np.concatenate([z[j] for z in ALL[s]]) for j in (0, 1)); l_, h_ = F.boot(g, h); x = against(*O[s], .025); order[s] = x["now"] - x["was"]; say(f"  {s:10s} error {g.mean():+.4f} [{l_:+.4f}, {h_:+.4f}]; order {100 * order[s]:+.2f} [{100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}]")
    R = {f"1 all four together, Game 1 to the season's end: error lower ({d.mean():+.4f} [97.5% {lo:+.4f}, {hi:+.4f}])": hi < 0, f"2 no position shown worse in any span ({', '.join(bad) or 'none is'})": not bad, "3 rules 1 to 3 of Amendment 6 hold on its run": all(x for m, x in J[n]["rule"].items() if m[0] in "123"), f"4 the order no worse, games 4-15 ({100 * order['games 4-15']:+.2f}) and at the end ({100 * order['season end']:+.2f})": order["games 4-15"] >= 0 and order["season end"] >= 0, "5 Amendment 9's rule still opens the tab on the projection": J[n]["opens"] == "p", f"6 better in 8 or more of {len(c)} classes ({(c < 0).sum()})": (c < 0).sum() >= 8}      # NUMBERS.md N256
    say("\nTHE RULE"); [say(f"  {m}: {'holds' if x else 'FAILS'}") for m, x in R.items()]; OK[n] = all(R.values())
d = POOL["shared"][0] - POOL["mean"][0]; lo, hi = F.boot(d, POOL["mean"][1]); win = [n for n in OK if OK[n]]; pick = "neither: the picked form stays" if not win else win[0] if len(win) == 1 else "shared" if hi < 0 else "mean"; say(f"\nshared against mean: {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]\nVERDICT (Amendment 11): {pick}"); open(os.path.join(HERE, "mean.txt"), "w").write("\n".join(L) + "\n")
