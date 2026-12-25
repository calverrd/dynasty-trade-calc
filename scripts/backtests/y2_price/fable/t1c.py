"""Plain rules and the market's own drift. Classes 2018-2023 only; the September-of-rookie-year price exists for 2019-2023."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import t as T_, spearmanr
import dpv
d = pd.read_pickle(sys.argv[1]); assert d.yr.max() <= 2023; C = sorted(d.yr.unique()); POS = ["QB", "RB", "WR", "TE"]
def tr(v, k=1): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5 if len(v) > 1 else np.nan; return f"{v.mean():+.{k}f} [{v.mean()-h:+.{k}f}, {v.mean()+h:+.{k}f}] {int((v>0).sum())}/{len(v)}"
z, e, gap, yr = d.z.values, d.e.values, d.gapm.values, d.yr.values; M, Lq = gap >= 10, gap <= -10
ALIAS = dict(scottymiller="scottmiller", gabedavis="gabrieldavis", joshpalmer="joshuapalmer", chigokonkwo="chigoziemokonkwo", dwayneeskridge="deeeskridge")
d["k"] = d.name.map(dpv.norm)
for col, day in (("v_sep0", "{}-09-08"), ("v_jun0", "{}-06-10")):
    d[col] = np.nan; d[col + "_day"] = ""
    for c in C:
        s, day_ = dpv.players(day.format(c))
        if s is None: continue
        m = d.yr == c; d.loc[m, col] = [dpv.val(s[k]) if k in s.index else (dpv.val(s[ALIAS[k]]) if ALIAS.get(k) in s.index else np.nan) for k in d.k[m]]; d.loc[m, col + "_day"] = day_
print("price at the start of the rookie season: lists used", d.groupby("yr").v_sep0_day.first().to_dict(), "; found for", d.groupby("yr").v_sep0.count().to_dict(), "of", d.groupby("yr").size().to_dict())
def Bstat(m1, m2, z=z, e=e, cls=C):
    out = []
    for c in cls:
        a, b = (yr == c) & m1, (yr == c) & m2
        if a.any() and b.any(): out.append(100 * (z[a].sum() / e[a].sum() - z[b].sum() / e[b].sum()))
    return np.array(out)
print("\nA. Who the flagged men are")
for n, m in (("MORE", M), ("LESS", Lq), ("rest over 1000", ~M & ~Lq & (d.value_feb.values >= 1000))):
    g = d[m]; print(f"   {n:15s} n={len(g):3d}: rookie games median {g.games.median():.0f}, under 10 games {100*(g.games<10).mean():.0f}%; NFL pick median {g.pick.median():.0f}, round 1 {100*(g.pick<=32).mean():.0f}%; rookie points a game median {g.ppg.median():.1f}; by position {g.pos.value_counts().to_dict()}")
k = d.v_sep0.notna().values; mom = np.log(d.value_feb / d.v_sep0).values
print("\nB. Had the market already moved during the rookie year? (2019-2023; price in February over price the September before)")
for n, m in (("MORE", M), ("LESS", Lq), ("rest over 1000", ~M & ~Lq & (d.value_feb.values >= 1000))):
    mm = m & k; print(f"   {n:15s} n={mm.sum():3d}: median change {100*(np.exp(np.median(mom[mm]))-1):+.0f}%; fell {100*(mom[mm]<0).mean():.0f}%; fell 25%+ {100*(mom[mm]<np.log(.75)).mean():.0f}%; rose 25%+ {100*(mom[mm]>np.log(1.25)).mean():.0f}%")
print("   LESS men whose price had NOT fallen during the rookie year: " + ", ".join(f"{r.name_} {r.yr}" for r in d[Lq & k & (mom >= 0)].rename(columns=dict(name="name_")).itertuples()))
print("   MORE men whose price had NOT risen: " + ", ".join(f"{r.name_} {r.yr}" for r in d[M & k & (mom <= 0)].rename(columns=dict(name="name_")).itertuples()))
print("\nC. Plain rules scored the same way as B (ratio to expected, first group minus second, by class, t range)")
dear = d.value_feb.values >= 1000
C5 = [c for c in C if c >= 2019]
print("   our odds, 2019-2023 only (to compare):", tr(Bstat(M, Lq, cls=C5)))
up, dn = k & dear & (mom > np.log(1.25)), k & dear & (mom < np.log(.75)); print(f"   C1 momentum: dear men (1000+) who rose 25%+ in the rookie year ({up.sum()}) minus those who fell 25%+ ({dn.sum()}):", tr(Bstat(up, dn, cls=C5)))
up, dn = k & dear & (mom > 0), k & dear & (mom < 0); print(f"   C1b momentum, any rise ({up.sum()}) minus any fall ({dn.sum()}):", tr(Bstat(up, dn, cls=C5)))
# rookie points a game against the price: residual of ppg on log price within position, other classes
res = np.zeros(len(d))
for c in C:
    for p in POS:
        tr_, te = ((yr != c) & (d.pos == p).values & dear), ((yr == c) & (d.pos == p).values)
        b = np.polyfit(np.log(d.value_feb[tr_]), d.ppg[tr_], 1); res[te] = d.ppg[te] - np.polyval(b, np.log(d.value_feb[te]))
sdp = {p: res[dear & (d.pos == p).values].std() for p in POS}; zr = res / d.pos.map(sdp).values
for cut in (.5, .75, 1.0):
    up, dn = dear & (zr >= cut), dear & (zr <= -cut); print(f"   C2 rookie points a game against the price, dear men, {cut} sd over ({up.sum()}) minus under ({dn.sum()}):", tr(Bstat(up, dn)), f"; overlap with ours: {int((up & M).sum())} of {M.sum()} MORE, {int((dn & Lq).sum())} of {Lq.sum()} LESS")
up, dn = dear & (d.games.values >= 14), dear & (d.games.values < 10); print(f"   C3 dear men with 14+ rookie games ({up.sum()}) minus under 10 ({dn.sum()}):", tr(Bstat(up, dn)), f"; of LESS, under 10 games: {int((dn & Lq).sum())}")
hi = dear & (d.pick.values <= 40); t = pd.Series(d.ppg.values).groupby([d.yr.values, d.pos.values]).transform("median").values
medp = {p: d.ppg[dear & (d.pos == p).values].median() for p in POS}; lo = d.ppg.values < d.pos.map(medp).values
up, dn = dear & ~lo, hi & lo; print(f"   C4 dear, at or over the position's median rookie points a game ({up.sum()}) minus top-40 NFL picks under it ({dn.sum()}):", tr(Bstat(up, dn)), f"; overlap: {int((dn & Lq).sum())} of {Lq.sum()} LESS")
print("\nD. Does our gap still say something once the plain things are held? Dear men (1000+), outcome log((value a year on + 50)/(expected + 50)), class effects, range from classes resampled")
y = np.log((z + 50) / (e + 50)); rng = np.random.default_rng(3)
def fit(cols, mask):
    X = np.column_stack([cols[c][mask] for c in cols] + [(yr[mask] == c) * 1.0 for c in np.unique(yr[mask])]); return np.linalg.lstsq(X, y[mask], rcond=None)[0][:len(cols)]
def boot(cols, mask, n=2000):
    cl = np.unique(yr[mask]); out = []
    for _ in range(n):
        pick = rng.choice(cl, len(cl)); idx = np.concatenate([np.flatnonzero(mask & (yr == c)) for c in pick]); yy = np.concatenate([np.full((mask & (yr == c)).sum(), j) for j, c in enumerate(pick)])
        X = np.column_stack([cols[c][idx] for c in cols] + [(yy == j) * 1.0 for j in range(len(pick))]); out.append(np.linalg.lstsq(X, y[idx], rcond=None)[0][:len(cols)])
    return np.percentile(out, [5, 95], axis=0)
g10 = gap / 10; wr = (d.pos == "WR").values * 1.0
for n, cols, mask in (("gap alone (per 10 points), 2018-2023", dict(gap=g10), dear), ("gap alone, 2019-2023 with a September price", dict(gap=g10), dear & k), ("gap + rookie-year price change", dict(gap=g10, mom=np.nan_to_num(mom)), dear & k), ("gap + points-a-game-against-price", dict(gap=g10, zr=zr), dear), ("gap + both", dict(gap=g10, mom=np.nan_to_num(mom), zr=zr), dear & k), ("gap split: receivers / others", dict(gap_wr=g10 * wr, gap_other=g10 * (1 - wr)), dear)):
    b = fit(cols, mask); lo_, hi_ = boot(cols, mask); print(f"   {n} (n={mask.sum()}): " + "; ".join(f"{c} {100*(np.exp(v)-1):+.0f}% [{100*(np.exp(a)-1):+.0f}, {100*(np.exp(h)-1):+.0f}]" for c, v, a, h in zip(cols, b, lo_, hi_)))
print("   rank correlation of gap with the outcome among dear men, by class: " + ", ".join(f"{c} {spearmanr(gap[dear & (yr == c)], y[dear & (yr == c)])[0]:+.2f} (n={int((dear & (yr == c)).sum())})" for c in C))
r = [spearmanr(gap[dear & (yr == c)], y[dear & (yr == c)])[0] for c in C]; print("      mean", tr(np.array(r) * 100), "(x100)")
# permutation of the rank correlation within class and price band among dear men
real = np.mean(r); band = (d.value_feb.values >= 3000).astype(int); cnt = 0; N = 5000
for _ in range(N):
    s = gap.copy()
    for c in C:
        for b_ in (0, 1): i = np.flatnonzero(dear & (yr == c) & (band == b_)); s[i] = s[rng.permutation(i)]
    cnt += np.mean([spearmanr(s[dear & (yr == c)], y[dear & (yr == c)])[0] for c in C]) >= real
print(f"      gaps dealt again within class and price band (1000-3000, 3000+): as strong {100*cnt/N:.1f} times in 100")
d.to_pickle(sys.argv[1].replace(".pkl", "_c.pkl"))
