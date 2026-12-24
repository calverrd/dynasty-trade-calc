#!/usr/bin/env python3
"""Who was missing beside him. For every forecast in role_v3's frame (LAB_DIR/role_new.pkl: a player after a game), from games up to that one only:
 x_exit      he left this game hurt (a play-by-play injury note, no return note, and a snap share under 75% of his average before it)
 ab_r_* / ab_t_*  carry / target share normally held by RB (rush) or RB-WR-TE (targets) teammates who didn't play, averaged over his last game, last 4, season.
             A teammate's normal share: his own average in games he played for the team up to now, shrunk n / (n + 2). He has to be on the team's roster file that week.
 mh_r / mh_t the same shares for teammates who left THIS game hurt
And the ten averages again with his own hurt exits left out (…_x), when he has any other game. Writes LAB_DIR/role_mates.pkl"""
import os
import numpy as np, pandas as pd
LAB = os.environ["LAB_DIR"]; RAW = os.environ["RAW_DIR"]
TEAM = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "LA"}
A = pd.read_pickle(f"{LAB}/role_new.pkl").sort_values(["player_id", "season", "week"]).reset_index(drop=True)
X = pd.read_pickle(f"{LAB}/exits.pkl")
A = A.merge(X[["season", "week", "player_id", "at", "back"]], on=["season", "week", "player_id"], how="left")
g = A.groupby(["player_id", "season"], sort=False)
prev = g.snpp.transform(lambda x: x.shift(1).expanding().mean())
py = A.groupby(["player_id"]).py_snp.transform("first")
norm = prev.fillna(A.py_snp)     # his average before this game; last season's in Week 1
A["x_exit"] = (A["at"].notna() & ~(A.back > 0) & (A.snpp < 0.75 * norm.fillna(1e9)) & norm.notna()).astype(float)
# averages without his hurt exits
IN = ["snpp", "rsh", "tsh", "aysh", "ppr"]
for c in IN:
    v = A[c].where(A.x_exit == 0)
    A[c + "_4x"] = v.groupby([A.player_id, A.season]).transform(lambda x: x.rolling(4, min_periods=1).mean()).fillna(A[c + "_4"])
    A[c + "_sx"] = v.groupby([A.player_id, A.season]).transform(lambda x: x.expanding().mean()).fillna(A[c + "_s"])
ro = pd.concat([pd.read_csv(f"{RAW}/ros_{y}.csv", low_memory=False, usecols=["season", "team", "gsis_id", "week", "status"]) for y in range(2013, 2027)])
ro["team"] = ro.team.replace(TEAM); ro = ro[~ro.status.isin(["CUT", "UFA", "RFA", "RET", "TRD", "TRC", "TRT", "NWT"])]
on = {}
for r in ro.itertuples(index=False): on.setdefault((r.season, r.team, r.week), set()).add(r.gsis_id)
out = {}
A["tm"] = A.team.replace(TEAM)
for (s, t), d in A.groupby(["season", "tm"]):
    P = {p: q for p, q in d.groupby("player_id")}; W = sorted(d.week.unique())
    for w in W:
        have = on.get((s, t, w), set()); now = [p for p, q in P.items() if (q.week == w).any()]
        norm_ = {}
        for p, q in P.items():
            q = q[(q.week <= w)]; q2 = q[q.x_exit == 0]; q2 = q2 if len(q2) else q
            if len(q2): n = len(q2); norm_[p] = (q.position.iloc[-1], q2.rsh.mean() * n / (n + 2), q2.tsh.mean() * n / (n + 2), set(q.week))
        hurt = {p for p in now if P[p].x_exit[P[p].week == w].iloc[0] > 0}
        for i in now:
            q = P[i]; gw = list(q.week[q.week <= w])
            ar, at = [], []
            for u in gw[-17:]:
                r_ = t_ = 0.0
                for j, (pj, rj, tj, wj) in norm_.items():
                    if j != i and u not in wj and j in have:
                        r_ += rj if pj == "RB" else 0; t_ += tj
                ar.append(r_); at.append(t_)
            hr = sum(norm_[j][1] for j in hurt if j != i and norm_[j][0] == "RB"); ht = sum(norm_[j][2] for j in hurt if j != i)
            out[(i, s, w)] = (ar[-1], np.mean(ar[-4:]), np.mean(ar), at[-1], np.mean(at[-4:]), np.mean(at), hr, ht)
C = ["ab_r_1", "ab_r_4", "ab_r_s", "ab_t_1", "ab_t_4", "ab_t_s", "mh_r", "mh_t"]
M = pd.DataFrame([(*k, *v) for k, v in out.items()], columns=["player_id", "season", "week"] + C)
A = A.merge(M, on=["player_id", "season", "week"], how="left"); A[C] = A[C].fillna(0.0)
A.to_pickle(f"{LAB}/role_mates.pkl")
print(len(A), "rows; hurt exits by season"); print(A.groupby("season").x_exit.agg(["sum", "mean"]).round(4).T.to_string()); print(A[C].describe().round(3).to_string()); print("teammate hurt this game, share of rows:", (A.mh_t + A.mh_r > 0.05).mean().round(3))
