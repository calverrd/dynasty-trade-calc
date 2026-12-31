"""Shared by the weekly projection tests: stack_lab's rows, the live form, and the new inputs. SL = a folder holding stack_lab's and role_v3's scripts."""
import os, sys
sys.path[:0] = [os.environ["SL"]]; ARGV = sys.argv[:]; sys.argv = sys.argv[:1]
from mixlib import *        # slib: load, rep, ss, LINE, frame; plib: POS, BLEND
from join import sleeper
K3 = ["season", "week", "player_id"]
MATES = ["mt_now_t", "mt_now_r", "mt_was_t", "mt_was_r", "mt_d_t", "mt_d_r", "mt_d_pos"]                         # wkfeat.py: teammates ruled out, now and in his last 4
SUMS = ["c_tdgap", "c_ygap", "c_ptdgap", "tm_td", "tm_py", "tm_sl", "c_tsh", "c_rsh", "c_ssh", "c_tshd", "c_rshd"]  # Sleeper's numbers added up by team, and his share
GROUP = ["prk", "pgrp"]                                                                                          # his rank at his position on his team, the rest of the group's points
QBF = ["same", "qb_d", "qb_sl"]                                                                                  # his team's QB this week against its QBs so far
REST = ["rest", "opp_rest"]; EDGE = ["edge", "edge_sh"]; OTHER = ["op_sl", "op_td", "op_ru"]; EXITS = ["ex_last", "ex_n4", "snap_dx", "tsh_dx", "rsh_dx", "ppr_dx"]; DEF = ["od_db", "od_lb", "od_dl", "ol_out"]
NEW = MATES + SUMS + GROUP + QBF + REST       # the frozen set (PLAN.md, part W)
SC = ["s_rec_tgt", "s_rec_yd", "s_rec_td", "s_rush_att", "s_rush_td", "s_pass_yd", "s_pass_td"]


def feed():
    """Sleeper's whole feed, one row a projected player: every team-level input is made from this and nothing else (never from who played)"""
    S = sleeper(); S = S[["season", "week", "sid", "spos", "steam", "sl"] + [c for c in SC if c in S]].copy(); S[[c for c in SC if c in S]] = S[[c for c in SC if c in S]].fillna(0.0); return S[S.steam.notna()].reset_index(drop=True)


def context(G, S):
    """G (sl, line parts, builder inputs) with the team inputs worked out from the feed S"""
    S = S.copy(); K = ["season", "week", "steam"]; S["td"] = S.s_rush_td + S.s_rec_td; S["pos2"] = S.spos.replace({"FB": "RB"})
    T = S.groupby(K).agg(tm_td=("td", "sum"), tm_tgt=("s_rec_tgt", "sum"), tm_ry=("s_rec_yd", "sum"), tm_py=("s_pass_yd", "sum"), tm_ru=("s_rush_att", "sum"), tm_ptd=("s_pass_td", "sum"), tm_rtd=("s_rec_td", "sum"), tm_sl=("sl", "sum")).reset_index()
    S["prk"] = S.groupby(K + ["pos2"]).sl.rank(ascending=False, method="first"); S["pgrp"] = S.groupby(K + ["pos2"]).sl.transform("sum") - S.sl
    q = S[S.pos2 == "QB"].sort_values("sl", ascending=False).drop_duplicates(K).sort_values(["steam", "season", "week"]); prev = q.groupby(["steam", "season"]).sid.shift(1); q["same"] = (prev.isna() | (prev == q.sid)).astype(float)
    q["qb_d"] = (q.sl - q.groupby(["steam", "season"]).sl.transform(lambda x: x.shift(1).expanding().mean())).fillna(0.0); q["qb_sl"] = q.sl
    G = G.drop(columns=[c for c in SUMS + GROUP + QBF + OTHER + ["steam", "tm_tgt", "tm_ry", "tm_ru", "tm_ptd", "tm_rtd"] if c in G]).merge(S[["season", "week", "sid", "steam", "prk", "pgrp"]], on=["season", "week", "sid"], how="left").merge(T, on=K, how="left").merge(q[K + ["same", "qb_d", "qb_sl"]], on=K, how="left")
    G["c_tdgap"] = G.implied_team_total - 6.9 * G.tm_td; G["c_ygap"] = G.tm_py - G.tm_ry; G["c_ptdgap"] = G.tm_ptd - G.tm_rtd      # 6.9: points a touchdown is worth with its kick
    for a, b, c in (("c_tsh", "s_rec_tgt", "tm_tgt"), ("c_rsh", "s_rush_att", "tm_ru"), ("c_ssh", "sl", "tm_sl")): G[a] = (G[b].fillna(0) / G[c].replace(0, np.nan)).fillna(0)
    G["c_tshd"] = G.c_tsh - G.target_share_l4.fillna(G.c_tsh); G["c_rshd"] = G.c_rsh - G.carry_share_l4.fillna(G.c_rsh)
    o = T[K + ["tm_sl", "tm_td", "tm_ru"]].set_axis(["season", "week", "o_", "op_sl", "op_td", "op_ru"], axis=1); G["o_"] = G.opp.replace({"LA": "LAR"}); return G.merge(o, on=["season", "week", "o_"], how="left").drop(columns="o_")


def rows():
    d = frame(); F = [c for c in d["F"]]; G = load(); W = pd.read_pickle(LAB + "/wkfeat.pkl").drop_duplicates(K3)
    for x in (G, W): x["player_id"] = x.player_id.astype(object)
    G = context(G.merge(W, on=K3, how="left"), feed()); assert not G.duplicated(K3).any()
    for c, b in (("snap", "snap"), ("tsh", "target_share"), ("rsh", "carry_share"), ("ppr", "ppr")): G[c + "_dx"] = (G[c + "_l4x"] - G[b + "_l4"]).fillna(0)
    if os.path.exists(LAB + "/edge.pkl"):
        E = pd.read_pickle(LAB + "/edge.pkl"); E = E[E.ah == 0]; G["tm"] = G.team.replace({"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"})
        G = G.merge(E[["yr", "w", "tm", "pos", "edge"]].rename(columns={"yr": "season", "w": "week", "pos": "position"}).drop_duplicates(["season", "week", "tm", "position"]), on=["season", "week", "tm", "position"], how="left"); G["edge_sh"] = G.edge * G.c_ssh * 3
    return G.reset_index(drop=True), F


class Fit:
    """(ridge + trees) / 2 on what `base` missed, stack_lab's frozen strengths; one fit usable on any rows"""
    def __init__(s, tr, f, base="inc", a=3000., **k):
        s.f = f; s.R = {}; y = tr.ppr - tr[base]
        for p in POS:
            m = tr.position == p; t = tr[m]; ff = [c for c in f if t[c].notna().any() and t[c].nunique() > 1]; s.R[p] = (ff, make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=a)).fit(t[ff], y[m]))
        q = dict(max_depth=3, learning_rate=.03, max_iter=150, min_samples_leaf=200, l2_regularization=50., random_state=42); q.update(k); s.h = HistGradientBoostingRegressor(**q).fit(tr[f + ["isQB", "isRB", "isWR"]], y)
    def ridge(s, te):
        o = pd.Series(0.0, index=te.index)
        for p in POS:
            m = te.position == p
            if m.any(): o[m] = s.R[p][1].predict(te.loc[m, s.R[p][0]])
        return o
    def __call__(s, te): return (s.ridge(te) + s.h.predict(te[s.f + ["isQB", "isRB", "isWR"]])) / 2
def form(tr, te, f, **k): return te.inc + Fit(tr, f, **k)(te)
def fr(tr, te, f, a=3000.): return Fit(tr, f, a=a, max_iter=1).ridge(te)
def fh(tr, te, f, **k): return pd.Series(Fit(tr, f, **k).h.predict(te[f + ["isQB", "isRB", "isWR"]]), index=te.index)
SETS = {"exits": EXITS, "mates": MATES, "defense out": DEF, "rest": REST, "Sleeper's team sums": SUMS, "edge": EDGE, "his group": GROUP, "his QB": QBF, "the other team": OTHER}
