"""J169: the guide's Targets and Avoids with their signals picked again for every season, without that season (PLAN.md).

    P=~/draft_lab/venv/bin/python
    $P -W ignore lab.py --selftest     # the guide's own numbers come back; no leak; the fast solver is the guide's fit; planted signals are found
    $P -W ignore lab.py --luck 24      # dealt results: what the test says when there's nothing to find, and how much picking on every season flatters
    $P -W ignore lab.py --power 24     # planted signals of a known size: how often the rules hold
    $P -W ignore lab.py --run          # the one run: out/lab.txt

Reads ~/guide_lab (rows, experts' August ranks: totals only are printed), ~/dec22_raw, ~/more_raw. GUIDE = a checkout of the redraft repo, whose own code builds, calls and grades."""
import os, pickle, sys
import numpy as np
from scipy.stats import t as student
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import pool as Q; from pool import F, P, POS, POOL, ELEVEN, EXPERTS
from stamp import stamp
ALL, RECORD = tuple(range(2012, 2027)), tuple(range(F.RECORD_FROM, 2027))      # every season with prices; the page's own record
RIDGES, DEPART = (300, 1000, 3000), (True, False)      # N357: the settings are picked again too: the guide's ridge, a third and three times it; weights by position and range, or one weight each
NEED, NEED_WF = 11, 8      # N357: seasons that must point the right way, of 15 and of 11 (by luck alone 11+ of 15 is 6%, 8+ of 11 is 11%)
ARMS = {"with the experts' ranks": (POOL, 11), "without them, as in 2027": (tuple(s for s in POOL if s not in EXPERTS), 10)}      # the guide has eleven signals, ten without the experts


class World:
    """every man of the top 200 as arrays, and the guide's fit for any set of training seasons, all signals at once"""
    def __init__(self, ok, names=POOL):
        self.ok, self.names, self.K = ok, names, len(names); self.X = np.array([[np.nan if r["pool"][s] is None else r["pool"][s] for s in names] for r in ok], float); self.season = np.array([r["season"] for r in ok])
        self.P = np.array([POS.index(r["pos"]) for r in ok]); self.adp = np.array([r["adp"] for r in ok]); self.L = np.log(self.adp); self.B = np.array([P.ranges(a) for a in self.adp]); self.ppr = np.array([r["vs_price_ppr"] for r in ok]); self.half = np.array([r["vs_price_half"] for r in ok]); self.cache = {}
        self.M = {}
        for y in ALL:      # season_corr: each measured from its position's average, positions of six or more
            i = np.flatnonzero(self.season == y); p = self.P[i]; keep = np.array([(p == q).sum() >= 6 for q in p]); i, p = i[keep], p[keep]; m = np.eye(len(i)) - (p[:, None] == p[None]) / np.array([(p == q).sum() for q in p])[:, None]; self.M[y] = (i, m)

    def fold(self, train, test):
        """the sums for the seasons in train, and the signals of the season test against what is normal in train"""
        key = (tuple(train), test)
        if key in self.cache: return self.cache[key]
        tr = np.isin(self.season, train); te = self.season == test; n = tr | te; X, p, L = self.X[n], self.P[n], self.L[n]; t = tr[n]; Z = np.zeros_like(X)
        size = np.array([self.ppr[tr & (self.P == i)].std() for i in range(4)]); half = np.array([self.half[tr & (self.P == i)].std() for i in range(4)])
        for i in range(4):
            for j in range(self.K):
                k = (p == i) & ~np.isnan(X[:, j]); a = k & t
                if a.sum() < 30: continue
                b1, b0 = np.polyfit(L[a], X[a, j], 1); sd = float((X[a, j] - b0 - b1 * L[a]).std())
                if sd >= 1e-6: Z[k, j] = np.clip((X[k, j] - b0 - b1 * L[k]) / sd, -P.Z_CAP, P.Z_CAP)
        B = self.B[n]; D = np.hstack([Z] + [Z * (p == i)[:, None] * P.POS_DEPART for i in range(4)] + [Z * B[:, [b]] * P.RANGE_DEPART for b in range(3)]); y = (self.ppr[tr] / size[self.P[tr]] + self.half[tr] / half[self.P[tr]]) / 2
        i, m = self.M[test]; where = {g: k for k, g in enumerate(np.flatnonzero(n & te))}; rows = [where[g] for g in i]; Dt = D[~t]; s = size[p[~t]] * P.CALIBRATE; r = m @ self.ppr[i]
        out = dict(G=D[t].T @ D[t], c=D[t].T @ y, D=Dt * s[:, None], C=m @ (Dt * s[:, None])[rows], r=r / np.linalg.norm(r)); self.cache[key] = out; return out

    def at(self, sig, depart): k = np.asarray(sig); return np.concatenate([k + self.K * b for b in (range(8) if depart else (0,))])

    def call(self, train, test, sig, ridge=1000, depart=True):
        f = self.fold(train, test); i = self.at(sig, depart); return f["D"][:, i] @ np.linalg.solve(f["G"][np.ix_(i, i)] + ridge * np.eye(len(i)), f["c"][i])

    def grow(self, seasons, can, most, ridge, depart):
        """adds the signal that lifts the average correlation of each season called from the others, most times; (signals, that average after each)"""
        fs = [self.fold([s for s in seasons if s != t], t) for t in seasons]; can = list(can); S, path = [], []; nb = 8 if depart else 1; off = self.K * np.arange(nb); cols = (np.array(can)[:, None] + off).ravel(); at = np.repeat(np.arange(len(can)), nb)
        for _ in range(most):
            tot = np.zeros(len(can)); i = self.at(S, depart).astype(int) if S else np.zeros(0, int)
            for f in fs:
                G, c, C = f["G"], f["c"], f["C"]
                if len(i): A = np.linalg.solve(G[np.ix_(i, i)] + ridge * np.eye(len(i)), np.column_stack([c[i], G[np.ix_(i, cols)]])); w0, AB = A[:, 0], A[:, 1:]; p0 = C[:, i] @ w0; R = C[:, cols] - C[:, i] @ AB; rhs = c[cols] - G[np.ix_(cols, i)] @ w0; full = G[np.ix_(i, cols)]
                else: p0 = np.zeros(len(C)); R = C[:, cols]; rhs = c[cols]; AB = full = None
                n = len(can); idx = np.arange(n * nb).reshape(n, nb); S_ = G[cols[idx][:, :, None], cols[idx][:, None, :]] + ridge * np.eye(nb)
                if AB is not None: S_ = S_ - np.einsum("akb,akc->abc", full[:, idx].transpose(1, 0, 2), AB[:, idx].transpose(1, 0, 2))
                w = np.linalg.solve(S_, rhs[idx][:, :, None])[:, :, 0]; pr = p0[:, None] + np.einsum("nkb,kb->nk", R[:, idx], w); tot += f["r"] @ pr / (np.linalg.norm(pr, axis=0) + 1e-12)
            tot[[can.index(s) for s in S]] = -9; j = int(np.argmax(tot)); S.append(can[j]); path.append(tot[j] / len(fs))
        return S, path

    def pick(self, seasons, can, most):
        """the signals and the settings, from these seasons alone"""
        return max(((path[-1], S, r, d) for r in RIDGES for d in DEPART for S, path in [self.grow(seasons, can, most, r, d)]), key=lambda x: x[0])


def corr(w, y, call): i, m = w.M[y]; c = np.full(len(w.ok), np.nan); c[w.season == y] = call; a = m @ c[i]; r = m @ w.ppr[i]; return float(a @ r / (np.linalg.norm(a) * np.linalg.norm(r) + 1e-12))


def nested(w, can, most, loso=ALL, wf=RECORD):
    """each season's calls by signals picked without it: (from the others, from the earlier ones), and what was picked"""
    out = ({}, {}); got = ({}, {})
    for k, (seasons, train) in enumerate(((loso, lambda y: [s for s in ALL if s != y]), (wf, lambda y: [s for s in ALL if s < y]))):
        for y in seasons: _, S, r, d = w.pick(train(y), can, most); out[k][y] = w.call(train(y), y, S, r, d); got[k][y] = ([w.names[j] for j in S], r, d)
    return out, got


def fixed(w, sig, ridge=1000, depart=True):
    """the same signals for every season: what the guide does, and what was graded before"""
    return {y: w.call([s for s in ALL if s != y], y, sig, ridge, depart) for y in ALL}, {y: w.call([s for s in ALL if s < y], y, sig, ridge, depart) for y in RECORD}


def lists(w, calls):
    """the page's Targets and Avoids (top and bottom fifth of rounds 1-5 and 6-10): per season {list: [men, beat it by 2+, busts, points a week against the price]}"""
    out = {}
    for y, c in calls.items():
        i = np.flatnonzero(w.season == y); e = {"target": [], "avoid": [], "all": [j for j in i if w.adp[j] <= F.POOLS[-1][2]]}; val = dict(zip(i, c))
        for _, lo, hi in F.POOLS: q = sorted((j for j in i if lo < w.adp[j] <= hi), key=lambda j: -val[j]); n = round(len(q) * F.LIST_SHARE); e["target"] += [j for j in q[:n] if val[j] > 0]; e["avoid"] += [j for j in q[-n:] if val[j] < 0]
        out[y] = {k: [len(v), int((w.ppr[v] >= F.FLOP).sum()), int((w.ppr[v] <= -F.FLOP).sum()), float(w.ppr[v].sum())] for k, v in e.items()}
    return out


def rng(x, a=.05): x = np.asarray(x, float); h = student.ppf(1 - a / 2, len(x) - 1) * x.std(ddof=1) / len(x) ** .5; return x.mean() - h, x.mean() + h


def grade(w, calls):
    """the three rules on one pair of records"""
    a, b = [corr(w, y, c) for y, c in calls[0].items()], [corr(w, y, c) for y, c in calls[1].items()]; L = lists(w, calls[1]); sh = lambda v, k: v[k] / v[0] if v[0] else 0.0
    up, down = [sh(v["target"], 1) - sh(v["avoid"], 1) for v in L.values()], [sh(v["avoid"], 2) - sh(v["target"], 2) for v in L.values()]
    R = {"1": rng(a)[0] > 0 and sum(x > 0 for x in a) >= NEED, "2": rng(b)[0] > 0 and sum(x > 0 for x in b) >= NEED_WF, "3": rng(up)[0] > 0 and rng(down)[0] > 0}; return dict(a=a, b=b, L=L, up=up, down=down, R=R)


def told(say, name, g):
    f = lambda x: f"{np.mean(x):+.3f} [95% {rng(x)[0]:+.3f}, {rng(x)[1]:+.3f}], right way in {sum(v > 0 for v in x)} of {len(x)}"; T = {k: np.sum([v[k] for v in g["L"].values()], axis=0) for k in ("target", "avoid", "all")}
    say(f"  {name}\n    each season from all the others: {f(g['a'])} | from earlier seasons only: {f(g['b'])}"); say("    lists, earlier seasons only: " + " | ".join(f"{k} {int(v[0])} men, beat by 2+ {v[1] / v[0]:.1%} ({int(v[1])}), busts {v[2] / v[0]:.1%} ({int(v[2])}), {v[3] / v[0]:+.2f} a week" for k, v in T.items()))


def load(which="mended"):
    rows, tot = pickle.load(open(f"{Q.LAB}/cache/rows_{which}.pkl", "rb"))
    if "starter" not in rows[0]: F.mark_starters(rows, tot)
    Q.build(rows); return F.usable(rows)


def ix(w, names): return [w.names.index(s) for s in names]


def run(ok, say):
    w = World(ok); say(stamp(__file__)); say(f"J169. {len(ok)} player seasons, picks 1-200, 2012-2026, results Weeks 1-15; {len(POOL)} signals rebuilt; correlation of the call with the result against the price, by season")
    say("\nTHE SAME SIGNALS EVERY SEASON (chosen with every season in view: flattered)")
    for name, sig in (("the guide's eleven", ELEVEN), ("the guide's ten, without the experts", [s for s in ELEVEN if s != "expert"])): told(say, name, grade(w, fixed(w, ix(w, sig))))
    V = {}
    for arm, (can, most) in ARMS.items():
        can = ix(w, can); say(f"\n{arm.upper()}: {most} of {len(can)} signals"); _, S, r, d = w.pick(ALL, can, most); told(say, f"picked on all 15 seasons, then graded on them (flattered): {', '.join(w.names[j] for j in S)}; ridge {r}, {'by position and range' if d else 'one weight each'}", grade(w, fixed(w, S, r, d)))
        calls, got = nested(w, can, most); g = grade(w, calls); told(say, "PICKED AGAIN WITHOUT THE SEASON", g); told(say, "no picking: every signal, the guide's settings", grade(w, fixed(w, can)))
        say("    by season, from the others: " + " ".join(f"{y} {x:+.2f}" for y, x in zip(ALL, g["a"]))); say("    by season, from earlier ones: " + " ".join(f"{y} {x:+.2f}" for y, x in zip(RECORD, g["b"])))
        slope = [np.polyfit(np.concatenate([c[y] for y in c]), np.concatenate([w.ppr[w.season == y] for y in c]), 1)[0] for c in calls]; say(f"    a call of 1 point was worth {slope[0]:.2f} (from the others), {slope[1]:.2f} (from earlier ones); 1 is the right size")
        for k, n in ((0, "of 15, from the others"), (1, "of 11, from earlier ones")): cnt = {s: sum(s in v[0] for v in got[k].values()) for s in w.names}; say(f"    picked in how many {n}: " + ", ".join(f"{s}{'*' if s in ELEVEN else ''} {c}" for s, c in sorted(cnt.items(), key=lambda x: -x[1]) if c >= 3) + "   (* in the guide)")
        say(f"    settings picked, from the others: " + ", ".join(f"{r} {'by position' if d else 'one weight'} {sum((v[1], v[2]) == (r, d) for v in got[0].values())}" for r in RIDGES for d in DEPART)); V[arm] = g["R"]
        say(f"    Targets beat by 2+ more often than Avoids, points by season: {100 * np.mean(g['up']):+.1f} [95% {100 * rng(g['up'])[0]:+.1f}, {100 * rng(g['up'])[1]:+.1f}]; Avoids bust more often: {100 * np.mean(g['down']):+.1f} [95% {100 * rng(g['down'])[0]:+.1f}, {100 * rng(g['down'])[1]:+.1f}]")
    say("\nTHE RULES")
    for arm, R in V.items(): say(f"  {arm}: " + ", ".join(f"rule {k} {'holds' if v else 'FAILS'}" for k, v in R.items()) + f" -> {'THE PICKS HOLD' if all(R.values()) else 'NOT SHOWN' if R['1'] and R['2'] else 'THE PICKS DO NOT HOLD'}")
    return V


# ---- made-up results
def dealt(ok, seed, plant=0.0, many=6):
    """every man's results given to another of his season, position and range; plant: points a week a standard deviation of each of `many` signals put in"""
    g = np.random.default_rng(seed); out = [dict(r) for r in ok]
    for q in F.swap_groups(out): v = [(r["vs_price_ppr"], r["vs_price_half"]) for r in q]; o = g.permutation(len(q)); [r.update(vs_price_ppr=v[i][0], vs_price_half=v[i][1]) for r, i in zip(q, o)]
    names = []
    if plant:
        names = list(g.choice([s for s in POOL if s not in EXPERTS], many, replace=False))
        for s in names:
            for p in POS:
                t = [r for r in out if r["pos"] == p and r["pool"][s] is not None]
                if len(t) < 60: continue
                x = np.array([r["pool"][s] for r in t]); L = np.log([r["adp"] for r in t]); b, a = np.polyfit(L, x, 1); e = x - a - b * L; z = np.clip(e / (e.std() + 1e-9), -3, 3)
                for r, v in zip(t, z): r["vs_price_ppr"] += plant * v; r["vs_price_half"] += plant * v
    return out, names


def one(job):
    seed, plant = job; q, names = dealt(OK, seed, plant); w = World(q); can, most = ARMS["without them, as in 2027"]; can = ix(w, can); _, S, r, d = w.pick(ALL, can, most); flat = grade(w, fixed(w, S, r, d)); g = grade(w, nested(w, can, most)[0])
    true = np.mean([corr(w, y, w.call([s for s in ALL if s != y], y, ix(w, names))) for y in ALL]) if names else 0.0; return dict(flat=np.mean(flat["a"]), flat_wf=np.mean(flat["b"]), a=np.mean(g["a"]), b=np.mean(g["b"]), R=g["R"], found=len(set(names) & {w.names[j] for j in S}), true=float(true))


def take(ok): global OK; OK = ok


def many(ok, n, plant, start=0):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3, initializer=take, initargs=(ok,)) as ex: r = list(ex.map(one, [(start + i, plant) for i in range(n)]))
    m = lambda k: f"{np.mean([x[k] for x in r]):+.3f} (spread {np.std([x[k] for x in r]):.3f})"; print(f"plant {plant}, {n} made-up histories: picked on every season and graded on them {m('flat')}, from earlier ones {m('flat_wf')} | picked again without the season {m('a')}, from earlier ones {m('b')} | with the planted signals known {m('true')}"
          f" | rules 1, 2, 3 and all hold in {sum(x['R']['1'] for x in r)}, {sum(x['R']['2'] for x in r)}, {sum(x['R']['3'] for x in r)}, {sum(all(x['R'].values()) for x in r)} | planted signals found with every season in view: {np.mean([x['found'] for x in r]):.1f} of 6", flush=True)


def selftest():
    n = 0
    def check(c, what):
        nonlocal n; n += 1; print("ok  " if c else "BAD ", what, flush=True); assert c, what
    old = load("as_fitted"); w = World(old); e = ix(w, ELEVEN); fit = [y for y in ALL if y < 2026]; lo = [corr(w, y, w.call([s for s in fit if s != y], y, e)) for y in fit]; wf = [corr(w, y, w.call([s for s in fit if s < y], y, e)) for y in fit if y >= 2016]; t26 = corr(w, 2026, w.call(fit, 2026, e))
    check((round(np.mean(lo), 3), sum(x > 0 for x in lo), round(np.mean(wf), 3), sum(x > 0 for x in wf)) == (.175, 14, .174, 10), f"the guide's own record comes back from its rows: {np.mean(lo):.3f}, {np.mean(wf):.3f}")
    F.set_calls(old, [2026], lambda y: [r for r in old if r["season"] < y], "theirs"); own = F.season_corr([r for r in old if r["season"] == 2026], "theirs", "vs_price_ppr"); check(abs(t26 - own) < 1e-3 and abs(t26 - .076) < .015, f"2026 by the guide's own code on the same rows: {own:.3f}, here {t26:.3f} (on file .076: 2026's stats were corrected after that fit, as the two-point run found)")
    ok = load(); w = World(ok); m = P.fit([r for r in ok if r["season"] < 2026]); a = np.array([P.predict(r, m)[0] for r in ok if r["season"] == 2026]); b = w.call(fit, 2026, ix(w, ELEVEN)); check(np.abs(a - b).max() < .002, f"the fast solver is the guide's fit: largest gap {np.abs(a - b).max():.5f} points on {len(a)} men")
    L = lists(w, {2026: b}); q = [dict(r, k=c) for r, c in zip([r for r in ok if r["season"] == 2026], b)]; G = F.grade_lists(q, "k", F.fit_odds([dict(r, k=0.01 * i % 1) for i, r in enumerate(ok) if r["season"] < 2026], "k")); check([L[2026][s][j] for s in ("target", "avoid") for j in (0, 1, 2)] == [G[s + "_early"][j] + G[s + "_mid"][j] for s in ("target", "avoid") for j in (2, 3, 4)], "the lists are the guide's (grade_lists), men, beats and busts")
    for s in POOL: c = w.call(fit, 2026, [w.names.index(s)]) if s not in () else None; check(np.ptp(c) > 1e-6, f"{s}: changes the 2026 calls by itself") if s == POOL[0] or np.ptp(c) <= 1e-6 else None
    check(all(np.ptp(w.call(fit, 2026, [j])) > 1e-6 for j in range(len(POOL))), f"each of the {len(POOL)} signals alone changes the 2026 calls")
    q, names = dealt(ok, 5, .9); v = World(q); can, most = ARMS["without them, as in 2027"]; can = ix(v, can); S, path = v.grow(ALL[:8], can, 4, 1000, True)      # made-up results from here on
    def slow(sig): return np.mean([corr(v, y, v.call([s for s in ALL[:8] if s != y], y, sig)) for y in ALL[:8]])
    check(abs(slow(S) - path[-1]) < 1e-6 and S[3] == max((j for j in can if j not in S[:3]), key=lambda j: slow(S[:3] + [j])), "the quick search finds what trying every signal one by one finds")
    _, T, r, d = v.pick(ALL, can, most); check(len(set(names) & {v.names[j] for j in T}) >= 4, f"planted signals are found: {len(set(names) & {v.names[j] for j in T})} of 6")
    g = np.random.default_rng(3); hide = lambda f: World([dict(x, vs_price_ppr=float(g.normal() * 6), vs_price_half=float(g.normal() * 6)) if f(x["season"]) else x for x in q])
    c0, p0 = nested(v, can, most, loso=(2019,), wf=(2019,)); c1, p1 = nested(hide(lambda y: y == 2019), can, most, loso=(2019,), wf=()); c2, p2 = nested(hide(lambda y: y >= 2019), can, most, loso=(), wf=(2019,))
    check(p0[0] == p1[0] and np.array_equal(c0[0][2019], c1[0][2019]), "2019's results replaced by noise: its signals and calls from the other seasons don't move"); check(p0[1] == p2[1] and np.array_equal(c0[1][2019], c2[1][2019]), "results from 2019 on replaced by noise: its signals and calls from earlier seasons don't move")
    c3, p3 = nested(hide(lambda y: y == 2018), can, most, loso=(2019,), wf=(2019,)); check(not np.array_equal(c0[0][2019], c3[0][2019]) and not np.array_equal(c0[1][2019], c3[1][2019]), "a training season's results do move them")
    made = []; V = run(q, lambda s: made.append(s)); check(set(V) == set(ARMS) and sum("->" in s for s in made) == 2, "the whole run goes through on made-up results"); print(f"self-test: {n} passed")


def main():
    if "--selftest" in sys.argv: return selftest()
    ok = load()
    for k in ("--luck", "--power"):
        if k in sys.argv: n = int(sys.argv[-1]); return many(ok, n, 0.0) if k == "--luck" else [many(ok, n, p, 100) for p in (.25, .4)]
    if "--run" in sys.argv:
        f = open(os.path.join(HERE, "out", "lab.txt"), "x")      # runs once: a file that is there stops it
        def say(s=""): print(s, flush=True); f.write(s + "\n"); f.flush()
        run(ok, say); f.close()


if __name__ == "__main__": main()
