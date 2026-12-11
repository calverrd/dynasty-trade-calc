"""Lab (Dec 10, after Fable's note): early-breakout flag (eb, breakout age 20.0 or younger) in the WR B2S projection.
Same data, same ridge (alpha 1, standardised, median impute) as scripts/predraft/b2s_proj.py. Pre-set main test: + eb.
Usage: python3 scripts/backtests/b2s/eb_lab.py ."""
import sys, json, numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
REPO = sys.argv[1]
d = json.load(open(f"{REPO}/data/predraft-wr.json")); R = pd.DataFrame([dict(zip(d["fields"], r)) for r in d["rows"]])
R["lr"] = np.log(R.rk.astype(float) + 2)
for c in ("bsp", "eb", "ed"): R[c] = pd.to_numeric(R[c], errors="coerce")
S = R[R.b2s.notna() & (R.st == "oof")].copy(); S["b2s"] = S.b2s.astype(float); yrs = sorted(S.yr.unique())
print(f"WR finished: {len(S)} ({min(yrs)}-{max(yrs)}), {len(yrs)} classes; eb=1 {int(S.eb.sum())}; bsp missing {S.bsp.isna().mean():.1%}")
def fit(X, y):
    imp = np.nanmedian(X, 0); Z = np.where(np.isnan(X), imp, X); mu, sd = Z.mean(0), Z.std(0) + 1e-9
    return Ridge(alpha=1).fit((Z - mu) / sd, y), imp, mu, sd
def pred(m, X): mod, imp, mu, sd = m; return np.clip(mod.predict((np.where(np.isnan(X), imp, X) - mu) / sd), 0, None)
def run(cols, walk=False):
    p = pd.Series(np.nan, index=S.index)
    for c in yrs:
        tr = S[(S.yr < c) if walk else (S.yr != c)]; te = S[S.yr == c]
        if walk and tr.yr.nunique() < 4: continue
        p[te.index] = pred(fit(tr[cols].values.astype(float), tr.b2s.values), te[cols].values.astype(float))
    return p
def by_class(p):
    k = p.notna(); T = S[k].assign(p=p[k])
    rk = pd.Series({y: spearmanr(g.b2s, g.p)[0] for y, g in T.groupby("yr") if len(g) >= 5})
    ma = pd.Series({y: (g.p - g.b2s).abs().mean() for y, g in T.groupby("yr")})
    return rk, ma
V = {"base (slot + Breakout Score)": ["lr", "bsp"], "+ early breakout": ["lr", "bsp", "eb"], "slot + early breakout (no Score)": ["lr", "eb"],
     "+ early breakout + early declare": ["lr", "bsp", "eb", "ed"], "slot alone": ["lr"]}
rng = np.random.default_rng(11)
for walk in (False, True):
    print(f"\n{'WALK-FORWARD (train on earlier classes only; test 2015 on)' if walk else 'EACH CLASS LEFT OUT (as the page grades it)'}")
    r0, m0 = by_class(run(V["base (slot + Breakout Score)"], walk))
    for name, cols in V.items():
        r1, m1 = by_class(run(cols, walk)); dr, dm = (r1 - r0).dropna(), (m1 - m0).dropna()
        idx = [rng.integers(0, len(dr), len(dr)) for _ in range(4000)]
        br = [dr.values[i].mean() for i in idx]; bm = [dm.values[i].mean() for i in idx]
        print(f"  {name:36s} rank {r1.mean():.3f} ({dr.mean():+.3f} [{np.percentile(br,5):+.3f},{np.percentile(br,95):+.3f}], better in {int((dr>0).sum())}/{len(dr)})"
              f"  miss {m1.mean():.2f} ({dm.mean():+.3f} [{np.percentile(bm,5):+.3f},{np.percentile(bm,95):+.3f}], better in {int((dm<0).sum())}/{len(dm)})")
# leave two classes out: sturdier against one class driving it
print("\nLEAVE-ONE-OUT per class, + early breakout minus base (rank, miss):")
r0, m0 = by_class(run(V["base (slot + Breakout Score)"])); r1, m1 = by_class(run(V["+ early breakout"]))
print("  " + "  ".join(f"{y}: {r1[y]-r0[y]:+.3f}/{m1[y]-m0[y]:+.2f}" for y in r0.index))
# bands, as the page shows them, and the full-data model
for name in ("base (slot + Breakout Score)", "+ early breakout"):
    p = run(V[name]); T = S.assign(p=p); print(f"\n{name}: bands (projected range: n, avg projected, avg actual, % 10+, % 14+)")
    for lo, hi in [(0, 3), (3, 5), (5, 7), (7, 9), (9, 11), (11, 99)]:
        g = T[(T.p >= lo) & (T.p < hi)]
        if len(g): print(f"   {lo}-{hi if hi < 99 else ''}: {len(g):3d}  {g.p.mean():5.1f}  {g.b2s.mean():5.1f}  {100*(g.b2s>=10).mean():5.1f}  {100*(g.b2s>=14).mean():5.1f}")
    m = fit(S[V[name]].values.astype(float), S.b2s.values); print("   full fit coef (per SD):", dict(zip(V[name], np.round(m[0].coef_, 3))), "intercept", round(float(m[0].intercept_), 3))
# effect on the upcoming class
U = R[R.st == "proj"].copy(); mb, me = fit(S[["lr", "bsp"]].values.astype(float), S.b2s.values), fit(S[["lr", "bsp", "eb"]].values.astype(float), S.b2s.values)
U["pb0"], U["pb1"] = pred(mb, U[["lr", "bsp"]].values.astype(float)), pred(me, U[["lr", "bsp", "eb"]].values.astype(float))
U = U[U.rk.notna()].sort_values("pb1", ascending=False)
print(f"\nUpcoming class ({int(U.yr.max())}, {len(U)} WRs with a board rank): mean change {(U.pb1-U.pb0).mean():+.2f}, mean abs {(U.pb1-U.pb0).abs().mean():.2f}; eb=1 {(U.pb1-U.pb0)[U.eb==1].mean():+.2f}, eb=0 {(U.pb1-U.pb0)[U.eb==0].mean():+.2f}")
U["r0"] = U.pb0.rank(ascending=False); U["r1"] = U.pb1.rank(ascending=False)
for r in U.head(16).itertuples(): print(f"   {r.n:22s} rk {int(r.rk):3d} bsp {r.bsp if r.bsp==r.bsp else float('nan'):5.1f} eb {int(r.eb)}  {r.pb0:5.1f} -> {r.pb1:5.1f}  rank {int(r.r0):2d} -> {int(r.r1):2d}")
