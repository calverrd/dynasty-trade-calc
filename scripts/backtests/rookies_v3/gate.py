#!/usr/bin/env python3
"""January, PR #4 (NUMBERS N235, held): can the 2024 class settle late-season weighting at QB and TE? Reads only the classes 2011-2023 odds already on the branch and on main. No 2024+ row is opened.
For each past class every possible set of answers is counted, weighted by the odds on the tab ("no better") or by the new odds ("exactly right", PR #4's best case).
The margin is the easiest one a no-better form clears at most LUCK of the time. Rewritten Dec 28 after Fable's check: the first version dealt 4,000 answers and left out ties at the margin, so its "1 in 10" was really 3% and 6%.
usage, from the repo: python3 scripts/backtests/rookies_v3/gate.py"""
import io, os, subprocess, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); L = []; say = lambda s: (print(s), L.append(s)); NEW, OLD = "641b2b5", "be259bd"
LUCK = .10      # how often a no-better form may pass; rookies_v2/v21_check's advice, a convention, not tuned (NUMBERS N242)
DEALS, SETS = 10000, 150   # several classes together, where counting every answer is too much: deals of the answers, and draws of which past classes the coming ones look like; for steadiness only (N242)
get = lambda ref, p: pd.read_csv(io.StringIO(subprocess.run(["git", "show", f"{ref}:scripts/backtests/rookies_v2/{p}_odds.csv"], capture_output=True, text=True, check=True, cwd=HERE).stdout)); ll = lambda y, p: -(y * np.log(p) + (1 - y) * np.log(1 - p))


def margin(d, w):
    """the easiest margin cleared at most LUCK of the time, ties counted, and how often it is cleared"""
    v, i = np.unique(np.round(d, 10), return_inverse=True); c = np.cumsum(np.bincount(i, w)); k = np.searchsorted(c, LUCK + 1e-12, side="right") - 1; return (v[k], c[k]) if k >= 0 else (-np.inf, 0.0)


def one(n, t):
    """every set of answers for one class: (margin, luck, chance if the new odds are right)"""
    Y = (np.arange(2 ** len(n))[:, None] >> np.arange(len(n))) & 1; d = (ll(Y, n) - ll(Y, t)).mean(1); w = lambda q: np.prod(np.where(Y, q, 1 - q), 1); m, a = margin(d, w(t)); return m, a, w(n)[np.round(d, 10) <= m].sum()


m, a, _ = one(np.array([.5, .5]), np.array([.5, .5])); assert a == 0    # two forms that agree: nothing to clear
m, a, b = one(np.array([.99] * 4), np.array([.5] * 4)); assert abs(a - .0625) < 1e-9 and abs(b - .99 ** 4) < 1e-9      # four sure hits against coin flips: only 4 of 4 clears it
r = np.random.default_rng(5); K = {}
for p, mark, rival, what in (("qb", 20, "live", "the tab"), ("te", 12, "new", "the tab"), ("te", 12, "live", "the live model (the rival PR #4 filed)")):
    a, b = get(NEW, p), get(OLD, p); assert a.yr.between(2011, 2023).all() and b.yr.between(2011, 2023).all(); d = a.merge(b[["yr", "pick", f"{rival}{mark}"]].rename(columns={f"{rival}{mark}": "tab"}), on=["yr", "pick"], validate="1:1"); d["n"] = d[f"new{mark}"]; s = 100 if d[["n", "tab"]].max().max() > 1.5 else 1
    d = d[(d.games >= 2) & d.tab.notna() & d.n.notna() & ~((p == "qb") & (d.y1 >= mark - 1e-9))]; n, t = (d[c].values.clip(.005 * s, .995 * s) / s for c in ("n", "tab")); y = (d.hit >= mark - 1e-9).values.astype(int); real = ll(y, n) - ll(y, t); z = np.sort(real); by = pd.Series(real).groupby(d.yr.values)
    say(f"{p.upper()} against {what}: {len(d)} rookies with 2+ games and the answer open, classes 2011-2023, {y.sum()} hits: late-season weighting {real.mean():+.4f}; lower in {(by.mean() < 0).sum()} of {by.ngroups} classes and for {(real < 0).sum()} of {len(d)} rookies; without the three it helps most {z[3:].mean():+.4f}, without those and the three it hurts most {z[3:-3].mean():+.4f}")
    o = np.array([one(n[(d.yr == c).values], t[(d.yr == c).values]) for c in sorted(d.yr.unique())]); say(f"  one class (median {int(np.median(d.groupby('yr').size()))} rookies): a no-better form clears a fair margin {o[:, 1].mean():.0%} of the time; if the new odds are exactly right, {o[:, 2].mean():.0%}")
    if what == "the tab": K[p] = (d.yr.values, n, t)
for ps in (["qb"], ["te"], ["qb", "te"]):
    yr, n, t = (np.concatenate([K[p][i] for p in ps]) for i in range(3)); out = []
    for k in (1, 3, 5, 8):
        lk, pw = [], []
        for _ in range(SETS):
            i = np.concatenate([np.flatnonzero(yr == c) for c in r.choice(np.arange(2011, 2024), k, replace=False)]); g = lambda q: (lambda Y: (ll(Y, n[i]) - ll(Y, t[i])).mean(1))((r.random((DEALS, len(i))) < q[i]).astype(int)); m, c = margin(x := g(t), np.full(DEALS, 1 / DEALS)); lk.append(c); pw.append((np.round(g(n), 10) <= m).mean())
        out.append(f"{k}: {np.mean(pw):.0%}, middle 80% of draws {np.quantile(pw, .1):.0%} to {np.quantile(pw, .9):.0%} (luck {np.mean(lk):.0%})")
    say(f"{' and '.join(ps).upper()} against the tab, if the new odds are exactly right, by classes finished: " + "; ".join(out))
open(os.path.join(HERE, "out", "gate.txt"), "w").write("\n".join(L) + "\n")
