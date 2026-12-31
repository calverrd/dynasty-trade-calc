"""J100 part 4: Scout's "Fills X need" (x1.25) and "Spot start". PLAN.md.

python3 lab4.py --build  runs the page's code on each season (scout_page.mjs), saves the rows; --dry [seed]  what happened next is dealt out inside each week and position; --plant  the same, then a noted man scores 3 more next week; no flag: the run"""
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

from common import FIX, HERE, RAW, SEASONS, TMP, Log, by_season, live, schedule, stamp, stats

DRY, PLANT, BUILD = "--dry" in sys.argv, "--plant" in sys.argv, "--build" in sys.argv
rng = np.random.default_rng(int(sys.argv[2]) if DRY and len(sys.argv) > 2 else 5)
F = f"{TMP}/lab4.pkl"
FREE = {"QB": 30, "RB": 60, "WR": 72, "TE": 24}; DEEP = {"QB": 53, "RB": 92, "WR": 118, "TE": 50}     # past these by points to date: waiver_report's free agents; the owner's deeper leagues
START = {"QB": 12, "RB": 24, "WR": 36, "TE": 12}  # a usable week: the Streamers' own mark (QB1, RB2, WR3, TE1)
SHOWN, CAL, NEAR, LEAST, STREAM = 20, 1.0, 5, 3, 33     # rows the page shows first; like men; the Streamers list's usable rate on record (2022-2025, %)
K = 4; A = .05 / K


def build():
    open(f"{TMP}/live_index.html", "w").write(live("index.html")); S, out = schedule(), []
    for y in SEASONS:
        r = subprocess.run(["node", f"{HERE}/scout_page.mjs", f"{TMP}/live_index.html", f"{HERE}/../../../data/stats", str(y), ",".join(map(str, range(4, 17)))], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
        j = json.loads(r.stdout); u = pd.DataFrame(j["rows"], columns=["W", "pid", "pos", "tm", "x3", "hasx", "missed", "x", "g"]); s = stats(y); u["tm"] = u.tm.replace(FIX)
        inj = pd.read_csv(f"{RAW}/inj_{y}.csv", usecols=["game_type", "week", "gsis_id", "report_status"], low_memory=False); out_ = {(int(w), p) for w, p, t, k in zip(inj.week, inj.gsis_id, inj.report_status, inj.game_type) if t in ("Out", "Doubtful") and k == "REG"}
        pts = {(a, b): c for a, b, c in zip(s.pid, s.w, s.pts)}; cut = {(p, w): q.pts.nlargest(START[p]).min() for (p, w), q in s.groupby(["pos", "w"])}
        for W, q in u.groupby("W"):
            tot = s[s.w <= W].groupby("pid").pts.agg(["sum", "mean"]); q = q.assign(tot=q.pid.map(tot["sum"]), ppg=q.pid.map(tot["mean"])).dropna(subset=["tot"]); q["rk"] = q.groupby("pos").tot.rank(ascending=False, method="first")
            nx = {t: [g[0] for g in S[(y, t)] if W < g[0] <= W + 4] for t in q.tm.unique()}
            q["on"] = [W + 1 in nx[t] for t in q.tm]; q["out"] = [(W + 1, p) in out_ for p in q.pid]
            q["y1"] = [pts.get((p, W + 1), 0.) for p in q.pid]; q["use"] = [float((p, W + 1) in pts and pts[(p, W + 1)] >= cut.get((o, W + 1), 1e9)) for p, o in zip(q.pid, q.pos)]
            q["y4"] = [sum(pts.get((p, w), 0.) for w in nx[t]) / len(nx[t]) if len(nx[t]) >= 3 and W <= 13 else np.nan for p, t in zip(q.pid, q.tm)]; q["yr"] = y; out.append(q)
    d = pd.concat(out, ignore_index=True); d.attrs = {}; pd.to_pickle((d, j["spot"], j["need"]), F); print(len(d), "rows", j["spot"], j["need"])


if BUILD:
    build(); sys.exit()
say = Log("lab4.txt", DRY or PLANT)
D, SPOT, NEED = pd.read_pickle(F); D = D[D.rk > D.pos.map(FREE)].reset_index(drop=True)
if DRY or PLANT:
    ix = D.groupby(["yr", "W", "pos"]).y1.transform(lambda v: pd.Series(rng.permutation(v.index.values), index=v.index)).values.astype(int); D[["y1", "use", "y4", "on", "out"]] = D.loc[ix, ["y1", "use", "y4", "on", "out"]].values
    D["on"], D["out"] = D.on.astype(bool), D.out.astype(bool); D[["y1", "use", "y4"]] = D[["y1", "use", "y4"]].astype(float)
D["note"] = (D.hasx == 1) & (D.missed == 0) & (D.x3 >= D.pos.map(SPOT))            # the page's rule, from its own numbers
if PLANT:
    D.loc[D.note, "y1"] += 3; D.loc[D.note, "use"] = np.maximum(D.use[D.note], rng.random(D.note.sum()) < .15)
OK = lambda r: "PASSES" if r["lo"] > 0 and r["up"] >= .75 * r["n"] else "THE WRONG WAY" if r["hi"] < 0 else "not shown"
show = lambda r, d=2: f"{r['m']:+.{d}f} [{r['lo']:+.{d}f}, {r['hi']:+.{d}f}], {r['up']} of {r['n']} seasons"
say("J100 part 4. Scout's waiver list: the need boost and the Spot start note.", stamp(), "| DRY" if DRY else "| PLANTED" if PLANT else "")
say(f"Free agents: past the top {FREE} by points to date, after Weeks 4-16 of 2011-2025 ({D.yr.nunique()} seasons, {D.pid.nunique()} men). {K} looks, ranges {100 * (1 - A):.2f}%, whole seasons resampled.")
say(f"\nA. 'FILLS X NEED' (x{NEED}). The list by the page's usage value (expected points a game x games / (games + 1)) for RB, WR and TE together, before and after one position is raised; the first {SHOWN} men. Points a team game over the next four weeks.")
L = D[D.pos.isin(["RB", "WR", "TE"]) & (D.missed < 2) & D.y4.notna()].copy(); L["v"] = L.x * L.g / (L.g + 1); rows = []
for (y, W), q in L.groupby(["yr", "W"]):
    base = q.nlargest(SHOWN, "v")
    for p in ("RB", "WR", "TE"):
        v = q.v * np.where(q.pos == p, NEED, 1.); top = q.loc[v.nlargest(SHOWN).index]; new, gone = top[~top.pid.isin(base.pid)], base[~base.pid.isin(top.pid)]; r0, r1 = q.v.rank(ascending=False), v.rank(ascending=False); up = (r0 - r1)[(q.pos == p) & (r1 <= SHOWN)]
        if len(new): rows.append((y, W, p, len(new), new.y4.mean(), gone.y4.mean(), up.mean(), (base.pos == p).sum(), (top.pos == p).sum(), new.v.mean(), gone.v.mean()))
N = pd.DataFrame(rows, columns="yr W pos n new gone up had has vn vg".split())
r = by_season(N.yr, N.new - N.gone, a=A); say(f"  the men let into the first {SHOWN}: {N.new.mean():.2f} points, the men they pushed out {N.gone.mean():.2f}: {show(r)}  => {OK(r)}")
say("  what it does: " + "; ".join(f"{p}s in the first {SHOWN} go from {q.had.mean():.1f} to {q.has.mean():.1f}, each up {q.up.mean():.1f} places; in {q.new.mean():.2f}, out {q.gone.mean():.2f}" for p, q in N.groupby("pos")) + f". {len(N)} lists")
say(f"\nB. 'SPOT START' (last three games' expected points a game at QB {SPOT['QB']}, RB {SPOT['RB']}, WR {SPOT['WR']}, TE {SPOT['TE']} or more, and he played in his team's newest game). Next week, men whose team plays and who aren't Out or Doubtful in the final report")
Q = D[D.on & ~D.out].copy(); U = Q[Q.note]; J = lambda q, a=.05: by_season(q.yr, 100 * q.use, a=a)
say(f"  {len(U)} notes, {U.groupby(['yr', 'W']).size().mean():.0f} a week, {U.pid.nunique()} men")
for p in FREE:
    q = U[U.pos == p]; o = Q[(Q.pos == p) & ~Q.note & (Q.missed == 0)]; r = J(q); d = q[q.rk > DEEP[p]]
    say(f"  {p}: noted {len(q)}, a usable week (top {START[p]}) {r['m']:.0f}% [{r['lo']:.0f}, {r['hi']:.0f}], {q.y1.mean():.1f} points; the rest of the free {p}s {100 * o.use.mean():.0f}%, {o.y1.mean():.1f} | past the top {DEEP[p]}: {100 * d.use.mean():.0f}% of {len(d)}")
    b = [SPOT[p] + k for k in (-4, -2, 0, 2, 4, 6)]; say("      by his number: " + ", ".join(f"{a}-{c}: {100 * z.use.mean():.0f}% ({len(z)})" for a, c in zip(b, b[1:]) for z in [Q[(Q.pos == p) & (Q.missed == 0) & (Q.x3 >= a) & (Q.x3 < c)]] if len(z) >= 60))
say(f"  all notes: usable {J(U)['m']:.0f}%; the Streamers list on record {STREAM}% (it goes by projected points, 2022-2025)")
E_ = Q[(Q.missed == 0) & (Q.hasx == 1)]
out = []
for (y, W, p), g in E_.groupby(["yr", "W", "pos"]):
    a, b = g[g.note], g[~g.note]
    if len(b):
        B = b.ppg.values
        for r in a.itertuples():
            d = np.abs(B - r.ppg); i = np.argsort(d, kind="stable")[:NEAR]; i = i[d[i] <= CAL]
            if len(i) >= LEAST: out.append((y, p, r.y1, b.y1.values[i].mean(), r.use, b.use.values[i].mean(), r.ppg, B[i].mean()))
Z = pd.DataFrame(out, columns="yr pos y1 l1 use luse ppg lppg".split()); r = by_season(Z.yr, Z.y1 - Z.l1, a=A)
say(f"\n  Look 2. Noted men against free men of the same position, week and points a game so far (within {CAL:.0f}): {len(Z)} matched, {Z.y1.mean():.2f} against {Z.l1.mean():.2f} next week ({Z.ppg.mean():.1f} and {Z.lppg.mean():.1f} so far): {show(r)}  => {OK(r)}; usable {100 * Z.use.mean():.0f}% against {100 * Z.luse.mean():.0f}%")
o3, o4 = [], []
for (y, W), g in E_.groupby(["yr", "W"]):
    n = int(g.note.sum())
    if n: o3.append((y, 100 * g[g.note].use.mean(), 100 * g.nlargest(n, "x3").use.mean(), g.nlargest(n, "x3").pos.eq("QB").mean()))
    for p, h in g.groupby("pos"):
        m = int(h.note.sum())
        if m: o4.append((y, m, 100 * h[h.note].use.mean(), 100 * h.nlargest(m, "ppg").use.mean(), p))
o3, o4 = pd.DataFrame(o3, columns=["yr", "a", "b", "qb"]), pd.DataFrame(o4, columns=["yr", "n", "a", "b", "pos"])
r = by_season(o3.yr, o3.a - o3.b, a=A); say(f"  Look 3. The note's four lines against expected points alone (as many men a week, the highest numbers whatever the position): usable {o3.a.mean():.1f}% against {o3.b.mean():.1f}%: {show(r, 1)}  => {OK(r)}; {o3.qb.mean():.0%} of the second list are quarterbacks")
w = o4.groupby("yr").apply(lambda q: np.average(q.a - q.b, weights=q.n)); r = by_season(w.index, w.values, a=A)
say(f"  Look 4. The note against points a game so far (as many men at each position each week): usable {np.average(o4.a, weights=o4.n):.1f}% against {np.average(o4.b, weights=o4.n):.1f}%: {show(r, 1)}  => {OK(r)}")
