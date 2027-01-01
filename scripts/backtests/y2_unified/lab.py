"""Rebuilt Year 2-3 model vs the current one (PLAN.md). usage: python3 lab.py FRAME_PKL ROOKIE_Y2_JSON"""
import itertools, json, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")
F = pd.read_pickle(sys.argv[1]); J = json.load(open(sys.argv[2])); POS = ["WR", "RB", "TE", "QB"]
HIT = dict(WR=14, RB=15, TE=12, QB=20); ST = dict(WR=12, RB=12, TE=10, QB=16); C_POS = dict(QB=.03)
FEAT = {"RB": ["pdl", "ppg", "A"], "WR": ["pdl", "U", "A"], "TE": ["lp", "U", "A"], "QB": ["pdl", "ppg", "A"]}   # y2_model.py
sig = lambda z: 1 / (1 + np.exp(-np.clip(z, -30, 30))); lgt = lambda p: np.log(np.clip(p, .002, .998) / (1 - np.clip(p, .002, .998)))
LL = lambda y, p: -(y * np.log(np.clip(p, .001, .999)) + (1 - y) * np.log(1 - np.clip(p, .001, .999)))
def auc(y, p): a, b = p[y == 1], p[y == 0]; return float((a[:, None] > b[None]).mean() + .5 * (a[:, None] == b[None]).mean())
D = F[F.scored & F.done & F.yr.between(2011, 2023) & (F.snapdata | (F.pos != "TE"))].copy(); assert D.yr.max() == 2023
D["pj"] = D.pos.map(POS.index); D["mark"] = D.pos.map(HIT); D["y"] = (D.best >= D.mark).astype(float); D["r"] = D.best / D.mark
D["u"] = np.where(D.pos == "RB", (D.car + 2.5 * D.tgt) / D.k, D.U); D["pr"] = D.ppg / D.mark
D = D.sort_values(["pos", "gid", "k"]).reset_index(drop=True); D["w1"] = 1 / D.groupby("gid").k.transform("size"); D["last"] = D.k == D.groupby("gid").k.transform("max")

# ---- ours, as y2_model.py fits it
def X_(d, c): X = d[c].astype(float).copy(); t = d.t.values; X = np.column_stack([X.values, X.values * t[:, None], t, t * t]); return X
def ours(tr, te, once=False):
    o = np.zeros(len(te))
    for p in POS:
        a, b = tr[tr.pos == p], te[te.pos == p]
        if not len(b): continue
        X, Z = X_(a, FEAT[p]), X_(b, FEAT[p]); mu, sd = X.mean(0), X.std(0) + 1e-9; q = []
        for m in (HIT[p], ST[p]):
            C = .3 if once else C_POS.get(p, .3); q.append(LogisticRegression(C=C, max_iter=4000).fit((X - mu) / sd, (a.best >= m).astype(int), sample_weight=a.w1.values if once else None).predict_proba((Z - mu) / sd)[:, 1])
        o[(te.pos == p).values] = np.minimum(*q)
    return o
# ---- the rebuild
INP = ["pdl", "pr", "u", "A"]; NI = len(INP); RUNG = np.array([.7, .85, 1., 1.15]); TRK = {4, 7, 10, 13}
def feats(tr, te):
    out = []
    for d in (tr, te):
        X = d[INP].astype(float).values.copy()
        for j in range(4): m = d.pj.values == j; b = tr[tr.pj == j][INP].astype(float).values; X[m] = (X[m] - b.mean(0)) / (b.std(0) + 1e-9)
        t = (d.t.values - .6)[:, None]; E = np.hstack([X, X * t]); P = d.pj.values; out.append((np.hstack([E] + [E * (P == j)[:, None] for j in range(4)] + [t * (P == j)[:, None] for j in range(4)]), P))
    return out
def rebuild(tr, te, ls, ldv, w):
    tr = tr[tr.k.isin(TRK) | tr["last"]]; wt = 1 / tr.groupby("gid").k.transform("size").values; (E, P), (Z, Q) = feats(tr, te); n, m = E.shape; ks = [2] if w == 0 else [0, 1, 2, 3]; nr = len(ks)
    C = np.zeros((n * nr, 4 * nr)); Y = np.zeros(n * nr); W = np.zeros(n * nr)
    for a, k in enumerate(ks): i = np.arange(a * n, (a + 1) * n); C[i, P * nr + a] = 1; Y[i] = tr.r.values >= RUNG[k] - 1e-9; W[i] = wt * (1. if k == 2 else w)
    G = np.hstack([np.vstack([E] * nr), C]); L = np.r_[np.full(2 * NI, ls), np.full(8 * NI, ldv), np.full(4, ldv), np.full(4 * nr, .01)]; b = np.zeros(G.shape[1])
    for _ in range(30):
        p = sig(G @ b); st = np.linalg.solve((G * (W * p * (1 - p) + 1e-9)[:, None]).T @ G + np.diag(L), G.T @ (W * (p - Y)) + L * b); b -= st
        if np.abs(st).max() < 1e-5: break
    return sig(Z @ b[:m] + b[m + Q * nr + ks.index(2)])
GRID = list(itertools.product((1., 3., 10.), (3., 10., 30.), (0., .5)))
def pick(tr):
    s = np.zeros(len(GRID)); T = tr[tr.k.isin(TRK) | tr["last"]]
    for c in sorted(tr.yr.unique()):
        a, b = T[T.yr != c], T[T.yr == c]; v = 1 / b.groupby("gid").k.transform("size").values
        for i, g in enumerate(GRID): s[i] += (LL(b.y.values, rebuild(a, b, *g)) * v).sum()
    return GRID[int(np.argmin(s))]
def boot(d, w, yr, a): c = np.unique(yr); S = np.array([[(d * w)[yr == k].sum(), w[yr == k].sum()] for k in c]); i = np.random.default_rng(11).integers(0, len(c), (20000, len(c))); z = S[i, 0].sum(1) / S[i, 1].sum(1); return np.quantile(z, [a, 1 - a])
def show(lab, new, old, d, w, a=.1 / 3 / 2):
    ok = ~np.isnan(d[new].values) & ~np.isnan(d[old].values); d, w = d[ok], w[ok]; y = d.y.values; e = LL(y, d[new].values) - LL(y, d[old].values); lo, hi = boot(e, w, d.yr.values, a); by = pd.Series(e * w).groupby(d.yr.values).sum(); av = lambda v, m=slice(None): (v * w)[m].sum() / w[m].sum()
    print(f"{lab}: {av(LL(y, d[old].values)):.4f} -> {av(LL(y, d[new].values)):.4f}, {av(e):+.4f} [{100 * (1 - 2 * a):.4g}% {lo:+.4f}, {hi:+.4f}], better in {(by < 0).sum()} of {len(by)} | " + "  ".join(f"{p} {av(e, (d.pos == p).values):+.4f}" for p in POS))
if __name__ == "__main__":
    for c in ("o", "S", "Y", "wo", "wS", "wY"): D[c] = np.nan
    ch = []
    for c in range(2011, 2024):
        te = (D.yr == c).values; tr = D[~te]; D.loc[te, "o"] = ours(tr, D[te]); D.loc[te, "S"] = ours(tr, D[te], True); g = pick(tr); ch.append(str(g)); D.loc[te, "Y"] = rebuild(tr, D[te], *g)
    now = {x["gid"]: x["now"] for p in POS for x in J["pos"][p]["players"]}; L = D[D["last"]]; v = L.gid.map(now); gap = (100 * L.o - v).abs()
    print(f"ours reproduced: {len(L)} players, largest gap to the live file {gap.max():.2f} points, median {gap.median():.3f}")
    print("settings by held-out class:", pd.Series(ch).value_counts().to_dict())
    for c in range(2016, 2024): te = (D.yr == c).values; tr = D[D.yr < c]; D.loc[te, "wo"] = ours(tr, D[te]); D.loc[te, "wS"] = ours(tr, D[te], True); D.loc[te, "wY"] = rebuild(tr, D[te], *pick(tr))
    D["M"] = sig((lgt(D.Y) + lgt(D.o)) / 2); D["wM"] = sig((lgt(D.wY) + lgt(D.wo)) / 2); L = D[D["last"]]
    print(f"\nPopulation: classes 2011-2023, {len(L)} players, {int(L.y.sum())} hits ({', '.join(f'{p} {int((L.pos == p).sum())}/{int(L[L.pos == p].y.sum())}' for p in POS)}), {len(D)} player-weeks. Log loss, ours -> challenger")
    for n in "SYM":
        print(); show(f"{n} every week", n, "o", D, D.w1.values); show(f"{n} season end", n, "o", L, np.ones(len(L))); show(f"{n} walk-forward 2016-23, every week", "w" + n, "wo", D, D.w1.values)
    print("\nSeason end by position: AUC / slope"); y = L.y.values
    for n in ("o", "S", "Y", "M"):
        print(f"  {n}: " + "  ".join(f"{p} {auc(g.y.values, g[n].values):.3f} / {LogisticRegression(C=1e6).fit(lgt(g[n].values)[:, None], g.y.astype(int)).coef_[0][0]:.2f}" for p, g in L.groupby("pos")))
        print("     said/did " + "; ".join(f"{int(a*100)}-{int(b*100)}% {L[n][m].mean():.0%}/{L.y[m].mean():.0%} (n {m.sum()})" for a, b in ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, 1.01)) for m in [L[n].between(a, b, inclusive="left")]))
    pd.to_pickle(D[["pos", "yr", "n", "gid", "k", "y", "best", "o", "S", "Y", "M", "w1", "last"]], "/home/claude/work/y2u.pkl")
