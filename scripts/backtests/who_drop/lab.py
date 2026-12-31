"""J105. Scout's "Likely drop" and the trade card's cut: is the man the page names the cheapest one to lose? PLAN.md has the rule, filed first.
  python lab.py RAW --counts             the lists, the rosters and who would be named; no later result is read
  python lab.py RAW --dry all|band N [FROM]     N trials with what happened later dealt to other men: all = any bench man that day, band = a man of his position and nearly his price
  python lab.py RAW                      the real run, once: out/lab.txt and out/lab.json; stops if they are there or if the plan or this file isn't committed
RAW: fpecr.parquet (DynastyProcess's saved FantasyPros lists), db_playerids.csv, games.csv, stats_YYYY.csv (nflverse)."""
import collections, datetime as dt, json, os, subprocess, sys, time

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__)); SEASONS = range(2020, 2026); AFTER = (4, 8, 12); SHUT = 2024      # nobody drafted in 2024 or later is named or scored
TEAMS, SPOTS, DEALS, NOISE = 12, (21, 26), 20, .25      # N308: 12 teams of 21 and of 26 skill players (the owner's leagues roster about 313 in all), 20 deals of each a list, by its order with each place moved by about a quarter
CAPS = {"1QB": dict(QB=3, RB=10, WR=12, TE=4), "SF": dict(QB=5, RB=10, WR=12, TE=4)}      # N308: no team holds more
SLOTS = dict(QB=1, RB=2, WR=3, TE=1); FLEX = {"1QB": [("RB", "WR", "TE")], "SF": [("RB", "WR", "TE"), ("QB", "RB", "WR", "TE")]}
B = -.02351263      # a place on a list to a value: the slope of DynastyProcess's own files (rookie_prices/lab.py)
KEEP = 150          # N308: "worth keeping" a year (two for a rebuilder) on: among the first 150 of the dynasty list
USE = {"1QB": dict(QB=18., RB=10., WR=10., TE=8.), "SF": dict(QB=15., RB=10., WR=10., TE=8.)}      # N308: "would have helped": points a team game over the rest of this season (nextup's useful month; a quarterback 18 in a one-QB league)
LATER = {"contender": 364, "rebuilder": 728}; OFF = 28; LOOKS = 4; TAIL = 5 / LOOKS; DRAWS = 4000; PULL = .3
LISTS = {"1QB": ("dynasty-overall", "redraft-overall"), "SF": ("dynasty-op", "redraft-op")}      # the superflex redraft list stops in September each year: the one-QB one stands in, quarterbacks as they are
AGE = {      # index.html AGE_2Y, the page's 2-year age table
 "QB": [1.03, 1.01, 1.00, 0.99, 0.99, 0.99, 0.99, 0.99, 0.99, 0.93, 0.86, 0.80, 0.74, 0.69, 0.64], "RB": [1.03, 1.01, 0.95, 0.88, 0.84, 0.74, 0.71, 0.56, 0.56, 0.51, 0.46, 0.42, 0.38, 0.35, 0.31],
 "WR": [1.03, 1.01, 1.00, 1.00, 1.00, 0.95, 0.81, 0.79, 0.78, 0.75, 0.72, 0.62, 0.58, 0.55, 0.51], "TE": [1.03, 1.01, 1.00, 1.00, 0.99, 0.91, 0.88, 0.88, 0.88, 0.82, 0.77, 0.72, 0.67, 0.63, 0.59]}
POS = tuple(AGE); out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def age2y(pos, a):
    if not a or a != a: return 1.
    t = AGE[pos]; x = max(0., min(14., a - 21.5)); i = min(13, int(x)); return (t[i] + (t[i + 1] - t[i]) * (x - i)) * (.85 ** (a - 35) if a > 35 else 1)


def tuesday(y, week):
    d = dt.date(y, 9, 1)
    while d.weekday(): d += dt.timedelta(days=1)
    return d + dt.timedelta(days=3 + 7 * (week - 1) + 5)


def read(raw):
    """{kind: {date: {id: place among QB, RB, WR, TE}}}, and who everybody is"""
    want = {k for v in LISTS.values() for k in v}; d = pd.read_parquet(f"{raw}/fpecr.parquet", columns=["page_type", "scrape_date", "id", "pos", "ecr", "tm", "player"])
    d = d[d.page_type.isin(want) & d.pos.isin(POS) & d.ecr.notna()]; d = d.assign(day=pd.to_datetime(d.scrape_date).dt.date, id=d.id.astype(str)); L = collections.defaultdict(dict); who = {}
    for (k, day), g in d.sort_values("ecr").drop_duplicates(["page_type", "day", "id"]).groupby(["page_type", "day"]):
        L[k][day] = {i: n + 1 for n, i in enumerate(g.id)}
        for i, p, t, n in zip(g.id, g.pos, g.tm, g.player): who[(day, i)] = (p, t, n)
    ids = pd.read_csv(f"{raw}/db_playerids.csv", dtype=str); ids = ids[ids.fantasypros_id.notna()].drop_duplicates("fantasypros_id")
    bio = {r.fantasypros_id: (r.gsis_id, r.birthdate, float(r.draft_year) if r.draft_year == r.draft_year else np.nan, float(r.draft_ovr) if r.draft_ovr == r.draft_ovr else np.nan) for r in ids.itertuples()}
    return L, who, bio


FIX = {"JAC": "JAX", "LAR": "LA", "WSH": "WAS", "OAK": "LV", "SD": "LAC", "STL": "LA", "KCC": "KC", "NEP": "NE", "TBB": "TB", "SFO": "SF", "NOS": "NO", "GBP": "GB", "LVR": "LV"}; NONE = ("FA", "")      # a man without a team: every week counts
def club(t, y, play):
    t = "" if t != t or t is None else FIX.get(t, t)
    if t not in NONE and (y, t) not in play: sys.exit(f"unknown team {t!r} in {y}")
    return t
def games(raw):
    g = pd.read_csv(f"{raw}/games.csv", low_memory=False); g = g[(g.game_type == "REG") & g.season.isin(SEASONS)]; g = g.assign(day=pd.to_datetime(g.gameday).dt.date); first = g.groupby(["season", "week"]).day.min().to_dict(); play = collections.defaultdict(set)
    for y, w, h, a in zip(g.season, g.week, g.home_team, g.away_team): play[(y, FIX.get(h, h))].add(w); play[(y, FIX.get(a, a))].add(w)
    return first, play


def points(raw):
    P = {}
    for y in SEASONS:
        s = pd.read_csv(f"{raw}/stats_{y}.csv", usecols=["player_id", "week", "season_type", "fantasy_points_ppr", "carries", "targets", "attempts"], low_memory=False).fillna(0); s = s[s.season_type == "REG"]
        for i, w, p, c, t, a in zip(s.player_id, s.week, s.fantasy_points_ppr, s.carries, s.targets, s.attempts): P[(y, i, int(w))] = (p, c + t + a / 3)
    return P


def near(days, d, off):
    c = [x for x in days if abs((x - d).days) <= off]; return min(c, key=lambda x: (abs((x - d).days), x)) if c else None


def moments(L, first):
    """[(season, week, format, day of the list, first week still to play)]: the first list from the Tuesday after that week, up to 13 days on, long enough for the league"""
    o = []
    for f, (dy, rd) in LISTS.items():
        for y in SEASONS:
            for w in AFTER:
                a = tuesday(y, w); c = [x for x in sorted(L[dy]) if a <= x <= a + dt.timedelta(days=13) and x in L["redraft-overall"] and len(L[dy][x]) >= TEAMS * max(SPOTS)]
                if c: o.append((y, w, f, c[0], min(k for (s, k), day in first.items() if s == y and day >= c[0])))
    return o


def men(L, who, bio, play, P, m):
    """one row a man on the list that day: his prices, age and usage; the two later answers are put in by `later`"""
    y, w, f, day, nxt = m; dyn, red = L[LISTS[f][0]][day], L["redraft-overall"][day]; R = []
    for i, n in dyn.items():
        p, t, name = who[(day, i)]; g, born, year, ovr = bio.get(i, (None, None, np.nan, np.nan)); t = club(t, y, play); mine = play[(y, t)] if t not in NONE else set(range(1, 19)); last = sorted(k for k in mine if k < nxt)[-4:]; x = [P.get((y, g, k), (0, 0)) for k in last]
        old = (day - dt.date.fromisoformat(born)).days / 365.25 if isinstance(born, str) else np.nan; d, r = np.exp(B * n), np.exp(B * red[i]) if i in red else 0.
        R.append(dict(m=m, i=i, g=g, name=name, pos=p, team=t, place=n, dyn=d, red=r, old=old, shut=year >= SHUT or (year != year and n <= KEEP), exp=y - year if year == year else 9., ovr=ovr if ovr == ovr else 260., pts=np.mean([a for a, _ in x]) if x else 0., opp=np.mean([b for _, b in x]) if x else 0.,
                      left=len([k for k in mine if nxt <= k <= (16 if y == 2020 else 17)])))
    return pd.DataFrame(R)


def later(L, P, D):
    """(a) would have helped: points a team game over the rest of this season; (b) worth keeping a year on, and two"""
    y, w, f, day, nxt = D.m.iloc[0]; days = sorted(L[LISTS[f][0]]); end = 16 if y == 2020 else 17
    got = [sum(P.get((y, g, k), (0, 0))[0] for k in range(nxt, end + 1)) / max(n, 1) for g, n in zip(D.g, D.left)]; D["helped"] = [a >= USE[f][p] for a, p in zip(got, D.pos)]
    for c, k in LATER.items():
        l = near(days, day + dt.timedelta(days=k), OFF); D[c] = np.nan if l is None else [float(L[LISTS[f][0]][l].get(i, 9999) <= KEEP) for i in D.i]
    D["contender"] = [np.nan if a != a else float(a or h) for a, h in zip(D.contender, D.helped)]; return D


def lineup(rows, val, f):
    """the page's solveLineup for these slots: the best man at each spot, then the flexes. rows: [(index, position)]"""
    q = sorted(rows, key=lambda r: -val[r[0]]); on = set()
    for p, n in SLOTS.items(): on |= {r[0] for r in [r for r in q if r[1] == p][:n]}
    for ok in FLEX[f]:
        for r in q:
            if r[0] not in on and r[1] in ok: on.add(r[0]); break
    return on


def deal(D, f, g, spots):
    """twelve rosters: a snake down the list with every place moved a little"""
    n = len(D); order = np.argsort(D.place.values * np.exp(g.normal(0, NOISE, n))); T = [[] for _ in range(TEAMS)]; has = [collections.Counter() for _ in T]; pos = D.pos.values; left = list(order)
    for r in range(spots):
        for t in (range(TEAMS) if r % 2 == 0 else reversed(range(TEAMS))):
            k = next((j for j, a in enumerate(left) if has[t][pos[a]] < CAPS[f][pos[a]]), None)
            if k is not None: a = left.pop(k); T[t].append(a); has[t][pos[a]] += 1
    return T


KEYS = dict(contender=lambda D: np.maximum(D.red.values, D.dyn.values), rebuilder=lambda D: D.dyn.values * np.array([age2y(p, a) for p, a in zip(D.pos, D.old)]))
def benches(D, f, seed):
    """[(mode, the bench men who may be named, as rows of D)] for every roster dealt"""
    g = np.random.default_rng(seed); pos, shut = D.pos.values, D.shut.values; o = []
    for k in range(DEALS * len(SPOTS)):
        spots = SPOTS[k % len(SPOTS)]
        for t in deal(D, f, g, spots):
            for mode in LATER:
                on = lineup([(a, pos[a]) for a in t], D.red.values if mode == "contender" else D.dyn.values, f); b = [a for a in t if a not in on and not shut[a]]
                if len(b) > 4: o.append((mode, b, spots))
    return o


INPUTS = ["ldyn", "lred", "listed", "old", "old2", "young", "ovr", "pts", "opp", "week"] + [f"is{p}" for p in POS[1:]] + [f"old{p}" for p in POS[1:]] + ["sf"]
def inputs(D):
    X = pd.DataFrame(index=D.index); a = D.old.fillna(26); X["ldyn"] = np.log(D.dyn); X["lred"] = np.log(D.red.clip(lower=np.exp(B * 450))); X["listed"] = D.red > 0; X["old"] = a - 26; X["old2"] = (a - 26) ** 2 / 10; X["young"] = D.exp <= 1; X["ovr"] = np.log(D.ovr); X["pts"] = D.pts; X["opp"] = D.opp
    X["week"] = [m[1] for m in D.m]; X["sf"] = [m[2] == "SF" for m in D.m]
    for p in POS[1:]: X[f"is{p}"] = D.pos == p; X[f"old{p}"] = (D.pos == p) * (a - 26)
    return X[INPUTS].astype(float).values


def fit(tr, mode):
    q = tr[tr[mode].notna() & ~tr.shut & (tr.place > 60)]; X = inputs(q); mu, sd = X.mean(0), X.std(0) + 1e-9; c = LogisticRegression(C=PULL, max_iter=2000).fit((X - mu) / sd, q[mode].values.astype(int))
    return lambda D: c.predict_proba((inputs(D) - mu) / sd)[:, 1]


RIVALS = dict(contender=("points", "dynasty", "season", "form"), rebuilder=("points", "dynasty", "form"))
def picks(tabs, B_, seasons):
    """one row a roster: who each way of choosing names, and whether he was missed. The form never saw the season it is asked about"""
    every = pd.concat(tabs.values(), ignore_index=True); R = []
    odds = {(mode, y): fit(every[[m[0] != y for m in every.m]], mode) for mode in LATER for y in seasons if every[mode].notna().any()}
    for m, D in tabs.items():
        val = dict(points=D.pts.values + 1e-6 * D.dyn.values, dynasty=D.dyn.values, season=D.red.values + 1e-6 * D.dyn.values); page = {k: KEYS[k](D) for k in LATER}; form = {k: odds[(k, m[0])](D) if (k, m[0]) in odds else None for k in LATER}; ids = D.i.values
        for mode, b, spots in B_[m]:
            miss = D[mode].values
            if miss[b[0]] != miss[b[0]]: continue
            b = np.array(b); r = dict(mode=mode, spots=spots, y=m[0], f=m[2], w=m[1], bench=miss[b].mean())
            for k in ("page",) + RIVALS[mode]:
                v = page[mode] if k == "page" else form[mode] if k == "form" else val[k]; j = b[np.argmin(v[b])]; r[k], r[k + "_i"] = miss[j], ids[j]
            R.append(r)
    return pd.DataFrame(R)


def against(T, mode, rival, seed=1):
    """missed with the rival's pick less missed with the page's (above 0: the page's man is the cheaper one to lose). For the form it is turned round: above 0, the form's is. Whole men drawn again"""
    q = T[T["mode"] == mode]; s = -1 if rival == "form" else 1; g = np.random.default_rng(seed); names = pd.unique(np.r_[q.page_i.values, q[rival + "_i"].values]); at = {n: k for k, n in enumerate(names)}
    # every list counts the same, whatever its number of rosters
    u = 1 / q.groupby(["y", "f", "w"]).page.transform("size").values; a, b = np.array([at[i] for i in q.page_i]), np.array([at[i] for i in q[rival + "_i"]])
    A, Aw, C, Cw = (np.bincount(k, v, len(names)) for k, v in ((a, u * q.page.values), (a, u), (b, u * q[rival].values), (b, u))); W = g.poisson(1, (DRAWS, len(names)))
    d = s * ((W @ C) / np.maximum(W @ Cw, 1e-9) - (W @ A) / np.maximum(W @ Aw, 1e-9)) * 100; mean = lambda z: 100 * z.groupby(["f", "w"])[["page", rival]].mean().mean()
    per = {int(y): float(s * (mean(z)[rival] - mean(z).page)) for y, z in q.groupby("y")}
    return dict(lead=float(s * (C.sum() / Cw.sum() - A.sum() / Aw.sum()) * 100), low=float(np.percentile(d, TAIL)), high=float(np.percentile(d, 100 - TAIL)), page=float(A.sum() / Aw.sum() * 100), rival=float(C.sum() / Cw.sum() * 100), per=per, men=len(set(q.page_i)), men_r=len(set(q[rival + "_i"])), same=float((q.page_i == q[rival + "_i"]).mean() * 100))


WORTH = 2.      # N308: a learned order takes the page's place only if it is missed at least 2 times in 100 less often
def verdict(v, least=0.):
    n = len(v["per"]); up = sum(x > 0 for x in v["per"].values()); return v["low"] > 0 and up >= n - 1 and v["lead"] >= least


def shuffle(D, how, seed):
    """what happened later dealt to other men: all = anybody past the 60th place that day, band = twelve men of one position and nearly one price"""
    D = D.copy(); g = np.random.default_rng([seed, D.m.iloc[0][3].toordinal(), len(D.m.iloc[0][2])]); band = np.where(D.place <= 60, -1, 0) if how == "all" else D.pos.map({p: k for k, p in enumerate(POS)}).values * 1000 + D.groupby("pos").place.rank().sub(1).values // 12
    open_ = ~D.shut.values; v = D[["helped", *LATER]].values.copy()
    for b in np.unique(band):
        h = np.flatnonzero((band == b) & open_); v[h] = v[g.permutation(h)]
    D[["helped", *LATER]] = v; D[list(LATER)] = D[list(LATER)].astype(float); return D


def main():
    raw, a = sys.argv[1], sys.argv[2:]; t0 = time.time(); real = not a
    if real:
        for f in ("lab.py", "PLAN.md"):
            if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
        if os.path.exists(f"{HERE}/out/lab.json"): sys.exit("this has been run: out/lab.json is there")
    L, who, bio = read(raw); first, play = games(raw); P = points(raw); M = moments(L, first); tabs = {m: men(L, who, bio, play, P, m) for m in M}; B_ = {m: benches(D, m[2], [105, m[3].toordinal(), len(m[2])]) for m, D in tabs.items()}
    say(f"J105, who to drop. Lists after Weeks {', '.join(map(str, AFTER))} of {SEASONS[0]}-{SEASONS[-1]}: {len(M)} ({sum(m[2] == 'SF' for m in M)} superflex), {DEALS} deals each of {TEAMS} teams of {SPOTS[0]} and of {SPOTS[1]}; {sum(len(b) for b in B_.values()) // 2:,} rosters. Nobody drafted in {SHUT} or later is named or scored.")
    if a and a[0] == "--counts":
        for m, D in tabs.items():
            pg = {k: collections.Counter(D.i.values[np.array(b)[np.argmin(KEYS[k](D)[b])]] for mode, b, _ in B_[m] if mode == k) for k in LATER}; pl = dict(zip(D.i, D.place))
            say(f"  {m[0]} Week {m[1]:>2} {m[2]:>3} {m[3]} (from Week {m[4]}): {len(D)} listed, {int(D.shut.sum())} shut, {int(D.g.isna().sum())} without an id, {int((D.red == 0).sum())} not on the season list | men named: " + ", ".join(f"{k} {len(c)} (middle place {int(np.median([pl[i] for i in c.elements()]))})" for k, c in pg.items()))
        return
    if a:
        how, n, frm = a[1], int(a[2]), int(a[3]) if len(a) > 3 else 0; hit = collections.Counter(); lead = collections.defaultdict(list)
        for s in range(frm, frm + n):
            T = picks({m: shuffle(later(L, P, D.copy()), how, s) for m, D in tabs.items()}, B_, SEASONS)
            for mode in LATER:
                for r in ("points", "form"): v = against(T, mode, r, s); hit[(mode, r)] += verdict(v, WORTH if r == "form" else 0); lead[(mode, r)].append(v["lead"])
        for k in lead: say(f"  {how}: {k[0]} v {k[1]}: passes {hit[k]} of {n}, average lead {np.mean(lead[k]):+.2f}, spread {np.std(lead[k]):.2f}")
        say(f"  {time.time() - t0:.0f} s"); return
    for D in tabs.values(): later(L, P, D)
    T = picks(tabs, B_, SEASONS); res = {}
    for mode in LATER:
        q = T[T["mode"] == mode]; u = q.groupby(["y", "f", "w"])[["bench", "page", *RIVALS[mode]]].mean().mean() * 100
        say(f"\n{mode.upper()}: {len(q):,} rosters, seasons {', '.join(map(str, sorted(q.y.unique())))}. Missed = " + ("scored enough to start over the rest of this season, or" if mode == "contender" else "") + f" among the first {KEEP} on the dynasty list {'a year' if mode == 'contender' else 'two years'} on.")
        say("  the man named was missed, of 100: " + " | ".join(f"{k} {u[k]:.1f}" for k in u.index))
        for r in RIVALS[mode]:
            v = against(T, mode, r); ruled = r in ("points", "form"); v["passes"] = bool(verdict(v, WORTH if r == "form" else 0)) if ruled else None; res[f"{mode} v {r}"] = v
            say(f"  {'form over page' if r == 'form' else 'page over ' + r}: {v['lead']:+.1f} [{v['low']:+.1f}, {v['high']:+.1f}], {sum(x > 0 for x in v['per'].values())} of {len(v['per'])} seasons ({' '.join(f'{y}: {x:+.1f}' for y, x in v['per'].items())}); {v['men']} and {v['men_r']} men, the same man {v['same']:.0f}%" + (f"  -> {'PASSES' if v['passes'] else 'FAILS'}" if ruled else "  (no rule)"))
        for c, k in [("f", f) for f in LISTS] + [("spots", n) for n in SPOTS]: z = q[q[c] == k].groupby(["y", "f", "w"])[["bench", "page", *RIVALS[mode]]].mean().mean() * 100; say(f"    {k}{' men a team' if c == 'spots' else ''}: " + " | ".join(f"{k} {z[k]:.1f}" for k in z.index))
    json.dump(res, open(f"{HERE}/out/lab.json", "w"), indent=1); say(f"\n{time.time() - t0:.0f} s"); open(f"{HERE}/out/lab.txt", "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
