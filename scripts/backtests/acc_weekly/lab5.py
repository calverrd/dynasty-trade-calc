"""J100 part 5: Schedule Edge over the rest of the season and over Weeks 15-17, as it stood after Weeks 6, 8, 10 and 12. PLAN.md.

python3 lab5.py --build  runs the page's code on each season (edge_page.mjs) and saves the rows; --dry [seed]  each team is given another team's results; --plant  the same, then the page's own edge is really there; no flag: the run"""
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

from common import FIX, HERE, POS, RAW, SEASONS, TMP, Log, by_season, live, stamp

DRY, PLANT, BUILD = "--dry" in sys.argv, "--plant" in sys.argv, "--build" in sys.argv
rng = np.random.default_rng(int(sys.argv[2]) if DRY and len(sys.argv) > 2 else 5)
ASOF, LASTW, LAM = [6, 8, 10, 12], 17, 2000.     # graded after these weeks; the league final; the page's own ridge penalty (N184)
K = 4; A = .05 / K
F = f"{TMP}/lab5.pkl"
X = [f"x{i}" for i in range(6)]


def build():
    g = pd.read_csv(f"{RAW}/games.csv", low_memory=False); g = g[(g.game_type == "REG") & g.season.isin(SEASONS)]
    os.makedirs(f"{TMP}/lines", exist_ok=True); open(f"{TMP}/live_index.html", "w").write(live("index.html")); out = []
    for y in SEASONS:
        rows = [[int(r.week), r.home_team, r.away_team, None if pd.isna(r.spread_line) else float(r.spread_line), None if pd.isna(r.total_line) else float(r.total_line),
                 "closed" if r.roof in ("open", "closed") else r.roof if isinstance(r.roof, str) else None] for r in g[g.season == y].itertuples()]   # a retractable roof counts as closed before the game, as build_lines.py has it
        json.dump(rows, open(f"{TMP}/lines/{y}.json", "w"))
        r = subprocess.run(["node", f"{HERE}/edge_page.mjs", f"{TMP}/live_index.html", f"{HERE}/../../../data/stats", f"{TMP}/lines", str(y), ",".join(map(str, range(2, 15)))], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-800:]
        d = pd.DataFrame(json.loads(r.stdout), columns=["t", "w", "pos", "tm", "opp", "ln", "edge"] + X + ["fpa", "y", "avg"]); d["yr"] = y; out.append(d); print(y, len(d), flush=True)
    pd.concat(out, ignore_index=True).to_pickle(F)


if BUILD:
    build(); sys.exit()
say = Log("lab5.txt", DRY or PLANT)
D = pd.read_pickle(F); D = D[D.w <= LASTW].reset_index(drop=True)
assert (D.w >= D.t).all() and not (D.ln.eq(1) & (D.w > D.t)).any(), "a line the page couldn't have"
D["res"] = D.y - D.avg                            # points of the team's whole position group against its own average so far
if DRY or PLANT:                                  # every team gets another team's games against its average, one deal a season and position
    out = []
    for (y, p), q in D.groupby(["yr", "pos"]):
        t = sorted(q.tm.unique()); m = dict(zip(t, rng.permutation(t))); r = q.set_index(["t", "w", "tm"]).res; k = pd.MultiIndex.from_arrays([q.t, q.w, q.tm.map(m)]); out.append(pd.Series(r.reindex(k).values, index=q.index))
    D["res"] = pd.concat(out); D = D[D.res.notna()].copy()
if PLANT:
    D["res"] += D.edge
KEY = ["yr", "t", "w", "pos"]
D["yc"] = D.res - D.groupby(KEY).res.transform("mean")


def ridge(tr):
    x = tr[X].values; s = x.std(0) + 1e-9; return np.linalg.solve((x / s).T @ (x / s) + LAM * np.eye(6), (x / s).T @ tr.yc.values) / s


def refit(train_of):
    """the page's rating with weights learned only on train_of(season): two fits a position, no line and line posted, games up to three weeks ahead, as se_final.py"""
    o = pd.Series(np.nan, index=D.index); T = D[D.w <= D.t + 3]
    for y in SEASONS:
        S = train_of(y)
        if len(S) < 3:
            continue
        for p in POS:
            for ln in (0, 1):
                te = D[(D.yr == y) & (D.pos == p) & (D.ln == ln)]; o[te.index] = te[X].values @ ridge(T[T.yr.isin(S) & (T.pos == p) & (T.ln == ln)])
    return o


D["held"] = refit(lambda y: [s for s in SEASONS if s != y]); D["walk"] = refit(lambda y: [s for s in SEASONS if s < y])
WIN = {"rest of the season": (lambda d: d, 3), "Weeks 15-17": (lambda d: d[d.w >= 15], 2)}


def window(d, least):
    g = d.groupby(["yr", "t", "pos", "tm"]).agg(n=("w", "size"), res=("res", "mean"), avg=("avg", "mean"), y=("y", "mean"), **{c: (c, "mean") for c in ("held", "walk", "edge", "fpa")}).reset_index(); return g[g.n >= least]


def rho(g, c):
    return g[g[c].notna()].groupby(["yr", "t", "pos"])[[c, "res"]].apply(lambda q: q[c].rank().corr(q.res.rank()))


OK = lambda r: "PASSES" if r["lo"] > 0 and r["up"] >= .75 * r["n"] else "THE WRONG WAY" if r["hi"] < 0 else "not shown"
show = lambda r, d=3: f"{r['m']:+.{d}f} [{r['lo']:+.{d}f}, {r['hi']:+.{d}f}], {r['up']} of {r['n']} seasons"
yr = lambda s: s.index.get_level_values("yr")
say("J100 part 5. Schedule Edge, the live page's own rating as it stood after Weeks", ", ".join(map(str, ASOF)), "|", stamp(), "| DRY" if DRY else "| PLANTED" if PLANT else "")
C = D[D.t.isin([a + 1 for a in ASOF])]
g4 = window(D[(D.w <= D.t + 3) & (D.yr >= 2014)], 3); a, b = rho(g4, "walk"), rho(g4, "fpa")
say(f"Check against the lab on file (next 4 weeks, 2014-2025, all weeks, weights from earlier seasons; on file 0.131 against 0.092 with seasons from 2002): {a.groupby('yr').mean().mean():.3f} against {b.groupby('yr').mean().mean():.3f}")
say(f"{K} looks, ranges {100 * (1 - A):.2f}%, whole seasons resampled. Rank match: 32 teams in order of the rating against what their position group then scored over its own average (0 = no use, 1 = perfect). Weights learned on the other seasons.")
for n, (f, least) in WIN.items():
    g = window(f(C), least); e, r = rho(g, "held"), rho(g, "fpa"); q1, q2 = by_season(yr(e), e.values, a=A), by_season(yr(e), (e - r).values, a=A)
    say(f"\n{n.upper()}: {len(g)} team-positions, {g.n.mean():.1f} games each, {g.yr.nunique()} seasons")
    say(f"  against no edge at all: {show(q1)}  => {OK(q1)}")
    say(f"  against raw points allowed ({r.groupby('yr').mean().mean():.3f}): {show(q2)}  => {OK(q2)}")
    say("  Printed, no rule. By season: " + " ".join(f"{k % 100}:{v:+.2f}" for k, v in q1["s"].items()))
    say("  after Week " + ", ".join(f"{a_}: {e.xs(a_ + 1, level='t').mean():+.3f} (raw {r.xs(a_ + 1, level='t').mean():+.3f})" for a_ in ASOF) + " | " + ", ".join(f"{p} {e.xs(p, level='pos').mean():+.3f} (raw {r.xs(p, level='pos').mean():+.3f})" for p in POS))
    h = g[g.yr >= 2014]; wf, rf = rho(h, "walk"), rho(h, "fpa"); sh = rho(g, "edge")
    say(f"  weights from earlier seasons only, 2014-2025: {show(by_season(yr(wf), wf.values, a=.05))} (95%); over raw {show(by_season(yr(wf), (wf - rf).values, a=.05))} | the page's shipped weights (they have seen these seasons): {sh.mean():+.3f}")
    v = []
    for p in POS:
        z = {c: [] for c in ("held", "fpa")}
        for _, q in g[g.pos == p].groupby(["yr", "t"]):
            if len(q) >= 24:
                for c in z: s = q.sort_values(c); z[c].append((s.tail(8).res.mean() - s.head(8).res.mean(), s.tail(8)[c].mean() - s.head(8)[c].mean()))
        v.append(f"{p} {np.mean([k[0] for k in z['held']]):+.1f} (the rating said {np.mean([k[1] for k in z['held']]):.1f}; by raw points allowed {np.mean([k[0] for k in z['fpa']]):+.1f})")
    say("  the 8 easiest schedules less the 8 hardest, real points a game for the whole group: " + ", ".join(v))
    m0, m1 = ((g.res) ** 2).mean(), ((g.res - g.held) ** 2).mean(); say(f"  average squared miss of the group's points a game: his average so far {m0:.1f}, with the edge added {m1:.1f}")
