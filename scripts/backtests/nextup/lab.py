"""J104. Scout's "Next up" at quarterback, receiver and tight end: does the free man behind a starter who has just gone out score more than his usage says? PLAN.md has the rule, filed first. J80 (handcuffs/) asked it for running backs; its files are read and its fit and verdict used as they are.
  python lab.py REPO RAW DC --dry N     N trials with the points moved to another man of nearly the same usage in the same week; nothing real is printed
  python lab.py REPO RAW DC             the real run, once: out/lab.txt and out/lab.json; stops if they are there or if the plan or this file isn't committed
REPO: the site (data/stats). RAW: nflverse injuries_YYYY.csv, roster_weekly_YYYY.csv, games.csv. DC: nflverse depth charts, dc_YYYY.csv."""
import collections, importlib.util, json, os, subprocess, sys, time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); s_ = importlib.util.spec_from_file_location("j80", os.path.join(HERE, "..", "handcuffs", "lab.py")); H = importlib.util.module_from_spec(s_); s_.loader.exec_module(H)
FIRST, LAST, WEEKS, NEXT, team = H.FIRST, H.LAST, H.WEEKS, H.NEXT, H.team; POS = ("QB", "WR", "TE"); H.LOOKS = 3      # three looks share the 5%: 98.33% each, one-sided
FREE = dict(QB=30, WR=72, TE=24)      # a free agent is past this place by points to date: waiver_report's pool A, as in J80 (60 for backs)
REGULAR, FRESH = 60., 3      # N307: a regular plays 60% of the snaps over his last three games; he has just gone out if he played in one of his team's last three games (the page's own "hurt within the last 3 weeks")
USABLE = dict(QB=15., WR=10., TE=8.)      # N307: "a useful month", points a team game over the next four: printed, no rule
PLACE = dict(up="next on the chart, a regular ahead of him has just gone out", same="another free man on that team", calm="next on the chart, no regular out", rest="everybody else")
PLANT = (1., 2., 3.); out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def charts(dc, y, kick, pos):
    """{(team, week): [(level, id)]} for the chart in force that week, in order"""
    d = pd.read_csv(f"{dc}/dc_{y}.csv", dtype=str, usecols=lambda c: c in ("club_code", "week", "game_type", "depth_team", "position", "formation", "gsis_id", "dt", "team", "pos_abb", "pos_rank")); o = {}
    def order(g):
        q = {}
        for k, i in zip(g.k, g.gsis_id): q[i] = min(q.get(i, 99), int(k))
        return sorted(((k, i) for i, k in q.items()), key=lambda z: z[0])
    if "club_code" in d:
        d = d[(d.game_type == "REG") & (d.formation == "Offense") & (d.position == pos) & d.gsis_id.notna()]
        for (t, w), g in d.assign(k=pd.to_numeric(d.depth_team)).groupby(["club_code", "week"]): o[(team(t), int(w))] = order(g)
        return o
    d = d[(d.pos_abb == pos) & d.gsis_id.notna()]; d = d.assign(k=pd.to_numeric(d.pos_rank), t=d.team.map(team)); by = {t: g for t, g in d.groupby("t")}
    for (t, w), at in kick.items():
        if t in by:
            g = by[t]; days = g.dt[g.dt < at]
            if len(days): o[(t, w)] = order(g[g.dt == days.max()])
    return o


def place(L, out, snaps, regular, gone):
    """{id: his place} for one team's men at a position. L: the chart, [(level, id)]; out: who misses the next game; snaps: id -> share over his last three games; regular: the ids who are regulars; gone: the regulars who have just gone out
    Next up = the first man on the chart who can play and isn't a regular himself; men on one level go by their recent snaps (the page has Sleeper's own order there, which no file keeps)"""
    can = [i for _, i in sorted(L, key=lambda z: (z[0], -snaps.get(z[1], 0.))) if i not in out and i not in regular]; o = {}
    if can: o[can[0]] = "up" if gone else "calm"
    return o, "same" if gone else "rest"


def rows(repo, raw, dc):
    """every free quarterback, receiver and tight end of a season's Weeks 4 to 13: what the page knows that week, his place, and his points a team game over his team's next four"""
    sys.path.insert(0, os.path.join(repo, "scripts/report")); import build_report as br
    G = pd.read_csv(f"{raw}/games.csv", dtype=str); G = G[G.game_type == "REG"]; R = []
    for y in range(FIRST, LAST + 1):
        g = G[G.season == str(y)]; kick = {(team(t), int(w)): f"{d}T{int(h[:2]) + 4:02d}:{h[3:]}:00Z" for a in ("home_team", "away_team") for t, w, d, h in zip(g[a], g.week, g.gameday, g.gametime.fillna("13:00"))}; missing, _ = H.status(raw, y)
        d = json.load(open(f"{repo}/data/stats/{y}.json")); c = d["cols"]; last = int(d["weeks"]); tw = collections.defaultdict(set)
        for t, w in kick: tw[t].add(w)
        for pos in POS:
            C = charts(dc, y, kick, pos); P = {}
            for pid, p in d["players"].items():
                if p["pos"] != pos: continue
                q = []
                for a in p["rows"]:
                    r = dict(zip(c, a)); x = r["xfp"]
                    for k in c:
                        if k not in ("tm", "opp", "xfp") and r[k] is None: r[k] = 0
                    r["xfp"], r["fp"], r["tm"] = x, br.ppr(r), team(r["tm"])
                    if (r["snp"] or 0) > 0 or r["car"] + r["tgt"] + r["att"] > 0: q.append(r)
                if q: P[pid] = sorted(q, key=lambda r: r["w"])
            for W in WEEKS:
                if W + NEXT > last: continue
                past = {i: [r for r in q if r["w"] <= W] for i, q in P.items()}; past = {i: q for i, q in past.items() if q}; tm = {i: q[-1]["tm"] for i, q in past.items()}; sn = {i: float(np.mean([r["snpp"] for r in q[-3:]])) for i, q in past.items()}; nxt = {t: min((w for w in ws if w > W), default=None) for t, ws in tw.items()}; where = {}; other = {}
                for t in set(tm.values()):
                    if nxt.get(t) is None: continue
                    men = [i for i in past if tm[i] == t]; back = sorted(w for w in tw[t] if w <= W)[-FRESH:]; out = {i for i in set(men) | {i for _, i in C.get((t, nxt[t]), [])} if (i, nxt[t]) in missing}; reg = {i for i in men if sn[i] >= REGULAR}
                    where[t], other[t] = place(C.get((t, nxt[t]), []), out, sn, reg, {i for i in reg & out if past[i][-1]["w"] in back})
                rec = []
                for i, q in past.items():
                    t = tm[i]; xs = [r["xfp"] for r in q if r["xfp"] is not None]; games = sorted(w for w in tw[t] if W < w <= W + NEXT)
                    if not xs or not games or t not in where: continue
                    n = len(q); x = float(np.mean(xs)); xl = [r["xfp"] for r in q[-3:] if r["xfp"] is not None]
                    rec.append(dict(y=y, W=W, pos=pos, pid=i, tm=t, tot=sum(r["fp"] for r in q), disc=n / (n + 1), x=x, x3=float(np.mean(xl)) if xl else x, x1=q[-1]["xfp"] if q[-1]["xfp"] is not None else x, over=float(np.mean([r["fp"] for r in q])) - x, sn3=sn[i], sn1=q[-1]["snpp"], missed=sum(q[-1]["w"] < w <= W for w in tw[t]), out_=float((i, games[0]) in missing),
                        reg=sn[i] >= REGULAR, grp=where[t].get(i, other[t]), chart=bool(C.get((t, games[0]))), pts=sum(r["fp"] for r in P[i] if W < r["w"] <= W + NEXT) / len(games)))
                if not rec: continue
                f = pd.DataFrame(rec); f["rk"] = f.tot.rank(ascending=False, method="first"); R.append(f[f.rk > FREE[pos]])
    F = pd.concat(R, ignore_index=True); F["use"] = F.x * F.disc; return F


def judge(F):
    """a look a position: `up` over the free men of teams with no regular out, beyond what their usage said (J80's fit, on the other seasons and the looks' own rows)"""
    L, A = {}, []
    for pos in POS:
        a = F[(F.pos == pos) & (F.missed < 2) & (F.out_ == 0) & ~F.reg.astype(bool)].reset_index(drop=True); a["left"] = a.pts - H.expect(a, a.pts.values); S = sorted(F.y.unique()); by = lambda g: np.array([v.mean() if len(v) >= H.THIN else np.nan for v in (a[(a.y == s) & a.grp.isin(g)].left for s in S)]); L[pos] = H.verdict(by(("up",)) - by(("calm", "rest"))); L[pos]["calm"] = float(np.nanmean(by(("up",)) - by(("calm",)))); A.append(a)
    return L, pd.concat(A, ignore_index=True)


def report(F):
    L, act = judge(F); say(f"{len(act):,} player-weeks of {act.pid.nunique()} free men who aren't regulars themselves, Weeks {WEEKS[0]}-{WEEKS[-1]} of {FIRST}-{LAST}; PPR points a team game over his team's next {NEXT}, a missed game 0")
    for pos in POS:
        a = act[act.pos == pos]; say(f"\n{pos} (past the top {FREE[pos]} by points to date)")
        for g, nm in PLACE.items(): q = a[a.grp == g]; say(f"  {g:4} {nm}: {len(q)} player-weeks, {q.pid.nunique()} men; {q.pts.mean():.1f} points, usage said {(q.pts - q.left).mean():.1f} ({q.left.mean():+.1f}); {USABLE[pos]:.0f}+ {100 * (q.pts >= USABLE[pos]).mean():.0f}%")
        v = L[pos]; say(f"  the look: {v['mean']:+.2f} [{v['lo']:+.2f}, {v['hi']:+.2f}], {v['up']} of {v['n']} seasons  => {v['says']}; over the next man on calm teams alone {v['calm']:+.2f}")
        t = a[a.grp.isin(["up", "same"])]; t = t.assign(top=t.groupby(["y", "W", "tm"]).sn3.rank(ascending=False, method="first") == 1); two = t.groupby(["y", "W", "tm"]).filter(lambda q: (q.grp == "up").any() and len(q) > 1 and q.grp[q.top].iloc[0] != "up")
        if len(two): say(f"  printed, no rule: where the chart's next man isn't the free man with the most recent snaps ({two.groupby(['y', 'W', 'tm']).ngroups} team-weeks): the chart's {two.pts[two.grp == 'up'].mean():.1f}, the snaps' {two.pts[two.top].mean():.1f} points a game")
    X = judge(F[F.y < 2025])[0]; say("\nwithout 2025, whose chart is a day old at kickoff and the others' a game: " + ", ".join(f"{k} {v['mean']:+.2f}" for k, v in X.items())); return L


def deal(F, seed):
    """a trial: inside a week and position, among eight men next to each other in usage, everybody gets another man's points"""
    r = np.random.default_rng(10400 + seed); w = np.arange(len(F))
    for q in F.groupby(["pos", "y", "W"]).indices.values():
        q = q[np.argsort(-F.use.values[q], kind="stable")]; b = [q[i:i + 8] for i in range(0, len(q), 8)]
        if len(b) > 1 and len(b[-1]) < 3: b[-2:] = [np.concatenate(b[-2:])]
        for z in b: w[z] = np.roll(z, r.integers(1, max(2, len(z))))
    return w


def main():
    a = sys.argv[1:]; N = 0
    if "--dry" in a: i = a.index("--dry"); N = int(a[i + 1]); del a[i:i + 2]
    if len(a) != 3 or any(x.startswith("-") for x in a): sys.exit(__doc__)
    git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True).stdout.strip(); to = [os.path.join(HERE, "out", f"lab.{x}") for x in ("txt", "json")]
    if not N and (git("status", "--porcelain", "--", HERE, os.path.join(HERE, "..", "handcuffs")) or not os.path.exists(os.path.join(HERE, "PLAN.md")) or any(os.path.exists(p) for p in to)): sys.exit("commit the plan and the code first; the real run is made once")
    t0 = time.time(); F = rows(*a); say(f"stamp: nextup/lab.py, commit {git('log', '-1', '--format=%h at %cI')}; {f'POINTS MOVED, {N} trials' if N else 'real points'}; {F.y.nunique()} seasons")
    if N:
        A = judge(F.assign(pts=0.))[1]
        for pos in POS: q = A[A.pos == pos]; say(f"  {pos}: " + ", ".join(f"{g} {int((q.grp == g).sum())}" for g in PLACE) + "; up by season " + " ".join(str(int(((q.grp == "up") & (q.y == s)).sum())) for s in sorted(A.y.unique())) + f"; without a chart {int((~q.chart).sum())}")
        T = [F.assign(pts=F.pts.values[deal(F, s)]) for s in range(N)]; Q = [judge(G)[0] for G in T]
        for pos in POS: v = [q[pos]["mean"] for q in Q]; say(f"  {pos}: {np.mean(v):+.2f} on average ({min(v):+.2f} to {max(v):+.2f}); passes {sum(q[pos]['passes'] for q in Q)}, the wrong way {sum(q[pos]['says'] == 'THE WRONG WAY' for q in Q)} of {N}; {np.mean([q[pos]['n'] for q in Q]):.0f} seasons; half its range {np.mean([q[pos]['mean'] - q[pos]['lo'] for q in Q]):.2f}")
        for d in PLANT: P = [judge(G.assign(pts=G.pts + d * (G.grp == "up")))[0] for G in T]; say(f"  with a real +{d:g} points a game put in: " + ", ".join(f"{k} passes {sum(q[k]['passes'] for q in P)}" for k in POS) + f" of {N}")
        print(f"{time.time() - t0:.0f} seconds"); return
    L = report(F); os.makedirs(os.path.dirname(to[0]), exist_ok=True); open(to[0], "w").write("\n".join(out_) + "\n"); json.dump(L, open(to[1], "w"), indent=1); print(f"{time.time() - t0:.0f} seconds")


if __name__ == "__main__": main()
