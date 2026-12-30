"""J82, step 2: how should My Players rank the teams of a league for the rest of the season and for dynasty? PLAN.md has the rules, filed first.
  python rank.py TRADE_LAB RAW PRED --shuffle N    the trial: each league's real results dealt among its teams, N times; nothing real is printed
  python rank.py TRADE_LAB RAW PRED --real         the real run, once: out/rank.txt and out/rank.json; stops if they are there or if the plan and the code aren't committed. Nothing else is taken for it
TRADE_LAB: J74's made-up leagues (leagues/, and finds/, what the page itself made of each man's value). RAW: nflverse stats_<y>.csv, games.csv. PRED: ros.pkl from pred.py."""
import hashlib, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import rankdata, t as T_

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "trade_outlook"))
import team as G  # noqa: E402  J74's lineups; G.J is J73's lab
import leagues as K74  # noqa: E402  J74's draft: its noise, tastes and caps
from pred import FIX  # noqa: E402  the names of the teams that moved

J, C = G.J, G.C; KINDS, RULE, SEEDS, CUTS = "ABCD", "ACD", 30, (4, 6, 8, 10, 12, 14); YEARS = ROS = tuple(range(2015, 2024)); APART = (2015, 2018, 2021); END = 17; LONG = 3      # LONG: dynasty is that season and the next two
BENCH = dict(ros=.25, dyn=.5)                                             # N281: what a man on the bench counts for in the forms that count him
WORLDS = dict(uneven=.35, level=0., mild=.2, wide=.5)                      # N281: how unequal the teams are (sd of a team's head start, see uneven). `uneven` decides: the roster totals spread by 13% (sd over mean), a strong team near 1.2 times the middle one. In `level` leagues a form that passes may not be worse; the other two are printed
WIDER = dict(dyn=2., ros=1.)                                              # N281: dynasty's range is made twice as wide: neighbouring summers share two of their three seasons, so nine summers say less than nine (check.py deals such summers)
DYN = dict(total="every player's value added up (League's Value rank, players only)", start="the best lineup at dynasty value", half="the best lineup and half the bench", years="the best lineup this season, next and the one after (League's Team timeline), averaged", mix="the best lineup at dynasty value and the timeline, half each")
ROSN = dict(sofar="the best lineup by points a game so far", model="the best lineup each week by the rest-of-season model", bench="the same and a quarter of the bench")
LOOKS = dict(dyn=[("start", "total"), ("half", "total"), ("years", "total"), ("mix", "total")], ros=[("model", "sofar"), ("bench", "model")])      # (new, against)
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def lineup(pos, e, sl, d=0.):
    """the best lineup's sum by e, plus d of the bench: the page's own filling, dearest first into his own spot, then flex, then superflex"""
    e = np.asarray(e, float); o = np.argsort(-e, kind="stable"); return C.expected(len(o), np.asarray(pos, np.int32)[o], e[o], sl, d)


def scored(pos, rate, pts, played, sl, rep):
    """real points over some weeks: each week the best man by `rate` among those who played, an empty spot at replacement level. pts, played: men x weeks"""
    o = np.argsort(-rate, kind="stable"); return C.season(len(o), np.asarray(pos, np.int32)[o], np.asarray(rate, float)[o], np.ascontiguousarray(pts[o]).ravel().astype(float), np.ascontiguousarray(played[o]).ravel().astype(np.uint8), pts.shape[1], sl, rep)


def one_scale(a, b):
    """two ratings as one, neither favoured: men in the order of their two places averaged, given the figures the two ratings have on average (so a replacement's points still mean something). The plain average would lean to the one that spreads more"""
    q = rankdata(-np.asarray(a, float)) + rankdata(-np.asarray(b, float)); r = np.empty(len(q)); r[np.argsort(q, kind="stable")] = np.sort((np.asarray(a, float) + b) / 2)[::-1]; return r


def rest(pos, t, by, pts, pl, c, sl, rep):
    """what men t scored from the week after cutoff c through END: the lineup set by `by`, and the best one in hindsight"""
    t = np.asarray(t); a, b = pts[t][:, c:END], pl[t][:, c:END]; return scored(pos[t], by[t], a, b, sl, rep), hindsight(pos[t], a, b, sl, rep)
def three(W, ids, pos, t, y): return [W.points([(ids[i], pos[i]) for i in t], q) for q in range(y, y + LONG)]      # a team's real points, that season and each of the next two


def hindsight(pos, pts, played, sl, rep): return sum(scored(pos, pts[:, w], pts[:, w:w + 1], played[:, w:w + 1], sl, rep) for w in range(pts.shape[1]))


_A = json.load(open(os.path.join(HERE, "..", "..", "..", "data", "age-curves.json")))["ageCurves"]["table"]
def curve(pos, age): return np.array([1. if a != a else _A[J.POS[p]][int(min(max(np.floor(a) - _A["start"], 0), len(_A[J.POS[p]]) - 1))] for p, a in zip(pos, age)])
def keep(pos, age, v):
    """the page's own aging (projWinNow, data/age-curves.json): what is left of a value this season, next and the one after"""
    a = np.asarray(v, float); b = a * curve(pos, age); return [a, b, b * curve(pos, np.asarray(age) + 1)]


z = lambda v: (np.asarray(v, float) - np.mean(v)) / (np.std(v) or 1)
def rho(a, b): a, b = rankdata(a), rankdata(b); return float(np.corrcoef(a, b)[0, 1]) if a.std() and b.std() else 0.


def dynasty(L, val):
    """how each form scores a league's teams, from what the page knows that summer. L: teams (lists of men), pos, age, sl; val: men x (dynasty value, this season's)"""
    r = {k: [] for k in DYN}
    for t in L["teams"]:
        t = np.asarray(t); p, V, N = L["pos"][t], val[t, 0], keep(L["pos"][t], L["age"][t], val[t, 1]); r["total"].append(V.sum()); r["start"].append(lineup(p, V, L["sl"])); r["half"].append(lineup(p, V, L["sl"], BENCH["dyn"])); r["years"].append(np.mean([lineup(p, v, L["sl"]) for v in N]))
    r["mix"] = z(r["start"]) + z(r["years"]); return r


def ros(L, F, plays, k):
    """the same after Week k. F: per man (rate in the league's scoring, chance to play, points a game so far; zeros if he has no row); plays[w]: men whose team has a game"""
    r = {a: [] for a in ROSN}
    for t in L["teams"]:
        t = np.asarray(t); p = L["pos"][t]; e = F[t, 0] * F[t, 1]; w = [np.where(plays[t, x - 1], e, 0) for x in range(k + 1, END + 1)]; r["sofar"].append(lineup(p, F[t, 2], L["sl"])); r["model"].append(sum(lineup(p, q, L["sl"]) for q in w)); r["bench"].append(sum(lineup(p, q, L["sl"], BENCH["ros"]) for q in w))
    return r


def uneven(m, l, p, seed, gap):
    """a league with strong and weak teams, as real ones are after a few years. J74's snake draft gives everyone the same picks; here a team with a head start of s makes its picks exp(s) times as fast, so it has had three when a middle
    team has had two. Prices, tastes, noise and caps are J74's own. m: the summer's men, p: which price list"""
    T, n = l["teams"], K74.size(l, len(m)); g = np.random.default_rng(seed); fast = np.exp(g.normal(0, gap, T)); when = (np.arange(n)[None] + g.uniform(0, 1, (T, n))) / fast[:, None]; order = np.argsort(when.ravel(), kind="stable") // n
    cap = {q: v[l["sf"]] for q, v in (K74.CAP if T < 20 else K74.CAP24).items()}; pos, lp, a = m.pos.values, np.log(m[p].values), np.clip((m.age.values - 26) / 4, -1.5, 2.5); see = lp[None] + g.normal(0, K74.NOISE, (T, len(m))) + g.normal(0, K74.TASTE, T)[:, None] * a[None]; free, team, have = np.ones(len(m), bool), [[] for _ in range(T)], [dict.fromkeys(J.POS, 0) for _ in range(T)]
    for t in order:
        short = [q for q in J.POS if have[t][q] < l[q]]; must = short if sum(l[q] - have[t][q] for q in short) >= n - len(team[t]) else J.POS; ok = free & np.isin(pos, [q for q in must if have[t][q] < cap[q]]); ok = ok if ok.any() else free; i = int(np.argmin(np.where(ok, see[t], 99))); team[t].append(i); free[i] = False; have[t][pos[i]] += 1
    return team


def pay(l, q, c):
    """a stat line's points in league l. c: which line, g (the model's a game) or std (his own a game so far)"""
    return q[f"{c}_rec"] * (l["rec"] + l["tep"] * (q.position == "TE")) + l["py"] * q[f"{c}_pass_yd"] + l["ptd"] * q[f"{c}_pass_td"] + l["pint"] * q[f"{c}_pass_int"] + .1 * (q[f"{c}_rush_yd"] + q[f"{c}_rec_yd"]) + 6 * (q[f"{c}_rush_td"] + q[f"{c}_rec_td"]) - 2 * q[f"{c}_fum_lost"] + 2 * q[f"{c}_two_pt"]


def games(raw):
    g = pd.read_csv(f"{raw}/games.csv", usecols=["season", "game_type", "week", "home_team", "away_team"]); g = g[(g.game_type == "REG") & g.season.isin(ROS)]; return {(y, FIX.get(t, t), w) for a in ("home_team", "away_team") for y, t, w in zip(g.season, g[a], g.week)}


def rates(P, l):
    """{(season, cutoff): per man, points a game by the model (on its points line) and so far, his chance to play, his team}"""
    assert P.season.max() <= 2023, "nobody drafted in 2024 or later is read"; P = P.assign(rate=pay(l, P, "g") * P.k_, sofar=pay(l, P, "std")); return {(y, c): q.drop_duplicates("pid").set_index("pid")[["rate", "av", "sofar", "team"]] for (y, c), q in P.groupby(["season", "k0"])}


def summer(lab, D, k, y):
    """the men of a summer's league and what the page made of each: (dynasty value, this season's)"""
    f = f"{k}_{y}_0.json"; row = json.load(open(f"{lab}/leagues/{f}")); assert row["yr"] == y; row = row["row"]; V = json.load(open(f"{lab}/finds/{f}"))["val"]; at = {x: i for i, x in enumerate(row)}; m = D.loc[list(row.values())]; assert (m.yr == y).all(); val = np.zeros((len(m), 2))
    for i, v in V.items(): val[at[str(9000000 + int(i))]] = [x or 0 for x in v]
    return m, val


def known(q, ids, on, y):
    """what is known of each man after the cutoff: F (rate, chance to play, points so far), the weeks his team plays, and the rating the real lineups go by"""
    q = q.reindex(ids); F = np.nan_to_num(q[["rate", "av", "sofar"]].values.astype(float)); return F, np.array([[(y, t, w) in on for w in range(1, END + 1)] for t in q.team]), one_scale(F[:, 0], F[:, 2])


def one(a):
    """every league of one type: the forms' scores and what each team then did"""
    lab, raw, pred, k = a; l = J.LG[k]; W = G.Weekly(J.Seasons(raw), l); D = pd.read_csv(f"{lab}/prices.csv"); X = rates(pd.read_pickle(f"{pred}/ros.pkl"), l); on = games(raw); R = []
    for y in YEARS:
        m, val = summer(lab, D, k, y); ids = m.id.values; pos = np.array([J.POS.index(p) for p in m.pos], np.int32); pts, pl = (np.stack([(W.m[(i, y)][q] if (i, y) in W.m else np.zeros(G.WEEKS)) for i in ids]) for q in (0, 1)); cuts = [(c, *known(X[(y, c)], ids, on, y)) for c in CUTS] if y in ROS else []
        for world, s in [(w, s) for w in WORLDS for s in range(SEEDS)]:
            teams = uneven(m, l, f"p{J.FMT[k].replace('x', '')}", 8300 + 1000 * y + 100 * KINDS.index(k) + s, WORLDS[world])
            L = dict(teams=teams, pos=pos, age=np.round(m.age.values.astype(float), 1), sl=W.sl); real = np.array([three(W, ids, pos, t, y) for t in teams]); R.append(dict(world=world, k=k, y=y, s=s, part="dyn", c=0, f=dynasty(L, val), real=real.sum(1), other=real[:, 1:].sum(1)))
            for c, F, plays, by in cuts:
                A = [rest(pos, t, by, pts, pl, c, W.sl, W.rep[y]) for t in teams]; R.append(dict(world=world, k=k, y=y, s=s, part="ros", c=c, f=ros(L, F, plays, c), real=np.array([a for a, _ in A]), other=np.array([b for _, b in A])))
    return R


def table(R, part, real="real", world="uneven"):
    """{form: {type: a rank match a summer}}, the leagues (and cutoffs) of a summer averaged"""
    R = [r for r in R if r["world"] == world]; yrs = YEARS if part == "dyn" else ROS; return {n: {k: np.array([np.mean([rho(r["f"][n], r[real]) for r in R if r["part"] == part and r["k"] == k and r["y"] == y]) for y in yrs]) for k in KINDS} for n in (DYN if part == "dyn" else ROSN)}


def verdict(x, kinds, k, wider=1., level=0.):
    """a form over the one it has to beat: x a summer, kinds a type. k: how many looks share the 5%; wider: how much wider the range is made; level: its lead where the teams are even"""
    x = np.asarray(x, float); n = len(x); m = x.mean(); bar = wider * float(T_.ppf(1 - .05 / k, n - 1)) * x.std(ddof=1) / n ** .5; up = int((x > 0).sum()); need = int(np.ceil(.75 * n)); why = [w for w, ok in (("low end above 0", m > bar), (f"better in {need} of {n}", up >= need), ("every 12-team type", all(kinds[q] > 0 for q in RULE)), ("not worse where teams are even", level >= 0)) if not ok]; return dict(mean=float(m), lo=float(m - bar), bar=float(bar), up=up, n=n, level=float(level), fails=why, passes=not why)


def judge(R):
    o = {}
    for part, L in LOOKS.items():
        T, E = table(R, part), table(R, part, world="level"); A, B = ({n: np.mean([q[n][k] for k in RULE], 0) for n in q} for q in (T, E))
        for a, b in L: o[(part, a)] = dict(verdict(A[a] - A[b], {k: float((T[a][k] - T[b][k]).mean()) for k in KINDS}, len(L), WIDER[part], float((B[a] - B[b]).mean())), apart=float(np.mean([v for y, v in zip(YEARS, A[a] - A[b]) if y in APART])) if part == "dyn" else None)
    return o


def shown(o):
    """what the page will rank by. Dynasty: of the forms that beat the total, the one with the most; none: the total. Rest of the season: the model if it beats points so far, with the bench if that beats it; else points so far"""
    d = [a for a, _ in LOOKS["dyn"] if o[("dyn", a)]["passes"]]; return dict(dyn=max(d, key=lambda a: o[("dyn", a)]["mean"]) if d else "total", ros="sofar" if not o[("ros", "model")]["passes"] else "bench" if o[("ros", "bench")]["passes"] else "model")


def report(R):
    o = judge(R); w = shown(o)
    for part, nm, N in (("ros", f"REST OF THE SEASON, after Weeks {', '.join(map(str, CUTS))} of {ROS[0]}-{ROS[-1]} ({len(ROS)} seasons): real points through Week {END}", ROSN), ("dyn", f"DYNASTY, summers {YEARS[0]}-{YEARS[-1]} ({len(YEARS)}): real points that season and the next two, the roster as it was", DYN)):
        T, T2 = table(R, part), table(R, part, "other"); yrs = YEARS if part == "dyn" else ROS; Z = {w_: table(R, part, world=w_) for w_ in WORLDS}; Q = [r for r in R if r["part"] == part and r["k"] in RULE and r["world"] == "uneven"]; best = lambda n, w_: 100 * np.mean([rankdata(-np.asarray(r["real"]))[int(np.argmax(r["f"][n]))] <= 3 for r in R if r["part"] == part and r["k"] in RULE and r["world"] == w_]); order = sorted(WORLDS, key=WORLDS.get); say(f"\n{nm}; {len({(r['k'], r['y'], r['s']) for r in Q})} leagues of 12 teams")
        for n, tx in N.items():
            v = np.mean([T[n][k] for k in RULE], 0); first = [rankdata(-np.asarray(r["real"]))[int(np.argmax(r["f"][n]))] for r in Q]; top = [np.mean(rankdata(-np.asarray(r["real"]))[np.argsort(-np.asarray(r["f"][n]), kind="stable")[:4]] <= 4) for r in Q]
            say(f"  {n}: {tx}: rank match {v.mean():.3f} ({', '.join(f'{y} {x:.2f}' for y, x in zip(yrs, v))}); its first team ended in the top 3 of 12 {100 * np.mean(np.array(first) <= 3):.0f}% of the time (25% by chance), first {100 * np.mean(np.array(first) <= 1.5):.0f}% (8%); of its top 4, {100 * np.mean(top):.0f}% ended there (33%); 24 teams {T[n]['B'].mean():.3f}; {'the next two seasons alone' if part == 'dyn' else 'the best lineup in hindsight'} {np.mean([T2[n][k] for k in RULE]):.3f}; from even teams to very uneven ones ({', '.join(f'{WORLDS[w_]:g}' for w_ in order)}): {', '.join(f'{np.mean([Z[w_][n][k] for k in RULE]):.3f}' for w_ in order)}, its first team in the top 3 {', '.join(f'{best(n, w_):.0f}%' for w_ in order)}")
        for a, b in LOOKS[part]: v = o[(part, a)]; say(f"  LOOK {a} over {b}: {v['mean']:+.3f} [low end {v['lo']:+.3f}], better in {v['up']} of {v['n']}, where teams are even {v['level']:+.3f}{'' if v['apart'] is None else f", in the summers that share no season {v['apart']:+.3f}"}  => {'PASSES' if v['passes'] else 'FAILS on ' + ', '.join(v['fails'])}")
    say(f"\nWhat the page ranks by, as filed: rest of the season, {w['ros']} ({ROSN[w['ros']]}); dynasty, {w['dyn']} ({DYN[w['dyn']]})"); return o, w


def deal(R, seed):
    g = np.random.default_rng(8200 + seed); o = []
    for r in R: q = g.permutation(len(r["real"])); o.append(dict(r, real=np.asarray(r["real"])[q], other=np.asarray(r["other"])[q]))
    return o


sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
def made_by(pred):
    """the predictions have to be the ones this pred.py and this model made: '' or what is wrong"""
    f = os.path.join(pred, "ros.json"); q = json.load(open(f)) if os.path.exists(f) else {}; sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else "missing"; now = dict(pred=sha(os.path.join(HERE, "pred.py")), model=sha(os.path.join(HERE, "..", "..", "proj", "ros_model.py")), ros=sha(os.path.join(pred, "ros.pkl")))
    return "" if q == now else f"ros.pkl isn't what this pred.py made ({', '.join(k for k in now if q.get(k) != now[k])}): run pred.py again"


FILES = ("PLAN.md", "rank.py", "pred.py", "../../proj/ros_model.py", "../trade_outlook/team.py", "../trade_outlook/lineup.c", "../trade_outlook/leagues.py", "../trade_outlook/lab.py", "../draft_list/lab.py", "../stamp.py", "../../../data/age-curves.json")
def ready():
    """why the real run can't start, or '': everything it is made of has to be committed as it is, in a repository"""
    git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True); f = [os.path.join(HERE, x) for x in FILES]; g = git("status", "--porcelain", "--", *f)
    return "commit the plan and the code first" if g.returncode or g.stdout.strip() or any(git("ls-files", "--error-unmatch", "--", x).returncode for x in f) else ""


def main():
    a = sys.argv[1:]; mode = a[3:]; N = int(mode[1]) if len(mode) == 2 and mode[0] == "--shuffle" and mode[1].isdigit() else 0
    if len(a) < 4 or not (mode == ["--real"] or N > 0) or any(x.startswith("-") for x in a[:3]): sys.exit(__doc__)
    git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True).stdout.strip(); to = [os.path.join(HERE, "out", f"rank.{x}") for x in ("txt", "json")]
    if not N and any(os.path.exists(p) for p in to): sys.exit("out/rank.txt is there already: the real run is made once")
    if not N and ready(): sys.exit(ready())
    if made_by(a[2]): sys.exit(made_by(a[2]))
    t0 = time.time()
    with ProcessPoolExecutor(3) as ex: R = [r for q in ex.map(one, [(*a[:3], k) for k in KINDS]) for r in q]
    say(f"stamp: team_rank/rank.py, commit {git('log', '-1', '--format=%h at %cI')}; {f'RESULTS DEALT AMONG THE TEAMS, {N} deals' if N else 'real results'}; 12 teams: types {', '.join(RULE)}, {SEEDS} leagues each a summer with strong and weak teams (and as many of each other kind); 24 teams: B, printed only; no class after 2023")
    if N:
        Q = [judge(deal(R, s)) for s in range(N)]; [say(f"  {p} {n}: on average {np.mean([q[(p, n)]['mean'] for q in Q]):+.4f} (from {min(q[(p, n)]['mean'] for q in Q):+.3f} to {max(q[(p, n)]['mean'] for q in Q):+.3f}), has to lead by {np.median([q[(p, n)]['bar'] for q in Q]):.3f} (the middle deal), passes {sum(q[(p, n)]['passes'] for q in Q)} of {N}") for p, n in Q[0]]
        tot = lambda w: np.mean([np.std(r["f"]["total"]) / np.mean(r["f"]["total"]) for r in R if r["part"] == "dyn" and r["k"] in RULE and r["world"] == w]); say(f"  how far the teams' totals spread (sd / mean): {', '.join(f"{w_} {100 * tot(w_):.0f}%" for w_ in WORLDS)}")
        same = lambda p, a_, b_: np.mean([rho(r["f"][a_], r["f"][b_]) for r in R if r["part"] == p and r["k"] in RULE and r["world"] == "uneven"]); say("  how alike the forms order the teams (no result in this): " + ", ".join(f"{a_} and {b_} {same(p, a_, b_):.2f}" for p, L in LOOKS.items() for a_, b_ in L)); print(f"{time.time() - t0:.0f} seconds"); return
    o, w = report(R); os.makedirs(os.path.dirname(to[0]), exist_ok=True); open(to[0], "w").write("\n".join(out_) + "\n"); json.dump(dict(looks={f"{p} {n}": v for (p, n), v in o.items()}, shown=w), open(to[1], "w"), indent=1); print(f"{time.time() - t0:.0f} seconds")


if __name__ == "__main__": main()
