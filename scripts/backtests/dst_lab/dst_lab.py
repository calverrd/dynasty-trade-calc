#!/usr/bin/env python3
"""D/ST lab (PLAN.md in this folder, filed first): four input families against a refit of the live D/ST projection.
usage: python3 -I dst_lab.py REPO GAMES_CSV PBP_DIR OUT_FILE      (PBP_DIR: play_by_play_<season>.csv.gz, 2015 on)
"""
import importlib.util, json, os, shutil, sys, tempfile
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, Ridge

REPO, GAMES, PBP, OUT = sys.argv[1:5]
SEASONS = range(2016, 2027); FIRST_SCORE = 2017; NB = 3000; K = 4
QB_SHRINK, SOS_ALPHA, PACE_SHRINK = 200.0, 5.0, 4.0      # PLAN.md (hand-set for this lab)
rng = np.random.default_rng(18)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))

# ---- base: kdst_log.ours() per season-week, lines from games.csv (as the K accuracy lab and Lab F)
sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
spec = importlib.util.spec_from_file_location("kl", os.path.join(REPO, "scripts/proj/kdst_log.py")); KL = importlib.util.module_from_spec(spec); spec.loader.exec_module(KL)
tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats")); KL.DATA = tmp
for f in os.listdir(os.path.join(REPO, "data/stats")):
    if f[:4].isdigit(): shutil.copy(os.path.join(REPO, "data/stats", f), os.path.join(tmp, "stats", f))
G = pd.read_csv(GAMES, low_memory=False); G = G[G.game_type == "REG"]
rows = []
for y in SEASONS:
    gy = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    gl = [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), None if pd.isna(r.spread_line) else float(r.spread_line),
           None if pd.isna(r.total_line) else float(r.total_line), r.roof if isinstance(r.roof, str) else None, None, None] for r in gy.itertuples()]
    json.dump({"season": y, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": gl}, open(os.path.join(tmp, "lines.json"), "w"))
    _, D = KL.load_stats(y)
    act = {(r["w"], r["tm"]): (KL.def_points(r), r["opp"]) for r in D}
    for wk in sorted({w for w, _ in act}):
        if wk < 3: continue
        o = KL.ours(y, wk)
        for t, v in o.items():
            if (wk, t) in act and v[1] is not None:
                rows.append(dict(season=y, week=wk, team=t, opp=act[(wk, t)][1], base=v[1], actual=act[(wk, t)][0]))
shutil.rmtree(tmp, ignore_errors=True)
R = pd.DataFrame(rows)

# ---- play-by-play: per team-game offense stats, starting QB, weather
pcols = ["season", "week", "season_type", "game_id", "posteam", "defteam", "qb_dropback", "rush_attempt", "sack", "interception",
         "passer_player_id", "two_point_attempt", "roof", "wind", "weather"]
P = pd.concat([pd.read_csv(os.path.join(PBP, f"play_by_play_{y}.csv.gz"), usecols=pcols, low_memory=False) for y in range(2015, 2027)])
P = P[(P.season_type == "REG") & P.posteam.notna() & (P.two_point_attempt != 1)]
P["posteam"], P["defteam"] = P.posteam.map(KL.tk), P.defteam.map(KL.tk)
P["db"] = P.qb_dropback.fillna(0); P["run"] = P.rush_attempt.fillna(0) * (1 - P.db)
off = P.groupby(["season", "week", "posteam"]).agg(db=("db", "sum"), run=("run", "sum"), sk=("sack", "sum"), it=("interception", "sum")).reset_index()
qbg = P[P.db == 1].dropna(subset=["passer_player_id"]).groupby(["season", "week", "posteam", "passer_player_id"]).agg(db=("db", "sum"), sk=("sack", "sum"), it=("interception", "sum")).reset_index()
start = qbg.sort_values("db").drop_duplicates(["season", "week", "posteam"], keep="last").set_index(["season", "week", "posteam"]).passer_player_id
gw = P.groupby(["season", "week", "game_id"]).agg(roof=("roof", "first"), wind=("wind", "max"), weather=("weather", "first")).reset_index()
tg = P.groupby(["season", "week", "posteam"]).game_id.first()

lg_sk = off.sk.sum() / off.db.sum(); lg_it = off.it.sum() / off.db.sum()
qbg = qbg.sort_values(["season", "week"]); qbg["key"] = qbg.season * 100 + qbg.week
QBH = {p: g[["key", "db", "sk", "it"]].values for p, g in qbg.groupby("passer_player_id")}
def qb_rates(pid, key):
    h = QBH.get(pid)
    if h is None: return lg_sk, lg_it
    m = h[:, 0] < key; db, sk, it = h[m, 1].sum(), h[m, 2].sum(), h[m, 3].sum()
    return (sk + QB_SHRINK * lg_sk) / (db + QB_SHRINK), (it + QB_SHRINK * lg_it) / (db + QB_SHRINK)

OFF = {(s, t): g.sort_values("week") for (s, t), g in off.groupby(["season", "posteam"])}
lg_plays = (off.db + off.run).mean()
def pace(s, t, w):
    g = OFF.get((s, t)); g = g[g.week < w] if g is not None else None
    n = 0 if g is None else len(g); tot = 0 if g is None else float((g.db + g.run).sum())
    return (tot + PACE_SHRINK * lg_plays) / (n + PACE_SHRINK)

def sos(Rs, s, w):
    """Opponent-adjusted offense effects from season s's games before week w (ridge on defense + offense dummies)."""
    X = Rs[(Rs.season == s) & (Rs.week < w)]
    if len(X) < 40: return {}
    teams = sorted(set(X.team) | set(X.opp)); ix = {t: i for i, t in enumerate(teams)}; n = len(teams)
    A = np.zeros((len(X), 2 * n))
    A[np.arange(len(X)), [ix[t] for t in X.team]] = 1; A[np.arange(len(X)), [n + ix[t] for t in X.opp]] = 1
    m = Ridge(alpha=SOS_ALPHA).fit(A, X.actual.values)
    return {t: float(m.coef_[n + ix[t]]) for t in teams}

ALL = R.copy()   # SOS uses actual D/ST points of earlier weeks this season (from the stats files, all rows)
feat = []
SOS_CACHE = {}
for r in R.itertuples():
    q = start.get((r.season, r.week, r.opp)); key = r.season * 100 + r.week
    sk, it = qb_rates(q, key) if isinstance(q, str) else (lg_sk, lg_it)
    if (r.season, r.week) not in SOS_CACHE: SOS_CACHE[(r.season, r.week)] = sos(ALL, r.season, r.week)
    gid = tg.get((r.season, r.week, r.opp)); g = gw[(gw.game_id == gid)] if gid is not None else gw.iloc[:0]
    roof = g.roof.iloc[0] if len(g) else None; indoor = roof in ("dome", "closed")
    wind = 0.0 if indoor or not len(g) or pd.isna(g.wind.iloc[0]) else float(g.wind.iloc[0])
    wet = 0.0 if indoor or not len(g) or not isinstance(g.weather.iloc[0], str) else float(any(x in g.weather.iloc[0].lower() for x in ("rain", "snow", "shower")))
    feat.append(dict(qb_sk=sk, qb_it=it, qb_found=float(isinstance(q, str)), sos=SOS_CACHE[(r.season, r.week)].get(r.opp, 0.0), pace=pace(r.season, r.opp, r.week), wind=wind, wet=wet))
R = pd.concat([R.reset_index(drop=True), pd.DataFrame(feat)], axis=1)
FAM = {"QB": ["qb_sk", "qb_it"], "SOS": ["sos"], "Pace": ["pace"], "Weather": ["wind", "wet"]}

say(f"# D/ST lab (PLAN.md), run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow)")
say(f"rows: {len(R)} D/ST team-games {SEASONS[0]}-{SEASONS[-1]} (Weeks 3+); scored {FIRST_SCORE}-{SEASONS[-1]}: {int((R.season >= FIRST_SCORE).sum())}")
say(f"join checks: opposing starting QB found {R.qb_found.mean():.1%}; play-by-play game found for {(R.pace != lg_plays).mean():.1%} (pace off the league value)")

pred = {k: np.full(len(R), np.nan) for k in ["control"] + list(FAM)}
for S in range(FIRST_SCORE, SEASONS[-1] + 1):
    tr, te = (R.season < S).values, (R.season == S).values
    if not te.any(): continue
    for k, cols in [("control", [])] + list(FAM.items()):
        c = ["base"] + cols; m = LinearRegression().fit(R.loc[tr, c], R.actual[tr]); pred[k][te] = m.predict(R.loc[te, c])
E = R[R.season >= FIRST_SCORE].copy()
for k in pred: E[k] = pred[k][(R.season >= FIRST_SCORE).values]
def rho(df, col): return df.groupby(["season", "week"]).apply(lambda g: g[col].corr(g.actual, method="spearman"), include_groups=False).mean()
say(f"MAE: base (live) {(E.base - E.actual).abs().mean():.4f}, control (refit) {(E.control - E.actual).abs().mean():.4f}; Spearman base {rho(E, 'base'):.4f}")
a = 0.10 / K
for k, cols in FAM.items():
    d = (E[k] - E.actual).abs() - (E.control - E.actual).abs()
    W = d.groupby(E.season * 100 + E.week).agg(["sum", "count"]).values; ix = rng.integers(0, len(W), (NB, len(W))); bs = W[ix, 0].sum(1) / W[ix, 1].sum(1)
    lo, hi = np.percentile(bs, [100 * a / 2, 100 * (1 - a / 2)]); S_ = sorted(E.season.unique()); won = sum(d[E.season == s].mean() < 0 for s in S_)
    dr = rho(E, k) - rho(E, "control"); ok = hi < 0 and won >= int(np.ceil(2 * len(S_) / 3)) and dr >= 0
    m = LinearRegression().fit(R[R.season < SEASONS[-1]][["base"] + cols], R[R.season < SEASONS[-1]].actual)
    say(f"{k:<8} MAE vs control {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] (90%, k = {K}), better in {won} of {len(S_)} seasons, Spearman {dr:+.4f} -> "
        f"{'PASS' if ok else 'no'}; weights (fit through {SEASONS[-1] - 1}) " + ", ".join(f"{c} {w:+.3f}" for c, w in zip(["base"] + cols, m.coef_)))
say("\n## Where I'd look hardest for my own error")
say("- Weather is the game as played (pbp), not a forecast: an upper bound.")
say("- The QB family uses the game's actual starter; a surprise start (announced late) would not be known for every game.")
say("- SOS fits on this season's earlier games only; early weeks have little to fit (0 before enough games).")
open(OUT, "w").write("\n".join(lines) + "\n")
