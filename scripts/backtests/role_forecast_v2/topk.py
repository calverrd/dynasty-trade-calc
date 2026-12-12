"""Top-end fix for the finish ranges: k = 60 everywhere vs wider comps (k = 100) vs k = 60 with the window widened to 120
when it is pinned at the top of the band (the forecast is above the band's 60th-highest). Fit on earlier seasons only
(the harder case); calibration of P(top 12) and P(top 24) in the 60%+ bins, and Brier skill."""
import numpy as np, pandas as pd
D = pd.read_pickle('/home/claude/v2/ranges_rows.pkl'); TIERS = ['1-6', '7-12', '13-24', '25-36', '37+', 'missed']
Y = np.stack([(D.tier == t).values.astype(float) for t in TIERS], 1)
def comps(mode, k, ktop):
    Pr = np.full((len(D), 6), np.nan); yrs = D.yr.values
    for s in sorted(D.yr.unique()):
        tr = (yrs < s) if mode == 'fwd' else (yrs != s); te = yrs == s
        if tr.sum() < 3000: continue
        for (pos, band), idx in D[te].groupby(['pos', 'band']).groups.items():
            T = D[tr & (D.pos == pos).values & (D.band == band).values]; tv = T.f2.values; o = np.argsort(tv); tv = tv[o]; TY = Y[T.index.values][o]
            for i in idx:
                j = np.searchsorted(tv, D.at[i, 'f2']); kk = ktop if j + k // 2 > len(tv) else k
                lo = max(0, min(j - kk // 2, len(tv) - kk)); Pr[i] = TY[lo:lo + kk].mean(0)
    return Pr
base = None
for k, kt in ((60, 60), (100, 100), (60, 120), (60, 160)):
    for mode in ('fwd', 'loso'):
        P = comps(mode, k, kt); ok = ~np.isnan(P[:, 0]); yrs = D.yr.values
        bb = []
        for s in sorted(D.yr[ok].unique()):
            m = ok & (yrs == s)
            tr = (yrs < s) if mode == 'fwd' else (yrs != s)
        # base rates per pos-band from training
        Pb = np.full_like(P, np.nan)
        for s in sorted(D.yr.unique()):
            tr = (yrs < s) if mode == 'fwd' else (yrs != s); te = yrs == s
            if tr.sum() < 3000: continue
            for (pos, band), idx in D[te].groupby(['pos', 'band']).groups.items(): Pb[idx] = Y[tr & (D.pos == pos).values & (D.band == band).values].mean(0)
        sk = 1 - np.mean(((P[ok] - Y[ok]) ** 2).sum(1)) / np.mean(((Pb[ok] - Y[ok]) ** 2).sum(1))
        out = f"k {k:3} top {kt:3} {mode:4} skill {100 * sk:.2f}% |"
        for name, cols in (('top12', [0, 1]), ('top24', [0, 1, 2])):
            p = P[ok][:, cols].sum(1); o = Y[ok][:, cols].sum(1)
            for lo in (0.6, 0.7, 0.8, 0.9):
                m = (p >= lo) & (p < lo + 0.1)
                if m.sum() >= 30: out += f" {name} {int(lo * 100)}s said {100 * p[m].mean():.0f} got {100 * o[m].mean():.0f} (n {m.sum()});"
        print(out)
