"""J81. Buying and selling rookies off the Rookies 2.0 odds against their price, and the 30-day riser chip. Rules: PLAN.md.
python3 -W ignore lab.py REPO PRICES [--counts | --dry SEED | --real]
PRICES: one csv per saved version of dynastyprocess/data's files/values-players.csv, named <commit date>_<sha>.csv.
--counts prints who would be flagged and reads no later price. --dry deals the later prices to the wrong men. --real runs once, and only from committed code; nothing else is taken for a run."""
import datetime as dt, glob, hashlib, json, os, re, subprocess, sys, unicodedata
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
POS = ("QB", "RB", "WR", "TE")
HEAD = {"QB": 20, "RB": 14, "WR": 14, "TE": 12}   # the tab's main marks (rookies_v2/ahead.json "head")
KS = (4, 6, 8, 10, 12, 14, "e")                   # after his team's 4th ... 14th game, and at the season's end
CLASSES = range(2019, 2024)                       # prices start in 2019; the classes of 2024 on stay shut
TOP = 250                                         # priced among the first 250 (12 teams of about 21): a man somebody trades for
CUT = 10                                          # points between his odds and what his price says: picked from --counts alone
NEAR, DR, DA, LEAST = 8, 30, 3, 4                 # similar men: the 8 nearest at his position, within 30 places and 3 years; 4 at least
AFTER = {"6 weeks": (42, 14), "6 months": (182, 28), "12 months": (364, 28)}   # days later, and how far off a saved file may be
MAIN = "12 months"
LATE = (42, 14); REST = (322, 28)                 # bought six weeks later instead: his price then, to the same day a year after the flag (364 - 42)
LOOKS = 3; TAIL = 5 / LOOKS                       # one-sided 5% shared by the three looks
DRAWS = 10000
DEEP = {"QB": 53, "RB": 92, "WR": 118, "TE": 50}  # past these a man is free in the deep leagues (scout_lists/lab.py)
RISE, FLOOR = 15, 300                             # the chip's own rule (index.html renderScout, NUMBERS N148)
A, B = 9.26091069, -0.02351263                    # log value on 2QB rank, read off DynastyProcess's own files. Every year's values are this line of the rank (2019 was saved without values)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s))


def load(folder):
    """every saved file: {date: rows}. Two on one day (14 of 352): the one whose commit id sorts last, which needn't be the later one. `id` is one man under every name he has been listed by (the source's own id)"""
    raw = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        if os.path.getsize(f) < 5000: sys.exit(f"{os.path.basename(f)} came down empty or cut short: fetch it again")
        q = pd.read_csv(f, encoding="utf-8-sig")
        q = q.rename(columns={"mergename": "player", "dyno2QBECR": "ecr_2qb"})
        if "draft_year" not in q or "ecr_2qb" not in q: continue
        q = q[q.pos.isin(POS)].copy()
        for c in ("ecr_2qb", "age", "draft_year"): q[c] = pd.to_numeric(q[c], errors="coerce")
        q = q[q.ecr_2qb.notna()]
        q["key"] = q.player.map(norm); q["fp"] = pd.to_numeric(q["fp_id"], errors="coerce") if "fp_id" in q else np.nan
        raw[dt.date.fromisoformat(os.path.basename(f)[:10])] = q
    ids = {}
    for q in raw.values():
        for k, p, i in q.loc[q.fp.notna(), ["key", "pos", "fp"]].itertuples(index=False): ids.setdefault((k, p), int(i))
    out = {}
    for d, q in raw.items():
        q["id"] = [str(int(i)) if i == i else str(ids.get((k, p), f"{k}-{p}")) for k, p, i in zip(q.key, q.pos, q.fp)]
        q = q.sort_values("ecr_2qb").drop_duplicates("id").reset_index(drop=True); q["rank"] = q.ecr_2qb.rank(method="first"); q["lv"] = A + B * q.ecr_2qb
        out[d] = q[["id", "key", "pos", "age", "draft_year", "rank", "lv"]]
    return out


class Book:
    """the saved files, with the later price of every man in one. shuffle: later prices dealt among men of one position and nearly one price"""
    def __init__(self, days, seed=None):
        self.days, self.dates, self.seed, self.memo, self.tabs = days, sorted(days), seed, {}, {}
        self.names = {(k, p): i for d in self.dates for i, k, p in days[d][["id", "key", "pos"]].itertuples(index=False)}   # any name he has had, to his id
    def first(self, d, within):
        for x in self.dates:
            if d <= x <= d + dt.timedelta(days=within): return x
        return None
    def near(self, d, off):
        c = [x for x in self.dates if abs((x - d).days) <= off]
        return min(c, key=lambda x: (abs((x - d).days), x)) if c else None
    def change(self, d, name):
        """log change of every man of file d by then; a man no longer listed ends at a value of 1"""
        if (d, name) not in self.memo:
            days, off = REST if name == "late" else AFTER[name]; l = self.near(d + dt.timedelta(days=days), off)
            if l is None: self.memo[(d, name)] = None
            else:
                a = self.days[d].merge(self.days[l][["id", "lv"]].rename(columns={"lv": "lv1"}), on="id", how="left")
                a["gone"] = a.lv1.isna(); a["ch"] = a.lv1.fillna(0).clip(lower=0) - a.lv
                if self.seed is not None:   # dealt among the 12 men around him at his position
                    g = np.random.default_rng([self.seed, d.toordinal()])      # one deal a file, so six weeks, six months and twelve go together, as they do in life
                    a["band"] = a.groupby("pos")["rank"].rank(method="first").sub(1) // 12
                    ch, gone = a.ch.values.copy(), a.gone.values.copy()
                    for h in a.groupby(["pos", "band"]).indices.values(): j = g.permutation(h); ch[h], gone[h] = a.ch.values[j], a.gone.values[j]
                    a["ch"], a["gone"] = ch, gone
                self.memo[(d, name)] = a
        return self.memo[(d, name)]
    def table(self, d, name):
        """the same by position, as arrays"""
        if (d, name) not in self.tabs:
            a = self.change(d, name); t = None
            if a is not None:
                t = {"at": {}}
                for p, g in a.groupby("pos"):
                    t[p] = {"id": g.id.values, "rank": g["rank"].values, "age": g.age.values, "ch": g.ch.values, "gone": g.gone.values, "year": g.draft_year.values}
                    t["at"].update({i: (p, n) for n, i in enumerate(g.id.values)})
            self.tabs[(d, name)] = t
        return self.tabs[(d, name)]


def against(book, d, name, i, off, keep=None):
    """man i's change after file d, less the middle one of the 8 men most like him (none in `off`, all in `keep` if given).
    Off the list together with at least half of them is level (0). None: no later file, or fewer than 4 such men"""
    t = book.table(d, name)
    if t is None: return None
    pos, me = t["at"][i]; q = t[pos]; dr = np.abs(q["rank"] - q["rank"][me]); da = np.abs(q["age"] - q["age"][me])
    ok = (dr <= DR) & (da <= DA) & np.array([k not in off and k != i for k in q["id"]])
    if keep is not None: ok &= keep(q["year"])
    j = np.flatnonzero(ok)
    if len(j) < LEAST: return None
    j = j[np.argsort(dr[j] / DR + da[j] / DA, kind="stable")[:NEAR]]
    return 0.0 if q["gone"][me] and q["gone"][j].mean() >= .5 else float(q["ch"][me] - np.median(q["ch"][j]))


old = lambda y: ~(y >= 2024)      # nobody drafted in 2024 or later is read, beside a man either


def later(book, x, i, flagged):
    """the same call made six weeks after file x, at that day's prices, against the men like him then: a slow expert's price has caught up by then"""
    l = book.near(x + dt.timedelta(days=LATE[0]), LATE[1])
    return None if l is None or i not in set(book.days[l].id) else against(book, l, "late", i, flagged, old)


def tuesday(y, week):
    """the Tuesday after week `week` of season y (Thursday opener after Labor Day)"""
    d = dt.date(y, 9, 1)
    while d.weekday(): d += dt.timedelta(days=1)
    return d + dt.timedelta(days=3 + 7 * (week - 1) + 5)


def odds(repo, src="ahead"):
    """one row a rookie and moment: the odds the tab shows once it has read his games. src "day": his draft-day odds at the same moments"""
    R = []
    for p in POS:
        z = pd.read_csv(f"{repo}/scripts/backtests/rookies_v2/{p.lower()}_ahead.csv"); w = pd.read_csv(f"{repo}/scripts/backtests/rookies_v2/{p.lower()}_weeks.csv")
        wk = {(r.yr, r.pick, r.k): int(r.week) for r in w.itertuples()}
        for r in z[z.yr.isin(CLASSES)].itertuples():
            row = z.loc[r.Index]
            for k in KS:
                if p == "TE" and k != "e": continue               # tight ends stand at draft-day odds until the season is over
                if p == "QB" and k != "e" and k < 12: continue    # quarterbacks until their 12th game
                week = 18 if k == "e" else wk.get((r.yr, r.pick, k))
                if week is None: continue
                R.append(dict(yr=r.yr, pick=r.pick, name=r.name, key=norm(r.name), pos=p, k=k, t=1.0 if k == "e" else k / 16, d=tuesday(r.yr, week), o=row[f"d_{HEAD[p]}" if src == "day" else f"{k}_{HEAD[p]}"]))
    return pd.DataFrame(R)


def priced(R, book):
    """his price then: the first file from the Tuesday after the game, up to 13 days on (35 at the season's end)"""
    rows = []
    for r in R.itertuples():
        x = book.first(r.d, 35 if r.k == "e" else 13)
        if x is None: continue
        q = book.days[x]; m = q[q.id == book.names.get((r.key, r.pos), "")]
        if len(m) != 1 or m["rank"].iloc[0] > TOP or not np.isfinite(m.age.iloc[0]): continue
        rows.append({**r._asdict(), "x": x, "rank": m["rank"].iloc[0], "lv": m.lv.iloc[0], "id": m.id.iloc[0], "age": m.age.iloc[0]})
    return pd.DataFrame(rows).drop(columns="Index")


lgt = lambda p: np.log(p / (1 - p)); inv = lambda z: 1 / (1 + np.exp(-z))


def said(T):
    """the odds a price like his has gone with, from the other classes: a line in log value, its height and slope moving with the season"""
    T = T.copy(); T["pr"] = np.nan
    X = lambda q: np.column_stack([np.ones(len(q)), q.lv, q.t, q.t * q.lv])
    for p in T.pos.unique():
        for y in T.yr.unique():
            tr, te = T[(T.pos == p) & (T.yr != y)], T[(T.pos == p) & (T.yr == y)]
            if te.empty: continue
            x = X(tr); m = x.mean(0); s = np.where(x.std(0) > 0, x.std(0), 1); m[0], s[0] = 0, 1
            z = (x - m) / s; b = np.linalg.solve(z.T @ z + np.diag([0, 1, 1, 1.0]), z.T @ lgt(tr.o.clip(.5, 99.5) / 100))
            T.loc[te.index, "pr"] = 100 * inv(((X(te) - m) / s) @ b)
    T["gap"] = T.o - T.pr
    return T


def graded(T, book, cut=CUT):
    """each row beside similar men who aren't flagged that day"""
    T = T.copy(); T["side"] = np.where(T.gap >= cut, "BUY", np.where(T.gap <= -cut, "SELL", ""))
    off = {x: set(g.id) for x, g in T[T.side != ""].groupby("x")}
    for name in AFTER:
        v = [against(book, x, name, i, off.get(x, set()), old) for x, i in zip(T.x, T.id)]
        T[name] = np.array([np.nan if z is None else z for z in v], float)
    T["late"] = np.array([np.nan if z is None else z for z in (later(book, x, i, off.get(x, set())) if s else None for x, i, s in zip(T.x, T.id, T.side))], float)
    return T


half = lambda v: ((v > 0) + .5 * (v == 0)).mean()      # level counts as half


def rate(v, who, draws=DRAWS, seed=1229):
    """share above 0, and its range when whole players are drawn again"""
    v = np.asarray(v, float); who = np.asarray(who); u, j = np.unique(who, return_inverse=True)
    n = np.bincount(j).astype(float); h = np.bincount(j, weights=(v > 0) + .5 * (v == 0)); g = np.random.default_rng(seed); c = g.integers(0, len(u), (draws, len(u)))
    s = h[c].sum(1) / n[c].sum(1)
    return h.sum() / n.sum(), np.percentile(s, TAIL), np.percentile(s, 100 - TAIL)


KEEP = .5                                         # point 6: bought six weeks later, a call keeps at least half of its lead over an even split (Fable's trials, Dec 30: a slow expert passes 2 of 59; "not under half" let 42 of 59 through)
NAMES = ("range clear of half", "4 of 5 classes", "beats the unflagged", "six months", "backs and receivers", "bought six weeks later")
def points(q, rest, sg, draws=DRAWS):
    """PLAN.md's six, for one side. sg: 1 for BUY, -1 for SELL, which is right when the share is under half"""
    r, lo, hi = rate(q[MAIN], q.id, draws); per = q.groupby("yr")[MAIN].apply(half); pp = [half(g[MAIN]) for p, g in q.groupby("pos") if p in ("RB", "WR")]; six, late = half(q["6 months"].dropna()), half(q["late"].dropna())
    return [bool(v) for v in (lo > .5 if sg > 0 else hi < .5, ((per - .5) * sg > 0).sum() >= 4, (r - half(rest[MAIN])) * sg > 0, (six - .5) * sg >= 0, all((v - .5) * sg >= 0 for v in pp), (late - .5) * sg >= KEEP * (r - .5) * sg - 1e-9)]


def look(T, side, say):
    q = T[(T.side == side) & T[MAIN].notna()]; rest = T[(T.side == "") & T[MAIN].notna()]; sg = 1 if side == "BUY" else -1
    r, lo, hi = rate(q[MAIN], q.id); r0 = half(rest[MAIN]); six = half(q["6 months"].dropna()); pts = points(q, rest, sg)
    per = q.groupby("yr")[MAIN].apply(half); up = int(((per - .5) * sg > 0).sum())
    say(f"{side}: {r:.0%} of {len(q)} ({q.id.nunique()} rookies) beat similar men over {MAIN} [{lo:.0%}, {hi:.0%}]; the rookies not flagged {r0:.0%} of {len(rest)}; median against similar men {np.expm1(q[MAIN].median()):+.0%}")
    say(f"   classes the right way {up} of {len(per)} ({', '.join(f'{y} {v:.0%} of {int((q.yr == y).sum())}' for y, v in per.items())}); by position {', '.join(f'{p} {half(g[MAIN]):.0%} of {len(g)}' for p, g in q.groupby('pos'))}")
    say("   " + "; ".join(f"{n} {half(q[n].dropna()):.0%} of {q[n].notna().sum()}, median {np.expm1(q[n].median()):+.0%}" for n in AFTER if n != MAIN) + f"; no {LEAST} similar men or no later file: {int(((T.side == side) & T[MAIN].isna()).sum())}")
    c = q.groupby("yr")[MAIN].agg([half, "size"]); w = rate(q[MAIN], q.yr); say(f"   bought six weeks later: {half(q['late'].dropna()):.0%} of {q['late'].notna().sum()}, median {np.expm1(q['late'].median()):+.0%}; whole classes drawn again instead of players [{w[1]:.0%}, {w[2]:.0%}]; without its biggest class ({c['size'].idxmax()}) {half(q[q.yr != c['size'].idxmax()][MAIN]):.0%}")
    say(f"   {'PASS' if all(pts) else 'fail on: ' + ', '.join(n for n, v in zip(NAMES, pts) if not v)}")
    return dict(side=side, rate=r, lo=lo, hi=hi, rest=r0, n=len(q), players=int(q.id.nunique()), classes=up, six=six, late=half(q["late"].dropna()), points=pts, ok=all(pts))


def risers(book, repo, y_to=2025):
    """the free men of the deep leagues at four moments a season, with the chip's own number on KTC's scale"""
    ktc = sorted([(p.get("superflexValues") or {}).get("value") or 0 for p in json.load(open(f"{repo}/ktc.json"))["players"] if p.get("position") in POS], reverse=True)
    on = lambda r: np.array([ktc[min(int(i) - 1, len(ktc) - 1)] for i in r], float); R = []
    for y in range(2019, y_to + 1):
        for w in (4, 8, 12, 16):
            x = book.first(tuesday(y, w), 13)
            b = None if x is None else book.near(x - dt.timedelta(days=30), 10)
            if b is None: continue
            q = book.days[x].merge(book.days[b][["id", "rank"]].rename(columns={"rank": "was"}), on="id"); q["pr"] = q.groupby("pos")["rank"].rank(method="first")
            q["now"], q["then"] = on(q["rank"]), on(q.was)
            q = q[(q.pr > q.pos.map(DEEP)) & (q.now >= FLOOR) & q.age.notna() & (q.draft_year < 2024)]
            R.append(q.assign(y=y, w=w, x=x, up=100 * (q.now / q.then - 1) >= RISE))
    return pd.concat(R, ignore_index=True)


def points3(q):
    """the chip's three"""
    per = q.groupby("y")[MAIN].apply(half); return [bool(v) for v in (rate(q[MAIN], q.id)[1] > .5, (per > .5).sum() >= int(np.ceil(.75 * len(per))), half(q["6 months"].dropna()) >= .5)]


def grade3(Q, book):
    """each riser beside similar free or rostered men who aren't risers that day"""
    Q = Q.copy(); off = {x: set(g[g.up].id) for x, g in Q.groupby("x")}
    for name in AFTER:
        v = [against(book, x, name, i, off[x], old) if u else None for x, i, u in zip(Q.x, Q.id, Q.up)]
        Q[name] = np.array([np.nan if z is None else z for z in v], float)
    return Q


def look3(Q, book, say):
    Q = grade3(Q, book); q = Q[Q.up & Q[MAIN].notna()]; r, lo, hi = rate(q[MAIN], q.id); per = q.groupby("y")[MAIN].apply(half); up = int((per > .5).sum()); pts = points3(q)
    say(f"RISER: {r:.0%} of {len(q)} ({q.id.nunique()} players) beat similar men over {MAIN} [{lo:.0%}, {hi:.0%}]; median {np.expm1(q[MAIN].median()):+.0%}; seasons above half {up} of {len(per)} ({', '.join(f'{y} {v:.0%} of {int((q.y == y).sum())}' for y, v in per.items())})")
    say("   " + "; ".join(f"{n} {half(q[n].dropna()):.0%} of {q[n].notna().sum()}, median {np.expm1(q[n].median()):+.0%}" for n in AFTER if n != MAIN) + "; by position " + ", ".join(f"{p} {half(g[MAIN]):.0%} of {len(g)}" for p, g in q.groupby("pos")))
    say(f"   {'PASS' if all(pts) else 'fail on: ' + ', '.join(n for n, v in zip(('range clear of half', 'three quarters of the seasons', 'six months'), pts) if not v)}")
    return dict(side="RISER", rate=r, lo=lo, hi=hi, n=len(q), players=int(q.id.nunique()), seasons=up, points=pts, ok=all(pts))


READS = [f"scripts/backtests/rookies_v2/{p.lower()}_{k}.csv" for p in POS for k in ("ahead", "weeks")] + ["ktc.json"]      # what a run reads from the repo
def ready(repo, git):
    """why the real run can't start, or "": the lab, the odds and the chip's scale have to be this repository's own, committed as they are"""
    top = git("rev-parse", "--show-toplevel")
    if top.returncode: return "commit the plan and the code first"
    if os.path.realpath(repo) != os.path.realpath(top.stdout.strip()): return f"REPO has to be the repository this lab is in ({top.stdout.strip()})"
    f = [HERE, *(os.path.join(repo, x) for x in READS)]; g = git("status", "--porcelain", "--", *f)
    if g.returncode or g.stdout.strip() or any(git("ls-files", "--error-unmatch", "--", x).returncode for x in (os.path.join(HERE, "lab.py"), os.path.join(HERE, "PLAN.md"), *f[1:])): return "commit the plan and the code first, and the files they read"
    return ""


def main():
    a = sys.argv[1:]; mode = a[2] if len(a) > 2 else ""
    if not (len(a) == 3 and mode in ("--counts", "--real") or len(a) == 4 and mode == "--dry" and a[3].isdigit()): sys.exit(__doc__)
    repo, folder = a[:2]; seed = int(a[3]) if mode == "--dry" else None; lines = []; say = lambda s: (print(s), lines.append(s)); git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True)
    if mode == "--real":
        if os.path.exists(os.path.join(OUT, "lab.txt")): sys.exit("out/lab.txt is there already: the real run is made once")
        if ready(repo, git): sys.exit(ready(repo, git))
        h = hashlib.sha256(); [h.update(os.path.basename(f).encode() + open(f, "rb").read()) for f in sorted(glob.glob(os.path.join(folder, "*.csv")))]
        say(f"stamp: rookie_prices/lab.py, commit {git('log', '-1', '--format=%h at %cI').stdout.strip()}; price files {h.hexdigest()[:12]}")
    book = Book(load(folder), seed); T = said(priced(odds(repo), book)); Q = risers(book, repo)
    say(f"{'SHUFFLED LATER PRICES, seed ' + str(seed) if mode == '--dry' else 'COUNTS ONLY' if mode == '--counts' else 'REAL'}: {len(book.dates)} price files {book.dates[0]} to {book.dates[-1]}; {len(T)} rookie moments, {T.id.nunique()} rookies of classes {T.yr.min()}-{T.yr.max()} priced in the first {TOP}; {len(Q)} free-man moments, {int(Q.up.sum())} of them risers ({Q[Q.up].id.nunique()} players), seasons {Q.y.min()}-{Q.y.max()}")
    if mode == "--counts":
        for c in (5, 8, 10, 12, 15, 20): say(f"   gap {c}+: buys {int((T.gap >= c).sum())} ({T[T.gap >= c].id.nunique()} rookies), sells {int((T.gap <= -c).sum())} ({T[T.gap <= -c].id.nunique()})")
        for s, f in (("buys", T.gap >= CUT), ("sells", T.gap <= -CUT)): say(f"   {s} by position {T[f].groupby('pos').size().to_dict()}, by class {T[f].groupby('yr').size().to_dict()}, by moment {T[f].groupby(T.k.astype(str)).size().to_dict()}")
        say(f"   correlation of odds with what the price says {T.o.corr(T.pr):.2f}; average gap {T.gap.mean():+.1f}, spread {T.gap.std():.1f}; risers by season {Q[Q.up].groupby('y').size().to_dict()} of {Q.groupby('y').size().to_dict()}")
        return T, Q
    T = graded(T, book); res = [look(T, "BUY", say), look(T, "SELL", say), look3(Q, book, say)]
    say("Reports, no verdict:")
    for c in (5, 15, 20):
        g = graded(T.drop(columns=["side"]), book, c); say(f"   gap {c}+: " + "; ".join(f"{s} {half(v[MAIN].dropna()):.0%} of {v[MAIN].notna().sum()} ({v.id.nunique()} rookies)" for s, v in g[g.side != ""].groupby("side")))
    D = graded(said(priced(odds(repo, "day"), book)), book); say("   the same with his draft-day odds: " + "; ".join(f"{s} {half(v[MAIN].dropna()):.0%} of {v[MAIN].notna().sum()} ({v.id.nunique()} rookies)" for s, v in D[D.side != ""].groupby("side")))
    say("   by moment: " + "; ".join(f"{s} " + ", ".join(f"{k}: {half(g[MAIN].dropna()):.0%} of {g[MAIN].notna().sum()}" for k, g in v.groupby(v.k.astype(str))) for s, v in T[T.side != ""].groupby("side")))
    if mode == "--real":
        os.makedirs(OUT, exist_ok=True); open(os.path.join(OUT, "lab.txt"), "w").write("\n".join(lines) + "\n"); json.dump(res, open(os.path.join(OUT, "lab.json"), "w"), indent=1)
    return T, Q


if __name__ == "__main__": main()
