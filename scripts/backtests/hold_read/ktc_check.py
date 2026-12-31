#!/usr/bin/env python3
"""Hold on KTC's own prices (H1) and the forecast gap (H2). Plan and pass rules: KTC_PLAN.md, filed with this script before any run.
usage: python3 -I ktc_check.py REPO RAW_DIR KTC_ARCHIVE_JSON [--selftest]
       python3 -I ktc_check.py REPO RAW_DIR KTC_ARCHIVE_JSON --h3 DP_CLONE   # KTC_PLAN.md revision 1: experts against KTC
       python3 -I ktc_check.py REPO RAW_DIR KTC_ARCHIVE_JSON --panel OUT     # the panel for shape.mjs (revision 2)
       python3 -I ktc_check.py REPO RAW_DIR KTC_ARCHIVE_JSON --h5            # KTC_PLAN.md revision 3: rookies
       python3 -I ktc_check.py REPO RAW_DIR KTC_ARCHIVE_JSON --h6 DP_CLONE PLAYERIDS_CSV   # revision 4: a likely range a year out
       python3 -I ktc_check.py REPO RAW_DIR KTC_ARCHIVE_JSON --h7 FC_HISTORY_JSON PLAYERIDS_CSV   # revision 5: those ranges on FantasyCalc's 2026
       python3 -I ktc_check.py REPO RAW_DIR KTC_ARCHIVE_JSON --h8 KTC_WEEKLY_DIR PLAYERIDS_CSV    # revision 6: and on KTC's own winters (ktc_<date>.csv: name, position, player_id, ktc_value)
REPO's index.html gives the live curve; RAW_DIR as outlook_lab/outlook.py; the archive is {cols, rows}, one row per player-year."""
import ast, csv, io, json, os, re, runpy, subprocess, sys
import numpy as np, pandas as pd

ROOT, RAW, KTC = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]); SELF = "--selftest" in sys.argv
HERE = os.path.join(ROOT, "scripts", "backtests"); POS4 = ("QB", "RB", "WR", "TE"); POOL, FLOOR_RANK, STARTS = 200, 400, range(2020, 2026); NB, K = 3000, 2


def live_curve(html):
    """AGE_2Y as index.html ships it, and age2y() as the page computes it."""
    m = re.search(r"const AGE_2Y = \{(.*?)\};", html, re.S); T = {p: [float(x) for x in v.split(",")] for p, v in re.findall(r"(QB|RB|WR|TE): \[([^\]]+)\]", m.group(1))}
    assert set(T) == set(POS4) and all(len(v) == 15 for v in T.values()), "AGE_2Y not read"
    def age2y(pos, a):
        t = T[pos]; x = max(0, min(14, a - 21.5)); i = min(13, int(x)); f = x - i
        return (t[i] + (t[i + 1] - t[i]) * f) * (0.85 ** (a - 35) if a > 35 else 1)
    return age2y


def bt3c():
    """ols() and sim(), executed from bt3c.py."""
    src = open(os.path.join(HERE, "hold_read", "bt3c.py")).read(); G = {"np": np, "pd": pd, "rng": np.random.default_rng(32)}
    for n in ast.parse(src).body:
        if isinstance(n, ast.FunctionDef) and n.name in ("ols", "sim"): exec(compile(ast.Module([n], []), "bt3c.py", "exec"), G)
    return G


def panel(rows, age2y, floor_mult=1.0):
    """One row per start year and player in the top 200: value on the 2026 scale by rank, and 1 and 2 years on."""
    R = pd.DataFrame(rows); R = R[(R.vt == "actual") & (R.val > 0) & R.pos.isin(POS4)].copy(); R["id"] = [g if isinstance(g, str) and g else f"{n}|{p}" for g, n, p in zip(R.gsis_id, R.name, R.pos)]
    assert not R.duplicated(["year", "id"]).any(), "a player is listed twice in a year"
    R["rank"] = R.groupby("year").val.rank(ascending=False, method="first").astype(int); C = np.sort(R[R.year == 2026].val.values)[::-1].astype(float); floor = C[FLOOR_RANK - 1] * floor_mult
    on = lambda k: C[min(k, len(C)) - 1]
    R["v"] = [max(on(k), C[FLOOR_RANK - 1]) for k in R["rank"]]; V = {(i, y): v for i, y, v in zip(R.id, R.year, R.v)}
    M = R[(R["rank"] <= POOL) & R.year.isin(STARTS) & R.age.notna()].copy(); M["season"] = M.year; M["week"] = 0
    fut = lambda i, y: V.get((i, y), floor); M["v12"] = [fut(i, y + 1) / v - 1 for i, y, v in zip(M.id, M.year, M.v)]
    M["v24"] = [fut(i, y + 2) / v - 1 if y <= 2024 else np.nan for i, y, v in zip(M.id, M.year, M.v)]; M["gone12"] = [(i, y + 1) not in V for i, y in zip(M.id, M.year)]
    M["a2"] = [age2y(p, a) for p, a in zip(M.pos, M.age)]; return M.reset_index(drop=True), C, floor


# ---------------- H1 ----------------
def hold(M, G, n=3000):
    T = pd.concat([G["sim"](S.reset_index(drop=True), n, "v12", "v24").assign(season=s) for s, S in M.groupby("season")], ignore_index=True); out = {}
    for res in ("r12", "r24"):
        D = T[T[res].notna()]; E = D[(D.m.abs() < 0.05) & (D.h.abs() > 0.05)]; win = np.sign(E.h) == np.sign(E[res])
        out[res] = dict(n=len(E), share=100 * win.mean(), by={int(s): 100 * w.mean() for s, w in win.groupby(E.season)}, w={int(s): G["ols"](g[["m", "h"]].values, g[res].values)[2] for s, g in D.groupby("season")},
                        wt=G["ols"](D[["m", "h"]].values, D[res].values)[2])
    return out


def h1(M, G):
    def line(nm, o):
        for res, yrs in (("r12", "1 year "), ("r24", "2 years")):
            x = o[res]; print(f"  {nm}, {yrs}: Hold's side ahead {x['share']:.0f}% of {x['n']} near-even trades; by start year " + " ".join(f"{s} {v:.0f}%" for s, v in x["by"].items()) + f" | Hold weight {x['wt']:+.2f} (" + " ".join(f"{v:+.2f}" for v in x["w"].values()) + ")")
    o = hold(M, G); line("live curve", o); S = M.copy(); r = np.random.default_rng(5); S["a2"] = S.groupby("season").a2.transform(lambda v: r.permutation(v.values)); line("ages shuffled", hold(S, G)); line("top 139 only", hold(M[M["rank"] <= 139], G))
    ok = {"55% at both": o["r12"]["share"] >= 55 and o["r24"]["share"] >= 55, "start years above 50%": sum(v > 50 for v in o["r12"]["by"].values()) >= 5 and sum(v > 50 for v in o["r24"]["by"].values()) >= 4,
          "weight above 0 every start year": all(v > 0 for r_ in ("r12", "r24") for v in o[r_]["w"].values())}
    return o, ok


def curve_table(M):
    d = M[(M["rank"] <= 139) & M.v24.notna()].copy(); d["kept"] = 1 + d.v24; base = d[(d.age >= 21) & (d.age < 24)].kept.median()
    print(f"\n  The curve against KTC: median value kept 2 years on ÷ the median at 21-23 ({base:.2f}), top 139, 2020-2024 starts. Curve said / KTC did (players)")
    for p, bands in (("QB", ((21, 26), (26, 30), (30, 40))), ("RB", ((21, 23), (23, 25), (25, 27), (27, 40))), ("WR", ((21, 24), (24, 26), (26, 29), (29, 40))), ("TE", ((21, 25), (25, 28), (28, 40)))):
        o = []
        for a, b in bands:
            g = d[(d.pos == p) & (d.age >= a) & (d.age < b)]
            if len(g): o.append(f"{a}-{b - 1 if b < 40 else '+'}: {g.a2.mean():.2f} / {g.kept.median() / base:.2f} ({len(g)})")
        print(f"    {p}  " + " | ".join(o))


# ---------------- H2 ----------------
def gaps(D):
    """g = the usual log price for his forecast, position and age that year, minus his log price."""
    D = D.copy(); D["lv"] = np.log(D.v); g = np.empty(len(D))
    for p in POS4:
        m = (D.pos == p).values; d = D[m]; Y = pd.get_dummies(d.season).values.astype(float); X = np.column_stack([Y, d.E, d.age]); b = np.linalg.lstsq(X, d.lv.values, rcond=None)[0]; g[m] = X @ b - d.lv.values
    D["g"] = np.clip(g, -1, 1); return D


def fold_errors(D, col, extra):
    """Leave one start year out; changes and predictions both measured from that year's average."""
    y = np.log(1 + D[col].values); P = pd.get_dummies(D.pos).values.astype(float); X = np.column_stack([P, np.log(D.a2.values), D.lv.values] + [D[c].values for c in extra]); e = np.full(len(D), np.nan); co = []
    for s in sorted(D.season.unique()):
        te = (D.season == s).values; tr = ~te; dm = lambda A, k: A - pd.DataFrame(A).groupby(k).transform("mean").values
        k = D.season.values[tr]; b = np.linalg.lstsq(dm(X[tr], k), dm(y[tr].reshape(-1, 1), k).ravel(), rcond=None)[0]; co.append(b[-1]); r = (y[te] - y[te].mean()) - (X[te] - X[te].mean(0)) @ b; e[te] = r
    return e, co


def h2(D, col, k=K):
    a, _ = fold_errors(D, col, []); b, co = fold_errors(D, col, ["g"]); d2, d1 = b ** 2 - a ** 2, np.abs(b) - np.abs(a); ids = D.id.values; u, inv = np.unique(ids, return_inverse=True)
    sm, ct = np.bincount(inv, d2), np.bincount(inv); r = np.random.default_rng(17); bs = []
    for _ in range(NB):
        w = np.bincount(r.integers(0, len(u), len(u)), minlength=len(u)); bs.append((w * sm).sum() / (w * ct).sum())
    q = 100 * 0.10 / k / 2; by = pd.Series(d2).groupby(D.season.values).mean()
    return dict(d=float(d2.mean()), base=float((a ** 2).mean()), lo=float(np.percentile(bs, q)), hi=float(np.percentile(bs, 100 - q)), won=int((by < 0).sum()), of=len(by), mae=float(d1.mean()), co=co, res=a)


def h2_rule(R):
    m, y = R["v24"], R["v12"]
    return {"24 months, range below 0": m["hi"] < 0, "5 of 5 start years": m["won"] == m["of"], "12 months": y["d"] < 0, "γ above 0 in every fit": all(c > 0 for c in m["co"] + y["co"]),
            "half the floor and absolute error": R["half"]["d"] < 0 and m["mae"] < 0}


# ---------------- H3 (revision 1): the experts against KTC ----------------
def dp_file(clone, day):
    """DynastyProcess values-players.csv as of `day`: (its date, rows)."""
    git = lambda *a: subprocess.run(["git", "-C", clone, *a], capture_output=True, text=True, check=True).stdout
    V = sorted((l.split()[::-1] for l in git("log", "--format=%H %ad", "--date=short", "--", "files/values-players.csv").splitlines()), key=lambda x: x[0]); d, h = [v for v in V if v[0] <= day][-1]
    return d, list(csv.DictReader(io.StringIO(git("show", f"{h}:files/values-players.csv"))))


def expert_values(rows, C):
    """{the id file's "fantasypros_id": value on the 2026 KTC scale} from the superflex consensus rank among QB / RB / WR / TE."""
    L = []
    for r in rows:
        try: e = float(r["ecr_2qb"])
        except (KeyError, TypeError, ValueError): continue
        if r.get("pos") in POS4 and r.get("fp_id") and np.isfinite(e): L.append((e, str(r["fp_id"]).split(".")[0]))
    L.sort(); assert len({i for _, i in L}) == len(L), "an id twice in one file"; return {i: max(C[min(k, len(C) - 1)], C[FLOOR_RANK - 1]) for k, (_, i) in enumerate(L)}


def h3_rows(M, C, clone):
    M = M.copy(); M["fp"] = [str(x).split(".")[0] if x == x and x is not None else None for x in M.fantasypros_id]; E = {}
    for y in STARTS: day, rows = dp_file(clone, f"{y}-09-01"); E[y] = expert_values(rows, C); print(f"  {y}: experts' file of {day}, {len(E[y])} players; {sum(f in E[y] for f in M[M.season == y].fp)} of {int((M.season == y).sum())} of KTC's top 200 in it")
    M["ve"] = [E[y].get(f, np.nan) for y, f in zip(M.season, M.fp)]; M["ve1"] = [E.get(y + 1, {}).get(f, np.nan) for y, f in zip(M.season, M.fp)]
    D = M[M.ve.notna()].reset_index(drop=True); D["lv"] = np.log(D.v); D["g"] = np.clip(np.log(D.ve) - D.lv, -1, 1); return D


def h3(clone):
    d = json.load(open(KTC)); rows = [dict(zip(d["cols"], r)) for r in d["rows"]]; age2y = live_curve(open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()); M, C, _ = panel(rows, age2y)
    print("LOOK H3 (KTC_PLAN.md, revision 1). Experts' superflex rank against KTC's, both on the 2026 KTC scale. Top 200 by KTC at the start, 2020-2025"); D = h3_rows(M, C, clone); Mh, _, _ = panel(rows, age2y, 0.5)
    Dh = D.drop(columns=["v24"]).merge(Mh[["id", "season", "v24"]], on=["id", "season"]); k = 3; w = lambda X: X[X.v24.notna()].reset_index(drop=True); R = {"v12": h2(D, "v12", k), "v24": h2(w(D), "v24", k), "half": h2(w(Dh), "v24", k)}
    print(f"  {len(D)} player-years (12 months), {int(D.v24.notna().sum())} (24). Typical gap {100 * np.expm1(D.g.abs().median()):.0f}%; log change in KTC value from the start year's average, one start year left out")
    for c, nm in (("v12", "12 months"), ("v24", "24 months"), ("half", "24 months, half the floor")):
        x = R[c]; print(f"  {nm}: squared error {x['base']:.4f} -> {x['base'] + x['d']:.4f}, {x['d']:+.4f} [{x['lo']:+.4f}, {x['hi']:+.4f}], better in {x['won']} of {x['of']} start years; absolute error {x['mae']:+.4f}; γ " + " ".join(f"{v:+.2f}" for v in x["co"]))
    ok = h2_rule(R); print("  RULE: " + "; ".join(f"{a} {'ok' if v else 'NO'}" for a, v in ok.items()) + f" -> {'PASS (provisional)' if all(ok.values()) else 'no'}")
    for c, nm in (("v12", "12 months"), ("v24", "24 months")):
        z = D[D[c].notna()].reset_index(drop=True); res = pd.Series(R[c]["res"]); f = z.groupby("season").g.transform(lambda v: pd.qcut(v, 5, labels=False))
        print(f"  reported, {nm}: beat players of the same age, price and position, by fifth (KTC higher to experts higher): " + ", ".join(f"{100 * (res[f == i] > 0).mean():.0f}% ({100 * np.expm1(res[f == i].mean()):+.0f}%)" for i in range(5)))
        for lab, m in (("receivers 28 and over", (z.pos == "WR") & (z.age >= 28)), ("23 and under", z.age < 24), ("QB", z.pos == "QB"), ("RB", z.pos == "RB"), ("WR", z.pos == "WR"), ("TE", z.pos == "TE")):
            hi, lo = m & (z.g > 0.10), m & (z.g < -0.10); print(f"    {lab}: experts 10%+ higher {100 * (res[hi] > 0).mean():.0f}% beat, {100 * np.expm1(res[hi].mean()):+.0f}% (n {int(hi.sum())}); KTC 10%+ higher {100 * (res[lo] > 0).mean():.0f}%, {100 * np.expm1(res[lo].mean()):+.0f}% (n {int(lo.sum())})")
    z = D[D.ve1.notna() & (D.season <= 2024)]; y = np.log(z.ve1) - np.log(z.ve); X = np.column_stack([pd.get_dummies(z.season).values.astype(float), pd.get_dummies(z.pos).values.astype(float)[:, 1:], np.log(z.a2), np.log(z.ve), -z.g]); b = np.linalg.lstsq(X, y.values, rcond=None)[0]
    print(f"  reported, the other way: the experts' own value a year later moves {b[-1]:+.2f} toward KTC's per unit of gap (n {len(z)}); KTC's moves {np.mean(R['v12']['co']):+.2f} toward the experts'")


def forecasts():
    keep = sys.argv; sys.argv = ["outlook.py", ROOT, RAW]
    try: O = runpy.run_path(os.path.join(HERE, "outlook_lab", "outlook.py"), run_name="lib"); q = O["rows_for"](O["lab53"](RAW), RAW)
    finally: sys.argv = keep
    for h in (1, 2, 3): q[f"O{h}"], _ = O["forecast"](q, h, only=list(range(2019, 2025)))
    q = q[q.season.between(2019, 2024) & q.fit]; q["E"] = q.O1 + q.O2 + q.O3; return q.assign(year=q.season + 1)[["player_id", "year", "E", "ppg"]]


def flag_rookies(M, first):
    """g = 1 for a player whose first NFL season is the start year (None = unknown, dropped)."""
    D = M.copy(); D["first"] = [first.get(i) for i in D.id]; D = D[D["first"].notna()].reset_index(drop=True); D["yr"] = (D.season - D["first"]).astype(int); D["g"] = (D.yr == 0).astype(float); D["lv"] = np.log(D.v); return D


def h5():
    d = json.load(open(KTC)); rows = [dict(zip(d["cols"], r)) for r in d["rows"]]; age2y = live_curve(open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()); k = 5
    pl = pd.read_csv(os.path.join(RAW, "players.csv"), low_memory=False).dropna(subset=["gsis_id", "rookie_season"]).drop_duplicates("gsis_id"); first = dict(zip(pl.gsis_id, pl.rookie_season.astype(int)))
    M, _, _ = panel(rows, age2y); Mh, _, _ = panel(rows, age2y, 0.5); D, Dh = flag_rookies(M, first), flag_rookies(Mh, first); w = lambda X: X[X.v24.notna()].reset_index(drop=True); R = {"v12": h2(D, "v12", k), "v24": h2(w(D), "v24", k), "half": h2(w(Dh), "v24", k)}
    print(f"LOOK H5 (KTC_PLAN.md, revision 3). Rookies against players of the same price, position and age curve. Top 200 by KTC on Sept 1, 2020-2025; {len(D)} player-years ({len(M) - len(D)} without a first season on file, dropped), rookies " + ", ".join(f"{int(s)} {int(n)}" for s, n in D[D.g == 1].groupby("season").size().items()))
    for c, nm in (("v12", "12 months"), ("v24", "24 months"), ("half", "24 months, half the floor")):
        x = R[c]; print(f"  {nm}: squared error {x['base']:.4f} -> {x['base'] + x['d']:.4f}, {x['d']:+.4f} [{x['lo']:+.4f}, {x['hi']:+.4f}], better in {x['won']} of {x['of']} start years; absolute error {x['mae']:+.4f}; a rookie's extra " + " ".join(f"{100 * np.expm1(v):+.0f}%" for v in x["co"]))
    ok = h2_rule(R); print("  RULE: " + "; ".join(f"{a} {'ok' if v else 'NO'}" for a, v in ok.items()) + f" -> {'PASS (provisional)' if all(ok.values()) else 'no'}")
    for c, nm in (("v12", "12 months"), ("v24", "24 months")):
        z = D[D[c].notna()].reset_index(drop=True); res = pd.Series(R[c]["res"]); say = lambda m: f"{100 * (res[m] > 0).mean():.0f}% beat like players, {100 * np.expm1(res[m].mean()):+.0f}% on average (n {int(m.sum())})"
        print(f"  reported, {nm}: rookies {say(z.g == 1)}; second-year players {say(z.yr == 1)}; everyone later {say(z.yr >= 2)}")
        for lab, m in [(p, z.pos == p) for p in POS4] + [("top 50", z["rank"] <= 50), ("51-100", z["rank"].between(51, 100)), ("101-200", z["rank"] > 100)]: print(f"    rookies, {lab}: {say(m & (z.g == 1))}")
        print("    by start year: " + ", ".join(f"{int(s)} {100 * (res[(z.g == 1) & (z.season == s)] > 0).mean():.0f}% ({100 * np.expm1(res[(z.g == 1) & (z.season == s)].mean()):+.0f}%)" for s in sorted(z.season.unique())))


QS = (0.10, 0.25, 0.50, 0.75, 0.90)


class Ranges:
    """Five quantile regressions of the log change on position, log age curve and log price; percentiles kept in order."""
    def __init__(self, D, y):
        from sklearn.linear_model import QuantileRegressor
        self.m = float(np.log(D.v).mean()); X = self.x(D); self.f = [QuantileRegressor(quantile=q, alpha=0.0, fit_intercept=False, solver="highs").fit(X, y) for q in QS]

    def x(self, D): return np.column_stack([(D.pos == p).values.astype(float) for p in POS4] + [np.log(D.a2.values), np.log(D.v.values) - self.m])
    def predict(self, D): return np.sort(np.column_stack([f.predict(self.x(D)) for f in self.f]), axis=1)


def pinball(P, y):
    e = y[:, None] - P; q = np.array(QS); return np.maximum(q * e, (q - 1) * e).mean(1)


def h6_score(D, col="v12"):
    """One start year left out: the ranges and the baseline (each position's own percentiles), row by row."""
    y = np.log(1 + D[col].values); P, B = np.full((len(D), 5), np.nan), np.full((len(D), 5), np.nan)
    for s in sorted(D.season.unique()):
        te = (D.season == s).values; P[te] = Ranges(D[~te], y[~te]).predict(D[te])
        for p in POS4: m = te & (D.pos == p).values; B[m] = np.quantile(y[~te & (D.pos == p).values], QS)
    return y, P, B


def holds(P, y, m=None): m = np.ones(len(y), bool) if m is None else np.asarray(m); return 100 * ((y >= P[:, 1]) & (y <= P[:, 3]))[m].mean(), 100 * ((y >= P[:, 0]) & (y <= P[:, 4]))[m].mean()


def h6_rule(D, y, P, B, dec=None, k=6):
    d = pinball(P, y) - pinball(B, y); u, inv = np.unique(D.id.values, return_inverse=True); sm, ct = np.bincount(inv, d), np.bincount(inv); r = np.random.default_rng(23); bs = []
    for _ in range(NB): w = np.bincount(r.integers(0, len(u), len(u)), minlength=len(u)); bs.append((w * sm).sum() / (w * ct).sum())
    q = 100 * 0.10 / k / 2; by = pd.Series(d).groupby(D.season.values).mean(); lo, hi = np.percentile(bs, q), np.percentile(bs, 100 - q)
    G = {**{p: D.pos == p for p in POS4}, "top 50": D["rank"] <= 50, "51-100": D["rank"].between(51, 100), "101-200": D["rank"] > 100, "24 and under": D.age < 25, "25-27": (D.age >= 25) & (D.age < 28), "28 and over": D.age >= 28}
    g = {n: (*holds(P, y, m), int(np.sum(m))) for n, m in G.items()}; a, b = holds(P, y)
    ok = {"pinball loss": hi < 0 and (by < 0).sum() >= min(5, len(by)), "all together": 44 <= a <= 56 and 74 <= b <= 86, "every group": all(40 <= x[0] <= 60 for x in g.values()), "from December": dec is None or (40 <= dec[0] <= 60 and 70 <= dec[1] <= 90)}
    return dict(d=float(d.mean()), base=float(pinball(B, y).mean()), lo=float(lo), hi=float(hi), won=int((by < 0).sum()), of=len(by), all=(a, b), g=g, ok=ok)


def december(clone, ids, C, age2y):
    """The experts' top 200 on Dec 20, 2021-2025, and the same players 12 months on, on the KTC scale."""
    birth = {r["fantasypros_id"].split(".")[0]: r["birthdate"] for r in csv.DictReader(open(ids, encoding="utf-8")) if r["fantasypros_id"] not in ("", "NA") and r["birthdate"] not in ("", "NA")}; floor = C[FLOOR_RANK - 1]; out = []
    for y in range(2021, 2026):
        (d0, A), (d1, B) = dp_file(clone, f"{y}-12-25"), dp_file(clone, f"{y + 1}-12-25"); pos = {r["fp_id"].split(".")[0]: r["pos"] for r in A if r.get("fp_id")}; a, b = expert_values(A, C), expert_values(B, C); print(f"    {y}: {d0} to {d1}")
        for i, v in sorted(a.items(), key=lambda z: -z[1])[:POOL]:
            if i in birth: ag = (pd.Timestamp(d0) - pd.Timestamp(birth[i])).days / 365.25; out.append(dict(id=i, season=y, pos=pos[i], age=ag, a2=age2y(pos[i], ag), v=v, y=np.log(b.get(i, floor) / v)))
    return pd.DataFrame(out)


def h6(clone, ids):
    d = json.load(open(KTC)); rows = [dict(zip(d["cols"], r)) for r in d["rows"]]; age2y = live_curve(open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()); M, C, _ = panel(rows, age2y)
    print("LOOK H6 (KTC_PLAN.md, revision 4). The likely range of a player's KTC price a year out: quantile regressions on position, age curve and price. Top 200 on Sept 1, one start year left out")
    y, P, B = h6_score(M); print("  From December (the experts' prices):"); E = december(clone, ids, C, age2y); PE = Ranges(M, y).predict(E); dec = holds(PE, E.y.values); R = h6_rule(M, y, P, B, dec)
    print(f"  12 months, {len(M)} player-years: pinball loss {R['base']:.4f} -> {R['base'] + R['d']:.4f}, {R['d']:+.4f} [{R['lo']:+.4f}, {R['hi']:+.4f}], better in {R['won']} of {R['of']} start years")
    print(f"  the likely range (25th-75th) held {R['all'][0]:.0f}% and the wide one (10th-90th) {R['all'][1]:.0f}%; by group, likely / wide: " + ", ".join(f"{n} {a:.0f} / {b:.0f} ({c})" for n, (a, b, c) in R["g"].items()))
    print(f"  by start year: " + ", ".join(f"{int(s)} {holds(P, y, M.season == s)[0]:.0f} / {holds(P, y, M.season == s)[1]:.0f}" for s in sorted(M.season.unique()))); print(f"  from December, {len(E)} player-years: {dec[0]:.0f}% / {dec[1]:.0f}%")
    print("  RULE: " + "; ".join(f"{a} {'ok' if v else 'NO'}" for a, v in R["ok"].items()) + f" -> {'PASS' if all(R['ok'].values()) else 'no'}")
    W = M[M.v24.notna()].reset_index(drop=True); y2, P2, B2 = h6_score(W, "v24"); R2 = h6_rule(W, y2, P2, B2); print(f"  reported, 24 months ({len(W)}): pinball {R2['d']:+.4f}, better in {R2['won']} of {R2['of']}; held {R2['all'][0]:.0f}% / {R2['all'][1]:.0f}%; by group " + ", ".join(f"{n} {a:.0f}" for n, (a, b, c) in R2["g"].items()))
    F = Ranges(M, y); print("  reported, examples (a price of 6,000 / 3,500, 12 months on: 10th, 25th, middle, 75th, 90th):")
    for p, a in (("WR", 23), ("WR", 28), ("RB", 23), ("RB", 27), ("QB", 25), ("QB", 32), ("TE", 24)):
        X = pd.DataFrame([dict(pos=p, a2=age2y(p, a + .5), v=v) for v in (6000, 3500)]); Q = np.exp(F.predict(X)) * X.v.values[:, None]; print(f"    {p} {a}: " + " | ".join(" ".join(f"{z:,.0f}" for z in q) for q in Q))


def h7(fc, ids, a="2026-01-01", b="2026-12-23"):
    d = json.load(open(KTC)); rows = [dict(zip(d["cols"], r)) for r in d["rows"]]; age2y = live_curve(open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()); M, C, floor = panel(rows, age2y); F = Ranges(M, np.log(1 + M.v12.values))
    H = json.load(open(fc))["players"]; birth = {r["sleeper_id"].split(".")[0]: r["birthdate"] for r in csv.DictReader(open(ids, encoding="utf-8")) if r["sleeper_id"] not in ("", "NA") and r["birthdate"] not in ("", "NA")}
    at = lambda t: {i: max(C[min(k, len(C) - 1)], floor) for k, i in enumerate(sorted((i for i, h in H.items() if h["v"].get(t)), key=lambda i: -H[i]["v"][t]))}; A, B = at(a), at(b)
    E = pd.DataFrame([dict(id=i, pos=H[i]["pos"], v=v, rank=k + 1, age=(pd.Timestamp(a) - pd.Timestamp(birth[i])).days / 365.25, y=np.log(B.get(i, floor) / v)) for k, (i, v) in enumerate(sorted(A.items(), key=lambda z: -z[1])[:POOL]) if i in birth]); E["a2"] = [age2y(p, x) for p, x in zip(E.pos, E.age)]
    P = F.predict(E); y = E.y.values; x, w = holds(P, y); below, above = 100 * (y < P[:, 1]).mean(), 100 * (y > P[:, 3]).mean()
    print(f"LOOK H7 (KTC_PLAN.md, revision 5), a diagnostic. H6's ranges, learned on KTC's Septembers, on FantasyCalc's own prices from {a} to {b}: its top {POOL}, {len(E)} with a birth date ({len(A)} players had a value on the first day, {len(B)} on the last)")
    print(f"  the likely range held {x:.0f}% and the wide one {w:.0f}%; {below:.0f}% ended under the likely range, {above:.0f}% over it"); G = [(p, E.pos == p) for p in POS4] + [("top 50", E["rank"] <= 50), ("51-100", E["rank"].between(51, 100)), ("101-200", E["rank"] > 100), ("24 and under", E.age < 25), ("25-27", (E.age >= 25) & (E.age < 28)), ("28 and over", E.age >= 28)]
    print("  by group, likely / wide: " + ", ".join(f"{n} {holds(P, y, m)[0]:.0f} / {holds(P, y, m)[1]:.0f} ({int(m.sum())})" for n, m in G)); print(f"  typical change either way: FantasyCalc {100 * np.expm1(np.median(np.abs(y))):.0f}%, KTC Sept to Sept {100 * np.expm1(np.median(np.abs(np.log(1 + M.v12)))):.0f}%")
    print("  READING -> " + ("the experts' slow prices were the problem: January re-files H6 with a market that moves" if 40 <= x <= 60 and 70 <= w <= 90 else "prices move less from a winter start: January's version learns its width by time of year" if x > 60 else "the ranges are too narrow here: H6 needs more than a new check"))


WINTERS = (("2024-12-19", "2025-12-16"), ("2025-12-23", "2026-12-22"))


def winter(A, B, birth, C, floor, age2y, day, season):
    """[(id, position, price)] at both ends -> the top 200 at the start with a birth date, and each one's change on the 2026 scale by rank"""
    at = lambda L: {i: max(C[min(k, len(C) - 1)], floor) for k, (i, p, v) in enumerate(sorted((x for x in L if x[1] in POS4 and x[2] > 0), key=lambda x: -x[2]))}; a, b, pos = at(A), at(B), {i: p for i, p, v in A}
    E = pd.DataFrame([dict(id=i, pos=pos[i], v=v, rank=k + 1, age=(pd.Timestamp(day) - pd.Timestamp(birth[i])).days / 365.25, y=np.log(b.get(i, floor) / v), season=season) for k, (i, v) in enumerate(sorted(a.items(), key=lambda z: -z[1])[:POOL]) if i in birth])
    E["a2"] = [age2y(p, x) for p, x in zip(E.pos, E.age)]; return E


def h8_rule(P, y, season):
    a = holds(P, y); by = {int(s): holds(P, y, season == s) for s in sorted(set(season))}; return {"both winters together": 40 <= a[0] <= 60 and 70 <= a[1] <= 90, "each by itself": all(35 <= x[0] <= 65 and 65 <= x[1] <= 95 for x in by.values())}, a, by


def h8(folder, ids):
    d = json.load(open(KTC)); rows = [dict(zip(d["cols"], r)) for r in d["rows"]]; age2y = live_curve(open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()); M, C, floor = panel(rows, age2y)
    birth = {r["sleeper_id"].split(".")[0]: r["birthdate"] for r in csv.DictReader(open(ids, encoding="utf-8")) if r["sleeper_id"] not in ("", "NA") and r["birthdate"] not in ("", "NA")}
    read = lambda t: [(r["player_id"] if r["player_id"] not in ("", "NA") else r["name"], r["position"], float(r["ktc_value"])) for r in csv.DictReader(open(os.path.join(folder, f"ktc_{t}.csv"), encoding="utf-8"))]; E, P = [], []
    print("LOOK H8 (KTC_PLAN.md, revision 6). H6's ranges, learned on the September starts already over, on KTC's own prices from one December to the next")
    for a, b in WINTERS:
        y0 = int(a[:4]); T = M[M.season < y0]; e = winter(read(a), read(b), birth, C, floor, age2y, a, y0); E.append(e); P.append(Ranges(T, np.log(1 + T.v12.values)).predict(e)); print(f"  {a} to {b}: {len(e)} of the top {POOL} with a birth date; ranges from {int(T.season.min())}-{int(T.season.max())}")
    E, P = pd.concat(E, ignore_index=True), np.vstack(P); y = E.y.values; ok, al, by = h8_rule(P, y, E.season.values); below, above = 100 * (y < P[:, 1]).mean(), 100 * (y > P[:, 3]).mean()
    print(f"  both winters, {len(E)} players: the likely range held {al[0]:.0f}% and the wide one {al[1]:.0f}%; {below:.0f}% ended under the likely range, {above:.0f}% over it; by winter " + ", ".join(f"{s} {x[0]:.0f} / {x[1]:.0f}" for s, x in by.items()))
    print("  RULE: " + "; ".join(f"{k} {'ok' if v else 'NO'}" for k, v in ok.items()) + f" -> {'PASS' if all(ok.values()) else 'no'}")
    G = [(p, E.pos == p) for p in POS4] + [("top 50", E["rank"] <= 50), ("51-100", E["rank"].between(51, 100)), ("101-200", E["rank"] > 100), ("24 and under", E.age < 25), ("25-27", (E.age >= 25) & (E.age < 28)), ("28 and over", E.age >= 28)]
    print("  reported, likely / wide: " + ", ".join(f"{n} {holds(P, y, m)[0]:.0f} / {holds(P, y, m)[1]:.0f} ({int(m.sum())})" for n, m in G)); print(f"  off KTC's list a year later: {100 * np.mean([v <= np.log(floor / x) + 1e-9 for v, x in zip(y, E.v)]):.0f}% at the floor value")


def export(out):
    d = json.load(open(KTC)); rows = [dict(zip(d["cols"], r)) for r in d["rows"]]; age2y = live_curve(open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()); M, C, floor = panel(rows, age2y)
    P = [dict(season=int(s), id=i, pos=p, age=float(a), a2=float(z), rank=int(k), v=float(v), w12=float(v * (1 + x)), w24=float(v * (1 + y)) if y == y else None, off12=bool(abs(v * (1 + x) - floor) < 1e-6), off24=bool(y == y and abs(v * (1 + y) - floor) < 1e-6))
         for s, i, p, a, z, k, v, x, y in zip(M.season, M.id, M.pos, M.age, M.a2, M["rank"], M.v, M.v12, M.v24)]
    json.dump({"top": float(C[0]), "floor": float(floor), "players": P}, open(out, "w")); print(f"{len(P)} player-years; at the floor a year on {sum(p['off12'] for p in P)}, two years on {sum(p['off24'] for p in P)}")


def main():
    d = json.load(open(KTC)); rows = [dict(zip(d["cols"], r)) for r in d["rows"]]; age2y = live_curve(open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()); M, C, floor = panel(rows, age2y); G = bt3c()
    print(f"HOLD ON KTC'S OWN PRICES. Preseason superflex values, 2020-2026, each year put on the 2026 scale by rank; top {POOL} at the start (n {len(M)} player-years, starts 2020-2025); off the list = {floor:.0f}, the 400th player's.")
    ours = json.load(open(os.path.join(ROOT, "ktc-history.json")))["days"]; day = min(ours); site = {k.split("|")[0]: v[0] for k, v in ours[day].items()}; a26 = {r["name"]: r["val"] for r in rows if r["year"] == 2026 and r["vt"] == "actual"}; both = sorted(set(site) & set(a26))
    print(f"STEP 0. The archive's 2026 list against this site's own KTC file ({day}): {len(both)} names in both, rank correlation {pd.Series([a26[n] for n in both]).corr(pd.Series([site[n] for n in both]), method='spearman'):.3f}")
    print("\nLOOK H1. bt3c.py's simulated trades, 3,000 per start year, sides within 15%. Statistic: share of near-even trades (Market within 5 points, Hold past 5) where Hold's side is ahead")
    o, ok = h1(M, G); print("  RULE: " + "; ".join(f"{k} {'ok' if v else 'NO'}" for k, v in ok.items()) + f" -> {'HOLDS' if all(ok.values()) else 'does not hold'}"); curve_table(M)
    F = forecasts(); D = gaps(M.merge(F, left_on=["id", "year"], right_on=["player_id", "year"])); Mh, _, _ = panel(rows, age2y, 0.5); Dh = gaps(Mh.merge(F, left_on=["id", "year"], right_on=["player_id", "year"]))
    R = {"v12": h2(D, "v12"), "v24": h2(D[D.v24.notna()].reset_index(drop=True), "v24"), "half": h2(Dh[Dh.v24.notna()].reset_index(drop=True), "v24")}
    print(f"\nLOOK H2. The forecast gap added to the curve, today's price and position. Log change in value from the start year's average, one start year left out; {len(D)} player-years (12 months), {int(D.v24.notna().sum())} (24)")
    for c, nm in (("v12", "12 months"), ("v24", "24 months"), ("half", "24 months, half the floor")):
        x = R[c]; print(f"  {nm}: squared error {x['base']:.4f} -> {x['base'] + x['d']:.4f}, {x['d']:+.4f} [{x['lo']:+.4f}, {x['hi']:+.4f}], better in {x['won']} of {x['of']} start years; absolute error {x['mae']:+.4f}; γ " + " ".join(f"{v:+.2f}" for v in x["co"]))
    ok = h2_rule(R); print("  RULE: " + "; ".join(f"{k} {'ok' if v else 'NO'}" for k, v in ok.items()) + f" -> {'PASS (provisional)' if all(ok.values()) else 'no'}")
    for c, nm in (("v12", "12 months"), ("v24", "24 months")):
        z = D[D[c].notna()].reset_index(drop=True); res = pd.Series(R[c]["res"]); f = z.groupby("season").g.transform(lambda v: pd.qcut(v, 5, labels=False)); print(f"  reported, {nm}: beat players of the same age, price and position, by fifth of the gap (pricey to cheap): " + ", ".join(f"{100 * (res[f == i] > 0).mean():.0f}%" for i in range(5)))
        print("    by position, cheapest third minus priciest third, average log change against like players: " + ", ".join(f"{p} {res[(z.pos == p) & (z.g >= z[z.pos == p].g.quantile(2 / 3))].mean() - res[(z.pos == p) & (z.g <= z[z.pos == p].g.quantile(1 / 3))].mean():+.2f}" for p in POS4))


def selftest():
    ok = []; age2y = live_curve(open(os.path.join(ROOT, "index.html"), encoding="utf-8").read())
    def t(n, c, note=""): ok.append(bool(c)); print(("ok   " if c else "FAIL ") + n + (f"  ({note})" if note else ""))
    def fake(kind, seed, scale=lambda y: 1.0):
        r = np.random.default_rng(seed); P = []
        for i in range(900): P.append(dict(i=i, pos=POS4[r.choice(4, p=[.15, .3, .4, .15])], a0=21 + 12 * r.random(), s=r.normal(6.9, 1.0), in_=2020 + int(r.integers(-6, 7))))
        out = []
        for y in range(2020, 2027):
            for p in P:
                if y < p["in_"]: continue
                a = p["a0"] + max(0, y - max(p["in_"], 2020)); lv = p["s"] + r.normal(0, .25)
                if kind == "curve": lv += sum(0.5 * np.log(age2y(p["pos"], p["a0"] + k)) for k in range(max(0, y - max(p["in_"], 2020))))
                v = np.exp(lv) * scale(y)
                if v > 60 * scale(y): out.append(dict(year=y, name=f"P{p['i']}", pos=p["pos"], age=a, val=v, vt="actual", gsis_id=f"00-{p['i']:07d}"))
        return out
    A = fake("curve", 1); M, C, fl = panel(A, age2y); o = hold(M, bt3c()); t("H1: values that follow the curve are found", o["r24"]["share"] > 60 and all(w > 0 for w in o["r24"]["w"].values()), f"{o['r24']['share']:.0f}%")
    M0, _, _ = panel(fake("none", 2), age2y); o0 = hold(M0, bt3c()); t("H1: values that ignore age give a coin flip", abs(o0["r24"]["share"] - 50) < 5, f"{o0['r24']['share']:.0f}%")
    B = [dict(r, val=r["val"] * (0.4 + 0.1 * (r["year"] - 2020)) if r["year"] < 2026 else r["val"]) for r in A]; MB, _, _ = panel(B, age2y); t("a year's whole scale moving changes nothing", np.allclose(M.v24.fillna(9), MB.v24.fillna(9)) and np.allclose(M.v, MB.v))
    gone = [r for r in A if not (r["year"] == 2022 and r["name"] == A[0]["name"])]; Mg, _, f2 = panel(gone, age2y); x = Mg[(Mg.id == A[0]["gsis_id"]) & (Mg.year == 2020)]; t("a player off the list is worth the floor, not dropped", len(x) == 1 and abs((1 + x.v24.iloc[0]) * x.v.iloc[0] - f2) < 1e-6 if (M.id == A[0]["gsis_id"]).any() else True)
    t("estimated values never enter", len(panel(A + [dict(A[0], year=2021, name="E", gsis_id="x", vt="modeled", val=9999)], age2y)[0]) == len(M))
    try: panel(A + [dict(A[0])], age2y); t("a player listed twice stops the run", False)
    except AssertionError: t("a player listed twice stops the run", True)
    r = np.random.default_rng(9); n = 900; base = pd.DataFrame(dict(id=[f"p{i % 300}" for i in range(n)], season=[2020 + i // 180 for i in range(n)], pos=[POS4[i % 4] for i in range(n)], age=21 + 11 * r.random(n))); base["E"] = 25 - 0.4 * base.age + r.normal(0, 6, n); fair = 6 + 0.08 * base.E - 0.02 * base.age
    for nm, gm, want in (("H2: a real gap is found", 0.5, True), ("H2: cheap players rising only because they're cheap isn't called a gap", 0.0, False)):
        d = base.copy(); mis = r.normal(0, .35, n); d["v"] = np.exp(fair + mis + r.normal(0, .5, n) * (gm == 0)); lv = np.log(d.v); d["a2"] = [age2y(p, a) for p, a in zip(d.pos, d.age)]
        for c in ("v12", "v24"): d[c] = np.exp(np.log(d.a2) * .7 - gm * mis - 0.15 * (lv - lv.mean()) + r.normal(0, .3, n)) - 1
        d = gaps(d); R = {"v12": h2(d, "v12"), "v24": h2(d, "v24"), "half": h2(d, "v24")}; t(nm, all(h2_rule(R).values()) == want, f"{R['v24']['d']:+.4f} [{R['v24']['lo']:+.4f}, {R['v24']['hi']:+.4f}]")
    ev = expert_values([dict(pos="QB", fp_id="11", ecr_2qb="2.5"), dict(pos="PICK", fp_id="9", ecr_2qb="1"), dict(pos="WR", fp_id="12.0", ecr_2qb="1.2"), dict(pos="RB", fp_id="13", ecr_2qb="NA"), dict(pos="RB", fp_id="", ecr_2qb="3")], C); t("H3: ranks skip picks, blanks and players without an id", ev == {"12": C[0], "11": C[1]})
    for nm, share, want in (("H3: experts who know something are found", 0.45, True), ("H3: experts who only add noise aren't", 0.0, False)):
        d = base.copy(); truth = r.normal(0, .3, n); d["v"] = np.exp(7.5 + 0.05 * d.E + truth + r.normal(0, .25, n)); lv = np.log(d.v); d["lv"] = lv; d["a2"] = [age2y(p, a) for p, a in zip(d.pos, d.age)]; d["g"] = np.clip((share > 0) * (7.5 + 0.05 * d.E + truth - lv) + r.normal(0, .15, n), -1, 1)
        for c in ("v12", "v24"): d[c] = np.exp(np.log(d.a2) * .7 + share * (7.5 + 0.05 * d.E + truth - lv) - 0.1 * (lv - lv.mean()) + r.normal(0, .3, n)) - 1
        R = {"v12": h2(d, "v12", 3), "v24": h2(d, "v24", 3), "half": h2(d, "v24", 3)}; t(nm, all(h2_rule(R).values()) == want, f"{R['v24']['d']:+.4f} [{R['v24']['lo']:+.4f}, {R['v24']['hi']:+.4f}]")
    d = base.copy(); d["first"] = 0; d["v"] = np.exp(7 + r.normal(0, .5, n)); fr = {i: 2020 + k % 6 for k, i in enumerate(sorted(set(d.id)))}
    for nm, up, want in (("H5: rookies who gain are found", 0.35, True), ("H5: rookies like anyone else aren't", 0.0, False)):
        z = d.copy(); z["a2"] = [age2y(p, a) for p, a in zip(z.pos, z.age)]; ro = np.array([fr[i] == s_ for i, s_ in zip(z.id, z.season)])
        for c in ("v12", "v24"): z[c] = np.exp(np.log(z.a2) * .7 + up * ro - 0.1 * (np.log(z.v) - 7) + r.normal(0, .3, n)) - 1
        z = flag_rookies(z, fr); R = {"v12": h2(z, "v12", 5), "v24": h2(z, "v24", 5), "half": h2(z, "v24", 5)}; t(nm, all(h2_rule(R).values()) == want and int(z.g.sum()) == int(ro.sum()), f"{int(z.g.sum())} rookies, {R['v24']['d']:+.4f} [{R['v24']['lo']:+.4f}, {R['v24']['hi']:+.4f}]")
    n6 = 1200; z = pd.DataFrame(dict(id=[f"q{i % 400}" for i in range(n6)], season=[2020 + i // 200 for i in range(n6)], pos=[POS4[i % 4] for i in range(n6)], age=21 + 11 * r.random(n6), rank=[i % 200 + 1 for i in range(n6)])); z["v"] = 9999 * np.exp(-z["rank"] / 140.0); z["a2"] = [age2y(p, a) for p, a in zip(z.pos, z.age)]
    wide = 0.15 + 0.45 * (z["rank"] / 200); z["v12"] = np.exp(0.8 * np.log(z.a2) + r.normal(0, 1, n6) * wide) - 1; y_, P_, B_ = h6_score(z); R = h6_rule(z, y_, P_, B_); t("H6: ranges that widen with price and age are found, and hold what they should", all(R["ok"].values()), f"{R['d']:+.4f}, {R['all'][0]:.0f}% / {R['all'][1]:.0f}%")
    z["v12"] = np.exp(r.normal(0, 1, n6) * 0.35) - 1; y_, P_, B_ = h6_score(z); R = h6_rule(z, y_, P_, B_); t("H6: nothing to find beyond the position reads as no gain", not R["ok"]["pinball loss"], f"{R['d']:+.4f}")
    y_, P_, B_ = h6_score(z.assign(v12=lambda q: np.exp(r.normal(0, 1, n6) * np.where(q.season == 2023, 1.6, 0.2)) - 1)); t("H6: a year unlike the others breaks the coverage, and it shows", abs(holds(P_, y_, z.season == 2023)[0] - 50) > 15); t("H6: percentiles never cross", (np.diff(P_, axis=1) >= 0).all())
    CC = np.linspace(9999, 100, 500); L0 = [(f"w{i}", POS4[i % 4], 9000. - i) for i in range(300)] + [("pick", "PICK", 9999.)]; L1 = [(i, p, v) for i, p, v in L0 if i != "w3"]; e = winter(L0, L1, {f"w{i}": "2000-06-01" for i in range(300) if i != 5}, CC, CC[399], age2y, "2025-12-20", 2025)
    t("H8: picks aren't ranked, a player without a birth date is left out, one off the list falls to the floor, and the rest move up a spot", len(e) == POOL - 1 and e.v.iloc[0] == CC[0] and np.isclose(e.y[e.id == "w3"].iloc[0], np.log(CC[399] / CC[3])) and np.isclose(e.y[e.id == "w10"].iloc[0], np.log(CC[9] / CC[10])) and np.isclose(e.y[e.id == "w0"].iloc[0], 0), f"{len(e)}")
    q = np.tile([-1., -.5, 0., .5, 1.], (400, 1)); s0 = np.repeat([2024, 2025], 200); u = r.normal(0, .74, 400); u2 = u * np.repeat([.3, 2.2], 200)
    t("H8: its rule: even coverage passes, one tight and one wild winter don't", all(h8_rule(q, u, s0)[0].values()) and not all(h8_rule(q, u2, s0)[0].values()))
    print(f"{sum(ok)} of {len(ok)} passed"); sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    selftest() if SELF else h3(sys.argv[sys.argv.index("--h3") + 1]) if "--h3" in sys.argv else export(sys.argv[sys.argv.index("--panel") + 1]) if "--panel" in sys.argv else h5() if "--h5" in sys.argv else h6(*sys.argv[sys.argv.index("--h6") + 1:][:2]) if "--h6" in sys.argv else h7(*sys.argv[sys.argv.index("--h7") + 1:][:2]) if "--h7" in sys.argv else h8(*sys.argv[sys.argv.index("--h8") + 1:][:2]) if "--h8" in sys.argv else main()
