"""J109. Prospects 2.0's running backs with the eleven drafted fullbacks out of the sample. PLAN.md has the rule, filed first.
  python lab.py --counts | --selftest | (nothing: the real run, once; stops if it has been run or if a file isn't committed)
Everything but the sample is J108's: the tab's own code, the right Combine flags, the same marks, seeds and slack."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "forty_flag")); ARGS, sys.argv = sys.argv[1:], sys.argv[:1]
import numpy as np, lab as J      # forty_flag/lab.py
FB = [("Owen Marecic", 2011), ("Anthony Sherman", 2011), ("Shaun Chapas", 2011), ("Shane Bannon", 2011), ("Stanley Havili", 2011), ("Bradie Ewing", 2012), ("Kyle Juszczyk", 2013), ("Tommy Bohanon", 2013), ("Kiero Small", 2014), ("Nick Bawden", 2018), ("Chandler Cox", 2019)]      # FB in the Combine file or in the league's player file
M, h = J.MARKS, J.MARKS.index(J.HEAD); L = J.L; out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def load(): D = J.load().assign(X=lambda d: d.X1); D["fb"] = [(n, y) in FB for n, y in zip(D.n, D.yr)]; assert D.fb.sum() == len(FB); return D[(D.yr >= J.FIRST)].reset_index(drop=True)
def odds(T, Q): ok = [k for k in M if T.best_two.ge(k - 1e-9).any()]; o = np.zeros((len(Q), len(M))); o[:, :len(ok)] = L.odds("RB", T, Q, "two", ok); return o
def score(D, drop):
    P = np.full((len(D), len(M)), np.nan); F = P.copy(); keep = ~(D.fb.values & drop)
    for y in range(J.FIRST, J.LAST + 1):
        q = (D.yr == y).values; P[q] = odds(D[~q & keep & (D.yr <= J.LAST).values], D[q])
        if y >= J.FORWARD: F[q] = odds(D[(D.yr < y).values & keep], D[q])
    return P, F


def grade(D):
    a, b = score(D, False), score(D, True); Y = np.stack([(D.best_two.values >= k - 1e-9) * 1. for k in M], 1); yr = D.yr.values; g = (yr <= J.LAST) & ~D.fb.values; fw = g & (yr >= J.FORWARD); la, lb = J.loss(Y, a[0]), J.loss(Y, b[0]); d = lb - la; f = J.loss(Y, b[1]) - J.loss(Y, a[1])
    C = np.arange(J.FIRST, J.LAST + 1); s = np.array([d[g & (yr == y)].mean(1).sum() for y in C]); n = np.array([(g & (yr == y)).sum() for y in C]); w = np.random.default_rng(7).multinomial(len(C), np.ones(len(C)) / len(C), J.DRAWS); q = (w @ s) / (w @ n); d3 = g & (D.pick.values > 105)
    return dict(n=int(g.sum()), with_=float(la[g].mean()), with_head=float(la[g, h].mean()), all=float(d[g].mean()), lo=float(np.percentile(q, 5)), hi=float(np.percentile(q, 95)), head=float(d[g, h].mean()), classes=int((s < 0).sum()), of=len(C), forward=float(f[fw].mean()), day3=float(d[d3].mean()), said=[float(p[0][d3].sum(0)[M.index(8)]) for p in (a, b)], did=int(Y[d3, M.index(8)].sum())), a, b
verdict = lambda r: "FULLBACKS OUT" if r["all"] <= J.SLACK and r["head"] <= J.SLACK else "LEAVE THEM IN"


def main():
    D = load(); say(f"J109. Running backs drafted {J.FIRST}-{J.LAST}: {int((D.yr <= J.LAST).sum())}, {int(D.fb.sum())} of them fullbacks, all on Day 3 ({int(((D.yr <= J.LAST) & (D.pick > 105)).sum())} there).")
    if ARGS and ARGS[0] == "--counts": return
    if ARGS:
        g = np.random.default_rng(5); T = D.copy(); lp = np.stack(D.X)[:, 0]; base = np.clip(9 - 3 * (lp - 4) + g.normal(0, 4, len(D)), 0, 30)
        T["best_two"] = np.where(D.fb, 0, base); r, *_ = grade(T); print("fullbacks at nought:", {k: v for k, v in r.items() if k in ("all", "head", "classes")}); assert r["all"] < 0 and verdict(r) == "FULLBACKS OUT"
        T["best_two"] = np.where(D.fb, base, np.where(D.pick > 105, 0, base)); T.loc[(D.pick > 105) & ~D.fb & (g.random(len(D)) < .3), "best_two"] = 9; r, *_ = grade(T); print("fullbacks the best late backs there are:", {k: v for k, v in r.items() if k in ("all", "head", "classes")}); z = r["all"]
        T["fb"] = False; r, *_ = grade(T); assert r["all"] == 0 == r["head"] and z != 0; print("nobody out, no change; self-test passes"); return
    for f in ("lab.py", "PLAN.md"):
        if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
    if os.path.exists(f"{HERE}/out/lab.json"): sys.exit("this has been run: out/lab.json is there")
    assert not D.best_two[D.yr > J.LAST].notna().any(), "a held-back class has a result"
    r, a, b = grade(D); r["verdict"] = verdict(r); say(f"\nGraded on the other {r['n']}, each class held out, best two seasons of Years 1-3. Log loss with the fullbacks in the sample {r['with_']:.4f} over every mark, {r['with_head']:.4f} at 14+. Without them less with them (below 0 is better):")
    say(f"  every mark {r['all']:+.4f} [{r['lo']:+.4f}, {r['hi']:+.4f}], better in {r['classes']} of {r['of']} classes | 14+ {r['head']:+.4f} | Day 3 backs, every mark {r['day3']:+.4f} | forward 2016-2023 {r['forward']:+.4f}\n  Day 3 backs at 8+: {r['did']} did; said {r['said'][0]:.1f} with the fullbacks in, {r['said'][1]:.1f} without\n  -> {r['verdict']}")
    N = D.yr > J.LAST; T = D[D.yr <= J.LAST]; p, q = [100 * odds(t, D[N])[:, h] for t in (T, T[~T.fb])]; say(f"  2024-2027, odds only: {int(N.sum())} backs, 14+ moves by {np.abs(q - p).max():.1f} points at most, {np.mean(q - p):+.1f} on average")
    os.makedirs(f"{HERE}/out", exist_ok=True); json.dump(r, open(f"{HERE}/out/lab.json", "w"), indent=1); open(f"{HERE}/out/lab.txt", "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
