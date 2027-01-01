#!/usr/bin/env python3
"""J117, PLAN.md. usage: python3 def_places.py make SEASON    one season's plays -> ~/proj_lab/def_places/<season>.pkl (no scoring)
                          python3 def_places.py [self]        the self-tests, then the run -> out/run.txt"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.expanduser("~"); RAW = os.environ.get("RAW_DIR", f"{H}/dec22_raw"); D = f"{H}/proj_lab/def_places"
sys.path.insert(0, os.path.join(HERE, "..", "def_split")); A = sys.argv[1:]; sys.argv = [sys.argv[0], "self"]
import def_split as J  # noqa: E402   J116: team names, the shown rows and their floors
PULL, SHARE, LEVEL, MIN = 4, 20, 100 * (1 - .05 / 7), 5     # P3's pull; plays toward the position's usual share (by hand, not tried any other way); 7 tests in the family; games before a table's number is read
PLACES = ["run", "rec", "mid", "side", "qb"]; NAME = {"run": "backs' rushing", "rec": "backs' receiving", "mid": "receivers and tight ends, over the middle", "side": "receivers and tight ends, to the sides", "qb": "quarterbacks"}
L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))


def make(s):
    c = ["season_type", "week", "posteam", "defteam", "play_type", "two_point_attempt", "pass_location", "complete_pass", "receiver_player_id", "receiving_yards", "rusher_player_id", "rushing_yards", "pass_touchdown", "rush_touchdown", "td_player_id",
         "passer_player_id", "passing_yards", "interception", "sack", "qb_kneel"]
    p = pd.read_csv(f"{RAW}/pbp/pbp_{s}.csv.gz", usecols=c, low_memory=False); p = p[(p.season_type == "REG") & (p.two_point_attempt != 1) & p.posteam.notna()]; p = p[p.week <= 15] if s == 2026 else p
    st = pd.read_csv(f"{RAW}/stats_{s}.csv", low_memory=False, usecols=["player_id", "position"]).drop_duplicates("player_id").set_index("player_id").position
    a = p[p.receiver_player_id.notna()]; r = pd.DataFrame(dict(week=a.week, off=a.posteam, dfn=a.defteam, pid=a.receiver_player_id, loc=a.pass_location, n=1, pts=a.complete_pass.fillna(0) + a.receiving_yards.fillna(0) * .1 + 6. * ((a.pass_touchdown == 1) & (a.td_player_id == a.receiver_player_id))))
    b = p[p.rusher_player_id.notna()]; q = pd.DataFrame(dict(week=b.week, off=b.posteam, dfn=b.defteam, pid=b.rusher_player_id, loc="run", n=1, pts=b.rushing_yards.fillna(0) * .1 + 6. * ((b.rush_touchdown == 1) & (b.td_player_id == b.rusher_player_id))))
    d = p[p.passer_player_id.notna()]; t = pd.DataFrame(dict(week=d.week, off=d.posteam, dfn=d.defteam, pid=d.passer_player_id, loc="throw", n=1, pts=d.passing_yards.fillna(0) * .04 + 4. * (d.pass_touchdown == 1) - 2. * (d.interception == 1)))
    x = pd.concat([r, q, t]); x["pos"] = x.pid.map(st)
    x["place"] = np.select([(x.pos == "RB") & (x["loc"] == "run"), (x.pos == "RB") & (x["loc"] != "throw"), x.pos.isin(["WR", "TE"]) & (x["loc"] == "middle"), x.pos.isin(["WR", "TE"]) & x["loc"].isin(["left", "right"]), (x.pos == "QB") & x["loc"].isin(["run", "throw"])], ["run", "rec", "mid", "side", "qb"], "")
    for k in ("off", "dfn"): x[k] = x[k].replace(J.ALIAS)
    x["kind"] = np.where(x["loc"].isin(["run", "throw"]), x["loc"], "catch"); g = x.groupby(["week", "off", "dfn", "pid", "pos", "place", "kind"], dropna=False)[["n", "pts"]].sum().reset_index(); os.makedirs(D, exist_ok=True); g.to_pickle(f"{D}/{s}.pkl"); print("made", s, len(p), len(g))


def load(seasons):
    for s in seasons:
        if not os.path.exists(f"{D}/{s}.pkl"): raise SystemExit(f"stopped: no plays made for {s}")
    return {s: pd.read_pickle(f"{D}/{s}.pkl") for s in seasons}


def games(g):
    """One row a team-game, one column a place."""
    k = g.groupby(["week", "off", "dfn"]).size().reset_index()[["week", "off", "dfn"]]; v = g[g.place != ""].pivot_table(index=["week", "off", "dfn"], columns="place", values="pts", aggfunc="sum").reindex(columns=PLACES); return k.merge(v.reset_index(), how="left").fillna({p: 0. for p in PLACES})


def before(T, W, pull):
    """Each defense's numbers going into week W, and its games; from weeks before W only."""
    t = T[T.week < W]; X = t[PLACES]; lg = X.mean(); S = X.groupby(t.off).transform("sum"); N = X.groupby(t.off).transform("size") if len(X) else X; N = t.groupby("off").off.transform("size")
    dev = X - (S - X).add(PULL * lg, axis=1).div(N - 1 + PULL, axis=0); g = dev.groupby(t.dfn); n = g.size(); return g.sum().div(n + pull, axis=0), n


def part_a(P):
    rows = []
    for s in range(2011, 2026):
        T = games(P[s])
        for W in range(7, int(T.week.max()) + 1):
            r, n = before(T, W, 0); t = T[T.week < W]; o = t.groupby("off")[PLACES].mean(); on = t.groupby("off").size()
            for _, x in T[T.week == W].iterrows():
                if n.get(x.dfn, 0) >= MIN and on.get(x.off, 0) >= MIN: rows += [(s, W, p, r.at[x.dfn, p], x[p] - o.at[x.off, p]) for p in PLACES]
    Z = pd.DataFrame(rows, columns=["season", "week", "place", "said", "was"]); Z["was"] -= Z.groupby(["season", "place"]).was.transform("mean")
    say("\n## A. How much of a table's number comes true (2011-2025, Weeks 7 on, both teams with 5+ games; 15 seasons; no shrinking)")
    for p in PLACES:
        z = Z[Z.place == p]; b = np.polyfit(z.said, z.was, 1)[0]; by = z.groupby("season").apply(lambda q: np.polyfit(q.said, q.was, 1)[0]); q1, q3 = z.said.quantile([.05, .95]); hi, lo = z[z.said >= z.said.quantile(.75)], z[z.said <= z.said.quantile(.25)]
        say(f"{NAME[p]}: {len(z)} team-games; the number runs {q1:+.1f} to {q3:+.1f} (middle 90%); a point of it is worth {b:+.2f} that week, above zero in {int((by > 0).sum())} of {len(by)} seasons; top quarter says {hi.said.mean():+.1f}, did {hi.was.mean():+.1f}; bottom quarter says {lo.said.mean():+.1f}, did {lo.was.mean():+.1f}")


def parts(P, seasons):
    """His part of each place's number, going into each week."""
    out = []
    for s in seasons:
        g = P[s]; T = games(g); g = g[g.place.isin(["run", "rec", "mid", "side"])]
        use = {p: g[(g.place == p)].groupby(["pos"]).n.sum() for p in PLACES}
        for W in range(2, int(T.week.max()) + 1):
            r, _ = before(T, W, PULL); h = g[g.week < W]; now = T[T.week == W][["off", "dfn"]]; tm = h.groupby(["off", "place"]).n.sum()
            me = h.groupby(["pid", "pos", "off", "place"]).n.sum().reset_index(); men = me.sort_values("n").drop_duplicates("pid", keep="last")[["pid", "pos", "off"]]
            for p in ("run", "rec", "mid", "side"):
                w = me[me.place == p].groupby(["pid", "off"]).n.sum(); k = men.groupby("pos").size(); usual = {q: float(use[p].get(q, 0)) / max(use[p].sum(), 1) / max(k.get(q, 1) / 32, 1) for q in ("RB", "WR", "TE")}
                n = pd.Series([w.get((a, b), 0) for a, b in zip(men.pid, men.off)], index=men.index); t = pd.Series([tm.get((b, p), 0) for b in men.off], index=men.index); men[p] = (n + SHARE * men.pos.map(usual).fillna(0)) / (t + SHARE)
            m = men.merge(now, on="off"); [m.__setitem__(p, m[p] * m.dfn.map(r[p])) for p in ("run", "rec", "mid", "side")]; out.append(m.assign(season=s, week=W)[["season", "week", "pid", "run", "rec", "mid", "side"]])
    return pd.concat(out, ignore_index=True)


def fix(tr, te, c):
    X = np.column_stack([np.ones(len(tr)), tr[c].values]); b = np.linalg.lstsq(X, tr.miss.values, rcond=None)[0]; return te.miss.values - np.column_stack([np.ones(len(te)), te[c].values]) @ b, te.miss.values - tr.miss.mean(), b[1:]


def test(Z, c, V=None):
    d = pd.Series(0., index=Z.index)
    for s in sorted(Z.season.unique()): te = Z.season == s; a, b, _ = fix(Z[~te], Z[te], c); d[te] = a ** 2 - b ** 2
    lo, hi = J.boot(d, Z.season, Z.week, LEVEL); by = d.groupby(Z.season).mean(); v = np.nan
    if V is not None: a, b, _ = fix(Z, V, c); v = (a ** 2 - b ** 2).mean()
    return d.mean(), lo, hi, int((by < 0).sum()), len(by), v, fix(Z, Z, c)[2]


def self_test(P):
    r = np.random.default_rng(5); n = 6000; Z = pd.DataFrame(dict(season=r.choice(J.SHOWN, n), week=r.integers(2, 18, n), x=r.normal(size=n), y=r.normal(size=n))); Z["miss"] = .8 * Z.x + r.normal(0, 6, n); t = test(Z, ["x", "y"]); assert t[2] < 0 and t[3] == 4 and abs(t[6][0] - .8) < .25 and abs(t[6][1]) < .25, t
    bad = 0
    for _ in range(40): Z["x"], Z["y"] = r.permutation(Z.x.values), r.permutation(Z.y.values); t = test(Z, ["x", "y"]); bad += t[2] < 0 and t[3] == 4
    assert bad <= 1, bad; print(f"self-test: a planted 0.8 is found, the empty input stays near 0; shuffled ones pass {bad} of 40")
    T = games(P[2024]); assert len(T) == 544, len(T); a, _ = before(T, 9, 4); U = T.copy(); U.loc[U.week >= 9, PLACES] += 50; assert before(U, 9, 4)[0].equals(a); U.loc[U.week == 8, "mid"] += 50; assert not before(U, 9, 4)[0].equals(a); print("self-test: later games don't touch an earlier week")
    f = pd.read_csv(f"{RAW}/stats_2024.csv", low_memory=False); f = f[f.season_type == "REG"]; g = P[2024]
    for pos, kind, y, td in (("RB", "run", "rushing_yards", "rushing_tds"), ("RB", "catch", "receiving_yards", "receiving_tds"), ("WR", "catch", "receiving_yards", "receiving_tds"), ("TE", "catch", "receiving_yards", "receiving_tds")):
        q = f[f.position == pos]; w = (q[y] * .1 + 6 * q[td] + (q.receptions if kind == "catch" else 0)).sum(); m = g[(g.pos == pos) & (g.kind == kind)].pts.sum(); assert abs(m / w - 1) < .005, (pos, kind, m, w); print(f"self-test: 2024 {pos} {kind}: {m:.0f} points here, {w:.0f} in the weekly file")
    lost = g[g.pos.isin(["WR", "TE"]) & (g.kind == "catch") & (g.place == "")].pts.sum() / g[g.pos.isin(["WR", "TE"]) & (g.kind == "catch")].pts.sum(); assert lost < .02, lost; print(f"self-test: catches with no place on record: {lost:.1%} of receivers' points")
    try: load([1998]); raise AssertionError("a missing season went through")
    except SystemExit: print("self-test: a missing season stops it")


def main():
    P = load(range(2011, 2027)); self_test(P)
    if A == ["self"]: return
    say(f"# J117: a defense by where the points come from; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; plays of 2011-2025 and 2026 through Week 15"); part_a(P)
    say("\n## B. Does it help the shown number (2022-2025, Weeks 2 on, shown 6+)")
    R = J.ratings(J.team_games(range(2010, 2027))); Z = J.shown(R); L.extend(J.L[-1:]); Z["miss"] = Z.ppr - Z.built; q = parts(P, J.SHOWN + [2026]); n0 = len(Z); Z = Z.merge(q, on=["season", "week", "pid"], how="left"); assert len(Z) == n0
    none = Z.run.isna() & (Z.pos != "QB"); Z[["run", "rec", "mid", "side"]] = Z[["run", "rec", "mid", "side"]].fillna(0); say(f"   {int((Z.pos != 'QB').sum())} rows, {int(none.sum())} with no play before that week: their part is 0")
    for name, pos, c in (("T1 backs", "RB", ["run", "rec"]), ("T2 receivers", "WR", ["mid", "side"]), ("T3 tight ends", "TE", ["mid", "side"])):
        a, v = Z[(Z.pos == pos) & (Z.season <= 2025)].reset_index(drop=True), Z[(Z.pos == pos) & (Z.season == 2026)]; d, lo, hi, won, of, ve, b = test(a, c, v); ok = hi < 0 and won == of and ve <= 0; mv = (a[c].values @ b); assert (np.abs(mv) > .05).any()
        say(f"{name}: {len(a)} rows; {c[0]} x {b[0]:+.2f}, {c[1]} x {b[1]:+.2f}; squared error {d:+.4f} [{LEVEL:.2f}% {lo:+.4f}, {hi:+.4f}] (point difference; range by bootstrap), lower in {won} of {of}; 2026 {ve:+.4f}; moves {np.abs(mv).mean():.2f} points on average: {'PASSES' if ok else 'no'}")
    os.makedirs(f"{HERE}/out", exist_ok=True); open(f"{HERE}/out/run.txt", "w").write("\n".join(L) + "\n")


if __name__ == "__main__": make(int(A[1])) if A[:1] == ["make"] else main()
