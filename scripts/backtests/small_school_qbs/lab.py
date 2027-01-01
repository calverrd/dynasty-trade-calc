"""J155. Prospects 2.0's quarterback input "share of his team's rushing yards", filled for the eight (and Mellott) whose schools the college files don't cover. PLAN.md has the rule, filed first.
  python lab.py --counts      the shares and who changes; no result is read
  python lab.py --selftest    the grader on made-up results
  python lab.py               the real run, once: out/lab.txt, out/lab.json; stops if they are there or if the plan or this file isn't committed
The tab's own code fits everything (prospects_v3/live_on_b2s.py `frame`, `odds`); only the one input is swapped."""
import json, os, subprocess, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.abspath(os.path.join(HERE, "..")); sys.path[:0] = [os.path.join(BT, "prospects_v3"), BT]; ARGS, sys.argv = sys.argv[1:], sys.argv[:1]; import live_on_b2s as L      # it takes a folder from argv
from stamp import stamp
FIRST, LAST, FORWARD = 2011, 2023, 2016; MARKS = [10, 12, 14, 16, 18, 20, 22, 24, 26]; HEAD = 20; TAB = .3296; SLACK = .0010; DRAWS = 20000      # SLACK: N311, J107's; TAB: prospects_v3/live_on_b2s.txt, the tab's own error at 20+
# the school's own season totals: his season, his games, net yards, yards lost, passes; the team's games, net yards, yards lost to sacks, passes
TOTALS = {
    ("B.J. Coleman", 2012): (2011, 7, -34, 93, 225, 11, 1588, 173, 291, "stats.gomocs.com/custompages/football/2011/teamcume.htm"),
    ("Brad Sorensen", 2013): (2012, 11, -75, 225, 439, 11, 944, 225, 439, "suuni_ftp.sidearmsports.com/custompages/stats/Football/2012/teamcume.htm"),
    ("Jimmy Garoppolo", 2014): (2013, 14, 62, 147, 568, 14, 3040, 127, 608, "static.eiupanthers.com/custompages/football/2013/teamcume.htm"),
    ("Carson Wentz", 2016): (2015, 8, 294, 49, 208, 15, 3551, 91, 358, "stats.gobison.com/custompages/fb/2015/teamcume.htm"),
    ("Kyle Lauletta", 2018): (2017, 11, 90, 178, 433, 11, 1229, 169, 436, "richmondspiders.com/sports/football/stats/2017"),
    ("Easton Stick", 2019): (2018, 15, 677, 96, 281, 15, 4293, 68, 290, "stats.gobison.com/custompages/fb/2018/teamcume.htm"),
    ("Trey Lance", 2021): (2019, 16, 1100, 83, 287, 16, 4601, 59, 304, "stats.gobison.com/custompages/fb/2019/teamcume.htm"),      # one game in 2020
    ("Chris Oladokun", 2022): (2021, 15, 166, 157, 382, 15, 3183, 146, 404, "sdstate_ftp.sidearmsports.com/custompages/www.gojacks.com/fls/15000/stats/2021_FB/teamcume.htm"),
    ("Tommy Mellott", 2025): (2024, 16, 1050, 78, 300, 16, 4713, 78, 330, "msubobcats.com/sports/football/stats/2024"),
}
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def share(who, part=None):
    """his yards a game over his team's, sacks out of both; part: the share of the team's sack yards that were his (None: his part of its passes)"""
    _, g, net, lost, att, tg, tnet, tsack, tatt, _ = TOTALS[who]; mine = min(tsack * (att / tatt if part is None else part), lost); return (net + mine) / g / ((tnet + tsack) / tg)


def load():
    D, _ = L.frame("QB", filled=False); X = np.stack(D.X.values).astype(float); Y = X.copy(); at = {(n, y): i for i, (n, y) in enumerate(zip(D.n, D.yr))}; blank = {k for k, i in at.items() if k[1] >= FIRST and np.isnan(X[i, 1])}; assert blank == set(TOTALS), blank ^ set(TOTALS)
    for k in TOTALS: Y[at[k], 1] = share(k)
    D["X0"], D["X1"] = list(X), list(Y); return D


def score(D, col):
    """held-out odds for 2011-2023, and forward ones for 2016-2023"""
    D = D.assign(X=D[col]); T = D[D.yr.between(FIRST, LAST)]; P = np.full((len(D), len(MARKS)), np.nan); F = P.copy(); at = {i: k for k, i in enumerate(D.index)}
    def put(M, tr, te): M[[at[i] for i in te.index]] = L.odds("QB", tr, te, "two", MARKS)
    for y in range(FIRST, LAST + 1): put(P, T[T.yr != y], T[T.yr == y])
    for y in range(FORWARD, LAST + 1): put(F, T[T.yr < y], T[T.yr == y])
    return P, F


def loss(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def grade(D):
    a, b = score(D, "X0"), score(D, "X1"); Y = np.stack([(D.best_two.values >= k - 1e-9) * 1. for k in MARKS], 1); yr = D.yr.values; h = MARKS.index(HEAD); new = (yr >= FIRST) & (yr <= LAST); fw = (yr >= FORWARD) & (yr <= LAST)
    la, lb = loss(Y, a[0]), loss(Y, b[0]); d = lb - la; f = loss(Y, b[1]) - loss(Y, a[1]); g = np.random.default_rng(7); C = np.arange(FIRST, LAST + 1); s = np.array([d[yr == y].mean(1).sum() for y in C]); n = np.array([(yr == y).sum() for y in C]); w = g.multinomial(len(C), np.ones(len(C)) / len(C), DRAWS); q = (w @ s) / (w @ n)
    return dict(tab=float(la[new, h].mean()), tab_all=float(la[new].mean()), all=float(d[new].mean()), lo=float(np.percentile(q, 5)), hi=float(np.percentile(q, 95)), head=float(d[new, h].mean()), classes=int((s < 0).sum()), of=len(C), forward=float(f[fw].mean()), n=int(new.sum())), a, b
def verdict(r): return "FILL ALL NINE" if r["all"] <= SLACK and r["head"] <= SLACK else "LEAVE THEM ON THE MIDDLE PASSER'S UNTIL THE CLASS OF 2024 IS IN"


def main():
    D = load(); new = D.yr.between(FIRST, LAST)
    if not ARGS:
        for f in ("lab.py", "PLAN.md"):
            if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
        if os.path.exists(f"{HERE}/out/lab.json"): sys.exit("this has been run: out/lab.json is there")
    say(stamp(__file__)); mid = float(D.share[new].median()); say(f"J155. Quarterbacks drafted 2011-2023: {int(new.sum())}, {int((new & D.share.isna()).sum())} without a rushing share, given the middle passer's ({100 * mid:.1f}%). From their schools' season totals (none / all of the team's sacks his):")
    for k in TOTALS: say(f"  {k[0]:16s} class of {k[1]}, pick {int(D.pick[(D.n == k[0]) & (D.yr == k[1])].iloc[0]):3d}: {100 * share(k):5.1f}%  ({100 * share(k, 0):.1f} to {100 * share(k, 1):.1f})")
    if ARGS and ARGS[0] == "--counts": return
    if ARGS:      # made-up results that follow the filled shares, and made-up results that follow the blanks: the first has to say fill, the second leave
        g = np.random.default_rng(3); T = D.copy(); lp = np.stack(D.X1)[:, 0]; base = 21 - 3.2 * (lp - 2) + g.normal(0, 2, len(D))
        for col, sign in (("X1", -1), ("X0", 1)):
            s = np.nan_to_num(np.stack(D[col])[:, 1], nan=mid); T["best_two"] = np.clip(base + 120 * (s - mid) * (1 if sign < 0 else np.where(np.isnan(np.stack(D.X0)[:, 1]), 0, 1)), 0, 32); r, _, _ = grade(T); print(f"results built on {col}:", {k: round(v, 4) for k, v in r.items()}); assert r["all"] * sign > .0010, r["all"]; assert verdict(r).startswith("FILL") == (sign < 0)
        T["X1"] = T["X0"]; r, _, _ = grade(T); assert r["all"] == 0 == r["head"]; print("no change in, no change out; self-test passes"); return
    assert not D.best_two[D.yr > LAST].notna().any(), "a held-back class has a result"
    T = D[new]; A = T.assign(X=T.X0); Y3 = (T.best_two.values >= HEAD - 1e-9) * 1.; p3 = np.full(len(T), np.nan)
    for y in range(FIRST, LAST + 1): i = (T.yr == y).values; p3[i] = L.odds("QB", A[~i], A[i], "two", [16, 20, 24])[:, 1]      # the three marks TAB was printed with: with nine, a man's 20+ is also held under his 18+, and the error moves by 0.0001
    assert abs(loss(Y3, p3).mean() - TAB) < 6e-5, loss(Y3, p3).mean(); r, p, q = grade(D); r["verdict"] = verdict(r)
    say(f"\nClasses 2011-2023, each held out, {r['n']} drafted quarterbacks, best season of Years 1-3. The tab's log loss {r['tab_all']:.4f} over every mark, {r['tab']:.4f} at 20+. Filled less blank (below 0 is better; full-sample point differences, 90% range over redraws of whole classes):")
    say(f"  every mark {r['all']:+.4f} [{r['lo']:+.4f}, {r['hi']:+.4f}], better in {r['classes']} of {r['of']} classes | 20+ {r['head']:+.4f} | forward 2016-2023 {r['forward']:+.4f}\n  -> {r['verdict']}")
    h = MARKS.index(HEAD)
    for k in TOTALS:
        i = int(np.where((D.n == k[0]) & (D.yr == k[1]))[0][0])
        if k[1] <= LAST: say(f"  {k[0]:16s} 20+: {100 * p[0][i, h]:3.0f}% blank, {100 * q[0][i, h]:3.0f}% filled; {'did' if D.best_two.values[i] >= HEAD - 1e-9 else 'did not'}")
    N = D.yr.gt(LAST); P0, P1 = [L.odds("QB", D.assign(X=D[c])[new], D.assign(X=D[c])[N], "two", MARKS)[:, h] * 100 for c in ("X0", "X1")]; say(f"  Quarterbacks of 2024-2027, odds only: {int(N.sum())} men, 20+ moves by {np.abs(P1 - P0).max():.1f} points at most, {np.abs(P1 - P0).mean():.1f} on average")
    os.makedirs(f"{HERE}/out", exist_ok=True); json.dump(r, open(f"{HERE}/out/lab.json", "w"), indent=1); open(f"{HERE}/out/lab.txt", "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
