import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import json, numpy as np, statsmodels.api as sm
K = json.load(open(_P.ROOT + "/ktc.json"))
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
vC, rC = price_pre()
def trades_one(v, s):
    out = []
    for a in range(s + 1, 37):
        for b in range(a + 1, 49): ea, eb = evalv([v[s]], [v[a], v[b]]); out.append((s, a, b, ea, eb))
    return out
