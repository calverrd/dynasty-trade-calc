"""Kicker lab: Blocks A, B, D (k_drive_stall/PLAN.md rev 2; PLAN2.md). usage: python3 kick_lab.py REPO GAMES_CSV KICK_DIR"""
import json, os, shutil, sys, tempfile, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr
warnings.filterwarnings("ignore")
REPO, GC, KD = sys.argv[1:4]; TMP = tempfile.mkdtemp(); os.makedirs(TMP + "/stats"); sys.argv = ["x", TMP, TMP]; sys.path.insert(0, REPO + "/scripts/proj")
import kdst_log as KL  # noqa: E402
fx = lambda t: KL.tk(t); G = pd.read_csv(GC, low_memory=False); G = G[(G.game_type == "REG") & G.season.between(1999, 2025)]
CO = {**{(r.season, r.week, fx(r.home_team)): r.home_coach for r in G.itertuples()}, **{(r.season, r.week, fx(r.away_team)): r.away_coach for r in G.itertuples()}}
T = pd.read_pickle(KD + "/kick_team.pkl"); T["tm"], T["opp"] = T.posteam.map(fx), T.defteam.map(fx); KK = pd.read_pickle(KD + "/kick_kicker.pkl"); KK["tm"] = KK.posteam.map(fx); n = lambda v: None if pd.isna(v) else float(v)
ld, cc = KL.load_stats, {}; KL.load_stats = lambda y, with_players=False: cc.setdefault((y, with_players), ld(y, with_players))
R = []; BD = ["b0", "b40", "b50"]
for y in range(1999, 2026):
    shutil.copy(f"{REPO}/data/stats/{y}.json", TMP + "/stats/"); g = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    json.dump(dict(g=[[int(r.week), fx(r.home_team), fx(r.away_team), n(r.spread_line), n(r.total_line), r.roof if isinstance(r.roof, str) else None, None, None] for r in g.itertuples()]), open(TMP + "/lines.json", "w"))
    Kr, _ = KL.load_stats(y); by, lgi = KL.lines_index(json.load(open(TMP + "/lines.json"))); pts = {}
    for r in Kr: pts[(r["w"], r["tm"])] = pts.get((r["w"], r["tm"]), 0.) + KL.k_points(r)
    ty, ky = T[T.season == y], KK[KK.season == y]
    for w in range(3, 19):
        o = KL.ours(y, w); hist = [(t, v) for (a, t), v in pts.items() if a < w]
        if not o or not hist: continue
        P = pd.DataFrame(hist, columns=["t", "v"]); lgK = np.mean([KL.k_points(r) for r in Kr if r["w"] < w]); s = lgK / 7.81; kr = {}
        for r in Kr:
            if r["w"] < w: kr.setdefault(r["tm"], []).append(KL.k_points(r))
        h = ty[ty.week < w]; L = h[["go", "go_n", "stall", "rz_n", "a_xp", "m_xp"] + ["a_" + b for b in BD] + ["m_" + b for b in BD]].sum(); me, op = h.groupby("tm")[["go", "go_n", "stall", "rz_n"]].sum(), h.groupby("opp")[["stall", "rz_n"]].sum(); kq = ky[ky.week < w].groupby(["tm", "kicker_player_id"])["size"].sum(); act = ty[ty.week == w].set_index("tm")
        for t, v in o.items():
            ln = by.get((t, w))
            if v[0] is None or v[2] != "line" or (w, t) not in pts: continue
            e = dict(season=y, week=w, tm=t, opp=ln["o"], live=v[0], act=pts[(w, t)], lgK=lgK, s=s, own=(sum(kr[t]) + 8 * lgK) / (len(kr[t]) + 8) - lgK, imp=s * (ln["imp"] - lgi), dome=s * float(ln["dome"]), coach=CO.get((y, w, t)), kid=kq[t].idxmax() if t in kq.index.get_level_values(0) else None, nopbp=float(t not in act.index))
            e.update(lgo=L.go / max(L.go_n, 1), lst=L.stall / max(L.rz_n, 1), xpr=L.m_xp / max(L.a_xp, 1), **{"r_" + b: L["m_" + b] / max(L["a_" + b], 1) for b in BD})
            e.update(zip(("go", "go_n", "st", "st_n"), me.loc[t] if t in me.index else (0, 0, 0, 0))); e.update(zip(("dt", "dt_n"), op.loc[ln["o"]] if ln["o"] in op.index else (0, 0)))
            if t in act.index: e.update({c: act.loc[t, c] for c in ["a_xp"] + ["a_" + b for b in BD]})
            R.append(e)
    os.remove(f"{TMP}/stats/{y}.json")
R = pd.DataFrame(R); par = np.abs(R.lgK + .396 * R.own + .155 * R.imp + .573 * R.dome - .28 * R.s - R.live).max(); print(f"rows {len(R)} kicker team-weeks 1999-2025 | live number rebuilt, largest gap {par:.3f} | rows with no play-by-play {int(R.nopbp.sum())}"); assert par < .02
# ---- shrink weights W: chance variance / true spread, method of moments around each season's league rate
def mom(k, m, lg): r = k / m; pq = (lg * (1 - lg)).mean(); tau = np.average((r - lg) ** 2 - lg * (1 - lg) / m, weights=m); return pq / tau if tau > 0 else np.inf
def seas(who, a, b):
    z = T.groupby(["season", who])[[a, b]].sum().reset_index(); z = z[z[b] > 0]; z["lg"] = z.season.map(z.groupby("season")[a].sum() / z.groupby("season")[b].sum()); return z.rename(columns={who: "tm"})
Z = dict(go=seas("tm", "go", "go_n"), st=seas("tm", "stall", "rz_n"), dt=seas("opp", "stall", "rz_n")); CN = dict(go=("go", "go_n"), st=("stall", "rz_n"), dt=("stall", "rz_n")); LC = {}
for (y, w, t), c in sorted(CO.items()): LC[(y, t)] = c
CR = KK[KK.b != "xp"].groupby(["season", "kicker_player_id", "b"])[["size", "sum"]].sum().reset_index(); CR["lg"] = [m for m in CR.groupby(["season", "b"])["sum"].transform("sum") / CR.groupby(["season", "b"])["size"].transform("sum")]
wk = {}
for r in KK[KK.b != "xp"].itertuples(): wk.setdefault((r.kicker_player_id, r.b), []).append((r.season, r.week, r.size, r.sum))
rate = CR.drop_duplicates(["season", "b"]).set_index(["season", "b"]).lg.to_dict()
def feats(y):
    """Shrunk gaps for every row up to season y, W from the seasons before y."""
    W = {q: mom(z[z.season < y][CN[q][0]], z[z.season < y][CN[q][1]], z[z.season < y].lg) for q, z in Z.items()}; D = R[R.season <= y].copy()
    for q, lg in (("go", "lgo"), ("st", "lst"), ("dt", "lst")):
        z = Z[q]; a, b = CN[q]; pg = {(s, t): ((k - m * l) / (m + W[q]) if np.isfinite(W[q]) else 0.) for s, t, k, m, l in zip(z.season, z.tm, z[a], z[b], z.lg)}; who = D.tm if q != "dt" else D.opp
        pr = np.array([pg.get((s - 1, t), 0.) if (q == "dt" and LC.get((s - 1, t)) == LC.get((s, t))) or (q != "dt" and LC.get((s - 1, t)) == c) else 0. for s, t, c in zip(D.season, who, D.coach)])
        D["g_" + q] = D.s * ((D[q] - D[q + "_n"] * D[lg] + W[q] * pr) / (D[q + "_n"] + W[q]) if np.isfinite(W[q]) else pr)
    WB = {}
    for b in BD:
        c = CR[(CR.season < y) & (CR.b == b)]; c = c.assign(e=c["size"] * c.lg, v=c["size"] * c.lg * (1 - c.lg)).groupby("kicker_player_id")[["size", "sum", "e", "v"]].sum(); g = (c["sum"] - c.e) / c["size"]; tau = np.average(g ** 2 - c.v / c["size"] ** 2, weights=c["size"]); WB[b] = (c.v.sum() / c["size"].sum()) / tau if tau > 0 else np.inf
    return D, W, WB
def mk(row, b, W):
    k = m = e = 0
    for s, w, a, c in wk.get((row.kid, b), []):
        if s < row.season or (s == row.season and w < row.week): m += a; k += c; e += a * rate[(s, b)]
    return np.clip(getattr(row, "r_" + b) + ((k - e) / (m + W) if m and np.isfinite(W) else 0.), .02, .995)
I0 = ["own", "imp", "dome", "s"]; M = {"inc": I0, "A": I0 + ["g_go"], "B": I0 + ["g_st", "g_dt"]}; out, co, Ws = [], [], []
for y in range(2002, 2026):
    D, W, WB = feats(y); a, b = D[D.season < y], D[D.season == y].copy(); Ws.append([W["go"], W["st"], W["dt"], *WB.values()])
    for k, c in M.items(): be = np.linalg.lstsq(a[c].values, (a.act - a.lgK).values, rcond=None)[0]; b[k] = b.lgK + b[c].values @ be; co.append((y, k, *be[4:])) if k != "inc" else None
    X = lambda d: np.c_[np.ones(len(d)), d[I0].values]; ok = a.nopbp == 0; q = {c: np.maximum(0, X(b) @ np.linalg.lstsq(X(a[ok]), a.loc[ok, c].astype(float).values, rcond=None)[0]) for c in ["a_xp"] + ["a_" + z for z in BD]}; d = q["a_xp"] * (2 * b.xpr.values - 1)
    for z, v in zip(BD, (3, 4, 5)): p = np.array([mk(r, z, WB[z]) for r in b.itertuples()]); d = d + q["a_" + z] * (p * v - (1 - p))
    b["D"] = d; out.append(b)
S = pd.concat(out)
def pairs(g, c): a, p = g.act.values, g[c].values; i, j = np.triu_indices(len(g), 1); da, dp = a[i] - a[j], p[i] - p[j]; k = (da != 0) & (np.abs(dp) > 1e-9); return ((da * dp)[k] > 0).sum(), k.sum()
def show(lab, d, new, ref, a=10 / 6):
    W = np.array([(s, *pairs(g, new), *pairs(g, ref)) for (s, _), g in d.groupby(["season", "week"])], float); f = lambda z: 100 * (z[..., 1].sum(-1) / z[..., 2].sum(-1) - z[..., 3].sum(-1) / z[..., 4].sum(-1)); i = np.random.default_rng(5).integers(0, len(W), (3000, len(W))); lo, hi = np.percentile(f(W[i]), [a, 100 - a]); per = {int(s): f(W[W[:, 0] == s]) for s in np.unique(W[:, 0])}; m = lambda c: d[c] - d[c].mean() + d[ref].mean() - d.act
    w = sum(v > 0 for v in per.values()); e1 = [v > 0 for s, v in per.items() if s <= 2017]; e2 = [v > 0 for s, v in per.items() if s > 2017]; bias = (d[new].mean() - d.act.mean(), d[ref].mean() - d.act.mean()); g = m(new).abs().mean() <= m(ref).abs().mean() and (m(new) ** 2).mean() <= (m(ref) ** 2).mean() and abs(bias[0] - bias[1]) <= .05; ok = lo > 0 and w >= 16 and np.mean(e1) >= .5 and np.mean(e2) >= .5 and g
    tp = lambda c, k: d.sort_values(c, ascending=False).groupby(["season", "week"]).head(k).act.mean()
    print(f"{lab}: pairs right {100*W[:,3].sum()/W[:,4].sum():.2f}% -> {100*W[:,1].sum()/W[:,2].sum():.2f}% ({f(W):+.2f} [96.7% {lo:+.2f}, {hi:+.2f}]), better in {w} of {len(per)} ({sum(e1)}/{len(e1)} to 2017, {sum(e2)}/{len(e2)} since) | miss {m(ref).abs().mean():.4f} -> {m(new).abs().mean():.4f}, squared {(m(ref)**2).mean():.3f} -> {(m(new)**2).mean():.3f} | bias {bias[1]:+.3f} -> {bias[0]:+.3f} | top 5 {tp(ref,5):.2f} -> {tp(new,5):.2f}, top 10 {tp(ref,10):.2f} -> {tp(new,10):.2f}  {'PASS' if ok else 'no'}"); return ok
print("\nScored 2002-2025,", len(S), "rows; incumbent = the live form refit on earlier seasons. W, first / middle / last fold (go rate, stall off, stall def, under 40, 40-49, 50+):", [np.round(Ws[i], 0).tolist() for i in (0, 12, 23)])
pa = show("A fourth-down go rate", S, "A", "inc"); show("B red-zone stalls", S, "B", "inc"); show("D attempts x make rate", S, "D", "inc"); print("  (report)"); show("  live weights vs refit", S, "live", "inc"); N = S[S.season >= 2022]; [show(f"  {k}, 2022-25 only", N, k, "inc") for k in "ABD"]
print("coefficients by season:", {k: [(y, *np.round(v, 2)) for y, kk, *v in co if kk == k][::6] for k in "AB"}); S.to_pickle(KD + "/kick_scored.pkl"); shutil.rmtree(TMP)
