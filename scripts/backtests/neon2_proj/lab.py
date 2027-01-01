#!/usr/bin/env python3
"""PLAN.md: three ideas from Neon's second look, against S4. Rows, folds, S4 and the measures are proj_dec28/cons.py's and mix_average/avg.py's, unchanged. Never reads 2026 past Week 15.
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab NEON2=<folder: thu_YYYY.pkl from proj_dec28/weekday, advstats_week_*.csv> python3 lab.py {trial|real} {SEASON|score}
  SEASON = fit one season and save its rows, no error printed; score = read them (trial = invented results; it also plants a real carry-on in D, which must pass)"""
import os, sys
N2DIR = os.path.dirname(os.path.abspath(__file__)); N2MODE, N2JOB = sys.argv[1:3]; N2ROWS = os.path.expanduser(os.environ["NEON2"]); assert N2MODE in ("trial", "real"); sys.argv = [sys.argv[0], N2MODE, "score"]; os.environ["OUT"] = N2ROWS
sys.path.insert(0, os.path.join(N2DIR, "..", "mix_average"))
import avg as M                         # noqa: E402  its `against` (98.3% range set below), YRS, FLOOR; and through it cons.py's names
from avg import *                       # noqa: E402,F403
assert not [n for n in vars(M) if n.startswith("N2")]      # `import *` has put a name over mine twice before: mine all start with N2, and none of theirs may
M.AL = .05 / 3 / 2                      # three looks
N2AGE, N2PRS = ["age", "rook", "rook_wk", "rook_pick"], ["opp_prs", "own_prs", "ybc"]
N2DB, N2CA = 140, 40                        # PLAN.md: dropbacks and carries of the league's average mixed in (hand-set)
N2RAW = os.path.expanduser(os.environ["RAW_DIR"])


def people(G):
    """age, rookie, draft spot"""
    r = pd.concat([pd.read_csv(f"{N2RAW}/ros_{y}.csv", low_memory=False, usecols=["gsis_id", "pfr_id", "birth_date", "rookie_year", "draft_number"]) for y in range(2018, 2027)]).groupby("gsis_id").first()
    b = pd.to_datetime(G.player_id.map(r.birth_date), errors="coerce"); G["age"] = (pd.to_datetime(G.season.astype(str) + "-09-07") + pd.to_timedelta(7 * (G.week - 1), unit="D") - b).dt.days / 365.25; ry = G.player_id.map(r.rookie_year)
    G["rook"] = (ry == G.season).astype(float); G["rook_wk"] = G.rook * G.week; G["rook_pick"] = G.rook * (np.log(263) - np.log(G.player_id.map(r.draft_number).fillna(263).clip(1, 263))); return G, r.reset_index().dropna(subset=["pfr_id"]).drop_duplicates("pfr_id").set_index("pfr_id").gsis_id


def before(x, key, num, den, pull, mean):
    """num / den for the season up to the week before, with `pull` of the average mixed in, minus the average"""
    x = x.groupby(["season", "week", key], as_index=False)[[num, den]].sum().sort_values("week"); return x, lambda s, w, k: _upto(x, key, num, den, pull, mean, s, w, k)


def _upto(x, key, num, den, pull, mean, s, w, k):
    q = pd.DataFrame({"season": np.asarray(s), "week": np.asarray(w), key: np.asarray(k, dtype=object), "i": range(len(s))}).sort_values("week"); c = x.copy(); c[[num, den]] = c.groupby(["season", key])[[num, den]].cumsum(); c["week"] = c.week + 1; c[key] = c[key].astype(str); q[key] = q[key].astype(str)
    m = pd.merge_asof(q, c.sort_values("week"), on="week", by=["season", key], direction="backward").sort_values("i"); return ((m[num].fillna(0) + pull * mean) / (m[den].fillna(0) + pull) - mean).values


def trenches(G, who):
    T = lambda s: s.replace(TC.TEAM); rd = lambda k: pd.concat([pd.read_csv(f"{N2ROWS}/advstats_week_{k}_{y}.csv", low_memory=False) for y in range(2018, 2027)]); st = pd.concat([pd.read_csv(f"{N2RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "season", "week", "season_type", "team", "opponent_team", "attempts", "sacks_suffered", "position"]) for y in range(2018, 2027)])
    st = st[(st.season_type == "REG") & ((st.season < 2026) | (st.week <= 15))]; st = st.assign(team=T(st.team), opp=T(st.opponent_team), db=st.attempts.fillna(0) + st.sacks_suffered.fillna(0)); p = rd("pass"); p = p[(p.game_type == "REG") & ((p.season < 2026) | (p.week <= 15))]; p = p.assign(team=T(p.team), pid=p.pfr_player_id.map(who), prs=p.times_pressured.fillna(0))
    tm = st.groupby(["season", "week", "team", "opp"], as_index=False).db.sum().merge(p.groupby(["season", "week", "team"], as_index=False).prs.sum(), on=["season", "week", "team"]); ow = p[p.pid.notna()][["season", "week", "pid", "prs"]].merge(st[["season", "week", "player_id", "db"]].rename(columns={"player_id": "pid"}), on=["season", "week", "pid"])
    old = tm[tm.season <= 2021]; mu = old.prs.sum() / old.db.sum(); _, fo = before(tm, "opp", "prs", "db", N2DB, mu); _, fq = before(ow, "pid", "prs", "db", N2DB, mu); r = rd("rush"); r = r[(r.game_type == "REG") & ((r.season < 2026) | (r.week <= 15))]; r = r.assign(pid=r.pfr_player_id.map(who), y=r.rushing_yards_before_contact.fillna(0), c=r.carries.fillna(0)); r = r[r.pid.notna()]
    o = r[r.season <= 2021]; my = o.y.sum() / o.c.sum(); _, fr = before(r, "pid", "y", "c", N2CA, my); q, b = G.position == "QB", G.position == "RB"; g = pd.read_csv(N2RAW + "/games.csv", low_memory=False); g = g[g.game_type == "REG"]; s = pd.concat([g[["season", "week", "home_team", "away_team"]].set_axis(["season", "week", "team", "opp"], axis=1), g[["season", "week", "away_team", "home_team"]].set_axis(["season", "week", "team", "opp"], axis=1)]); s["team"], s["opp"] = T(s.team), T(s.opp)
    G["_t"] = T(G.team.astype(object)); G = G.merge(s.rename(columns={"team": "_t", "opp": "_o"}), on=["season", "week", "_t"], how="left"); G["opp_prs"] = np.where(q, fo(G.season, G.week, G._o), 0.); G["own_prs"] = np.where(q, fq(G.season, G.week, G.player_id), 0.); G["ybc"] = np.where(b, fr(G.season, G.week, G.player_id), 0.)
    return G.drop(columns=["_t", "_o"]), (mu, my, G._o.isna().mean())


def one(S):
    G, F = C.rows(); n = len(G); G, who = people(G); G, info = trenches(G, who); G = G.reset_index(drop=True); assert len(G) == n and info[2] < .02, ("rows or opponents lost", len(G), n, info)
    if N2MODE == "trial": r = np.random.default_rng(29); G["ppr"] = (G.inc + (G.ppr - G.inc).groupby([G.season, G.position]).transform(lambda x: r.permutation(x.values))).values
    FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW; FE1 = FN + CONS; tr, te = G[G.season < S].copy(), G[(G.season == S) & ((G.season < 2026) | (G.week <= 15))].copy(); tc = tr[tr.season >= 2020]; h = te.has_ours > 0
    for x in (tr, te): x["ep"] = curve(tc, x); x["E"] = (x.inc + WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl      # cons.season's three lines
    put = lambda c: (te.E + np.where(h, c, 0)).clip(lower=0).values; te["S4"] = put(Fit(tr, FE1, base="E")(te)); te["live"] = (te.inc + np.where(h, Fit(tr, FN)(te), 0)).clip(lower=0).values; te["A"] = put(Fit(tr, FE1 + N2AGE, base="E")(te)); te["P"] = put(Fit(tr, FE1 + N2PRS, base="E")(te))
    w = pd.read_pickle(f"{N2ROWS}/thu_{S}.pkl")[["week", "player_id", "e_wed", "dow"]].drop_duplicates(["week", "player_id"]); te = te.merge(w, on=["week", "player_id"], how="left"); x = te.copy(); x["ecr"] = x.e_wed; ok = te.dow.isin(["Saturday", "Sunday", "Monday"]) & te.ecr.notna() & te.e_wed.notna(); te["mv"] = np.where(ok, te.ep - curve(tc, x), 0.)
    assert np.isfinite(te[["S4", "A", "P", "mv"]].values).all(); te[K3 + ["position", "ppr", "inc", "sl", "ecr", "has_ours", "live", "S4", "A", "P", "mv"] + N2AGE + N2PRS].to_pickle(f"{N2ROWS}/{N2MODE}_{S}.pkl")
    print(N2MODE, S, len(te), "rows saved; league pressure %.3f, yards before contact %.2f; no opponent %.3f" % info, "| moved since Wednesday", int((te.mv != 0).sum()), "| no birth date %.3f" % te.age.isna().mean(), "| rookies %d" % te.rook.sum(), flush=True)


slope = lambda D: float(((D.ppr - D.S4) * D.mv).sum() / (D.mv ** 2).sum())


def judge(R, talk=True):
    ok = {}
    b = {S: slope(R[R.season != S]) for S in YRS}; R["D"] = (R.S4 + R.season.map(b) * R.mv).clip(lower=0); e = R[R.season >= 2023].copy(); bb = {S: slope(R[R.season < S]) for S in YRS[1:]}; e["De"] = (e.S4 + e.season.map(bb) * e.mv).clip(lower=0); late = float(((e.De - e.ppr) ** 2 - (e.S4 - e.ppr) ** 2).mean())
    say("\nD's slope, learned on the other three seasons: " + " ".join(f"{S} {v:+.3f}" for S, v in b.items()) + "; on earlier seasons only: " + " ".join(f"{S} {v:+.3f}" for S, v in bb.items()) + f"; with those, 2023-2025 squared error {late:+.4f}; players whose points moved {int((R.mv != 0).sum())} of {len(R)}, by {R.mv[R.mv != 0].abs().mean():.2f}")
    for c, lab in (("D", "D, the rank's move since Wednesday carried on"), ("A", "A, age and rookies"), ("P", "P, pressure and yards before contact")):
        v = M.against(R, c, "S4", lab + ", against S4"); k = [bool(v["hi"] < 0), bool(v["d"] <= FLOOR), v["up"] >= 3, not v["bad"], bool(v["bm"] <= 0 and v["a"] >= v["b"])] + ([late < 0] if c == "D" else []); ok[c] = all(k); say(f"   rules: {k} " + ("PASS" if all(k) else "NO PASS"))
    return ok


def score():
    say(f"# {'INVENTED RESULTS. ' if N2MODE == 'trial' else ''}Neon's second look; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; ranges are 98.3% where the text says 97.5%"); R = pd.concat([pd.read_pickle(f"{N2ROWS}/{N2MODE}_{S}.pkl") for S in YRS]).reset_index(drop=True); say(f"{YRS[0]}-{YRS[-1]}, {R.season.nunique()} seasons, {len(R)} player-games")
    if N2MODE == "real": d = ((R.S4 - R.ppr) ** 2 - (R.live - R.ppr) ** 2).mean(); assert len(R) == 23144 and abs(d + .1365) < .0005, f"S4 is not the printed one: {len(R)} rows, {d:+.4f}"; say(f"S4 matches proj_dec28/out/cons.txt: {d:+.4f}")
    ok = judge(R)
    if N2MODE == "trial": say("\n## The same invented results with half of every move really carrying on: D must pass"); T = R.copy(); T["ppr"] = T.S4 + (T.ppr - T.inc) + .5 * T.mv; assert judge(T)["D"], "a planted carry-on does not pass"
    good = [c for c in ok if ok[c]]
    if N2MODE == "real" and good:
        Y = pd.read_pickle(f"{N2ROWS}/real_2026.pkl").reset_index(drop=True); assert Y.week.max() <= 15; Y["D"] = (Y.S4 + slope(R) * Y.mv).clip(lower=0); say(f"\n## 2026 Weeks 1-15, a veto only (used before): {len(Y)} player-games")
        for c in good: v = M.against(Y, c, "S4", f"{c} against S4, 2026"); say("=> " + ("VETOED" if v["d"] > 0 and v["a"] < v["b"] else "not vetoed"))
    else: say("\n2026 is not read.")
    open(os.path.join(N2DIR, "out", f"{N2MODE}.txt"), "w").write("\n".join(M.L) + "\n")


if __name__ == "__main__": score() if N2JOB == "score" else one(int(N2JOB))
