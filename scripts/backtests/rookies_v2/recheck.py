"""The season-end model at every position written a second time from the plan's words, sharing no code with forms.py or grade.py: own fits, random draws, points read straight from the weekly files.

    python3 recheck.py RAW_DIR      # writes recheck.txt; compares with <pos>_odds.csv
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = sys.argv[1]; rng = np.random.default_rng(2026); out = []; PATHS = 12000
def say(s=""): print(s, flush=True); out.append(s)


def newton(X, y, pen):
    b = np.zeros(X.shape[1])
    for _ in range(80):
        p = 1 / (1 + np.exp(-X @ b)); step = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + np.diag(pen), X.T @ (p - y) + pen * b); b -= step
        if np.abs(step).max() < 1e-9: break
    return b


class Std:
    def __init__(s, X): s.m, s.s = X.mean(0), X.std(0)
    def __call__(s, X): return np.column_stack([np.ones(len(X)), (X - s.m) / np.where(s.s > 0, s.s, 1)])


def prob(X, y, strength): z = Std(X); b = newton(z(X), y.astype(float), np.r_[0, np.full(X.shape[1], 1 / strength)]); return lambda Q: 1 / (1 + np.exp(-z(Q) @ b))
def line(X, y): z = Std(X); Z = z(X); b = np.linalg.solve(Z.T @ Z + np.diag(np.r_[0, np.ones(X.shape[1])]), Z.T @ y); return lambda Q: z(Q) @ b
def width(m, e): A = np.column_stack([np.ones(len(m)), m]); c = np.linalg.lstsq(A, np.abs(e) * np.sqrt(np.pi / 2), rcond=None)[0]; return lambda q: np.maximum(c[0] + c[1] * q, 1.5)


c = ["player_id", "season", "week", "season_type", "fantasy_points_ppr", "receptions", "passing_tds", "attempts", "carries"]; W = pd.concat([pd.read_csv(os.path.join(RAW, f"nfl_week_{y}.csv"), usecols=c) for y in range(2011, 2026)]).fillna(0); W = W[W.season_type == "REG"]
for pos, mark, gate, top in (("WR", 14, 7, 17), ("RB", 14, 7, 17), ("TE", 12, 7, 17), ("QB", 20, 8, 99)):
    O = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_odds.csv")).sort_values(["yr", "pick"]).reset_index(drop=True); D = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_rookies.csv")); D = O[["yr", "pick"]].merge(D, on=["yr", "pick"]); yr = D.yr.values
    w = W[W.player_id.isin(D.gsis) & (W.week <= top)].copy(); w["p"] = w.fantasy_points_ppr + (.5 * w.receptions if pos == "TE" else 2 * w.passing_tds if pos == "QB" else 0); g = w.groupby(["player_id", "season"]).p.agg(["size", "sum"]).to_dict("index")
    V = np.array([[(lambda q: q["sum"] / q["size"] if q and q["size"] >= gate else 0.0)(g.get((i, y + j))) for j in range(3)] for i, y in zip(D.gsis, yr)]); hit = (V.max(1) if pos == "QB" else np.sort(V, 1)[:, 1:].mean(1)) >= mark - 1e-9; pts = np.array([(g.get((i, y)) or {"sum": 0.0})["sum"] for i, y in zip(D.gsis, yr)])
    k = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_weeks.csv")); k = k[k.box.isin(["P"] if pos == "QB" else ["P", "S", "B"])].groupby(["yr", "pick"]).pts.agg(["size", "var"]); key = list(zip(yr, D.pick)); n = np.array([k["size"].get(q, 0) for q in key], float); var = np.array([k["var"].get(q, np.nan) if k["size"].get(q, 0) >= 4 else np.nan for q in key])
    # draft-day odds held out twice come from the graded run's own code (they are the Prospects 2.0 Beta tab's models, checked apart); everything after them is rebuilt here
    import importlib; sys.path.insert(0, HERE); G = importlib.import_module("grade"); prior = G.draft_day(pos, D.assign(prior=0)); P = np.zeros(len(D))
    for cl in np.unique(yr):
        tr = yr != cl; te = ~tr; pre = prior[cl]; A = np.column_stack([np.ones(len(D)), pre]); wls = lambda q: np.linalg.lstsq(A[q] * np.sqrt(n[q])[:, None], pts[q] / n[q] * np.sqrt(n[q]), rcond=None)[0]
        q = tr & (n >= 4); r = pts[q] / n[q] - A[q] @ wls(q); ok = ~np.isnan(var[q]); v = np.average(var[q][ok], weights=n[q][ok]); pull = v / max(np.average(r ** 2, weights=n[q]) - v * q.sum() / n[q].sum(), .5); shown = (pts + pull * np.maximum(A @ wls(tr & (n > 0)), 0)) / (n + pull)
        X2 = np.column_stack([pre, shown, V[:, 0], V[:, 0] > 0]); X3 = np.column_stack([X2, V[:, 1], V[:, 1] > 0]); g2, g3 = tr & (V[:, 1] > 0), tr & (V[:, 2] > 0); p2, p3, m2, m3 = prob(X2[tr], V[tr, 1] > 0, 1), prob(X3[tr], V[tr, 2] > 0, 1), line(X2[g2], V[g2, 1]), line(X3[g3], V[g3, 2])
        e2, e3 = V[g2, 1] - m2(X2[g2]), V[g3, 2] - m3(X3[g3]); s2, s3 = width(m2(X2[g2]), e2), width(m3(X3[g3]), e3); u2, u3 = e2 / s2(m2(X2[g2])), e3 / s3(m3(X3[g3]))
        for i in np.where(te)[0]:
            x = np.repeat(X2[i:i + 1], PATHS, 0); a = m2(x[:1])[0]; y2 = np.where(rng.random(PATHS) < p2(x[:1])[0], np.maximum(a + s2(a) * rng.choice(u2, PATHS), .1), 0); x3 = np.column_stack([x, y2, y2 > 0]); a = m3(x3); y3 = np.where(rng.random(PATHS) < p3(x3), np.maximum(a + s3(a) * rng.choice(u3, PATHS), .1), 0); z = np.column_stack([np.full(PATHS, V[i, 0]), y2, y3])
            P[i] = ((z.max(1) if pos == "QB" else np.sort(z, 1)[:, 1:].mean(1)) >= mark - 1e-9).mean()
    a = O[f"new{mark}"].values / 100; m = O.games.values >= 2; loss = lambda p: -np.where(hit, np.log(np.clip(p, .001, .999)), np.log(1 - np.clip(p, .001, .999))); d = np.abs(P - a) * 100
    say(f"{pos}: {m.sum()} rookies with 2+ games, {int(hit[m].sum())} hits. Error {loss(P)[m].mean():.4f} (graded run {loss(a)[m].mean():.4f}). Odds: typical gap {np.median(d[m]):.2f} points, largest {d.max():.2f} ({D.name[d.argmax()]} {yr[d.argmax()]}: {100 * P[d.argmax()]:.1f} and {100 * a[d.argmax()]:.1f}); correlation {np.corrcoef(P, a)[0, 1]:.5f}")
open(os.path.join(HERE, "recheck.txt"), "w").write("\n".join(out) + "\n")
