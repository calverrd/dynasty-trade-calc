#!/usr/bin/env python3
"""The step-by-step projection with a build of its own for each position (PLAN.md): the owner's idea, "Each position might need its own projections model". J165's inputs without pace and weather, learned on that position's games alone; and two additions
that can be put in: every past game weighed by how much that defense gave up to the position (adj), and a straight-line fit averaged with the trees at each share (lin).
Each season from the seasons before it, from 2013; 2026 is never read.
usage: (steps2.py's folders) python3 position.py OUT.pkl QB|RB|WR|TE [adj] [lin]      |  python3 position.py --leak"""
import importlib.util, os, sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor as GB
from sklearn.linear_model import Ridge
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; sys.argv = ["steps2.py"]; s_ = importlib.util.spec_from_file_location("steps2", os.path.join(HERE, "..", "step_by_step_two", "steps2.py")); B = importlib.util.module_from_spec(s_); s_.loader.exec_module(B); A = B.A
B.OFF = {"pace", "weather"}; K, FIRST, LAST, START = A.K, A.FIRST, A.LAST, A.START      # J165: neither helped
SMALL = dict(max_iter=120, learning_rate=.05, max_leaf_nodes=8, min_samples_leaf=40, l2_regularization=1., random_state=7); RATE = {**SMALL, "max_iter": 50, "max_leaf_nodes": 5, "min_samples_leaf": 120}      # a position has a fifth to a third of the games, so smaller trees than J164's (N354)
LINE, PULL, HALF_D = 30., 6, 8      # the straight line's ridge; a defense's allowance is pulled toward the league's by 6 games and fades by half in 8 (N354)
ADJ = ["a_tgt", "a_car", "a_ryd", "a_cyd", "a_ppr", "now_tgt", "now_car", "now_ppr", "now_ryd", "now_cyd"]


def allowed(d):
    """for each man's game: his past targets, carries, yards and points, each game divided by how much that defense had given up to his position against the league's (before that game); and the same ratio for today's defense"""
    y = {"tgt": d.targets, "car": d.carries, "ryd": d.receiving_yards, "cyd": d.rushing_yards, "ppr": d.ppr}; q = pd.DataFrame({**{k: d[k] for k in K + ["opp"]}, **y}, index=d.index); c = list(y); g = q.groupby(["season", "week", "opp"], as_index=False)[c].sum().sort_values(["season", "week"])
    lg = g.groupby(["season", "week"])[c].mean(); lg = lg.shift().ewm(halflife=20, min_periods=1).mean(); m = g[["season", "week"]].merge(lg.reset_index(), on=["season", "week"], how="left")[c].set_axis(g.index)      # the league's average before this week
    past = g.groupby("opp", sort=False)[c].transform(lambda s: s.shift().ewm(halflife=HALF_D, min_periods=1).mean()); n = np.minimum(g.groupby("opp").cumcount(), 12); r = ((past.mul(n, axis=0) + PULL * m).div(n + PULL, axis=0) / m.replace(0, np.nan)).clip(.5, 2).fillna(1); r = r.add_prefix("now_"); g = pd.concat([g[["season", "week", "opp"]], r], axis=1)
    q = q.merge(g, on=["season", "week", "opp"], how="left").set_axis(d.index); z = pd.DataFrame({**{k: q[k] for k in K}, **{"a_" + k: q[k] / q["now_" + k] for k in c}}, index=d.index); e = A.ew(z, "player_id", ["a_" + k for k in c], A.HALF_P); return pd.concat([e, q[["now_" + k for k in c]]], axis=1)[ADJ]


def chain(d, pos, adj=False, lin=False):
    d = d[d.position == pos].copy(); qb = pos == "QB"; d[ADJ] = allowed(d); more = ADJ if adj else []; P = pd.DataFrame(index=d.index)
    body = ["practice", "listed", "missed", "since", "snap_last", "snap_drop", "soft", "joint", "head", "listed_last", "qb_start"]; SH = [c for c in A.SH if c not in ("isQB", "isRB", "isWR")] + [c for c in A.SH if 0]

    def walk(y, X, first=FIRST + 1, on=None, w=None, loss="squared_error", trees=SMALL, line=False):
        o = pd.Series(np.nan, index=d.index); on = pd.Series(True, index=d.index) if on is None else on
        for s in range(first, LAST + 1):
            tr, te = d.index[(d.season < s) & on & y.notna()], d.index[d.season == s]; W = None if w is None else w[tr]; p = GB(loss=loss, **trees).fit(d.loc[tr, X], y[tr], sample_weight=W).predict(d.loc[te, X])
            if line: m, sd = d.loc[tr, X].mean(), d.loc[tr, X].std().replace(0, 1); f = lambda q: ((q[X].fillna(m) - m) / sd).clip(-4, 4); p = (p + Ridge(LINE).fit(f(d.loc[tr]), y[tr], sample_weight=W).predict(f(d.loc[te]))) / 2
            o[te] = p
        return o
    snap = ["snap_ew", "snap_l3", "snap_l4", "snap_std", "vacated_target_share", "vacated_carry_share", "questionable", "games_played_std", "prior_yr_games", "prior_yr_xfp", "n_past", "target_share_ew", "carry_share_ew", "spr", "week"] + body
    d["p_snap"] = walk(d.offense_pct, snap, line=lin).clip(0, 1); d["tps_s"], d["cps_s"], d["snap_up"] = d.tps * d.p_snap, d.cps * d.p_snap, d.p_snap - d.snap_ew; X = SH + ["p_snap", "tps_s", "cps_s", "snap_up", "practice", "missed", "since", "qb_start", "q_new"] + more; two = FIRST + 2
    P["ts"] = 0. if qb else walk(d.targets / d.T_att.clip(lower=10), X, first=two, line=lin).clip(lower=0); P["cs"] = walk(d.carries / d.T_car.clip(lower=8), X, first=two, line=lin).clip(lower=0); P["ps"] = walk(d.attempts / d.T_att.clip(lower=10), X, first=two, line=lin).clip(lower=0) if qb else 0.
    P["p_tgt"], P["p_car"], P["p_att"] = P.ts * d.t_att, P.cs * d.t_car, P.ps * d.t_att; d = d.join(P[["ts", "cs", "ps", "p_tgt", "p_car", "p_att"]]); R = ["imp", "spr", "d_ypa", "adot", "week", "q_ypa", "q_new"] + (["now_ryd", "now_cyd", "a_ryd", "a_cyd"] if adj else []); rate = lambda top, bot, X: walk(top / bot.clip(lower=1), X, first=two, on=bot > 0, w=bot, trees=RATE)
    zero = pd.Series(0., index=d.index); P["cr"], P["ypt"] = (zero, zero) if qb else (rate(d.receptions, d.targets, R + ["r_cr", "r_ypt"]), rate(d.receiving_yards, d.targets, R + ["r_ypt", "r_cr"])); P["ypc"] = rate(d.rushing_yards, d.carries, R + ["r_ypc"]) if pos in ("QB", "RB") else (d.r_ypc)
    P["ypa"], P["intr"] = (rate(d.passing_yards, d.attempts, ["imp", "spr", "d_ypa", "r_ypa", "r_intr", "week"] + (["now_ppr"] if adj else [])), rate(d.ints, d.attempts, ["imp", "spr", "r_ypa", "r_intr", "week"])) if qb else (zero, zero)
    td = lambda y, X: walk(y, X, first=FIRST + 3, loss="poisson"); P["rtd"] = zero if qb else td(d.receiving_tds, ["p_tgt", "ts", "xrs", "r_xtt", "adot", "t_ptd", "imp"] + (["now_ppr"] if adj else [])); P["ctd"] = td(d.rushing_tds, ["p_car", "cs", "xcs", "r_xtc", "t_rtd", "imp", "spr"] + (["now_ppr"] if adj else [])) if pos in ("QB", "RB") else d.p_car * d.r_xtc
    P["ptd"] = td(d.passing_tds, ["p_att", "t_ptd", "r_ypa", "imp", "spr"]) if qb else zero; P["p_rec"], P["p_ryd"], P["p_cyd"], P["p_pyd"], P["p_int"] = P.p_tgt * P.cr, P.p_tgt * P.ypt, P.p_car * P.ypc, P.p_att * P.ypa, P.p_att * P.intr
    P["steps"] = P.p_rec + .1 * P.p_ryd + 6 * P.rtd + .1 * P.p_cyd + 6 * P.ctd + .04 * P.p_pyd + 4 * P.ptd - 2 * P.p_int; out = d[K + ["position", "ppr", "targets", "carries", "attempts", "offense_pct", "p_snap"]].join(P.drop(columns=["ts", "cs", "ps"])); out = out[out.season >= START]; assert out.steps.notna().all(), out.steps.isna().sum(); return out


def leak():
    """everything of 2019 Week 10 scrambled: no defense's ratio and no man's adjusted past may move up to that week, and Week 11's must"""
    d = B.rows(); ok = True
    for pos in ("QB", "RB", "WR", "TE"):
        q = d[d.position == pos].copy(); a = allowed(q); m = (q.season == 2019) & (q.week == 10); c = ["targets", "carries", "receiving_yards", "rushing_yards", "ppr"]; q[c] = q[c].astype(float); q.loc[m, c] = q.loc[m, c] * 2 + 3; b = allowed(q); ch = (a.fillna(-9) - b.fillna(-9)).abs() > 1e-9; early = (q.season < 2019) | ((q.season == 2019) & (q.week <= 10))
        bad, late = int(ch[early].any(axis=1).sum()), int(ch[(q.season == 2019) & (q.week == 11)].any(axis=1).sum()); print(f"{pos}: {int(early.sum())} rows up to 2019 Week 10, moved {bad}; Week 11: {late} moved; today's ratio runs {a.now_ppr.quantile(.05):.2f} to {a.now_ppr.quantile(.95):.2f}"); ok &= bad == 0 and late > 20
    print("ok" if ok else "FAIL"); sys.exit(not ok)


if __name__ == "__main__":
    if ARGS[0] == "--leak": leak()
    out = chain(B.rows(), ARGS[1], "adj" in ARGS[2:], "lin" in ARGS[2:]); out.to_pickle(ARGS[0]); q = out[out.season <= 2017]; print(ARGS[1], ARGS[2:], len(out), "rows | 2016-2017: squared error", round(((q.steps - q.ppr) ** 2).mean(), 3), "average", round(q.steps.mean(), 2), "for", round(q.ppr.mean(), 2), "| snaps", round(q[["p_snap", "offense_pct"]].corr().iloc[0, 1], 3))
