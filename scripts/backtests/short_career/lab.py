"""J107. Prospects 2.0's receiver input "short college career": the site's count of college seasons against the right one. PLAN.md has the rule, filed first.
  python lab.py --counts      who changes; no result is read
  python lab.py --selftest    the grader on made-up results
  python lab.py               the real run, once: out/lab.txt, out/lab.json; stops if they are there or if the plan or this file isn't committed
The tab's own code fits everything (prospects_v3/live_on_b2s.py `frame`, `odds`); only the one input is swapped."""
import json, os, subprocess, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); V3 = os.path.abspath(os.path.join(HERE, "..", "prospects_v3")); sys.path.insert(0, V3); ARGS, sys.argv = sys.argv[1:], sys.argv[:1]; import live_on_b2s as L      # it takes a folder from argv
FIRST, LAST, OLD, FORWARD = 2011, 2023, (2005, 2010), 2016; MARKS = [4, 6, 8, 10, 12, 14, 16, 18, 20]; HEAD = 14; TAB = .2519; SLACK = .0010; DRAWS = 20000      # N311: SLACK; TAB: prospects_v3/live_on_b2s.txt, the tab's own error at 14+
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def load():
    D, _ = L.frame("WR"); D = D.drop(columns=[c for c in D if c.startswith("flag_early") and c != "flag_early_declare"]); X = np.stack(D.X.values); right = D.flag_early_declare.astype(float).values      # the same rule on the box scores: 3 or fewer seasons with 5 or more team games, any school, or under 21.5
    Y = X.copy(); Y[:, 1] = np.where(np.isnan(right), X[:, 1], right); D["X0"], D["X1"] = list(X), list(Y); D["was"], D["now_"] = X[:, 1], Y[:, 1]; return D


def score(D, col, seed=None):
    """held-out odds for 2011-2023, forward ones for 2016-2023, and 2005-2010 from the fit on 2011-2023"""
    D = D.assign(X=D[col]); T = D[D.yr.between(FIRST, LAST)]; P = np.full((len(D), len(MARKS)), np.nan); F = P.copy(); at = {i: k for k, i in enumerate(D.index)}
    def put(M, tr, te): M[[at[i] for i in te.index]] = L.odds("WR", tr, te, "two", MARKS)
    for y in range(FIRST, LAST + 1): put(P, T[T.yr != y], T[T.yr == y])
    for y in range(FORWARD, LAST + 1): put(F, T[T.yr < y], T[T.yr == y])
    o = D[D.yr.between(*OLD)]; put(P, T, o); return P, F


def loss(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def grade(D):
    a, b = score(D, "X0"), score(D, "X1"); Y = np.stack([(D.best_two.values >= k - 1e-9) * 1. for k in MARKS], 1); yr = D.yr.values; h = MARKS.index(HEAD); new = (yr >= FIRST) & (yr <= LAST); old = (yr >= OLD[0]) & (yr <= OLD[1]); fw = (yr >= FORWARD) & (yr <= LAST)
    la, lb = loss(Y, a[0]), loss(Y, b[0]); d = (lb - la); fa = loss(Y, a[1]) - 0; fb = loss(Y, b[1]); g = np.random.default_rng(7); C = np.arange(FIRST, LAST + 1); s = np.array([d[yr == y].mean(1).sum() for y in C]); n = np.array([(yr == y).sum() for y in C]); w = g.multinomial(len(C), np.ones(len(C)) / len(C), DRAWS); q = (w @ s) / (w @ n)
    return dict(tab=float(la[new, h].mean()), tab_all=float(la[new].mean()), all=float(d[new].mean()), lo=float(np.percentile(q, 5)), hi=float(np.percentile(q, 95)), head=float(d[new, h].mean()), classes=int((s < 0).sum()), of=len(C), forward=float((fb - fa)[fw].mean()), old=float(d[old].mean()), n=int(new.sum())), a, b
def verdict(r): return "TAKE THE RIGHT COUNT" if r["all"] <= SLACK and r["head"] <= SLACK else "KEEP THE NUMBER, NAME IT FOR WHAT IT COUNTS"


def main():
    a = ARGS; D = load(); ch = (D.was != D.now_) & D.was.notna(); new = D.yr >= FIRST
    if not a:
        for f in ("lab.py", "PLAN.md"):
            if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
        if os.path.exists(f"{HERE}/out/lab.json"): sys.exit("this has been run: out/lab.json is there")
    say(f"J107, short college career. Receivers of 2011-{int(D.yr.max())}: {int(new.sum())}; the site says short for {int(D.was[new].sum())}, the right count for {int(D.now_[new].sum())}; {int((ch & new).sum())} change ({int((ch & new & (D.was == 1)).sum())} yes to no, {int((ch & new & (D.was == 0)).sum())} no to yes), {int((ch & D.yr.between(FIRST, LAST)).sum())} of them in the classes graded.")
    if a and a[0] == "--counts": return
    if a:
        g = np.random.default_rng(3); T = D.copy(); z = -.9 * np.stack(D.X1)[:, 0] + 2.2 * D.now_.fillna(0).values + g.normal(0, .6, len(D)); T["best_two"] = np.clip(9 + 3 * z, 0, 30); r, _, _ = grade(T); print("results built on the right count:", {k: round(v, 4) for k, v in r.items()}); assert r["all"] < -.005 and r["classes"] >= 11
        z = -.9 * np.stack(D.X1)[:, 0] + 2.2 * D.was.fillna(0).values + g.normal(0, .6, len(D)); T["best_two"] = np.clip(9 + 3 * z, 0, 30); r, _, _ = grade(T); print("results built on the site's count:", {k: round(v, 4) for k, v in r.items()}); assert r["all"] > .005 and verdict(r).startswith("KEEP")
        T["X1"] = T["X0"]; r, _, _ = grade(T); assert r["all"] == 0 == r["head"]; assert (D.was != D.now_).any(); print("no change in, no change out; self-test passes"); return
    assert not D.best_two[D.yr > LAST].notna().any(), "a held-back class has a result"
    r, p, q = grade(D); assert abs(r["tab"] - TAB) < 6e-5, r["tab"]; r["verdict"] = verdict(r)
    say(f"\nClasses 2011-2023, each held out, {r['n']} drafted receivers, best two seasons of Years 1-3. The tab's log loss {r['tab_all']:.4f} over every mark, {r['tab']:.4f} at 14+. Right count less the site's (below 0 is better):")
    say(f"  every mark {r['all']:+.4f} [{r['lo']:+.4f}, {r['hi']:+.4f}], better in {r['classes']} of {r['of']} classes | 14+ {r['head']:+.4f} | forward 2016-2023 {r['forward']:+.4f} | 2005-2010 {r['old']:+.4f}\n  -> {r['verdict']}")
    h = MARKS.index(HEAD); g = D.yr.between(FIRST, LAST) & ch; z = D[g].assign(a=100 * p[0][g.values, h], b=100 * q[0][g.values, h])
    for v, t in ((1, "read short by the site, 4 or more seasons in fact"), (0, "read long by the site, short in fact")): s = z[z.was == v]; say(f"  {t}: {len(s)} finished receivers, {int((s.best_two >= HEAD).sum())} hit 14+ ({(s.best_two >= HEAD).mean() * 100:.0f}%); the tab said {s.a.mean():.0f}%, with the right count {s.b.mean():.0f}%")
    json.dump(r, open(f"{HERE}/out/lab.json", "w"), indent=1); open(f"{HERE}/out/lab.txt", "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
