#!/usr/bin/env python3
"""Hold on KTC's own prices (H1) and the forecast gap (H2). Plan and pass rules: KTC_PLAN.md, filed with this script before any run.
usage: python3 -I ktc_check.py REPO RAW_DIR KTC_ARCHIVE_JSON [--selftest]
REPO's index.html gives the live curve; RAW_DIR as outlook_lab/outlook.py; the archive is {cols, rows}, one row per player-year."""
import ast, json, os, re, runpy, sys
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


def h2(D, col, floor_name=""):
    a, _ = fold_errors(D, col, []); b, co = fold_errors(D, col, ["g"]); d2, d1 = b ** 2 - a ** 2, np.abs(b) - np.abs(a); ids = D.id.values; u, inv = np.unique(ids, return_inverse=True)
    sm, ct = np.bincount(inv, d2), np.bincount(inv); r = np.random.default_rng(17); bs = []
    for _ in range(NB):
        w = np.bincount(r.integers(0, len(u), len(u)), minlength=len(u)); bs.append((w * sm).sum() / (w * ct).sum())
    q = 100 * 0.10 / K / 2; by = pd.Series(d2).groupby(D.season.values).mean()
    return dict(d=float(d2.mean()), base=float((a ** 2).mean()), lo=float(np.percentile(bs, q)), hi=float(np.percentile(bs, 100 - q)), won=int((by < 0).sum()), of=len(by), mae=float(d1.mean()), co=co, res=a)


def h2_rule(R):
    m, y = R["v24"], R["v12"]
    return {"24 months, range below 0": m["hi"] < 0, "5 of 5 start years": m["won"] == m["of"], "12 months": y["d"] < 0, "γ above 0 in every fit": all(c > 0 for c in m["co"] + y["co"]),
            "half the floor and absolute error": R["half"]["d"] < 0 and m["mae"] < 0}


def forecasts():
    keep = sys.argv; sys.argv = ["outlook.py", ROOT, RAW]
    try: O = runpy.run_path(os.path.join(HERE, "outlook_lab", "outlook.py"), run_name="lib"); q = O["rows_for"](O["lab53"](RAW), RAW)
    finally: sys.argv = keep
    for h in (1, 2, 3): q[f"O{h}"], _ = O["forecast"](q, h, only=list(range(2019, 2025)))
    q = q[q.season.between(2019, 2024) & q.fit]; q["E"] = q.O1 + q.O2 + q.O3; return q.assign(year=q.season + 1)[["player_id", "year", "E", "ppg"]]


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
    print(f"{sum(ok)} of {len(ok)} passed"); sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    selftest() if SELF else main()
