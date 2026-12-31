"""J100 part 3: Weekly Report end-zone targets, "Team share". Does it say anything about his next four weeks that targets and points a game don't? PLAN.md.

python3 lab3.py --dry [seed]  what happened next is dealt out inside each week and position; --plant  the same, then ten points of share are worth .05 touchdowns and .5 points a game; no flag: the run"""
import sys

import numpy as np
import pandas as pd

from common import SEASONS, Log, by_season, rows_of, stamp, stats
from report_block import week_block

DRY, PLANT = "--dry" in sys.argv, "--plant" in sys.argv
rng = np.random.default_rng(int(sys.argv[2]) if DRY and len(sys.argv) > 2 else 5)
say = Log("lab3.txt", DRY or PLANT)
WEEKS, AHEAD, FIRST = range(4, 14), 4, 2014    # report weeks (his last three games plus one); the next four weeks end by Week 17; first season scored (three seasons to learn from)
G, TGT, CAL, CALT, NEAR, LEAST = 3, 2.0, 1.5, 1.5, 5, 3   # his games so far, targets a game to be in it, how near in points and in targets, like men wanted and needed
BASE = ["ppg", "tg", "tg3", "tdg"]             # what the page or the box score already shows: points, targets (season, last three weeks), receiving touchdowns a game
K = 4; A = .05 / K


def build():
    M = []
    for y in SEASONS:
        s = stats(y); who = dict(zip(s.pid, s.pos))
        for W in WEEKS:
            ez = week_block(y, W, who)["ez"]                                   # [id, pos, team, last three weeks, % of his team's, season]: every man, the page's order
            a = s[s.w <= W].sort_values("w"); g = a.groupby("pid").agg(pos=("pos", "last"), tm=("team", "last"), lw=("w", "last"), g=("w", "size"), ppg=("pts", "mean"), tg=("targets", "mean"), tdg=("receiving_tds", "mean"))
            l3 = a[a.w > W - 3].groupby("pid").targets.mean().rename("tg3"); q = s[(s.w > W) & (s.w <= W + AHEAD)].groupby("pid").agg(x_td=("receiving_tds", "mean"), x_pts=("pts", "mean"), x_g=("w", "size"))
            g = g[(g.g >= G) & (g.tg >= TGT) & (g.lw >= W - 1) & g.pos.isin(["RB", "WR", "TE"])].join(l3).join(q, how="inner").reset_index()
            sh, c3, cs, rk = {}, {}, {}, {}
            for i, r in enumerate(ez):
                if r[0] not in sh:                                             # a man with two teams in three weeks has two rows: the bigger first, as the page lists him
                    sh[r[0]], c3[r[0]], cs[r[0]], rk[r[0]] = r[4], r[3], r[5], i
            tt = {r[2]: r[3] / (r[4] / 100) for r in ez if r[4]}
            g["share"], g["ez3"], g["on15"] = g.pid.map(sh).fillna(0.), g.pid.map(c3).fillna(0.), g.pid.map(rk).fillna(999) < 15
            g["ezg"] = g.pid.map(cs).fillna(0.) / g.g; g["team3"] = g.tm.map(tt)
            g["yr"], g["W"] = y, W; M.append(g)
    return pd.concat(M, ignore_index=True)


M = rows_of("lab3", build, DRY or PLANT)
if DRY or PLANT:
    ix = M.groupby(["yr", "W", "pos"]).x_td.transform(lambda v: pd.Series(rng.permutation(v.index.values), index=v.index)).values.astype(int); M[["x_td", "x_pts"]] = M.loc[ix, ["x_td", "x_pts"]].values
if PLANT:
    M["x_td"] += .005 * M.share; M["x_pts"] += .05 * M.share
say("J100 part 3. End-zone targets, his share of his team's over the last three weeks: the next four weeks.", stamp(), "| DRY" if DRY else "| PLANTED" if PLANT else "")
say(f"{len(M)} player-weeks of {M.pid.nunique()} men (RB, WR, TE at {TGT:.0f}+ targets a game), report weeks {min(WEEKS)}-{max(WEEKS)} of {M.yr.nunique()} seasons ({M.yr.min()}-{M.yr.max()}). A team throws {M.team3.median():.0f} end-zone targets in three weeks (middle team). {K} looks, ranges {100 * (1 - A):.2f}%.")
OK = lambda r: "PASSES" if r["lo"] > 0 and r["up"] >= .75 * r["n"] else "THE WRONG WAY" if r["hi"] < 0 else "not shown"
show = lambda r, d=3: f"{r['m']:+.{d}f} [{r['lo']:+.{d}f}, {r['hi']:+.{d}f}], {r['up']} of {r['n']} seasons"


def walk(cols, y):
    """a straight line for each position on the seasons before, scored on the next one"""
    o = pd.Series(np.nan, index=M.index)
    for S in range(FIRST, max(SEASONS) + 1):
        for p in ("RB", "WR", "TE"):
            tr, te = M[(M.yr < S) & (M.pos == p)], M[(M.yr == S) & (M.pos == p)]; X = lambda d: np.column_stack([np.ones(len(d))] + [d[c] for c in cols])
            o[te.index] = X(te) @ np.linalg.lstsq(X(tr), tr[y].values, rcond=None)[0]
    return o


say(f"\nA. ON TOP OF what is already there ({', '.join(BASE)}): the drop in average squared miss when the share is added, each season {FIRST}-{max(SEASONS)} by a line learned on earlier ones (% of the miss)")
for y, n in (("x_td", "receiving touchdowns a game"), ("x_pts", "PPR points a game")):
    e = lambda c: (walk(c, y) - M[y]) ** 2
    b, w = e(BASE), e(BASE + ["share"]); m = b.notna(); r = by_season(M.yr[m], 100 * (b - w)[m] / b[m].mean(), a=A)
    say(f"  {n:28s} {show(r)}  => {OK(r)}")
    co = {p: np.linalg.lstsq(np.column_stack([np.ones((M.pos == p).sum()), M.loc[M.pos == p, BASE + ["share"]]]), M.loc[M.pos == p, y].values, rcond=None)[0][-1] * 10 for p in ("RB", "WR", "TE")}
    s_, sb = e(BASE + ["ezg"]), e(BASE + ["ezg", "share"]); r2, r3 = by_season(M.yr[m], 100 * (b - s_)[m] / b[m].mean(), a=.05), by_season(M.yr[m], 100 * (s_ - sb)[m] / b[m].mean(), a=.05)
    say("       ten more points of share, all seasons: " + ", ".join(f"{p} {v:+.3f}" for p, v in co.items()) + f" | no rule, 95%: the season's count a game instead {show(r2)}; the share on top of that count {show(r3)}")
say(f"\nB. THE PAGE'S 15 against men like them: same position and week, points a game within {CAL}, targets a game over three weeks within {CALT}, not in the 15")
out = []
for (y, W, p), g in M.groupby(["yr", "W", "pos"]):
    a, b = g[g.on15], g[~g.on15]
    if not len(b):
        continue
    B = b[["ppg", "tg3"]].values
    for r in a.itertuples():
        d = np.maximum(np.abs(B[:, 0] - r.ppg) / CAL, np.abs(B[:, 1] - r.tg3) / CALT); i = np.argsort(d, kind="stable")[:NEAR]; i = i[d[i] <= 1]
        if len(i) >= LEAST:
            out.append((y, p, r.pid, r.x_td, b.x_td.values[i].mean(), r.x_pts, b.x_pts.values[i].mean(), r.ppg, B[i, 0].mean(), r.tg3, B[i, 1].mean(), r.share, b.share.values[i].mean()))
D = pd.DataFrame(out, columns="yr pos pid td ltd pts lpts ppg lppg tg ltg sh lsh".split())
say(f"  {len(D)} of {int(M.on15.sum())} listed player-weeks matched, {D.pid.nunique()} men; points so far {D.ppg.mean():.1f} and {D.lppg.mean():.1f}, targets {D.tg.mean():.1f} and {D.ltg.mean():.1f}, share {D.sh.mean():.0f}% and {D.lsh.mean():.0f}%")
for a, b, n in (("td", "ltd", "receiving touchdowns a game"), ("pts", "lpts", "PPR points a game")):
    r = by_season(D.yr, D[a] - D[b], a=A); say(f"  {n:28s} {D[a].mean():.3f} against {D[b].mean():.3f}: {show(r)}  => {OK(r)}  | " + ", ".join(f"{p} {(q[a] - q[b]).mean():+.3f} ({len(q)})" for p, q in D.groupby("pos")))
