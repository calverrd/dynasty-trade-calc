"""Schedule edge, offense: E1 estimated line for unposted weeks, E2 spread, E3 more seasons (PLAN2.md). usage: python3 edge_lab.py REPO GAMES_CSV"""
import json, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
REPO, GC = sys.argv[1:3]; POS = ["QB", "RB", "WR", "TE"]; TEAM = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS", "LVR": "LV", "SDG": "LAC"}; tk = lambda t: TEAM.get(t, t)
SL = dict(QB=(.118, .469), RB=(.225, .273), WR=(.162, .617), TE=(.180, .265)); SS = dict(QB=.278, RB=.300, WR=.228, TE=.223)   # index.html SE_LINE / SE_SLOPE (N89)
R = []
for y in range(1999, 2026):
    d = json.load(open(f"{REPO}/data/stats/{y}.json")); c = {k: i for i, k in enumerate(d["cols"])}
    for p in d["players"].values():
        if p["pos"] not in POS: continue
        for r in p["rows"]:
            v = lambda k: r[c[k]] or 0; R.append((y, r[0], tk(r[c["tm"]]), tk(r[c["opp"]]), p["pos"], v("rec") + .1 * (v("ry") + v("cy")) + 6 * (v("rtd") + v("ctd")) + 2 * (v("r2") + v("c2") + v("p2")) - 2 * v("fl") + .04 * v("py") + 4 * v("ptd") - 2 * v("int")))
G = pd.DataFrame(R, columns=["yr", "w", "tm", "opp", "pos", "fp"]).groupby(["yr", "w", "tm", "opp", "pos"], as_index=False).fp.sum(); tg = G[["yr", "w", "tm", "opp"]].drop_duplicates(); G = tg.merge(pd.DataFrame({"pos": POS}), how="cross").merge(G, how="left").fillna({"fp": 0})
gm = pd.read_csv(GC, low_memory=False); gm = gm[(gm.game_type == "REG") & gm.season.between(1999, 2025)].dropna(subset=["spread_line", "total_line"]); L = {}
for r in gm.itertuples(): h, a = tk(r.home_team), tk(r.away_team); L[(r.season, r.week, h)] = ((r.total_line + r.spread_line) / 2, r.spread_line, 1, a); L[(r.season, r.week, a)] = ((r.total_line - r.spread_line) / 2, -r.spread_line, 0, h)
G["imp"] = [L.get(k, (np.nan,))[0] for k in zip(G.yr, G.w, G.tm)]; print("team-games", len(tg), "with a line", round(G.imp.notna().mean(), 3)); O, F = [], []
for y, Y in G.groupby("yr"):
    LY = [(w, t, *v) for (s, w, t), v in L.items() if s == y]
    for t in range(5, 18):
        past, per = Y[Y.w < t], {}
        for w, tm, i, s, h, o in sorted(LY):
            if w < t: per.setdefault(tm, []).append((i, i - s))   # own implied, opponent's implied
        lg = np.mean([x[0] for v in per.values() for x in v[-6:]]); of = {k: np.mean([x[0] for x in v[-6:]]) - lg for k, v in per.items()}; de = {k: np.mean([x[1] for x in v[-6:]]) - lg for k, v in per.items()}; bi = {k: np.mean([x[0] for x in v]) for k, v in per.items()}
        for p in POS:
            q = past[past.pos == p]; al = q.groupby("opp").fp.mean() - q.fp.mean(); b = q.groupby("tm").fp.mean(); fu = Y[(Y.pos == p) & Y.w.between(t, min(t + 3, 18))]
            for r in fu.itertuples():
                z = L.get((y, r.w, r.tm))
                if z is None or r.tm not in b.index or r.opp not in al.index or r.tm not in bi: continue
                e = dict(yr=y, t=t, ah=r.w - t, pos=p, res=r.fp - b[r.tm], fpa=al[r.opp], dimp=z[0] - bi[r.tm], sp=z[1], est=lg + of.get(r.tm, 0) + de.get(r.opp, 0) + (.8 if z[2] else -.8) - bi[r.tm]); (O if e["ah"] == 0 else F).append(e)
O, F = pd.DataFrame(O), pd.DataFrame(F)
F["base"] = F.pos.map(SS) * F.fpa; F["new"] = F.pos.map(lambda p: SL[p][0]) * F.fpa + F.pos.map(lambda p: SL[p][1]) * F.est
def rc(d, c): d = d.assign(a=d.groupby(["yr", "t", "ah", "pos"])[c].rank(), b=d.groupby(["yr", "t", "ah", "pos"]).res.rank()); g = d.groupby(["yr", "t", "ah", "pos"]); return g[["a", "b"]].corr().iloc[0::2, -1].droplevel(-1)
def show(lab, d, new, ref):
    x, r = rc(d, new), rc(d, ref); z = (x - r).dropna(); k = z.groupby(level=[0, 1]).mean(); i = np.random.default_rng(5).integers(0, len(k), (3000, len(k))); lo, hi = np.percentile(k.values[i].mean(1), [10 / 6, 100 - 10 / 6]); y = z.groupby(level=0).mean(); w = int((y > 0).sum()); ok = lo > 0 and w >= 2 / 3 * len(y)
    print(f"{lab}: rank correlation {r.mean():.3f} -> {x.mean():.3f} ({k.mean():+.4f} [96.7% {lo:+.4f}, {hi:+.4f}]), better in {w} of {len(y)} seasons | " + " ".join(f"{p} {r.xs(p, level=3).mean():.3f}->{x.xs(p, level=3).mean():.3f}" for p in POS) + f"  {'PASS' if ok else 'no'}")
S = F[F.yr >= 2002]; print(f"\nE1 weeks 1-3 ahead, no line posted, {len(S)} team-position games 2002-2025"); show("E1 estimated line", S, "new", "base"); [show(f"   {k} week(s) ahead", S[S.ah == k], "new", "base") for k in (1, 2, 3)]; show("   2016-25", S[S.yr >= 2016], "new", "base")
q = S.assign(o=S.fpa * 0 + S.pos.map(lambda p: SL[p][0]) * S.fpa + S.pos.map(lambda p: SL[p][1]) * S.dimp); show("   (ceiling) the real closing line instead", q, "o", "base")
def wf(d, cols, y0, seasons): 
    o = pd.Series(np.nan, index=d.index)
    for p in POS:
        for y in seasons: a = d[(d.pos == p) & (d.yr < y) & (d.yr >= y0)]; b = d[(d.pos == p) & (d.yr == y)]; o[b.index] = np.c_[np.ones(len(b)), b[cols]] @ np.linalg.lstsq(np.c_[np.ones(len(a)), a[cols]], a.res, rcond=None)[0]
    return o
O["b2"] = wf(O, ["fpa", "dimp"], 1999, range(2002, 2026)); O["sp2"] = wf(O, ["fpa", "dimp", "sp"], 1999, range(2002, 2026)); O["b16"] = wf(O, ["fpa", "dimp"], 2016, range(2019, 2026)); print(f"\nNext game, {len(O[O.yr >= 2002])} team-position games"); show("E2 spread added", O[O.yr >= 2002], "sp2", "b2"); show("E3 fit from 1999, not 2016 (2019-25)", O[O.yr >= 2019], "b2", "b16")
for p in POS: a = O[O.pos == p]; print("  ", p, "weights, all seasons: allowed, implied, spread", np.linalg.lstsq(np.c_[np.ones(len(a)), a[["fpa", "dimp", "sp"]]], a.res, rcond=None)[0][1:].round(3))
g = S.assign(r=S.groupby(["yr", "t", "ah", "pos"]).new.rank(pct=True), r0=S.groupby(["yr", "t", "ah", "pos"]).base.rank(pct=True)); print("easiest quarter minus hardest quarter, points against own average, weeks ahead:", {p: (round(g[(g.pos == p) & (g.r0 > .75)].res.mean() - g[(g.pos == p) & (g.r0 <= .25)].res.mean(), 2), round(g[(g.pos == p) & (g.r > .75)].res.mean() - g[(g.pos == p) & (g.r <= .25)].res.mean(), 2)) for p in POS}, "(now, with the estimated line)")
