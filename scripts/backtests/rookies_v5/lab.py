#!/usr/bin/env python3
"""Rookies 2.0: a better order for what comes next (PLAN.md, filed with this file before any new order is scored). Classes 2011-2023 only.
usage: rookies_v3/lab.py's environment (BASE, RAW_DIR, SLOTS, OMP_NUM_THREADS=1, VECLIB_MAXIMUM_THREADS=1); python3 lab.py {check|score}. GUIDE_A=<file> adds the head to head, as rookies_v4/lab2.py
  check   Year 4 built by the tab's own season rule, how well the tab orders players now, and how big a gain could be proved. Scores no new order
  score   the four tests, once -> out/run.txt, out/order.csv"""
import os, sys; MODE = sys.argv[1] if len(sys.argv) > 1 else ""; sys.argv = ["lab.py", ""]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "rookies_v4"))
import importlib.util, numpy as np, pandas as pd
from scipy.optimize import lsq_linear
_l = lambda n, f: (lambda s: (lambda m: (sys.modules.__setitem__(n, m), s.loader.exec_module(m), m)[2])(importlib.util.module_from_spec(s)))(importlib.util.spec_from_file_location(n, f)); V4 = os.path.join(HERE, "..", "rookies_v4"); Q2 = _l("v4lab2", os.path.join(V4, "lab2.py")); M = Q2.M; F, RAW, FIN, POS, CL = M.F, M.RAW, M.FIN, M.POS, M.CL   # lab2 puts guide A's inputs into rates() and column()
L = []; say = lambda s="": (print(s, flush=True), L.append(str(s)))
INS = {"WR": {"yprr": 1, "fdrr": 1, "tshare": 1, "tprr": 1}, "RB": {"tgt": 1, "recyd": 1, "ryoe": 1, "tshare": 1, "rshare": 1, "ytpp": 1, "fade": -1}, "TE": {"yprr": 1, "fdrr": 1, "age": -1}, "QB": {"rush": 1, "sack": -1, "late": 1}}      # rookies_v4's inputs and directions
WAYS = ["today", "proj", "line23", "line24", "inputs", "blend"]     # the orders the choosing step picks from (PLAN.md)
TAU = .5        # how far one standard deviation of an input is expected to move his future points; holds every push small. Hand-set (NUMBERS N247)
SIZE, AL = .01, .00625      # one more pair in a hundred right; 98.75% ranges for four tests (N247)


def years(p, R):
    """points a game in Years 1-4 by the tab's own season rule (rookies_v2/build.py: WR, RB, TE 7+ games in Weeks 1-17; QB 8+ in any week; a shorter season = 0). Seasons to 2025 only: the class of 2023 has no Year 4"""
    o = []
    for y in range(2011, 2026):
        s = pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "season", "week", "season_type", "receptions", "passing_tds", "fantasy_points_ppr"]); s = s[(s.season_type == "REG") & s.player_id.isin(R.gsis)].fillna(0); s["pts"] = s.fantasy_points_ppr + (.5 * s.receptions if p == "TE" else 2 * s.passing_tds if p == "QB" else 0)
        g = (s if p == "QB" else s[s.week <= 17]).groupby("player_id").agg(g=("week", "nunique"), v=("pts", "sum")); o.append(pd.Series(np.where(g.g >= (8 if p == "QB" else 7), g.v / g.g, 0.0), index=pd.MultiIndex.from_arrays([g.index, [y] * len(g)])))
    s = pd.concat(o).to_dict(); return np.array([[s.get((i, y + k), 0.0) if y + k <= 2025 else np.nan for k in range(4)] for i, y in zip(R.gsis, R.yr)])


def future(p, Y):
    """what the order is graded on: the best two of Years 2-4 averaged (QB: the best one), as the tab's own hit is over Years 1-3. The class of 2023, whose Year 4 isn't over: the same over Years 2-3"""
    z = np.sort(np.nan_to_num(Y[:, 1:], nan=0.0), 1); return z[:, -1] if p == "QB" else z[:, -2:].mean(1)


def pairs(score, fut, yr, use, even=False):
    """two rookies of one class at a time: is the one who did better ranked higher? Each pair counts by how many points apart they finished (even: all the same); a tie in the order is half right. {class: (right, all)}"""
    o = {}
    for c in np.unique(yr[use]): i = use & (yr == c); s, f = score[i], fut[i]; a, b = np.triu_indices(i.sum(), 1); g = np.abs(f[a] - f[b]); w = (g > 1e-9) * 1.0 if even else g; o[c] = (float((w * (.5 + .5 * np.sign(s[a] - s[b]) * np.sign(f[a] - f[b]))).sum()), float(w.sum()))
    return o


share = lambda o: sum(a for a, _ in o.values()) / max(sum(b for _, b in o.values()), 1e-9)


def ladder(p, q):
    """the tab's projection in one number: the points its six marks add up to. It breaks ties among players far from the hit mark"""
    r = np.array(F.SPEC[p]["rungs"], float); return q @ np.r_[r[0], np.diff(r)]


def orders(p, U, c, tr):
    """every way of ordering, for all rookies of the position, learned on the classes in tr only (c: the class graded, whose results are in nothing here). {way: score}"""
    a, m, yr = U["a"], tr & U["use"], U["yr"]; T = U["In"][c].copy(); T[yr == c] = U["T"][yr == c]; B = np.column_stack([U["base"][c], -np.log(a.pick.values.astype(float))]); j = F.SPEC[p]["rungs"].index(F.SPEC[p]["head"]); o = {"today": T[:, j], "proj": ladder(p, T)}
    o["line23"] = F.line(B[m], U["f23"][m])(B); k = m & (yr <= 2022); o["line24"] = F.line(B[k], U["fut"][k])(B)      # Year 4 is known for the classes to 2022
    X = np.column_stack([M.column(s, a, U["V"], k) for s in U["ins"]]); G = M.beyond(X, B, k, list(U["ins"].values())); e = U["fut"][k] - o["line24"][k]; s = e.std(); H = np.vstack([G[k] / s, np.eye(G.shape[1]) / TAU]); b = lsq_linear(H, np.r_[e / s, np.zeros(G.shape[1])], bounds=(0, np.inf)).x; o["inputs"] = o["line24"] + G @ b
    z = lambda v: (v - v[m].mean()) / v[m].std(); o["blend"] = z(F.lgt(o["today"])) + z(o["line24"]); return o


def run(p, U=None):
    """for each class: score every way on the other twelve (each by a fit without it), keep the best, use it on the class. Returns the new order, the ways alone, the picks"""
    U = UU[p] if U is None else U; yr = U["yr"]; n = len(yr); new, alone, pick = np.full(n, np.nan), {w: np.full(n, np.nan) for w in WAYS}, {}
    for c in CL:
        z = {w: np.full(n, np.nan) for w in WAYS}
        for j in CL:
            if j != c: o = orders(p, U, c, (yr != c) & (yr != j)); [z[w].__setitem__(yr == j, o[w][yr == j]) for w in WAYS]
        s = {w: share(pairs(z[w], U["fut"], yr, U["use"] & (yr != c))) for w in WAYS}; pick[c] = max(WAYS, key=lambda w: s[w]); o = orders(p, U, c, yr != c); new[yr == c] = o[pick[c]][yr == c]; [alone[w].__setitem__(yr == c, o[w][yr == c]) for w in WAYS]
    return new, alone, pick


def compare(p, new, old, U=None, al=AL):
    U = UU[p] if U is None else U; a, b = (pairs(v, U["fut"], U["yr"], U["use"]) for v in (new, old)); c = sorted(a); d = np.array([a[k][0] - b[k][0] for k in c]); w = np.array([a[k][1] for k in c]); i = np.random.default_rng(11).integers(0, len(c), (20000, len(c))); g = d[i].sum(1) / w[i].sum(1); e = [share(pairs(v, U["fut"], U["yr"], U["use"], True)) for v in (old, new)]
    return dict(was=share(b), now=share(a), d=d.sum() / w.sum(), lo=np.quantile(g, al), hi=np.quantile(g, 1 - al), up=int((d > 1e-12).sum()), same=int((np.abs(d) <= 1e-12).sum()), even=e)


passes = lambda z: {f"1 at least {SIZE:.0%} more of the pairs right": z["d"] >= SIZE, "2 range above 0": z["lo"] > 0, "3 better in at least 7 of 13 classes": z["up"] >= 7}


def setup(p):
    U = M.setup(p); Y = years(p, U["a"]); U.update(Y4=Y, fut=future(p, Y), f23=U["a"][["y2", "y3"]].max(axis=1).values if p == "QB" else U["a"].nx.values, ins=INS[p]); return U


def made(job):
    """a made-up input (his real future plus noise) beside the real ones' places: how often the rules hold, and what it is worth"""
    p, w, sd = job; U = dict(UU[p]); r = np.random.default_rng(700 + sd); U["a"] = U["a"].assign(fake=U["fut"] * (w > 0) + r.normal(size=len(U["fut"])) * (w or 1)); U["ins"] = {"fake": 1}; z = compare(p, orders_only(p, U), U["T"][:, F.SPEC[p]["rungs"].index(F.SPEC[p]["head"])], U); return z["d"], all(passes(z).values())


def orders_only(p, U):
    s = np.full(len(U["yr"]), np.nan)
    for c in CL: k = U["yr"] == c; s[k] = (lambda o: o["inputs"] - o["line24"] + 4 * F.lgt(o["today"]))(orders(p, U, c, ~k))[k]      # today's order moved by the made-up input alone (4 points a log-odds, about the slope of points on odds): the real new orders stay unseen
    return s


def head(path, N):      # prints totals only; the scores in the file are from paid guides
    h = pd.read_csv(os.path.expanduser(path)); h = h[h.yr.isin([2022, 2023])]; key = lambda s: s.str.lower().str.replace(r"[^a-z ]", "", regex=True).str.replace(r" (jr|sr|ii|iii|iv)$", "", regex=True).str.strip(); say("\n## Head to head with guide A's Year 2 model, classes 2022 and 2023, his players only, no verdict. Best season of Years 2-3, his target in those guides")
    for p in ("WR", "RB"):
        U = UU[p]; a = U["a"]; d = pd.DataFrame(dict(yr=a.yr, k=key(a["name"]), tab=U["T"][:, F.SPEC[p]["rungs"].index(14)], new=N[p][0], best=a[["y2", "y3"]].max(axis=1), use=U["use"], **{w: N[p][1][w] for w in WAYS[1:]})); x = h[h.pos == p].assign(k=lambda d: key(d["name"])).merge(d[d.use], on=["yr", "k"]).reset_index(drop=True); al = np.ones(len(x), bool); one = ["y2", "tab", "new"] + WAYS[1:]
        s = lambda v, x=x, al=al: share(pairs(x[v].values, x.best.values, x.yr.values, np.ones(len(x), bool))); c = lambda v: np.mean([np.corrcoef(g[v].rank(), g.best.rank())[0, 1] for _, g in x.groupby("yr")])
        say(f"  {p}, {len(x)} players. Pairs right / rank correlation within a class: his {s('y2'):.1%} / {c('y2'):.2f}; the tab {s('tab'):.1%} / {c('tab'):.2f}; NEW {s('new'):.1%} / {c('new'):.2f}; " + "; ".join(f"{w} {s(w):.1%}" for w in WAYS[1:])); r = np.random.default_rng(3); q = []
        for _ in range(2000): z = pd.concat([g.iloc[r.integers(0, len(g), len(g))] for _, g in x.groupby("yr")]).reset_index(drop=True); q.append(s("new", z) - s("y2", z))
        say(f"    new minus his: 90% range by redrawing players [{np.quantile(q, .05):+.1%}, {np.quantile(q, .95):+.1%}]")


def main():
    global UU; M.D0 = M.Z.load(); UU = dict(zip(POS, M.go(setup, POS)))
    if MODE == "check":
        for p in POS:
            U = UU[p]; u = U["use"]; a = U["a"]; gap = np.abs(U["Y4"][:, :3] - a[["y1", "y2", "y3"]].values); assert np.nanmax(gap) < 2e-3, (p, np.nanmax(gap)); assert np.isnan(U["Y4"][a.yr == 2023, 3]).all() and not np.isnan(U["Y4"][a.yr < 2023]).any(); j = F.SPEC[p]["rungs"].index(F.SPEC[p]["head"]); o = pairs(U["T"][:, j], U["fut"], U["yr"], u); say(f"{p}: {u.sum()} rookies; Years 1-3 match the tab's file (largest gap {np.nanmax(gap):.4f}); Year 4 counts for {np.mean(U['Y4'][u & (a.yr < 2023), 3] > 0):.0%} of the classes to 2022; the tab's order today: {share(o):.1%} of pairs right by points apart, {share(pairs(U['T'][:, j], U['fut'], U['yr'], u, True)):.1%} counted evenly; a coin {share(pairs(np.random.default_rng(0).normal(size=len(u)), U['fut'], U['yr'], u)):.0%}, the answer itself {share(pairs(U['fut'], U['fut'], U['yr'], u)):.0%}, rookie points a game {share(pairs(a.ppg.values, U['fut'], U['yr'], u)):.1%}")
        say("\nMade-up inputs moving today's order, 20 tries each: more pairs right, how often the rules hold"); J = [(p, w, s) for p in POS for w in (0, 6, 10, 16) for s in range(20)]; O = dict(zip(J, M.go(made, J)))
        for p in POS: say(f"  {p}: " + "; ".join(("noise only" if not w else f"noise {w}") + f" {np.mean([O[(p, w, s)][0] for s in range(20)]):+.1%}, {sum(O[(p, w, s)][1] for s in range(20))} of 20" for w in (0, 6, 10, 16)))
        open(os.path.join(HERE, "out", "check.txt"), "w").write("\n".join(L) + "\n"); return
    out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "it has been run: one run only"
    say(f"# Rookies 2.0, a better order for what comes next; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; classes 2011-2023 (13), each held out; rookies with 2+ games, season end; share of pairs within a class put in the right order, each counted by the points between them; graded on the best two of Years 2-4 (QB best one; class of 2023: Years 2-3); 98.75% ranges by redrawing classes; against the order on the tab today"); N = dict(zip(POS, M.go(run, POS))); rows = []
    for p in POS:
        U = UU[p]; new, alone, pick = N[p]; old = U["T"][:, F.SPEC[p]["rungs"].index(F.SPEC[p]["head"])]; z = compare(p, new, old); v = passes(z); say(f"\n## {p}: {int(U['use'].sum())} rookies\n  chosen inside the other twelve: " + ", ".join(f"{w} {sum(x == w for x in pick.values())}" for w in WAYS if w in pick.values()) + f"\n  pairs right {z['was']:.1%} -> {z['now']:.1%}, {z['d']:+.1%} [{z['lo']:+.1%}, {z['hi']:+.1%}], better in {z['up']} of 13 classes, same in {z['same']}; counted evenly {z['even'][0]:.1%} -> {z['even'][1]:.1%}"); [say(f"  rule {n}: {'holds' if o else 'FAILS'}") for n, o in v.items()]; say("  => " + ("PASSES" if all(v.values()) else "DOES NOT PASS"))
        say("  each way by itself against today, no verdict: " + "; ".join((lambda q: f"{w} {q['d']:+.1%} [{q['lo']:+.1%}, {q['hi']:+.1%}] {q['up']} of 13")(compare(p, alone[w], old)) for w in WAYS[1:])); q = compare(p, alone["line24"], alone["line23"]); say(f"  the Years 2-4 idea alone (line24 against line23): {q['d']:+.1%} [{q['lo']:+.1%}, {q['hi']:+.1%}], better in {q['up']}, same in {q['same']}")
        rows.append(pd.DataFrame(dict(pos=p, name=U["a"]["name"].values, yr=U["yr"], pick=U["a"].pick.values, today=old, new=new, future=U["fut"], **{w: alone[w] for w in WAYS[1:]}))[U["use"]])
    if os.environ.get("GUIDE_A"): head(os.environ["GUIDE_A"], N)
    pd.concat(rows).round(4).to_csv(os.path.join(HERE, "out", "order.csv"), index=False); open(out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main() if MODE in ("check", "score") else sys.exit(__doc__)
