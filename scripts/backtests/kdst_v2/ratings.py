"""Opponent-adjusted ratings as of each week, for the K and D/ST labs. For one stat y (an offense's value in a game): y = league + O[offense] + D[defense] + h x home, ridge-pulled toward RHO x last
season's final rating with LAM games of weight; every (season, week) is fit on games before it only. Out: the offense's and the defense's rating for each stat and the league average then.
Frame LAB_DIR/kd/feat.pkl: one row per team-game (tm with the ball / kicking, opp), 2000 on, with ratings, lines, place, rest, kicker and quarterback inputs, and the K and D/ST points that followed.
usage: RAW_DIR=... LAB_DIR=... python3 ratings.py"""
import importlib.util, os, subprocess, sys, tempfile
import numpy as np, pandas as pd
RAW, LAB = os.environ["RAW_DIR"], os.environ["LAB_DIR"]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", "..")
LIVE = "4e4c55c"   # "the live formula" in this lab = kdst_log.py at this commit, whatever it says since
_f = os.path.join(tempfile.mkdtemp(), "kdst_live.py"); open(_f, "wb").write(subprocess.run(["git", "show", f"{LIVE}:scripts/proj/kdst_log.py"], cwd=ROOT, capture_output=True, check=True).stdout)
argv = sys.argv; sys.argv = ["x", "/tmp/none", os.path.join(ROOT, "data")]; sp = importlib.util.spec_from_file_location("KL", _f); KL = importlib.util.module_from_spec(sp); sp.loader.exec_module(KL); sys.argv = argv
RHO = 0.5


def load():
    G = pd.read_pickle(f"{LAB}/kd/games.pkl"); g = G["g"].copy(); R = pd.read_pickle(f"{LAB}/kd/rows.pkl")
    K = R["k"].copy(); K["kpts"] = [KL.k_points(r) for r in K.to_dict("records")]; K["fgpts"] = 3 * (K.f0 + K.f20 + K.f30) + 4 * K.f40 + 5 * (K.f50 + K.f60) - K.fmiss; K["xppts"] = K.xpm - K.xpmiss
    D = R["d"].copy(); D["dpts"] = [KL.def_points(r) for r in D.to_dict("records")]; D["evt"] = D.dpts - [KL.def_points({**r, **{c: 0 for c in ("sack", "int", "fr", "ff", "dtd", "sfty", "blk", "d2pt", "sttd", "stfr", "stff")}}) for r in D.to_dict("records")]
    D["pab"] = D.dpts - D.evt; D["tdp"] = 6 * (D.dtd + D.sttd) + 2 * (D.sfty + D.blk)
    g["tm"], g["opp"] = g.posteam, g.defteam
    g = g.merge(K[["season", "w", "tm", "kpts", "fgpts", "xppts"]].rename(columns={"w": "week"}), on=["season", "week", "tm"], how="left")
    for c in ("kpts", "fgpts", "xppts"): g[c] = g[c].fillna(0.0)   # no kick attempted that game: 0
    d = D[["season", "w", "tm", "dpts", "evt", "pab", "tdp", "pa", "sack", "int", "fr", "ff"]].rename(columns={"w": "week", "tm": "opp", "sack": "d_sack", "int": "d_int", "fr": "d_fr", "ff": "d_ff"})
    g = g.merge(d, on=["season", "week", "opp"], how="left")   # dpts etc.: the defense across from this offense
    m = pd.read_csv(f"{RAW}/games.csv", low_memory=False); m = m[(m.game_type == "REG") & (m.season >= 1999)].copy()
    a = []
    for h in (1, 0):
        t, o = ("home", "away") if h else ("away", "home"); s = 1 if h else -1
        x = pd.DataFrame({"season": m.season, "week": m.week, "tm": m[f"{t}_team"].map(KL.tk), "home": float(h), "spread": s * pd.to_numeric(m.spread_line, errors="coerce"), "total": pd.to_numeric(m.total_line, errors="coerce"),
                          "roof": m.roof, "surface": m.surface, "div": pd.to_numeric(m.div_game, errors="coerce"), "rest": pd.to_numeric(m[f"{t}_rest"], errors="coerce"), "orest": pd.to_numeric(m[f"{o}_rest"], errors="coerce"), "weekday": m.weekday, "gametime": m.gametime,
                          "stadium": m.stadium_id, "wind": pd.to_numeric(m.wind, errors="coerce"), "temp": pd.to_numeric(m.temp, errors="coerce"), "qb_id": m[f"{t}_qb_id"], "neutral": (m.location == "Neutral").astype(float), "date": m.gameday, "pts": pd.to_numeric(m[f"{t}_score"], errors="coerce")})
        a.append(x)
    a = pd.concat(a); g = g.merge(a, on=["season", "week", "tm"], how="inner"); g["imp"] = (g.total + g.spread) / 2; g["oimp"] = (g.total - g.spread) / 2; g.loc[g.neutral == 1, "home"] = 0.5
    return g.sort_values(["season", "week", "tm"]).reset_index(drop=True), G["qb"], G["kicks"]


def ratings(g, col, lam, rho=RHO):
    """-> arrays aligned with g: league average, O rating of g.tm, D rating of g.opp, as of the week before."""
    T = {t: i for i, t in enumerate(sorted(set(g.tm) | set(g.opp)))}; n = len(T); y = g[col].values.astype(float); o = g.tm.map(T).values; d = g.opp.map(T).values; h = g.home.values - .5; S, W = g.season.values, g.week.values
    lg = np.full(len(g), np.nan); Oo, Dd = np.full(len(g), np.nan), np.full(len(g), np.nan); po, pd_, mu0 = np.zeros(n), np.zeros(n), None
    I = np.eye(2 * n + 1); I[-1, -1] = 0
    def fit(ix, mu):
        A = np.zeros((2 * n + 1, 2 * n + 1)); b = np.zeros(2 * n + 1); prior = np.r_[rho * po, rho * pd_, 0.0]
        if len(ix):
            X = np.zeros((len(ix), 2 * n + 1)); r = np.arange(len(ix)); X[r, o[ix]] = 1; X[r, n + d[ix]] = 1; X[r, -1] = h[ix]; A += X.T @ X; b += X.T @ (y[ix] - mu)
        A += lam * I; A[-1, -1] += 50; b += lam * prior; return np.linalg.solve(A, b)
    for s in np.unique(S):
        si = np.where(S == s)[0]
        for w in np.unique(W[si]):
            ix = si[W[si] < w]; te = si[W[si] == w]
            if mu0 is None: mu = y[ix].mean() if len(ix) else np.nan
            else: mu = (y[ix].sum() + 128 * mu0) / (len(ix) + 128)
            if np.isnan(mu): continue
            z = fit(ix, mu); lg[te] = mu; Oo[te] = z[o[te]]; Dd[te] = z[n + d[te]]
        z = fit(si, y[si].mean()); po, pd_, mu0 = z[:n], z[n:2 * n], y[si].mean()
    return lg, Oo, Dd


STATS = ["dpts", "evt", "pab", "d_sack", "d_int", "fl", "ff", "db", "plays", "hit", "epa", "pepa", "suc", "pts", "kpts", "fgpts", "xppts", "fga", "fga50", "r38", "dr", "rz", "rztd", "dtd", "dfg", "go4", "f4", "tdp"]
if __name__ == "__main__":
    g, qb, kicks = load(); dev = g.season.between(2002, 2017) & (g.week >= 3); best = {}; print(len(g), "team-games")
    out = g.copy()
    for c in STATS:
        tab = {}
        for lam in (3, 6, 12, 24, 48):
            lg, O, D = ratings(g, c, lam); p = lg + O + D; e = ((p - g[c]) ** 2)[dev].mean(); tab[lam] = (e, lg, O, D)
        lam = min(tab, key=lambda z: tab[z][0]); best[c] = lam; _, lg, O, D = tab[lam]; out[f"lg_{c}"], out[f"O_{c}"], out[f"D_{c}"] = lg, O, D
        v = g[c][dev]; print(f"{c:7s} pull {lam:3d}  r2 of the ratings alone {1 - tab[lam][0] / ((v - lg[dev]) ** 2).mean():+.4f}   sd O {O[dev].std():.2f} D {D[dev].std():.2f}   " + " ".join(f"{k}:{t[0]:.3f}" for k, t in tab.items()), flush=True)
    out.to_pickle(f"{LAB}/kd/feat0.pkl"); pd.to_pickle(best, f"{LAB}/kd/pull.pkl")
