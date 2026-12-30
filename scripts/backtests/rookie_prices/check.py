"""J81's self-test: python3 -W ignore check.py REPO PRICES. No real later price is printed or graded: later prices are shuffled or planted."""
import datetime as dt, os, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd
import lab as L
REPO, FOLDER = sys.argv[1:3]; n = bad = 0
def ok(what, c, x=""):
    global n, bad; n += 1; bad += not c; print(("ok   " if c else "FAIL ") + what + (f" :: {x}" if not c else ""))
days = L.load(FOLDER); book = L.Book(days, 5); O = L.odds(REPO); T = L.said(L.priced(O, book)); Q = L.risers(book, REPO)

# who is read
ok("only classes 2019-2023 have odds here", set(O.yr) == set(L.CLASSES))
ok("no man drafted in 2024 or later among the risers", (Q.draft_year < 2024).all() and Q.y.max() == 2024)
ok("tight ends only at the season's end, quarterbacks from their 12th game", set(O[O.pos == "TE"].k) == {"e"} and set(O[O.pos == "QB"].k) == {12, 14, "e"})
ok("every price is from the Tuesday after the game or later, and at most 13 days (35 at the end)", all(0 <= (r.x - r.d).days <= (35 if r.k == "e" else 13) for r in T.itertuples()))
ok("the Tuesday is right: Week 4 of 2021 ended Oct 4, Week 1 of 2023 on Sep 11", L.tuesday(2021, 4) == dt.date(2021, 10, 5) and L.tuesday(2023, 1) == dt.date(2023, 9, 12))
ok("each price is that man's in that file", all(abs(book.days[r.x].set_index("id").lv[r.id] - r.lv) < 1e-12 for r in T.sample(60, random_state=1).itertuples()))
ALL = pd.concat(days.values()); two = [i for i, g in ALL.groupby("id") if g.key.nunique() > 1]
ok("a man listed under two names is one man (Gabe Davis, Josh Palmer, Ken Walker among them)", {"gabedavis", "gabrieldavis"} <= set(ALL[ALL.id == book.names[("gabedavis", "WR")]].key) and len(two) > 10, len(two))
ok("and rookies found by either name", {"gabedavis", "gabrieldavis"} & set(T.key) != set() and any(k in set(T.key) for k in ("joshpalmer", "joshuapalmer")))
ok("one row a file for each man", all(not d.id.duplicated().any() for d in days.values()))

# what his price says
U = T.copy(); m = U.yr == 2022; U.loc[m, "o"] = 100 - U.loc[m, "o"]; V = L.said(U.drop(columns=["pr", "gap"]))
ok("a class's own odds never enter what its prices say", np.allclose(V[m].pr, T[m].pr) and not np.allclose(V[~m].pr, T[~m].pr))
ok("a higher price says higher odds, at every position", all(np.corrcoef(g.lv, g.pr)[0, 1] > .6 for _, g in T.groupby("pos")))
c = [int((T.gap >= x).sum()) for x in (5, 8, 10, 12, 15, 20)] + [int((T.gap <= -x).sum()) for x in (5, 8, 10, 12, 15, 20)]
ok("every cut moves somebody, both ways", len(set(c[:6])) == 6 and len(set(c[6:])) == 6 and min(c) > 0, c)

# beside similar men, by hand
d0, d1 = dt.date(2021, 10, 5), dt.date(2022, 10, 4)
def made(rows): return pd.DataFrame(rows, columns=["id", "key", "pos", "age", "draft_year", "rank", "lv"])
A = made([("me", "me", "WR", 22., 2021, 50, 8.0)] + [(f"p{i}", f"p{i}", "WR", 23., 2020, 50 + i, 8.0) for i in range(1, 11)] + [("far", "far", "WR", 23., 2020, 95, 8.), ("old", "old", "WR", 30., 2013, 51, 8.), ("rb", "rb", "RB", 22., 2021, 50, 8.), ("new", "new", "WR", 22., 2024, 50, 8.)])
Z = A.copy(); Z["lv"] = 8.0; Z.loc[Z.id == "me", "lv"] = 8.5; Z.loc[Z.id.isin(["far", "old", "rb", "new"]), "lv"] = 20.; Z.loc[Z.id == "p1", "lv"] = 9.
b = L.Book({d0: A, d1: Z}); yes = lambda y: ~(y >= 2024)
ok("his change less the middle one of the eight nearest", abs(L.against(b, d0, "12 months", "me", {"new"}) - .5) < 1e-12)
ok("the eight nearest are the eight nearest", abs(L.against(L.Book({d0: A, d1: Z.assign(lv=np.where(Z.id.isin(["p9", "p10"]), 30, Z.lv))}), d0, "12 months", "me", {"new"}) - .5) < 1e-12)
B16 = made([("me", "me", "WR", 22., 2021, 50, 8.0)] + [(f"q{i}", f"q{i}", "WR", 22., 2020, 50 + i, 8.0) for i in range(1, 17)]); Z16 = B16.assign(lv=[8.5] + [8 + .1 * i for i in range(1, 17)])
ok("... whatever they did later: not the ones who gained most, or least", abs(L.against(L.Book({d0: B16, d1: Z16}), d0, "12 months", "me", set()) - (.5 - .45)) < 1e-9 and abs(L.against(L.Book({d0: B16, d1: Z16.assign(lv=[8.5] + [9.7 - .1 * i for i in range(1, 17)])}), d0, "12 months", "me", set()) - (.5 - 1.25)) < 1e-9)
ok("a man drafted in 2024 can be kept out", L.against(b, d0, "12 months", "me", set(), yes) == L.against(b, d0, "12 months", "me", {"new"}))
ok("fewer than four similar men: no grade", L.against(b, d0, "12 months", "me", {f"p{i}" for i in range(1, 8)} | {"new"}) is None)
ok("no file a year on: no grade", L.against(b, d0, "6 months", "me", set()) is None)
g1 = L.Book({d0: A, d1: Z[Z.id != "me"]}); g2 = L.Book({d0: A, d1: Z[~Z.id.isin(["me", "p1", "p2", "p3", "p4"])]}); g3 = L.Book({d0: A, d1: Z[~Z.id.isin(["p1", "p2", "p3", "p4", "p5"])]})
ok("off the list alone: he lost", L.against(g1, d0, "12 months", "me", {"new"}) < -7)
ok("off the list with half of them: level", L.against(g2, d0, "12 months", "me", {"new"}) == 0)
ok("still on it when most of them aren't: he won", L.against(g3, d0, "12 months", "me", {"new"}) > 5)
# bought six weeks later: a price that was slow has caught up by then
d6 = d0 + dt.timedelta(days=42); M6 = B16.assign(lv=[8.5] + [8.] * 16); b6 = L.Book({d0: B16, d6: M6, d1: M6}); ok("he gained in six weeks and nothing after: right at the flag, level six weeks later", abs(L.against(b6, d0, "12 months", "me", set()) - .5) < 1e-9 and L.later(b6, d0, "me", set()) == 0)
b6 = L.Book({d0: B16, d6: B16, d1: M6}); ok("... all of it after: right both times", abs(L.later(b6, d0, "me", set()) - .5) < 1e-9); ok("... not listed six weeks later: nobody could buy him, no grade", L.later(L.Book({d0: B16, d6: M6[M6.id != "me"], d1: M6}), d0, "me", set()) is None)
ok("the horizons: 12 months decides; six weeks later runs to the same day", L.MAIN == "12 months" and L.AFTER["12 months"] == (364, 28) and L.LATE[0] + L.REST[0] == 364)
r, lo, hi = L.rate([1, 1, 1, -1], ["a", "a", "a", "b"]); ok("players are drawn, not rows", lo == 0 and hi == 1 and r == .75, (r, lo, hi)); ok("level counts as half", L.half(pd.Series([0., 1., -1.])) == .5)

# the pass rule, a point at a time: made-up rookies, one row each, spread evenly over five classes and two positions
def syn(n, up, **col):
    """n rookies, `up` of them right; col: how many are right on another column"""
    v = lambda k: np.where((np.arange(n) * 7919 % n) < k, 1., -1.); q = pd.DataFrame(dict(id=np.arange(n), yr=2019 + np.arange(n) % 5, pos=np.where(np.arange(n) // 5 % 2, "RB", "WR"), y=2019 + np.arange(n) % 5)); q[L.MAIN] = v(up)
    for c in ("6 months", "late"): q[c] = v(col.get(c.split()[0] if c == "late" else "six", up))
    return q
only = lambda p, i: [k for k, v in enumerate(p) if not v] == [i]; level = syn(100, 50); buy, sell = syn(100, 64), syn(100, 36)
ok("a clear edge passes all six, bought or sold", all(L.points(buy, level, 1)) and all(L.points(sell, level, -1))); ok("a BUY's edge isn't a SELL, nor the other way", not L.points(buy, level, -1)[0] and not L.points(sell, level, 1)[0])
ok("the 5% is shared by three looks: 59 of 100 clears 5% and not a third of it", only(L.points(syn(100, 59), level, 1), 0) and np.percentile(np.random.default_rng(1).binomial(100, .59, 20000) / 100, 5) > .5 and abs(L.TAIL - 5 / 3) < 1e-9, L.points(syn(100, 59), level, 1)); ok("a SELL is judged by its high end: 45 of 100 isn't enough", only(L.points(syn(100, 45), level, -1), 0), L.points(syn(100, 45), level, -1))
q = buy.copy(); q[L.MAIN] = np.where(q.yr < 2022, 1., np.where(q.id % 20 < 10, 1., -1.)); q.loc[q.yr >= 2022, L.MAIN] = np.where(q[q.yr >= 2022].index // 5 % 5 < 2, 1., -1.); ok("three classes of five aren't enough", only(L.points(q, level, 1), 1), L.points(q, level, 1))
ok("no better than the rookies who weren't flagged: fails on that", only(L.points(buy, syn(100, 70), 1), 2) and only(L.points(sell, syn(100, 30), -1), 2)); ok("six months the other way: fails on that", only(L.points(syn(100, 64, six=45), level, 1), 3) and only(L.points(syn(100, 36, six=55), level, -1), 3))
q = buy.copy(); q[L.MAIN] = np.where(q.pos == "WR", 1., np.where(np.arange(100) // 10 % 5 < 2, 1., -1.)); ok("backs under half: fails on that", only(L.points(q, level, 1), 4), L.points(q, level, 1)); ok("bought six weeks later it's under half: fails on that", only(L.points(syn(100, 64, late=45), level, 1), 5) and only(L.points(syn(100, 36, late=55), level, -1), 5))
ok("the twelve months decide, whatever six months say", not L.points(syn(100, 50, six=90, late=90), level, 1)[0])
ok("the chip's three points, one at a time", all(L.points3(buy)) and only(L.points3(syn(100, 59)), 0) and only(L.points3(syn(100, 64, six=45)), 2)); q = buy.copy(); q[L.MAIN] = np.where(q.y < 2022, 1., np.where(np.arange(100) // 5 % 5 < 2, 1., -1.)); ok("... three seasons of five aren't three quarters", only(L.points3(q), 1), L.points3(q))
# the chip itself, against its rule
ktc = sorted([(p.get("superflexValues") or {}).get("value") or 0 for p in __import__("json").load(open(f"{REPO}/ktc.json"))["players"] if p.get("position") in L.POS], reverse=True); z = Q.sample(300, random_state=2); on = lambda r: ktc[min(int(r) - 1, len(ktc) - 1)]
ok("up 15% or more in 30 days, at 300 or more, past the deep leagues' rosters", all(bool(r.up) == (100 * (on(r.rank_) / on(r.was) - 1) >= 15) and on(r.rank_) >= 300 and r.pr > {"QB": 53, "RB": 92, "WR": 118, "TE": 50}[r.pos] for r in z.rename(columns={"rank": "rank_"}).itertuples()) and 0 < Q.up.sum() < len(Q)); ok("... at four moments a season", set(Q.w) == {4, 8, 12, 16} and set(Q.y) <= set(range(2019, 2025)))
ok("... against the price of 30 days before", all(abs(book.days[book.near(r.x - dt.timedelta(days=30), 10)].set_index("id")["rank"][r.id] - r.was) < 1e-9 for r in Q.sample(40, random_state=3).itertuples()))
# the trial really deals: other men's changes, from the same corner of the list, the same deal for every horizon
R0 = L.Book(days); x0 = dt.date(2021, 10, 5) if dt.date(2021, 10, 5) in days else book.first(dt.date(2021, 10, 5), 13); a, z = R0.change(x0, L.MAIN), book.change(x0, L.MAIN); a = a.assign(band=a.groupby("pos")["rank"].rank(method="first").sub(1) // 12)
ok("the trial deals the later prices to other men", (a.ch.values != z.ch.values).mean() > .8, (a.ch.values != z.ch.values).mean()); ok("... among the twelve around each at his position", all(np.allclose(np.sort(a.ch.values[j]), np.sort(z.ch.values[j])) for j in a.groupby(["pos", "band"]).indices.values()))
six = (R0.change(x0, "6 months"), book.change(x0, "6 months")); w = [(int(np.flatnonzero(np.isclose(a.ch.values[j], z.ch.values[i]))[0]), int(np.flatnonzero(np.isclose(six[0].ch.values[j], six[1].ch.values[i]))[0])) for j in a.groupby(["pos", "band"]).indices.values() for i in j if len(set(np.round(a.ch.values[j], 9))) == len(j) == len(set(np.round(six[0].ch.values[j], 9)))]; ok("... the same man's at six months and at twelve", len(w) > 50 and all(p == q for p, q in w), len(w))

# planted: a man the odds like more than his price does gains. All three looks must find what is there, and call nothing the wrong way round
class Planted(L.Book):
    def __init__(self, days, who, by): super().__init__(days, 5); self.who, self.by = who, by
    def change(self, d, name):
        new = (d, name) not in self.memo; a = super().change(d, name)
        if new and a is not None: a["ch"] = a.ch * .3 + self.by * a.id.map(self.who).fillna(0.)
        return a
quiet = lambda s: None; g = T.groupby("id").gap.mean() / 10
up = L.graded(T, Planted(days, g, .6)); dn = L.graded(T, Planted(days, g, -.6))
a, z = L.look(up, "BUY", quiet), L.look(up, "SELL", quiet); ok("a planted edge passes, buys and sells", a["ok"] and z["ok"], (a, z))
a, z = L.look(dn, "BUY", quiet), L.look(dn, "SELL", quiet); ok("planted the wrong way round, neither passes", not a["ok"] and not z["ok"] and a["rate"] < .4 and z["rate"] > .6)
w = Q[Q.up].groupby("id").size() * 0 + 1.; ok("a planted riser edge passes, and backwards it fails", L.look3(Q.copy(), Planted(days, w, .5), quiet)["ok"] and not L.look3(Q.copy(), Planted(days, w, -.5), quiet)["ok"])
ok("flagged men are never a flagged man's comparison", all(L.against(book, r.x, L.MAIN, r.id, set(T[(T.x == r.x) & (T.gap.abs() >= 10)].id)) == r[L.MAIN] or np.isnan(r[L.MAIN]) for _, r in L.graded(T, book).query("side != ''").head(25).iterrows()))

# bad files and a second real run
with tempfile.TemporaryDirectory() as t:
    f = os.path.join(t, "p"); shutil.copytree(FOLDER, f); open(os.path.join(f, "2021-10-05_00000000.csv"), "w").close()
    x = subprocess.run([sys.executable, "-W", "ignore", "lab.py", REPO, f, "--counts"], capture_output=True, text=True); ok("an empty price file stops the run and is named", x.returncode != 0 and "2021-10-05_00000000.csv" in x.stderr, x.stderr[-200:])
    run = lambda f, *a: subprocess.run([sys.executable, "-W", "ignore", f, REPO, FOLDER, *a], capture_output=True, text=True); no = [run("lab.py", *a) for a in ((), ("--Real",), ("--shuffle", "3"), ("--dry",), ("--dry", "x"), ("--real", "1"), ("real",))]
    ok("any other word stops the run before a price is read", all(x.returncode and not x.stdout and "PLAN.md" in x.stderr for x in no), [(x.returncode, x.stdout[:80]) for x in no])
    k = os.path.join(t, "k"); g_ = lambda *q: subprocess.run(["git", "-C", k, "-c", "user.name=x", "-c", "user.email=x@users.noreply.github.com", *q], capture_output=True, text=True); os.makedirs(k); [shutil.copy(f, k) for f in ("lab.py", "PLAN.md")]; f = os.path.join(k, "lab.py")
    a = run(f, "--real"); g_("init"); b = run(f, "--real"); g_("add", "."); g_("commit", "-m", "x", "--no-gpg-sign"); open(os.path.join(k, "PLAN.md"), "a").write("x"); c = run(f, "--real"); ok("the real run waits for the commit, of the plan too", all("commit the plan" in x.stderr and not x.stdout for x in (a, b, c)), [x.stderr[-100:] for x in (a, b, c)])
    g_("commit", "-am", "y", "--no-gpg-sign"); x = subprocess.run([sys.executable, "-W", "ignore", f, REPO, os.path.join(t, "none"), "--real"], capture_output=True, text=True); ok("... and starts after it, with the commit in its stamp", "commit the plan" not in x.stderr and x.stdout.startswith("stamp: rookie_prices/lab.py, commit"), (x.stdout[:200], x.stderr[-200:]))
    os.makedirs(os.path.join(k, "out")); open(os.path.join(k, "out", "lab.txt"), "w").write("x"); x = run(f, "--real"); ok("the real run is made once", x.returncode != 0 and "already" in x.stderr and not x.stdout)
print(f"{n - bad} of {n} passed"); sys.exit(bool(bad))
