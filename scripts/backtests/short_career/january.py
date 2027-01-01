"""J107's one read on the class of 2024 (PLAN.md, "January, the read"; filed Dec 31 2026 with its rule and both sets of odds locked, before any second or third season of that class was read).
  python january.py --lock             the class's odds with the site's count and with the right one -> out/locked_2024_both.csv. No result is read. Made once, before the inputs were mended: afterwards the site's count is gone from the code
  python january.py --selftest         the rule on made-up results
  python january.py --practice RAW OUT made-up data only (RAW needs a PRACTICE.txt); the locked odds are dealt to other men first
  python january.py RAW                the read, once: out/january.txt. Needs a final 2026 season in RAW/games.csv, committed code and the lock as it was filed
Results: best two of Years 1-3 averaged, by open_2024.py's own rule (the one the files are on until the rebuild), held against every settled class on file first."""
import hashlib, os, subprocess, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BACK = os.path.dirname(HERE); LOCK, OUT = (os.path.join(HERE, "out", f) for f in ("locked_2024_both.csv", "january.txt")); ARGS, sys.argv = sys.argv[1:], sys.argv[:1]; sys.path[:0] = [HERE, BACK, os.path.join(BACK, "rookies_v2")]
CLASS, MARKS, HEAD, SLACK = 2024, [4, 6, 8, 10, 12, 14, 16, 18, 20], 14, .0010      # lab.py's; SLACK is N311
loss = lambda y, p: -(y * np.log(np.clip(p, 1e-4, 1 - 1e-4)) + (1 - y) * np.log(1 - np.clip(p, 1e-4, 1 - 1e-4)))


def lock():
    import lab as J
    assert J.MARKS == MARKS and J.HEAD == HEAD and J.SLACK == SLACK; D = J.load(); assert not D.best_two[D.yr >= CLASS].notna().any(), "a result of a shut class is on file"; T, N = D[D.yr.between(J.FIRST, J.LAST)], D[D.yr == CLASS].sort_values("pick")
    if (D.was == D.now_).all(): sys.exit("the inputs here have the right count already: the lock is made from the code before the mend")
    M = J.L.SIX["WR"]; W = np.r_[M[0], np.diff(M)]; f = pd.DataFrame(dict(yr=N.yr, pick=N.pick.astype(int), name=N.n, short_site=N.was, short_right=N.now_))
    for c, k in (("X0", "s"), ("X1", "r")):
        o = J.L.odds("WR", T.assign(X=T[c]), N.assign(X=N[c]), "two", MARKS); p = J.L.odds("WR", T.assign(X=T[c]), N.assign(X=N[c]), "two", M) @ W
        for j, m in enumerate(MARKS): f[f"{k}{m}"] = o[:, j].round(6)
        f[f"{k}pts"] = p.round(5)
    old = pd.read_csv(os.path.join(HERE, "out", "locked_2024_2027.csv")); old = old[old.yr == CLASS].sort_values("pick"); assert (old.pick.values == f.pick.values).all() and np.abs(old[[f"r{m}" for m in MARKS]].values - 100 * f[[f"r{m}" for m in MARKS]].values).max() < .0051 and np.abs(old.odds_site.values - 100 * f.s14.values).max() < .051, "not the odds written down on Dec 31 (after.py)"
    if os.path.exists(LOCK): sys.exit("the lock is there: it is made once")
    f.to_csv(LOCK, index=False); print(f"{len(f)} receivers of {CLASS}, {int((f.short_site != f.short_right).sum())} counted another way; sha256 {hashlib.sha256(open(LOCK, 'rb').read()).hexdigest()}")


def read(Q, hit):
    """the locked odds against what they did. Lines to print, and the verdict"""
    from nextup import pairs
    Y = np.stack([(hit >= m - 1e-9) * 1. for m in MARKS], 1); P = {k: Q[[f"{k}{m}" for m in MARKS]].values for k in "sr"}; d = loss(Y, P["r"]) - loss(Y, P["s"]); e = d.mean(1); h = MARKS.index(HEAD); g = np.random.default_rng(7).integers(0, len(Q), (20000, len(Q))); b = e[g].mean(1); one = np.ones(len(Q), bool); yr = Q.yr.values
    rank = {n: (lambda q: 100 * q[CLASS][0] / q[CLASS][1])(pairs(v, hit, yr, one)) for n, v in (("the site's count", Q.spts.values), ("the right count", Q.rpts.values), ("draft order", -Q.pick.values.astype(float)))}; v = "WORSE BY MORE THAN THE SLACK: the owner decides whether the right count comes out" if e.mean() > SLACK else "THE RIGHT COUNT STAYS"
    ch = (Q.short_site != Q.short_right).values; return [f"{len(Q)} receivers, best two of Years 1-3: {int((hit >= HEAD - 1e-9).sum())} at {HEAD}+. Log loss, the right count less the site's (below 0 is better):",
        f"  every mark {e.mean():+.4f} [90% {np.percentile(b, 5):+.4f}, {np.percentile(b, 95):+.4f}, by redrawing the men] ({loss(Y, P['s']).mean():.4f} to {loss(Y, P['r']).mean():.4f}) | {HEAD}+ {d[:, h].mean():+.4f} | by mark " + " ".join(f"{m}+ {x:+.4f}" for m, x in zip(MARKS, d.mean(0))),
        f"  -> {v} (rule: more than {SLACK:+.4f} over every mark)", "Beside it, no rule:", "  pairs of the class in the right order, weighted by the points between them: " + ", ".join(f"{n} {x:.1f}%" for n, x in rank.items()),
        f"  the {int(ch.sum())} counted another way: {int((hit[ch] >= HEAD - 1e-9).sum())} at {HEAD}+; the site's count expected {P['s'][ch, h].sum():.1f} of them to be, the right one {P['r'][ch, h].sum():.1f}"], v


def results(raw, Q):
    import open_2024 as O
    S = O.seasons(raw); O.compare(S, BACK); R = pd.read_csv(os.path.join(BACK, "rookies_v2", "wr_rookies.csv")); R = R[R.yr == CLASS]; hit = dict(zip(R.pick.astype(int), O.results(R, "WR", S).hit)); miss = [k for k in Q.pick if k not in hit]
    if miss: sys.exit(f"picks {miss} aren't in the rookie file")
    return np.array([hit[k] for k in Q.pick])


def selftest():
    g = np.random.default_rng(2); n = 34; f = pd.DataFrame(dict(yr=CLASS, pick=np.arange(5, 5 + 7 * n, 7), short_site=g.integers(0, 2, n) * 1., short_right=0.)); t = np.sort(g.uniform(.02, .7, n))[::-1]; hit = np.where(g.random(n) < t, 16., 5.)
    good, poor = [np.minimum.accumulate(np.clip(np.stack([x * (1.4 - m / 20) for m in MARKS], 1), .001, .99), 1) for x in (np.where(hit > 10, .8, .05), np.where(hit > 10, .1, .6))]
    def with_(a, b): q = f.copy(); [q.__setitem__(f"{k}{m}", v[:, j]) for k, v in (("s", a), ("r", b)) for j, m in enumerate(MARKS)]; q["spts"], q["rpts"] = a.sum(1), b.sum(1); return q
    assert read(with_(poor, good), hit)[1] == "THE RIGHT COUNT STAYS" and read(with_(good, poor), hit)[1].startswith("WORSE") and read(with_(good, good), hit)[1] == "THE RIGHT COUNT STAYS"
    a, b = [float(x.split("the right count ")[1].split("%")[0]) for x in (read(with_(poor, good), hit)[0][4], read(with_(good, poor), hit)[0][4])]; assert a > 90 > 20 > b, (a, b); s = good.copy(); s[:, 0] = np.clip(s[:, 0] + .002, 0, .99); assert read(with_(good, s), hit)[1] == "THE RIGHT COUNT STAYS"      # a hair worse is inside the slack
    print("self-test passes")


def main():
    if ARGS == ["--lock"]: return lock()
    if ARGS == ["--selftest"]: return selftest()
    made = ARGS[:1] == ["--practice"]
    if len(ARGS) != (3 if made else 1): sys.exit(__doc__)
    raw = ARGS[1 if made else 0]; sha = hashlib.sha256(open(LOCK, "rb").read()).hexdigest()
    if made != os.path.exists(os.path.join(raw, "PRACTICE.txt")): sys.exit("made-up data goes with --practice, and only that")
    from season_final import require_final, tell
    if made and os.path.realpath(ARGS[2]) == os.path.realpath(OUT): sys.exit("a practice printout doesn't go where the real one will")
    if sha not in open(os.path.join(HERE, "PLAN.md"), encoding="utf-8").read(): sys.exit("the lock isn't the one the plan filed")
    Q = pd.read_csv(LOCK)
    if made: odds = [c for c in Q if c[0] in "sr" and c[1:] in [*map(str, MARKS), "pts"]] + ["short_site", "short_right"]; Q[odds] = Q[odds].sample(frac=1, random_state=1).values
    else:
        require_final(os.path.join(raw, "games.csv"), ("nfl_week|stats",))
        if os.path.exists(OUT): sys.exit("out/january.txt is there: the read is made once")
        for f in ("january.py", "PLAN.md", "out/locked_2024_both.csv"):
            if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
    out, _ = read(Q, results(raw, Q)); out = [f"J107 on the class of {CLASS}, once. Lock sha256 {sha[:12]}" + (". PRACTICE: made-up results, odds dealt to other men" if made else "")] + out; tell(ARGS[2] if made else OUT, out)


if __name__ == "__main__": main()
