#!/usr/bin/env python3
"""J118, PLAN.md. usage: python3 rb_places.py make SEASON    one season's plays -> ~/proj_lab/rb_places/<season>.pkl (no scoring)
                          python3 rb_places.py [self]        the self-tests, then the run -> out/run.txt"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.expanduser("~"); RAW = os.environ.get("RAW_DIR", f"{H}/dec22_raw"); D = f"{H}/proj_lab/rb_places"
sys.path.insert(0, os.path.join(HERE, "..", "def_split")); A = sys.argv[1:]; sys.argv = [sys.argv[0], "self"]
import def_split as J  # noqa: E402   J116: the shown rows and their floors, the bootstrap
PULL, LONG, NEAR, LEVEL = 4, 10, 10, 100 * (1 - .05 / 8)     # P3's pull; a long run is 10+ yards and "near" starts inside the 10 (by hand, not tried any other way); 8 tests in the family
CUT, G1, G2, PPG = 9, 5, 4, 6     # Part A: Weeks 1-9 against 10 on, 5+ and 4+ games, 6+ points a game (by hand, not tried any other way)
PARTS = ["rec", "long", "near", "oth"]; NAME = {"rec": "catches", "long": "long runs", "near": "near the goal line", "oth": "other runs"}; USE = PARTS[:3]
L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))


def make(s):
    c = ["season_type", "week", "posteam", "two_point_attempt", "complete_pass", "receiver_player_id", "receiving_yards", "rusher_player_id", "rushing_yards", "pass_touchdown", "rush_touchdown", "td_player_id", "yardline_100"]
    p = pd.read_csv(f"{RAW}/pbp/pbp_{s}.csv.gz", usecols=c, low_memory=False); p = p[(p.season_type == "REG") & (p.two_point_attempt != 1) & p.posteam.notna()]; p = p[p.week <= 15] if s == 2026 else p
    pos = pd.read_csv(f"{RAW}/stats_{s}.csv", low_memory=False, usecols=["player_id", "position"]).drop_duplicates("player_id").set_index("player_id").position
    a = p[p.receiver_player_id.notna()]; r = pd.DataFrame(dict(week=a.week, pid=a.receiver_player_id, part="rec", pts=a.complete_pass.fillna(0) + a.receiving_yards.fillna(0) * .1 + 6. * ((a.pass_touchdown == 1) & (a.td_player_id == a.receiver_player_id))))
    b = p[p.rusher_player_id.notna()]; y = b.rushing_yards.fillna(0); q = pd.DataFrame(dict(week=b.week, pid=b.rusher_player_id, part=np.select([b.yardline_100 <= NEAR, y >= LONG], ["near", "long"], "oth"), pts=y * .1 + 6. * ((b.rush_touchdown == 1) & (b.td_player_id == b.rusher_player_id))))
    x = pd.concat([r, q]); x = x[x.pid.map(pos) == "RB"]; g = x.pivot_table(index=["pid", "week"], columns="part", values="pts", aggfunc="sum", fill_value=0.).reindex(columns=PARTS, fill_value=0.).reset_index()
    os.makedirs(D, exist_ok=True); g.to_pickle(f"{D}/{s}.pkl"); print(s, len(g), "backs' games")


def load(seasons):
    for s in seasons:
        if not os.path.exists(f"{D}/{s}.pkl"): raise SystemExit(f"stopped: no plays made for {s}")
    return {s: pd.read_pickle(f"{D}/{s}.pkl") for s in seasons}


def before(g, W, pull=PULL):
    """Each back's parts a game going into week W, from weeks before W only, pulled toward the average back's."""
    t = g[g.week < W]; k = t.groupby("pid"); return (k[PARTS].sum() + pull * t[PARTS].mean()).div(k.size() + pull, axis=0)


def halves(P):
    out = []
    for s in range(J.FIRST, J.LAST + 1):
        g = P[s]; a, b = g[g.week <= CUT].groupby("pid"), g[g.week > CUT].groupby("pid"); x, y = a[PARTS].mean(), b[PARTS].mean(); x = x[(a.size() >= G1) & (x.sum(axis=1) >= PPG)]; y = y[b.size() >= G2]
        z = x.join(y, rsuffix="2", how="inner"); z["later"] = z[[p + "2" for p in PARTS]].sum(axis=1); out.append((z - z.mean()).assign(season=s))
    return pd.concat(out)


def worth(z): return np.linalg.lstsq(z[PARTS].values, z.later.values, rcond=None)[0]


def part_a(P):
    Z = halves(P); say(f"\n## A. What a point of each kind is worth later the same season ({J.FIRST}-{J.LAST}, {Z.season.nunique()} seasons, {len(Z)} backs' seasons; Weeks 1-{CUT} against Weeks {CUT + 1} on; points a game)")
    b = worth(Z); r = np.random.default_rng(118); by = {s: g for s, g in Z.groupby("season")}; B = np.array([worth(pd.concat([by[s] for s in r.choice(list(by), len(by))])) for _ in range(2000)]); q = np.percentile(B, [2.5, 97.5], axis=0)
    for i, p in enumerate(PARTS): say(f"{NAME[p]}: repeats at {np.corrcoef(Z[p], Z[p + '2'])[0, 1]:.2f}; one point of it is worth {b[i]:+.2f} a game later [95% {q[0, i]:+.2f}, {q[1, i]:+.2f}]; its own part keeps {np.polyfit(Z[p], Z[p + '2'], 1)[0]:.2f} of itself")
    g = np.percentile(B[:, 0] - B[:, 1], [2.5, 97.5]); say(f"a point from catches less a point from long runs: {b[0] - b[1]:+.2f} [95% {g[0]:+.2f}, {g[1]:+.2f}] (point difference; range by bootstrap over seasons)")


def fix(tr, te, c):
    b = np.linalg.lstsq(np.column_stack([np.ones(len(tr)), tr[c].values]), tr.miss.values, rcond=None)[0]; return te.miss.values - np.column_stack([np.ones(len(te)), te[c].values]) @ b, te.miss.values - tr.miss.mean(), b[1:]


def test(Z, c, V=None):
    d = pd.Series(0., index=Z.index)
    for s in sorted(Z.season.unique()): te = Z.season == s; a, b, _ = fix(Z[~te], Z[te], c); d[te] = a ** 2 - b ** 2
    lo, hi = J.boot(d, Z.season, Z.week, LEVEL); by = d.groupby(Z.season).mean(); v = np.nan
    if V is not None: a, b, _ = fix(Z, V, c); v = (a ** 2 - b ** 2).mean()
    return d.mean(), lo, hi, int((by < 0).sum()), len(by), v, fix(Z, Z, c)[2]


def self_test(P):
    r = np.random.default_rng(5); n = 6000; Z = pd.DataFrame(dict(season=r.choice(J.SHOWN, n), week=r.integers(2, 18, n), **{p: r.normal(size=n) for p in USE})); Z["miss"] = .8 * Z.long + r.normal(0, 6, n); t = test(Z, USE); assert t[2] < 0 and t[3] == 4 and abs(t[6][1] - .8) < .25 and abs(t[6][0]) < .25, t
    bad = 0
    for _ in range(40):
        for p in USE: Z[p] = r.permutation(Z[p].values)
        t = test(Z, USE); bad += t[2] < 0 and t[3] == 4
    assert bad <= 1, bad; print(f"self-test: a planted 0.8 is found where it was put; shuffled ones pass {bad} of 40")
    g = P[2024]; a = before(g, 9); U = g.copy(); U.loc[U.week >= 9, PARTS] += 50; near = lambda b: np.allclose(a, b, atol=1e-9); assert near(before(U, 9)); U.loc[U.week == 8, "long"] += 50; assert not near(before(U, 9)); print("self-test: later games don't touch an earlier week")
    f = pd.read_csv(f"{RAW}/stats_2024.csv", low_memory=False); f = f[(f.season_type == "REG") & (f.position == "RB")]
    for w, m, k in (((f.rushing_yards * .1 + 6 * f.rushing_tds).sum(), g[["long", "near", "oth"]].sum().sum(), "runs"), ((f.receptions + f.receiving_yards * .1 + 6 * f.receiving_tds).sum(), g.rec.sum(), "catches")): assert abs(m / w - 1) < .005, (k, m, w); print(f"self-test: 2024 {k}: {m:.0f} points here, {w:.0f} in the weekly file")
    assert (g[PARTS].abs().sum() > 500).all()
    try: load([1998]); raise AssertionError("a missing season went through")
    except SystemExit: print("self-test: a missing season stops it")


def main():
    P = load(range(J.FIRST, 2027)); self_test(P)
    if A == ["self"]: return
    say(f"# J118: a back by where his points come from; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; plays of {J.FIRST}-{J.LAST} and 2026 through Week 15"); part_a(P)
    say("\n## B. Does it help the shown number (2022-2025, Weeks 2 on, backs shown 6+)")
    Z = J.shown(J.ratings(J.team_games(range(2010, 2027)))); L.extend(J.L[-1:]); Z = Z[Z.pos == "RB"]; Z["miss"] = Z.ppr - Z.built; n0 = len(Z)
    q = pd.concat([before(P[s], W)[USE].reset_index().assign(season=s, week=W) for s in J.SHOWN + [2026] for W in range(2, 19)]); Z = Z.merge(q, on=["season", "week", "pid"], how="left"); assert len(Z) == n0; none = Z.rec.isna()
    Z[USE] = Z[USE].fillna(Z.groupby(["season", "week"])[USE].transform("mean")); say(f"   {n0} rows, {int(none.sum())} with no play before that week: the average back's parts")
    a, v = Z[Z.season <= 2025].reset_index(drop=True), Z[Z.season == 2026]; d, lo, hi, won, of, ve, b = test(a, USE, v); ok = hi < 0 and won == of and ve <= 0; mv = (a[USE] - a[USE].mean()).values * b; assert (np.abs(mv) > .05).any(axis=0).all(), np.abs(mv).max(0)
    say(f"T1: {len(a)} rows; " + ", ".join(f"{NAME[p]} x {b[i]:+.2f}" for i, p in enumerate(USE)) + f"; squared error {d:+.4f} [{LEVEL:.3f}% {lo:+.4f}, {hi:+.4f}] (point difference; range by bootstrap), lower in {won} of {of}; 2026 {ve:+.4f} ({len(v)} rows); moves {np.abs(mv.sum(1)).mean():.2f} points on average -> {'PASSES' if ok else 'does not pass'}")
    say("\n   Beside it, no rule: the shown number and what happened, by how much of each part he had so far")
    for p in USE:
        hi_, lo_ = a[a[p] >= a[p].quantile(.75)], a[a[p] <= a[p].quantile(.25)]; say(f"   {NAME[p]}: most ({hi_[p].mean():.1f} a game) shown {hi_.built.mean():.2f}, did {hi_.ppr.mean():.2f} ({len(hi_)}); least ({lo_[p].mean():.1f}) shown {lo_.built.mean():.2f}, did {lo_.ppr.mean():.2f} ({len(lo_)})")
    os.makedirs(f"{HERE}/out", exist_ok=True); open(f"{HERE}/out/run.txt", "w").write("\n".join(L) + "\n")


if __name__ == "__main__": make(int(A[1])) if A[:1] == ["make"] else main()
