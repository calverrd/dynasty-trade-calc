"""Should anything in the older (v2) forecast be fed only the games with a touch, the kind its fit and the finish-odds table had? (Dec 22, after a review listed that as a bug fix.) No plan was filed for this one:
it checks a change already made on the branch (the finish-odds lookup), and its answer put the live page's behaviour back.
  1. the forecast itself: v2 on every game he was on the field for (the live page) against v2 on games with a touch or points, graded on PPR a game over his next 1-4 games;
  2. the finish odds (data/finish-ranges.json): the same two lookups on seasons neither the formula nor the table saw (2013-2015, whose files have the no-touch games as 2026's has), and on 2026 with
     Weeks 4-11 graded through Week 15. "Finished" counted both ways: on every game in the file, and on games with a touch.
usage: LAB_DIR=... python3 finish_lookup.py"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); LAB = os.environ.get("LAB_DIR", os.path.expanduser("~/dec22_lab"))
sys.path[:0] = [os.path.dirname(HERE), os.path.join(REPO, "scripts", "report")]; sys.argv = ["x", REPO]
import numpy as np, pandas as pd
from stamp import stamp
import build_ranges as B
print(stamp(__file__))

print("\n1. the older forecast, miss on his next 1-4 games")
A = pd.read_pickle(LAB + "/role_new.pkl").sort_values(["player_id", "season", "week"]).reset_index(drop=True); IN = ["snpp", "rsh", "tsh", "aysh", "ppr"]
T, X, POS, out = ((A.targets + A.carries > 0) | (A.ppr != 0)).values, A[IN].values, A.position.values, np.full(len(A), np.nan)
for ix in A.groupby(["player_id", "season"], sort=False).indices.values():
    v1, v2, hist = B.V1[POS[ix[0]]], B.V2[POS[ix[0]]], []
    for i in ix:
        if T[i]: hist.append(X[i])
        if hist: h = np.array(hist); f = lambda q: v1["b0"] + q.mean(0) @ np.array(v1["w"]); out[i] = max(0, v2["c"] + v2["a"] * f(h[-4:]) + v2["b"] * f(h))
A["touch_only"] = out; Q = A[(A.nf >= 1) & A.touch_only.notna()]
for lab, m in (("2016-2025", Q.season.between(2016, 2025)), ("2026", Q.season == 2026)):
    for p, g in Q[m].groupby("position"):
        s = lambda c: f"miss {np.average(np.abs(g[c] - g.nxt), weights=g.nf):.3f}, bias {np.average(g[c] - g.nxt, weights=g.nf):+.2f}"
        print(f"   {lab:9s} {p} {len(g):6d} forecasts | every game: {s('live')} | touch games only: {s('touch_only')}")

print("\n2. the finish odds")
FR = json.load(open(REPO + "/data/finish-ranges.json")); touch = lambda r: (r["tgt"] + r["car"] + r["att"] > 0) or r["pp"] != 0; rng = np.random.default_rng(1)
def look(pos, b, f):
    t = FR["pos"][pos][b]; return np.array(t["p"][max(0, min(round((f - t["lo"]) / FR["step"]), len(t["p"]) - 1))]) / 100
def run(y, Ws, LW, through):
    d, P, tcar, tw = B.season_rows(REPO, y); rows = []; tier = lambda k: 5 if k is None else 0 if k <= 6 else 1 if k <= 12 else 2 if k <= 24 else 3 if k <= 36 else 4
    for W in Ws:
        need = max(2, math.ceil((through - W) / 2)); fin = []
        for keep in (lambda r: True, touch):
            ros = {i: (pos, np.mean([r["pp"] for r in a])) for i, pos, rs in P for a in [[r for r in rs if W < r["w"] <= through and keep(r)]] if len(a) >= need}; rk = {}
            for pos in ("RB", "WR", "TE"):
                for k, (i, _) in enumerate(sorted([(i, v[1]) for i, v in ros.items() if v[0] == pos], key=lambda t: -t[1])): rk[i] = k + 1
            fin.append(rk)
        for i, pos, rs in P:
            g = [r for r in rs if r["w"] <= W]; q = [r for r in g if touch(r)]
            if len(g) < 3 or not q or g[-1]["w"] not in sorted(w for w in tw[g[-1]["tm"]] if w <= W)[-2:]: continue
            b = B.band(LW - W); rows.append((f"{y}{i}", look(pos, b, max(0, B.forecast(pos, g, tcar))), look(pos, b, max(0, B.forecast(pos, q, tcar))), tier(fin[0].get(i)), tier(fin[1].get(i))))
    return rows
def show(lab, R):
    E, F = np.array([r[1] for r in R]), np.array([r[2] for r in R]); moved = np.abs(E - F).sum(1) > 0; u, inv = np.unique([r[0] for r in R], return_inverse=True)
    for nm, k in (("every game", 3), ("touch games", 4)):
        Y = np.eye(6)[[r[k] for r in R]]; be, bf = ((E - Y) ** 2).sum(1), ((F - Y) ** 2).sum(1); s, n = np.bincount(inv, bf - be), np.bincount(inv); ix = rng.integers(0, len(u), (3000, len(u))); d = s[ix].sum(1) / n[ix].sum(1)
        t = lambda M: 100 * M[moved][:, :3].sum(1).mean(); h = lambda M: 100 * M[moved][:, 5].mean()
        print(f"   {lab:9s} finish counted on {nm:11s} n {len(R):6d} | Brier {be.mean():.4f} (every game) {bf.mean():.4f} (touch only), {(bf - be).mean():+.4f} [{np.percentile(d, 2.5):+.4f}, {np.percentile(d, 97.5):+.4f}]"
              f" | rows whose odds move, {moved.sum()}: top 24 said {t(E):.1f}% / {t(F):.1f}%, did {t(Y):.1f}%; missed half said {h(E):.0f}% / {h(F):.0f}%, did {h(Y):.0f}%")
show("2013-2015", [r for y in (2013, 2014, 2015) for r in run(y, range(4, 16), 17, 17)]); show("2026", run(2026, range(4, 12), 18, 15))
