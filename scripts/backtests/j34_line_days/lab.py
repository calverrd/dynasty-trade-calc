#!/usr/bin/env python3
"""J34 part A, an audit: how much of what the betting lines add to our own number is still there on each day the page is built? PLAN.md. No pass rule, nothing ships from it.
  python3 -I lab.py --step0 FRAME                 today's number from this harness = the lab recipe's (closing lines, one season), and the recorded miss
  python3 -I lab.py --score FRAME LINES GAMES     after the season is final. FRAME = stack_lab/dump_frame.py's pickle, LINES = lines_asof.py's file, GAMES = the schedule file
Each season is projected by one fit on the seasons before it, trained as today (closing lines); only the lines of the games being projected change:
  close   the schedule file's lines (what the backtests report)
  tue ... sun   the lines at that day's build
  none    no lines: each team's average implied points in this season's earlier weeks, pulled toward last season's; the same for its opponent
It grades our own half of the page's number (the page mixes it with Sleeper's, which has its own lines)."""
import os, pickle, sys, warnings

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
POS = ["QB", "RB", "WR", "TE"]; DAYS = ["tue", "wed", "thu", "sat", "sun"]; LINE = ["implied_team_total", "team_spread", "total_line", "opp_implied"]
DECIDE, APART, CHECK = range(2021, 2026), [2020], [2026]   # 2020's history holds 85% of the lines; 2026 was already a veto season
FIRST_WEEK = 2          # Week 1 has no earlier week to average for "none"
PULL = 4                # games of weight on last season's average in "none" (hand-set: build_proj.py's own 4, NUMBERS P2)
THIRD = 1 / 3           # part B runs only if this much of the lines' gain is gone on Tuesday (PLAN.md)
TIERS = {"QB": (6, 16), "RB": (12, 36), "WR": (12, 36), "TE": (6, 16)}   # start / sit pairs, as active_odds_lab


class Recipe:
    """build_proj.py's predict_ppr with the fits kept, so one season's fit projects many versions of the same games. --step0 holds it to stack_lab/plib.py's copy."""

    def __init__(s, train, d):
        s.parts = {}; F, FC, FT = d["F"], d["F_COMP"], d["F_TIER"]
        for p in POS:
            if p == "TE":
                f = F + FC + ["isQB", "isRB", "isWR"]; s.parts[p] = [(f, s.fit(train, f, train.c_rec)), (f, s.fit(train, f, train.ppr - train.c_rec))]
            else:
                t = train[train.position == p]; f = F + (FT if p == "RB" else []); s.parts[p] = [(f, s.fit(t, f, t.ppr))]

    @staticmethod
    def fit(t, f, y):
        r = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=50.0))
        h = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.04, max_iter=300, min_samples_leaf=40, l2_regularization=5.0, random_state=42)
        return r.fit(t[f], y), h.fit(t[f], y)

    def predict(s, x):
        out = pd.Series(np.nan, index=x.index)
        for p in POS:
            m = x.position == p
            if m.any(): out[m] = sum(0.5 * r.predict(x[m][f]) + 0.5 * h.predict(x[m][f]) for f, (r, h) in s.parts[p])
        return out.clip(lower=0)


def by_team(g, spread="spread_line", total="total_line"):
    """Two rows a game: the builder's four line inputs for each side (positive spread = favored)."""
    a = pd.DataFrame(dict(season=g.season, week=g.week, team=g.home_team, team_spread=g[spread], total_line=g[total])); b = pd.DataFrame(dict(season=g.season, week=g.week, team=g.away_team, team_spread=-g[spread], total_line=g[total]))
    t = pd.concat([a, b], ignore_index=True); t["implied_team_total"] = (t.total_line + t.team_spread) / 2; t["opp_implied"] = t.total_line - t.implied_team_total
    return t


def no_lines(games):
    """What a build without this week's lines would know: each team's average implied points over this season's earlier weeks (their closing lines are past by then), with PULL games of last season's average."""
    g = games[games.game_type == "REG"]; t = by_team(g).merge(pd.concat([g[["season", "week", "home_team", "away_team"]].set_axis(["season", "week", "team", "opp"], axis=1), g[["season", "week", "away_team", "home_team"]].set_axis(["season", "week", "team", "opp"], axis=1)]), on=["season", "week", "team"])
    t = t.sort_values(["team", "season", "week"]); k = t.groupby(["team", "season"]).implied_team_total; cum, n = k.transform(lambda x: x.shift(1).cumsum()).fillna(0), t.groupby(["team", "season"]).cumcount()
    last = t.groupby(["team", "season"]).implied_team_total.mean(); lg = t.groupby("season").implied_team_total.mean()
    prev = np.array([last.get((a, s - 1), lg.get(s - 1, 22.5)) for a, s in zip(t.team, t.season)]); prev = np.where(np.isnan(prev), 22.5, prev)
    t["imp0"] = (cum + PULL * prev) / (n + PULL); o = t[["season", "week", "team", "imp0"]].rename(columns=dict(team="opp", imp0="opp0")); t = t.merge(o, on=["season", "week", "opp"])
    return pd.DataFrame(dict(season=t.season, week=t.week, team=t.team, implied_team_total=t.imp0, opp_implied=t.opp0, total_line=t.imp0 + t.opp0, team_spread=t.imp0 - t.opp0))


def swap(x, lines):
    """The rows of x with their line inputs taken from `lines` (season, week, team). Rows without one come back empty."""
    m = x[["season", "week", "team"]].merge(lines.drop_duplicates(["season", "week", "team"]), on=["season", "week", "team"], how="left"); y = x.copy()
    for c in LINE: y[c] = m[c].to_numpy()
    return y


def versions(games, A):
    v = {"close": by_team(games[games.game_type == "REG"]), "none": no_lines(games)}
    for d in DAYS: v[d] = by_team(A[A.day == d])
    return v


def project(T, d, V, seasons):
    out = []
    for S in seasons:
        tr, te = T[T.season < S], T[(T.season == S) & (T.week >= FIRST_WEEK)].copy(); R = Recipe(tr, d); r = te[["player_id", "season", "week", "position", "team", "ppr"]].copy(); full = pd.Series(True, index=te.index); X = {}
        for n, L in V.items(): X[n] = swap(te, L); full &= X[n][LINE].notna().all(axis=1)
        for n in V: r[n] = R.predict(X[n])
        r["full"] = full; out.append(r); print(f"  {S}: fit on {tr.season.min()}-{tr.season.max()}, {len(te)} rows, {int((~full).sum())} left out (a line missing on some day)", flush=True)
    return pd.concat(out)


def matched(r, names, ref="close"):
    """Shift each version to the closing version's mean by position, so projecting everybody lower can't look like skill."""
    r = r.copy(); g = r.groupby("position")
    for n in names: r[n] = r[n] - g[n].transform("mean") + g[ref].transform("mean")
    return r


def pairs(r, names):
    """Share of start / sit pairs each version orders right: same week and position, both inside the tier by the versions' average, different scores; a tied projection counts half."""
    r = r.assign(avg=r[names].mean(axis=1)); hit, n = dict.fromkeys(names, 0.0), 0
    for (s, w, p), g in r.groupby(["season", "week", "position"]):
        lo, hi = TIERS[p]; g = g.sort_values("avg", ascending=False).iloc[lo - 1:hi]; y = g.ppr.to_numpy(); i, j = np.triu_indices(len(g), 1); keep = y[i] != y[j]; i, j = i[keep], j[keep]; n += len(i)
        for k in names: x = g[k].to_numpy(); hit[k] += float((np.sign(x[i] - x[j]) == np.sign(y[i] - y[j])).sum() + 0.5 * (x[i] == x[j]).sum())
    return {k: hit[k] / max(n, 1) for k in names}, n


def left(r, day, draws=3000, seed=1):
    """Share of the lines' gain still there: (none - day) / (none - close) in squared error, with a 90% range by season-week."""
    e = lambda n: (r[n] - r.ppr) ** 2; g = pd.DataFrame(dict(s=r.season, w=r.week, a=e("none") - e(day), b=e("none") - e("close"))).groupby(["s", "w"])[["a", "b"]].sum().to_numpy()
    i = np.random.default_rng(seed).integers(0, len(g), (draws, len(g))); z = g[i].sum(1); q = np.quantile(z[:, 0] / z[:, 1], [.05, .95]) if (z[:, 1] > 0).all() else (np.nan, np.nan)
    return g[:, 0].sum() / g[:, 1].sum(), q[0], q[1], g[:, 1].sum() / len(r)


def table(r, title):
    names = ["close"] + DAYS + ["none"]; r = r[r.full]; m = matched(r, names); print(f"\n## {title}: {len(r)} player-games, seasons {sorted(r.season.unique())}")
    for p in ["ALL"] + POS:
        x, y = (m, r) if p == "ALL" else (m[m.position == p], r[r.position == p]); ss, n = pairs(x, names)
        print(f"{p} (n {len(x)}, {n} pairs)"); [print(f"  {k:6s} squared error {((x[k] - x.ppr) ** 2).mean():8.3f}   bias before matching {(y[k] - y.ppr).mean():+.3f}   start / sit {100 * ss[k]:.1f}%") for k in names]
    res = {}
    for d in DAYS: res[d] = left(m, d); print(f"{d}: {100 * res[d][0]:.0f}% of the lines' gain left [{100 * res[d][1]:.0f}, {100 * res[d][2]:.0f}] (the gain on closing lines: {res[d][3]:.3f} squared error)")
    return res


def step0(frame):
    os.environ.setdefault("LAB_DIR", os.path.dirname(os.path.abspath(frame))); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "stack_lab")); import plib
    d = pickle.load(open(frame, "rb")); T = d["train"].copy(); T = T.loc[:, ~T.columns.duplicated()]; S = 2024; te = T[T.season == S]
    a, b = plib.predict_ppr(T[T.season < S], te, d), Recipe(T[T.season < S], d).predict(te); gap = float((a - b).abs().max()); print(f"{S}: {len(te)} rows, largest gap to the lab recipe {gap:.2e}; closing-line miss {(b - te.ppr).abs().mean():.4f}")
    if gap > 1e-9: sys.exit("no match, no audit")


def score(frame, lines, gpath):
    from season_final import require_final, thin
    from stamp import stamp
    sched = require_final(gpath, ()); print(stamp(__file__)); step0(frame); d = pickle.load(open(frame, "rb")); T = d["train"].copy(); T = T.loc[:, ~T.columns.duplicated()]; why = thin(T, "the frame", sched); (why and sys.exit(why))
    games, A = pd.read_csv(gpath, low_memory=False), pd.read_csv(lines); V = versions(games, A); L = V["close"].merge(T[["season", "week", "team"] + LINE].drop_duplicates(["season", "week", "team"]), on=["season", "week", "team"], suffixes=("", "_t"))
    off = L[(L.implied_team_total - L.implied_team_total_t).abs() > 1e-9]; print(f"closing lines equal the training rows' on {len(L) - len(off)} of {len(L)} team-games")
    if len(off): sys.exit("the frame and the schedule file disagree: build the frame again from this file")
    r = project(T, d, V, [*APART, *DECIDE, *CHECK]); assert (r[r.full].tue != r[r.full].close).any(), "Tuesday's lines moved nothing: not an audit"
    main = table(r[r.season.isin(DECIDE)], "2021-2025"); table(r[r.season.isin(APART)], "2020, apart (its history lacks lines)"); table(r[r.season.isin(CHECK)], "2026, a check")
    gone = 1 - main["tue"][0]; print(f"\nOn Tuesday {100 * gone:.0f}% of the lines' gain is gone. Part B (a shrink on the line inputs) " + ("may run when it has a slot." if gone >= THIRD else "doesn't run: under a third, too little to win back."))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--step0"] and len(a) == 2: step0(a[1])
    elif a[:1] == ["--score"] and len(a) == 4:
        from season_final import once
        with once(os.path.join(HERE, "run.txt"), *(os.path.dirname(os.path.abspath(x)) for x in a[1:])): score(*a[1:])
    else: sys.exit(__doc__)
