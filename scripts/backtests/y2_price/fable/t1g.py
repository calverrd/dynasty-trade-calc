"""What a rule on B alone can decide with one, two or three new classes. Uses 2018-2023 only, as stand-ins for classes not yet read."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, itertools, numpy as np, pandas as pd
d = pd.read_pickle(sys.argv[1]); assert d.yr.max() <= 2023; C = sorted(d.yr.unique())
z, e, yr, gap = d.z.values, d.e.values, d.yr.values, d.gapm.values; band = (d.value_feb.values >= 3000).astype(int) + (d.value_feb.values >= 1000).astype(int); rng = np.random.default_rng(21); N = 4000
def B1(c, g):
    a, b = (yr == c) & (g >= 10), (yr == c) & (g <= -10); return 100 * (z[a].sum() / e[a].sum() - z[b].sum() / e[b].sum()) if a.any() and b.any() else np.nan
real = {c: B1(c, gap) for c in C}; null = {}
for c in C:
    v = []
    for _ in range(N):
        s = gap.copy()
        for h in (0, 1, 2): i = np.flatnonzero((yr == c) & (band == h)); s[i] = s[rng.permutation(i)]
        v.append(B1(c, s))
    null[c] = np.array(v)
print("one class, gaps dealt again among like-priced men: " + "; ".join(f"{c} real {real[c]:+.0f}, by chance mean {np.nanmean(null[c]):+.0f} sd {np.nanstd(null[c]):.0f}, both groups filled {100*np.mean(~np.isnan(null[c])):.0f}%" for c in C))
for k in (1, 2, 3):
    res = []
    for combo in itertools.combinations_with_replacement(C, k):
        r = np.mean([real[c] for c in combo]); draws = np.mean([rng.choice(null[c][~np.isnan(null[c])], 20000) for c in combo], axis=0); p = (draws >= r).mean(); res.append((r, p, r > 0))
    res = np.array(res); print(f"{k} new class(es) that behave like one of the six (every combination, {len(res)}): above 0 in {100*res[:,2].mean():.0f}%; chance under 10 in 100 in {100*(res[:,1] <= .10).mean():.0f}%; under 5 in 100 in {100*(res[:,1] <= .05).mean():.0f}%; median chance {100*np.median(res[:,1]):.0f} in 100")
    # same if the true effect is half of what the six show: shift real toward the chance mean
    res2 = []
    for combo in itertools.combinations_with_replacement(C, k):
        r = np.mean([.5 * real[c] + .5 * np.nanmean(null[c]) for c in combo]); draws = np.mean([rng.choice(null[c][~np.isnan(null[c])], 20000) for c in combo], axis=0); res2.append(((draws >= r).mean()))
    res2 = np.array(res2); print(f"      if the true gap is half as big: chance under 10 in 100 in {100*(res2 <= .10).mean():.0f}%, under 5 in {100*(res2 <= .05).mean():.0f}%")
allnull = np.concatenate([null[c][~np.isnan(null[c])] for c in C]); print(f"with nothing there, one class lands above 0 {100*(allnull>0).mean():.0f}% of the time, above +20 {100*(allnull>20).mean():.0f}%, above +40 {100*(allnull>40).mean():.0f}%, below -20 {100*(allnull<-20).mean():.0f}%")
