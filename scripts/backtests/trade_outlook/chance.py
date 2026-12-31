"""J102, part 3. The simplest card: two chances for every team, from the lineup change and the 2-year value line. PLAN8.md, part 3.
  python chance.py RAW TRADE_LAB [--shuffle] [--procs N]      -> out/chance.txt, out/chance.json (the lines January would use, fitted on all nine summers)
The parts are read back from the card's own points: `now` over .6 and the team's weight is the lineup change in % (scaled, capped at 25), `fut` through the page's fair-range squeeze is the change of its edge in 2 years."""
import json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import calls as C  # noqa: E402

W, J, M, YEARS = C.W, C.J, C.M, C.YEARS; KINDS = ["contender", "retool", "rebuild"]; WT = dict(contender=(1., .25, .5), retool=(.5, .5, .5), rebuild=(.15, 1., 1.)); FAIR = 5.      # the page's own weights: this season, 2 years, and how much of the 2-year change counts (index.html, renderTradeTake `W`, `fK`); its fair range
INPUT = dict(now=(5,), long=(5, 6)); WORSE = .1      # columns: the lineup change; and the 2-year change. How much worse than part 1's longer form the simple one may be, Brier x100: judgement (N305)
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
def back(s): return s / .3 if abs(s) <= FAIR * .3 else np.sign(s) * (abs(s) + FAIR * .7)      # the page's squeeze, undone


def natural(c, kind):
    """a card's points -> the lineup change in % (scaled as the page scales it), the change of the 2-year edge in %"""
    a, b, h = WT[kind]; v = c.get("value", 0.); return c.get("now", 0.) / (.6 * a), (back(v + c["fut"]) - back(v)) / (b * h) if c.get("fut") else 0.


def one(a):
    """a league type: rows of [summer, seed, team, side, kind, lineup change, 2-year change, total before caps, now, fit, fut, age, gain this season %, gain in seasons two and three %]"""
    raw, lab, k, shuffle = a; l, d, _, _, _, _, _, _, _, m, _ = J.load(raw, lab, k, shuffle); wk = M.Weekly(J.Seasons(raw), l); who = W.dealt(d, m, shuffle); pn = [J.POS.index(p) for p in d.pos]; res = []
    for f in sorted(f for f in os.listdir(f"{lab}/finds") if f[0] == k and f.endswith(".json")):
        L, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds")); y = L["yr"]; row, teams, free, val = W.league(L, F)
        def points(t):
            p = [wk.points([(who(row[i], int(z > y)), pn[row[i]]) for i in t], z) for z in (y, y + 1, y + 2)]; return p[0], p[1] + p[2]
        res += rows(F, teams, free, val, points, y, L["seed"])
    return k, res


def rows(F, teams, free, val, points, y, seed):
    size = len(teams[0]); memo = {}; kinds = F["kinds"]; res = []
    def real(t):
        q = tuple(sorted(t))
        if q not in memo: memo[q] = points(q)
        return memo[q]
    for t in F["teams"]:
        for i, A, B in t["cards"]:
            o, a_, b_ = t["raw"][i][:3]
            for side, (tm, s_, g_, c) in enumerate(((t["me"], a_, b_, A), (o, b_, a_, B))):
                b, r, p = real(teams[tm]), real(M.settle(teams[tm], s_, g_, size, val, free)), c["c"]
                res.append([y, seed, tm, side, KINDS.index(kinds[tm]), *natural(p, kinds[tm]), c["s0"], p.get("now", 0.), p.get("fit", 0.), p.get("fut", 0.), p.get("age", 0.), *(100 * (r[j] - b[j]) / b[j] for j in (0, 1))])
    return res


def line(A, ks, cols, y, main, test):
    """chances for the rows `test`, each summer's from the summers that share no season with it; 12-team types, every summer and type the same"""
    P = np.full(len(A), np.nan)
    for z in YEARS:
        tr = np.isin(A[:, 0], W.far(z)) & np.isin(ks, main) & test; _, inv, n = np.unique([f"{a:.0f}{k}" for a, k in zip(A[tr, 0], ks[tr])], return_inverse=True, return_counts=True); f, _ = C.fitted(A[tr][:, cols], y[tr], 1. / n[inv]); te = A[:, 0] == z; P[te] = f(A[te][:, cols])
    return P


def root(v): return np.sign(v) * np.sqrt(np.abs(v))      # small changes already tell most of it: the shape, picked on shuffled results (PLAN8, part 3)


def judge(D):
    ks = np.concatenate([[k] * len(r) for k, r in D.items()]); A = np.concatenate([np.array(r, float) for r in D.values()]); main = [k for k in D if J.LG[k]["teams"] < 20]; inm = np.isin(ks, main); o = dict(cells={}, own={}, line={}); fine = []
    say(f"{len(A):,} sides of trades: " + ", ".join(f"{int((A[:, 4] == i).sum()):,} {k}" for i, k in enumerate(KINDS))); every = np.ones(len(A), bool)
    # the two sides of a trade see the 2-year change from opposite seats; a card whose sides disagree was read back wrong
    q = A[:-1][(A[:-1, 3] == 0) & (A[1:, 3] == 1)]; r = A[1:][(A[:-1, 3] == 0) & (A[1:, 3] == 1)]; both = (np.abs(q[:, 6]) >= 3) & (np.abs(r[:, 6]) >= 3); off = np.abs(q[both, 6] + r[both, 6]); say(f"read back: the 2-year change is the same from both seats within 1 point in {100 * np.mean(off <= 1):.1f}% of {both.sum():,} trades"); o["seats"] = float(np.mean(off <= 1)); A[:, 5:7] = root(A[:, 5:7])
    for j, h in enumerate(J.HOR):
        y = C.won(A[:, 12 + j]); P = line(A, ks, list(INPUT[h]), y, main, every); say(f"\n{'THIS SEASON' if h == 'now' else 'SEASONS TWO AND THREE'}, one line for every team, from {'the lineup change' if h == 'now' else 'the lineup change and the 2-year value change'}: said and happened, in fifths")
        for i, k in enumerate(KINDS):
            t = A[:, 4] == i; cut = np.quantile(P[inm & t], [.2, .4, .6, .8]); fi = np.digitize(P, cut); cal = []
            for g in range(5):
                a, b = ([np.mean([100 * v[t & (A[:, 0] == z) & (ks == kk) & (fi == g)].mean() for kk in main if (t & (A[:, 0] == z) & (ks == kk) & (fi == g)).any()] or [np.nan]) for z in YEARS] for v in (P, y)); cal.append((float(np.nanmean(a)), float(np.nanmean(b))))
            gap = max(abs(a - b) for a, b in cal); fine.append(gap <= C.GAP); o["cells"][f"{h} {k}"] = dict(cal=cal, gap=gap); say(f"  {k:9s} " + "; ".join(f"{a:.0f}% {b:.0f}%" for a, b in cal) + f"   (furthest apart {gap:.1f})")
        i = KINDS.index(next(k for k, v in W.KIND.items() if v == h)); t = A[:, 4] == i; miss = lambda p, K=main: np.array([100 * np.mean([((p - y) ** 2)[t & (A[:, 0] == z) & (ks == k)].mean() for k in K]) for z in YEARS])
        long_ = line(A, ks, [{"now": 8, "fit": 9, "fut": 10, "age": 11}[c] for c in C.READS[h]], y, main, t); tot = line(A, ks, [7], y, main, t); a, b, c = miss(tot), miss(long_), miss(P); types = {k: float((miss(tot, [k]) - miss(P, [k])).mean()) for k in D}
        o["own"][h] = dict(total=float(a.mean()), longer=float(b.mean()), simple=float(c.mean()), lead=[float(x) for x in a - c], types=types); low = (a - c).mean() - C.T975 * (a - c).std(ddof=1) / 3; o["own"][h]["ok"] = bool(c.mean() <= b.mean() + WORSE and low > 0 and W.up(a - c) >= 7 and min(types.values()) >= 0)
        say(f"  {KINDS[i]}s, the miss: today's total {a.mean():.2f}, part 1's form {b.mean():.2f}, this one {c.mean():.2f}; over today's total {(a - c).mean():+.2f} [low end {low:+.2f}], {W.up(a - c)} of 9; by type " + ", ".join(f"{k} {v:+.2f}" for k, v in types.items()))
        _, inv, n = np.unique([f"{a:.0f}{k}" for a, k in zip(A[inm, 0], ks[inm])], return_inverse=True, return_counts=True); f, w = C.fitted(A[inm][:, list(INPUT[h])], y[inm], 1. / n[inv]); p0 = float(f(np.zeros((1, len(INPUT[h]))))[0]); o["line"][h] = [float(np.log(p0 / (1 - p0))), *map(float, w)]; say(f"  fitted on all nine summers: log odds = " + " + ".join(f"{x:.4f}{n}" for x, n in zip(o["line"][h], ("", " x root of the lineup change", " x root of the 2-year change"))))
    rule = {"1 as good as the longer form and better than today's total, both horizons": all(v["ok"] for v in o["own"].values()), f"2 said and happened within {C.GAP:g} points in every fifth, all six": all(fine), "3 read back right": o["seats"] >= .98}; o["rule"], o["passes"] = rule, all(rule.values())
    say("\n=> " + ("PASSES" if o["passes"] else "FAILS on " + ", ".join(k for k, v in rule.items() if not v))); return o


def main(raw, lab, shuffle, procs):
    import hashlib
    git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip(); sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:12]; t0 = time.time(); mine = ("PLAN8.md", "chance.py", "calls.py", "whole.py", "team.py", "lineup.c", "lab.py")
    if not shuffle and git("status", "--porcelain", "--", *[os.path.join(HERE, f) for f in mine]): sys.exit("the plan and the code must be committed before a real run")
    if not shuffle and os.path.exists(os.path.join(HERE, "out", "chance.txt")): sys.exit("it has been run")
    say(f"stamp: {', '.join(f'{f} {sha(f)}' for f in mine[:4])}, commit {git('log', '-1', '--format=%h at %cI')}; " + ("SHUFFLED RESULTS" if shuffle else "real results") + f"; summers {YEARS[0]}-{YEARS[-1]} ({len(YEARS)}), results through 2025; players only; each summer's chances from summers that share no season with it")
    with ProcessPoolExecutor(procs) as ex: D = dict(ex.map(one, [(raw, lab, k, shuffle) for k in J.LG]))
    o = judge(D); say(f"\n{time.time() - t0:.0f} seconds")
    if not shuffle: open(os.path.join(HERE, "out", "chance.txt"), "w").write("\n".join(out_) + "\n"); json.dump(o, open(os.path.join(HERE, "out", "chance.json"), "w"))


if __name__ == "__main__":
    a = sys.argv[1:]; p = 3
    if "--procs" in a: i = a.index("--procs"); p = int(a[i + 1]); del a[i:i + 2]
    s = "--shuffle" in a; a = [x for x in a if x != "--shuffle"]
    if len(a) != 2 or any(x.startswith("-") for x in a): sys.exit(__doc__)
    main(a[0], a[1], s, p)
