#!/usr/bin/env python3
"""A weekly number for quarterbacks built on their own (PLAN.md): how often his team drops back, how those dropbacks end (a throw, a sack, a scramble), the runs called for him, what a throw is worth against this defense, the touchdowns.
Each season from the seasons before it, from 2013; 2026 is never read.
usage: (steps2.py's folders, and QBG_DIR=folder/of/qbg_YYYY.pkl) python3 qb.py OUT.pkl [half=30] [fade=1] [half_d=8] [fade_d=.5] [short=5] [met=1] [pick=1]      |  python3 qb.py --leak      --jan: 2026 in as well, for the second look (PLAN.md); nothing of it is scored here"""
import importlib.util, os, sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor as GB
from sklearn.linear_model import Ridge
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; K = ["season", "week", "player_id"]; T = ["season", "week", "team"]; JAN = "--jan" in ARGS; ARGS = [a for a in ARGS if a != "--jan"]; FIRST, LAST, START = 2013, 2026 if JAN else 2025, 2016; DIR = os.path.expanduser(os.environ["QBG_DIR"])
POINTS = dict(pyd=.04, ptd=4, ints=-2, ryd=.1, rtd=6)
C = ["db", "sacks", "scr", "scr_y", "epa", "good", "cpoe", "n_cp", "ay", "n_ay", "deep", "rz_db", "des", "des_y", "des_gl", "t_db", "plays", "pyd", "ptd", "ints", "ryd", "rtd", "att"]


def base():
    """position.py's rows at quarterback (who started, the betting line, injuries), kept in a file: two minutes to make"""
    f = f"{DIR}/qb_rows{'_jan' if JAN else ''}.pkl"
    if not os.path.exists(f):
        if JAN: whole()
        sys.argv = ["steps2.py"]; s = importlib.util.spec_from_file_location("steps2", os.path.join(HERE, "..", "step_by_step_two", "steps2.py")); B = importlib.util.module_from_spec(s); s.loader.exec_module(B); B.LAST = B.A.LAST = LAST; B.OFF = {"pace", "weather"}; d = B.rows(); d[d.position == "QB"].to_pickle(f); B.teams(B.A.load()).to_pickle(f.replace("rows", "teams"))
    return pd.read_pickle(f), pd.read_pickle(f.replace("rows", "teams"))


def whole():
    """2026's play-by-play and team tables have to hold every game played: an old file would only make his past a few weeks older, without a word"""
    sys.path.insert(0, os.path.join(HERE, "..")); from season_final import played, short; g = played(pd.read_csv(os.path.expanduser(os.environ["RAW_DIR"]) + "/games.csv", low_memory=False), 2026); up = {"LA": "LAR"}
    for f, c in ((f"{DIR}/qbg_2026.pkl", "team"), (os.path.expanduser(os.environ["PBP_DIR"]) + "/pbpt_2026.pkl", "posteam")):
        q = pd.read_pickle(f); m = short({(up.get(t, t), int(w)) for t, w in zip(q[c], q.week)}, g, os.path.basename(f)); assert not m, m


def fading(d, by, cols, half, fade):
    """sums of the games before this one, each worth half as much every `half` games and `fade` times as much for every season gone by; the last column: how many games that adds up to"""
    d = d.sort_values(["season", "week"]); X = d[cols].fillna(0).to_numpy(float); out = np.zeros((len(d), len(cols) + 1)); r = .5 ** (1 / half); S = d.season.to_numpy()
    for ix in d.groupby(by, sort=False).indices.values():
        s, n, last = np.zeros(len(cols)), 0., None
        for i in ix:
            if last is not None and S[i] != last: k = fade ** (S[i] - last); s, n = s * k, n * k
            out[i, :-1], out[i, -1] = s, n; s, n, last = s * r + X[i], n * r + 1, S[i]
    return pd.DataFrame(out, index=d.index, columns=cols + ["n"]).reindex(d.index)


def frame(half=30., fade=1., half_d=8., fade_d=.5, short=0, met=0, pick=0):
    d, t = base(); d = d.reset_index(drop=True); g = pd.concat([pd.read_pickle(f"{DIR}/qbg_{y}.pkl") for y in range(FIRST - 1, LAST + 1)]); g["player_id"] = g.player_id.astype(object)
    g = g.groupby(K, as_index=False).agg({**{c: "sum" for c in C if c in g}, "team": "last", "opp": "last"}); s = pd.concat([pd.read_csv(os.path.expanduser(os.environ["RAW_DIR"]) + f"/stats_{y}.csv", low_memory=False) for y in range(FIRST - 1, LAST + 1)]); s = s[s.season_type == "REG"]
    s = s.rename(columns={"passing_yards": "pyd", "passing_tds": "ptd", "passing_interceptions": "ints", "rushing_yards": "ryd", "rushing_tds": "rtd", "attempts": "att"})[K + ["pyd", "ptd", "ints", "ryd", "rtd", "att"]]; s["player_id"] = s.player_id.astype(object); g = g.merge(s, on=K, how="left")
    # his own past: every row of d with its own game in it (fading() reads only the games before), and his games d doesn't have
    m = d[K].merge(g[K + C], on=K, how="left"); m["opp"] = d.opp.values; m["team"] = d.team.values; seen = g[~g.set_index(K).index.isin(d.set_index(K).index)]; allq = pd.concat([m.assign(at=d.index), seen[K + C + ["team", "opp"]].assign(at=-1)], ignore_index=True)
    G0 = g.groupby(["season", "week", "team", "opp"], as_index=False)[C].sum(); E = fading(G0, "opp", C, half_d, fade_d); L0 = g[g.season < START][C].sum(); G0["soft"] = (E.epa + 150 * L0.epa / L0.db) / (E.db + 150) - L0.epa / L0.db; G0["softy"] = (E.pyd + 150 * L0.pyd / L0.att) / (E.att + 150) - L0.pyd / L0.att
    if met: allq = allq.merge(G0[["season", "week", "opp", "soft", "softy"]], on=["season", "week", "opp"], how="left"); allq["epa"] -= allq.db * allq.soft.fillna(0); allq["pyd"] -= allq.att * allq.softy.fillna(0)      # each game read against what that defense had given up before it
    past = fading(allq, "player_id", C, half, fade); past = past[allq["at"].reindex(past.index) >= 0]; past.index = allq["at"][past.index]; h = past.reindex(d.index)
    # what each defense gave up to quarterbacks, and what each team's quarterbacks did, all of them together
    G = g.groupby(["season", "week", "team", "opp"], as_index=False)[C].sum(); G["plays"] = g.groupby(["season", "week", "team", "opp"]).plays.max().values; G["t_db"] = G.db
    D, O = fading(G, "opp", C, half_d, fade_d).add_prefix("d_"), fading(G, "team", C, half_d, fade_d).add_prefix("o_"); G = pd.concat([G[["season", "week", "team"]], D, O], axis=1); d = d.merge(G, on=T, how="left", suffixes=("", "_g")); assert len(d) == len(h)
    L = g[(g.season < START)][C].sum(); lg = lambda a, b: L[a] / L[b]; X = pd.DataFrame(index=d.index); sh = lambda a, b, k, src, pre="": (src[pre + a].fillna(0) + k * lg(a, b)) / (src[pre + b].fillna(0) + k)
    for n, a, b, k in (("sack", "sacks", "db", 200), ("scram", "scr", "db", 100), ("worth", "epa", "db", 250), ("good", "good", "db", 250), ("cpoe", "cpoe", "n_cp", 250), ("depth", "ay", "n_ay", 100), ("deep", "deep", "n_ay", 150), ("ypa", "pyd", "att", 200), ("tdr", "ptd", "att", 300), ("intr", "ints", "att", 400)):
        X["q_" + n] = sh(a, b, k, h)
        if n not in ("cpoe", "depth"): X["d_" + n] = sh(a, b, k, d, "d_")
    gm = lambda c, k, src, pre="": (src[pre + c].fillna(0) + k * L[c] / len(g[(g.season < START) & (g.db >= 15)])) / (src[pre + "n"].fillna(0) + k)
    for c in ("des", "des_y", "des_gl", "ryd", "rtd", "scr_y", "db"): X["q_" + c] = gm(c, 2, h)
    for c in ("db", "plays", "des", "ryd", "rtd"): X["d_g_" + c], X["o_g_" + c] = gm(c, 2, d, "d_"), gm(c, 2, d, "o_")
    X["q_n"] = h.n.fillna(0); X["run_td"] = X.q_rtd * 0 + (h.rtd.fillna(0) + 60 * L.rtd / (L.des + L.scr)) / (h.des.fillna(0) + h.scr.fillna(0) + 60)
    if short:
        r = fading(allq, "player_id", C, short, fade); r = r[allq["at"].reindex(r.index) >= 0]; r.index = allq["at"][r.index]; r = r.reindex(d.index)
        for n, a, b, k in (("worth", "epa", "db", 60), ("ypa", "pyd", "att", 60), ("tdr", "ptd", "att", 100)): X["s_" + n] = sh(a, b, k, r) - X["q_" + n]
        for c in ("ryd", "des", "db"): X["s_" + c] = gm(c, 2, r) - X["q_" + c]
    if pick:
        p = pd.read_csv(os.path.expanduser("~/draft_lab/raw/draft_picks.csv"), low_memory=False)[["gsis_id", "pick", "season"]].dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").rename(columns={"gsis_id": "player_id", "season": "yr"}); p["player_id"] = p.player_id.astype(object); z = d[["player_id", "season"]].merge(p, on="player_id", how="left")
        X["s_pick"] = np.log(z.pick.fillna(260).values) * np.exp(-X.q_n.values / 16); X["s_young"] = np.exp(-X.q_n.values / 16); X["s_exp"] = (z.season - z.yr).clip(0, 12).fillna(6).values
    more = ["imp", "spr", "home", "dome", "total", "oimp", "t_att", "t_car", "t_ptd", "t_rtd", "qb_start", "q_new", "snap_ew", "snap_l3", "snap_std", "snap_last", "questionable", "practice", "listed", "missed", "since", "games_played_std", "prior_yr_games", "n_past", "vacated_target_share", "attempts_ew", "attempts_l3", "offense_pct", "ppr", "T_att"]
    for c in ("home", "dome", "total", "oimp"):
        if c not in d: d = d.merge(t[T + [c]], on=T, how="left")
    y = d[K].merge(g[K + C], on=K, how="left")[C].fillna(0).add_prefix("y_"); return pd.concat([d[K + ["team", "opp"] + more], X, y], axis=1)


SMALL = dict(max_iter=120, learning_rate=.05, max_leaf_nodes=8, min_samples_leaf=40, l2_regularization=1., random_state=7)
def walk(d, y, X, first, w=None, kind="both", on=None, loss="squared_error", alpha=30.):
    o = pd.Series(np.nan, index=d.index); on = pd.Series(True, index=d.index) if on is None else on
    for s in range(first, LAST + 1):
        tr, te = d.index[(d.season < s) & on & y.notna()], d.index[d.season == s]; W = None if w is None else w[tr]; p = []
        if kind != "line": p.append(GB(loss=loss, **SMALL).fit(d.loc[tr, X], y[tr], sample_weight=W).predict(d.loc[te, X]))
        if kind != "trees": m, sd = d.loc[tr, X].mean().fillna(0), d.loc[tr, X].std().replace(0, 1).fillna(1); f = lambda q: ((q[X].fillna(m) - m) / sd).clip(-4, 4); p.append(Ridge(alpha).fit(f(d.loc[tr]), y[tr], sample_weight=W).predict(f(d.loc[te])))
        o[te] = np.mean(p, axis=0)
    return o


def build(d, kind="both"):
    """step by step (steps), and a fit straight on the points from the same inputs (straight); the number is their average"""
    d = d.copy(); new = [c for c in d if c.startswith("s_")]; P = pd.DataFrame(index=d.index); rate = lambda top, bot, X, k=kind: walk(d, top / bot.clip(lower=1), X, FIRST + 1, w=bot.clip(lower=0), on=bot > 0, kind=k)
    who = ["qb_start", "q_new", "snap_ew", "snap_l3", "snap_std", "snap_last", "questionable", "practice", "missed", "since", "games_played_std", "prior_yr_games", "n_past", "q_n", "attempts_ew", "attempts_l3", "week", "spr"]
    P["share"] = walk(d, d.y_db / d.y_t_db.where(d.y_t_db > 0).fillna(40), who, FIRST + 1, kind="trees").clip(0, 1); ln = ["imp", "spr", "total", "home", "dome"]
    P["t_db"] = walk(d, d.y_t_db.where(d.y_t_db > 0), ["o_g_db", "d_g_db", "o_g_plays", "d_g_plays", "q_db", "t_att", "q_scram", "q_sack", "q_new"] + ln, FIRST + 1, on=d.qb_start > 0, kind="line"); P["db"] = P.share * P.t_db
    P["sack"], P["scram"] = rate(d.y_sacks, d.y_db, ["q_sack", "d_sack", "q_depth", "q_scram"] + ln, "line").clip(0, .3), rate(d.y_scr, d.y_db, ["q_scram", "d_scram", "q_ryd", "q_sack", "spr", "n_past"], "line").clip(0, .3); P["att"] = P.db * (1 - P.sack - P.scram)
    P["des"] = (walk(d, d.y_des, ["q_des", "q_des_y", "q_ryd", "o_g_des", "qb_start", "spr", "imp", "snap_ew", "n_past", "week"], FIRST + 1)).clip(lower=0) ; d = d.join(P[["share", "att", "db", "des"]].add_prefix("p_"))
    th = ["q_ypa", "q_worth", "q_good", "q_cpoe", "q_depth", "q_deep", "d_ypa", "d_worth", "d_good", "d_deep", "q_new", "q_n", "vacated_target_share", "missed", "week"] + ln + new; P["ypa"] = rate(d.y_pyd, d.y_att, th); P["intr"] = rate(d.y_ints, d.y_att, ["q_intr", "d_intr", "q_cpoe", "q_depth", "q_worth", "q_n"] + ln, "line")
    P["tdr"] = rate(d.y_ptd, d.y_att, ["q_tdr", "d_tdr", "q_worth", "d_worth", "t_ptd", "q_ypa", "q_n"] + ln + new, "line"); d["p_runs"] = P.des + P.db * P.scram
    P["ryd"] = walk(d, d.y_ryd, ["p_runs", "p_share", "q_ryd", "q_scr_y", "q_des_y", "q_scram", "d_scram", "d_g_ryd", "o_g_ryd", "spr", "n_past"] + new, FIRST + 2); P["rtd"] = walk(d, d.y_rtd, ["p_runs", "q_rtd", "q_des_gl", "run_td", "q_des", "d_g_rtd", "t_rtd", "p_share", "imp", "spr"], FIRST + 2, kind="line").clip(lower=0)
    P["pyd"], P["ptd"], P["ints"] = P.att * P.ypa, P.att * P.tdr, P.att * P.intr; P["steps"] = sum(P[k] * v for k, v in POINTS.items()); d["steps"] = P.steps
    X = ["steps", "p_share", "q_worth", "q_good", "q_ryd", "q_ypa", "q_tdr", "d_worth", "d_tdr", "d_g_ryd", "d_sack", "q_sack", "q_new", "n_past", "q_n", "missed", "week", "qb_start"] + ln + new; P["straight"] = walk(d, d.ppr, [x for x in X if x != "steps"] + ["snap_ew", "questionable"], FIRST + 2)
    return d[K + ["ppr"]].join(P)


def leak():
    """everything of 2019 Week 10 changed: no input of any game up to that week may move, and Week 11's must"""
    global pd; a = frame(); real = pd.read_pickle
    def bent(f, *x, **k):
        q = real(f, *x, **k)
        if "qbg_2019" in str(f): m = q.week == 10; c = [z for z in C if z in q]; q[c] = q[c].astype(float); q.loc[m, c] = q.loc[m, c] * 2 + 3
        return q
    csv = pd.read_csv
    def bent_csv(f, *x, **k):
        q = csv(f, *x, **k)
        if "stats_2019" in str(f): m = q.week == 10; c = ["passing_yards", "passing_tds", "passing_interceptions", "rushing_yards", "rushing_tds", "attempts"]; q[c] = q[c].astype(float); q.loc[m, c] = q.loc[m, c] * 2 + 3
        return q
    pd.read_pickle, pd.read_csv = bent, bent_csv; b = frame(); pd.read_pickle, pd.read_csv = real, csv; X = [c for c in a if c[:2] in ("q_", "d_", "o_") or c == "run_td"]; ch = ((a[X].astype(float) - b[X].astype(float)).abs() > 1e-9).any(axis=1)
    early, nxt = (a.season < 2019) | ((a.season == 2019) & (a.week <= 10)), (a.season == 2019) & (a.week == 11); print(f"{len(X)} inputs; {int(early.sum())} rows up to 2019 Week 10, moved {int(ch[early].sum())}; Week 11: {int(ch[nxt].sum())} of {int(nxt.sum())} moved"); ok = ch[early].sum() == 0 and ch[nxt].sum() > 20; print("ok" if ok else "FAIL"); sys.exit(not ok)


if __name__ == "__main__":
    if ARGS[0] == "--leak": leak()
    o = {}; o.update({a.split("=")[0]: float(a.split("=")[1]) for a in ARGS[1:]}); d = frame(**o); P = build(d); P = P[P.season >= START]; assert P.steps.notna().all(); P.to_pickle(ARGS[0]); P["both"] = (P.steps + P.straight) / 2; q = P[P.season <= 2021]
    print(ARGS[1:], len(P), "rows | 2016-2021:", len(q), "squared error " + ", ".join(f"{c} {((q[c] - q.ppr) ** 2).mean():.2f}" for c in ("steps", "straight", "both")), "| average", round(q.both.mean(), 2), "for", round(q.ppr.mean(), 2))
