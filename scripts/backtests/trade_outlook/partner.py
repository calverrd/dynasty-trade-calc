"""J78. Which partner? Does the page's fit score, or the Finder's own ideas, point to the teams whose trades helped me most? PLAN6.md has the rule. Same leagues, trades and results as J74 (whole.py)
  node partner.mjs TRADE_LAB                                    -> the page's fit scores
  python mix.py adds RAW TRADE_LAB [--shuffle]                  -> our readings (J77's; a real run needs the real ones first)
  python partner.py RAW TRADE_LAB [--shuffle] [--procs N]       -> a real run, once, writes out/partner.txt, out/partner.json, and stops if they're there"""
import json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import rankdata

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mix as X  # noqa: E402

H, J, M, YEARS = X.H, X.J, X.M, X.YEARS
TOP = 5; LEAST = 8      # N276. A partner is judged by the five trades with them the Finder's score likes best; a team counts if eight partners or more have five
READS = dict(fit="the page's fit score", idea="the Finder's own score of its five best ideas there", ours="what those five add to my lineup by our reading"); out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
def rank(a, b): a, b = rankdata(a), rankdata(b); return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else 0.


def best(raw, k=TOP):
    """{partner: his k best trades by the Finder's score}, only trades its need gate lets through and only partners with k of them"""
    by = {}
    for i, r in enumerate(raw):
        if not r[5]: by.setdefault(r[0], []).append(i)
    return {o: sorted(v, key=lambda i: -raw[i][3])[:k] for o, v in by.items() if len(v) >= k}


def grade(t, fit, add, gain):
    """one team: how each read orders its partners against what their five trades did for me. gain(partner, sent, got) -> mine, the partner's, %"""
    b = best(t["raw"]); o = sorted(b)
    if len(o) < LEAST: return None
    g = np.array([np.mean([gain(q, *t["raw"][i][1:3]) for i in b[q]], axis=0) for q in o]); z = dict(fit=[fit[q] for q in o], idea=[np.mean([t["raw"][i][3] for i in b[q]]) for q in o], ours=[np.mean([add[i] for i in b[q]]) for q in o]); third = max(1, len(o) // 3)
    return dict(rank={k: rank(v, g[:, 0]) for k, v in z.items()}, them={k: rank(v, g[:, 1]) for k, v in z.items()}, top={k: float(g[np.argsort(-np.array(v), kind="stable")[:third], 0].mean() - g[:, 0].mean()) for k, v in z.items()}, all=float(g[:, 0].mean()), n=len(o))


def one(a):
    raw, lab, k, shuffle = a; l, d, _, m = H.expected(k, raw, lab, shuffle); W = M.Weekly(J.Seasons(raw), l); pn = np.array([J.POS.index(p) for p in d.pos], np.int32); who = H.dealt(d, m, shuffle); res = []
    for f in X.files(lab, k):
        L, F, A, T = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds", "adds", "fit")); y = L["yr"]; row, teams, free, val = H.league(L, F); pos = pn[row]; memo = {}
        def real(t):
            q = tuple(sorted(t))
            if q not in memo: p = [W.points([(who(row[i], int(z > y)), int(pos[i])) for i in t], z) for z in (y, y + 1, y + 2)]; memo[q] = np.array([p[0], p[1] + p[2]])
            return memo[q]
        for t, fit, ad in zip(F["teams"], T, A["teams"]):
            me, h = t["me"], H.KIND[t["kind"]]; j = J.HOR.index(h)
            r = grade(t, fit, ad["s" if shuffle else "r"], lambda o, a_, b_: X.both(real, F, teams, free, val, j, me, o, a_, b_)[:2])
            if r: res.append(dict(r, k=k, y=y, h=h))
    return res


def judge(R, h):
    Q = [r for r in R if r["h"] == h]; ks = sorted({r["k"] for r in Q}); main = [k for k in ks if J.LG[k]["teams"] < 20]; ys = sorted({r["y"] for r in Q}); say(f"\n{H.NAME[h]}: {len(Q)} teams, {np.mean([r['n'] for r in Q if r['k'] in main]):.1f} partners each (12 teams); a partner's five trades did {np.mean([r['all'] for r in Q if r['k'] in main]):+.2f}% for me on average")
    def by(what, q, K=None): return [float(np.mean([np.mean([r[what][q] for r in Q if r["y"] == y and r["k"] == k]) for k in (K or main)])) for y in ys]
    o = {}
    for q, name in READS.items():
        v = by("rank", q); m, lo, hi = H.stat(v, X.T975 if q == "ours" else H.T90); kd = {k: float(np.mean(by("rank", q, [k]))) for k in ks}; rule = {"low end above 0": lo > 0, "7 of 9": H.up(v) >= 7, "2021-2023": np.mean(v[-3:]) >= 0, "every 12-team type": min(kd[k] for k in main) >= 0}; them = {n: float(np.mean(by("them", n))) for n in (q, "fit")}
        if q == "ours": rule["not at the partner's cost"] = them[q] >= min(0., them["fit"])
        ok = all(rule.values()); t = by("top", q)
        say(f"  {name}: order against what they did {m:+.3f} [{lo:+.3f}, {hi:+.3f}] ({97.5 if q == "ours" else 95}% each way), {H.up(v)} of {len(ys)}; " + ", ".join(f"{k} {x:+.3f}" for k, x in kd.items()) + f"; against the partner's own gain {them[q]:+.3f}; the top third of partners over all {H.fmt(t)} points of %  => " + ("PASSES" if ok else "FAILS on " + ", ".join(n for n, x in rule.items() if not x))); o[q] = dict(passes=bool(ok), rank=v, top=t, by_type=kd)
    for q in ("idea", "ours"):
        v = [a - b for a, b in zip(o[q]["rank"], o["fit"]["rank"])]; m, lo, hi = H.stat(v, X.T975 if q == "ours" else H.T90); ok = o[q]["passes"] and lo > 0 and H.up(v) >= 7; say(f"  {READS[q]}, over the fit score: {m:+.3f} [{lo:+.3f}, {hi:+.3f}], {H.up(v)} of {len(ys)}  => " + ("PASSES" if ok else "FAILS")); o[q + " over fit"] = dict(passes=bool(ok), lead=v)
    return o


def main(raw, lab, shuffle, procs):
    git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip(); t0 = time.time()
    if not shuffle and git("status", "--porcelain", "--", *[os.path.join(HERE, f) for f in ("PLAN6.md", "partner.py", "partner.mjs", "mix.py", "whole.py", "team.py", "lineup.c", "leagues.py", "finder.mjs", "lab.py", "pageval.py")]): sys.exit("the plan and the code must be committed before a real run")
    if not shuffle and os.path.exists(os.path.join(HERE, "out", "partner.json")): sys.exit("out/partner.json is there: this was run")
    with ProcessPoolExecutor(procs) as ex: R = [r for q in ex.map(one, [(raw, lab, k, shuffle) for k in J.LG]) for r in q]
    say(f"stamp: partner.py, commit {git('log', '-1', '--format=%h at %cI')}; " + ("SHUFFLED RESULTS" if shuffle else "real results") + f"; {len(R)} of 432 teams, summers {min(r['y'] for r in R)}-{max(r['y'] for r in R)}, results through 2025"); assert len(R) > 400
    o = {h: judge(R, h) for h in J.HOR}
    if not shuffle: open(os.path.join(HERE, "out", "partner.txt"), "w").write("\n".join(out_) + "\n"); json.dump(o, open(os.path.join(HERE, "out", "partner.json"), "w"))
    print(f"\n{time.time() - t0:.0f} seconds")


if __name__ == "__main__":
    a = sys.argv[1:]; p = 4
    if "--procs" in a: i = a.index("--procs"); p = int(a[i + 1]); del a[i:i + 2]
    s = "--shuffle" in a; a = [x for x in a if x != "--shuffle"]
    if len(a) != 2 or any(x.startswith("-") for x in a): sys.exit(__doc__)
    main(*a, s, p)
