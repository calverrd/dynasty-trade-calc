#!/usr/bin/env python3
"""New inputs for the weekly projection, one row a player-game of stack_lab's frame (LAB_DIR/xframe.pkl), known before kickoff:
 ex_last      he left his last game hurt (exits.py: a play-by-play injury note, no return note, snap share under 75% of his average before it)
 ex_n4        how many of his last 4 games ended that way; and last-4 / season averages of snap, target share, carry share and points with those games left out (…_x)
 mt_now_*     target / carry share normally held by teammates ruled out of THIS game (Out or Doubtful on the final report, or on a reserve list)
 mt_was_*     the same, averaged over his own last 4 games (who really missed them); mt_d_* = now - was: a teammate back is negative
 od_db / od_lb / od_dl   snap share normally held by the opponent's defenders ruled out of this game, by group; ol_out = his own line's; each minus the team's season average
 rest, opp_rest          days since the last game, each side
Writes LAB_DIR/wkfeat.pkl"""
import os
import numpy as np, pandas as pd
LAB = os.environ["LAB_DIR"]; RAW = os.environ["RAW_DIR"]
TEAM = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "LA"}
Y = range(2013, 2027)
X = pd.read_pickle(f"{LAB}/xframe.pkl")[["player_id", "season", "week", "team", "opp", "position", "ppr", "onfield"]].copy(); X["team"] = X.team.replace(TEAM); X["opp"] = X.opp.replace(TEAM)
ids = pd.read_csv(f"{RAW}/db_playerids.csv", low_memory=False).dropna(subset=["pfr_id", "gsis_id"]).drop_duplicates("pfr_id"); pl = pd.read_csv(f"{RAW}/players.csv", low_memory=False).dropna(subset=["pfr_id", "gsis_id"]).drop_duplicates("pfr_id")
m = {**dict(zip(pl.pfr_id, pl.gsis_id)), **dict(zip(ids.pfr_id, ids.gsis_id))}
sn = pd.concat([pd.read_csv(f"{RAW}/snaps_{y}.csv", low_memory=False) for y in Y]); sn = sn[sn.game_type == "REG"]; sn["player_id"] = sn.pfr_player_id.map(m); sn = sn.dropna(subset=["player_id"]); sn["team"] = sn.team.replace(TEAM)
st = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "season", "week", "season_type", "team", "position", "target_share", "carries", "targets", "attempts"]) for y in Y]); st = st[(st.season_type == "REG")]; st["team"] = st.team.replace(TEAM)
st["tsh"] = st.target_share.fillna(0); st["rsh"] = (st.carries.fillna(0) / st.groupby(["season", "week", "team"]).carries.transform("sum")).fillna(0)
ro = pd.concat([pd.read_csv(f"{RAW}/ros_{y}.csv", low_memory=False, usecols=["season", "team", "gsis_id", "week", "status", "position"]) for y in Y]); ro["team"] = ro.team.replace(TEAM); ro = ro.dropna(subset=["gsis_id"])
inj = pd.concat([pd.read_csv(f"{RAW}/inj_{y}.csv", low_memory=False, usecols=["season", "week", "team", "gsis_id", "report_status", "position"]) for y in Y]).dropna(subset=["gsis_id"]); inj["team"] = inj.team.replace(TEAM)
RES = {"RES", "PUP", "NFI", "SUS", "EXE", "NON", "RSN", "RSR", "SCO"}
OUT = set(map(tuple, inj[inj.report_status.isin(["Out", "Doubtful"])][["season", "week", "gsis_id"]].values)) | set(map(tuple, ro[ro.status.isin(RES)][["season", "week", "gsis_id"]].values))
onr = {}
for s, t, w, g in ro[~ro.status.isin(["CUT", "UFA", "RFA", "RET", "TRD", "TRC", "TRT", "NWT", "DEV"])][["season", "team", "week", "gsis_id"]].itertuples(index=False): onr.setdefault((s, t, w), set()).add(g)
# ---- his own hurt exits
G = sn[["season", "week", "player_id", "offense_pct", "offense_snaps"]].merge(st[["season", "week", "player_id", "tsh", "rsh"]], on=["season", "week", "player_id"], how="outer")
G = G.merge(X[["season", "week", "player_id", "ppr"]], on=["season", "week", "player_id"], how="inner").drop_duplicates(["player_id", "season", "week"]).sort_values(["player_id", "season", "week"]).reset_index(drop=True)
G["snap"] = G.offense_pct.fillna(0); G[["tsh", "rsh"]] = G[["tsh", "rsh"]].fillna(0); E = pd.read_pickle(f"{LAB}/exits.pkl"); G = G.merge(E[["season", "week", "player_id", "at", "back"]], on=["season", "week", "player_id"], how="left")
norm = G.groupby("player_id").snap.transform(lambda x: x.shift(1).rolling(8, min_periods=1).mean()); G["ex"] = (G["at"].notna() & ~(G.back > 0) & norm.notna() & (G.snap < .75 * norm)).astype(float)
k = [G.player_id, G.season]; g = G.groupby(k, sort=False)
for c in ("snap", "tsh", "rsh", "ppr"):
    v = G[c].where(G.ex == 0)
    G[c + "_l4x"] = v.groupby(k).transform(lambda x: x.rolling(4, min_periods=1).mean()).fillna(g[c].transform(lambda x: x.rolling(4, min_periods=1).mean())); G[c + "_stdx"] = v.groupby(k).transform(lambda x: x.expanding().mean()).fillna(g[c].transform(lambda x: x.expanding().mean()))
G["ex_last"] = G.ex; G["ex_n4"] = g.ex.transform(lambda x: x.rolling(4, min_periods=1).sum()); G["lastwk"] = G.week
H = [c for c in G.columns if c.endswith(("_l4x", "_stdx"))] + ["ex_last", "ex_n4", "lastwk"]
G["t"] = G.season * 100 + G.week; X["t"] = X.season * 100 + X.week; X = X.sort_values("t").reset_index(drop=True)
W = pd.merge_asof(X[["player_id", "season", "t"]], G.sort_values("t")[["player_id", "season", "t"] + H], on="t", by=["player_id", "season"], allow_exact_matches=False)
for c in H: X[c] = W[c].values
# ---- teammates
ST = {k_: d for k_, d in st[st.position.isin(["RB", "WR", "TE", "FB"])].groupby(["season", "team"])}; out = []
played = {k_: set(d.player_id) for k_, d in G.assign(on=(G.offense_snaps.fillna(0) > 0) | (G.tsh + G.rsh > 0)).query("on").merge(X[["season", "week", "player_id", "team"]], on=["season", "week", "player_id"]).groupby(["season", "team", "week"])}
ex = set(map(tuple, G[G.ex == 1][["season", "week", "player_id"]].values))
for (s, t), d in X[X.position.isin(["QB", "RB", "WR", "TE"])].groupby(["season", "team"]):
    q = ST.get((s, t)); weeks = sorted(w for (a, b, w) in played if a == s and b == t)
    if q is None: continue
    P = {p: z.sort_values("week") for p, z in q.groupby("player_id")}
    for w in sorted(d.week.unique()):
        nm = {}
        for p, z in P.items():
            z = z[(z.week < w) & ~z.week.map(lambda u: (s, u, p) in ex)]; n = len(z)
            if n: nm[p] = (z.tsh.sum() / (n + 2), z.rsh.sum() / (n + 2), z.position.iloc[-1])
        past = [u for u in weeks if u < w]; roster = onr.get((s, t, w), set()) | onr.get((s, t, w - 1), set())
        now = {p for p in nm if (s, w, p) in OUT and p in roster}; tot = {u: {p for p in nm if p not in played.get((s, t, u), set()) and p in roster} for u in past}
        for r in d[d.week == w].itertuples():
            mine = [u for u in past if r.player_id in played.get((s, t, u), set())][-4:]
            a = [sum(nm[p][i] for p in now if p != r.player_id) for i in (0, 1)]; b = [np.mean([sum(nm[p][i] for p in tot[u] if p != r.player_id) for u in mine]) if mine else a[i] for i in (0, 1)]
            same = sum(nm[p][1 if r.position == "RB" else 0] for p in now if p != r.player_id and nm[p][2] == r.position) - (np.mean([sum(nm[p][1 if r.position == "RB" else 0] for p in tot[u] if p != r.player_id and nm[p][2] == r.position) for u in mine]) if mine else 0)
            out.append((r.player_id, s, w, *a, *b, a[0] - b[0], a[1] - b[1], same))
M = pd.DataFrame(out, columns=["player_id", "season", "week", "mt_now_t", "mt_now_r", "mt_was_t", "mt_was_r", "mt_d_t", "mt_d_r", "mt_d_pos"]); X = X.merge(M, on=["player_id", "season", "week"], how="left")
# ---- defenders and linemen ruled out
GR = {**{p: "db" for p in ("CB", "S", "SS", "FS", "DB")}, **{p: "lb" for p in ("LB", "ILB", "OLB", "MLB")}, **{p: "dl" for p in ("DE", "DT", "NT", "DL", "EDGE")}, **{p: "ol" for p in ("T", "G", "C", "OT", "OG", "OL")}}
D = sn.assign(gr=sn.position.map(GR)).dropna(subset=["gr"]).copy(); D["sh"] = np.where(D.gr == "ol", D.offense_pct, D.defense_pct); D = D.sort_values(["player_id", "season", "week"]); L = {}
last = D.groupby(["player_id", "season"]).sh.mean(); D["cum"] = D.groupby(["player_id", "season"]).sh.cumsum(); D["n"] = D.groupby(["player_id", "season"]).cumcount() + 1
Ds = {k_: d for k_, d in D.groupby(["season", "team"])}
for (s, t), d in Ds.items():
    for w in range(2, 19):
        z = d[d.week < w].groupby("player_id").tail(1); z = z[np.array([(s, w, p) in OUT for p in z.player_id], dtype=bool)]; v = (z.cum / (z.n + 1)).groupby(z.gr).sum(); L[(s, t, w)] = [v.get(q, 0.0) for q in ("db", "lb", "dl", "ol")]
Lf = pd.DataFrame([(*k_, *v) for k_, v in L.items()], columns=["season", "team", "week", "db", "lb", "dl", "ol"]).sort_values(["season", "team", "week"])
X = X.merge(Lf[["season", "team", "week", "ol"]].rename(columns={"ol": "ol_out"}), on=["season", "team", "week"], how="left").merge(Lf[["season", "team", "week", "db", "lb", "dl"]].rename(columns={"team": "opp", "db": "od_db", "lb": "od_lb", "dl": "od_dl"}), on=["season", "opp", "week"], how="left")
# ---- rest
gm = pd.read_csv(f"{RAW}/games.csv", low_memory=False); gm = gm[gm.game_type == "REG"]; h = pd.concat([gm[["season", "week", "home_team", "home_rest", "away_rest"]].set_axis(["season", "week", "team", "rest", "opp_rest"], axis=1), gm[["season", "week", "away_team", "away_rest", "home_rest"]].set_axis(["season", "week", "team", "rest", "opp_rest"], axis=1)]); h["team"] = h.team.replace(TEAM)
X = X.merge(h, on=["season", "week", "team"], how="left"); X[["rest", "opp_rest"]] = X[["rest", "opp_rest"]].clip(4, 15)
X.drop(columns=["ppr", "onfield", "t", "position", "team", "opp"]).to_pickle(f"{LAB}/wkfeat.pkl"); q = X[X.season >= 2018]
print(len(X), "rows"); print(q[[c for c in q.columns if c not in ("player_id", "season", "week", "team", "opp", "position")]].describe().T[["count", "mean", "std", "min", "max"]].round(3).to_string())
