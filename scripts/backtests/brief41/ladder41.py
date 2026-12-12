"""Fable brief 41, part 2c (1): Profile Buckets / rookie tabs "Projected best season" (the ladder for WR / RB, 15 nearest
neighbours for TE). The page says: backtested Nov 2026, walk-forward 2019-23: best MAE / RMSE for WR and RB, middle-half
coverage 49-54%. No script is in the repo. This rebuilds the test from the rookie pages' DATA with the page's own maths
(bucket-explorer.html ladderLogit / ladderAt / ladderBest and the 15-NN in typBestCmp).
Walk-forward: a test class Y is predicted from classes <= Y - 3 (their best Years 1-3 season is known by then).
Usage: python3 ladder41.py REPO"""
import sys, json, re, math, numpy as np
ROOT = sys.argv[1]; TS = [2 + i * 0.5 for i in range(57)]
def data(page): return json.loads(re.search(r"const DATA = (\[.*?\]);\n", open(f"{ROOT}/{page}").read(), re.S).group(1))
def logit_fit(Z, y):
    X = np.column_stack([np.ones(len(Z)), Z]); w = np.zeros(3)
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ w)); W = p * (1 - p) + 1e-9
        H = (X * W[:, None]).T @ X + 1e-3 * np.eye(3); g = X.T @ (p - y) + 1e-3 * w; w = w - np.linalg.solve(H, g)
    return w
def ladder_at(ws, z, q):
    prev = math.inf; P = []
    for m in ws:
        v = m if not isinstance(m, np.ndarray) else 1 / (1 + math.exp(-(m[0] + m[1] * z[0] + m[2] * z[1]))); prev = min(prev, v); P.append(prev)
    j = max([i for i, v in enumerate(P) if v >= q], default=-1)
    if j < 0: return TS[0]
    return TS[j] + (P[j] - q) / (P[j] - P[j + 1]) * 0.5 if (j + 1 < len(P) and P[j] != P[j + 1]) else TS[j]
def pctl(a, q): s = sorted(a); i = (len(s) - 1) * q; lo = int(math.floor(i)); return s[lo] + (s[min(lo + 1, len(s) - 1)] - s[lo]) * (i - lo)
def ladder(pool, te, uk):
    raw = np.array([[x[uk], math.log(x["pk"] or 300)] for x in pool]); mu, sd = raw.mean(0), raw.std(0) + 1e-9; Z = (raw - mu) / sd; b = np.array([x["b3"] or 0 for x in pool])
    ws = []
    for t in TS:
        y = (b >= t).astype(float); ws.append(logit_fit(Z, y) if 0 < y.sum() < len(y) else float(y.mean()))
    res = [b[i] - ladder_at(ws, Z[i], 0.5) for i in range(len(pool))]; r25, r75 = pctl(res, 0.25), pctl(res, 0.75)
    out = []
    for x in te:
        z = ((x[uk] - mu[0]) / sd[0], (math.log(x["pk"] or 300) - mu[1]) / sd[1]); med = max(0, ladder_at(ws, z, 0.5)); out.append((med, max(0, med + r25), med + r75))
    return out
def knn(pool, te, uk):
    u = np.array([x[uk] for x in pool]); lp = np.array([math.log(x["pk"] or 300) for x in pool]); b = np.array([x["b3"] or 0 for x in pool]); su, sl = u.std() or 1, lp.std() or 1
    out = []
    for x in te:
        dd = np.hypot((u - x[uk]) / su, (lp - math.log(x["pk"] or 300)) / sl); nb = np.sort(b[np.argsort(dd)[:15]]); qf = lambda f: nb[min(len(nb) - 1, int(math.floor(f * (len(nb) - 1) + 0.5)))]
        out.append((qf(0.5), qf(0.25), qf(0.75)))
    return out
print("PROJECTED BEST SEASON (best of Years 1-3, PPG), walk-forward: test classes 2019-2023, each from classes <= Y - 3")
for pos, page in (("WR", "rookie-wr-tracker.html"), ("RB", "rookie-rb-tracker.html"), ("TE", "rookie-te-tracker.html")):
    D = data(page)
    for uk, gk, lab in (("u", "g", "Games 1-4"), ("u8", "g8", "Games 1-8")):
        ok = lambda x: x["tier"] != "tbd" and x.get(uk) is not None and (x.get(gk) or 0) >= 2 and x.get("b3") is not None
        res = {"ladder": [], "15-NN": [], "class median": []}; ns = []
        for Y in range(2019, 2024):
            pool = [x for x in D if x["yr"] <= Y - 3 and ok(x)]; te = [x for x in D if x["yr"] == Y and ok(x)]
            if len(pool) < 30 or not te: ns.append((Y, len(pool), len(te), "skipped: under 30 past players")); continue
            ns.append((Y, len(pool), len(te), "")); truth = [x["b3"] or 0 for x in te]; med = float(np.median([x["b3"] or 0 for x in pool])); q25, q75 = pctl([x["b3"] or 0 for x in pool], 0.25), pctl([x["b3"] or 0 for x in pool], 0.75)
            for nm, pr in (("ladder", ladder(pool, te, uk)), ("15-NN", knn(pool, te, uk)), ("class median", [(med, q25, q75)] * len(te))):
                res[nm] += [(t, m, lo, hi) for t, (m, lo, hi) in zip(truth, pr)]
        n = len(res["ladder"])
        if not n: print(f"  {pos} {lab}: no class could be tested ({ns})"); continue
        line = []
        for nm, r in res.items():
            a = np.array(r); line.append(f"{nm}: MAE {np.abs(a[:, 0] - a[:, 1]).mean():.2f}, RMSE {np.sqrt(((a[:, 0] - a[:, 1]) ** 2).mean()):.2f}, middle half holds {100 * ((a[:, 0] >= a[:, 2]) & (a[:, 0] <= a[:, 3])).mean():.0f}%")
        print(f"  {pos} {lab}: {n} rookies; classes tested {[y for y, p, t, s in ns if not s]} (past players {[p for y, p, t, s in ns if not s]}){'; ' + str([(y, s) for y, p, t, s in ns if s]) if any(s for *_, s in ns) else ''}\n      " + " | ".join(line))
