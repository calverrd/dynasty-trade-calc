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
ok("a man drafted in 2024 can be kept out", L.against(b, d0, "12 months", "me", set(), yes) == L.against(b, d0, "12 months", "me", {"new"}))
ok("fewer than four similar men: no grade", L.against(b, d0, "12 months", "me", {f"p{i}" for i in range(1, 8)} | {"new"}) is None)
ok("no file a year on: no grade", L.against(b, d0, "6 months", "me", set()) is None)
g1 = L.Book({d0: A, d1: Z[Z.id != "me"]}); g2 = L.Book({d0: A, d1: Z[~Z.id.isin(["me", "p1", "p2", "p3", "p4"])]}); g3 = L.Book({d0: A, d1: Z[~Z.id.isin(["p1", "p2", "p3", "p4", "p5"])]})
ok("off the list alone: he lost", L.against(g1, d0, "12 months", "me", {"new"}) < -7)
ok("off the list with half of them: level", L.against(g2, d0, "12 months", "me", {"new"}) == 0)
ok("still on it when most of them aren't: he won", L.against(g3, d0, "12 months", "me", {"new"}) > 5)
r, lo, hi = L.rate([1, 1, 1, -1], ["a", "a", "a", "b"]); ok("players are drawn, not rows", lo == 0 and hi == 1 and r == .75, (r, lo, hi)); ok("level counts as half", L.half(pd.Series([0., 1., -1.])) == .5)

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
    k = os.path.join(t, "k"); os.makedirs(os.path.join(k, "out")); shutil.copy("lab.py", k); open(os.path.join(k, "out", "lab.txt"), "w").write("x")
    x = subprocess.run([sys.executable, "-W", "ignore", os.path.join(k, "lab.py"), REPO, FOLDER, "--real"], capture_output=True, text=True); ok("the real run is made once", x.returncode != 0 and "already" in x.stderr and not x.stdout)
print(f"{n - bad} of {n} passed"); sys.exit(bool(bad))
