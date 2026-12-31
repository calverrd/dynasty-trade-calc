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
ok("no man drafted in 2024 or later among the risers", (Q.draft_year < 2024).all() and Q.y.max() == 2025)
ok("tight ends only at the season's end, quarterbacks from their 12th game", set(O[O.pos == "TE"].k) == {"e"} and set(O[O.pos == "QB"].k) == {12, 14, "e"})
ok("every price is from the Tuesday after the game or later, and at most 13 days (35 at the end)", all(0 <= (r.x - r.d).days <= (35 if r.k == "e" else 13) for r in T.itertuples()))
ok("the Tuesday is right: Week 4 of 2021 ended Oct 4, Week 1 of 2023 on Sep 11", L.tuesday(2021, 4) == dt.date(2021, 10, 5) and L.tuesday(2023, 1) == dt.date(2023, 9, 12))
ok("each price is that man's in that file", all(abs(book.days[r.x].set_index("id").lv[r.id] - r.lv) < 1e-12 for r in T.sample(60, random_state=1).itertuples()))
ALL = pd.concat(days.values()); two = [i for i, g in ALL.groupby("id") if g.key.nunique() > 1]
ok("a man listed under two names is one man (Gabe Davis, Josh Palmer, Ken Walker among them)", {"gabedavis", "gabrieldavis"} <= set(ALL[ALL.id == book.names[("gabedavis", "WR")]].key) and len(two) > 10, len(two))
ok("and rookies found by either name", {"gabedavis", "gabrieldavis"} & set(T.key) != set() and any(k in set(T.key) for k in ("joshpalmer", "joshuapalmer")))
ok("one row a file for each man", all(not d.id.duplicated().any() for d in days.values()))

# the plan's own numbers, so none of them can move without the plan
ok("the numbers are the plan's", (L.TOP, L.CUT, L.NEAR, L.DR, L.DA, L.LEAST, L.KEEP, L.LOOKS, L.DRAWS, L.MAIN) == (250, 10, 8, 30, 3, 4, .5, 3, 10000, "12 months") and L.AFTER == {"6 weeks": (42, 14), "6 months": (182, 28), "12 months": (364, 28)} and (L.LATE, L.REST) == ((42, 14), (322, 28)) and L.HEAD == {"QB": 20, "RB": 14, "WR": 14, "TE": 12})
f = {s: T[T.gap * w >= 10] for s, w in (("BUY", 1), ("SELL", -1))}; ok("149 buys of 55 rookies, 107 sells of 40; 423 risers of 271 players: as the plan says", {s: (len(v), v.id.nunique()) for s, v in f.items()} == {"BUY": (149, 55), "SELL": (107, 40)} and (int(Q.up.sum()), Q[Q.up].id.nunique()) == (423, 271), ({s: (len(v), v.id.nunique()) for s, v in f.items()}, int(Q.up.sum()), Q[Q.up].id.nunique()))
ok("priced among the first 250, and some near the line", 240 < T["rank"].max() <= 250, T["rank"].max()); e_ = O[(O.k == "e") & (O.yr == 2022)]; ok("the season's end of 2022 is the Tuesday after Week 18 (Jan 10, 2023)", set(e_.d) == {dt.date(2023, 1, 10)}, set(e_.d))
src = {q: pd.read_csv(f"{REPO}/scripts/backtests/rookies_v2/{q.lower()}_ahead.csv").set_index(["yr", "pick"]) for q in L.POS}; ok("the odds are the tab's at its main marks: 14 for backs and receivers, 12 tight ends, 20 quarterbacks", all(r.o == src[r.pos].loc[(r.yr, r.pick), f"{r.k}_{dict(QB=20, RB=14, WR=14, TE=12)[r.pos]}"] for r in O.sample(400, random_state=4).itertuples()))

# what his price says
U = T.copy(); m = U.pos == "TE"; U.loc[m, "o"] = 100 - U.loc[m, "o"]; V = L.said(U.drop(columns=["pr", "gap"])); ok("a position's prices are read off that position alone", np.allclose(V[~m].pr, T[~m].pr) and not np.allclose(V[m].pr, T[m].pr)); m = U.k == "e"; U = T.copy(); U.loc[m, "o"] = 100 - U.loc[m, "o"]; V = L.said(U.drop(columns=["pr", "gap"])); w = [np.abs(V[T.k == k].pr - T[T.k == k].pr).mean() for k in (4, "e")]; ok("... and moves with the point of the season", w[1] > 2 * w[0], w)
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
BA = made([("me", "me", "WR", 22., 2021, 50, 8.0)] + [(f"s{i}", f"s{i}", "WR", 22., 2021, 60 + i, 8.0) for i in range(8)] + [(f"o{i}", f"o{i}", "WR", 25., 2018, 41 + i, 8.0) for i in range(8)]); ok("nearest in place and age together: eight men his age 10 to 17 places off, not eight three years older and closer", abs(L.against(L.Book({d0: BA, d1: BA.assign(lv=np.where(BA.id.str.startswith("o"), 20., np.where(BA.id == "me", 8.5, 8.)))}), d0, "12 months", "me", set()) - .5) < 1e-9)
ok("the guard itself: 2023 is read, 2024 isn't, a man with no draft year is", list(L.old(np.array([2023., 2024., 2026., np.nan]))) == [True, False, False, True])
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
lt = lambda v: L.points(syn(100, 64, late=v), level, 1)[5]; ls = lambda v: L.points(syn(100, 36, late=v), level, -1)[5]; ok("six weeks later a call keeps half its lead: 64 of 100 needs 57 then, 36 needs 43; caught up (50) fails", (lt(57), lt(56), lt(50), ls(43), ls(44), ls(50)) == (True, False, False, True, False, False), (lt(57), lt(56), lt(50), ls(43), ls(44), ls(50)))
q = buy.copy(); q["pos"] = np.where(q.pos == "WR", "RB", "WR"); q[L.MAIN] = np.where(q.pos == "RB", 1., np.where(np.arange(100) // 10 % 5 < 2, 1., -1.)); ok("receivers under half: fails on that too", only(L.points(q, level, 1), 4), L.points(q, level, 1))
ok("the 5% is shared by three looks: 59 of 100 clears 5% and not a third of it", only(L.points(syn(100, 59), level, 1), 0) and np.percentile(np.random.default_rng(1).binomial(100, .59, 20000) / 100, 5) > .5 and abs(L.TAIL - 5 / 3) < 1e-9, L.points(syn(100, 59), level, 1)); ok("a SELL is judged by its high end: 45 of 100 isn't enough", only(L.points(syn(100, 45), level, -1), 0), L.points(syn(100, 45), level, -1))
q = buy.copy(); q[L.MAIN] = np.where(q.yr < 2022, 1., np.where(q.id % 20 < 10, 1., -1.)); q.loc[q.yr >= 2022, L.MAIN] = np.where(q[q.yr >= 2022].index // 5 % 5 < 2, 1., -1.); ok("three classes of five aren't enough", only(L.points(q, level, 1), 1), L.points(q, level, 1))
ok("no better than the rookies who weren't flagged: fails on that", only(L.points(buy, syn(100, 70), 1), 2) and only(L.points(sell, syn(100, 30), -1), 2)); ok("six months the other way: fails on that", only(L.points(syn(100, 64, six=45), level, 1), 3) and only(L.points(syn(100, 36, six=55), level, -1), 3))
q = buy.copy(); q[L.MAIN] = np.where(q.pos == "WR", 1., np.where(np.arange(100) // 10 % 5 < 2, 1., -1.)); ok("backs under half: fails on that", only(L.points(q, level, 1), 4), L.points(q, level, 1)); ok("bought six weeks later it's under half: fails on that", only(L.points(syn(100, 64, late=45), level, 1), 5) and only(L.points(syn(100, 36, late=55), level, -1), 5))
ok("the twelve months decide, whatever six months say", not L.points(syn(100, 50, six=90, late=90), level, 1)[0])
ok("the chip's three points, one at a time", all(L.points3(buy)) and only(L.points3(syn(100, 59)), 0) and only(L.points3(syn(100, 64, six=45)), 2)); ok("... six months at half is enough, under it isn't", L.points3(syn(100, 64, six=50))[2] and not L.points3(syn(100, 64, six=49))[2]); q = buy.copy(); q[L.MAIN] = np.where(q.y < 2022, 1., np.where(np.arange(100) // 5 % 5 < 2, 1., -1.)); ok("... three seasons of five aren't three quarters", only(L.points3(q), 1), L.points3(q))
# the chip itself, against its rule
ktc = sorted([(p.get("superflexValues") or {}).get("value") or 0 for p in __import__("json").load(open(f"{REPO}/ktc.json"))["players"] if p.get("position") in L.POS], reverse=True); z = Q.sample(300, random_state=2); on = lambda r: ktc[min(int(r) - 1, len(ktc) - 1)]
ok("up 15% or more in 30 days, at 300 or more, past the deep leagues' rosters", all(bool(r.up) == (100 * (on(r.rank_) / on(r.was) - 1) >= 15) and on(r.rank_) >= 300 and r.pr > {"QB": 53, "RB": 92, "WR": 118, "TE": 50}[r.pos] for r in z.rename(columns={"rank": "rank_"}).itertuples()) and 0 < Q.up.sum() < len(Q)); ok("... at four moments a season", set(Q.w) == {4, 8, 12, 16} and set(Q.y) == {2019, 2021, 2022, 2023, 2024, 2025})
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

# who may stand beside a flagged man, in the calls themselves: later prices are planted by who he is, never graded as they are
class Tilt(L.Book):
    """every man's later price as dealt, plus 50 for the men in `who`"""
    def __init__(self, days, who): super().__init__(days, 5); self.who = who
    def change(self, d, name):
        new = (d, name) not in self.memo; a = super().change(d, name)
        if new and a is not None: a["ch"] = a.ch + 50. * a.id.isin(self.who)
        return a
class Young(L.Book):
    """the same files with everybody drafted in 2024, so a guard that is on leaves nobody to stand beside"""
    def table(self, d, name):
        t = super().table(d, name)
        for p in ([] if t is None else [k for k in t if k != "at"]): t[p]["year"] = np.full(len(t[p]["year"]), 2024.)
        return t
hz = [*L.AFTER, "late"]; g0 = L.graded(T, book); y0 = L.graded(T, Young(days, 5)); ok("nobody drafted in 2024 or later stands beside a rookie, at any horizon or six weeks later", g0[hz].notna().any().all() and y0[hz].isna().all().all(), y0[hz].notna().sum().to_dict())
q0 = L.grade3(Q, book); y3 = L.grade3(Q, Young(days, 5)); ok("... nor beside a riser", q0[list(L.AFTER)].notna().any().all() and y3[list(L.AFTER)].isna().all().all(), y3[list(L.AFTER)].notna().sum().to_dict())
fl = g0[g0.side != ""]; big = fl.groupby("x").size().sort_values(ascending=False).index[:6]; w = []
for x in big: q = T[T.x == x]; h = Tilt(days, set(fl[fl.x == x].id)); a, b = L.graded(q, h), g0.loc[q.index]; w += [abs(a.loc[i, c] - b.loc[i, c] - 50) < 1e-6 or a.loc[i, c] == b.loc[i, c] == 0 for c in hz for i in q.index if b.loc[i, "side"] and b.loc[i, c] == b.loc[i, c]]
ok("a flagged man never stands beside another, six weeks later either", len(w) > 60 and all(w), (len(w), sum(w))); w = []
for x in Q[Q.up].groupby("x").size().sort_values(ascending=False).index[:4]: q = Q[Q.x == x]; a, b = L.grade3(q, Tilt(days, set(q[q.up].id))), q0.loc[q.index]; w += [abs(a.loc[i, c] - b.loc[i, c] - 50) < 1e-6 or a.loc[i, c] == b.loc[i, c] == 0 for c in L.AFTER for i in q[q.up].index if b.loc[i, c] == b.loc[i, c]]
ok("nor a riser beside another", len(w) > 60 and all(w), (len(w), sum(w)))
z = book.days[big[0]]; i_ = fl[(fl.x == big[0]) & fl[L.MAIN].notna()].iloc[0]; oth = set(z[z.pos != i_.pos].id); a = L.graded(T[(T.x == big[0]) & (T.pos == i_.pos)], Tilt(days, oth)); ok("nor a man of another position", np.allclose(a[hz], g0.loc[a.index, hz], equal_nan=True) and not np.allclose(L.graded(T[(T.x == big[0]) & (T.pos == i_.pos)], Tilt(days, {i_.id}))[hz], g0.loc[a.index, hz], equal_nan=True))

# bad files and a second real run
with tempfile.TemporaryDirectory() as t:
    f = os.path.join(t, "p"); shutil.copytree(FOLDER, f); open(os.path.join(f, "2021-10-05_00000000.csv"), "w").close()
    x = subprocess.run([sys.executable, "-W", "ignore", "lab.py", REPO, f, "--counts"], capture_output=True, text=True); ok("an empty price file stops the run and is named", x.returncode != 0 and "2021-10-05_00000000.csv" in x.stderr, x.stderr[-200:])
    run = lambda f, *a: subprocess.run([sys.executable, "-W", "ignore", f, REPO, FOLDER, *a], capture_output=True, text=True); no = [run("lab.py", *a) for a in ((), ("--Real",), ("--shuffle", "3"), ("--dry",), ("--dry", "x"), ("--real", "1"), ("real",))]
    ok("any other word stops the run before a price is read", all(x.returncode and not x.stdout and "PLAN.md" in x.stderr for x in no), [(x.returncode, x.stdout[:80]) for x in no])
    d_ = os.path.join(t, "d"); os.makedirs(d_); shutil.copy("lab.py", d_); x = run(os.path.join(d_, "lab.py"), "--dry", "1"); ok("a dry run says it is one, and leaves nothing behind", x.returncode == 0 and x.stdout.startswith("SHUFFLED") and not os.path.exists(os.path.join(d_, "out")), x.stderr[-200:])
    k = os.path.join(t, "k"); g_ = lambda *q: subprocess.run(["git", "-C", k, "-c", "user.name=x", "-c", "user.email=x@users.noreply.github.com", *q], capture_output=True, text=True); h = os.path.join(k, "scripts/backtests/rookie_prices"); os.makedirs(h); f = os.path.join(h, "lab.py"); [shutil.copy(q, h) for q in ("lab.py", "PLAN.md")]; none = os.path.join(t, "none")
    for q in L.READS: os.makedirs(os.path.dirname(os.path.join(k, q)), exist_ok=True); shutil.copy(os.path.join(REPO, q), os.path.join(k, q))
    go = lambda repo=k: subprocess.run([sys.executable, "-W", "ignore", f, repo, none, "--real"], capture_output=True, text=True); a = go(); g_("init"); b = go(); g_("add", "."); g_("commit", "-m", "x", "--no-gpg-sign"); x = go(); ok("the real run waits for the commit, and starts after it with the commit and the price files in its stamp", all("commit the plan" in q.stderr and not q.stdout for q in (a, b)) and "commit the plan" not in x.stderr and x.stdout.startswith("stamp: rookie_prices/lab.py, commit") and "price files" in x.stdout, (a.stderr[-90:], b.stderr[-90:], x.stdout[:120], x.stderr[-120:]))
    w = []
    for q in ("scripts/backtests/rookie_prices/PLAN.md", "scripts/backtests/rookie_prices/lab.py", *L.READS): z = os.path.join(k, q); o_ = open(z).read(); open(z, "w").write(o_ + "\n"); w.append("commit the plan" in go().stderr); open(z, "w").write(o_)
    ok("... the plan's and the code's, and every file they read: the odds, the weeks, the chip's scale", len(w) == 11 and all(w) and "commit the plan" not in go().stderr, w); x = go(REPO); ok("... and not on another folder's files", "REPO has to be" in x.stderr and not x.stdout, x.stderr[-200:])
    g_("rm", "--cached", "ktc.json"); open(os.path.join(k, ".gitignore"), "w").write("ktc.json\n"); g_("add", ".gitignore"); g_("commit", "-m", "z", "--no-gpg-sign"); ok("... nor on a file git doesn't know", "commit the plan" in go().stderr)
    os.makedirs(os.path.join(h, "out")); open(os.path.join(h, "out", "lab.txt"), "w").write("x"); x = go(); ok("the real run is made once", x.returncode != 0 and "already" in x.stderr and not x.stdout)
print(f"{n - bad} of {n} passed"); sys.exit(bool(bad))
