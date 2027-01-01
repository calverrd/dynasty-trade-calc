#!/usr/bin/env python3
"""Part W again with the inputs made by the module the live build calls (scripts/proj/team_context.py), on every season; then what happens before the injury report is in.
Not a new look: the form is the frozen one. Two things differ from wkfeat.py: a teammate's normal share no longer leaves out games he left hurt (the build has no play-by-play), and carry share is
the builder's own. usage: SL=... REPO=<repo with the module> python3 wk_module.py [build | check]"""
import sys as _s; ARG = _s.argv[1:]
from wk_lib import *
sys.path.insert(0, os.path.join(os.environ["REPO"], "scripts/proj")); import team_context as TC
OUTP = LAB + "/tc_rows.pkl"; Y = range(2013, 2027)
def base():
    """the module's inputs as the build has them: stat rows, who was on the field, rosters, reports"""
    D = frame()["df"]; D = D.loc[:, ~D.columns.duplicated()]; st = D[D.season >= 2013][["player_id", "season", "week", "team", "position", "target_share", "carry_share", "attempts", "carries", "targets"]].rename(columns={"target_share": "tsh", "carry_share": "rsh"}); st["player_id"] = st.player_id.astype(object); st["team"] = st.team.astype(object).replace(TC.TEAM)
    X = pd.read_pickle(LAB + "/xframe.pkl"); X["team"] = X.team.replace(TC.TEAM); X["player_id"] = X.player_id.astype(object); on = X[X.onfield]
    played = {k: set(v) for k, v in on.groupby(["season", "team", "week"]).player_id}
    ro = pd.concat([pd.read_csv(f"{RAW_}/ros_{y}.csv", low_memory=False, usecols=["season", "team", "gsis_id", "week", "status"]) for y in Y]); roster, res = TC.rosters(ro)
    inj = pd.concat([pd.read_csv(f"{RAW_}/inj_{y}.csv", low_memory=False, usecols=["season", "week", "gsis_id", "report_status"]) for y in Y]).dropna(subset=["gsis_id"]); rep_ = set(map(tuple, inj[inj.report_status.isin(["Out", "Doubtful"])][["season", "week", "gsis_id"]].values))
    return st, X, played, roster, res, rep_
def feed2():
    S = feed().rename(columns={"spos": "pos", "steam": "team", **{"s_" + c: c for c in TC.PARTS}}); S["team"] = S.team.replace(TC.TEAM); return S
if __name__ == "__main__" and "build" in ARG:
    st, X, played, roster, res, rep_ = base(); G = load(); G["player_id"] = G.player_id.astype(object); G["team"] = G.team.replace(TC.TEAM); G["opp"] = G.opp.replace(TC.TEAM); S = feed2()
    A = G[K3 + ["team", "opp", "position", "sid", "sl", "implied_team_total", "target_share_l4", "carry_share_l4", "s_rec_tgt", "s_rush_att"]].rename(columns={"s_rec_tgt": "rec_tgt", "s_rush_att": "rush_att"})
    # the final report and reserve lists (as frozen) | reserve lists only: nothing known of the week's report | the report not in, "out" = on the roster with no Sleeper number
    has = {}; m = {v: k for k, v in __import__("join").ids().items()}
    for s, w, sid in S[["season", "week", "sid"]].itertuples(index=False): has.setdefault((s, w), set()).add(m.get(sid))
    for tag, out in (("", res | rep_), ("_res", res)):
        M = TC.teammates(A, st, played, roster, out); A[[c + tag for c in TC.MATES]] = M.values; print(tag or "final", "done", flush=True)
    nof = set()
    for (s, t, w), ids_ in roster.items():
        if s >= 2018 and (s, w) in has: nof |= {(s, w, p) for p in ids_ if p not in has[(s, w)]}
    M = TC.teammates(A, st, played, roster, res | nof); A[[c + "_feed" for c in TC.MATES]] = M.values
    U = TC.sums(A, S); A[U.columns] = U; gm = pd.read_csv(RAW_ + "/games.csv", low_memory=False); H = TC.rest(A, gm); A[H.columns] = H; A.drop(columns=["team", "opp", "position", "sid", "sl", "implied_team_total", "target_share_l4", "carry_share_l4", "rec_tgt", "rush_att"]).to_pickle(OUTP)
    W = rows()[0].merge(A, on=K3, suffixes=("", "__m")); print("against wk_lib's inputs:", {c: (round(float((W[c] - W[c + "__m"]).abs().max()), 3), round(float(W[[c, c + "__m"]].corr().iloc[0, 1]), 4)) for c in TC.NEW})
elif __name__ == "__main__":
    from wk_confirm import verdict, curve
    G, F = rows(); A = pd.read_pickle(OUTP); G = G.drop(columns=NEW).merge(A, on=K3, how="left"); G = G[~((G.season == 2026) & (G.week > 15))].reset_index(drop=True); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F
    g3 = pd.read_pickle(LAB + "/g3.pkl")[["season", "week", "player_id", "ecr", "ecr_sd"]]; g3["player_id"] = g3.player_id.astype(object); G = G.merge(g3.drop_duplicates(K3), on=K3, how="left"); FE = FN + ["ep", "epgap", "ecr_sd"]; out = []
    for S in (2022, 2023, 2024, 2025, 2026):
        tr, te = G[G.season < S].copy(), G[G.season == S].copy(); tc = tr[tr.season >= 2020]; tr["ep"] = curve(tc, tr); tr["E"] = (tr.inc + .35 * (tr.ep - tr.inc)).fillna(tr.inc); tr["epgap"] = tr.ep - tr.sl; h = te.has_ours > 0
        a, c = Fit(tr, FE, base="E"), Fit(tr, FN + TC.NEW); sh = lambda t, f: (te.inc + np.where(h, f(t), 0)).clip(lower=0)
        te["live"] = sh(te.assign(ep=np.nan, epgap=np.nan, ecr_sd=np.nan), a); te["module"] = sh(te, c)
        for tag, n in (("_res", "report not in, reserve lists only"), ("_feed", "report not in, out = no Sleeper number")): te[n] = sh(te.assign(**{x: te[x + tag] for x in TC.MATES}), c)
        out.append(te)
    R = pd.concat(out).reset_index(drop=True); q = R[R.season <= 2025].reset_index(drop=True); print("# the frozen form on the module's inputs, 2022-2025 walk-forward"); C = ["module", "report not in, reserve lists only", "report not in, out = no Sleeper number"]; rep(q, C, base="live")
    for c in C: verdict(q, c, "live")
    print("\n2026 Weeks 1-15"); rep(R[R.season == 2026].reset_index(drop=True), C, base="live")
