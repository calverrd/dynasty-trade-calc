#!/usr/bin/env python3
"""A weekly projection built step by step, the way many analysts do it: how often his team throws and runs, his share of the targets and carries, what he does with each, his touchdowns,
then the points. Only numbers known before the game; each season from the seasons before it (from 2013). PLAN.md has the test.
usage: RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab python3 steps.py OUT.pkl     2026 is never read"""
import os, sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor as GB
from sklearn.linear_model import Ridge
H = os.path.expanduser; RAW, LAB = (H(os.environ[k]) for k in ("RAW_DIR", "LAB_DIR")); K = ["season", "week", "player_id"]; T = ["season", "week", "team"]; LAST, FIRST, START = 2025, 2013, 2016
MOVED = {"OAK": "LV", "SD": "LAC", "STL": "LA"}      # the schedule file keeps the old names, the stats file doesn't
HALF_T, HALF_P = 6, 8                        # how fast a team's and a man's past fades, in games. Hand-set before any run: a team changes faster than a man's hands (NUMBERS N352)
SHRINK = {"ypt": 60, "cr": 40, "ypc": 80, "ypa": 200, "intr": 300, "xtt": 60, "xtc": 60}      # this many targets, carries or throws of the average man are added to his own record. Hand-set at about half a starter's season (N352)
GBK = dict(max_iter=150, learning_rate=.05, max_leaf_nodes=12, min_samples_leaf=60, l2_regularization=1., random_state=7)      # one setting for every step, about the live model's own; not tuned


def ew(d, by, cols, half):
    """the average of the games before this one, later ones counting more; the seasons run on into each other"""
    d = d.sort_values(["season", "week"]); return d.groupby(by, sort=False)[cols].transform(lambda s: s.shift().ewm(halflife=half, min_periods=1).mean()).reindex(d.index)


def load():
    yrs = range(FIRST - 1, LAST + 1); S = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False) for y in yrs]); S = S[S.season_type == "REG"].rename(columns={"passing_interceptions": "ints"})
    c = ["targets", "receptions", "receiving_yards", "receiving_tds", "carries", "rushing_yards", "rushing_tds", "attempts", "passing_yards", "passing_tds", "ints", "receiving_air_yards"]; S[c] = S[c].fillna(0); S = S[K + ["team", "opponent_team"] + c]
    E = pd.concat([pd.read_csv(f"{RAW}/ep_{y}.csv", low_memory=False) for y in yrs]); E = E[E.season.notna()][K + ["rec_touchdown_exp", "rush_touchdown_exp"]].rename(columns={"rec_touchdown_exp": "xrt", "rush_touchdown_exp": "xct"}).drop_duplicates(K); E["week"] = E.week.astype(int)
    S = S.merge(E, on=K, how="left").fillna({"xrt": 0, "xct": 0}).reset_index(drop=True); return S


def teams(S):
    """each team's throws, runs and touchdowns a game, from its own past, what the other team allows, and the betting line"""
    t = S.groupby(T + ["opponent_team"], as_index=False)[["attempts", "carries", "passing_tds", "rushing_tds", "passing_yards", "xrt", "xct"]].sum(); c = ["attempts", "carries", "passing_tds", "rushing_tds", "passing_yards"]
    t[["o_" + x for x in c]] = ew(t, "team", c, HALF_T); t[["d_" + x for x in c]] = ew(t, "opponent_team", c, HALF_T)
    g = pd.read_csv(f"{RAW}/games.csv", low_memory=False); g = g[(g.game_type == "REG") & g.season.between(FIRST - 1, LAST)].replace({"home_team": MOVED, "away_team": MOVED}); a = []
    for me, s in (("home_team", 1), ("away_team", -1)): a.append(pd.DataFrame({"season": g.season, "week": g.week, "team": g[me], "spread": s * g.spread_line, "total": g.total_line, "home": (s > 0) * 1.0, "dome": g.roof.isin(["dome", "closed"]) * 1.0}))
    t = t.merge(pd.concat(a), on=T, how="left"); t["imp"] = (t.total + t.spread) / 2; t["oimp"] = (t.total - t.spread) / 2; X = ["o_" + x for x in c] + ["d_" + x for x in c] + ["spread", "total", "imp", "oimp", "home", "dome"]; assert t[X].notna().mean().min() > .97
    for y, n in (("attempts", "t_att"), ("carries", "t_car"), ("passing_tds", "t_ptd"), ("rushing_tds", "t_rtd")):
        t[n] = np.nan
        for s in range(FIRST + 1, LAST + 1):
            tr = t[(t.season < s) & (t.season >= FIRST)].dropna(subset=X); te = t[t.season == s]; m, sd = tr[X].mean(), tr[X].std(); t.loc[te.index, n] = Ridge(10.).fit((tr[X] - m) / sd, tr[y]).predict(((te[X].fillna(m)) - m) / sd)
    return t


def men(S, t):
    """his own past: shares of the team's targets, carries, air yards and likely touchdowns, and what he makes of each chance, pulled toward the average man"""
    S = S.merge(t[T + ["attempts", "carries", "xrt", "xct"]].rename(columns={"attempts": "T_att", "carries": "T_car", "xrt": "T_xrt", "xct": "T_xct"}), on=T, how="left"); q = S[S.targets + S.carries + S.attempts > 0].copy(); return q


def rows():
    S = load(); t = teams(S); X = pd.read_pickle(LAB + "/xframe.pkl"); X = X[X.season.between(FIRST, LAST)].reset_index(drop=True); X["player_id"] = X.player_id.astype(object); S["player_id"] = S.player_id.astype(object)
    c = ["targets", "receptions", "receiving_yards", "receiving_tds", "carries", "rushing_yards", "rushing_tds", "attempts", "passing_yards", "passing_tds", "ints", "xrt", "xct", "receiving_air_yards"]
    d = X.merge(S[K + c], on=K, how="left").merge(t[T + ["attempts", "carries", "xrt", "xct", "t_att", "t_car", "t_ptd", "t_rtd", "d_passing_yards", "d_attempts", "imp", "spread"]].rename(columns={"attempts": "T_att", "carries": "T_car", "xrt": "T_xrt", "xct": "T_xct", "spread": "spr"}), on=T, how="left"); assert len(d) == len(X)
    d[c] = d[c].fillna(0); a = pd.concat([d[K + ["position"] + c + ["T_att", "T_car", "T_xrt", "T_xct"]]]); a["xrs"], a["xcs"] = a.xrt / a.T_xrt.clip(lower=.3), a.xct / a.T_xct.clip(lower=.3); e = ew(a, "player_id", c + ["xrs", "xcs"], HALF_P); d["xrs"], d["xcs"] = e.xrs, e.xcs
    d["n_past"] = d.sort_values(["season", "week"]).groupby("player_id").cumcount()
    gr = a.sort_values(["season", "week"]).groupby("player_id", sort=False)[c].transform(lambda s: s.shift().ewm(halflife=2 * HALF_P, min_periods=1, adjust=True).mean()).reindex(d.index).fillna(0); w = np.minimum(d.n_past, 2 * HALF_P / np.log(2))      # about how many games are in that average
    for nm, top, bot in (("cr", "receptions", "targets"), ("ypt", "receiving_yards", "targets"), ("ypc", "rushing_yards", "carries"), ("ypa", "passing_yards", "attempts"), ("intr", "ints", "attempts"), ("xtt", "xrt", "targets"), ("xtc", "xct", "carries")):
        m = d[(d.season < START)].groupby("position")[[top, bot]].sum(); base = d.position.map(m[top] / m[bot].clip(lower=1)); d["r_" + nm] = (gr[top] * w + SHRINK[nm] * base) / (gr[bot] * w + SHRINK[nm])
    d["adot"] = (gr.receiving_air_yards * w + 30 * 8) / (gr.targets * w + 30); d["d_ypa"] = d.d_passing_yards / d.d_attempts; return d


SH = ["target_share_ew", "target_share_l3", "target_share_l4", "target_share_std", "ay_share_ew", "ay_share_l4", "carry_share_ew", "carry_share_l3", "carry_share_l4", "carry_share_std", "snap_ew", "snap_l3", "snap_l4", "snap_std", "xrs", "xcs", "vacated_target_share", "vacated_carry_share", "tier_t", "tier_c",
      "questionable", "games_played_std", "prior_yr_games", "prior_yr_xfp", "n_past", "attempts_ew", "attempts_l3", "isQB", "isRB", "isWR", "spr", "imp", "week"]


def build(d):
    tgt = {"tshare": (d.targets / d.T_att.clip(lower=10), SH, None), "cshare": (d.carries / d.T_car.clip(lower=8), SH, None), "pshare": (d.attempts / d.T_att.clip(lower=10), SH, None)}; P = pd.DataFrame(index=d.index)
    def walk(y, X, w=None, loss="squared_error", on=None, first=FIRST + 1):
        o = pd.Series(np.nan, index=d.index); on = pd.Series(True, index=d.index) if on is None else on
        for s in range(first + 1, LAST + 1):
            tr, te = d.index[(d.season < s) & (d.season >= first) & on], d.index[(d.season == s) & on]; o[te] = GB(loss=loss, **GBK).fit(Z.loc[tr, X], y[tr], sample_weight=None if w is None else w[tr]).predict(Z.loc[te, X])
        return o
    Z = d; qb = d.position == "QB"
    P["ts"], P["cs"] = walk(*tgt["tshare"][:2]).clip(lower=0), walk(*tgt["cshare"][:2]).clip(lower=0); P["ps"] = walk(*tgt["pshare"][:2], on=qb).clip(lower=0).fillna(0)
    P["p_tgt"], P["p_car"], P["p_att"] = P.ts * d.t_att, P.cs * d.t_car, P.ps * d.t_att
    Z = d.join(P); two = FIRST + 2; R = ["position_n", "imp", "spr", "d_ypa", "adot", "week"]; Z["position_n"] = d.position.map({"QB": 0, "RB": 1, "WR": 2, "TE": 3}); rec, run = (d.targets > 0) & P.p_tgt.notna(), (d.carries > 0) & P.p_car.notna()
    def rate(top, bot, X, on):      # learned on the men who had a chance, each counted by how many; then asked of everyone
        o = pd.Series(np.nan, index=d.index); y = (top / bot.clip(lower=1))
        for s in range(two + 1, LAST + 1): tr, te = d.index[(d.season < s) & (d.season >= two) & on], d.index[d.season == s]; o[te] = GB(**{**GBK, "max_iter": 60, "max_leaf_nodes": 6, "min_samples_leaf": 300}).fit(Z.loc[tr, X], y[tr], sample_weight=bot[tr]).predict(Z.loc[te, X])
        return o
    P["cr"], P["ypt"] = rate(d.receptions, d.targets, R + ["r_cr", "r_ypt"], rec), rate(d.receiving_yards, d.targets, R + ["r_ypt", "r_cr"], rec); P["ypc"] = rate(d.rushing_yards, d.carries, R + ["r_ypc"], run)
    th = qb & (d.attempts > 0); P["ypa"], P["intr"] = rate(d.passing_yards, d.attempts, ["imp", "spr", "d_ypa", "r_ypa", "r_intr", "week"], th).where(qb, 0), rate(d.ints, d.attempts, ["imp", "spr", "r_ypa", "r_intr", "week"], th).where(qb, 0)
    Z = d.join(P); Z["position_n"] = d.position.map({"QB": 0, "RB": 1, "WR": 2, "TE": 3})
    P["rtd"] = walk(d.receiving_tds, ["p_tgt", "ts", "xrs", "r_xtt", "adot", "t_ptd", "imp", "position_n"], loss="poisson", first=two, on=P.p_tgt.notna()); P["ctd"] = walk(d.rushing_tds, ["p_car", "cs", "xcs", "r_xtc", "t_rtd", "imp", "spr", "position_n"], loss="poisson", first=two, on=P.p_car.notna())
    P["ptd"] = walk(d.passing_tds, ["p_att", "t_ptd", "r_ypa", "imp", "spr"], loss="poisson", first=two, on=qb & P.p_att.notna()).where(qb, 0)
    P["p_rec"], P["p_ryd"], P["p_cyd"], P["p_pyd"], P["p_int"] = P.p_tgt * P.cr, P.p_tgt * P.ypt, P.p_car * P.ypc, P.p_att * P.ypa, P.p_att * P.intr
    P["steps"] = P.p_rec + .1 * P.p_ryd + 6 * P.rtd + .1 * P.p_cyd + 6 * P.ctd + .04 * P.p_pyd + 4 * P.ptd - 2 * P.p_int; return P


if __name__ == "__main__":
    d = rows(); P = build(d); out = d[K + ["position", "ppr", "targets", "carries", "attempts"]].join(P); out = out[out.season >= START]; assert out.steps.notna().all(), out.steps.isna().sum(); out.to_pickle(sys.argv[1]); print(len(out), "rows,", out.season.min(), "to", out.season.max())
    q = out[out.season <= 2021]; say = lambda a, b: f"{np.corrcoef(a, b)[0, 1]:.3f}"      # the check reads 2016-2021 only
    print("2016-2021, how close each step comes (correlation): targets", say(q.p_tgt, q.targets), " carries", say(q.p_car, q.carries), " a quarterback's throws", say(q.p_att[q.position == "QB"], q.attempts[q.position == "QB"]), "| average:", ", ".join(f"{a} {q[b].mean():.2f} for {q[a].mean():.2f}" for a, b in (("targets", "p_tgt"), ("carries", "p_car"), ("ppr", "steps"))))
