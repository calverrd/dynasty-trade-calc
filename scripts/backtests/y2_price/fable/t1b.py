"""Stress tests of Main B. Classes 2018-2023 only."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import t as T_
d = pd.read_pickle(sys.argv[1]); assert d.yr.max() <= 2023; C = sorted(d.yr.unique()); POS = ["QB", "RB", "WR", "TE"]
def tr(v, k=1): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5; return f"{v.mean():+.{k}f} [{v.mean()-h:+.{k}f}, {v.mean()+h:+.{k}f}] {int((v>0).sum())}/{len(v)}"
z, e, gap, yr = d.z.values, d.e.values, d.gapm.values, d.yr.values
M, Lq = gap >= 10, gap <= -10; R = ~M & ~Lq
def Bstat(g, z=z, e=e, cut=10, how="sum"):
    out = []
    for c in C:
        a, b = (yr == c) & (g >= cut), (yr == c) & (g <= -cut)
        if not (a.any() and b.any()): continue
        if how == "sum": out.append(100 * (z[a].sum() / e[a].sum() - z[b].sum() / e[b].sum()))
        elif how == "mean": out.append(100 * ((z[a] / e[a]).mean() - (z[b] / e[b]).mean()))
        elif how == "median": out.append(100 * (np.median(z[a] / e[a]) - np.median(z[b] / e[b])))
        elif how == "beat": out.append(100 * ((z[a] > e[a]).mean() - (z[b] > e[b]).mean()))
    return np.array(out)
print("0. main:", tr(Bstat(gap)))
print("\n1. How the three groups did against expected (all classes pooled)")
for n, m in (("MORE", M), ("LESS", Lq), ("rest", R)):
    r = z[m] / e[m]; print(f"   {n:5s} n={m.sum():3d} price mean {d.value_feb[m].mean():6.0f} median {d.value_feb[m].median():6.0f} | sum-ratio {100*(z[m].sum()/e[m].sum()-1):+5.0f}% | mean of ratios {100*(r.mean()-1):+5.0f}% | median ratio {100*(np.median(r)-1):+5.0f}% | beat expected {100*(r>1).mean():3.0f}% | off list a year on {int(d.value_1yr[m].isna().sum())}")
print("   by price third (all men): " + "; ".join(f"T{k+1} n={m.sum()} sum-ratio {100*(z[m].sum()/e[m].sum()-1):+.0f}% beat {100*(z[m]>e[m]).mean():.0f}%" for k, m in enumerate([(d.value_feb.rank(pct=True) <= 1/3).values, ((d.value_feb.rank(pct=True) > 1/3) & (d.value_feb.rank(pct=True) <= 2/3)).values, (d.value_feb.rank(pct=True) > 2/3).values])))
print("   rest, price over 2000 (n=%d): sum-ratio %+.0f%%, beat %.0f%%; MORE over 2000 (n=%d): %+.0f%%, beat %.0f%%; LESS over 2000 (n=%d): %+.0f%%, beat %.0f%%" % tuple(x for m in (R, M, Lq) for mm in [m & (d.value_feb.values > 2000)] for x in (mm.sum(), 100*(z[mm].sum()/e[mm].sum()-1), 100*(z[mm]>e[mm]).mean())))
print("\n2. Same test, other ways to add it up (per class, then t range over classes)")
for h in ("sum", "mean", "median", "beat"): print(f"   {h:6s}: {tr(Bstat(gap, how=h))}")
lr = np.log((z + 50) / (e + 50)); print("   mean log ratio (+50 to both):", tr([100 * (lr[(yr == c) & M].mean() - lr[(yr == c) & Lq].mean()) for c in C]))
# on ranks: DP value = 10500*exp(-.0235*rank)
rk = lambda v: -np.log(np.maximum(v, 1e-9) / 10500) / .0235
r0, r1 = rk(d.value_feb.values), np.where(d.value_1yr.isna(), np.nan, rk(d.value_1yr.fillna(1).values)); dr = r0 - r1   # + = moved up the list
print("   places moved up the superflex list in a year (men still listed): MORE median %+.0f (n=%d), LESS %+.0f (n=%d), rest %+.0f (n=%d)" % (np.nanmedian(dr[M]), np.isfinite(dr[M]).sum(), np.nanmedian(dr[Lq]), np.isfinite(dr[Lq]).sum(), np.nanmedian(dr[R]), np.isfinite(dr[R]).sum()))
print("\n3. Leave one man out of B (biggest moves of the six-class mean, main = %.1f)" % Bstat(gap).mean())
inf = []
for i in np.flatnonzero(M | Lq):
    k = np.ones(len(d), bool); k[i] = False; g2 = gap.copy(); g2[i] = 0; inf.append((Bstat(g2).mean() - Bstat(gap).mean(), d.name[i], d.yr[i], "MORE" if M[i] else "LESS", round(d.value_feb[i]), round(z[i])))
inf.sort(); print("   drops most without: " + "; ".join(f"{n} {y} {s} ({a} to {b}) {v:+.1f}" for v, n, y, s, a, b in inf[:6])); print("   rises most without: " + "; ".join(f"{n} {y} {s} ({a} to {b}) {v:+.1f}" for v, n, y, s, a, b in inf[-4:]))
print("   share of each group's starting value in its 3 dearest men: MORE %.0f%%, LESS %.0f%%" % (100 * np.sort(d.value_feb[M])[-3:].sum() / d.value_feb[M].sum(), 100 * np.sort(d.value_feb[Lq])[-3:].sum() / d.value_feb[Lq].sum()))
print("\n4. Chance: our gaps dealt again among like men (5000 deals each), main statistic and main yardstick")
rng = np.random.default_rng(7); real = Bstat(gap).mean()
def deal(strata, n=5000, how="sum"):
    real_ = Bstat(gap, how=how).mean(); hits = 0; vals = []
    for _ in range(n):
        s = gap.copy()
        for k in np.unique(strata): i = np.flatnonzero(strata == k); s[i] = s[rng.permutation(i)]
        b = Bstat(s, how=how)
        if len(b): vals.append(b.mean())
    vals = np.array(vals); return (vals >= real_).mean(), vals.std(), vals.mean(), len(vals)
t3 = d.groupby("yr").value_feb.rank(pct=True).mul(3).clip(upper=2.999).astype(int).values; t5 = d.groupby("yr").value_feb.rank(pct=True).mul(5).clip(upper=4.999).astype(int).values
posn = d.pos.map({p: i for i, p in enumerate(POS)}).values
for n, s in (("class", yr * 10), ("class and price third", yr * 10 + t3), ("class and price fifth", yr * 10 + t5), ("class, position", yr * 10 + posn), ("class, position, price half", yr * 100 + posn * 10 + (t3 >= 1.5))):
    p, sd, mu, k = deal(s); print(f"   within {n:28s}: as big {100*p:.1f} times in 100; a dealt gap averages {mu:+.0f}, sd {sd:.0f} (six-class mean)")
p, sd, mu, k = deal(yr * 10 + t3, how="beat"); print(f"   share-beating version, class and price third: {100*p:.1f} in 100 (sd {sd:.0f})")
p, sd, mu, k = deal(yr * 10 + t3, how="mean"); print(f"   mean-of-ratios version, class and price third: {100*p:.1f} in 100 (sd {sd:.0f})")
# single-class null spread (what one new class can show)
one = []
for _ in range(3000):
    s = gap.copy()
    for k in np.unique(yr * 10 + t3): i = np.flatnonzero(yr * 10 + t3 == k); s[i] = s[rng.permutation(i)]
    for c in C:
        a, b = (yr == c) & (s >= 10), (yr == c) & (s <= -10)
        if a.any() and b.any(): one.append((c, 100 * (z[a].sum() / e[a].sum() - z[b].sum() / e[b].sum())))
one = pd.DataFrame(one, columns=["c", "v"]); print("   ONE class by chance: sd %.0f points; 90th pct %.0f, 95th %.0f; by class sd %s" % (one.v.std(), one.v.quantile(.9), one.v.quantile(.95), one.groupby("c").v.std().round(0).to_dict()))
print("   the six real class gaps:", Bstat(gap).round(0), " sd", Bstat(gap).std(ddof=1).round(1))
print("\n5. Other choices")
for cut in (5, 10, 15, 20): b = Bstat(gap, cut=cut); print(f"   cut {cut}: {tr(b)}  (MORE {int((gap>=cut).sum())}, LESS {int((gap<=-cut).sum())})")
k = d.value_1yr.notna().values; print("   men off the later list dropped instead of counted 0:", tr([100 * (z[(yr == c) & M & k].sum() / e[(yr == c) & M & k].sum() - z[(yr == c) & Lq & k].sum() / e[(yr == c) & Lq & k].sum()) for c in C]))
print("   without 2018 (April list, 178 names):", tr(Bstat(gap)[1:]))
for p in POS:
    v = [100 * (z[(yr == c) & M & (d.pos == p).values].sum() / e[(yr == c) & M & (d.pos == p).values].sum() - z[(yr == c) & Lq & (d.pos == p).values].sum() / e[(yr == c) & Lq & (d.pos == p).values].sum()) for c in C if ((yr == c) & M & (d.pos == p).values).any() and ((yr == c) & Lq & (d.pos == p).values).any()]
    print(f"   {p} only: classes with both groups {len(v)}" + (f": {tr(v)}" if len(v) > 1 else f": {np.round(v,0)}"))
nw = (d.pos != "WR").values; g2 = np.where(nw, gap, 0); print("   without receivers:", tr(Bstat(g2)), f"(MORE {int((g2>=10).sum())}, LESS {int((g2<=-10).sum())})")
g2 = np.where(~nw, gap, 0); b = Bstat(g2); print("   receivers only:", tr(b), f"(MORE {int((g2>=10).sum())}, LESS {int((g2<=-10).sum())})")
# two years
z2 = d.value_2yr.fillna(0).values
X = np.column_stack([np.ones(len(d)), np.log(d.value_feb) - 7] + [(d.pos == p) * 1.0 for p in POS[1:]]); e2 = np.zeros(len(d))
for c in C: m = yr == c; e2[m] = np.exp(X[m] @ sm.GLM(z2[~m] / 1000, X[~m], family=sm.families.Poisson()).fit().params) * 1000
print("   at two years:", tr(Bstat(gap, z2, e2)))
# expected line with a bend (log price squared) and position slopes
X2 = np.column_stack([X, (np.log(d.value_feb) - 7) ** 2]); e3 = np.zeros(len(d))
for c in C: m = yr == c; e3[m] = np.exp(X2[m] @ sm.GLM(z[~m] / 1000, X2[~m], family=sm.families.Poisson()).fit().params) * 1000
print("   expected line allowed to bend (log price squared):", tr(Bstat(gap, z, e3)))
X3 = np.column_stack([X] + [(d.pos == p) * (np.log(d.value_feb) - 7) for p in POS[1:]]); e4 = np.zeros(len(d))
for c in C: m = yr == c; e4[m] = np.exp(X3[m] @ sm.GLM(z[~m] / 1000, X3[~m], family=sm.families.Poisson()).fit().params) * 1000
print("   expected line with its own slope by position:", tr(Bstat(gap, z, e4)))
print("   'expected' = his price unchanged (no line at all):", tr(Bstat(gap, z, d.value_feb.values)))
