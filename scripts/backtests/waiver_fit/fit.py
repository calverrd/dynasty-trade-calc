"""J101: which free agent helps YOUR team? Scout's order as it is, with the "Fills X need" boost, and by what he adds to your best lineup. PLAN.md has the rules, filed first.

  python fit.py --deal SEED      the trial: each choice is made for another, random team of the league, so nothing about need can help. Nothing real is printed
  python fit.py --plant POINTS   a free man at a position where the team is short scores POINTS more a game for it. A real need effect has to be found
  python fit.py --real           the run, once: out/lab.txt. Stops if it is there or if the plan and the code aren't committed

JAN (env): a checkout of january-merge (43db5ab4): J82's leagues (team_rank/rank.py) and J74's lineups. LAB: ~/trade_lab. RAW: ~/dec22_raw. ROWS: J100's lab4.pkl, the live Scout page's own usage numbers after each week
(acc_weekly/lab4.py --build makes it). Real points come from nflverse's weekly stats."""
import os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import t as T_

HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.expanduser
JAN, LAB, RAW, ROWS = os.environ.get("JAN", H("~/code/dtc-jan")), H("~/trade_lab"), H("~/dec22_raw"), os.environ.get("ROWS", "/private/tmp/claude-501/acc_d/cache/lab4.pkl")
sys.path[:0] = [f"{JAN}/scripts/backtests/team_rank", f"{JAN}/scripts/backtests/trade_outlook"]
KINDS, YEARS, SEEDS = "ACD", tuple(range(2015, 2024)), 6        # J98's leagues: 12 teams, three kinds of lineup and scoring; startup prices begin in 2015, the leagues end in 2023
GAP = .9          # how unequal the teams are: J98's, matched there to real leagues' spread of points
WEEKS, NEXT, TOP = range(4, 14), 4, 3     # the page after Weeks 4 to 13; graded on the next four; the first three men on the list
K0 = 4            # games a rostered man's September rank counts for beside what he has done: J98's
FREE = {"QB": 30, "RB": 60, "WR": 72, "TE": 24}         # J100's: a man inside these by points to date would have been picked up by someone
NEED = 1.25       # the page's boost (NUMBERS N148)
LOOKS = 3; A = .05 / LOOKS; SEASONS_UP = 7
MODE = "real" if "--real" in sys.argv else "plant" if "--plant" in sys.argv else "deal"
ARG = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
P_ = ("QB", "RB", "WR", "TE")


def weak(pos, v, teams, me):
    """the page's rule (renderScout): your two weakest positions by everything you own there, if they rank in the league's bottom third"""
    n = len(teams); s = {o: [v[t][pos[t] == q].sum() for q in range(4)] for o, t in enumerate(teams)}; r = [(q, 1 + sum(s[o][q] > s[me][q] for o in s)) for q in range(4)]
    return {q for q, k in sorted([x for x in r if x[1] > n * 2 / 3], key=lambda x: -x[1])[:2]}


def year(a):
    y, mode, arg = a
    import rank as R; J, G = R.J, R.G
    spec = {"__name__": "j98", "__file__": f"{HERE}/../acc_league/leagues.py"}; src = open(spec["__file__"]).read(); keep, sys.argv = sys.argv, ["leagues.py", JAN, LAB, RAW, "", ""]; exec(compile(src, spec["__file__"], "exec"), spec); sys.argv = keep; pre_of = spec["preseason"]     # J98's own September numbers
    D = pd.read_pickle(ROWS)[0]; D = D[D.yr == y]; assert len(D) and D.W.min() == 4; PG = {W: q.set_index("pid") for W, q in D.groupby("W")}; pr = pd.read_csv(f"{LAB}/prices.csv"); pr = pr[pr.yr <= 2023]; out = []
    for k in KINDS:
        l = J.LG[k]; S = J.Seasons(RAW); W_ = G.Weekly(S, l); m, val = R.summer(LAB, pr, k, y); ids = list(m.id.values); n0 = len(ids); pos0 = np.array([P_.index(p) for p in m.pos]); pre0 = pre_of(S, l, y, pos0, val[:, 1])
        more = [i for i in D[D.pos.isin(P_[1:])].pid.unique() if i not in set(ids)]; ids += more; ps = D.drop_duplicates("pid").set_index("pid").pos; pos = np.concatenate([pos0, [P_.index(ps[i]) for i in more]]).astype(int); pre = np.concatenate([pre0, np.zeros(len(more))]); v0 = np.concatenate([val[:, 0], np.zeros(len(more))])
        Z = np.zeros(G.WEEKS); pts, pl = (np.stack([(W_.m[(i, y)][q] if (i, y) in W_.m else Z) for i in ids]).astype(float) for q in (0, 1)); sl, rep = W_.sl, W_.rep[y]; at = np.arange(len(ids))
        X, GM, MISS, RK = {}, {}, {}, {}
        for W, q in PG.items(): z = q.reindex(ids); X[W], GM[W], MISS[W], RK[W] = np.nan_to_num(z.x.values * (z.hasx.values == 1)), np.nan_to_num(z.g.values), np.nan_to_num(z.missed.values, nan=99), np.nan_to_num(z.rk.values, nan=999)
        page = {W: X[W] * GM[W] / (GM[W] + 1) for W in X}; own = {W: (K0 * pre + GM[W] * X[W]) / (K0 + GM[W]) for W in X}; lim = np.array([FREE[P_[q]] for q in pos])
        for s in range(SEEDS):
            seed = 9800 + 1000 * y + 100 * "ABCD".index(k) + s; teams = [np.asarray(t) for t in R.uneven(m, l, f"p{J.FMT[k].replace('x', '')}", seed, GAP)]; taken = np.zeros(len(ids), bool); taken[np.concatenate(teams)] = True; wk = [weak(pos[:n0], v0[:n0], teams, i) for i in range(12)]; g = np.random.default_rng(seed + int(arg)); other = np.roll(np.arange(12), int(g.integers(1, 12)))
            for W in WEEKS:
                free = at[~taken & (pos > 0) & (RK[W] > lim) & (MISS[W] < 2) & (page[W] > 0)]
                if len(free) < 20: continue
                v = page[W][free]; e = np.where(MISS[W] >= 2, 0, own[W]); choice = {}
                for i in range(12):      # the choices, from what the page knew after Week W
                    t = teams[i]; w_ = wk[i] - {0}; b = R.lineup(pos[t], e[t], sl); short = np.argsort(-v, kind="stable")[:60]      # nobody past the 60th by the page's number is in the first three by any of the orders unless he starts at a thin spot: those are added
                    thin = np.concatenate([np.where(pos[free] == q)[0][np.argsort(-v[pos[free] == q], kind="stable")[:10]] for q in (1, 2, 3)]); look = np.unique(np.concatenate([short, thin])); up = np.full(len(free), -1.); up[look] = [R.lineup(np.append(pos[t], pos[f]), np.append(e[t], page[W][f]), sl) - b for f in free[look]]
                    nb = v * np.where(np.isin(pos[free], list(w_)), NEED, 1.); choice[i] = dict(base=np.argsort(-v, kind="stable")[:TOP], need=np.argsort(-nb, kind="stable")[:TOP], fit=np.lexsort((-v, -np.round(up, 6)))[:TOP], starts=int((up > 1e-6).sum()))
                for i in range(12):
                    t = teams[i]; c = choice[other[i] if mode == "deal" else i]; ws = range(W + 1, W + 1 + NEXT); w_ = wk[i] - {0}; men = sorted({int(x) for o in ("base", "need", "fit") for x in c[o]}); gain = {}
                    b = [R.scored(pos[t], own[w - 1][t], pts[t, w - 1:w], pl[t, w - 1:w], sl, rep) for w in ws]
                    for x in men:
                        f = free[x]; z = np.append(t, f); p = pts[z].copy(); p[-1] += (arg if mode == "plant" and pos[f] in w_ else 0) * pl[f]
                        gain[x] = np.mean([R.scored(pos[z], np.append(own[w - 1][t], page[w - 1][f]), p[:, w - 1:w], pl[z, w - 1:w], sl, rep) - b[j] for j, w in enumerate(ws)])
                    r = dict(y=y, k=k, s=s, W=W, i=i, weak=len(w_), starts=c["starts"])
                    for o in ("base", "need", "fit"): r[o] = np.mean([gain[int(x)] for x in c[o]]); r[o + "1"] = gain[int(c[o][0])]; r["p" + o] = int(sum(int(pos[free[x]]) in w_ for x in c[o]))
                    r["moved_need"], r["moved_fit"] = int(set(c["need"]) != set(c["base"])), int(set(c["fit"]) != set(c["base"])); out.append(r)
    return pd.DataFrame(out)


def judge(d, a, b):
    """a less b, a season one number (mean over its team-weeks), t range on seasons"""
    x = (d[a] - d[b]).groupby(d.y).mean(); n = len(x); se = x.std(ddof=1) / n ** .5; h = T_.ppf(1 - A / 2, n - 1) * se; h95 = T_.ppf(.975, n - 1) * se; m = x.mean()
    return dict(m=m, lo=m - h, hi=m + h, lo95=m - h95, hi95=m + h95, up=int((x > 0).sum()), n=n, by=" ".join(f"{v:+.2f}" for v in x))


def verdict(r): return "PASSES" if r["lo"] > 0 and r["up"] >= SEASONS_UP else "THE WRONG WAY" if r["hi"] < 0 else "not shown"


def main():
    t0 = time.time(); f = f"{HERE}/out/lab.txt"; git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True).stdout.strip(); L = []; say = lambda s="": (print(s, flush=True), L.append(s))
    if MODE == "real" and (os.path.exists(f) or git("status", "--porcelain", "--", ".")): sys.exit("the real run is made once, from committed code")
    if MODE == "real" and time.strftime("%Y") < "2027": sys.exit("the waiver data's eight looks for 2026 are used: this one counts in 2027")
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 2))) as ex: d = pd.concat(ex.map(year, [(y, MODE, ARG) for y in YEARS]), ignore_index=True)
    say(f"J101 | {MODE}{'' if MODE == 'real' else ' ' + str(ARG)} | code {git('rev-parse', '--short', 'HEAD')} | {time.strftime('%Y-%m-%d %H:%M')}")
    say(f"{d.groupby(['y', 'k', 's']).ngroups} made-up 12-team leagues, summers {YEARS[0]}-{YEARS[-1]} ({len(YEARS)} seasons), {len(d):,} team-weeks after Weeks {WEEKS[0]}-{WEEKS[-1]}; lineup points a week over the next {NEXT} weeks from adding one of the first {TOP} men (each alone, averaged). Full-sample means; {100 * (1 - A):.1f}% t ranges over seasons.")
    s = d[d.weak > 0]; assert 0 < len(s) < len(d) and s.moved_need.mean() > 0 and d.moved_fit.mean() > 0, "an order that never moves a man tests nothing"
    say(f"Short at RB, WR or TE by the page's rule: {len(s):,} team-weeks ({100 * len(s) / len(d):.0f}%). The boost changes the first {TOP} in {100 * s.moved_need.mean():.0f}% of them; the lineup order in {100 * d.moved_fit.mean():.0f}% of all. A free man would start for {100 * (d.starts > 0).mean():.0f}% of teams.")
    for nm, q, a, b in (("Look 1. The boost against no boost, teams that are short", s, "need", "base"), ("Look 2. By what he adds to your lineup against the page's number, all teams", d, "fit", "base"), ("Look 3. By what he adds against the boost, teams that are short", s, "fit", "need")):
        r = judge(q, a, b); say(f"\n{nm}: {f'{q[a].mean():.3f} against {q[b].mean():.3f}: ' if MODE == 'real' else ''}{r['m']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}] (95%: {r['lo95']:+.3f}, {r['hi95']:+.3f}), {r['up']} of {r['n']} seasons  => {verdict(r)}"); say(f"   by season: {r['by']}")
    if MODE != "real": return say(f"took {time.time() - t0:.0f} s")      # the levels are real points: not shown in a trial
    say("\nPrinted, no verdict:")
    for nm, q in (("all teams", d), ("short teams", s), ("not short", d[d.weak == 0]), ("Weeks 4-8", d[d.W <= 8]), ("Weeks 9-13", d[d.W > 8]), *[(f"kind {k}", d[d.k == k]) for k in KINDS]): say(f"   {nm:<12} first {TOP}: page {q.base.mean():.3f}, boost {q.need.mean():.3f}, lineup {q.fit.mean():.3f} | first man alone: {q.base1.mean():.3f}, {q.need1.mean():.3f}, {q.fit1.mean():.3f} | {len(q):,}")
    say(f"   of the first {TOP}, men at a short position (short teams): page {s.pbase.mean():.2f}, boost {s.pneed.mean():.2f}, lineup {s.pfit.mean():.2f}")
    say(f"took {time.time() - t0:.0f} s")
    if MODE == "real": open(f, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
