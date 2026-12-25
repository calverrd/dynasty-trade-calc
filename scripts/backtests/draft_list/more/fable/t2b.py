"""Stress tests of the one-QB 'top two picks' finding. Results only for classes up to 2023; prices of any class are open."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, json, re, numpy as np, pandas as pd, statsmodels.api as sm
import t2lib as T, dpv
A = T.Data(); D = A.D; C = list(range(2011, 2024)); OLD = list(range(2005, 2011)); nm = lambda s: f"{(s - 1) // 12 + 1}.{(s - 1) % 12 + 1:02d}"
K = json.load(open(_P.ROOT + "/ktc.json")); GR = ((1, 1), (2, 2), (3, 6), (7, 12), (13, 18), (19, 24))
# ---------- KTC's calculator, ported from index_html_excerpt.js
ADJ = dict(d=0.09356, a=0.27519, b=0, c=0.07029)
def raw(p, t, v): return 0.0 if not p > 0 else p * (ADJ["d"] + ADJ["a"] * (p / t) ** 1.3 + ADJ["b"] * (p / v) ** 8 + ADJ["c"] * (p / (v + 2000)) ** 1.28)
def evalv(a, b, k=1.0, vmax=9999):
    va, vb = [x for x in a if x > 0], [x for x in b if x > 0]; rawA, rawB = sum(va), sum(vb); t = max(va + vb); v = max(vmax, t); rA, rB = sum(raw(p, t, v) for p in va), sum(raw(p, t, v) for p in vb); diff = abs(rA - rB); X = 0.0
    if diff > .5:
        lo, hi = 0.0, 2 * v
        for _ in range(20):
            if raw(hi, max(t, hi), max(v, hi)) >= diff: break
            hi *= 2
        for _ in range(60):
            m = (lo + hi) / 2
            if raw(m, max(t, m), max(v, m)) < diff: lo = m
            else: hi = m
        X = lo
    studA = max(va) >= max(vb); rS, rO, rawS, rawO = (rA, rB, rawA, rawB) if studA else (rB, rA, rawB, rawA); signed = rawO - rawS + (X if rS >= rO else -X); toS, toO = max(0, signed) * k, max(0, -signed) * k
    return (rawA + (toS if studA else toO), rawB + (toO if studA else toS))
def trades(v):
    out = []
    for s in range(1, 25):
        for a in range(s + 1, 37):
            for b in range(a + 1, 49): ea, eb = evalv([v[s]], [v[a], v[b]]); out.append((s, a, b, ea, eb))
    return out
# ---------- prices
def by_rank(rank, col): k = np.sort([q[col]["value"] for q in K["players"] if q["position"] != "RDP"])[::-1]; return np.interp(rank, np.arange(1, len(k) + 1), k)
def smooth_rank(r): s = np.arange(1, 49); ok = ~np.isnan(r); b = np.polyfit(np.log(s[ok]), np.log(r[ok]), 2); return np.maximum(np.exp(np.polyval(b, np.log(s))), 1)
def pick_ranks(e, years=range(2021, 2026), day="{}-04-24"):
    R = []
    for c in years:
        x, d = dpv.at("files/values-picks.csv", day.format(c)); q = x[x.player.str.startswith(f"{c} Pick")].copy(); q["slot"] = q.player.str.extract(r"Pick (\d)\.(\d+)").astype(float).pipe(lambda z: (z[0] - 1) * 12 + z[1]) if "pick" not in q else q.pick
        R.append(q.drop_duplicates("slot").set_index("slot")[e].astype(float).reindex(range(1, 49)).values)
    return np.array(R)
def price_pre(e="ecr_1qb", col="oneQBValues"): r = smooth_rank(np.nanmedian(pick_ranks(e), axis=0)); return np.r_[0., by_rank(r, col)], r
def curve(w, O, classes, slots=60):
    r = [(s + 1, w[i]) for c in classes for s, i in enumerate(O[c][:slots]) if not np.isnan(w[i])]; s, v = (np.array(q, float) for q in zip(*r)); b = sm.GLM(v, np.column_stack([np.ones(len(s)), np.log(s), s]), family=sm.families.Poisson()).fit().params; x = np.arange(1, 49.); return np.maximum(np.exp(b[0] + b[1] * np.log(x) + b[2] * x), 1.0)
def ratio(Tr, pts, a, b, extra=0.0):
    g = [t for t in Tr if a <= t[0] <= b]; return (np.mean([(pts[i - 1] + pts[j - 1] - extra) / pts[k - 1] for k, i, j, *_ in g]) if g else np.nan), len(g)
def even(Tr, prem=1.0, tol=.02): return [t for t in Tr if abs(t[4] / (prem * t[3]) - 1) <= tol]
vC, rC = price_pre(); TrC = trades(vC)
print("one-QB slot prices rebuilt (theirs: 1.01 6638, 1.02 6175, 1.03 5927, 1.04 5694, 1.06 5248, 1.12 4033, 2.06 3408, 2.12 3052):", ", ".join(f"{nm(i)} {vC[i]:.0f} (rank {rC[i-1]:.0f})" for i in (1, 2, 3, 4, 6, 12, 18, 24)))
l, fmt = T.LEAGUES["C"]; O = A.orders(fmt); w3 = A.worth(l, 3, C); full = curve(w3, O, C)
print("smooth points curve rebuilt (theirs 191, 133, 107, 90, 70, 58, 49, 42):", ", ".join(f"{full[i-1]:.0f}" for i in (1, 2, 3, 4, 6, 8, 10, 12)))
E = even(TrC); r0, n0 = ratio(E, full, 1, 2); rng = np.random.default_rng(1); B = [curve(w3, {i: O[C[j]] for i, j in enumerate(rng.integers(0, 13, 13))}, range(13)) for _ in range(300)]
bs = lambda E, a, b, extra=0.0: np.percentile([ratio(E, q, a, b, extra)[0] for q in B], [5, 95])
print(f"even trades {len(E)}; giving 1.01-1.02 ({n0}): x{r0:.2f} [{bs(E,1,2)[0]:.2f}, {bs(E,1,2)[1]:.2f}]  (theirs x0.68 [0.57, 0.81], 15 trades of 181)")
for a, b in ((3, 6), (7, 12), (13, 18), (19, 24)): r, n = ratio(E, full, a, b); print(f"   giving {nm(a)}-{nm(b)} ({n}): x{r:.2f}")
# ---------- 5. the cliff
M = np.array([w3[O[c][:24]].values for c in C]); pos = np.array([[D.pos[i] for i in O[c][:24]] for c in C]); names = np.array([[D.name[i] for i in O[c][:24]] for c in C])
print("\n5. THE CLIFF, League C, Years 1-3, as they fell")
print("   slot by slot, mean (median): " + "; ".join(f"{nm(s)} {M[:, s-1].mean():.0f} ({np.median(M[:, s-1]):.0f})" for s in range(1, 13)))
top, nxt = M[:, :2].ravel(), M[:, 2:6].ravel(); print(f"   1.01-1.02: 26 men, mean {top.mean():.0f}, median {np.median(top):.0f}, 100+ points {100*(top>=100).mean():.0f}%, under 31 {100*(top<31).mean():.0f}%;  1.03-1.06: 52 men, mean {nxt.mean():.0f}, median {np.median(nxt):.0f}, 100+ {100*(nxt>=100).mean():.0f}%, under 31 {100*(nxt<31).mean():.0f}%")
s = np.sort(top)[::-1]; print("   best men out of the top two: " + "; ".join(f"without the best {k}: {s[k:].mean():.0f}" for k in (2, 3, 4, 6)) + f"   (1.03-1.06 stays {nxt.mean():.0f}; without ITS best 4: {np.sort(nxt)[::-1][4:].mean():.0f})")
print("   best of 1.03-1.06: " + ", ".join(f"{names[i, j+2]} {C[i]} {M[i, j+2]:.0f}" for i, j in zip(*np.unravel_index(np.argsort(-M[:, 2:6], axis=None)[:6], (13, 4)))))
for p in ("RB", "WR"): a, b = M[:, :2][pos[:, :2] == p], M[:, 2:6][pos[:, 2:6] == p]; print(f"   {p}: at 1.01-1.02 {len(a)} men mean {a.mean():.0f} median {np.median(a):.0f}; at 1.03-1.06 {len(b)} men mean {b.mean():.0f} median {np.median(b):.0f}")
print("   positions at 1.03-1.06:", pd.Series(pos[:, 2:6].ravel()).value_counts().to_dict(), " at 1.01-1.02:", pd.Series(pos[:, :2].ravel()).value_counts().to_dict())
rb = np.random.default_rng(2); rr = []
for _ in range(4000): i = rb.integers(0, 13, 13); rr.append(M[i, :2].mean() / M[i, 2:6].mean())
print(f"   (1.01-1.02 mean) over (1.03-1.06 mean): {top.mean()/nxt.mean():.1f}x, classes resampled [{np.percentile(rr,5):.1f}, {np.percentile(rr,95):.1f}]; by class the top two beat the next four's average in {int((M[:, :2].mean(1) > M[:, 2:6].mean(1)).sum())} of 13; the 1.01 alone beat the best of 1.03-1.06 in {int((M[:, 0] > M[:, 2:6].max(1)).sum())} of 13, the 1.02 in {int((M[:, 1] > M[:, 2:6].max(1)).sum())}")
print("   by class, top two mean / next four mean: " + ", ".join(f"{c} {M[i,:2].mean():.0f}/{M[i,2:6].mean():.0f}" for i, c in enumerate(C)))
print(f"   stand-in classes 2011-2018: 1.01 {M[:8,0].mean():.0f}, 1.02 {M[:8,1].mean():.0f}, 1.03-1.06 {M[:8,2:6].mean():.0f};  real prices 2019-2023: {M[8:,0].mean():.0f}, {M[8:,1].mean():.0f}, {M[8:,2:6].mean():.0f}")
# other stand-ins for 2011-2018
for up in (0, 9, 18, 27):
    Ms = []
    for c in range(2011, 2019): d = D[D.yr == c]; k = d.pick - up * (d.pos == "RB") + 40 * (d.pos == "QB"); o = list(d.assign(k=k).sort_values(["k", "pick"]).index); Ms.append(w3[o[:24]].values)
    Ms = np.array(Ms); print(f"   2011-2018 with running backs moved up {up} NFL picks: 1.01 {Ms[:,0].mean():.0f}, 1.02 {Ms[:,1].mean():.0f}, 1.03-1.06 {Ms[:,2:6].mean():.0f}, 1.07-1.12 {Ms[:,6:12].mean():.0f}")
# older classes, stand-in
wo = A.worth(l, 3, OLD); Oo = A.orders(fmt, real=False); Mo = np.array([wo[Oo[c][:24]].values for c in OLD]); print(f"   2005-2010 (stand-in order, never used in the lab's curve): 1.01 {Mo[:,0].mean():.0f}, 1.02 {Mo[:,1].mean():.0f}, 1.03-1.06 {Mo[:,2:6].mean():.0f}, 1.07-1.12 {Mo[:,6:12].mean():.0f}; men at the top: " + ", ".join(f"{c} {D.name[Oo[c][0]]} {wo[Oo[c][0]]:.0f}, {D.name[Oo[c][1]]} {wo[Oo[c][1]]:.0f}" for c in OLD))
# Years 1-5
C5 = list(range(2011, 2022)); w5 = A.worth(l, 5, C5); M5 = np.array([w5[O[c][:24]].values for c in C5]); M3 = M[:11]
print(f"   Years 1-5 (classes 2011-2021): 1.01 {M5[:,0].mean():.0f}, 1.02 {M5[:,1].mean():.0f}, 1.03-1.06 {M5[:,2:6].mean():.0f}, 1.07-1.12 {M5[:,6:12].mean():.0f}; top two over next four {M5[:,:2].mean()/M5[:,2:6].mean():.1f}x (same classes on Years 1-3: {M3[:,:2].mean()/M3[:,2:6].mean():.1f}x); medians {np.median(M5[:,:2]):.0f} v {np.median(M5[:,2:6]):.0f}")
full5 = curve(w5, O, C5); r5, n5 = ratio(E, full5, 1, 2); full3b = curve(A.worth(l, 3, C5), O, C5); print(f"   even trades giving 1.01-1.02, points on Years 1-5: x{r5:.2f} (same 11 classes on Years 1-3: x{ratio(E, full3b, 1, 2)[0]:.2f}); 1.03-1.06 x{ratio(E, full5, 3, 6)[0]:.2f}")
# other lineups
print("\n   other one-QB lineups (Years 1-3, 13 classes): as-fell means 1.01 / 1.02 / 1.03-1.06 / 1.07-1.12, top-two over next-four, and the even-trade ratio for 1.01-1.02")
for name, lg in (("League C as filed (12 teams, 2 RB, 2 WR, 1 FLEX, .05 a pass yard)", l), ("12 teams, 3 WR", T.L(12, 2, 3, 1, 0)), ("14 teams, 3 WR", T.L(14, 2, 3, 1, 0)), ("14 teams, 3 WR, 2 FLEX", T.L(14, 2, 3, 2, 0)), ("10 teams, 2 WR", T.L(10, 2, 2, 1, 0)), ("12 teams, 3 WR, 2 FLEX, TE +0.5", T.L(12, 2, 3, 2, 0, tep=.5)), ("League D (half a point a catch)", T.LEAGUES["D"][0])):
    w = A.worth(lg, 3, C); Mx = np.array([w[O[c][:24]].values for c in C]); f = curve(w, O, C); s = np.sort(Mx[:, :2].ravel())[::-1]
    print(f"      {name}: {Mx[:,0].mean():.0f} / {Mx[:,1].mean():.0f} / {Mx[:,2:6].mean():.0f} / {Mx[:,6:12].mean():.0f}; {Mx[:,:2].mean()/Mx[:,2:6].mean():.1f}x (without the best 3 men {s[3:].mean()/Mx[:,2:6].mean():.1f}x); even trades x{ratio(E, f, 1, 2)[0]:.2f}, 1.03-1.06 x{ratio(E, f, 3, 6)[0]:.2f}")
# ---------- 7. two for one
print("\n7. TWO FOR ONE, League C")
late = full[36:48].mean(); print(f"   a roster spot priced at what a 4th-round rookie pick returns ({late:.0f} points) or a 3rd ({full[24:36].mean():.0f}): x{ratio(E, full, 1, 2, late)[0]:.2f} and x{ratio(E, full, 1, 2, full[24:36].mean())[0]:.2f} (free: x{r0:.2f})")
for prem in (1.0, 1.10, 1.17, 1.25, 1.35, 1.5):
    Ep = even(TrC, prem); r, n = ratio(Ep, full, 1, 2); lo, hi = bs(Ep, 1, 2) if n else (np.nan, np.nan); r2, n2 = ratio(Ep, full, 3, 6); ex = sorted([t for t in Ep if t[0] <= 2], key=lambda t: abs(t[4] / (prem * t[3]) - 1))[:3]
    print(f"   the side trading up pays {100*(prem-1):.0f}% over KTC-even: giving 1.01-1.02 ({n} trades) x{r:.2f} [{lo:.2f}, {hi:.2f}]; 1.03-1.06 ({n2}) x{r2:.2f}; e.g. " + ", ".join(f"{nm(k)} for {nm(i)} + {nm(j)}" for k, i, j, *_ in ex))
r17 = ratio(even(TrC, 1.17), full, 1, 2, late)[0]; print(f"   17% and a roster spot together: x{r17:.2f}")
# three for one at the top? (1.01 for three picks, KTC-even)
T3 = []
for s_ in (1, 2):
    for a in range(s_ + 1, 25):
        for b in range(a + 1, 37):
            for c_ in range(b + 1, 49):
                ea, eb = evalv([vC[s_]], [vC[a], vC[b], vC[c_]])
                if abs(eb / ea - 1) <= .02: T3.append((full[a - 1] + full[b - 1] + full[c_ - 1]) / full[s_ - 1])
print(f"   one for three, KTC-even ({len(T3)} trades): x{np.mean(T3):.2f}; with two roster spots charged x{np.mean([x - 2 * late / full[0] for x in T3]):.2f}")
# as they fell, by class: how often the one beat the two
E12 = [t for t in E if t[0] <= 2]; W = []
for ci, c in enumerate(C):
    for k, i, j, *_ in E12: W.append((c, k, M[ci, k - 1], (M[ci, i - 1] if i <= 24 else w3[O[c][i - 1]]) + (M[ci, j - 1] if j <= 24 else w3[O[c][j - 1]])))
W = pd.DataFrame(W, columns=["c", "k", "one", "two"]); g = W.groupby("c").apply(lambda q: pd.Series(dict(one=q.one.mean(), two=q.two.mean(), win=(q.one > q.two).mean())))
print(f"\n9. ONE TRADE, as the men fell: {len(E12)} even trades x 13 classes. The one pick beat the two in {100*(W.one > W.two).mean():.0f}% of them; median one {W.one.median():.0f} v two {W.two.median():.0f}; the one returned under half the two in {100*(W.one < .5 * W.two).mean():.0f}%, over double in {100*(W.one > 2 * W.two).mean():.0f}%")
print("   by class (one / average two / share of trades the one won): " + ", ".join(f"{c} {r.one:.0f}/{r.two:.0f}/{100*r.win:.0f}%" for c, r in g.iterrows()) + f"; classes where the one side won on average: {int((g.one > g.two).sum())} of 13")
for k in (1, 2): q = W[W.k == k]; print(f"   giving {nm(k)}: won {100*(q.one > q.two).mean():.0f}%, mean {q.one.mean():.0f} v {q.two.mean():.0f}")
q = W[W.c >= 2019]; print(f"   real-price classes only (2019-2023): won {100*(q.one > q.two).mean():.0f}%, mean {q.one.mean():.0f} v {q.two.mean():.0f}")
