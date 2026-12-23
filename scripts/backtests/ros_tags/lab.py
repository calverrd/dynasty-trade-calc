"""Injury tags in the rest-of-season model without the expert ranks. Plan and rules: PLAN.md, filed with this file before the first run.

Usage: python3 scripts/backtests/ros_tags/lab.py RAW_DIR OUT_DIR
  RAW_DIR: stats_<y>.csv and ep_<y>.csv 2015-2026, games.csv, inj_<y>.csv (nflverse injuries) and rost_<y>.csv (season, week, gsis_id, status) 2018-2026
Writes OUT_DIR/results.txt and scripts/proj/ros_coef.json.
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "proj"))
import ros_model as M  # noqa: E402

RAW, OUT = sys.argv[1:3]
TEST, GRADED = range(2018, 2026), range(2019, 2026)
POOL = {"QB": 30, "RB": 60, "WR": 72, "TE": 30}
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "results.txt"), "w")


def say(*a):
    t = " ".join(str(x) for x in a)
    print(t, flush=True)
    LOG.write(t + "\n")


# ---- predictions made with earlier seasons only
df, tg = M.load(RAW, range(2015, 2027))
frames = {(s, k): M.cutoff_frame(df, tg, s, k) for s in range(2016, 2026) for k in M.CUTOFFS}


def predict(S, cuts, last):
    train = pd.concat([frames[(s, k)] for s in range(2016, S) for k in M.CUTOFFS])
    models, out = M.fit_models(train), []
    for k in cuts:
        f = (frames[(S, k)] if last == M.LAST_WEEK and S < 2026 else M.cutoff_frame(df, tg, S, k, last)).copy()
        f = f[f.games >= 2]
        f["k0"] = k
        out.append(M.predict(models, f))
    b = pd.concat(out)
    # the season average, for scale: points a game pulled toward the position's by a number of games fit on the training seasons, x the average share of games played
    for pos in M.POS:
        tr, m = train[train.position == pos], (b.position == pos)
        av, mu, y = (tr.ros_games / tr.ros_team_games).mean(), tr.std_pts.mean(), tr.ros_pts / tr.ros_team_games
        g = min([0, 1, 2, 3, 4, 6, 8], key=lambda n: ((tr.games * tr.std_pts + n * mu) / (tr.games + n) * av - y).abs().mean())
        b.loc[m, "season_avg"] = (b.games[m] * b.std_pts[m] + g * mu) / (b.games[m] + g) * av
    return b


def tags(b):
    """Old and new tags on every row: the league's report for the cutoff week and the week after, IR from the roster."""
    out = []
    for S, x in b.groupby("season"):
        S, x = int(S), x.copy()
        inj = pd.read_csv(f"{RAW}/inj_{S}.csv", low_memory=False) if os.path.exists(f"{RAW}/inj_{S}.csv") else None
        rp = {} if inj is None else {(int(w), p): r for w, p, r in zip(inj.week, inj.gsis_id, inj.report_status) if isinstance(r, str) and isinstance(p, str)}
        ro = pd.read_csv(f"{RAW}/rost_{S}.csv")
        st = {(int(w), p) for w, p, s in zip(ro.week, ro.gsis_id, ro.status) if s == "RES"}
        played = tg[tg.season == S].groupby("team").week.apply(set).to_dict()
        lastgame = lambda t, k: max((w for w in played.get(t, ()) if w <= k), default=k)      # a team on its bye: the report for the game before it
        x["old"] = ["IR" if (int(k), p) in st else rp.get((lastgame(t, int(k)), p), "") for k, p, t in zip(x.k0, x.pid, x.team)]
        x["new"] = ["IR" if (int(k) + 1, p) in st else rp.get((int(k) + 1, p), "") for k, p in zip(x.k0, x.pid)]
        out.append(x)
    return pd.concat(out)


def step2(b, prior):
    """Chance of playing and points a game after step 2, its weights from earlier seasons' rows (none for 2018: step 1's own)."""
    b = b.copy()
    for pos in M.POS:
        m = (b.position == pos).values
        if prior is None:
            av, st = b.p_avail.values[m], {s: b[f"c_{s}"].values[m] for s in M.OUT_STATS}
        else:
            av, st = M.apply_stack(M.fit_stack(prior[prior.position == pos]), b[m])
        b.loc[m, "av"], b.loc[m, "ppg"] = av, M.score({s: st[s] for s in M.PPR})
    return b


def fit_tags(tr, col):
    return {p: M.lstsq(M.tag_X(t.av, t[col], t.ros_team_games), t.ros_games / t.ros_team_games).tolist() for p, t in tr.groupby("position")}


def fit_pg(tr):
    return {p: M.lstsq(t[["ppg"]].values, t.ros_pts / t.ros_games, t.ros_games).tolist() for p, t in tr[tr.ros_games > 0].groupby("position")}


def variants(b, late, early, pg):
    """Points a team game under each variant."""
    b = b.copy()
    blank = b.old.where(b.old.isin(["", "IR"]), "")
    for p in M.POS:
        m = (b.position == p).values
        t, pts = b[m], b.ppg.values[m] * M.pg_scale(pg[p], b.ppg.values[m])
        av = {"L0": t.av.values, "L1": M.tag_avail(late[p], t.av, t.new, t.ros_team_games), "A": M.tag_avail(late[p], t.av, t.old, t.ros_team_games),
              "B": M.tag_avail(late[p], t.av, blank[m], t.ros_team_games), "C": M.tag_avail(early[p], t.av, t.old, t.ros_team_games)}
        for v, a in av.items():
            b.loc[m, v] = pts * a
    return b


rows, seen = [], None
for S in TEST:
    b = step2(tags(predict(S, M.CUTOFFS, M.LAST_WEEK)), seen)
    rows.append(b)
    seen = pd.concat(rows)
    print(f"  {S}: {len(b)} rows", flush=True)
R = pd.concat(rows)
R["y"] = R.ros_pts / R.ros_team_games
top = lambda d: pd.concat([x.sort_values("std_pts", ascending=False).head(POOL[p]) for (s, k, p), x in d.groupby(["season", "k0", "position"])])
G = []
for S in GRADED:
    tr = R[R.season < S]
    G.append(top(variants(R[R.season == S], fit_tags(tr, "new"), fit_tags(tr, "old"), fit_pg(tr))))
G = pd.concat(G)
VS = ["season_avg", "L0", "L1", "A", "B", "C"]
oldtag, newtag = G.old.isin(["Out", "Doubtful", "Questionable"]), G.new.isin(["Out", "Doubtful", "Questionable", "IR"])
miss = lambda d, v: float((d[v] - d.y).abs().mean())
rank = lambda d, v: float(np.mean([spearmanr(q[v], q.y)[0] for _, q in d.groupby(["season", "k0", "position"]) if len(q) > 5]))

say("Rest-of-season model without expert ranks: injury tags. Built", pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M UTC"))
say(f"Graded: {len(G)} player-cutoffs (top 30 QB, 60 RB, 72 WR, 30 TE by PPR points a game, 2+ games; after Weeks 4-14), seasons {min(GRADED)}-{max(GRADED)} ({len(GRADED)}), each by weights fit on earlier ones.")
say("Miss = average absolute gap to actual PPR points per team game left through Week 17 (a missed game is 0).\n")
for a, b_ in (("L0", "L1"), ("L1", "A"), ("A", "B"), ("B", "C")):
    n = int(((G[a] - G[b_]).abs() > 1e-9).sum())
    say(f"rows where {b_} differs from {a}: {n}")
    assert n > 0, (a, b_)


def table(title, d, vs):
    say(f"\n{title}: {len(d)} rows")
    say("season " + "".join(f"{v:>12s}" for v in vs) + "        rows")
    for S, x in d.groupby("season"):
        say(f"{int(S)}   " + "".join(f"{miss(x, v):12.3f}" for v in vs) + f"{len(x):12d}" + ("   (under 30)" if len(x) < 30 else ""))
    say("all    " + "".join(f"{miss(d, v):12.3f}" for v in vs) + f"{len(d):12d}")


table("LATE, all graded players", G, ["season_avg", "L0", "L1"])
table("LATE, players with a new tag", G[newtag], ["season_avg", "L0", "L1"])
table("EARLY, players with an old Out, Doubtful or Questionable", G[oldtag], ["season_avg", "A", "B", "C"])
table("EARLY, players with an old Out or Doubtful", G[G.old.isin(["Out", "Doubtful"])], ["season_avg", "A", "B", "C"])
table("EARLY, all graded players", G, ["season_avg", "A", "B", "C"])


def wins(d, a, b_):
    return sum(miss(x, a) < miss(x, b_) for _, x in d.groupby("season"))


w1, w2 = wins(G, "L1", "L0"), wins(G[oldtag], "C", "B")
late_ok = w1 >= 5 and miss(G, "L1") < miss(G, "L0")
early_c = w2 >= 5 and miss(G[oldtag], "C") < miss(G[oldtag], "B") and miss(G, "C") <= miss(G, "B") + .005
say(f"\nRule 1, late: L1 better than L0 in {w1} of {len(GRADED)} seasons, {miss(G, 'L1'):.3f} against {miss(G, 'L0'):.3f} -> {'the tags ship' if late_ok else 'no tags'}")
say(f"Rule 2, early: on old-tag players C better than B in {w2} of {len(GRADED)} seasons, {miss(G[oldtag], 'C'):.3f} against {miss(G[oldtag], 'B'):.3f}; all players {miss(G, 'C'):.3f} against {miss(G, 'B'):.3f} -> {'C, its own weights' if early_c else 'B, old tags left out'}")
E_ = "C" if early_c else "B"
L_ = "L1" if late_ok else "L0"
say(f"\nWhat ships, by position (miss / rank correlation inside a season, cutoff and position):")
say("pos      season average     Thursday on        Tue-Wed")
for p in M.POS + ["All"]:
    d = G if p == "All" else G[G.position == p]
    say(f"{p:4s}" + "".join(f"{miss(d, v):11.2f} / {rank(d, v):.3f}" for v in ("season_avg", L_, E_)))

# ---- final weights: every out-of-sample row, 2018-2025
prod = {"what": "scripts/proj/ros_model.py steps 2 and 3. Written by scripts/backtests/ros_tags/lab.py; don't edit by hand.", "seasons": [min(TEST), max(TEST)], "rows": int(len(R)),
        "stack": {}, "tags": None, "old": "own weights" if early_c else "left out"}
r = lambda x: [round(float(v), 5) for v in x]
for p in M.POS:                                # step 3 below is fit on step 2 as each season saw it, not on these final weights
    c = M.fit_stack(R[R.position == p])
    prod["stack"][p] = {"avail": r(c["avail"]), "stats": {s: r(w) for s, w in c["stats"].items()}}
prod["pg"] = {p: r(w) for p, w in fit_pg(R).items()}
late = {p: r(w) for p, w in fit_tags(R, "new").items()} if late_ok else {p: [1, 0, 0, 0, 0, 0, 0] for p in M.POS}
early = {p: r(w) for p, w in fit_tags(R, "old").items()} if early_c else late
prod["tags"] = {"late": late, "early": early} if early_c else late     # rule 2 kept B: one set, and the page leaves old tags out (csAvail)
json.dump(prod, open(os.path.join(HERE, "..", "..", "proj", "ros_coef.json"), "w"), indent=1)
say(f"\nFinal weights: {len(R)} rows, {min(TEST)}-{max(TEST)}, in scripts/proj/ros_coef.json")
for s, w in (("late", late), ("early", early)):
    for p in M.POS:
        say(f"  {s:5s} {p}", w[p])

# ---- 2026, printed once after the rules: decides nothing
done = int(df[df.season == 2026].week.max())
cuts = [k for k in M.CUTOFFS if k < done]
b = predict(2026, cuts, done)
for p in M.POS:
    m = (b.position == p).values
    av, st = M.apply_stack(prod["stack"][p], b[m])
    b.loc[m, "av"], b.loc[m, "ppg"] = av, M.score({s: st[s] for s in M.PPR})
b = tags(b)
sched = tg[tg.season == 2026]
left = {(t, k): int(((sched.team == t) & (sched.week > k) & (sched.week <= M.LAST_WEEK)).sum()) for t in sched.team.unique() for k in cuts}
seen_games = b.ros_team_games.copy()
b["ros_team_games"] = [left[(t, int(k))] for t, k in zip(b.team, b.k0)]     # the tags know the real season's games left, not only the graded ones
b = variants(b, late, early, prod["pg"])
if not early_c:
    b["C"] = b["B"]
b["y"] = b.ros_pts / seen_games
b = top(b)
say(f"\n2026, once: after Weeks {cuts}, graded through Week {done} ({len(b)} rows)")
say("pos      season average     Thursday on        Tue-Wed")
for p in M.POS + ["All"]:
    d = b if p == "All" else b[b.position == p]
    say(f"{p:4s}" + "".join(f"{miss(d, v):11.2f} / {rank(d, v):.3f}" for v in ("season_avg", L_, E_)))
