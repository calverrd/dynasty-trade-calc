"""The season-end model written a second time from PLAN.md's words, sharing no code with forms.py or grade.py: own fits, random draws, points read straight from the weekly files.

    python3 recheck.py RAW_DIR      # writes recheck.txt; compares with odds.csv
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = sys.argv[1]; V3 = os.path.join(HERE, "..", "prospects_v3"); rng = np.random.default_rng(2026); out = []
def say(s=""): print(s, flush=True); out.append(s)


def newton(X, y, pen):      # logistic with a ridge on everything but the intercept
    b = np.zeros(X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-X @ b)); step = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + np.diag(pen), X.T @ (p - y) + pen * b); b -= step
        if np.abs(step).max() < 1e-9: break
    return b


class Std:
    def __init__(s, X): s.m, s.s = X.mean(0), X.std(0)
    def __call__(s, X): return np.column_stack([np.ones(len(X)), (X - s.m) / np.where(s.s > 0, s.s, 1)])


def prob(X, y, strength): z = Std(X); b = newton(z(X), y.astype(float), np.r_[0, np.full(X.shape[1], 1 / strength)]); return lambda Q: 1 / (1 + np.exp(-z(Q) @ b))
def line(X, y): z = Std(X); Z = z(X); b = np.linalg.solve(Z.T @ Z + np.diag(np.r_[0, np.ones(X.shape[1])]), Z.T @ y); return lambda Q: z(Q) @ b
def width(m, e): A = np.column_stack([np.ones(len(m)), m]); c = np.linalg.lstsq(A, np.abs(e) * np.sqrt(np.pi / 2), rcond=None)[0]; return lambda q: np.maximum(c[0] + c[1] * q, 1.5)


# seasons from the weekly files
D = pd.read_csv(os.path.join(HERE, "rookies.csv")); D = D[D.yr.between(2011, 2023)].sort_values(["yr", "pick"]).reset_index(drop=True)
w = pd.concat([pd.read_csv(os.path.join(RAW, f"nfl_week_{y}.csv"), usecols=["player_id", "season", "week", "season_type", "fantasy_points_ppr"]) for y in range(2011, 2026)]); w = w[(w.season_type == "REG") & (w.week < 18) & w.player_id.isin(D.gsis)]
s = w.groupby(["player_id", "season"]).fantasy_points_ppr.agg(["size", "sum"]); get = lambda g, y: tuple(s.loc[(g, y)]) if (g, y) in s.index else (0, 0.0)
V = np.array([[(lambda q: q[1] / q[0] if q[0] >= 7 else 0.0)(get(g, y + j)) for j in range(3)] for g, y in zip(D.gsis, D.yr)]); pts = np.array([get(g, y)[1] for g, y in zip(D.gsis, D.yr)]); hit = np.sort(V, 1)[:, 1:].mean(1) >= 14 - 1e-9
k = pd.read_csv(os.path.join(HERE, "weeks.csv")); k = k[k.box.isin(["P", "S", "B"])].groupby(["yr", "pick"]).pts.agg(["size", "var"]); key = list(zip(D.yr, D.pick)); n = np.array([k["size"].get(q, 0) for q in key], float); var = np.array([k["var"].get(q, np.nan) if k["size"].get(q, 0) >= 4 else np.nan for q in key])
# draft-day odds: the live WR form (log of rank + 2, early declare, early breakout; strength 0.2), refit here
L = pd.read_csv(os.path.join(V3, "live_on_b2s.csv")); L = D[["yr", "pick"]].merge(L[L.pos == "WR"], on=["yr", "pick"], how="left"); G = np.column_stack([np.log(L.rk.astype(float) + 2), L.ed.fillna(L.ed.median()), L.bo.fillna(L.bo.median())]).astype(float); yr = D.yr.values
PATHS = 20000; P = np.zeros(len(D))
for c in np.unique(yr):
    tr = yr != c; te = ~tr; pre = np.zeros(len(D)); pre[te] = prob(G[tr], hit[tr], .2)(G[te])
    for j in np.unique(yr[tr]): a = tr & (yr != j); pre[yr == j] = prob(G[a], hit[a], .2)(G[yr == j])
    pre = np.log(np.clip(pre, .001, .999) / (1 - np.clip(pre, .001, .999)))
    # how many games to pull by, and what his draft-day odds say he should score
    q = tr & (n >= 4); A = np.column_stack([np.ones(len(D)), pre]); b = np.linalg.lstsq(A[q] * np.sqrt(n[q])[:, None], pts[q] / n[q] * np.sqrt(n[q]), rcond=None)[0]; r = pts[q] / n[q] - A[q] @ b; v = np.average(var[q], weights=n[q]); pull = v / max(np.average(r ** 2, weights=n[q]) - v * q.sum() / n[q].sum(), .5)
    q = tr & (n > 0); b = np.linalg.lstsq(A[q] * np.sqrt(n[q])[:, None], pts[q] / n[q] * np.sqrt(n[q]), rcond=None)[0]; shown = (pts + pull * np.maximum(A @ b, 0)) / (n + pull)
    X2 = np.column_stack([pre, shown, V[:, 0], V[:, 0] > 0]); X3 = np.column_stack([X2, V[:, 1], V[:, 1] > 0]); g2, g3 = tr & (V[:, 1] > 0), tr & (V[:, 2] > 0)
    p2, p3, m2, m3 = prob(X2[tr], V[tr, 1] > 0, 1), prob(X3[tr], V[tr, 2] > 0, 1), line(X2[g2], V[g2, 1]), line(X3[g3], V[g3, 2]); e2, e3 = V[g2, 1] - m2(X2[g2]), V[g3, 2] - m3(X3[g3]); s2, s3 = width(m2(X2[g2]), e2), width(m3(X3[g3]), e3); u2, u3 = e2 / s2(m2(X2[g2])), e3 / s3(m3(X3[g3]))
    for i in np.where(te)[0]:
        x = np.repeat(X2[i:i + 1], PATHS, 0); a = m2(x[:1])[0]; y2 = np.where(rng.random(PATHS) < p2(x[:1])[0], np.maximum(a + s2(a) * rng.choice(u2, PATHS), .1), 0); x3 = np.column_stack([x, y2, y2 > 0]); a = m3(x3); y3 = np.where(rng.random(PATHS) < p3(x3), np.maximum(a + s3(a) * rng.choice(u3, PATHS), .1), 0)
        P[i] = (np.sort(np.column_stack([np.full(PATHS, V[i, 0]), y2, y3]), 1)[:, 1:].mean(1) >= 14 - 1e-9).mean()
O = pd.read_csv(os.path.join(HERE, "odds.csv")).sort_values(["yr", "pick"]).reset_index(drop=True); a, r = O.new14.values / 100, O.conv14.values / 100; m = O.g1.values >= 2; loss = lambda p: -(np.where(hit, np.log(np.clip(p, .001, .999)), np.log(1 - np.clip(p, .001, .999))))
def area(p): x, y = p[m & hit], p[m & ~hit]; return ((x[:, None] > y).mean() + .5 * (x[:, None] == y).mean())
say(f"second version, written from the plan: {m.sum()} rookies with 2+ games, {int(hit[m].sum())} hits")
say(f"error at 14+: {loss(P)[m].mean():.4f} (first version {loss(a)[m].mean():.4f}), AUC {area(P):.3f} (first {area(a):.3f})")
g = np.abs(P - a) * 100; say(f"odds, second against first: typical gap {np.median(g[m]):.2f} points, largest {g.max():.2f} ({D.name[g.argmax()]} {yr[g.argmax()]}: {100 * P[g.argmax()]:.1f} and {100 * a[g.argmax()]:.1f}); correlation {np.corrcoef(P, a)[0, 1]:.5f}")
d = loss(P) - loss(r); say(f"second version minus the converted live model: {d[m].mean():+.4f}, better in {sum(d[m & (yr == c)].mean() < 0 for c in np.unique(yr))} of 13 classes")
open(os.path.join(HERE, "recheck.txt"), "w").write("\n".join(out) + "\n")
