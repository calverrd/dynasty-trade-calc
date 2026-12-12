#!/usr/bin/env python3
"""Lab 52: Weekly Report 5-week starter odds with xFP inputs. Plan: lab52_plan_weekly_starter_odds.txt (filed first).
Rows exactly as bt_odds.py / starter_odds_role.py, plus season xFP per game, last-3 xFP per game and TD luck.
Usage: python3 scripts/backtests/lab52/l52.py <repo root> <starter_odds_role.py printout>"""
import sys, math, collections, re
import numpy as np, pandas as pd
ROOT = sys.argv[1]; sys.path.insert(0, ROOT + '/scripts/report'); import build_report as br
from sklearn.linear_model import LogisticRegression
H = 5; K = {'RB': 24, 'WR': 24, 'TE': 12}; SEASONS = range(2016, 2026)
def cut(vals, k): vals = sorted(vals, reverse=True); return vals[k - 1] if len(vals) >= k else None
rows = []
for season in SEASONS:
    d, P = br.load_stats(ROOT, season); SK = [p for p in P.values() if p['pos'] in K]; tcar = br.team_carries(P); by = collections.defaultdict(list)
    for p in SK: by[(p['n'], p['pos'])].append(p)
    for W in range(5, 14):
        mg = max(3, math.ceil(W / 2)); now, fut = {}, {}
        for pos, k in K.items():
            a, b = [], []
            for p in SK:
                if p['pos'] != pos: continue
                g = [r for r in p['rows'] if r['w'] <= W]; f = [r for r in p['rows'] if W < r['w'] <= W + H]
                if len(g) >= mg: a.append(sum(r['fp'] for r in g) / len(g))
                if len(f) >= 2: b.append(sum(r['fp'] for r in f) / len(f))
            now[pos], fut[pos] = cut(a, k), cut(b, k)
        for m in br.movers(SK, W, tcar):
            if abs(m['d']) < 8 or now[m['pos']] is None or fut[m['pos']] is None: continue
            cand = [p for p in by[(m['n'], m['pos'])] if any(r['w'] <= W and r['tm'] == m['tm'] for r in p['rows'])]
            if len(cand) != 1: continue
            p = cand[0]; f = [r for r in p['rows'] if W < r['w'] <= W + H]
            if len(f) < 2: continue
            g = [r for r in p['rows'] if r['w'] <= W]; c = now[m['pos']]
            ppg, xpg = sum(r['fp'] for r in g) / len(g), sum(r['xfp'] for r in g) / len(g)
            rows.append(dict(s=season, pos=m['pos'], x1=m['exp'] - c, x2=ppg - c, x6=(m['now'] - 50) / 10,
                             xs=xpg - c, xn=m['xfp_now'] - c, td=ppg - xpg,
                             y=int(sum(r['fp'] for r in f) / len(f) >= fut[m['pos']])))
R = pd.DataFrame(rows)
def spec(pos, name):
    t = ['x6'] if pos == 'TE' else []
    return {'ship': ['x1', 'x2'], 'W1': ['x1', 'xs'], 'W2': ['xn', 'xs'], 'W3': ['x1', 'x2', 'td']}[name] + t
def fitp(tr, te, c): return LogisticRegression(C=1.0).fit(tr[c], tr.y).predict_proba(te[c])[:, 1]

print(f"LAB 52. Rows (seasons 2016-2025, recap weeks 5-13): " + ", ".join(f"{p} {int((R.pos == p).sum())}" for p in K))
print("By season: " + " ".join(f"{s}:{int((R.s == s).sum())}" for s in SEASONS))

# ---------------- STEP 0 ----------------
print("\nSTEP 0 (a): starter_odds_role.py's lines, recomputed here"); L0 = []
A0, B0 = ['x1', 'x2'], ['x1', 'x2', 'x6']
for pos in K:
    D = R[R.pos == pos]; tr, te = D[D.s <= 2021], D[D.s >= 2022]; b0 = np.mean((te.y.mean() - te.y) ** 2)
    sa, sb = [100 * (1 - np.mean((fitp(tr, te, c) - te.y) ** 2) / b0) for c in (A0, B0)]
    pa, pb, yy, ss = [], [], [], []
    for S in range(2019, 2026):
        t1, t2 = D[D.s < S], D[D.s == S]
        pa += list(fitp(t1, t2, A0)); pb += list(fitp(t1, t2, B0)); yy += list(t2.y); ss += [S] * len(t2)
    pa, pb, yy, ss = map(np.array, (pa, pb, yy, ss)); base = np.mean((yy.mean() - yy) ** 2)
    wa, wb = 100 * (1 - np.mean((pa - yy) ** 2) / base), 100 * (1 - np.mean((pb - yy) ** 2) / base)
    better = sum(np.mean((pb[ss == S] - yy[ss == S]) ** 2) < np.mean((pa[ss == S] - yy[ss == S]) ** 2) for S in np.unique(ss))
    rng = np.random.default_rng(3); us = np.unique(ss); bs = []
    for _ in range(1000):
        pick = rng.choice(us, len(us)); ii = np.concatenate([np.where(ss == u)[0] for u in pick]); bb = np.mean((yy[ii].mean() - yy[ii]) ** 2)
        bs.append(100 * (np.mean((pa[ii] - yy[ii]) ** 2) - np.mean((pb[ii] - yy[ii]) ** 2)) / bb)
    L0.append(f"{pos}: split 2016-21 -> 2022-25 skill {sa:.1f}% -> {sb:.1f}% | walk-forward 2019-25 (n {len(yy)}) {wa:.1f}% -> {wb:.1f}%, gain 90% range {np.percentile(bs, 5):+.1f}..{np.percentile(bs, 95):+.1f}, better in {better} of {len(us)} seasons"); print(L0[-1])
SHIP = {"RB": {"k": 24, "b0": -0.3109, "w": [0.0375, 0.2367], "n": 2178}, "WR": {"k": 24, "b0": -0.2724, "w": [0.1868, 0.126], "n": 3920}, "TE": {"k": 12, "b0": -0.8471, "w": [0.0963, 0.1435, 0.2654], "n": 1670}}
src = open(ROOT + '/scripts/report/write_column.py').read(); assert '"TE": {"k": 12, "b0": -0.8471, "w": [0.0963, 0.1435, 0.2654], "n": 1670}' in src
ok0 = L0 == open(sys.argv[2]).read().strip().splitlines(); print("  (a) " + ("MATCH" if ok0 else "MISMATCH"))
print("STEP 0 (b): all-season refit against write_column.py ODDS")
for pos in K:
    D = R[R.pos == pos]; m = LogisticRegression(C=1.0).fit(D[spec(pos, 'ship')], D.y)
    got = dict(b0=round(float(m.intercept_[0]), 4), w=[round(float(v), 4) for v in m.coef_[0]], n=len(D)); want = {k: SHIP[pos][k] for k in ('b0', 'w', 'n')}
    ok0 &= got == want; print(f"  {pos}: {got} {'MATCH' if got == want else 'MISMATCH, want ' + str(want)}")
if not ok0: sys.exit("STEP 0 failed: stop")

# ---------------- MAIN ----------------
NB = 5000; PCT = 100 / 60          # 1.67th percentile = 98.33rd of the reverse difference (k = 3)
BANDS = [(0, .1), (.1, .25), (.25, .4), (.4, .6), (.6, .75), (.75, .9), (.9, 1.01)]
def loso(D, c):
    p = np.full(len(D), np.nan)
    for S in SEASONS: te = (D.s == S).values; p[te] = fitp(D[~te], D[te], c)
    return p
def walk(D, c):
    p = np.full(len(D), np.nan)
    for S in range(2019, 2026): te = (D.s == S).values; p[te] = fitp(D[(D.s < S).values], D[te], c)
    return p
def gainboot(y, ps, pn, ss, seed=1212):
    e = (ps - y) ** 2 - (pn - y) ** 2; us = np.unique(ss); idx = {u: np.where(ss == u)[0] for u in us}
    rng = np.random.default_rng(seed); bs = []
    for _ in range(NB):
        ii = np.concatenate([idx[u] for u in rng.choice(us, len(us))]); bs.append(e[ii].mean())
    by = {u: e[idx[u]].mean() for u in us}
    return e.mean(), np.array(bs), by
def calib(p, y):
    out = []
    for lo, hi in BANDS:
        t = (p >= lo) & (p < hi)
        if t.sum() >= 15: out.append((f"{int(100*lo)}-{int(100*min(hi, 1))}", t.sum(), 100 * p[t].mean(), 100 * y[t].mean()))
    return out
def ll(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
verdict = {}
for pos in K:
    D = R[R.pos == pos].reset_index(drop=True); y = D.y.values.astype(float); ss = D.s.values
    nsk = np.mean((y.mean() - y) ** 2)
    ps = loso(D, spec(pos, 'ship')); ws = walk(D, spec(pos, 'ship')); wm = ~np.isnan(ws)
    tr, te = D[D.s <= 2021], D[D.s >= 2022]; yte = te.y.values; sp_s = fitp(tr, te, spec(pos, 'ship'))
    cs = {b: (n, s_, d_) for b, n, s_, d_ in calib(ps, y)}
    print(f"\n{pos} (n {len(D)}, starter rate {100*y.mean():.1f}%). Shipped inputs {spec(pos, 'ship')}: held-out skill {100*(1-np.mean((ps-y)**2)/nsk):.1f}%, log loss {ll(ps, y):.4f}")
    print("   shipped calibration (held out): " + "  ".join(f"{b}: said {s_:.0f} did {d_:.0f} (n {n})" for b, (n, s_, d_) in cs.items()))
    for name in ('W1', 'W2', 'W3'):
        c = spec(pos, name); pn = loso(D, c); wn = walk(D, c); sp_n = fitp(tr, te, c)
        g1, bs, by = gainboot(y, ps, pn, ss); lo1 = np.percentile(bs, PCT)
        g2, bs2, by2 = gainboot(y[wm], ws[wm], wn[wm], ss[wm]); nb2 = sum(v > 0 for v in by2.values())
        g3 = np.mean((sp_s - yte) ** 2) - np.mean((sp_n - yte) ** 2)
        cn = calib(pn, y); bad = [b for b, n, s_, d_ in cn if abs(s_ - d_) > 8 and (b not in cs or abs(s_ - d_) > abs(cs[b][1] - cs[b][2]))]
        G = dict(G1=lo1 > 0, G2=(g2 > 0 and nb2 >= 5), G3=g3 > 0, G4=not bad); ok = all(G.values()); verdict[(pos, name)] = ok
        print(f" {name} {c}: G1 gain {g1:+.5f} ({100*g1/nsk:+.2f} skill pts), 1.67th pct {lo1:+.5f}, 90% {np.percentile(bs, 5):+.5f}..{np.percentile(bs, 95):+.5f}, better in {sum(v > 0 for v in by.values())} of 10"
              f" | G2 walk-forward {g2:+.5f} ({100*g2/np.mean((y[wm].mean()-y[wm])**2):+.2f} pts; 1.67th {np.percentile(bs2, PCT):+.5f}), better in {nb2} of 7 | G3 split {g3:+.5f}"
              f" | log loss {ll(pn, y) - ll(ps, y):+.4f} | -> {'PASS' if ok else 'no'} ({', '.join(k for k, v in G.items() if not v) or 'all met'})")
        print("     by season (G1 gain x1000): " + " ".join(f"{u}:{1000*v:+.1f}" for u, v in by.items()))
        print("     calibration (held out): " + "  ".join(f"{b}: said {s_:.0f} did {d_:.0f} (n {n})" for b, n, s_, d_ in cn) + (f"  | off >8 and worse than shipped: {bad}" if bad else ""))
        if name == 'W3':
            m = LogisticRegression(C=1.0).fit(D[c], D.y); print(f"     W3 all-season coefficients {dict(zip(c, np.round(m.coef_[0], 4)))}")
print("\nVERDICT: " + ", ".join(f"{p} {n} {'PASS' if v else 'no'}" for (p, n), v in verdict.items()))
