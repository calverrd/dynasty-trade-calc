"""J80. Scout's handcuff rule (NUMBERS N150, the x1.15 of N148) and the free back who has just become the starter. PLAN.md has the rules, filed first.
  python lab.py REPO RAW DC --dry N     N trials with the points dealt among backs of nearly the same usage in the same week; nothing real is printed
  python lab.py REPO RAW DC             the real run, once: out/lab.txt and out/lab.json; stops if they are there or if the plan or this file isn't committed
REPO: the site (data/stats). RAW: nflverse injuries_YYYY.csv, roster_weekly_YYYY.csv, players.csv. DC: nflverse depth charts, dc_YYYY.csv."""
import collections, json, os, subprocess, sys, time

import numpy as np
import pandas as pd
from scipy.stats import t as T_

HERE = os.path.dirname(os.path.abspath(__file__)); FIRST, LAST = 2016, 2025; WEEKS = range(4, 14); NEXT = 4
FREE, DEEP = 60, 92        # N279: a back is a free agent past the top 60 by points to date (waiver_report's pool A); 92 = the owner's deeper leagues (its deep pool), printed
OLD, YOU = 26.5, 1.15      # the page's own (N150, N148)
LOOKS, NEED, THIN, LEAST = 4, .8, 5, 7        # N279: four looks share the 5% (98.75% each, one-sided); better in 8 of 10 seasons (the same share of fewer); a season with under 5 player-weeks of a place isn't one for it, and a look needs 7 seasons
PLANT = (.5, 1., 2.)       # points a game put into the trial's looks, to say what a real one would need; no rule
START = 10.                # N279: "a starter's month" = 10+ PPR points a team game over the next four; printed, no rule
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "SL": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU"}
BAD, ASK, GONE = {"Out", "Doubtful"}, {"Questionable"}, {"RES", "PUP", "SUS", "NWT", "EXE"}
team = lambda t: TEAM.get(t, t)
GROUPS = dict(lead="now first on the chart himself", hurt="next behind a starter who is out", old="next behind a healthy starter of 26.5 or more", young="next behind a healthy younger starter", quest="next behind a starter listed Questionable (the magnet, any age)", rest="further down, or on no chart")
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def charts(dc, y, kick):
    """{(team, week): his backs in order} for the chart in force that week: the league's weekly charts through 2024, from 2025 the last daily one before the team's kickoff"""
    d = pd.read_csv(f"{dc}/dc_{y}.csv", dtype=str, usecols=lambda c: c in ("club_code", "week", "game_type", "depth_team", "depth_position", "position", "formation", "gsis_id", "dt", "team", "pos_abb", "pos_rank")); o = {}
    if "club_code" in d:
        d = d[(d.game_type == "REG") & (d.formation == "Offense") & d.depth_position.isin(["RB", "HB", "TB"]) & (d.position != "FB") & d.gsis_id.notna()]
        for (t, w), g in d.assign(k=pd.to_numeric(d.depth_team)).groupby(["club_code", "week"]): o[(team(t), int(w))] = list(dict.fromkeys(g.sort_values("k", kind="stable").gsis_id))
        return o
    d = d[(d.pos_abb == "RB") & d.gsis_id.notna()]; d = d.assign(k=pd.to_numeric(d.pos_rank), t=d.team.map(team)); by = {t: g for t, g in d.groupby("t")}
    for (t, w), at in kick.items():
        if t not in by: continue
        g = by[t]; days = g.dt[g.dt < at]
        if len(days): g = g[g.dt == days.max()]; o[(t, w)] = list(dict.fromkeys(g.sort_values("k", kind="stable").gsis_id))
    return o


def status(raw, y):
    """who is out for a week: ruled Out or Doubtful on the week's last report, or on a reserve list on the week's roster (a weekly status from 2016 on; before that the file stamps where he ended the season on every week); and who is Questionable"""
    i = pd.read_csv(f"{raw}/injuries_{y}.csv", dtype=str); i = i[i.game_type == "REG"]; q = i[i.report_status.isin(ASK)]; i = i[i.report_status.isin(BAD)]; r = pd.read_csv(f"{raw}/roster_weekly_{y}.csv", dtype=str); r = r[(r.game_type == "REG") & r.status.isin(GONE)]
    return set(zip(i.gsis_id, i.week.astype(int))) | set(zip(r.gsis_id, r.week.astype(int))), set(zip(q.gsis_id, q.week.astype(int)))


def group(pid, L, out, age, ask=()):
    """his place on one team's chart. L: the backs in order; out: those who are out this week; age: id -> age; ask: those listed Questionable. `hurt`, `old` and `quest` are the page's magnet; `lead` it has no word for"""
    ok = [p for p in L if p not in out]
    if pid not in ok: return "rest"
    if pid == L[0]: return "lead"
    if L[0] in out: return "hurt" if pid == ok[0] else "rest"
    return "rest" if pid != ok[1] else "quest" if L[0] in ask else "old" if age.get(L[0], 0) >= OLD else "young"


def rows(repo, raw, dc):
    """every free back of a season's Weeks 4 to 13: what the page knows that week, his place on the chart for the next game, and his points a team game over the next four"""
    sys.path.insert(0, os.path.join(repo, "scripts/report")); import build_report as br
    born = {i: b for i, b in zip(*(lambda p: (p.gsis_id, p.birth_date))(pd.read_csv(f"{raw}/players.csv", dtype=str, usecols=["gsis_id", "birth_date"]))) if isinstance(b, str)}; G = pd.read_csv(f"{raw}/games.csv", dtype=str); G = G[G.game_type == "REG"]; R = []
    for y in range(FIRST, LAST + 1):
        g = G[G.season == str(y)]; kick = {(team(t), int(w)): f"{d}T{int(h[:2]) + 4:02d}:{h[3:]}:00Z" for a in ("home_team", "away_team") for t, w, d, h in zip(g[a], g.week, g.gameday, g.gametime.fillna("13:00"))}; C, (gone, ask) = charts(dc, y, kick), status(raw, y)
        d = json.load(open(f"{repo}/data/stats/{y}.json")); c = d["cols"]; last = int(d["weeks"]); P = {}
        for pid, p in d["players"].items():
            if p["pos"] != "RB": continue
            q = []
            for a in p["rows"]:
                r = dict(zip(c, a)); x = r["xfp"]
                for k in c:
                    if k not in ("tm", "opp", "xfp") and r[k] is None: r[k] = 0
                r["xfp"], r["fp"], r["tm"] = x, br.ppr(r), team(r["tm"])
                if (r["snp"] or 0) > 0 or r["car"] + r["tgt"] + r["att"] > 0: q.append(r)
            if q: P[pid] = sorted(q, key=lambda r: r["w"])
        tw = collections.defaultdict(set)
        for t, w in kick: tw[t].add(w)
        for W in WEEKS:
            if W + NEXT > last: continue
            age = lambda b: (pd.Timestamp(y, 9, 1) + pd.Timedelta(weeks=W) - pd.Timestamp(b)).days / 365.25; ages = {i: age(born[i]) for i in P if i in born}; rec = []
            for pid, q in P.items():
                past = [r for r in q if r["w"] <= W]
                if not past: continue
                xs = [r["xfp"] for r in past if r["xfp"] is not None]; tm = past[-1]["tm"]; games = sorted(w for w in tw[tm] if W < w <= W + NEXT)
                if not xs or not games: continue
                L, n = C.get((tm, games[0]), []), len(past); x = float(np.mean(xs)); xl = [r["xfp"] for r in past[-3:] if r["xfp"] is not None]; o = {i for i in L if (i, games[0]) in gone}
                rec.append(dict(y=y, W=W, pid=pid, tm=tm, tot=sum(r["fp"] for r in past), disc=n / (n + 1), x=x, x3=float(np.mean(xl)) if xl else x, x1=past[-1]["xfp"] if past[-1]["xfp"] is not None else x, over=float(np.mean([r["fp"] for r in past])) - x, sn3=float(np.mean([r["snpp"] for r in past[-3:]])),
                    sn1=past[-1]["snpp"], missed=sum(past[-1]["w"] < w <= W for w in tw[tm]), out_=float((pid, games[0]) in gone), grp=group(pid, L, o, ages, {i for i in L if (i, games[0]) in ask}), chart=len(L), pts=sum(r["fp"] for r in q if W < r["w"] <= W + NEXT) / len(games), ros=sum(r["fp"] for r in q if W < r["w"] <= 17) / max(1, len([w for w in tw[tm] if W < w <= 17]))))
            f = pd.DataFrame(rec); f["rk"] = f.tot.rank(ascending=False, method="first"); R.append(f[f.rk > FREE])
    F = pd.concat(R, ignore_index=True); F["use"] = F.x * F.disc; return F


INPUTS = ["x", "x3", "x1", "over", "sn3", "sn1", "disc"]
def expect(F, y):
    """what his usage says he'll score: a ridge fit on the other seasons, on the inputs of the January forecast (waiver_report W2) and whether he missed his team's last game or two"""
    X = np.column_stack([F[INPUTS].values, F.missed.values == 1, F.missed.values >= 2]).astype(float); e = np.full(len(F), np.nan)
    for s in np.unique(F.y): tr = F.y.values != s; m, sd = X[tr].mean(0), X[tr].std(0) + 1e-9; Z = (X - m) / sd; A = Z[tr]; b = np.linalg.solve(A.T @ A + 10 * np.eye(A.shape[1]), A.T @ (y[tr] - y[tr].mean())); e[~tr] = y[tr].mean() + Z[~tr] @ b
    return e


def verdict(v):
    v = np.asarray(v, float); v = v[~np.isnan(v)]; n = len(v)
    if n < LEAST: return dict(mean=float(v.mean()) if n else np.nan, lo=np.nan, hi=np.nan, up=int((v > 0).sum()), n=n, passes=False, says="TOO FEW SEASONS")
    m, h = v.mean(), float(T_.ppf(1 - .05 / LOOKS, n - 1)) * v.std(ddof=1) / np.sqrt(n); up = int((v > 0).sum()); ok = bool(m - h > 0 and up >= np.ceil(NEED * n - 1e-9)); return dict(mean=float(m), lo=float(m - h), hi=float(m + h), up=up, n=n, passes=ok, says="PASSES" if ok else "THE WRONG WAY" if m + h < 0 else "not shown")


def rho(a, b): return float(pd.Series(a).corr(pd.Series(b), method="spearman"))
MULT = ["hurt", "old", "young", "quest"]      # the page's x1.15: the next healthy man behind your own starter, whatever the starter's age or health
def judge(F):
    """the four looks on one set of points (pts: a team game over the next four; ros: over the rest of the season to Week 17). The usage fit learns from the looks' own rows, the other seasons'"""
    act = F[(F.missed < 2) & (F.out_ == 0)].reset_index(drop=True); act["left"] = act.pts - expect(act, act.pts.values); act["left_ros"] = act.ros - expect(act, act.ros.values); S = sorted(F.y.unique())
    def by(g, D=act, c="left"): x = [D[(D.y == s) & D.grp.isin(g)][c] for s in S]; return np.array([v.mean() if len(v) >= THIN else np.nan for v in x])
    base = by(("young", "rest")); L = dict(lead=verdict(by(("lead",)) - base), hurt=verdict(by(("hurt",)) - base), old=verdict(by(("old",), act, "left_ros") - by(("young",), act, "left_ros")))
    g = []
    for (s, W), q in act.groupby(["y", "W"]):
        if len(q) >= 10: m = q.use * np.where(q.grp.isin(MULT), YOU, 1); g.append((s, rho(m, q.pts) - rho(q.use, q.pts), q.pts.values[np.argsort(-m.values, kind="stable")[:3]].mean() - q.pts.values[np.argsort(-q.use.values, kind="stable")[:3]].mean()))
    g = pd.DataFrame(g, columns=["y", "r", "t"]).groupby("y").mean(); L["times"] = verdict(g.r.values); L["times"]["top3"] = float(g.t.mean())
    if L["times"]["passes"] and L["times"]["top3"] < 0: L["times"].update(passes=False, says="not shown (the top three lose)")
    return L, act, by


NAME = dict(lead="1. A free back who is now first on the chart, over other free backs with his usage", hurt="2. Next behind a starter who is out (the magnet, first half), the same", old="3. Next behind a healthy starter of 26.5+ (the magnet, second half), over next behind a healthy younger one, rest of the season", times="4. The x1.15 for the next man behind a starter: the order of the list (rank match)")
def report(F):
    L, act, by = judge(F); say(f"\n{len(act):,} player-weeks of {act.pid.nunique()} free backs (past the top {FREE} by points to date, played in one of his team's last two games, not out himself), Weeks {WEEKS[0]}-{WEEKS[-1]} of {FIRST}-{LAST}; points = PPR a team game over the next {NEXT}, a missed game 0")
    say("\nBy place on the chart: player-weeks, points a team game over the next four, what his usage said, a starter's month (10+), rest of the season")
    for g, nm in GROUPS.items(): q = act[act.grp == g]; say(f"  {g:5} {nm}: {len(q)} player-weeks, {q.pid.nunique()} backs; {q.pts.mean():.1f} points, usage said {(q.pts - q.left).mean():.1f} ({q.left.mean():+.1f}); 10+ {100 * (q.pts >= START).mean():.0f}%; rest of the season {q.ros.mean():.1f} ({q.left_ros.mean():+.1f})")
    say(f"\nThe looks (points a team game; low end one-sided 98.75%, seasons with {THIN} or more player-weeks)")
    for k, nm in NAME.items(): v = L[k]; f = (lambda x: f"{x:+.4f}") if k == "times" else (lambda x: f"{x:+.2f}"); say(f"  {nm}: {f(v['mean'])} [{f(v['lo'])}, {f(v['hi'])}], {v['up']} of {v['n']} seasons" + (f", top three {v['top3']:+.2f} points" if k == "times" else "") + f"  => {v['says']}")
    D = act[act.rk > DEEP]; d = {g: by((g,), D) for g in GROUPS}; b = by(("young", "rest"), D); say(f"\nPrinted, no rule. Deeper leagues (past the top {DEEP}): lead {np.nanmean(d['lead'] - b):+.2f}, hurt {np.nanmean(d['hurt'] - b):+.2f}; {len(D):,} player-weeks")
    X = judge(F[F.y < 2025])[0]; say("Without 2025, whose chart is a day old at kickoff and the others' a game: " + ", ".join(f"{k} {v['mean']:+.4f}" if k == "times" else f"{k} {v['mean']:+.2f}" for k, v in X.items()))
    r = {g: act[act.grp == g].pts.sum() / (act[act.grp == g].pts - act[act.grp == g].left).sum() for g in GROUPS}; say("Points over what the usage said, as a multiplier: " + ", ".join(f"{g} x{v:.2f}" for g, v in r.items())); return L


def deal(F, seed):
    """a trial: the points dealt inside a week among eight backs next to each other in usage"""
    r = np.random.default_rng(8000 + seed); w = np.arange(len(F))
    for _, q in F.groupby(["y", "W"]).indices.items(): q = q[np.argsort(-F.use.values[q], kind="stable")]; w[q] = np.concatenate([r.permutation(q[i:i + 8]) for i in range(0, len(q), 8)])
    return w


def main():
    a = sys.argv[1:]; N = 0
    if "--dry" in a: i = a.index("--dry"); N = int(a[i + 1]); del a[i:i + 2]
    if len(a) != 3 or any(x.startswith("-") for x in a): sys.exit(__doc__)
    git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True).stdout.strip(); to = [os.path.join(HERE, "out", f"lab.{x}") for x in ("txt", "json")]
    if not N and (git("status", "--porcelain", "--", HERE) or any(os.path.exists(p) for p in to)): sys.exit("commit the plan and the code first; the real run is made once")
    t0 = time.time(); F = rows(*a); say(f"stamp: handcuffs/lab.py, commit {git('log', '-1', '--format=%h at %cI')}; {f'POINTS DEALT, {N} trials' if N else 'real points'}; {F.y.nunique()} seasons")
    if N:
        A = F[(F.missed < 2) & (F.out_ == 0)]; say("free backs by place: " + ", ".join(f"{g} {n}" for g, n in A.grp.value_counts().items()) + f"; on a team with no chart {int((F.chart == 0).sum())} of {len(F)}"); say("by season: " + "; ".join(f"{g} " + " ".join(str(int(((A.grp == g) & (A.y == s)).sum())) for s in sorted(A.y.unique())) for g in ("lead", "hurt", "quest")))
        T = [(lambda w: F.assign(pts=F.pts.values[w], ros=F.ros.values[w]))(deal(F, s)) for s in range(N)]; put = lambda G, d: G.assign(pts=G.pts + d * G.grp.isin(["lead", "hurt"]), ros=G.ros + d * (G.grp == "old")); Q = [judge(G)[0] for G in T]
        for k, nm in NAME.items(): v = [q[k]["mean"] for q in Q]; say(f"  {nm}: {np.mean(v):+.3f} on average ({min(v):+.3f} to {max(v):+.3f}); passes {sum(q[k]['passes'] for q in Q)}, the wrong way {sum(q[k]['says'] == 'THE WRONG WAY' for q in Q)} of {N}; {np.mean([q[k]['n'] for q in Q]):.0f} seasons; half its range {np.mean([q[k]['mean'] - q[k]['lo'] for q in Q]):.4f}")
        for d in PLANT: P = [judge(put(G, d))[0] for G in T]; say(f"  with a real +{d:g} points a game put into looks 1 to 3: " + ", ".join(f"{k} passes {sum(q[k]['passes'] for q in P)} of {N}" for k in ("lead", "hurt", "old")))
        print(f"{time.time() - t0:.0f} seconds"); return
    L = report(F); os.makedirs(os.path.dirname(to[0]), exist_ok=True); open(to[0], "w").write("\n".join(out_) + "\n"); json.dump(L, open(to[1], "w"), indent=1); print(f"{time.time() - t0:.0f} seconds")


if __name__ == "__main__": main()
