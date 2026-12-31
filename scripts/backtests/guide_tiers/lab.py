"""J93: does drafting by tiers, or by what waiting costs, beat taking the next man in the order? (PLAN.md, filed with this file and look.c before the run.)

    P=~/draft_lab/venv/bin/python
    $P -W ignore lab.py --selftest     # the original simulator's numbers, the page's odds and tiers, the rules by a second hand, made-up results
    $P -W ignore lab.py --power        # made-up results: what the rules gain where the prices are right, and what can be seen
    $P -W ignore lab.py --run          # once: out/lab.txt

J87's rows (redraft, 2012-2026, Weeks 1-15). Prints totals only, never a player's result."""
import json, math, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.stats import t as student
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "draft_guide"))
import bench; from bench import F, POS, STATS
import preseason as P, simulate as SM
SEASONS, RECORD = range(2012, 2027), range(2016, 2027)      # prices start in 2012; the calls made only from earlier seasons start in 2016
DEPTH = dict(QB=30, RB=40, WR=50, TE=25); SIZE = 6      # the page's: views/preseason.js TIER_DEPTH, engines/preseason.js TIER_SIZE
RULES = ("next in the order", "tiers", "what waiting costs", "a coin"); JOBS = 6
ENGINES = os.path.expanduser("~/code/redraft-guide/assets/js/engines")
_bin = None


def binary():
    global _bin
    if not _bin: _bin = os.path.join(tempfile.mkdtemp(prefix="look-"), "look"); subprocess.run(["gcc", "-O3", "-march=native", "-o", _bin, os.path.join(HERE, "look.c"), "-lm"], check=True)
    return _bin


def tiers(x, depth):
    """engines/preseason.js tiers() on one position's worths, best first: a tier for each man"""
    n = min(len(x), depth); K = min(n, max(1, int(n / SIZE + .5))); S = np.concatenate([[0], np.cumsum(x[:n])]); Q = np.concatenate([[0], np.cumsum(np.square(x[:n]))]); cost = lambda i, j: Q[j] - Q[i] - (S[j] - S[i]) ** 2 / (j - i)
    best = [0] + [cost(0, j) for j in range(1, n + 1)]; cut = [None, [0] * (n + 1)]
    for k in range(2, K + 1):
        nx, fr = [math.inf] * (n + 1), [0] * (n + 1)
        for j in range(k, n + 1):
            for i in range(k - 1, j):
                c = best[i] + cost(i, j)
                if c < nx[j] - 1e-12: nx[j], fr[j] = c, i
        best = nx; cut.append(fr)
    st, j = set(), n
    for k in range(K, 1, -1): j = cut[k][j]; st.add(j)
    t, out = 1, []
    for i in range(len(x)): t += i < n and i in st; out.append(t)
    return out


def load():
    rows, ok, _ = bench.load(); F.set_calls(ok, SEASONS, lambda y: [r for r in ok if r["season"] != y], "left_out")
    return rows, {y: P.season_totals(json.load(open(os.path.join(STATS, f"{y}.json")))) for y in range(2009, 2026)}


def board(rows, totals, season, league, earlier):
    """one season's men with the page's place, worth and tier, waiver levels and the lineups' points-a-game line; the season itself is never in its own calls or curves"""
    half = league["half"]; te, lev, game, others = SM.season_inputs(rows, totals, season, half, earlier); line = SM.line(others, "spot_half" if half else "spot_ppr"); key = "earlier" if earlier else "left_out"
    pl = [SM.moved_adp(line, r, r.get(key, 0.0) if not r["out"] else 0.0, league["teams"]) for r in te]; wo = [line[r["pos"]][1] + line[r["pos"]][0] * math.log(p) for r, p in zip(te, pl)]; ti = [0] * len(te)
    for p in POS:
        ix = sorted((i for i, r in enumerate(te) if r["pos"] == p), key=lambda i: pl[i])
        for i, t in zip(ix, tiers([wo[i] for i in ix], DEPTH[p])): ti[i] = t
    return te, pl, wo, ti, lev, game


def text(b, half, wk=None):
    te, pl, wo, ti, lev, game = b; out = [f"{len(te)} " + " ".join("%.3f" % lev[p] for p in POS)]
    for i, r in enumerate(te):
        s, a = game[r["pos"]]; w = wk[i] if wk is not None else {k: v[half] for k, v in r["wk"].items()}
        out.append(f"{POS.index(r['pos'])} {r['adp']:.2f} {max(0.0, a + s * math.log(r['adp'])):.3f} " + " ".join("%.2f" % w[k] if k in w else "-999" for k in range(1, 18)) + f" {pl[i]:.5f} {wo[i]:.5f} {ti[i]}")
    return "\n".join(out) + "\n"


def play(txt, league, draws=SM.DRAWS, trace=False):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f: f.write(txt)
    a = [binary(), f.name, league["teams"], *league["starts"], league["flex"], 0, league["rounds"], draws, SM.NOISE, SM.PRIOR_GAMES, 1, P.WEEKS] + (["trace"] if trace else [])
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True); os.unlink(f.name); assert not r.returncode, r.returncode
    return r.stdout.strip().split("\n") if trace else np.array([[float(x) for x in l.split()[1:]] for l in r.stdout.strip().split("\n")])


def rng(x, a=.05): x = np.asarray(x, float); h = student.ppf(1 - a / 2, len(x) - 1) * x.std(ddof=1) / len(x) ** .5; return x.mean(), x.mean() - h, x.mean() + h


def everything(rows, totals, seasons, earlier, wk=None, draws=SM.DRAWS):
    """{league: seasons x rules x the simulator's columns}"""
    jobs = [(n, s) for n in SM.LEAGUES for s in seasons]; T = {(n, s): text(board(rows, totals, s, SM.LEAGUES[n], earlier), SM.LEAGUES[n]["half"], None if wk is None else wk(n, s)) for n, s in jobs}; binary()
    with ThreadPoolExecutor(JOBS) as ex: R = dict(zip(jobs, ex.map(lambda j: play(T[j], SM.LEAGUES[j[0]], draws), jobs)))
    return {n: np.array([R[n, s] for s in seasons]) for n in SM.LEAGUES}


def verdict(R):
    """the rule: rule -> (word, both shapes together, each shape)"""
    out = {}
    for k in (1, 2, 3):
        d = {n: v[:, k, 0] - v[:, 0, 0] for n, v in R.items()}; m, lo, hi = rng(np.mean(list(d.values()), 0)); out[k] = ("better" if lo > 0 and all(x.mean() > 0 for x in d.values()) else "worse" if hi < 0 else "about level", (m, lo, hi), {n: rng(x) for n, x in d.items()}, {n: int((x > 0).sum()) for n, x in d.items()})
    return out


def show(R, say):
    V = verdict(R)
    for k in (1, 2, 3):
        w, (m, lo, hi), sh, up = V[k]; say(f"  {RULES[k]:<20} {m:+.2f} [95% {lo:+.2f}, {hi:+.2f}] -> {w}" + ("" if k < 3 else " (no rule)"))
        for n, (a, b, c) in sh.items(): v = R[n]; say(f"      {n:<26} {a:+.2f} [{b:+.2f}, {c:+.2f}], ahead in {up[n]} of {len(v)} | first {100 * v[:, k, 2].mean():.0f}% ({100 * v[:, 0, 2].mean():.0f}%) | picks it changes {100 * v[:, k, 8].mean():.0f}% | QB RB WR TE {' '.join('%.1f' % x for x in v[:, k, 4:8].mean(0))} ({' '.join('%.1f' % x for x in v[:, 0, 4:8].mean(0))})")
    return V


def second_hand(lines, b, league):
    """the rules once more in Python, from the trace: which man should each pick of ours be?"""
    te, pl, wo, ti, _, _ = b; T, Q, R = league["teams"], league["starts"], league["rounds"]; n = len(te); pos = [POS.index(r["pos"]) for r in te]; ad = [r["adp"] for r in te]; pl = [float("%.5f" % x) for x in pl]; wo = [float("%.5f" % x) for x in wo]; ad = [float("%.2f" % x) for x in ad]
    L = np.log(np.array(ad + [max(ad) + 1 + j for j in range(30)]) + 10.06); s = .0914; Sv = lambda t: 1 / (1 + np.exp(np.clip((t - L) / s, -500, 500))); seen = {1: 0, 2: 0}; moved = {1: 0, 2: 0}
    def solve(f, target, lo, hi):
        for _ in range(60): u = (lo + hi) / 2; lo, hi = (u, hi) if f(u) < target else (lo, u)
        return (lo + hi) / 2
    for l in lines:
        if not l.startswith("P"): continue
        h, tk = l[2:].split("|"); o, r, now, nxt, pick, *c = map(int, h.split()); gone = set(map(int, tk.split()))
        if o not in (0, 1, 2): continue
        def may(p):
            if p in (0, 3) and (c[p] >= 2 or (c[p] >= 1 and r <= 9)): return False
            if (p == 1 and c[1] >= 7) or (p == 2 and c[2] >= 8): return False
            return sum(max(0, Q[k] - c[k] - (k == p)) for k in range(4)) <= R - r
        left = {p: sorted((i for i in range(n) if pos[i] == p and i not in gone), key=lambda i: (pl[i], i)) for p in range(4) if may(p)}; f = [v[0] for v in left.values() if v]; b0 = min(f, key=lambda i: (pl[i], i)); want = b0
        if o and nxt:
            near = [i for i in f if pl[i] <= pl[b0] + T]; on = np.array([i not in gone for i in range(n)] + [True] * 30)
            if len(near) > 1:
                t0 = solve(lambda u: (1 - Sv(u)).sum(), now - 1, -8, 14) if now > 1 else None; S0 = Sv(t0) if t0 is not None else np.ones(n + 30); t1 = solve(lambda u: (1 - Sv(u) / S0)[on].sum(), nxt - now, -8, 16); st = np.minimum(1, Sv(t1) / S0); best = None
                for i in near:
                    m = left[pos[i]]
                    if o == 1:
                        mine = [j for j in m if ti[j] == ti[i]]; lower = [j for j in m if ti[j] > ti[i]]
                        if not lower or np.prod([1 - st[j] for j in mine]) <= .5: continue
                        v = wo[i] - wo[lower[0]]
                    else:
                        none, ev = 1.0, 0.0
                        for j in m:
                            ev += none * st[j] * wo[j]; none *= 1 - st[j]
                            if none < 1e-4: break
                        v = wo[i] - ev
                    if best is None or v > best[0] + 1e-9 or (abs(v - best[0]) <= 1e-9 and pl[i] < pl[best[1]]): best = (v, i)
                if best: want = best[1]
        assert want == pick, (o, r, now, nxt, pick, want)
        if o: seen[o] += 1; moved[o] += want != b0
    return seen, moved


def world(b, half, g):
    """made-up results in which every price is right on average: the season's truth sits around his worth, the weeks around that"""
    wo = b[2]; m = np.maximum(0, np.array(wo) + g.normal(0, 3.5, len(wo))); return [{k: max(0.0, float(x)) for k, x in zip(range(1, 18), g.normal(v, 6, 17))} for v in m]


def selftest(rows, totals):
    n, L = list(SM.LEAGUES.items())[0]; b = board(rows, totals, 2019, L, False); pl = [-x for x in b[1]]; old = SM.play(SM.season_file(b[0], [pl], b[4], b[5], L["half"]), L, draws=20)[0]; new = play(text(b, L["half"]), L, draws=20)[0]
    assert all(abs(x - y) < 1e-9 for x, y in zip(old, new)), (old, new); print("ok: rule 0 gives the original simulator's numbers")
    js = """import {race} from '%s/availability.js'; import {tiers} from '%s/preseason.js'; import fs from 'fs'; const d=JSON.parse(fs.readFileSync(0)); const m=tiers(d.w.map((x,i)=>({id:i,ppw:x})),d.k); console.log(JSON.stringify([...m.values()]));""" % (ENGINES, ENGINES)
    for p in POS:
        w = sorted((x for x, r in zip(b[2], b[0]) if r["pos"] == p), reverse=True); r = subprocess.run(["node", "--input-type=module", "-e", js], input=json.dumps(dict(w=w, k=DEPTH[p])), capture_output=True, text=True); assert json.loads(r.stdout) == tiers(w, DEPTH[p]), (p, r.stderr[-300:])
    print("ok: tiers are the page's at all four positions"); se = np.zeros((2, 2), int)
    for y, (n, L) in ((2019, list(SM.LEAGUES.items())[0]), (2023, list(SM.LEAGUES.items())[1])): b = board(rows, totals, y, L, False); s, m = second_hand(play(text(b, L["half"]), L, draws=3, trace=True), b, L); se += [[s[1], s[2]], [m[1], m[2]]]
    assert (se[1] > .05 * se[0]).all(), se; print(f"ok: a second hand picks the same man every time (tiers {se[0][0]} picks, {se[1][0]} not the next in the order; waiting {se[0][1]}, {se[1][1]})")
    r = subprocess.run(["node", "--input-type=module", "-e", """import {race} from '%s/availability.js'; const p=[...Array(200)].map((_,i)=>({id:i+1,price:i+1,gone:i<20||i==30})); const m=race(p,21).at?0:race(p,21)(15); console.log(JSON.stringify([m.get(25),m.get(40),m.get(60)]));""" % ENGINES], capture_output=True, text=True); a = json.loads(r.stdout)
    lg = np.log(np.array([i + 1 for i in range(200)] + [201 + j for j in range(30)]) + 10.06); Sv = lambda t: 1 / (1 + np.exp((t - lg) / .0914)); on = np.array([not (i < 20 or i == 30) for i in range(200)] + [True] * 30)
    def so(f, x, lo=-8, hi=16):
        for _ in range(60): u = (lo + hi) / 2; lo, hi = (u, hi) if f(u) < x else (lo, u)
        return lo
    S0 = Sv(so(lambda u: (1 - Sv(u)).sum(), 21)); S1 = Sv(so(lambda u: (1 - Sv(u) / S0)[on].sum(), 15)) / S0; assert all(abs(x - S1[i]) < 1e-6 for x, i in zip(a, (24, 39, 59))), (a, S1[[24, 39, 59]]); print("ok: the odds are the draft board's")
    f = np.zeros((15, 4, 9)); f[:, 1, 0] = 1 + np.linspace(-.5, .5, 15); f[:, 2, 0] = -1 + np.linspace(-.5, .5, 15); f[:, 3, 0] = np.linspace(-3, 3, 15); V = verdict({"a": f, "b": f}); assert [V[k][0] for k in (1, 2, 3)] == ["better", "worse", "about level"]; print("ok: the rule gives all three words")


def power(rows, totals, worlds=8, draws=40):
    print(f"made-up results where every price is right on average ({worlds} worlds of 15 seasons, {draws} drafts a slot)"); R = []
    for w in range(worlds):
        g = np.random.default_rng(930 + w); B = {}
        def wk(n, s): return world(board(rows, totals, s, SM.LEAGUES[n], False), SM.LEAGUES[n]["half"], g)
        R.append(verdict(everything(rows, totals, SEASONS, False, wk, draws)))
    for k in (1, 2, 3): m = np.array([r[k][1][0] for r in R]); h = np.mean([(r[k][1][2] - r[k][1][1]) / 2 for r in R]); print(f"  {RULES[k]:<20} {m.mean():+.2f} a week on average; the range is about {h:.2f} either way; called " + ", ".join(f"{x} {sum(r[k][0] == x for r in R)}" for x in ("better", "about level", "worse")))


def run(rows, totals, say):
    say(f"J93. Two draft rules against taking the next man in the tab's order, points a week, simulated drafts and real seasons {min(SEASONS)}-{max(SEASONS)} ({len(SEASONS)}; 2026 is Weeks 1-15), {SM.DRAWS} drafts a slot. In brackets after a number: the order's own.")
    say("\nTHE LOOK. Calls and curves from the other 14 seasons"); show(everything(rows, totals, SEASONS, False), say)
    say(f"\nReport only: calls and curves from earlier seasons only, {min(RECORD)}-{max(RECORD)} ({len(RECORD)})"); show(everything(rows, totals, RECORD, True), say)


if __name__ == "__main__":
    rows, totals = load()
    if "--selftest" in sys.argv: selftest(rows, totals)
    elif "--power" in sys.argv: power(rows, totals)
    elif "--run" in sys.argv:
        o = os.path.join(HERE, "out", "lab.txt"); assert not os.path.exists(o), "run once already"; L = []; run(rows, totals, lambda t="": (print(t, flush=True), L.append(str(t)))); open(o, "w").write("\n".join(L) + "\n")
