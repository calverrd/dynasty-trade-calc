#!/usr/bin/env python3
"""J116, PLAN.md. usage: python3 def_split.py [self]     reads ~/dec22_raw/team, ~/dec22_raw/stats_<season>.csv, ~/proj_lab/startsit; writes out/run.txt"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.expanduser("~"); RAW = os.environ.get("RAW_DIR", f"{H}/dec22_raw"); PR = f"{H}/proj_lab/startsit"
PULL, HALF = 4, 0.5                                   # PLAN.md: games toward the league (P3's) and how much of last season a defense starts with (by hand, not tried any other way)
FIRST, LAST, SHOWN = 2011, 2025, [2022, 2023, 2024, 2025]
FLOOR_A = {"QB": 12, "RB": 8, "WR": 8, "TE": 6}; FLOOR_B = {"QB": 12, "RB": 6, "WR": 6, "TE": 6}; OWN = {"QB": "pass", "WR": "pass", "TE": "pass", "RB": "run"}
ALIAS = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}; L = []
say = lambda t="": (print(t, flush=True), L.append(str(t)))


def team_games(seasons):
    out = []
    for s in seasons:
        f = f"{RAW}/team/team_{s}.csv"
        if not os.path.exists(f): raise SystemExit(f"stopped: no team file for {s}")
        t = pd.read_csv(f, low_memory=False); t = t[t.season_type == "REG"]
        if s == 2026: t = t[t.week <= 15]
        assert t.team.nunique() == 32, (s, t.team.nunique())
        d = pd.DataFrame(dict(season=s, week=t.week, off=t.team.replace(ALIAS), dfn=t.opponent_team.replace(ALIAS), pe=t.passing_epa, pn=t.attempts + t.sacks_suffered, re=t.rushing_epa, rn=t.carries)); out.append(d)
    return pd.concat(out, ignore_index=True)


def before(g, W, last):
    """Each defense's two ratings going into week W, from g = one season's games; last = {(defense, kind): rating at the end of the season before}."""
    g = g[g.week < W]; out = {}
    for kind, e, n in (("pass", "pe", "pn"), ("run", "re", "rn")):
        teams = sorted(set(last_t for last_t, k in last if k == kind) | set(g.dfn))
        if len(g):
            lg = g[e].sum() / g[n].sum(); x = g[e] / g[n].clip(lower=1); S = x.groupby(g.off).transform("sum"); N = x.groupby(g.off).transform("size")
            dev = x - (S - x + PULL * lg) / (N - 1 + PULL); s, c = dev.groupby(g.dfn).sum(), dev.groupby(g.dfn).size()
        else: s = c = pd.Series(dtype=float)
        for t in teams: out[t, kind] = (s.get(t, 0.) + PULL * HALF * last.get((t, kind), 0.)) / (c.get(t, 0) + PULL)
    return out


def ratings(T):
    rows, last = [], {}
    for s, g in T.groupby("season"):
        for W in range(1, int(g.week.max()) + 1):
            r = before(g, W, last)
            for kind in ("pass", "run"):
                v = pd.Series({t: x for (t, k), x in r.items() if k == kind})
                if len(v) == 32: rk = v.rank(method="first").astype(int); z = (v - v.mean()) / v.std(); rows += [(s, W, t, kind, v[t], z[t], rk[t]) for t in v.index]
        end = before(g, 99, {}); last = {k: x * (PULL + g[g.dfn == k[0]].shape[0]) / g[g.dfn == k[0]].shape[0] for k, x in end.items()}   # last season's own mean, before any pull
    return pd.DataFrame(rows, columns=["season", "week", "opp", "kind", "val", "z", "rk"])


def players():
    out = []
    for s in range(FIRST, LAST + 1):
        t = pd.read_csv(f"{RAW}/stats_{s}.csv", low_memory=False); t = t[(t.season_type == "REG") & t.position.isin(list(OWN))]
        out.append(pd.DataFrame(dict(season=s, week=t.week, pid=t.player_id, pos=t.position, opp=t.opponent_team.replace(ALIAS), pts=t.fantasy_points_ppr)))
    d = pd.concat(out, ignore_index=True).sort_values(["pid", "season", "week"]); g = d.groupby(["pid", "season"]).pts
    d["n"] = g.cumcount(); d["avg"] = (g.cumsum() - d.pts) / d.n.replace(0, np.nan); return d


grp = lambda rk: np.where(rk <= 8, "1-8", np.where(rk <= 24, "9-24", "25-32"))


def shown(R):
    Z = pd.concat([pd.read_pickle(f"{PR}/{s}.pkl") for s in SHOWN + [2026]]); assert not ((Z.season == 2026) & (Z.week > 15)).any()
    ids = pd.read_csv(f"{RAW}/db_playerids.csv", low_memory=False)[["sleeper_id", "gsis_id"]].dropna(); ids["sid"] = ids.sleeper_id.astype(int).astype(str); m = ids.drop_duplicates("sid").set_index("sid").gsis_id
    Z["pid"] = Z.sid.astype(str).map(m); st = []
    for s in SHOWN + [2026]:
        t = pd.read_csv(f"{RAW}/stats_{s}.csv", low_memory=False); t = t[t.season_type == "REG"]; t = t[t.week <= 15] if s == 2026 else t; st.append(pd.DataFrame(dict(season=s, week=t.week, pid=t.player_id, opp=t.opponent_team.replace(ALIAS), pts=t.fantasy_points_ppr)))
    st = pd.concat(st).sort_values(["pid", "season", "week"]); g = st.groupby(["pid", "season"]).pts; st["n"] = g.cumcount(); st["avg"] = (g.cumsum() - st.pts) / st.n.replace(0, np.nan)
    n0 = len(Z); Z = Z.merge(st.drop(columns="pts"), on=["season", "week", "pid"], how="left").rename(columns={"position": "pos"}); assert len(Z) == n0; lost = Z.opp.isna(); Z = Z[~lost & (Z.week >= 2)]
    say(f"   shown rows {n0}, no stat line that week so no opponent here {int(lost.sum())} ({lost.mean():.1%})")
    Z = Z[Z.built >= Z.pos.map(FLOOR_B)]
    for k in ("pass", "run"): Z = Z.merge(R[R.kind == k][["season", "week", "opp", "z", "rk"]].rename(columns={"z": f"z_{k}", "rk": f"rk_{k}"}), on=["season", "week", "opp"], how="inner")
    return Z.reset_index(drop=True)


def fix(tr, te, z):
    b = np.polyfit(tr[z], tr.miss, 1); return te.miss.values - np.polyval(b, te[z]), te.miss.values - tr.miss.mean(), b[0]


def boot(d, k1, k2, level=98.75, n=3000):
    W = pd.DataFrame(dict(a=k1.values, b=k2.values, d=np.asarray(d), n=1.)).groupby(["a", "b"])[["d", "n"]].sum().values; v = W[np.random.default_rng(116).integers(0, len(W), (n, len(W)))].sum(1)
    return np.percentile(v[:, 0] / v[:, 1], [50 - level / 2, 50 + level / 2])


def test(Z, z, veto=None):
    """Leave one season out; (difference in squared error, its range, seasons lower, veto difference, slope)."""
    d = pd.Series(0., index=Z.index)
    for s in sorted(Z.season.unique()):
        te = Z.season == s; a, b, _ = fix(Z[~te], Z[te], z); d[te] = a ** 2 - b ** 2
    lo, hi = boot(d, Z.season, Z.week); by = d.groupby(Z.season).mean(); v = np.nan; slope = np.polyfit(Z[z], Z.miss, 1)[0]
    if veto is not None: a, b, _ = fix(Z, veto, z); v = (a ** 2 - b ** 2).mean()
    return d.mean(), lo, hi, int((by < 0).sum()), len(by), v, slope


def self_test():
    r = np.random.default_rng(3); n = 8000; Z = pd.DataFrame(dict(season=r.choice(SHOWN, n), week=r.integers(2, 18, n), z=r.normal(size=n))); Z["miss"] = .8 * Z.z + r.normal(0, 6, n); t = test(Z, "z"); assert t[2] < 0 and t[3] == 4 and abs(t[6] - .8) < .25, t
    bad = 0
    for i in range(40): Z["w"] = r.permutation(Z.z.values); t = test(Z, "w"); bad += t[2] < 0 and t[3] == 4
    assert bad <= 1, bad; print(f"self-test: a planted 0.8 a step is found; shuffled ratings pass {bad} of 40")
    T = team_games([2023, 2024]); g = T[T.season == 2024]; a = before(g, 9, {}); h = g.copy(); h.loc[h.week >= 9, ["pe", "re"]] += 50; assert before(h, 9, {}) == a; h.loc[h.week == 8, "pe"] += 50; assert before(h, 9, {}) != a
    print("self-test: later games don't touch an earlier week's rating, earlier ones do")
    x = pd.DataFrame([(1, "A", "B", 5., 10, 0., 10), (1, "B", "A", -5., 10, 0., 10), (2, "A", "C", 5., 10, 0., 10)], columns=["week", "off", "dfn", "pe", "pn", "re", "rn"]); lg = 5 / 30
    want = (.5 - (.5 + 4 * lg) / 5) / 5; got = before(x, 3, {})["B", "pass"]; assert abs(got - want) < 1e-12, (got, want); print("self-test: a rating by hand agrees")
    try: team_games([2009, 1998]); raise AssertionError("a missing season went through")
    except SystemExit: print("self-test: a missing team file stops it")


def main():
    self_test()
    if sys.argv[1:] == ["self"]: return
    T = team_games(range(2010, 2027)); R = ratings(T); say(f"# J116: pass and run defenses; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; ratings from {len(T)} team-games, 2010-2026 (2010 only as the season before 2011, 2026 through Week 15)")
    top = R[(R.season == 2026) & (R.week == 15)]; [say(f"   2026 before Week 15, {k}: best {', '.join(top[top.kind == k].sort_values('rk').opp[:5])}; worst {', '.join(top[top.kind == k].sort_values('rk').opp[-5:])}") for k in ("pass", "run")]
    say("\n## A. What happened: full-PPR points less his own average so far, by the defense's rank, less the season's average for the position (2011-2025, Weeks 5 on; 15 seasons)")
    P = players(); P = P[(P.week >= 5) & (P.n >= 3) & (P.avg >= P.pos.map(FLOOR_A))]
    for pos in ("QB", "WR", "TE", "RB"):
        for k in ("pass", "run"):
            d = P[P.pos == pos].merge(R[R.kind == k], on=["season", "week", "opp"]); d["m"] = d.pts - d.avg; d["m"] -= d.groupby("season").m.transform("mean"); d["g"] = grp(d.rk); m = d.groupby("g").m.mean(); y = d.pivot_table(index="season", columns="g", values="m"); gap = y["25-32"] - y["1-8"]
            say(f"{pos} by {k} defense{'  <- his own' if OWN[pos] == k else ''}: {len(d)} games, average so far {d.avg.mean():.1f}; best 8 {m['1-8']:+.2f}, middle {m['9-24']:+.2f}, worst 8 {m['25-32']:+.2f}; worst less best {m['25-32'] - m['1-8']:+.2f}, that way in {int((gap > 0).sum())} of {len(gap)} seasons")
    say("\n## B. What the shown number does about it (2022-2025, Weeks 2 on, shown 12+ QB / 6+ others; the number fit on earlier seasons only)")
    Z = shown(R); Z["miss"] = Z.ppr - Z.built; A, V = Z[Z.season <= 2025].reset_index(drop=True), Z[Z.season == 2026]; say(f"   {len(A)} player-games in 4 seasons, {len(V)} in 2026 Weeks 2-15"); res = []
    for pos in ("QB", "WR", "TE", "RB"):
        k = OWN[pos]; a, v = A[A.pos == pos].reset_index(drop=True), V[V.pos == pos]; a["g"] = grp(a[f"rk_{k}"]); q = a[a.n >= 3].copy(); q["mv"] = q.built - q.avg; q["real"] = q.ppr - q.avg; c = q[["mv", "real"]].mean(); m = q.groupby("g")[["mv", "real"]].mean() - c; r = a.groupby("g").miss.mean()
        say(f"{pos}, {k} defense, {len(a)} rows: against the best 8 the shown number moves {m.mv['1-8']:+.2f} and he moves {m.real['1-8']:+.2f}; against the worst 8 {m.mv['25-32']:+.2f} and {m.real['25-32']:+.2f} | miss left (points less shown): best 8 {r['1-8']:+.2f}, middle {r['9-24']:+.2f}, worst 8 {r['25-32']:+.2f}")
        d, lo, hi, won, of, ve, sl = test(a, f"z_{k}", v); ok = hi < 0 and won == of and ve <= 0; moved = np.abs(sl * a[f"z_{k}"]).gt(.05).sum(); assert moved > 0; res.append(ok)
        say(f"   the test: slope {sl:+.3f} a step, squared error {d:+.4f} [98.75% {lo:+.4f}, {hi:+.4f}] (point difference; range by bootstrap), lower in {won} of {of}; 2026 {ve:+.4f}; {moved} of {len(a)} rows would move more than 0.05: {'PASSES' if ok else 'no'}")
    os.makedirs(f"{HERE}/out", exist_ok=True); open(f"{HERE}/out/run.txt", "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
