"""Receivers on their own; what one class can show. Classes 2018-2023 only."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, numpy as np, pandas as pd
from scipy.stats import t as T_, spearmanr
from sklearn.linear_model import LogisticRegression
d = pd.read_pickle(sys.argv[1]); assert d.yr.max() <= 2023; C = sorted(d.yr.unique()); POS = ["QB", "RB", "WR", "TE"]
clip = lambda p: np.clip(p, .005, .995); lgt = lambda p: np.log(clip(p) / (1 - clip(p))); ll = lambda y, p: -(y * np.log(clip(p)) + (1 - y) * np.log(1 - clip(p)))
def tr(v, k=1): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5 if len(v) > 1 else np.nan; return f"{v.mean():+.{k}f} [{v.mean()-h:+.{k}f}, {v.mean()+h:+.{k}f}] {int((v>0).sum())}/{len(v)}"
z, e, yr, gap = d.z.values, d.e.values, d.yr.values, d.gapm.values; dear = d.value_feb.values >= 1000; y = np.log((z + 50) / (e + 50)); wr = (d.pos == "WR").values; rng = np.random.default_rng(11)
# A by position, each position's own fit (price alone v price + ours), class left out
print("A within one position (x1000; price alone against price + our odds, fit on that position's other classes)")
for p in POS:
    m = (d.pos == p).values; g = d[m].reset_index(drop=True); x0 = (np.log(g.value_feb) - 7).values[:, None]; x1 = np.column_stack([x0, lgt(g.ours.values)]); P0, P1 = np.zeros(len(g)), np.zeros(len(g))
    for c in C: t = (g.yr == c).values; P0[t] = LogisticRegression(C=1, max_iter=5000).fit(x0[~t], g.hit[~t]).predict_proba(x0[t])[:, 1]; P1[t] = LogisticRegression(C=1, max_iter=5000).fit(x1[~t], g.hit[~t]).predict_proba(x1[t])[:, 1]
    a = 1000 * (ll(g.hit, P0) - ll(g.hit, P1)); print(f"   {p} ({len(g)} men, {int(g.hit.sum())} hits): {tr(a.groupby(g.yr).mean().values)}; by class {a.groupby(g.yr).mean().round(0).values}")
print("\nReceivers priced 1,000+: who and what happened (gap = ours minus price, points; value in February to a year on; against expected)")
w = d[dear & wr].assign(ratio=lambda q: q.z / q.e).sort_values(["yr", "gapm"])
for c, g in w.groupby("yr"): print(f"   {c}: " + "; ".join(f"{r.name_} {r.gapm:+.0f} ({r.value_feb:.0f} to {r.z:.0f}, {100*(r.ratio-1):+.0f}%)" for r in g.rename(columns=dict(name="name_")).itertuples()))
def stats(mask, c, g=gap):
    m = mask & (yr == c); a, b = m & (g >= 10), m & (g <= -10); B = 100 * (z[a].sum() / e[a].sum() - z[b].sum() / e[b].sum()) if a.any() and b.any() else np.nan
    md = m & dear; r = spearmanr(g[md], y[md])[0] if md.sum() >= 4 else np.nan; return B, r
def pval(mask, c, n=4000):
    B0, r0 = stats(mask, c); m = mask & (yr == c); half = (d.value_feb.values >= 3000).astype(int) + dear.astype(int); cb = cr = nb = 0
    for _ in range(n):
        s = gap.copy()
        for h in (0, 1, 2): i = np.flatnonzero(m & (half == h)); s[i] = s[rng.permutation(i)]
        B, r = stats(mask, c, s)
        if not np.isnan(B): nb += 1; cb += B >= B0
        cr += r >= r0
    return B0, (cb / nb if nb else np.nan), r0, cr / n
print("\nWhat ONE class shows on its own (chance = gaps dealt again inside the class among men of like price: under 1,000, 1,000-3,000, over 3,000)")
for nm, mask in (("all positions", np.ones(len(d), bool)), ("receivers", wr)):
    print(f"   {nm}:")
    for c in C:
        B0, pb, r0, pr = pval(mask, c); nd = int((mask & dear & (yr == c)).sum()); print(f"      {c}: B {B0:+.0f} (chance {100*pb:.0f} in 100); rank correlation among the {nd} dear men {r0:+.2f} (chance {100*pr:.0f} in 100)")
# pooled over classes, receivers: permutation
def pooled(mask, n=5000):
    half = (d.value_feb.values >= 3000).astype(int) + dear.astype(int); f = lambda g: (np.nanmean([stats(mask, c, g)[0] for c in C]), np.nanmean([stats(mask, c, g)[1] for c in C])); B0, r0 = f(gap); cb = cr = 0
    for _ in range(n):
        s = gap.copy()
        for c in C:
            for h in (0, 1, 2): i = np.flatnonzero(mask & (yr == c) & (half == h)); s[i] = s[rng.permutation(i)]
        B, r = f(s); cb += B >= B0; cr += r >= r0
    return B0, cb / n, r0, cr / n
for nm, mask in (("all positions", np.ones(len(d), bool)), ("receivers", wr), ("not receivers", ~wr)): B0, pb, r0, pr = pooled(mask); print(f"   six classes together, {nm}: B {B0:+.0f} (chance {100*pb:.1f} in 100); mean rank correlation {r0:+.2f} (chance {100*pr:.1f} in 100)")
# plain receiver rule: targets per TEAM game against the price
tg = np.where(d.yr >= 2021, 17, 16); d["tpt"] = d.tgt_g * d.g / tg
m = dear & wr; res = np.full(len(d), np.nan)
for c in C: trn, te = m & (yr != c), m & (yr == c); b = np.polyfit(np.log(d.value_feb[trn]), d.tpt[trn], 1); res[te] = d.tpt[te] - np.polyval(b, np.log(d.value_feb[te]))
zz = np.nan_to_num(res / np.nanstd(res)); X = np.column_stack([zz[m]] + [(yr[m] == c) * 1.0 for c in C]); s1 = np.linalg.lstsq(X, y[m], rcond=None)[0][0]; X = np.column_stack([zz[m], gap[m] / 10] + [(yr[m] == c) * 1.0 for c in C]); s2 = np.linalg.lstsq(X, y[m], rcond=None)[0][:2]
rc = [spearmanr(res[m & (yr == c)], y[m & (yr == c)])[0] for c in C]; rg = [spearmanr(gap[m & (yr == c)], y[m & (yr == c)])[0] for c in C]
print(f"\nPlain rule, receivers priced 1,000+ (n={m.sum()}): targets per team game against the price. Per sd {100*(np.exp(s1)-1):+.0f}%; with our gap also in: rule {100*(np.exp(s2[0])-1):+.0f}%, our gap {100*(np.exp(s2[1])-1):+.0f}% per 10. Rank correlation with the outcome by class: rule {np.round(rc,2)} mean {np.mean(rc):+.2f}; our gap {np.round(rg,2)} mean {np.mean(rg):+.2f}; rule with our gap: {spearmanr(res[m], gap[m])[0]:+.2f}")
lo, hi = m & (zz <= -.5), m & (zz >= .5); print(f"   rule's LESS (half an sd under, {lo.sum()}): {int((lo & (gap <= -10)).sum())} are in our LESS (of {int((m & (gap<=-10)).sum())} dear receivers there); rule's MORE ({hi.sum()}): {int((hi & (gap >= 10)).sum())} in ours (of {int((m & (gap>=10)).sum())})")
print(f"   value against expected: rule's MORE {100*(z[hi].sum()/e[hi].sum()-1):+.0f}%, rule's LESS {100*(z[lo].sum()/e[lo].sum()-1):+.0f}%; ours among dear receivers MORE {100*(z[m&(gap>=10)].sum()/e[m&(gap>=10)].sum()-1):+.0f}%, LESS {100*(z[m&(gap<=-10)].sum()/e[m&(gap<=-10)].sum()-1):+.0f}%")
