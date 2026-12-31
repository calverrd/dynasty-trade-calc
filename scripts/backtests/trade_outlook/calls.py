"""J102. "Would you take it?" as a chance: how often each word comes true, and whether a card of only the parts that passed says it better. PLAN8.md has the forms and the rule.
  python calls.py RAW TRADE_LAB [--shuffle] [--procs N] [--worth]      -> out/calls.txt, out/calls.json. --shuffle deals results as whole.py does (nothing is written)
--worth: part 2, what the trades were worth at the market two summers later (summers to 2021) -> out/calls_worth.txt
--lines: part 1's lines fitted on all nine summers -> out/lines.json
The same leagues, trades and grading as J74 (leagues/, finds/, whole.py, team.py): each card's both sides, in the side's own horizon."""
import json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import whole as W  # noqa: E402  J74: the leagues, the deals, the lineups

J, M, YEARS = W.J, W.M, W.YEARS; WORDS = ["Take it", "Lean yes", "Coin flip", "Lean no", "Pass"]; T975 = 2.306      # the page's own words, at its own lines (word(); index.html, renderTradeTake); Student's t, 8 degrees of freedom, one-sided 97.5%: two looks share 5%
READS = dict(now=("now", "fit"), long=("now", "fut", "age")); PULL = 1e-3; GAP = 5.      # J74's parts that passed, by horizon; a light pull on the weights, only so that a fit can't run away; how far said and happened may lie apart in a fifth, in points: judgement (NUMBERS N305)
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
def word(s): return 0 if s >= 5 else 1 if s >= 1.5 else 2 if s > -1.5 else 3 if s > -5 else 4


def one(a):
    """a league type: rows of [summer, seed, team, horizon, side, score, score before its caps, now, fit, fut, age, real gain in %, my edge at the market two summers later in % (nan after 2021)]"""
    raw, lab, k, shuffle = a; l, d, _, _, _, _, _, _, _, m, _ = J.load(raw, lab, k, shuffle); wk = M.Weekly(J.Seasons(raw), l); who = W.dealt(d, m, shuffle); pn = [J.POS.index(p) for p in d.pos]; res = []; V2 = {(i, z): v for i, z, v in zip(d.id, d.yr, d.v)}; TOP = d.groupby("yr").v.max()
    for f in sorted(f for f in os.listdir(f"{lab}/finds") if f[0] == k and f.endswith(".json")):
        L, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds")); y = L["yr"]; row, teams, free, val = W.league(L, F)
        def points(t):
            p = [wk.points([(who(row[i], int(z > y)), pn[row[i]]) for i in t], z) for z in (y, y + 1, y + 2)]; return p[0], p[1] + p[2]
        def later(a_, b_):
            """whole.py's: what came in against what went out by the page's formula at the prices of two summers later; a man off that list is worth nothing"""
            v2 = lambda q: [V2.get((who(row[i], 1), y + 2), 0.) for i in q]; return W.edge(v2(b_), v2(a_), TOP[y + 2]) if y + 2 <= YEARS[-1] else np.nan
        res += rows(F, teams, free, val, points, y, L["seed"], later)
    return k, res


def rows(F, teams, free, val, points, y, seed, later=lambda a_, b_: np.nan):
    size = len(teams[0]); memo = {}; kinds = F["kinds"]; res = []
    def real(t):
        q = tuple(sorted(t))
        if q not in memo: memo[q] = points(q)
        return memo[q]
    for t in F["teams"]:
        for i, A, B in t["cards"]:
            o, a_, b_ = t["raw"][i][:3]
            for side, (tm, s_, g_, c) in enumerate(((t["me"], a_, b_, A), (o, b_, a_, B))):
                if kinds[tm] not in W.KIND: continue      # a team in between has no horizon of its own
                j = J.HOR.index(W.KIND[kinds[tm]]); b = real(teams[tm])[j]; r = real(M.settle(teams[tm], s_, g_, size, val, free))[j]; p = c["c"]
                res.append([y, seed, tm, j, side, c["s"], c["s0"], p.get("now", 0.), p.get("fit", 0.), p.get("fut", 0.), p.get("age", 0.), 100 * (r - b) / b, later(s_, g_)])
    return res


COL = dict(s=5, s0=6, now=7, fit=8, fut=9, age=10)
def won(g): return np.where(np.abs(g) < 1e-9, .5, (g > 0).astype(float))      # a trade that changes nothing is half a yes


def fitted(X, y, w):
    """a logistic line by Newton's method, weighted, with a light pull on the slopes; X in units of its own spread"""
    sd = np.sqrt((w[:, None] * X ** 2).sum(0) / w.sum()) + 1e-9; Z = np.column_stack([np.ones(len(X)), X / sd]); b = np.zeros(Z.shape[1]); R = np.diag([0.] + [PULL] * X.shape[1]); w = w / w.sum()
    for _ in range(50):
        p = 1 / (1 + np.exp(-Z @ b)); g = Z.T @ (w * (p - y)) + R @ b; H = (Z * (w * p * (1 - p))[:, None]).T @ Z + R; s = np.linalg.solve(H + 1e-12 * np.eye(len(b)), g); b -= s
        if np.abs(s).max() < 1e-10: break
    return lambda q: 1 / (1 + np.exp(-(b[0] + (q / sd) @ b[1:]))), b[1:] / sd


def forecast(A, ks, cols, main):
    """each summer's chances from the summers that share no season with it, 12-team types only, each summer and type counting the same"""
    P = np.full(len(A), np.nan); S = []
    for z in YEARS:
        tr = np.isin(A[:, 0], W.far(z)) & np.isin(ks, main); _, inv, n = np.unique([f"{y:.0f}{k}" for y, k in zip(A[tr, 0], ks[tr])], return_inverse=True, return_counts=True)
        f, b = fitted(A[tr][:, cols], won(A[tr, 11]), 1. / n[inv]); te = A[:, 0] == z; P[te] = f(A[te][:, cols]); S.append(b)
    return P, np.array(S)


def judge(D, h):
    j = J.HOR.index(h); ks = np.concatenate([[k] * len(r) for k, r in D.items()]); A = np.concatenate([np.array(r, float) for r in D.values()]); q = A[:, 3] == j; A, ks = A[q], ks[q]; main = [k for k in D if J.LG[k]["teams"] < 20]; y = won(A[:, 11])
    mean = lambda v, z, K: float(np.mean([v[(A[:, 0] == z) & (ks == k)].mean() for k in K]))
    say(f"\n{W.NAME[h]}: {len(A):,} sides of trades, {len(set(zip(A[:, 0], ks, A[:, 1], A[:, 2]))):,} teams; {100 * np.mean(A[:, 11] == 0):.0f}% change nothing (half a yes)")
    say("  today's word, how often the trade really helped (12-team types; 90% range over summers), what it did on average, how many sides:")
    wd = np.array([word(s) for s in A[:, 5]]); rec = {}
    for i, n in enumerate(WORDS):
        v = [np.mean([100 * y[(A[:, 0] == z) & (ks == k) & (wd == i)].mean() for k in main]) for z in YEARS]; g = [np.mean([A[(A[:, 0] == z) & (ks == k) & (wd == i), 11].mean() for k in main]) for z in YEARS]; rec[n] = [float(x) for x in W.stat(v)] + [float(np.mean(g))]
        say(f"    {n:9s} {W.stat(v)[0]:.0f}% [{W.stat(v)[1]:.0f}, {W.stat(v)[2]:.0f}], {np.mean(g):+.2f}% of the team's points, {int(np.sum((wd == i) & np.isin(ks, main))):,}")
    P = {n: forecast(A, ks, [COL[c] for c in cs], main) for n, cs in (("s", ("s",)), ("s0", ("s0",)), ("new", READS[h]))}; b = {n: np.array([mean((p - y) ** 2, z, main) for z in YEARS]) for n, (p, _) in P.items()}; flat = np.array([.25] * 9)
    old = min(("s", "s0"), key=lambda n: b[n].mean()); lead = 100 * (b[old] - b["new"]); types = {k: float(np.mean([100 * (mean((P[old][0] - y) ** 2, z, [k]) - mean((P["new"][0] - y) ** 2, z, [k])) for z in YEARS])) for k in D}
    p = P["new"][0]; inm = np.isin(ks, main); cut = np.quantile(p[inm], [.2, .4, .6, .8]); fi = np.digitize(p, cut); cal = []
    for i in range(5):
        said, did = ([np.mean([100 * v[(A[:, 0] == z) & (ks == k) & (fi == i)].mean() for k in main if ((A[:, 0] == z) & (ks == k) & (fi == i)).any()] or [np.nan]) for z in YEARS] for v in (p, y)); cal.append((float(np.nanmean(said)), float(np.nanmean(did))))
    low = lead.mean() - T975 * lead.std(ddof=1) / 3; ap = np.array([lead[YEARS.index(z)] for z in J.APART])
    rule = {"1 low end above 0": bool(low > 0), "2 better in 7 of 9": W.up(lead) >= 7, "3 every league type": min(types.values()) >= 0, f"4 said and happened within {GAP:g} points in every fifth": max(abs(a - c) for a, c in cal) <= GAP}
    if h == "long": rule["5 summers that share no season"] = bool(ap.mean() > 0)
    say(f"  the miss (Brier, x100; 25 = a coin): today's score {100 * b[old].mean():.2f} ({'with' if old == 's' else 'before'} its caps), the tested parts alone ({', '.join(READS[h])}) {100 * b['new'].mean():.2f}")
    say(f"  the tested parts over today's: {lead.mean():+.2f} [low end {low:+.2f}], {W.up(lead)} of 9 (" + ", ".join(f"{z} {x:+.2f}" for z, x in zip(YEARS, lead)) + "); by type " + ", ".join(f"{k} {v:+.2f}" for k, v in types.items()) + (f"; summers apart {ap.mean():+.2f}" if h == "long" else ""))
    say("  said and happened, in fifths: " + "; ".join(f"{a:.0f}% {c:.0f}%" for a, c in cal)); say("  one card point moves the odds by: " + ", ".join(f"{c} {v:+.3f}" for c, v in zip(READS[h], P["new"][1].mean(0))))
    ok = all(rule.values()); say("  => " + ("PASSES" if ok else "FAILS on " + ", ".join(k for k, v in rule.items() if not v)))
    return dict(passes=bool(ok), rule={k: bool(v) for k, v in rule.items()}, lead=[float(x) for x in lead], low=float(low), types=types, calibration=cal, words=rec, weights=[float(x) for x in P["new"][1].mean(0)], miss={k: float(100 * v.mean()) for k, v in b.items()})


def worth(D, h):
    """part 2: does a trade picked for its chance keep its price? Summers to 2021, whose prices two summers later are in the table"""
    j = J.HOR.index(h); ks = np.concatenate([[k] * len(r) for k, r in D.items()]); A = np.concatenate([np.array(r, float) for r in D.values()]); q = A[:, 3] == j; A, ks = A[q], ks[q]; main = [k for k in D if J.LG[k]["teams"] < 20]; P, _ = forecast(A, ks, [COL[c] for c in READS[h]], main); old = YEARS[:-2]; e = A[:, 12]
    by = lambda m, f: [np.mean([f(e[(A[:, 0] == z) & (ks == k) & m]) for k in main if ((A[:, 0] == z) & (ks == k) & m).any()] or [np.nan]) for z in old]; f7 = lambda v: f"{np.nanmean(v):+.1f}% ({W.up(v)} of {len(v)} summers above 0)"
    say(f"\n{W.NAME[h]}: worth at the market two summers later, my side less theirs in % of the bigger (page's formula), summers {old[0]}-{old[-1]}")
    for lo, hi in ((0, .4), (.4, .45), (.45, .55), (.55, .6), (.6, 1.01)): m = (P >= lo) & (P < hi); say(f"  chance {100 * lo:.0f} to {min(100, 100 * hi):.0f}: {f7(by(m, np.mean))}, {int((m & np.isin(ks, main) & (A[:, 0] <= old[-1])).sum()):,} sides")
    wd = np.array([word(s) for s in A[:, 5]])
    for i, n in enumerate(WORDS): say(f"  today's {n}: {f7(by(wd == i, np.mean))}")
    C = {n: [] for n in ("chance", "total", "fut")}; ids = np.array([f"{a:.0f}{k}{b:.0f}-{c:.0f}-{s:.0f}" for a, k, b, c, s in zip(A[:, 0], ks, A[:, 1], A[:, 2], A[:, 4])])
    for z in old:
        c = {n: [] for n in C}
        for t in np.unique(ids[(A[:, 0] == z) & np.isin(ks, main) & (A[:, 4] == 0)]):
            m = ids == t
            for n, v in (("chance", P), ("total", A[:, 6]), ("fut", A[:, 9])): c[n].append(W.rank_corr(v[m], e[m]))
        for n in C: C[n].append(float(np.nanmean(c[n])))
    say("  order within a team's own trades against that worth (rank correlation): " + "; ".join(f"{dict(chance='the chance', total='today' + chr(39) + 's total', fut='the 2-year line alone')[n]} {W.fmt(v)} summers above 0" for n, v in C.items()))
    top = float(np.nanmean(by(P >= .55, np.mean))); ok = top >= 0 and np.mean(C["chance"]) >= 0; say(f"  chances of 55 and up: {top:+.1f}% => " + ("the chance may speak alone" if ok else "the chance may NOT speak alone: the word asks for the worth too")); return dict(top=top, alone=bool(ok), order=C)


def lines(raw, lab, procs):
    """part 1's two lines fitted on all nine summers (12-team types, every summer and type the same): what a January card would use. No test. -> out/lines.json"""
    with ProcessPoolExecutor(procs) as ex: D = dict(ex.map(one, [(raw, lab, k, False) for k in J.LG]))
    ks = np.concatenate([[k] * len(r) for k, r in D.items()]); A = np.concatenate([np.array(r, float) for r in D.values()]); o = {}
    for j, h in enumerate(J.HOR):
        q = (A[:, 3] == j) & np.isin(ks, [k for k in D if J.LG[k]["teams"] < 20]); X = A[q][:, [COL[c] for c in READS[h]]]; _, inv, n = np.unique([f"{y:.0f}{k}" for y, k in zip(A[q, 0], ks[q])], return_inverse=True, return_counts=True); f, b = fitted(X, won(A[q, 11]), 1. / n[inv]); p0 = float(f(np.zeros((1, X.shape[1])))[0])
        o[h] = dict(base=round(float(np.log(p0 / (1 - p0))), 4), **{c: round(float(v), 4) for c, v in zip(READS[h], b)}, summers=[YEARS[0], YEARS[-1]], sides=int(q.sum())); print(h, o[h])
    json.dump(o, open(os.path.join(HERE, "out", "lines.json"), "w"))


def main(raw, lab, shuffle, procs, part2=False):
    import hashlib
    git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip(); sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:12] if os.path.exists(os.path.join(HERE, f)) else "not written"; t0 = time.time(); mine = ("PLAN8.md", "calls.py", "whole.py", "team.py", "lineup.c", "lab.py")
    if not shuffle and (git("status", "--porcelain", "--", *[os.path.join(HERE, f) for f in mine]) or not os.path.exists(os.path.join(HERE, "PLAN8.md"))): sys.exit("the plan and the code must be committed before a real run")
    name = "calls_worth" if part2 else "calls"
    if not shuffle and os.path.exists(os.path.join(HERE, "out", name + ".txt")): sys.exit("it has been run")
    say(f"stamp: {', '.join(f'{f} {sha(f)}' for f in mine[:3])}, commit {git('log', '-1', '--format=%h at %cI')}; " + ("SHUFFLED RESULTS" if shuffle else "real results") + f"; summers {YEARS[0]}-{YEARS[-1]} ({len(YEARS)}), results through 2025; players only; each summer's chances from summers that share no season with it")
    with ProcessPoolExecutor(procs) as ex: D = dict(ex.map(one, [(raw, lab, k, shuffle) for k in J.LG]))
    o = {h: (worth if part2 else judge)(D, h) for h in J.HOR}; say(f"\n{time.time() - t0:.0f} seconds")
    if not shuffle: open(os.path.join(HERE, "out", name + ".txt"), "w").write("\n".join(out_) + "\n"); json.dump(o, open(os.path.join(HERE, "out", name + ".json"), "w"))


if __name__ == "__main__":
    a = sys.argv[1:]; p = 4
    if "--procs" in a: i = a.index("--procs"); p = int(a[i + 1]); del a[i:i + 2]
    s, w, ln = "--shuffle" in a, "--worth" in a, "--lines" in a; a = [x for x in a if x not in ("--shuffle", "--worth", "--lines")]
    if len(a) != 2 or any(x.startswith("-") for x in a): sys.exit(__doc__)
    if ln: lines(a[0], a[1], p); sys.exit()
    main(a[0], a[1], s, p, w)
