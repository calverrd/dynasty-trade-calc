"""J77. The page's own Finder with our reading of the lineup added to its score: does its list get better? PLAN5.md has the rule. Same leagues, trades and results as J74 (whole.py)
  python mix.py adds RAW TRADE_LAB [--shuffle] [--procs N]            -> TRADE_LAB/adds/NAME.json: what each of the page's trades adds to my lineup by our reading, % (s: read from shuffled results, r: from real ones)
  finder_add.mjs                                                       -> TRADE_LAB/added/NAME.json: the page's lists with that added
  python mix.py odds RAW TRADE_LAB                                    -> TRADE_LAB/odds/NAME.json: each young man's 2.0 odds that summer, from fits that never saw his class
  finder_add.mjs, runs closest and hit                                 -> the page's lists with its other two kinds of goal
  python mix.py score RAW TRADE_LAB RUN[,RUN] [--shuffle] [--procs N]  -> the lists graded (s2 or r2 by the first rule, "closest,hit" by the second)
The real run is one command, once: score ... r2,closest,hit. It writes out/mix.txt and out/mix.json, and stops if they're there. Every league needs its guard run first (finder_add.mjs, run s0: with nothing added, today's list)"""
import json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import whole as H  # noqa: E402
from pageval import edge  # noqa: E402

J, M, YEARS = H.J, H.M, H.YEARS; HEAD = dict(QB=20, RB=14, WR=14, TE=12)      # the 2.0 pages' own marks (data/rookies-beta.json, pos.*.head)
T975 = 2.306; WORTH = 2 / 3      # N275. Student's t, 8 degrees of freedom, one-sided 97.5%: a second look at the same leagues, and the goal the Finder opens on; the share of today's edge at the market two summers later a rebuilder's list has to keep
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def files(lab, k): return sorted(f for f in os.listdir(f"{lab}/finds") if f[0] == k and f.endswith(".json"))


def adds(a):
    """our reading of every trade the page's need gate keeps, % of my lineup: this season's market values for a contender, the league points the dynasty price at his position has led to in seasons two and three for a rebuilder (no summer within two years in the fit)"""
    raw, lab, k, shuffle = a; l, d, E, _ = H.expected(k, raw, lab, shuffle); sl = M.spots(l); pn = np.array([J.POS.index(p) for p in d.pos], np.int32); os.makedirs(f"{lab}/adds", exist_ok=True); n = 0; say_ = {h: [] for h in J.HOR}
    for f in files(lab, k):
        L, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds")); row, teams, free, val = H.league(L, F); e = E[(L["yr"], "price")][row]; to = f"{lab}/adds/{f}"; A = json.load(open(to)) if os.path.exists(to) else dict(teams=[{} for _ in F["teams"]])
        for t, q in zip(F["teams"], A["teams"]):
            j = J.HOR.index(H.KIND[t["kind"]]); g = 100 * M.many([tuple(r[:3]) for r in t["raw"]], t["me"], teams, pn[row], e, val, free, sl, 0.)[:, j] / M.expect(teams[t["me"]], e[:, j], pn[row], sl); q["s" if shuffle else "r"] = [None if r[5] else round(float(x), 3) for r, x in zip(t["raw"], g)]; n += len(g)
            o, sc, ok = (np.array([r[c] for r in t["raw"]], float) for c in (0, 3, 5))
            for z in np.unique(o):
                i = np.where((o == z) & (ok == 0))[0]
                if len(i) >= 150: i = i[np.argsort(-sc[i], kind="stable")[:150]]; say_[J.HOR[j]].append(sc[i].std() / g[i].std())
        json.dump(A, open(to, "w"))
    return n, say_


def odds(a):
    """2.0 odds of a season at the mark, %: a rookie's from Prospects 2.0 (draft day), a second- or third-year man's from Rookies 2.0 at the end of his rookie season. The two pages' own marks. Classes through 2023; every man's from fits without his class"""
    raw, lab, k = a; d = J.table(raw, lab); HERE_ = os.path.join(HERE, ".."); o = pd.read_csv(os.path.join(HERE_, "prospects_v3", "live_on_b2s.csv")); o = o[(o.yr <= 2023) & o.pick.notna()]; O = {(0, p, int(y), int(n)): float(x) for p, y, n, x in zip(o.pos, o.yr, o.pick, o.p_head)}
    for p in J.POS: q = pd.read_csv(os.path.join(HERE_, "rookies_v2", f"{p.lower()}_ahead.csv")); assert q.yr.max() <= 2023; O.update({(1, p, int(y), int(n)): float(x) for y, n, x in zip(q.yr, q.pick, q[f"e_{HEAD[p]}"])})
    w = np.array([O.get((int(x > 0), p, int(y), int(n)), np.nan) if x in (0, 1, 2) and n == n and y == y else np.nan for x, p, y, n in zip(d.exp, d.pos, d.draft_year, d.draft_pick)]); os.makedirs(f"{lab}/odds", exist_ok=True); n = 0
    for f in files(lab, k): L = json.load(open(f"{lab}/leagues/{f}")); z = {i: round(w[L["row"][str(9000000 + i)]], 1) for i in range(len(L["row"])) if w[L["row"][str(9000000 + i)]] == w[L["row"][str(9000000 + i)]]}; json.dump(z, open(f"{lab}/odds/{f}", "w")); n += len(z)
    return n


def one(a):
    raw, lab, k, shuffle, runs = a; l, d, _, m = H.expected(k, raw, lab, shuffle); W = M.Weekly(J.Seasons(raw), l); pn = np.array([J.POS.index(p) for p in d.pos], np.int32); V2 = {(i, z): v for i, z, v in zip(d.id, d.yr, d.v)}; TOP = d.groupby("yr").v.max(); who = H.dealt(d, m, shuffle); res = []
    for f in files(lab, k):
        if not os.path.exists(f"{lab}/added/{f}"): continue
        L, F, X = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds", "added")); y = L["yr"]
        if not shuffle and not ("s0" in X or "r0" in X): raise ValueError(f"{f}: no guard run (finder_add.mjs, s0)")
        row, teams, free, val = H.league(L, F); pos = pn[row]
        def points(t): p = [W.points([(who(row[i], int(z > y)), int(pos[i])) for i in t], z) for z in (y, y + 1, y + 2)]; return p[0], p[1] + p[2]
        def later(a_, b_): return edge([V2.get((who(row[i], 1), y + 2), 0.) for i in b_], [V2.get((who(row[i], 1), y + 2), 0.) for i in a_], TOP[y + 2]) if y + 2 <= YEARS[-1] else 0.
        res += [dict(r, k=k, y=y) for r in grade(F, {q: X[q] for q in runs}, teams, free, val, points, later)]
    return res


def both(real, F, teams, free, val, j, me, o, a, b):
    """what a trade did to my team and to the partner's, %: mine by horizon, and his in his own (a team in between: the mean of the two)"""
    z = [100 * (real(M.settle(teams[q], s_, g_, len(teams[0]), val, free)) / real(teams[q]) - 1) for q, s_, g_ in ((me, a, b), (o, b, a))]
    return z[0][j], z[1][dict(contender=[0], rebuild=[1]).get(F["kinds"][o], [0, 1])].mean(), z[0][1 - j]


def grade(F, X, teams, free, val, points, later):
    """every list of the four teams, graded as J74 graded them: my gain in my horizon, the partner's in his, my other horizon, men got less sent, my edge at the market two summers on, how many trades, and my gain from as many of today's list"""
    memo = {}; res = []
    def real(t):
        q = tuple(sorted(t))
        if q not in memo: memo[q] = np.array(points(q))
        return memo[q]
    for n, t in enumerate(F["teams"]):
        me, h = t["me"], H.KIND[t["kind"]]; j = J.HOR.index(h); D = {"now": [(q["them"], tuple(q["send"]), tuple(q["get"])) for q in t["shown"]], **{q: [(o, tuple(a), tuple(b)) for o, a, b in v[n]] for q, v in X.items()}}
        def did(o, a, b): return [*both(real, F, teams, free, val, j, me, o, a, b), len(b) - len(a), later(a, b)]
        g = {i: did(*i) for v in D.values() for i in v}; res.append(dict(me=me, h=h, lists={q: ([float(x) for x in np.mean([g[i] for i in v], axis=0)] if v else [0.] * 5) + [len(v), float(np.mean([g[i][0] for i in (D["now"][:len(v)] or D["now"])]))] for q, v in D.items()}))
    return res


def judge(R, h, run):
    """PLAN5's rule for one horizon and one weight"""
    Q = [r for r in R if r["h"] == h]; ks = sorted({r["k"] for r in Q}); main = [k for k in ks if J.LG[k]["teams"] < 20]; ys = sorted({r["y"] for r in Q}); G = {}
    for r in Q:
        for q in ("now", run): G.setdefault((q, r["y"], r["k"]), []).append(r["lists"][q])
    G = {q: np.mean(v, axis=0) for q, v in G.items()}; g = lambda q, y, i=0, K=None: float(np.mean([G[(q, y, k)][i] for k in (K or main)])); av = lambda q, i: float(np.mean([g(q, z, i) for z in ys]))
    N = lambda z, i=0, K=None: g(run, z, i, K); lead = [N(z) - N(z, 6) for z in ys]; kd = {k: float(np.mean([N(z, 0, [k]) - N(z, 6, [k]) for z in ys])) for k in ks}; m2 = lambda q: float(np.mean([g(q, z, 4) for z in ys if z <= YEARS[-3]]))
    rule = {"1 low end above 0 (97.5%)": H.stat(lead, T975)[1] > 0, "2 better in 7 of 9": H.up(lead) >= 7, "3 2021-2023": np.mean(lead[-3:]) >= 0, "4 every league type": min(kd.values()) >= 0, "5 the partner": av(run, 1) >= min(0., av("now", 1))}
    if h == "long": rule["6 still worth it"] = m2(run) >= max(0., WORTH * m2("now"))
    line = lambda n, q: say(f"  {n}: my team {H.fmt([g(q, z) for z in ys])} summers up; the partner {av(q, 1):+.2f}; my other horizon {av(q, 2):+.2f}; men got less sent {av(q, 3):+.2f}; {av(q, 5):.1f} trades; the market two summers later (2015-2021) {m2(q):+.1f}%")
    say(f"\n{H.NAME[h]}, weight {run[1:]}: {len(Q)} teams"); line("today's Finder", "now"); line("with our reading added", run); m, lo, hi = H.stat(lead, T975)
    say(f"  added over as many from the top of today's: {m:+.2f} [{lo:+.2f}, {hi:+.2f}] (97.5% each way), {H.up(lead)} of {len(ys)} (" + ", ".join(f"{z} {x:+.2f}" for z, x in zip(ys, lead)) + f"); 2021-2023 {np.mean(lead[-3:]):+.2f}; " + "; ".join(f"league {k} {x:+.2f}" for k, x in kd.items()))
    ok = all(rule.values()); say("  => " + ("PASSES" if ok else "FAILS on " + ", ".join(q for q, v in rule.items() if not v))); return dict(passes=bool(ok), rule={q: bool(v) for q, v in rule.items()}, lead=lead, by_type=kd, today=[g("now", z) for z in ys], new=[N(z) for z in ys], partner=[av("now", 1), av(run, 1)], later=[m2("now"), m2(run)])


def versus(R, h, new, base, names, t):
    """PLAN5's second rule: one goal of the Finder against another for one kind of team, and its mirror: is it worse?"""
    Q = [r for r in R if r["h"] == h]; ks = sorted({r["k"] for r in Q}); main = [k for k in ks if J.LG[k]["teams"] < 20]; ys = sorted({r["y"] for r in Q}); G = {}
    for r in Q:
        for q in (new, base): G.setdefault((q, r["y"], r["k"]), []).append(r["lists"][q])
    G = {q: np.mean(v, axis=0) for q, v in G.items()}; g = lambda q, y, i=0, K=None: float(np.mean([G[(q, y, k)][i] for k in (K or main)])); lead = [g(new, z) - g(base, z) for z in ys]; kd = {k: float(np.mean([g(new, z, 0, [k]) - g(base, z, 0, [k]) for z in ys])) for k in ks}
    for q in (new, base): say(f"  {names[q]}: my team {H.fmt([g(q, z) for z in ys])} summers up; the partner {np.mean([g(q, z, 1) for z in ys]):+.2f}; my other horizon {np.mean([g(q, z, 2) for z in ys]):+.2f}; men got less sent {np.mean([g(q, z, 3) for z in ys]):+.2f}; {np.mean([g(q, z, 5) for z in ys]):.1f} trades; the market two summers later (2015-2021) {np.mean([g(q, z, 4) for z in ys if z <= YEARS[-3]]):+.1f}%")
    m, lo, hi = H.stat(lead, t); av = lambda q, i: float(np.mean([g(q, z, i) for z in ys])); m2 = lambda q: float(np.mean([g(q, z, 4) for z in ys if z <= YEARS[-3]]))
    rule = {"1 low end above 0": lo > 0, "2 better in 7 of 9": H.up(lead) >= 7, "3 2021-2023": np.mean(lead[-3:]) >= 0, "4 every 12-team type": min(kd[k] for k in main) >= 0, "5 the partner": av(new, 1) >= min(0., av(base, 1))}
    if h == "long": rule["6 still worth it"] = m2(new) >= max(0., WORTH * m2(base))
    worse = bool(hi < 0 and H.up([-x for x in lead]) >= 7)
    say(f"  {names[new]} over {names[base]}: {m:+.2f} [{lo:+.2f}, {hi:+.2f}] ({97.5 if t == T975 else 95}% each way), {H.up(lead)} of {len(ys)} (" + ", ".join(f"{z} {x:+.2f}" for z, x in zip(ys, lead)) + f"); 2021-2023 {np.mean(lead[-3:]):+.2f}; " + "; ".join(f"league {k} {x:+.2f}" for k, x in kd.items()))
    ok = all(rule.values()); say("  => " + ("PASSES" if ok else "FAILS on " + ", ".join(q for q, v in rule.items() if not v)) + ("; and it does WORSE" if worse else "")); return dict(passes=bool(ok), worse=worse, rule={q: bool(v) for q, v in rule.items()}, lead=lead, by_type=kd, partner=[av(base, 1), av(new, 1)], later=[m2(base), m2(new)])


def main(what, raw, lab, runs, shuffle, procs):
    git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip(); t0 = time.time()
    if not shuffle and what != "odds" and git("status", "--porcelain", "--", *[os.path.join(HERE, f) for f in ("PLAN5.md", "mix.py", "finder_add.mjs", "whole.py", "team.py", "lineup.c", "leagues.py", "finder.mjs", "lab.py", "pageval.py", "../../../index.html")]): sys.exit("the plan and the code must be committed before a real run")
    if what == "score" and not shuffle:
        if runs != ["r2", "closest", "hit"]: sys.exit("a real run is r2,closest,hit, all at once and once")
        if os.path.exists(os.path.join(HERE, "out", "mix.json")): sys.exit("out/mix.json is there: this was run")
    with ProcessPoolExecutor(procs) as ex:
        if what == "adds":
            q = list(ex.map(adds, [(raw, lab, k, shuffle) for k in J.LG])); print(f"{sum(n for n, _ in q)} trades read, {time.time() - t0:.0f} seconds")
            print("equal say among a partner's 150 best by the page's score (its spread over our reading's), the middle partner by league type: " + "; ".join(f"{H.NAME[h]} " + ", ".join(f"{k} {np.median(x[h]):.1f}" for k, (_, x) in zip(J.LG, q)) for h in J.HOR)); return
        if what == "odds": print(f"{sum(ex.map(odds, [(raw, lab, k) for k in J.LG]))} odds"); return
        R = [r for q in ex.map(one, [(raw, lab, k, shuffle, runs) for k in J.LG]) for r in q]
    n = len(R) // 4; assert n == 108 or shuffle, f"{n} leagues of 108"; assert all(any(r["lists"][q] != r["lists"]["now"] for r in R) for q in runs if q[1:] != "0"), "a run that changes nothing"
    say(f"stamp: mix.py, commit {git('log', '-1', '--format=%h at %cI')}; " + ("SHUFFLED RESULTS" if shuffle else "real results") + f"; {n} leagues of {', '.join(sorted({r['k'] for r in R}))}, summers {min(r['y'] for r in R)}-{max(r['y'] for r in R)}, results through 2025")
    o = {q: {h: judge(R, h, q) for h in J.HOR} for q in runs if q[0] in "sr"}
    if "closest" in runs:
        say("\nTHE FINDER'S GOALS"); N = dict(now="the goal that fits the team", closest="Closest Value Swaps", hit="Chance at a Hit, on the 2.0 odds")
        for h in J.HOR: say(f"\n{H.NAME[h]}"); o[f"fits/{h}"] = versus(R, h, "now", "closest", dict(N, now="Rebuild" if h == "long" else "Win now"), T975); o[f"hit/{h}"] = versus(R, h, "hit", "closest", N, H.T90) if "hit" in runs else None
    if not shuffle:      # the same leagues and today's own lists, so today's averages have to be J74's
        w = json.load(open(os.path.join(HERE, "out", "whole.json")))["lists"]; as_before = all(np.allclose(v[h]["today"], w[h]["today"]) for q, v in o.items() if q[0] == "r" and "/" not in q for h in J.HOR); say("\ntoday's own averages are J74's" if as_before else "\nTODAY'S LIST ISN'T J74's: nothing above counts until that is explained")
        open(os.path.join(HERE, "out", "mix.txt"), "w").write("\n".join(out_) + "\n"); json.dump(o, open(os.path.join(HERE, "out", "mix.json"), "w")); assert as_before, "today's list isn't J74's"      # the files first: a result that was seen is a run that was made
    print(f"\n{time.time() - t0:.0f} seconds")


if __name__ == "__main__":
    a = sys.argv[1:]; p = 4
    if "--procs" in a: i = a.index("--procs"); p = int(a[i + 1]); del a[i:i + 2]
    s = "--shuffle" in a; a = [x for x in a if x != "--shuffle"]
    if len(a) != dict(adds=3, odds=3, score=4).get(a[0] if a else "", 0) or any(x.startswith("-") for x in a) or (a[0] == "score" and any(q not in ("closest", "hit") and q[0] != ("s" if s else "r") for q in a[3].split(","))): sys.exit(__doc__)
    main(*a[:3], a[3].split(",") if len(a) > 3 else [], s, p)
