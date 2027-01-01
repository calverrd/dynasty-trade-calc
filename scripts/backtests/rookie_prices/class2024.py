"""J81, part 3: do the rookie BUYs hold on the class of 2024? Rules: PLAN_2.md. One run, in January, after Week 18.
python3 -W ignore class2024.py REPO PRICES RAW --real     the class of 2024, once: out/class2024.txt. Needs a final 2026 season in RAW/games.csv, committed code and the lock as it was written
python3 -W ignore class2024.py REPO PRICES --check        the same road walked with the class of 2023, which lab.py has read: has to come to lab.py's own rows. Nothing of 2024 is read
REPO: this repository. PRICES: lab.py's folder of saved price files, brought up to date first."""
import hashlib, os, subprocess, sys, tempfile
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import lab as L  # noqa: E402
from season_final import read_once, require_final  # noqa: E402

EARLY = (4, 6, 8, 10)                 # N288: the moments the card is for. Games 12, 14 and the season's end were level on 2019-2023 (53% of 47)
WHO = ("RB", "WR")                    # N288: quarterbacks (38% of 8) and tight ends (0% of 2) were too few
FEW = 4                               # N288: with fewer rookies than this the class can't say no
OUT = os.path.join(HERE, "out", "class2024.txt"); V2 = "scripts/backtests/rookies_v2"; HEAD = "m3"      # the lock's six marks a position: the tab's main one is the third (QB 20, RB 14, WR 14, TE 12)


def locked(repo, y, folder=V2):
    """that class's odds after each game, by the averaged forms the tab shows, in lab.odds()' shape: from the lock, which was written in December"""
    f = os.path.join(repo, folder, "locked24.csv"); want = open(os.path.join(repo, folder, "locked24.sha256")).read().split()[0]
    if hashlib.sha256(open(f, "rb").read()).hexdigest() != want: sys.exit("locked24.csv isn't the file that was locked")
    z = pd.read_csv(f, dtype={"k": str}); z = z[(z.form == "mean") & (z.yr == y)]; R = []
    for p in L.POS:
        w = pd.read_csv(os.path.join(repo, V2, f"{p.lower()}_weeks.csv"), usecols=["yr", "pick", "k", "week"]); w = w[w.yr == y].set_index(["pick", "k"]).week.to_dict()
        n = pd.read_csv(os.path.join(repo, V2, f"{p.lower()}_rookies.csv"), usecols=["yr", "pick", "name"]); n = n[n.yr == y].set_index("pick").name.to_dict()
        for pick, k, o in z.loc[z.pos == p, ["pick", "k", HEAD]].itertuples(index=False):
            k = "e" if k == "e" else int(k)
            if k not in L.KS or p == "TE" and k != "e" or p == "QB" and k != "e" and k < 12: continue
            week = 18 if k == "e" else w.get((pick, k))
            if week is not None: R.append(dict(yr=y, pick=pick, name=n[pick], key=L.norm(n[pick]), pos=p, k=k, t=1.0 if k == "e" else k / 16, d=L.tuesday(y, int(week)), o=o))
    return pd.DataFrame(R)


def one_class(new, before, book, y):
    """class y's moments, its prices read by a line from the classes in `before` alone, each beside similar men. Nobody drafted after y is beside him"""
    T = L.said(pd.concat([before, L.priced(new, book)], ignore_index=True)); T = T[T.yr == y]; was = L.old; L.old = lambda v: ~(v > y)
    try: return L.graded(T, book)
    finally: L.old = was


def line(q, say, nm):
    v = q[L.MAIN].dropna(); g = q[q[L.MAIN].notna()]
    if v.empty: say(f"  {nm}: none"); return 0, np.nan, np.nan
    r, lo, hi = L.rate(v, g.id); say(f"  {nm}: {r:.0%} of {len(v)} ({g.id.nunique()} rookies) beat similar men over {L.MAIN} [{lo:.0%}, {hi:.0%}], median {np.expm1(v.median()):+.0%}; 6 weeks {L.half(g['6 weeks'].dropna()):.0%}, 6 months {L.half(g['6 months'].dropna()):.0%}, bought six weeks later {L.half(g['late'].dropna()):.0%}")
    return g.id.nunique(), r, lo


def each(q):
    """the same share with every rookie counted once: his own moments' share, averaged over the men (a man flagged four times isn't four men)"""
    g = q[q[L.MAIN].notna()]; v = g[L.MAIN].values; return float(pd.Series((v > 0) + .5 * (v == 0)).groupby(g.id.values).mean().mean()) if len(g) else np.nan


def verdict(N, F, say):
    """PLAN_2.md's rule. N: the new class, F: 2019-2023, both graded"""
    buy = lambda T, early: T[(T.side == "BUY") & T.pos.isin(WHO) & (T.k.isin(EARLY) == early)]; A = pd.concat([F, N]); y = sorted(set(N.yr))[0]
    say(f"BUYS, backs and receivers, after Games {', '.join(map(str, EARLY))}:"); n, r, _ = line(buy(N, True), say, f"class of {y}"); _, _, lo = line(buy(A, True), say, "all classes"); ask = n >= FEW; e = each(buy(N, True))
    say(f"  each rookie counted once, class of {y}: {e:.0%}")
    show = bool(lo > .5 and (not ask or (r >= .5 and e >= .5))); say(f"  => {'THE CARD IS SHOWN' if show else 'NO CARD'} in Games 4 to 10" + ("" if ask else f" (fewer than {FEW} rookies: the class can't say no; the card rests on 2019-2023 alone and has to say so)"))
    say("BUYS after Games 12, 14 and at the season's end:"); line(buy(N, False), say, f"class of {y}"); _, _, lo2 = line(buy(A, False), say, "all classes"); late = bool(show and lo2 > .5); say(f"  => {'SHOWN TOO' if late else 'NOT SHOWN: the card stops after Game 10'}")
    say("Printed, no verdict:"); [line(q, say, nm) for nm, q in ((f"sells, class of {y}", N[N.side == "SELL"]), ("sells, all classes", A[A.side == "SELL"]), (f"quarterbacks and tight ends to buy, class of {y}", N[(N.side == "BUY") & ~N.pos.isin(WHO)]), (f"not flagged, class of {y}", N[N.side == ""]))]
    return show, late


def main():
    a = sys.argv[1:]; real = len(a) == 4 and a[3] == "--real"
    if not real and not (len(a) == 3 and a[2] == "--check"): sys.exit(__doc__)
    repo, folder = a[:2]; out = []; say = lambda s: (print(s), out.append(s)); git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True)
    if real:
        read_once(OUT, a[2])      # once, and not with a made-up season beside it: the prices it grades are real (Fable, Jan 1 2027)
        top = git("rev-parse", "--show-toplevel").stdout.strip(); f = [HERE, *(os.path.join(repo, V2, x) for x in ("locked24.csv", "locked24.sha256", *(f"{p.lower()}_{k}.csv" for p in L.POS for k in ("ahead", "weeks", "rookies"))))]
        if not top or os.path.realpath(repo) != os.path.realpath(top) or git("status", "--porcelain", "--", *f).stdout.strip() or any(git("ls-files", "--error-unmatch", "--", x).returncode for x in (os.path.join(HERE, "class2024.py"), os.path.join(HERE, "PLAN_2.md"), os.path.join(HERE, "lab.py"), *f[1:])): sys.exit("commit the plan, the code and the files they read first")
        require_final(os.path.join(a[2], "games.csv"), ()); h = hashlib.sha256(); [h.update(x.encode() + open(os.path.join(folder, x), "rb").read()) for x in sorted(os.listdir(folder)) if x.endswith(".csv")]
        say(f"stamp: rookie_prices/class2024.py, commit {git('log', '-1', '--format=%h at %cI').stdout.strip()}; price files {h.hexdigest()[:12]}")
    book = L.Book(L.load(folder)); five = L.priced(L.odds(repo), book)
    if real:
        if book.dates[-1] < L.tuesday(2024, 18) + pd.Timedelta(days=364).to_pytimedelta(): sys.exit("the price files stop before a year after the class's last moment: bring them up to date")
        F, N = L.graded(L.said(five), book), one_class(locked(repo, 2024), five, book, 2024); say(f"REAL: class of 2024, {len(N)} moments, {N.id.nunique()} rookies priced in the first {L.TOP}; beside 2019-2023 ({len(F)} moments)"); verdict(N, F, say)
        os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, "w").write("\n".join(out) + "\n"); return
    # the check: 2023 written in the lock's form, read back through the same door, its line from 2019-2022
    with tempfile.TemporaryDirectory() as t:
        o = []
        for p in L.POS:
            z = pd.read_csv(os.path.join(repo, V2, f"{p.lower()}_ahead.csv")); z = z[z.yr == 2023]
            for k in (*range(1, 16), "e"): o.append(pd.DataFrame(dict(pos=p, yr=2023, pick=z.pick, form="mean", k=str(k), m3=z[f"{k}_{L.HEAD[p]}"]))); o.append(o[-1].assign(form="pick", m3=50.0))
        pd.concat(o).to_csv(f"{t}/locked24.csv", index=False); open(f"{t}/locked24.sha256", "w").write(hashlib.sha256(open(f"{t}/locked24.csv", "rb").read()).hexdigest()); new = locked(repo, 2023, t)
        open(f"{t}/locked24.csv", "a").write("\n"); bad = ""
        try: locked(repo, 2023, t)
        except SystemExit as e: bad = str(e)
    F = L.graded(L.said(five), book); mine, his = one_class(new, five[five.yr < 2023], book, 2023), F[F.yr == 2023]; key = ["pos", "pick", "k"]; m = mine.assign(k=mine.k.astype(str)).merge(his.assign(k=his.k.astype(str)), on=key, how="outer", suffixes=("", "_h"), indicator=True); n = 0
    def ok(nm, c, x=""):
        nonlocal n; n += not c; print(("ok   " if c else "FAIL ") + nm + ("" if c else f" :: {x}"))
    ok(f"the class of 2023 through the lock's door: lab.py's own {len(his)} moments, the same odds, price line and flags", (m._merge == "both").all() and len(m) == len(his) and np.allclose(m.o, m.o_h, atol=1e-3) and np.allclose(m.pr, m.pr_h, atol=1e-3) and (m.side == m.side_h).all(), m._merge.value_counts().to_dict())
    d = (m[L.MAIN] - m[f"{L.MAIN}_h"]).abs(); ok("... and the same grades but where a 2024 man stood outside lab.py's fence", d.max() < 1e-9 and (m[L.MAIN].isna() == m[f"{L.MAIN}_h"].isna()).all(), d.describe().to_dict())
    ok("a lock that was changed stops it", "isn't the file" in bad, bad)
    # the rule, on rows made up
    def made(y, parts): return pd.DataFrame([dict(yr=y, id=f"{y}-{pos}{i}", pos=pos, k=k, side="BUY", **{c: v for c in (*L.AFTER, "late")}) for pos, k, vs in parts for i, v in enumerate(vs)])
    q = lambda *s: verdict(*s, lambda _: None); good, even = [1.0] * 30 + [-1.0] * 10, [1.0] * 20 + [-1.0] * 20
    ok("a good class: shown; late ones level: not shown", q(made(2024, [("WR", 4, [1, 1, 1, 1, -1])]), made(2020, [("WR", 6, good), ("RB", 12, even)])) == (True, False))
    ok("late ones good too: shown", q(made(2024, [("WR", 4, [1, 1, 1, 1, -1])]), made(2020, [("WR", 6, good), ("RB", "e", good)])) == (True, True)); ok("the class goes the other way: no card, and no late one either", q(made(2024, [("RB", 10, [1, 1, -1, -1, -1])]), made(2020, [("WR", 6, good), ("RB", "e", good)])) == (False, False))
    ok("just level is enough", q(made(2024, [("RB", 10, [1, 1, -1, -1])]), made(2020, [("WR", 6, good)]))[0]); ok("three rookies can't say no", q(made(2024, [("RB", 8, [-1, -1, -1])]), made(2020, [("WR", 6, good)]))[0]); ok("all classes level: no card, whatever 2024 says", not q(made(2024, [("RB", 8, [1, 1, 1, 1])]), made(2020, [("WR", 6, even)]))[0])
    four = lambda pos, right: pd.concat([made(2024, [(pos, k, [1.0 if right else -1.0])]) for k in EARLY])      # one man flagged at all four moments
    ok("one man flagged four times is one man: 4 of 7 moments right but 1 rookie in 4 is no card; 3 of 4 rookies right on 3 of 7 moments isn't one either", not q(pd.concat([four("WR", True), made(2024, [("RB", 8, [-1, -1, -1])])]), made(2020, [("WR", 6, good)]))[0] and not q(pd.concat([four("WR", False), made(2024, [("RB", 8, [1, 1, 1])])]), made(2020, [("WR", 6, good)]))[0])
    ok("... and both ways right is", q(pd.concat([four("WR", True), made(2024, [("RB", 8, [1, -1, 1])])]), made(2020, [("WR", 6, good)]))[0])
    ok("a quarterback's or a tight end's miss doesn't count", q(made(2024, [("RB", 8, [1, 1, 1, 1]), ("QB", 8, [-1] * 9), ("TE", 8, [-1] * 9)]), made(2020, [("WR", 6, good)]))[0])
    go = lambda *s: subprocess.run([sys.executable, "-W", "ignore", os.path.abspath(__file__), *s], capture_output=True, text=True).stderr; ok("no word, or another one, runs nothing", all("One run, in January" in go(*s) for s in ((), (repo, folder), (repo, folder, "--real"), (repo, folder, "x", "--reel"))))
    with tempfile.TemporaryDirectory() as t: open(f"{t}/games.csv", "w").write("game_type,season,home_score\nREG,2026,20\nREG,2026,\n"); s = go(repo, folder, t, "--real"); ok("before the season is final, or before it is committed, the real run stops", "isn't final" in s or "commit the plan" in s, s[-200:])
    print(f"{n} failed"); sys.exit(n > 0)


if __name__ == "__main__": main()
