"""J100 part 1: a man ruled out last week, on the Tuesday before the next game. What share of his full number does he score? PLAN.md.

python3 lab1.py --dry   what happened is dealt among the tagged men of the same season; --plant  a known share is put in; no flag: the run"""
import sys

import numpy as np
import pandas as pd

from common import FIX, POS, RAW, SEASONS, Log, by_season, ratio_by_season, schedule, snap_games, stamp, stats

DRY, PLANT = "--dry" in sys.argv, "--plant" in sys.argv
say = Log("lab1.txt", DRY or PLANT)
MIN_G, LAST, FLOOR, QBF, STAR, MIN_N = 3, 8, 3.0, 10.0, 10.0, 60     # QBF: a QB's floor (a starter: a healthy backup doesn't play either); games behind "his usual"; how many of his latest games it averages; points a game to count; a starter's number; fewest men for a group's line
PARTS = {"Knee": "knee", "Ankle": "ankle", "Hamstring": "hamstring", "Concussion": "concussion", "Head": "concussion", "Foot": "foot", "Shoulder": "shoulder", "right Shoulder": "shoulder", "left Shoulder": "shoulder",
         "Right Shoulder": "shoulder", "Groin": "groin", "Calf": "calf", "Back": "back", "Neck": "neck", "Hip": "hip", "Toe": "toe", "Ribs": "ribs", "Rib": "ribs", "Quadricep": "quad / thigh", "Thigh": "quad / thigh", "Illness": "illness"}


def build():
    S, rows, healthy, gameday = schedule(), [], [], []
    past = stats(2010)[["pid", "yr", "w", "pts", "team", "pos", "name"]]       # 2010 only feeds "his usual" in 2011's first weeks
    for y in SEASONS:
        cur = stats(y)[["pid", "yr", "w", "pts", "team", "pos", "name"]]
        hist = pd.concat([past, cur]).sort_values(["yr", "w"])
        H = {p: list(zip(d.yr, d.w, d.pts, d.team)) for p, d in hist.groupby("pid")}
        pos = dict(zip(hist.pid, hist.pos)); name = dict(zip(hist.pid, hist.name))
        on = {(int(w), p) for w, p in zip(cur.w, cur.pid)} | snap_games(y); pts = {(int(w), p): v for w, p, v in zip(cur.w, cur.pid, cur.pts)}
        inj = pd.read_csv(f"{RAW}/inj_{y}.csv", usecols=["game_type", "team", "week", "gsis_id", "report_status", "report_primary_injury"], low_memory=False)
        inj = inj[(inj.game_type == "REG") & inj.gsis_id.notna()]
        tag = {(int(r.week), r.gsis_id): (r.report_status if isinstance(r.report_status, str) else "", r.report_primary_injury if isinstance(r.report_primary_injury, str) else "", FIX.get(r.team, r.team)) for r in inj.itertuples()}
        res = set()
        if y >= 2016:                                                          # before 2016 the file's reserve status is the season's end, not the week's
            ro = pd.read_csv(f"{RAW}/ros_{y}.csv", usecols=["week", "gsis_id", "status"], low_memory=False)
            res = {(int(w), p) for w, p, s in zip(ro.week, ro.gsis_id, ro.status) if s in ("RES", "PUP", "NFI", "SUS", "RSN")}

        def usual(p, w):                                                       # his last 8 games before week w, this season and last
            g = [x for x in H.get(p, []) if (x[0], x[1]) < (y, w)][-LAST:]
            return (np.mean([x[2] for x in g]), g[-1]) if len(g) >= MIN_G else (None, None)
        for (w, p), (st, part, tm) in tag.items():
            if p not in pos or (y, tm) not in S:
                continue
            u, last = usual(p, w)
            if u is None or u < (QBF if pos[p] == 'QB' else FLOOR):
                continue
            if st:                                                             # game day: what a tag in the final report has meant for that very game
                gameday.append(dict(yr=y, w=w, pid=p, pos=pos[p], tag=st, usual=u, played=(w, p) in on, got=pts.get((w, p), 0.)))
            if st not in ("Out", "Doubtful") or (w, p) in on:                  # ruled out and didn't play
                continue
            nx = [g for g in S[(y, tm)] if g[0] > w]
            if not nx:
                continue
            w2 = nx[0][0]
            wks = [g[0] for g in S[(y, tm)] if g[0] <= w]
            miss = 0
            for k in reversed(wks):
                if (k, p) in on:
                    break
                miss += 1
            rows.append(dict(yr=y, w=w, w2=w2, pid=p, name=name[p], pos=pos[p], tag=st, part=PARTS.get(part, "other"), miss=miss, never=miss == len(wks), usual=u, bye=w2 - w > 1,
                             ir=(w2, p) in res if y >= 2016 else None, ir_known=(w, p) in res if y >= 2016 else None, played=(w2, p) in on, got=pts.get((w2, p), 0.)))
        # like men: played last week, not on last week's report with a game status; the same usual
        nt = {t: {g[0]: S[(y, t)][i + 1][0] for i, g in enumerate(S[(y, t)][:-1])} for (yy, t) in S if yy == y}
        for r in cur.itertuples():
            if (tag.get((r.w, r.pid)) or ("",))[0]:
                continue
            w2 = nt.get(r.team, {}).get(r.w)
            if w2 is None:
                continue
            u, _ = usual(r.pid, r.w + 1)
            if u is not None and u >= (QBF if r.pos == 'QB' else FLOOR):
                healthy.append(dict(yr=y, pid=r.pid, pos=r.pos, usual=u, played=(w2, r.pid) in on, got=pts.get((w2, r.pid), 0.)))
        past = cur
    return pd.DataFrame(rows), pd.DataFrame(healthy), pd.DataFrame(gameday)


R, C, G = build()
rng = np.random.default_rng(3)
if DRY:                                  # who played and what he scored (as a share of his usual), dealt among all tagged and untagged men of a season
    al = pd.concat([R[["yr", "played", "got", "usual"]], C[["yr", "played", "got", "usual"]]])
    al["r"] = al.got / al.usual
    for y in SEASONS:
        pool = al[al.yr == y]; m = (R.yr == y).values
        q = pool.iloc[rng.integers(0, len(pool), m.sum())]
        R.loc[m, "played"], R.loc[m, "got"] = q.played.values, q.r.values * R.usual.values[m]
if PLANT:                                # every tagged man plays 6 times in 10 at 90% of his usual: the lab must read about .54 / (what like men score)
    R["played"] = rng.random(len(R)) < .6; R["got"] = np.where(R.played, .9 * R.usual, 0.)
assert (R.w2 > R.w).all() and not R.duplicated(["yr", "w", "pid"]).any()
# the full number for a man who plays: what untagged men of his position and band of points score when they play, as a share of their usual
band = lambda u: pd.cut(u, [0, 6, 10, 15, 99], labels=False)
C["b"], R["b"] = band(C.usual), band(R.usual)
cp = C[C.played]
k = cp.groupby(["pos", "b"]).agg(g=("got", "sum"), u=("usual", "sum"), n=("got", "size")); k["k"] = k.g / k.u
R["full"] = R.usual * [k.k[(p, b)] for p, b in zip(R.pos, R.b)]
say("J100 part 1. A man listed Out or Doubtful for his team's last game who didn't play it: the next game.", stamp(), "| DRY" if DRY else "| PLANTED" if PLANT else "")
say(f"{len(R)} times, {R.pid.nunique()} men, {R.yr.nunique()} seasons ({R.yr.min()}-{R.yr.max()}); QB, RB, WR, TE at {FLOOR:.0f}+ PPR points a game (QB {QBF:.0f}+) over their last {LAST} games. Like men: {len(cp)} games of untagged men who played.")
say("Full number = his usual x what untagged men like him score when they play: " + ", ".join(f"{p} {b}: {v:.2f}" for (p, b), v in k.k.items()))
LOOKS, A = 2, .05 / 2
near = lambda r: "FULL" if r["lo"] > .75 else "HALF" if r["lo"] > .25 and r["hi"] < .75 else "ZERO" if r["hi"] < .25 else "between two rules"


def line(tag, d, a=A):
    r = ratio_by_season(d.yr, d.got, d.full, a=a)
    pl = d.played.mean(); w = d[d.played]
    say(f"  {tag:44s} {len(d):5d} times, played {pl:4.0%}, scored {r['m']:4.0%} of the full number [{r['lo']:.0%}, {r['hi']:.0%}]; when he played {w.got.sum() / max(w.full.sum(), 1e-9):4.0%}")
    return r


say(f"\nTHE TWO LOOKS (range {100 * (1 - A):.1f}%, whole seasons resampled)")
r1 = line("1. everybody", R); say("     nearest of 0 / half / full:", near(r1), "| seasons:", " ".join(f"{y % 100}:{v:.0%}" for y, v in r1["s"].items()))
late = R[(R.yr >= 2016) & (R.ir == False)]                                      # noqa: E712
r2 = line("2. not on a reserve list for the next game (2016+)", late); say("     nearest of 0 / half / full:", near(r2), "| seasons:", " ".join(f"{y % 100}:{v:.0%}" for y, v in r2["s"].items()))
say("\nAverage squared miss of each rule in points (0, half, full), and seasons where half is closer than full")
for t, d in (("everybody", R), ("not on a reserve list", late)):
    e = {n: (d.got - s * d.full) ** 2 for n, s in (("0", 0), ("half", .5), ("full", 1))}
    q = by_season(d.yr, e["full"] - e["half"], a=A)
    say(f"  {t:24s} " + "  ".join(f"{n} {v.mean():.1f}" for n, v in e.items()) + f" | full minus half {q['m']:+.1f} [{q['lo']:+.1f}, {q['hi']:+.1f}], half closer in {q['up']} of {q['n']}")
say("\nPrinted, no rule. By games missed in a row, up to the one he was just ruled out of")
for m in (1, 2, 3, 4):
    line(f"{m}{' or more' if m == 4 else ''}", R[(R.miss == m) if m < 4 else (R.miss >= 4)], .05)
say("By tag, by a bye in between, by position, by size of his number")
for t, d in (("Out", R[R.tag == "Out"]), ("Doubtful", R[R.tag == "Doubtful"]), ("a bye in between", R[R.bye]), ("no bye", R[~R.bye])) + tuple((p, R[R.pos == p]) for p in POS) + ((f"{STAR:.0f}+ points a game", R[R.usual >= STAR]), (f"under {STAR:.0f}", R[R.usual < STAR])):
    line(t, d, .05)
say(f"By body part ({MIN_N}+ times); then his first missed game only")
top = R.part.value_counts()
for q in top[top >= MIN_N].index:
    line(q, R[R.part == q], .05); f = R[(R.part == q) & (R.miss == 1)]
    if len(f) >= MIN_N:
        line(f"   {q}, first game missed", f, .05)
if DRY or PLANT:
    sys.exit()                               # the game-day table isn't shuffled: it stays shut in a trial (PLAN.md, "seen")
say(f"\nGame day: a tag in the final report, that very game ({len(G)} tags): how often he played, points as a share of his usual")
for t in ("Out", "Doubtful", "Questionable", "Probable"):
    d = G[G.tag == t]
    if len(d):
        r = ratio_by_season(d.yr, d.got, d.usual); say(f"  {t:14s}{len(d):6d} times, played {d.played.mean():4.0%}, {r['m']:4.0%} of his usual [{r['lo']:.0%}, {r['hi']:.0%}]")
