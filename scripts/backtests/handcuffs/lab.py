"""J80. Scout's handcuff rule (NUMBERS N150, the x1.15 of N148) and the free back who has just become the starter. PLAN.md has the rules, filed first.
  python lab.py REPO RAW DC --dry N     N trials with the points dealt among backs of nearly the same usage in the same week; nothing real is printed
  python lab.py REPO RAW DC             the real run, once: out/lab.txt and out/lab.json; stops if they are there or if the plan or this file isn't committed
REPO: the site (data/stats). RAW: nflverse injuries_YYYY.csv, roster_weekly_YYYY.csv, players.csv. DC: nflverse depth charts, dc_YYYY.csv."""
import collections, json, os, subprocess, sys, time

import numpy as np
import pandas as pd
from scipy.stats import t as T_

HERE = os.path.dirname(os.path.abspath(__file__)); FIRST, LAST = 2013, 2025; WEEKS = range(4, 14); NEXT = 4
FREE, DEEP = 60, 92        # N279: a back is a free agent past the top 60 by points to date (waiver_report's pool A); 92 = the owner's deeper leagues (its deep pool), printed
OLD, YOU = 26.5, 1.15      # the page's own (N150, N148)
LOOKS, NEED = 4, 10        # N279: four looks share the 5% (98.75% each, one-sided); better in 10 of 13 seasons
START = 10.                # N279: "a starter's month" = 10+ PPR points a team game over the next four; printed, no rule
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "SL": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU"}
BAD, GONE = {"Out", "Doubtful"}, {"RES", "PUP", "SUS", "NWT", "EXE"}
team = lambda t: TEAM.get(t, t)
GROUPS = dict(lead="now first on the chart himself", hurt="next behind a starter who is out", old="next behind a healthy starter of 26.5 or more", young="next behind a healthy younger starter", rest="further down, or on no chart")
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
    """who is out for a week: ruled Out or Doubtful on the week's last report, or on a reserve list on the week's roster"""
    i = pd.read_csv(f"{raw}/injuries_{y}.csv", dtype=str); i = i[(i.game_type == "REG") & i.report_status.isin(BAD)]; r = pd.read_csv(f"{raw}/roster_weekly_{y}.csv", dtype=str); r = r[(r.game_type == "REG") & r.status.isin(GONE)]
    return set(zip(i.gsis_id, i.week.astype(int))) | set(zip(r.gsis_id, r.week.astype(int)))


def group(pid, L, out, age):
    """his place on one team's chart. L: the backs in order; out: those who are out this week; age: id -> age. `hurt` and `old` are the page's magnet; `lead` it has no word for"""
    ok = [p for p in L if p not in out]
    if pid not in ok: return "rest"
    if pid == L[0]: return "lead"
    if L[0] in out: return "hurt" if pid == ok[0] else "rest"
    return "rest" if pid != ok[1] else "old" if age.get(L[0], 0) >= OLD else "young"


def rows(repo, raw, dc):
    """every free back of a season's Weeks 4 to 13: what the page knows that week, his place on the chart for the next game, and his points a team game over the next four"""
    sys.path.insert(0, os.path.join(repo, "scripts/report")); import build_report as br
    born = {i: b for i, b in zip(*(lambda p: (p.gsis_id, p.birth_date))(pd.read_csv(f"{raw}/players.csv", dtype=str, usecols=["gsis_id", "birth_date"]))) if isinstance(b, str)}; G = pd.read_csv(f"{raw}/games.csv", dtype=str); G = G[G.game_type == "REG"]; R = []
    for y in range(FIRST, LAST + 1):
        g = G[G.season == str(y)]; kick = {(team(t), int(w)): f"{d}T{int(h[:2]) + 4:02d}:{h[3:]}:00Z" for a in ("home_team", "away_team") for t, w, d, h in zip(g[a], g.week, g.gameday, g.gametime.fillna("13:00"))}; C, gone = charts(dc, y, kick), status(raw, y)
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
                    sn1=past[-1]["snpp"], missed=sum(past[-1]["w"] < w <= W for w in tw[tm]), out_=float((pid, games[0]) in gone), grp=group(pid, L, o, ages), chart=len(L), pts=sum(r["fp"] for r in q if W < r["w"] <= W + NEXT) / len(games), ros=sum(r["fp"] for r in q if W < r["w"] <= 17) / max(1, len([w for w in tw[tm] if W < w <= 17]))))
            f = pd.DataFrame(rec); f["rk"] = f.tot.rank(ascending=False, method="first"); R.append(f[f.rk > FREE])
    F = pd.concat(R, ignore_index=True); F["use"] = F.x * F.disc; return F


INPUTS = ["x", "x3", "x1", "over", "sn3", "sn1", "disc"]
def expect(F, y):
    """what his usage says he'll score: a ridge fit on the other seasons, on the inputs of the January forecast (waiver_report W2) and whether he missed his team's last game or two"""
    X = np.column_stack([F[INPUTS].values, F.missed.values == 1, F.missed.values >= 2]).astype(float); e = np.full(len(F), np.nan)
    for s in np.unique(F.y): tr = F.y.values != s; m, sd = X[tr].mean(0), X[tr].std(0) + 1e-9; Z = (X - m) / sd; A = Z[tr]; b = np.linalg.solve(A.T @ A + 10 * np.eye(A.shape[1]), A.T @ (y[tr] - y[tr].mean())); e[~tr] = y[tr].mean() + Z[~tr] @ b
    return e


def verdict(v):
    v = np.asarray(v, float); v = v[~np.isnan(v)]; m, se = v.mean(), v.std(ddof=1) / np.sqrt(len(v)); lo = m - float(T_.ppf(1 - .05 / LOOKS, len(v) - 1)) * se; up = int((v > 0).sum()); return dict(mean=float(m), lo=float(lo), up=up, n=len(v), passes=bool(lo > 0 and up >= np.ceil(NEED / 13 * len(v))))


def rho(a, b): return float(pd.Series(a).corr(pd.Series(b), method="spearman"))
def judge(F, y):
    """the four looks on one set of points y (a row each)"""
    F = F.assign(y_=y); F["left"] = y - expect(F, y); act = F[(F.missed < 2) & (F.out_ == 0)]; S = sorted(F.y.unique()); by = lambda g, D=act: np.array([D[(D.y == s) & D.grp.isin(g)].left.mean() for s in S])
    base = by(("young", "rest")); L = dict(lead=verdict(by(("lead",)) - base), hurt=verdict(by(("hurt",)) - base), old=verdict(by(("old",)) - by(("young",))))
    g = []
    for (s, W), q in act.groupby(["y", "W"]):
        if len(q) >= 10: m = q.use * np.where(q.grp.isin(["hurt", "old"]), YOU, 1); g.append((s, rho(m, q.y_) - rho(q.use, q.y_), q.y_.values[np.argsort(-m.values, kind="stable")[:3]].mean() - q.y_.values[np.argsort(-q.use.values, kind="stable")[:3]].mean()))
    g = pd.DataFrame(g, columns=["y", "r", "t"]).groupby("y").mean(); L["times"] = verdict(g.r.values); L["times"]["top3"] = float(g.t.mean()); L["times"]["passes"] = L["times"]["passes"] and L["times"]["top3"] >= 0
    return L, act, by


NAME = dict(lead="1. A free back who is now first on the chart, over other free backs with his usage", hurt="2. Next behind a starter who is out (the magnet, first half), the same", old="3. Next behind a healthy starter of 26.5+ (the magnet, second half), over next behind a healthy younger one", times="4. The x1.15 for the magnet's backs: the order of the list (rank match)")
def report(F, y):
    L, act, by = judge(F, y); say(f"\n{len(act):,} player-weeks of {act.pid.nunique()} free backs (past the top {FREE} by points to date, played in one of his team's last two games, not out himself), Weeks {WEEKS[0]}-{WEEKS[-1]} of {FIRST}-{LAST}; points = PPR a team game over the next {NEXT}, a missed game 0")
    say("\nBy place on the chart: player-weeks, points a team game over the next four, what his usage said, a starter's month (10+), rest of the season")
    for g, nm in GROUPS.items(): q = act[act.grp == g]; say(f"  {g:5} {nm}: {len(q)} player-weeks, {q.pid.nunique()} backs; {q.y_.mean():.1f} points, usage said {(q.y_ - q.left).mean():.1f} ({q.left.mean():+.1f}); 10+ {100 * (q.y_ >= START).mean():.0f}%; rest of the season {q.ros.mean():.1f}")
    say("\nThe looks (points a team game; low end one-sided 98.75%, seasons)")
    for k, nm in NAME.items(): v = L[k]; f = (lambda x: f"{x:+.4f}") if k == "times" else (lambda x: f"{x:+.2f}"); say(f"  {nm}: {f(v['mean'])} [low end {f(v['lo'])}], {v['up']} of {v['n']} seasons" + (f", top three {v['top3']:+.2f} points" if k == "times" else "") + f"  => {'PASSES' if v['passes'] else 'fails'}")
    D = act[act.rk > DEEP]; d = {g: by((g,), D) for g in GROUPS}; b = by(("young", "rest"), D); say(f"\nDeeper leagues (past the top {DEEP}), printed: lead {np.nanmean(d['lead'] - b):+.2f}, hurt {np.nanmean(d['hurt'] - b):+.2f}, old over young {np.nanmean(d['old'] - d['young']):+.2f}; {len(D):,} player-weeks")
    r = {g: act[act.grp == g].y_.sum() / (act[act.grp == g].y_ - act[act.grp == g].left).sum() for g in GROUPS}; say("Points over what the usage said, as a multiplier: " + ", ".join(f"{g} x{v:.2f}" for g, v in r.items())); return L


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
    t0 = time.time(); F = rows(*a); y = F.pts.values; say(f"stamp: handcuffs/lab.py, commit {git('log', '-1', '--format=%h at %cI')}; {f'POINTS DEALT, {N} trials' if N else 'real points'}; {F.y.nunique()} seasons")
    if N:
        say("free backs by place: " + ", ".join(f"{g} {n}" for g, n in F[(F.missed < 2) & (F.out_ == 0)].grp.value_counts().items()) + f"; on a team with no chart {int((F.chart == 0).sum())} of {len(F)}"); Q = [judge(F, y[deal(F, s)])[0] for s in range(N)]
        for k, nm in NAME.items(): v = [q[k]["mean"] for q in Q]; say(f"  {nm}: {np.mean(v):+.3f} on average ({min(v):+.3f} to {max(v):+.3f}); passes {sum(q[k]['passes'] for q in Q)} of {N}")
        print(f"{time.time() - t0:.0f} seconds"); return
    L = report(F, y); os.makedirs(os.path.dirname(to[0]), exist_ok=True); open(to[0], "w").write("\n".join(out_) + "\n"); json.dump(L, open(to[1], "w"), indent=1); print(f"{time.time() - t0:.0f} seconds")


if __name__ == "__main__": main()
