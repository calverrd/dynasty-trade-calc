"""J103. A rebuilder's chance with the lineup he will have, not the one he has: his men's points in seasons two and three, read from price and age, in place of this season's lineup. PLAN9.md has the forms and the rule.
  python later.py RAW TRADE_LAB [--shuffle] [--procs N] [--both]      -> out/later.txt, out/later.json. --shuffle deals results as whole.py does (nothing is written)
--both: part 2, J102's own parts with the later lineup beside them -> out/later_both.txt
The same leagues, trades and grading as J74 and J102 (leagues/, finds/, whole.py, team.py, calls.py); rebuilders only."""
import hashlib, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import calls as C  # noqa: E402  J102: today's card and its tested parts, as a chance

W, J, M, YEARS = C.W, C.J, C.M, C.YEARS; FORMS = dict(plain=("F1", "F2"), full=W.LONG); GAP, SPOT = 5., 8.      # what a man is read from: his price at his position and his age (plain), and J73's own form (full: last season and this season's price too). GAP: J102's; SPOT: how far said and happened may lie apart in the blind spot, wider than a fifth's because it holds a fiftieth of the sides: judgement (NUMBERS N306)
T98 = 2.566      # Student's t, 8 degrees of freedom, one-sided 98.33%
BASE = [C.COL[c] for c in C.READS["long"]]; L, SP, SA, GP, GA, NOW = 13, 15, 16, 17, 18, 19      # columns behind calls.py's own 13: the later lineup's change by each form, the dearest man sent and got (position number, age), this season's lineup change in %
RULED = "gets a running back of 27 or older, lineup now 10% up or more"      # the other way round holds a quarter as many sides and was 8 points off on shuffled results: printed, not ruled on
NAMES = {**{C.COL[c]: c for c in C.READS['long']}, L: 'later', L + 1: 'later'}
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
def root(v): return np.sign(v) * np.sqrt(np.abs(v))      # small changes tell most of it, as in J102's part 3; again the best of four shapes on shuffled results (PLAN9)


def reads(d, Y, rate, gm, yr, pos):
    """what each man should score over a replacement in seasons two and three, from summers that share no season with his: {form: men}"""
    E = {}
    for n, f in FORMS.items():
        X = J.design(d, f, rate, gm); e = E[n] = np.zeros(len(d))
        for y in YEARS: h = yr == y; e[h] = J.fitted(X, Y["long"], yr, pos, W.far(y), [y])[h]
        if not (np.isfinite(e).all() and (e >= 0).all()): raise ValueError("a man without a reading")
    return E


def extras(F, teams, free, val, E, pos, age, sl):
    """for each row calls.rows() makes, in its order: the change of the later lineup in % by each form, and the dearest man each way"""
    size = len(teams[0]); memo = {}; res = []
    def worth(t):
        q = tuple(sorted(t))
        if q not in memo: memo[q] = [M.expect(list(q), e, pos, sl) for e in E.values()]
        return memo[q]
    for t in F["teams"]:
        for i, A, B in t["cards"]:
            o, a_, b_ = t["raw"][i][:3]
            for tm, s_, g_, c in ((t["me"], a_, b_, A), (o, b_, a_, B)):
                if F["kinds"][tm] not in W.KIND: continue
                b, r = worth(teams[tm]), worth(M.settle(teams[tm], s_, g_, size, val, free)); s1, g1 = (max(q, key=lambda m: val[m]) for q in (s_, g_)); w = .6 * (.15 if F["kinds"][tm] == "rebuild" else 1.)      # the page's own weights for this season's lineup
                res.append([100 * (y - x) / max(x, 1e-9) for x, y in zip(b, r)] + [pos[s1], age[s1], pos[g1], age[g1], c["c"].get("now", 0.) / w])
    return res


def one(a):
    raw, lab, k, shuffle = a; l, d, Y, rate, gm, yr, pos, _, _, _, _ = J.load(raw, lab, k, shuffle); E = reads(d, Y, rate, gm, yr, pos); pn = np.array([J.POS.index(p) for p in d.pos], np.int32); age = d.age.values.astype(float); sl = M.spots(l); _, base = C.one(a); ex = []
    for f in sorted(f for f in os.listdir(f"{lab}/finds") if f[0] == k and f.endswith(".json")):
        G, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds")); row, teams, free, val = W.league(G, F); ex += extras(F, teams, free, val, {n: e[row].copy() for n, e in E.items()}, pn[row].copy(), age[row], sl)
    if len(ex) != len(base): raise ValueError("the rows don't line up")
    return k, [b + e for b, e in zip(base, ex)]


def judge(D, both=False):
    """both: part 2: J102's three parts and the plain later lineup in one line, one-sided 98.33% (three looks in all share 5%)"""
    j = J.HOR.index("long"); ks = np.concatenate([[k] * len(r) for k, r in D.items()]); A = np.concatenate([np.array(r, float) for r in D.values()]); q = A[:, 3] == j; A, ks = A[q], ks[q]; main = [k for k in D if J.LG[k]["teams"] < 20]; y = C.won(A[:, 11]); inm = np.isin(ks, main)
    mean = lambda v, z, K: float(np.mean([v[(A[:, 0] == z) & (ks == k)].mean() for k in K])); fut = C.COL["fut"]
    B = A.copy(); B[:, L:L + 2] = root(A[:, L:L + 2]); cols = {"both": BASE + [L]} if both else {n: [L + i, fut] for i, n in enumerate(FORMS)}; t_ = T98 if both else C.T975; P = {"J102": C.forecast(A, ks, BASE, main)[0], **{n: C.forecast(B, ks, c, main)[0] for n, c in cols.items()}}; b = {n: np.array([mean((p - y) ** 2, z, main) for z in YEARS]) for n, p in P.items()}
    rb = J.POS.index("RB"); spots = {RULED: (A[:, GP] == rb) & (A[:, GA] >= 27) & (A[:, NOW] >= 10), "sends one, lineup now 10% down or more": (A[:, SP] == rb) & (A[:, SA] >= 27) & (A[:, NOW] <= -10)}; o = {}
    say(f"rebuilders, seasons two and three: {len(A):,} sides of trades ({int(inm.sum()):,} in the 12-team types); miss (Brier x100): " + ", ".join(f"{n} {100 * v.mean():.2f}" for n, v in b.items()))
    say(f"the later lineup's change goes with this season's by {np.corrcoef(A[inm, L], A[inm, NOW])[0, 1]:.2f} (plain) and {np.corrcoef(A[inm, L + 1], A[inm, NOW])[0, 1]:.2f} (full)")
    was = {n: [100 * float(np.mean([v[(A[:, 0] == z) & t & inm].mean() for z in YEARS if ((A[:, 0] == z) & t & inm).sum() >= 8])) for v in (P["J102"], y)] for n, t in spots.items()}
    for n, v in was.items(): say(f"  J102's form, {n}: said {v[0]:.0f}, happened {v[1]:.0f} ({int((spots[n] & inm).sum())} sides)")
    for n in cols:
        p = P[n]; lead = 100 * (b["J102"] - b[n]); low = lead.mean() - t_ * lead.std(ddof=1) / 3; types = {k: float(np.mean([100 * (mean((P["J102"] - y) ** 2, z, [k]) - mean((p - y) ** 2, z, [k])) for z in YEARS])) for k in D}; fi = np.digitize(p, np.quantile(p[inm], [.2, .4, .6, .8])); ap = float(np.mean([lead[YEARS.index(z)] for z in J.APART]))
        cal = [tuple(float(np.mean([np.mean([100 * v[(A[:, 0] == z) & (ks == k) & (fi == i)].mean() for k in main if ((A[:, 0] == z) & (ks == k) & (fi == i)).any()]) for z in YEARS if ((A[:, 0] == z) & inm & (fi == i)).any()])) for v in (p, y)) for i in range(5)]
        sp = {m: 100 * float(np.mean([p[(A[:, 0] == z) & t & inm].mean() for z in YEARS if ((A[:, 0] == z) & t & inm).sum() >= 8])) for m, t in spots.items()}
        rule = {"1 low end above 0": bool(low > 0), "2 better in 7 of 9": W.up(lead) >= 7, "3 every league type": min(types.values()) >= 0, f"4 said and happened within {GAP:g} in every fifth": max(abs(x - z) for x, z in cal) <= GAP,
                f"5 the blind spot within {SPOT:g} and closer than J102's": abs(sp[RULED] - was[RULED][1]) <= SPOT and abs(sp[RULED] - was[RULED][1]) < abs(was[RULED][0] - was[RULED][1]), "6 summers that share no season": ap > 0}
        w = A[:, 12]; old = inm & np.isfinite(w); wt = [f"{100 * lo:.0f}-{min(100, 100 * hi):.0f} {np.mean([w[old & (A[:, 0] == z) & (p >= lo) & (p < hi)].mean() for z in YEARS[:-2] if (old & (A[:, 0] == z) & (p >= lo) & (p < hi)).any()]):+.0f}%" for lo, hi in ((0, .4), (.4, .45), (.45, .55), (.55, .6), (.6, 1.01))]
        say(f"\n{n}: over J102's form {lead.mean():+.2f} [low end {low:+.2f}], {W.up(lead)} of 9 (" + ", ".join(f"{z} {x:+.2f}" for z, x in zip(YEARS, lead)) + "); by type " + ", ".join(f"{k} {v:+.2f}" for k, v in types.items()) + f"; summers apart {ap:+.2f}")
        say("  said and happened, in fifths: " + "; ".join(f"{x:.0f} {z:.0f}" for x, z in cal) + "; blind spots: " + "; ".join(f"said {sp[m]:.0f}, happened {was[m][1]:.0f}" for m in spots)); say("  worth at the market two summers later by chance (no rule): " + ", ".join(wt))
        ok = all(rule.values()); say("  => " + ("PASSES" if ok else "FAILS on " + ", ".join(m for m, v in rule.items() if not v))); o[n] = dict(passes=bool(ok), rule={m: bool(v) for m, v in rule.items()}, lead=[float(x) for x in lead], low=float(low), types=types, calibration=cal, spots=sp)
    _, inv, c = np.unique([f"{z:.0f}{k}" for z, k in zip(A[inm, 0], ks[inm])], return_inverse=True, return_counts=True); o["was"] = was; o["miss"] = {n: float(100 * v.mean()) for n, v in b.items()}; o["lines"] = {}
    for n, cl in cols.items(): f, s = C.fitted(B[inm][:, cl], y[inm], 1. / c[inv]); p0 = float(f(np.zeros((1, len(cl))))[0]); o["lines"][n] = dict(base=float(np.log(p0 / (1 - p0))), **{NAMES[i]: float(v) for i, v in zip(cl, s)})
    say("\nlines on all nine summers (no test in them): " + json.dumps(o["lines"])); return o


def main(raw, lab, shuffle, procs, both=False):
    git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip(); sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:12] if os.path.exists(os.path.join(HERE, f)) else "not written"; t0 = time.time(); mine = ("PLAN9.md", "later.py", "calls.py", "whole.py", "team.py", "lineup.c", "lab.py")
    if not shuffle and (git("status", "--porcelain", "--", *[os.path.join(HERE, f) for f in mine]) or not os.path.exists(os.path.join(HERE, "PLAN9.md"))): sys.exit("the plan and the code must be committed before a real run")
    name = "later_both" if both else "later"
    if not shuffle and os.path.exists(os.path.join(HERE, "out", name + ".txt")): sys.exit("it has been run")
    say(f"stamp: {', '.join(f'{f} {sha(f)}' for f in mine[:3])}, commit {git('log', '-1', '--format=%h at %cI')}; " + ("SHUFFLED RESULTS" if shuffle else "real results") + f"; summers {YEARS[0]}-{YEARS[-1]} ({len(YEARS)}), results through 2025; players only; each summer's chances and readings from summers that share no season with it")
    with ProcessPoolExecutor(procs) as ex: D = dict(ex.map(one, [(raw, lab, k, shuffle) for k in J.LG]))
    o = judge(D, both); say(f"\n{time.time() - t0:.0f} seconds")
    if not shuffle: open(os.path.join(HERE, "out", name + ".txt"), "w").write("\n".join(out_) + "\n"); json.dump(o, open(os.path.join(HERE, "out", name + ".json"), "w"))


if __name__ == "__main__":
    a = sys.argv[1:]; p = 4
    if "--procs" in a: i = a.index("--procs"); p = int(a[i + 1]); del a[i:i + 2]
    s, bo = "--shuffle" in a, "--both" in a; a = [x for x in a if x not in ("--shuffle", "--both")]
    if len(a) != 2 or any(x.startswith("-") for x in a): sys.exit(__doc__)
    main(a[0], a[1], s, p, bo)
