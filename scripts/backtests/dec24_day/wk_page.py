#!/usr/bin/env python3
"""The numbers the page, METHODS and the README quote for the projection with team context, from one run: the frozen form on team_context.py's inputs (wk_module.py's rows), each season by a fit on earlier ones,
against Sleeper and against the number before it (as the site ran it from Dec 22). usage: SL REPO RAW_DIR LAB_DIR python3 wk_page.py"""
from wk_lib import *
sys.path.insert(0, os.path.join(os.environ["REPO"], "scripts/proj")); import team_context as TC
from wk_confirm import rng_, curve
rng = np.random.default_rng(12); G, F = rows(); A = pd.read_pickle(LAB + "/tc_rows.pkl"); G = G.drop(columns=NEW).merge(A, on=K3, how="left"); G = G[~((G.season == 2026) & (G.week > 15))].reset_index(drop=True); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F
g3 = pd.read_pickle(LAB + "/g3.pkl")[["season", "week", "player_id", "ecr", "ecr_sd"]]; g3["player_id"] = g3.player_id.astype(object); G = G.merge(g3.drop_duplicates(K3), on=K3, how="left"); FE = FN + ["ep", "epgap", "ecr_sd"]; out = []
for S in range(2022, 2027):
    tr, te = G[G.season < S].copy(), G[G.season == S].copy(); tc = tr[tr.season >= 2020]; tr["ep"] = curve(tc, tr); tr["E"] = (tr.inc + .35 * (tr.ep - tr.inc)).fillna(tr.inc); tr["epgap"] = tr.ep - tr.sl; h = te.has_ours > 0
    te["before"] = (te.inc + np.where(h, Fit(tr, FE, base="E")(te.assign(ep=np.nan, epgap=np.nan, ecr_sd=np.nan)), 0)).clip(lower=0); te["now"] = (te.inc + np.where(h, Fit(tr, FN + TC.NEW)(te), 0)).clip(lower=0); out.append(te)
Z = pd.concat(out).reset_index(drop=True); Z.to_pickle(LAB + "/wk_page.pkl")
def pairs(G, a, b):
    R = []
    for (s, w, p), g in G.groupby(["season", "week", "position"]):
        lo, hi = TIER[p]; r = ((g[a] + g[b]) / 2).rank(ascending=False, method="first"); g = g[(r >= lo) & (r <= hi)]; y, X, B = g.ppr.values, g[a].values, g[b].values; i, j = np.triu_indices(len(g), 1); d = y[i] - y[j]; k = d != 0
        R.append((s, w, p, k.sum(), (np.sign(X[i] - X[j]) == np.sign(d))[k].sum(), (np.sign(B[i] - B[j]) == np.sign(d))[k].sum()))
    return pd.DataFrame(R, columns=["s", "w", "p", "n", "a", "b"])
for lab, q in (("2022-2025", Z[Z.season <= 2025]), ("2026 Weeks 1-15", Z[Z.season == 2026]), ("2022-2026", Z)):
    print(f"\n## {lab}: {len(q)} player-games on the field that Sleeper projected above 0; RMSE now {((q.now - q.ppr) ** 2).mean() ** .5:.3f}, before {((q.before - q.ppr) ** 2).mean() ** .5:.3f}, Sleeper {((q.sl - q.ppr) ** 2).mean() ** .5:.3f}")
    for b, n in (("sl", "Sleeper"), ("before", "the number before"), ("inc", "step 1")):
        dv = (q.now - q.ppr) ** 2 - (q[b] - q.ppr) ** 2; lo, hi, _ = rng_(dv, q); T = pairs(q, "now", b); W = T.groupby(["s", "w"])[["n", "a", "b"]].sum().values; v = W[rng.integers(0, len(W), (3000, len(W)))].sum(1); d = 100 * (v[:, 1] - v[:, 2]) / v[:, 0]; t = T[["n", "a", "b"]].sum(); se = dv.groupby(q.season).mean(); ps = T.groupby("s")[["n", "a", "b"]].sum()
        print(f"  against {n}: squared error {dv.mean():+.3f} [{lo:+.3f}, {hi:+.3f}], {(se < 0).sum()} of {len(se)} seasons | close pairs right {100 * t.a / t.n:.1f}% vs {100 * t.b / t.n:.1f}%, {100 * (t.a - t.b) / t.n:+.2f} [{np.percentile(d, 2.5):+.2f}, {np.percentile(d, 97.5):+.2f}], {(ps.a > ps.b).sum()} of {len(ps)} | by position " + " ".join(f"{p} {dv[q.position == p].mean():+.2f} ({100 * g.a.sum() / g.n.sum():.1f} vs {100 * g.b.sum() / g.n.sum():.1f})" for p, g in T.groupby("p")))
