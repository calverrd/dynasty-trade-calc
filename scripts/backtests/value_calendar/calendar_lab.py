#!/usr/bin/env python3
"""Value calendar. Plan and pass rule: PLAN.md, filed with this script before any run.
usage: python3 -I calendar_lab.py REPO DP_CLONE PLAYERIDS_CSV --fetch FC_HISTORY_JSON   # FantasyCalc's 2026 daily values, 1 request a second
       python3 -I calendar_lab.py REPO DP_CLONE PLAYERIDS_CSV --run FC_HISTORY_JSON     # the scored run
       python3 -I calendar_lab.py REPO DP_CLONE PLAYERIDS_CSV --selftest
DP_CLONE: github.com/dynastyprocess/data; PLAYERIDS_CSV: its db_playerids.csv; REPO: this repo (ktc-history.json gives today's KTC scale)."""
import csv, datetime as dt, io, json, os, subprocess, sys, time, urllib.error, urllib.request
import numpy as np, pandas as pd

ROOT, DP, IDS = sys.argv[1:4]; MODE = sys.argv[4]
POS4 = ("QB", "RB", "WR", "TE"); TOP, FLOOR_RANK, NEAR, PULL, NPERM = 150, 300, 25, 4, 5000
STRETCH = (("Spring", "02-15", "05-20"), ("Summer", "05-20", "09-01"), ("Season", "09-01", "12-20"), ("Winter", "12-20", "02-15"))
CUTS = {"QB": ((26, "QB to 25"), (31, "QB 26-30"), (99, "QB 31+")), "RB": ((24, "RB to 23"), (26, "RB 24-25"), (99, "RB 26+")), "WR": ((25, "WR to 24"), (28, "WR 25-27"), (99, "WR 28+")), "TE": ((26, "TE to 25"), (99, "TE 26+"))}
GROUPS = [g for p in POS4 for _, g in CUTS[p]] + ["Rookies"]
YEARS = range(2020, 2027)


def scale():
    d = json.load(open(os.path.join(ROOT, "ktc-history.json")))["days"]; return np.sort([v[0] for k, v in d[max(d)].items() if k.split("|")[-1] in POS4 and v[0]])[::-1].astype(float)


def people():
    """{the id file's "fantasypros_id": (draft year, birth date)} and the same by Sleeper id."""
    F, S = {}, {}
    for r in csv.DictReader(open(IDS, encoding="utf-8")):
        if not r["draft_year"].isdigit() or r["birthdate"] in ("", "NA"): continue
        who = (int(r["draft_year"]), r["birthdate"])
        for k, D in (("fantasypros_id", F), ("sleeper_id", S)):
            if r[k] not in ("", "NA"): D[r[k].split(".")[0]] = who
    return F, S


def dates(y):
    return [(nm, f"{y}-{a}", f"{y + 1 if nm == 'Winter' else y}-{b}") for nm, a, b in STRETCH]


def group(pos, birth, draft, y, start):
    if draft == y and start[5:] != "02-15": return "Rookies"
    age = (dt.date.fromisoformat(start) - dt.date.fromisoformat(birth)).days / 365.25; return next(g for top, g in CUTS[pos] if age < top)


def moves(A, B, who, y, stretch, start, C):
    """A, B: {id: (pos, sort key, lower = better)} at the two ends. One row per player in the top 150 at the start."""
    last = y - 1 if stretch == "Spring" else y; ok = lambda i: i in who and who[i][0] <= last
    rank = lambda X: {i: k for k, i in enumerate(sorted((i for i in X if ok(i)), key=lambda i: X[i][1]))}
    ra, rb = rank(A), rank(B); v = lambda k: C[min(k, FLOOR_RANK - 1)]; out = []
    for i, k in ra.items():
        if k < TOP: out.append((group(A[i][0], who[i][1], who[i][0], y, start), np.log(v(rb.get(i, FLOOR_RANK - 1)) / v(k))))
    d = pd.DataFrame(out, columns=["g", "d"]); d["d"] -= d.d.mean(); return d


def cells(snap, who, C, years):
    """snap(date) -> {id: (pos, key)} or None. One row per year, stretch and group."""
    R = []
    for y in years:
        for nm, a, b in dates(y):
            A, B = snap(a), snap(b)
            if not A or not B: continue
            d = moves(A, B, who, y, nm, a, C); days = (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
            for g, x in d.groupby("g"): R.append((y, nm, g, len(x), x.d.mean(), days))
    return pd.DataFrame(R, columns=["y", "k", "g", "n", "r", "days"])


# ---------------- the two calendars ----------------
def learn(T):
    """(steady rate per day by group, learned change by group and stretch) from the training cells."""
    e = {g: (x.n * x.r * x.days).sum() / (x.n * x.days ** 2).sum() for g, x in T.groupby("g")}; L = {}
    for (g, k), x in T.groupby(["g", "k"]): m = len(x); L[(g, k)] = (e[g] * x.days.iloc[0], (x.n * x.r).sum() / x.n.sum(), m / (m + PULL))
    return e, L


def errors(T, H):
    """Squared error of the even and the learned calendar on cells H, from cells T."""
    e, L = learn(T); ev = np.array([e.get(g, 0.0) * d for g, d in zip(H.g, H.days)]); ln = []
    for g, k, b in zip(H.g, H.k, ev): z = L.get((g, k)); ln.append(b if z is None else b + z[2] * (z[1] - b))
    w = H.n.values; return (w * (H.r.values - ev) ** 2), (w * (H.r.values - np.array(ln)) ** 2)


def left_out(X):
    a, b = np.zeros(len(X)), np.zeros(len(X))
    for y in X.y.unique(): m = (X.y == y).values; a[m], b[m] = errors(X[~m], X[m])
    return a, b


def shuffle(X, r):
    """Each year's stretches shuffled together for every group, after taking out the steady rate and scaling for length."""
    e, _ = learn(X); D = {k: d for k, d in zip(X.k, X.days)}; Z = {(y, k, g): (v - e[g] * d) / np.sqrt(d) for y, k, g, v, d in zip(X.y, X.k, X.g, X.r, X.days)}; out = X.copy(); new = []
    P = {}
    for y, x in X.groupby("y"): ks = list(x.k.unique()); P.update({(y, a): b for a, b in zip(ks, r.permutation(ks))})
    for y, k, g, v, d in zip(X.y, X.k, X.g, X.r, X.days): z = Z.get((y, P[(y, k)], g)); new.append(v if z is None else e[g] * d + z * np.sqrt(d))
    out["r"] = new; return out


def test(X, H, seed=11, n=NPERM):
    r = np.random.default_rng(seed); a, b = left_out(X); gain = 1 - b.sum() / a.sum(); by = {int(y): 1 - b[(X.y == y).values].sum() / a[(X.y == y).values].sum() for y in sorted(X.y.unique())}; null, nh = [], []
    T = X[X.y <= 2025]; ho = None
    if H is not None: p, q = errors(T, H); ho = 1 - q.sum() / p.sum()
    for _ in range(n):
        S = shuffle(X, r); p, q = left_out(S); null.append(1 - q.sum() / p.sum())
        if H is not None: p, q = errors(shuffle(T, r), H); nh.append(1 - q.sum() / p.sum())
    return dict(gain=gain, p=float(np.mean(np.array(null) >= gain)), by=by, hold=ho, ph=float(np.mean(np.array(nh) >= ho)) if H is not None else None)


# ---------------- sources ----------------
def dp_snap(clone):
    git = lambda *a: subprocess.run(["git", "-C", clone, *a], capture_output=True, text=True, check=True).stdout
    V = [(d, h) for h, d in (l.split() for l in git("log", "--format=%H %ad", "--date=short", "--", "files/values-players.csv").splitlines()) if d >= "2020-05-01"]; used, cache = {}, {}
    def snap(day):
        if day in cache: return cache[day]
        t = dt.date.fromisoformat(day); d, h = min(V, key=lambda v: abs((dt.date.fromisoformat(v[0]) - t).days)); X = None
        if abs((dt.date.fromisoformat(d) - t).days) <= NEAR and day <= "2026-12-31":
            X = {}; used[day] = d
            for r in csv.DictReader(io.StringIO(git("show", f"{h}:files/values-players.csv"))):
                try: e = float(r["ecr_2qb"])
                except (TypeError, ValueError): continue
                if r["pos"] in POS4 and np.isfinite(e): X[r["fp_id"].split(".")[0]] = (r["pos"], e)
        cache[day] = X; return X
    return snap, used


def fc_snap(path):
    H = json.load(open(path))["players"]
    def snap(day):
        if not day.startswith("2026"): return None
        X = {s: (h["pos"], -h["v"][day]) for s, h in H.items() if h["v"].get(day)}; return X or None
    return snap


def fetch(path):
    ua = {"User-Agent": "dynasty-trade-calc research (github.com/calverrd/dynasty-trade-calc)"}; get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=ua), timeout=60)); base = "https://api.fantasycalc.com"
    L = [p["player"] for p in get(f"{base}/values/current?isDynasty=true&numQbs=2&numTeams=12&ppr=1") if p["player"]["position"] in POS4 and p["player"].get("sleeperId")]; out, bad = {}, []
    if os.path.exists(path): out = json.load(open(path))["players"]
    for n, p in enumerate(L):
        if str(p["sleeperId"]) in out: continue
        for wait in (1.0, 6.0):   # one retry; a player whose page keeps failing is skipped and named
            time.sleep(wait)
            try: h = get(f"{base}/trades/implied/{p['id']}?isDynasty=true&numQbs=2").get("historicalValues") or []; break
            except (urllib.error.URLError, ValueError): h = None
        if h is None: bad.append(p["name"]); continue
        out[str(p["sleeperId"])] = {"pos": p["position"], "name": p["name"], "v": {f"{x['date'][6:]}-{x['date'][:2]}-{x['date'][3:5]}": x["value"] for x in h}}
        if n % 25 == 0 or n == len(L) - 1: json.dump({"players": out}, open(path, "w"))
    json.dump({"players": out}, open(path, "w")); print(f"{len(out)} players, {sum(len(h['v']) for h in out.values())} daily values" + (f"; not served: {', '.join(bad)}" if bad else ""))


def table(X, title):
    print(title); print(f"    {'':10s}" + "".join(f"{nm:>22s}" for nm, _, _ in STRETCH) + f"{'whole year':>12s}")
    for g in GROUPS:
        o, tot = [], 0.0
        for nm, _, _ in STRETCH:
            x = X[(X.g == g) & (X.k == nm)]
            if not len(x): o.append(f"{'-':>22s}"); continue
            m = (x.n * x.r).sum() / x.n.sum(); tot += m; o.append(f"{100 * np.expm1(m):+.0f}% ({int((np.sign(x.r) == np.sign(m)).sum())}/{len(x)}, n {int(x.n.sum())})".rjust(22))
        print(f"    {g:10s}" + "".join(o) + f"{100 * np.expm1(tot):+11.0f}%")


def run(fc_path):
    C = scale(); F, S = people(); snap, used = dp_snap(DP); X = cells(snap, F, C, YEARS); H = cells(fc_snap(fc_path), S, C, [2026])
    print(f"VALUE CALENDAR. Top {TOP} at the start of each stretch; a group's average log change in value (KTC scale by rank) minus the top {TOP}'s average.\nLearned on expert ranks (DynastyProcess), {len(X)} cells, {int(X.n.sum())} player-stretches: " + ", ".join(f"{nm.lower()} {sorted(int(y) for y in X[X.k == nm].y.unique())}" for nm, _, _ in STRETCH))
    print(f"Held back: FantasyCalc's daily values, 2026, {len(H)} cells, {int(H.n.sum())} player-stretches. Files furthest from their date: " + ", ".join(f"{d} for {k}" for k, d in sorted(used.items(), key=lambda z: -abs((dt.date.fromisoformat(z[1]) - dt.date.fromisoformat(z[0])).days))[:3]))
    t = test(X, H); print(f"\nLOOK. Error saved by the learned calendar over a steady rate, one year left out: {100 * t['gain']:+.1f}%; shuffled calendars do as well {100 * t['p']:.1f}% of the time\n  by year: " + ", ".join(f"{y} {100 * v:+.0f}%" for y, v in t["by"].items()) + f"\n  FantasyCalc 2026, learned on 2020-2025: {100 * t['hold']:+.1f}%; shuffled calendars do as well {100 * t['ph']:.1f}% of the time")
    ok = {"beats steady, 5% of shuffles or fewer": t["gain"] > 0 and t["p"] <= 0.05, "5 of 7 years": sum(v > 0 for v in t["by"].values()) >= 5, "FantasyCalc 2026, 10% or fewer": t["hold"] > 0 and t["ph"] <= 0.10}
    print("  RULE: " + "; ".join(f"{k} {'ok' if v else 'NO'}" for k, v in ok.items()) + f" -> {'PASS' if all(ok.values()) else 'no'}\n")
    table(X, "REPORTED. Every year together, expert ranks: change against the market (years with that sign / years, player-stretches)"); print(); table(H, "REPORTED. FantasyCalc 2026")


def selftest():
    ok = []
    def t(n, c, note=""): ok.append(bool(c)); print(("ok   " if c else "FAIL ") + n + (f"  ({note})" if note else ""))
    C = np.geomspace(9999, 300, 500); D = {nm: (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days for nm, a, b in dates(2022)}
    def world(amp, seed, years=YEARS):
        r = np.random.default_rng(seed); s = np.random.default_rng(99); sh = {(g, k): s.normal(0, 1) for g in GROUPS for k in D}; dr = {g: s.normal(0, .0004) for g in GROUPS}
        return pd.DataFrame([(y, k, g, 12, dr[g] * D[k] + amp * sh[(g, k)] + r.normal(0, .006 * np.sqrt(D[k])), D[k]) for y in years for k in D for g in GROUPS], columns=["y", "k", "g", "n", "r", "days"])
    a, h = world(0.06, 1), world(0.06, 2, [2026]); x = test(a, h, n=300); t("a calendar that repeats is found, and carries to the held-back year", x["gain"] > 0 and x["p"] <= 0.05 and x["hold"] > 0 and x["ph"] <= 0.10, f"{100 * x['gain']:+.0f}%, p {x['p']:.3f}; held back {100 * x['hold']:+.0f}%, p {x['ph']:.3f}")
    ps = [test(world(0.0, 10 + i), None, n=100)["p"] for i in range(20)]; t("with no calendar, the check says so about as often as it should", np.mean(np.array(ps) <= 0.05) <= 0.2 and 0.25 < np.mean(ps) < 0.75, f"p below 0.05 in {int(np.sum(np.array(ps) <= 0.05))} of 20, average {np.mean(ps):.2f}")
    who = {f"v{i}": (2018, "1997-01-01") for i in range(200)}; who.update({f"r{i}": (2022, "2000-01-01") for i in range(40)}); A = {f"v{i}": ("WR", i) for i in range(200)}
    B = {**A, **{f"r{i}": ("RB", i * 3 + .5) for i in range(40)}}; m = moves(A, B, who, 2022, "Spring", "2022-02-15", C); t("a rookie class entering doesn't move the veterans", np.allclose(m.d, 0) and len(m) == TOP)
    B2 = {k: v for k, v in A.items() if k != "v0"}; raw = moves(A, B2, who, 2022, "Season", "2022-09-01", C); t("someone off the list falls to the floor, and isn't dropped", len(raw) == TOP and raw.d.min() < np.log(C[FLOOR_RANK - 1] / C[0]) + 0.2)
    t("rookies are their own group from May, not in the spring", group("WR", "2000-06-01", 2022, 2022, "2022-05-20") == "Rookies" and group("WR", "2000-06-01", 2021, 2022, "2022-02-15") == "WR to 24" and group("RB", "1996-08-01", 2018, 2022, "2022-09-01") == "RB 26+")
    t("winter runs into the next year", dates(2021)[3][1:] == ("2021-12-20", "2022-02-15")); s = shuffle(a, np.random.default_rng(1)); t("a shuffle keeps every group's cells and steady rate close", len(s) == len(a) and not np.allclose(s.r, a.r) and abs(s.r.sum() - a.r.sum()) < 1.5)
    print(f"{sum(ok)} of {len(ok)} passed"); sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    selftest() if MODE == "--selftest" else fetch(sys.argv[5]) if MODE == "--fetch" else run(sys.argv[5])
