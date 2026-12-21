"""Kickers and defenses, new approaches (PLAN.md). usage: python3 lab.py REPO GAMES_CSV"""
import glob, json, os, shutil, sys, tempfile, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LinearRegression, PoissonRegressor
warnings.filterwarnings("ignore")
REPO, GC = sys.argv[1:3]; TMP = tempfile.mkdtemp(); os.makedirs(TMP + "/stats"); sys.argv = ["x", TMP, TMP]; sys.path.insert(0, REPO + "/scripts/proj")
import kdst_log as KL  # noqa: E402  (the live model)
G = pd.read_csv(GC, low_memory=False); G = G[(G.game_type == "REG") & G.season.between(1999, 2025)]; load, cache = KL.load_stats, {}
KL.load_stats = lambda y, with_players=False: cache.setdefault((y, with_players), load(y, with_players))
n = lambda v: None if pd.isna(v) else float(v); K_, D_ = [], []
for y in range(1999, 2026):
    shutil.copy(f"{REPO}/data/stats/{y}.json", TMP + "/stats/"); g = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    json.dump(dict(season=y, cols=[], g=[[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), n(r.spread_line), n(r.total_line), r.roof if isinstance(r.roof, str) else None, None, None] for r in g.itertuples()]), open(TMP + "/lines.json", "w"))
    Kr, Dr = KL.load_stats(y); by, lgi = KL.lines_index(json.load(open(TMP + "/lines.json"))); ak = {}
    for r in Kr: ak[(r["w"], r["tm"])] = ak.get((r["w"], r["tm"]), 0.) + KL.k_points(r)
    ad = {(r["w"], r["tm"]): r for r in Dr}
    for w in range(3, 19):
        o = KL.ours(y, w); past = [r for r in Dr if r["w"] < w]
        if not past or not o: continue
        P = pd.DataFrame(past); P["pts"] = [KL.def_points(r) for r in past]; P["fu"] = 2 * P.fr + P.ff; P["td"] = P.dtd + P.sttd; ST = ["sack", "int", "fu", "td", "pts"]; lg = P[ST].mean(); own, opp = P.groupby("tm")[ST].agg(["sum", "count"]), P.groupby("opp")[ST].agg(["sum", "count"])
        bd = {t: h.pts.values for t, h in P.groupby("tm")}; bw = {t: h.w.values for t, h in P.groupby("tm")}; pae = {}
        for r in P.itertuples(): x = bd[r.tm][bw[r.tm] != r.w]; pae.setdefault(r.opp, []).append(r.pts - (x.mean() if len(x) else lg.pts))
        for t, v in o.items():
            ln = by.get((t, w)); 
            if v[2] != "line": continue
            if v[0] is not None and (w, t) in ak: K_.append(dict(season=y, week=w, tm=t, live=v[0], act=ak[(w, t)]))
            if v[1] is None or (w, t) not in ad: continue
            r = ad[(w, t)]; e = dict(season=y, week=w, tm=t, live=v[1], act=KL.def_points(r), pa=r["pa"], a_sack=r["sack"], a_int=r["int"], a_fu=2 * r["fr"] + r["ff"], a_td=r["dtd"] + r["sttd"], imp=ln["opp"], sp=ln["imp"] - ln["opp"], impg=ln["opp"] - lgi, lg=lg.pts)
            for s in ST:
                a, c = own.loc[t, (s, "sum")], own.loc[t, (s, "count")]; e["o_" + s] = (a + 16 * lg[s]) / (c + 16) - lg[s]
                a, c = (opp.loc[ln["o"], (s, "sum")], opp.loc[ln["o"], (s, "count")]) if ln["o"] in opp.index else (0, 0); e["x_" + s] = (a + 8 * lg[s]) / (c + 8) - lg[s]; e["l_" + s] = lg[s]
            q = pae.get(ln["o"], []); e["oe"] = sum(q) / (len(q) + 8); D_.append(e)
    os.remove(f"{TMP}/stats/{y}.json")
K_, D_ = pd.DataFrame(K_), pd.DataFrame(D_); sD = D_.lg / 6.16; par = D_.lg + .172 * D_.o_pts + .15 * D_.oe - sD * (.406 * D_.impg + .062); print(f"rows: K {len(K_)}, D/ST {len(D_)} team-weeks, 1999-2025, Weeks 3-18 | the lab's inputs rebuild the live D/ST number: largest gap {np.abs(par - D_.live).max():.3f}"); assert np.abs(par - D_.live).max() < .02
SL = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4])) for f in glob.glob(REPO + "/data/archive/sleeper-proj-*.csv.gz")]); SL["tm"] = SL.team.map(KL.tk)
for d, p in ((K_, "K"), (D_, "DEF")): m = SL[SL.pos == p].groupby(["season", "week", "tm"]).pts_std.max(); d["sl"] = [m.get((a, b, c), np.nan) for a, b, c in zip(d.season, d.week, d.tm)]; d["mix"] = (d.live + d.sl) / 2
def pairs(g, c): a, p = g.act.values, g[c].values; i, j = np.triu_indices(len(g), 1); da, dp = a[i] - a[j], p[i] - p[j]; k = (da != 0) & (np.abs(dp) > 1e-9); return ((da * dp)[k] > 0).sum(), k.sum()
def show(lab, d, new, ref, need):
    d = d.dropna(subset=[new, ref]); W = [(s, *pairs(g, new), *pairs(g, ref)) for (s, _), g in d.groupby(["season", "week"])]; W = np.array(W, float); f = lambda z: z[..., 1].sum(-1) / z[..., 2].sum(-1) - z[..., 3].sum(-1) / z[..., 4].sum(-1); i = np.random.default_rng(5).integers(0, len(W), (3000, len(W))); lo, hi = np.percentile(f(W[i]), [10 / 6, 100 - 10 / 6]); per = {int(s): f(W[W[:, 0] == s]) for s in np.unique(W[:, 0])}
    mm = lambda c: np.abs((d[c] - d[c].mean() + d.act.mean()) - d.act).mean(); tp = lambda c, k: d.sort_values(c, ascending=False).groupby(["season", "week"]).head(k).act.mean(); rk = lambda c: np.mean([spearmanr(g[c], g.act).statistic for _, g in d.groupby(["season", "week"])]); w = sum(v > 0 for v in per.values()); ok = lo > 0 and w >= need * len(per) and mm(new) <= mm(ref)
    print(f"{lab}: n {len(d)} | pairs right {W[:,3].sum()/W[:,4].sum():.1%} -> {W[:,1].sum()/W[:,2].sum():.1%}, {100*f(W):+.2f} pts [96.7% {100*lo:+.2f}, {100*hi:+.2f}], better in {w} of {len(per)} seasons | rank {rk(ref):.3f} -> {rk(new):.3f} | miss (mean-matched) {mm(ref):.3f} -> {mm(new):.3f} | top 5 {tp(ref,5):.2f} -> {tp(new,5):.2f}, top 12 {tp(ref,12):.2f} -> {tp(new,12):.2f}, everyone {d.act.mean():.2f}  {'PASS' if ok else 'no'}")
    if len(per) < 6: print("     by season", {k: f"{100*v:+.2f}" for k, v in per.items()})
print("\n== Average with Sleeper, 2022-2025 (live -> average)"); show("BK kicker", K_, "mix", "live", .75); show("BD D/ST", D_, "mix", "live", .75); print("   (report) Sleeper alone against the live number:"); show("   K", K_, "sl", "live", .75); show("   D/ST", D_, "sl", "live", .75)
# ---- D/ST from parts
step = lambda pa: np.select([pa <= 0, pa <= 6, pa <= 13, pa <= 20, pa <= 27, pa <= 34], [10, 7, 4, 1, 0, -1], -4); D_["parts"] = np.nan; D_["refit"] = np.nan; D_["mpa"] = np.nan; coef = []
D_["rest"] = D_.act - D_.a_sack - 2 * D_.a_int - D_.a_fu - 6 * D_.a_td - step(D_.pa.values); B = ["lg", "o_pts", "oe", "impg"]
for y in range(2002, 2026):
    a, b = D_[D_.season < y], D_[D_.season == y]; D_.loc[b.index, "refit"] = LinearRegression().fit(a[B], a.act).predict(b[B]); tot = np.full(len(b), a.rest[a.season >= y - 3].mean())
    for s, v in (("sack", 1), ("int", 2), ("fu", 1), ("td", 6)):
        c = ["l_" + s, "o_" + s, "x_" + s, "imp", "sp"]; mu, sd = a[c].mean(), a[c].std() + 1e-9; m = PoissonRegressor(alpha=1e-3, max_iter=500).fit((a[c] - mu) / sd, a["a_" + s]); tot += v * m.predict((b[c] - mu) / sd)
        if y == 2025: coef.append((s, dict(zip(("league", "own", "opp", "opp implied", "spread"), m.coef_.round(3)))))
    c = ["imp", "o_pts", "x_pts"]; m = LinearRegression().fit(a[c], a.pa); r = (a.pa - m.predict(a[c])).values; tot += np.array([step(np.maximum(0, np.round(q + r))).mean() for q in m.predict(b[c])]); D_.loc[b.index, "parts"] = tot
print("\n== D/ST from parts, walk-forward 2002-2025"); show("PD parts vs the live inputs refit", D_, "parts", "refit", 2 / 3); print("   (report) by era and against the live number:")
for a, b in ((2002, 2012), (2013, 2025)): show(f"   {a}-{b}", D_[D_.season.between(a, b)], "parts", "refit", 2 / 3)
show("   vs live weights, 2002-25", D_, "parts", "live", 2 / 3); print("   what drives each part (fit through 2024):", coef)
print("\n== Room to improve: how much of the week-to-week spread any of these explain (r squared, 2022-25)"); 
for nme, d, cs in (("K", K_, ["live", "sl", "mix"]), ("D/ST", D_, ["live", "sl", "mix", "parts"])): q = d[d.season >= 2022].dropna(subset=["sl"]); print("  ", nme, {c: round(np.corrcoef(q[c], q.act)[0, 1] ** 2, 3) for c in cs}, "| spread of actual scores", round(q.act.std(), 2), "| ours and Sleeper agree r", round(np.corrcoef(q.live, q.sl)[0, 1], 2))
shutil.rmtree(TMP)
