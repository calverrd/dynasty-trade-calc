"""J100 part 2: Weekly Report team trends. Does a listed team keep doing it over the next three weeks, and do its players score more than men like them? PLAN.md.

python3 lab2.py --dry [seed]  what happened next is dealt out inside each week; --plant  the same, then +2 points of pass rate and +1 a game for passers on "Throwing more" teams; no flag: the run"""
import sys

import numpy as np
import pandas as pd

from common import SEASONS, Log, by_season, rows_of, stamp, stats
from report_block import page_lists, small, week_block

DRY, PLANT = "--dry" in sys.argv, "--plant" in sys.argv
rng = np.random.default_rng(int(sys.argv[2]) if DRY and len(sys.argv) > 2 else 5)
say = Log("lab2.txt", DRY or PLANT)
WEEKS, AHEAD = range(5, 15), 3                 # report weeks (3 games can be told from the season from Week 5); the next three weeks end by Week 17
PPG, G, CAL, NEAR, LEAST = 5.0, 3, 1.5, 5, 3   # a man worth a lineup thought; his games so far; how near in points; how many like men; the fewest
LISTS = {"Throwing more": ("oe", 1, ["QB", "WR", "TE"]), "Running more": ("oe", -1, ["RB"]), "More plays": ("n", 1, ["QB", "RB", "WR", "TE"]), "Fewer plays": ("n", -1, ["QB", "RB", "WR", "TE"])}
PAIR = {"Throwing more": "Running more", "Running more": "Throwing more", "More plays": "Fewer plays", "Fewer plays": "More plays"}
K = 8; A = .05 / K

def build():
    T, M, blocks = [], [], {}
    for y in SEASONS:
        s = stats(y); who = dict(zip(s.pid, s.pos))
        q = pd.read_csv(small(y), usecols=["week", "posteam", "pass_oe", "two_point_attempt"]); q = q[q.two_point_attempt != 1]
        tw = q.groupby(["posteam", "week"]).agg(oe=("pass_oe", "sum"), k=("pass_oe", "count"), n=("week", "size")).reset_index()
        for W in WEEKS:
            o = week_block(y, W, who); blocks[f"{y}|{W}"] = o["teams"]
            nx = tw[(tw.week > W) & (tw.week <= W + AHEAD)].groupby("posteam").agg(oe=("oe", "sum"), k=("k", "sum"), n=("n", "sum"), g=("week", "nunique"))
            for tm, pg, pg3, oe, oe3 in o["teams"]:
                if tm in nx.index and nx.g[tm] >= 2:
                    T.append(dict(yr=y, W=W, tm=tm, s_oe=oe, l_oe=oe3, s_n=pg, l_n=pg3, x_oe=nx.oe[tm] / nx.k[tm], x_n=nx.n[tm] / nx.g[tm]))
            a = s[s.w <= W].sort_values("w"); g = a.groupby("pid").agg(pos=("pos", "last"), tm=("team", "last"), lw=("w", "last"), g=("w", "size"), ppg=("pts", "mean"))
            l3 = a[a.w > W - 3].groupby("pid").pts.mean(); f = s[(s.w > W) & (s.w <= W + AHEAD)].groupby("pid").pts.mean()
            g = g[(g.g >= G) & (g.ppg >= PPG) & (g.lw >= W - 1)].join(l3.rename("l3")).join(f.rename("x"), how="inner").reset_index()
            g["yr"], g["W"] = y, W; M.append(g)
    return pd.DataFrame(T), pd.concat(M, ignore_index=True), page_lists(blocks)                         # the page's own five a list


T, M, L = rows_of("lab2", build, DRY or PLANT)
if DRY or PLANT:
    T[["x_oe", "x_n"]] = T.groupby(["yr", "W"])[["x_oe", "x_n"]].transform(lambda v: v.values[rng.permutation(len(v))])
    M["x"] = M.groupby(["yr", "W", "pos"]).x.transform(lambda v: v.values[rng.permutation(len(v))])
assert all(len(v[t]) == 5 for v in L.values() for t in LISTS), "a list isn't five long"
for t in LISTS:
    T[t] = [r.tm in L[f"{r.yr}|{r.W}"][t] for r in T.itertuples()]; M[t] = [r.tm in L[f"{r.yr}|{r.W}"][t] for r in M.itertuples()]
if PLANT:
    T.loc[T["Throwing more"], "x_oe"] += 2; M.loc[M["Throwing more"] & M.pos.isin(["QB", "WR", "TE"]), "x"] += 1
say("J100 part 2. Weekly Report team trends: the page's own five a list, the next three weeks.", stamp(), "| DRY" if DRY else "| PLANTED" if PLANT else "")
say(f"{len(T)} team-weeks, report weeks {min(WEEKS)}-{max(WEEKS)} of {T.yr.nunique()} seasons ({T.yr.min()}-{T.yr.max()}); {len(M)} player-weeks of {M.pid.nunique()} men at {PPG:.0f}+ PPR points a game. {K} looks, ranges {100 * (1 - A):.1f}%, whole seasons resampled.")
OK = lambda r: "PASSES" if r["lo"] > 0 and r["up"] >= .75 * r["n"] else "THE WRONG WAY" if r["hi"] < 0 else "not shown"
show = lambda r, d=2: f"{r['m']:+.{d}f} [{r['lo']:+.{d}f}, {r['hi']:+.{d}f}], {r['up']} of {r['n']} seasons"
# what his season average alone says about the next three weeks: a line fit on the other seasons
for k in ("oe", "n"):
    T["r_" + k] = 0.
    for y in SEASONS:
        tr, te = T[T.yr != y], T.yr == y; b = np.polyfit(tr["s_" + k], tr["x_" + k], 1); T.loc[te, "r_" + k] = T.loc[te, "x_" + k] - np.polyval(b, T.loc[te, "s_" + k])
say("\nA. DOES THE TEAM KEEP DOING IT? The next three weeks against what its season average alone says, in the list's direction (pass rate over expected in points; plays a game)")
for t, (k, sg, _) in LISTS.items():
    d = T[T[t]]; r = by_season(d.yr, sg * d["r_" + k], a=A); sw = (sg * (d["l_" + k] - d["s_" + k])).mean()
    say(f"  {t:14s} {len(d):4d} team-weeks, the swing shown {sw:+.1f}; carried on {show(r)} = {r['m'] / sw:.0%} of it  => {OK(r)}")
say("   Printed: every team, not only the listed. How much of a three-week swing is still there in the next three; which number is closer to what comes")
for k, n in (("oe", "pass rate over expected"), ("n", "plays a game")):
    b = np.polyfit(T["l_" + k] - T["s_" + k], T["r_" + k], 1)[0]; e = lambda c: ((T[c + k] - T["x_" + k]) ** 2).mean()
    say(f"   {n}: {b:.0%} of the swing; average squared miss, season so far {e('s_'):.1f}, last three weeks {e('l_'):.1f}")


def alike(t, pos, on=("ppg",)):
    """each listed man against up to NEAR men of his position, that week, on teams on neither list of the pair, nearest in points a game"""
    out = []
    for (y, W, p), g in M[M.pos.isin(pos)].groupby(["yr", "W", "pos"]):
        a, b = g[g[t]], g[~g[t] & ~g[PAIR[t]]]
        if not len(b):
            continue
        B, X = b[list(on)].values, b.x.values
        for r in a.itertuples():
            d = np.abs(B - np.array([getattr(r, c) for c in on])).max(1); i = np.argsort(d, kind="stable")[:NEAR]; i = i[d[i] <= CAL]
            if len(i) >= LEAST:
                out.append((y, p, r.x, X[i].mean(), r.ppg, B[i, 0].mean(), r.pid))
    return pd.DataFrame(out, columns=["yr", "pos", "x", "like", "ppg", "lppg", "pid"])


say(f"\nB. DO ITS PLAYERS SCORE MORE? Points a game over the next three weeks, against up to {NEAR} men of the same position, week and points a game so far (within {CAL})")
for t, (_, sg, pos) in LISTS.items():
    d = alike(t, pos); r = by_season(d.yr, sg * (d.x - d.like), a=A)
    say(f"  {t:14s} {'/'.join(pos):12s} {len(d):5d} player-weeks, {d.pid.nunique()} men: {d.x.mean():.2f} against {d.like.mean():.2f} (points so far {d.ppg.mean():.2f} and {d.lppg.mean():.2f}); in the list's direction {show(r)}  => {OK(r)}")
    say("       by position, no rule: " + ", ".join(f"{p} {sg * (q.x - q.like).mean():+.2f} ({len(q)})" for p, q in d.groupby("pos")))
    d = alike(t, pos, ("ppg", "l3")); say(f"       matched on his last three weeks' points too, no rule: {show(by_season(d.yr, sg * (d.x - d.like), a=.05))} (95%)")
d = alike("Running more", ["QB", "WR", "TE"]); say(f"  Printed: passers and catchers on 'Running more' teams, {len(d)} player-weeks: {show(by_season(d.yr, d.x - d.like, a=.05))} (95%)")
