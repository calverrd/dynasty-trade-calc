"""J108. Prospects 2.0's running back input "no Combine forty" (Day 3 picks only), held against a second Combine file. PLAN.md has the rule, filed first.
  python lab.py --counts      who changes; no result is read
  python lab.py --selftest    the grader on made-up results
  python lab.py               the real run, once: out/lab.txt, out/lab.json; stops if they are there or if the plan or this file isn't committed
The tab's own code fits everything (prospects_v3/live_on_b2s.py `frame`, `odds`); only the one input is swapped."""
import json, os, subprocess, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); V3 = os.path.abspath(os.path.join(HERE, "..", "prospects_v3")); sys.path.insert(0, V3); ARGS, sys.argv = sys.argv[1:], sys.argv[:1]; import live_on_b2s as L      # it takes a folder from argv
FIRST, LAST, FORWARD = 2011, 2023, 2016; MARKS = [4, 6, 8, 10, 12, 14, 16, 18, 20]; HEAD = 14; TAB = .2744; SLACK = .0010; DRAWS = 20000      # SLACK: N311, J107's; TAB: prospects_v3/live_on_b2s.txt, the tab's own error at 14+
RAN = [("Owen Marecic", 2011), ("Anthony Sherman", 2011), ("Shaun Chapas", 2011), ("Bradie Ewing", 2012), ("Tommy Bohanon", 2013)]      # fullbacks who ran at the Combine; the site says they didn't (JANUARY_PLAN step 5 already mends these)
PRO = [("Taiwan Jones", 2011), ("Bilal Powell", 2011), ("Edwin Baker", 2012), ("Marcus Lattimore", 2013), ("Chris Thompson", 2013), ("Spencer Ware", 2013), ("Marion Grice", 2014), ("Devontae Booker", 2016)]      # no time at the Combine in the second file; the site's file has one (for four of them it is the pro-day time to the hundredth), so it says they ran
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def load():
    D, _ = L.frame("RB"); X = np.stack(D.X.values); Y = X.copy(); at = {(n, y): i for i, (n, y) in enumerate(zip(D.n, D.yr))}
    for who, was, now in ((RAN, 1., 0.), (PRO, 0., 1.)):
        for k in who: i = at[k]; assert D.pick.values[i] > 105 and X[i, 2] == was, k; Y[i, 2] = now
    D["X0"], D["X1"] = list(X), list(Y); D["was"], D["now_"] = X[:, 2], Y[:, 2]; return D


def score(D, col):
    """held-out odds for 2011-2023, and forward ones for 2016-2023"""
    D = D.assign(X=D[col]); T = D[D.yr.between(FIRST, LAST)]; P = np.full((len(D), len(MARKS)), np.nan); F = P.copy(); at = {i: k for k, i in enumerate(D.index)}
    def put(M, tr, te): ok = [k for k in MARKS if tr.best_two.ge(k - 1e-9).any()]; o = np.zeros((len(te), len(MARKS))); o[:, :len(ok)] = L.odds("RB", tr, te, "two", ok); M[[at[i] for i in te.index]] = o      # a mark nobody in the fit has reached is a plain 0, as the tab has it for the other positions
    for y in range(FIRST, LAST + 1): put(P, T[T.yr != y], T[T.yr == y])
    for y in range(FORWARD, LAST + 1): put(F, T[T.yr < y], T[T.yr == y])
    return P, F


def loss(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def grade(D):
    a, b = score(D, "X0"), score(D, "X1"); Y = np.stack([(D.best_two.values >= k - 1e-9) * 1. for k in MARKS], 1); yr = D.yr.values; h = MARKS.index(HEAD); new = (yr >= FIRST) & (yr <= LAST); fw = (yr >= FORWARD) & (yr <= LAST)
    la, lb = loss(Y, a[0]), loss(Y, b[0]); d = lb - la; f = loss(Y, b[1]) - loss(Y, a[1]); g = np.random.default_rng(7); C = np.arange(FIRST, LAST + 1); s = np.array([d[yr == y].mean(1).sum() for y in C]); n = np.array([(yr == y).sum() for y in C]); w = g.multinomial(len(C), np.ones(len(C)) / len(C), DRAWS); q = (w @ s) / (w @ n)
    return dict(tab=float(la[new, h].mean()), tab_all=float(la[new].mean()), all=float(d[new].mean()), lo=float(np.percentile(q, 5)), hi=float(np.percentile(q, 95)), head=float(d[new, h].mean()), classes=int((s < 0).sum()), of=len(C), forward=float(f[fw].mean()), n=int(new.sum())), a, b
def verdict(r): return "MEND ALL THIRTEEN" if r["all"] <= SLACK and r["head"] <= SLACK else "MEND THE FULLBACKS ONLY, NAME THE FLAG FOR WHAT IT IS"


def main():
    D = load(); ch = D.was != D.now_; new = D.yr.between(FIRST, LAST); d3 = new & (D.pick > 105)
    if not ARGS:
        for f in ("lab.py", "PLAN.md"):
            if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
        if os.path.exists(f"{HERE}/out/lab.json"): sys.exit("this has been run: out/lab.json is there")
    say(f"J108, no Combine forty. Running backs drafted 2011-2023: {int(new.sum())}, {int(d3.sum())} on Day 3; flagged {int(D.was[d3].sum())}, right {int(D.now_[d3].sum())}; {int(ch.sum())} change ({int((ch & (D.was == 1)).sum())} yes to no, {int((ch & (D.was == 0)).sum())} no to yes).")
    if ARGS and ARGS[0] == "--counts": return
    if ARGS:
        g = np.random.default_rng(3); T = D.copy(); lp = np.stack(D.X1)[:, 0]; base = -2 * (lp - 4) + g.normal(0, 2.5, len(D))      # late backs reach 14 often enough here for the flag to matter there
       
        for col, sign in (("now_", -1), ("was", 1)): T["best_two"] = np.clip(15 + base - 9 * D[col].fillna(0).values, 0, 30); r, _, _ = grade(T); print(f"results built on {col}:", {k: round(v, 4) for k, v in r.items()}); assert r["all"] * sign > .002; assert verdict(r).startswith("MEND ALL") == (sign < 0)
        T["X1"] = T["X0"]; r, _, _ = grade(T); assert r["all"] == 0 == r["head"] and ch.sum() == 13; print("no change in, no change out; self-test passes"); return
    assert not D.best_two[D.yr > LAST].notna().any(), "a held-back class has a result"
    r, p, q = grade(D); assert abs(r["tab"] - TAB) < 6e-5, r["tab"]; r["verdict"] = verdict(r)
    say(f"\nClasses 2011-2023, each held out, {r['n']} drafted backs, best two seasons of Years 1-3. The tab's log loss {r['tab_all']:.4f} over every mark, {r['tab']:.4f} at 14+. Right flags less the site's (below 0 is better):")
    say(f"  every mark {r['all']:+.4f} [{r['lo']:+.4f}, {r['hi']:+.4f}], better in {r['classes']} of {r['of']} classes | 14+ {r['head']:+.4f} | forward 2016-2023 {r['forward']:+.4f}\n  -> {r['verdict']}")
    h = MARKS.index(HEAD); g8 = MARKS.index(8)
    for v, t in ((1, "fullbacks who ran"), (0, "a pro-day time, none at the Combine")): m = (ch & new & (D.was == v)).values; say(f"  {t}: {m.sum()}; at 14+ {int((D.best_two[m] >= HEAD).sum())} hit, the tab said {100 * p[0][m, h].mean():.0f}%, now {100 * q[0][m, h].mean():.0f}%; at 8+ {int((D.best_two[m] >= 8).sum())} hit, {100 * p[0][m, g8].mean():.0f}%, now {100 * q[0][m, g8].mean():.0f}%")
    N = D.pick.gt(105) & D.yr.gt(LAST); P0, P1 = [L.odds("RB", D.assign(X=D[c])[new], D.assign(X=D[c])[N], "two", MARKS)[:, h] * 100 for c in ("X0", "X1")]; say(f"  Day 3 backs of 2024-2027, odds only: {int(N.sum())} men, 14+ moves by {np.abs(P1 - P0).max():.1f} points at most")
    os.makedirs(f"{HERE}/out", exist_ok=True); json.dump(r, open(f"{HERE}/out/lab.json", "w"), indent=1); open(f"{HERE}/out/lab.txt", "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
