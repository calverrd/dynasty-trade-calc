#!/usr/bin/env python3
"""January, PR #4 (NUMBERS N235, held): can the 2024 class settle late-season weighting at QB and TE? Reads only the classes 2011-2023 odds already on the branch and on main. No 2024+ row is opened.
For each past class the answers are dealt from the odds on the tab ("no better"): the margin such a form clears 1 time in 10. Then dealt from the new odds ("it's right"): how often it would clear that margin.
usage, from the repo: python3 scripts/backtests/rookies_v3/gate.py"""
import io, os, subprocess, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); L = []; say = lambda s: (print(s), L.append(s)); r = np.random.default_rng(5); N = 4000; NEW, OLD = "641b2b5", "be259bd"
get = lambda ref, p: pd.read_csv(io.StringIO(subprocess.run(["git", "show", f"{ref}:scripts/backtests/rookies_v2/{p}_odds.csv"], capture_output=True, text=True, check=True, cwd=HERE).stdout)); ll = lambda y, p: -(y * np.log(p) + (1 - y) * np.log(1 - p))
for p, mark, rival in (("qb", 20, "live"), ("te", 12, "new")):
    a, b = get(NEW, p), get(OLD, p); assert a.yr.between(2011, 2023).all() and b.yr.between(2011, 2023).all(); d = a.merge(b[["yr", "pick", f"{rival}{mark}"]].rename(columns={f"{rival}{mark}": "tab"}), on=["yr", "pick"], validate="1:1"); d["n"] = d[f"new{mark}"]; s = 100 if d[["n", "tab"]].max().max() > 1.5 else 1
    d = d[(d.games >= 2) & d.tab.notna() & d.n.notna() & ~((p == "qb") & (d.y1 >= mark - 1e-9))]; n, t = (d[c].values.clip(.005 * s, .995 * s) / s for c in ("n", "tab")); y = (d.hit >= mark - 1e-9).values.astype(int); real = ll(y, n) - ll(y, t)
    by = pd.Series(real).groupby(d.yr.values); say(f"{p.upper()}, {len(d)} rookies with 2+ games and the answer open, classes 2011-2023, {y.sum()} hits: late-season weighting against the tab {real.mean():+.4f}; lower in {(by.mean() < 0).sum()} of {by.ngroups} classes; without the three rookies it helps most {np.sort(real)[3:].mean():+.4f}")
    mar, pw = [], []
    for c in sorted(d.yr.unique()):
        i = (d.yr == c).values; g = lambda q: (lambda Y: (ll(Y, n[i]) - ll(Y, t[i])).mean(1))((r.random((N, i.sum())) < q[i]).astype(int)); z = np.quantile(g(t), .1); mar.append(z); pw.append((g(n) < z).mean())
    say(f"  one class (median {int(np.median(d.groupby('yr').size()))} rookies): a no-better form clears a margin of {np.median(mar):+.3f} 1 time in 10; if the new odds are exactly right they clear it {np.mean(pw):.0%} of the time")
open(os.path.join(HERE, "out", "gate.txt"), "w").write("\n".join(L) + "\n")
