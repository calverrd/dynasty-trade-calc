"""PLAN.md, second step: what each kind of weather adds on its own. python3 parts.py RAW_DIR [data/weather-effect.json]"""
import contextlib, io, json, os, runpy, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RAW, OUT = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
with contextlib.redirect_stdout(io.StringIO()):
    sys.argv = [sys.argv[0], RAW]; L = runpy.run_path(os.path.join(HERE, "lab.py"))
g, known, C, S, POS, PASS, N = (L[k] for k in ("g", "known", "C", "S", "POS", "PASS", "N")); rng = np.random.default_rng(L["SEED"] + 1); lines = []


def say(*a): s = " ".join(str(x) for x in a); print(s); lines.append(s)


cold, bitter, hot = (known & m for m in ((g.temp_m > 20) & (g.temp_m <= 32), g.temp_m <= 20, g.temp_m > 85))
KIND = {"rain": [("little", C["A little rain"]), ("rain", C["Rain"]), ("heavy", C["Heavy rain"])], "snow": [("snow", C["Snow"]), ("deep", C["Heavy snow"])],
        "wind": [("w10", known & (g.wind_m >= 10) & (g.wind_m < 20)), ("w20", C["Wind 20+"])], "cold": [("cold", cold), ("bitter", bitter)], "hot": [("hot", hot)], "roof": [("indoors", C["Indoors"])]}
use = (known | C["Indoors"]).to_numpy(); GROUP = {"pass": PASS, **{p: [p] for p in POS}}
Y = {k: (sum(S["pts"][p].to_numpy() for p in v)[use], sum(S["base"][p].to_numpy() for p in v)[use]) for k, v in GROUP.items()}


def solve(X, k, w):
    a, b = Y[k]; W = b * w; A = (X * W[:, None]).T @ X; r = X.T @ ((a - b) * w); return np.linalg.solve(A + 1e-9 * np.eye(len(A)), r)


def design(terms): return np.column_stack([np.ones(int(use.sum()))] + [m.to_numpy()[use].astype(float) for _, m in terms])


while True:   # a heavier part that isn't at least as bad joins the lighter one of its kind
    terms = [t for v in KIND.values() for t in v]; X = design(terms); b = dict(zip([n for n, _ in terms], solve(X, "pass", np.ones(len(X)))[1:])); hit = False
    for v in KIND.values():
        for i in range(1, len(v)):
            if b[v[i][0]] > b[v[i - 1][0]] and v[0][0] != "indoors": say("pooled:", v[i - 1][0], "+", v[i][0], f"({100 * b[v[i - 1][0]]:+.1f}, {100 * b[v[i][0]]:+.1f})"); v[i - 1] = (v[i - 1][0], v[i - 1][1] | v[i][1]); v.pop(i); hit = True; break
        if hit: break
    if not hit: break
n = len(X); draws = [np.bincount(rng.integers(0, n, n), minlength=n).astype(float) for _ in range(N)]; R = {}
for k in GROUP:
    pt = solve(X, k, np.ones(n)); B = np.array([solve(X, k, w) for w in draws]); lo, hi = np.percentile(B, [5, 95], axis=0); R[k] = [(100 * pt[i], 100 * lo[i], 100 * hi[i]) for i in range(len(pt))]
fmt = lambda c: f"{c[0]:+.1f}{'*' if c[1] <= 0 <= c[2] else ''} [{c[1]:+.1f}, {c[2]:+.1f}]"
say(f"population: {n} games, regular season 2000-2026 through Week {int(g[g.season == 2026].week.max())}: {int(known.sum())} outdoor with measured weather, {int(C['Indoors'].sum())} indoors")
say("least squares on all terms at once, full sample; [90% range, whole games redrawn 3,000 times]; * = the range includes 0. Against an ordinary day outdoors"); say("part | games | " + " | ".join(GROUP))
for i, (nm, m) in enumerate(terms): say(nm, "|", int(m.sum()), "|", " | ".join(fmt(R[k][i + 1]) for k in GROUP))
say("ordinary day outdoors against the players' own averages |", int((known & ~sum((m for nm, m in terms if nm != "indoors"), C["Fair"] & False).astype(bool)).sum()), "|", " | ".join(fmt(R[k][0]) for k in GROUP))
fit = {k: X[:, 1:] @ np.array([c[0] for c in R[k][1:]]) for k in GROUP}; idx = np.flatnonzero(use)
said = lambda mask, k="pass": (lambda q: (100 * (Y[k][0][q].sum() / Y[k][1][q].sum() - 1) - R[k][0][0], (fit[k][q] * Y[k][1][q]).sum() / Y[k][1][q].sum(), int(q.sum())))(mask & (Y[k][1] > 0))
rainy = ((C["Rain"] | C["Heavy rain"]).to_numpy())[use]; wd = g.wind_m.fillna(0).to_numpy()[use]; out = known.to_numpy()[use]
say("\ncheck, passing game: what happened / the sum of the parts")
for nm, m in (("rain 1+ mm with wind 15+", rainy & (wd >= 15)), ("rain 1+ mm with wind 10+", rainy & (wd >= 10)), ("Big (-10 or worse)", out & (fit["pass"] <= -10)), ("Some (-5 to -10)", out & (fit["pass"] <= -5) & (fit["pass"] > -10)),
              ("Slight (-2 to -5)", out & (fit["pass"] <= -2) & (fit["pass"] > -5)), ("None", out & (fit["pass"] > -2))):
    a, b, c = said(m); say(f"{nm}: {c} games ({100 * c / out.sum():.1f}% of outdoor games), {a:+.1f} / {b:+.1f}")
say("\nout of sample: each season 2010-2026 by parts fit on the seasons before it (passing game)"); sea = g.season.to_numpy()[use]; oos = np.full(n, np.nan)
for y in range(2010, 2027): b = solve(X, "pass", (sea < y).astype(float)); oos[sea == y] = 100 * (X[sea == y][:, 1:] @ b[1:])
new = out & (sea >= 2010) & (Y["pass"][1] > 0); act = Y["pass"][0] / np.where(Y["pass"][1] > 0, Y["pass"][1], np.nan) - 1; base = 100 * np.average(act[new & (np.abs(oos) < 0.5)], weights=Y["pass"][1][new & (np.abs(oos) < 0.5)])
for nm, m in (("Big", oos <= -10), ("Some", (oos <= -5) & (oos > -10)), ("Slight", (oos <= -2) & (oos > -5)), ("None", oos > -2)):
    q = new & m; w = Y["pass"][1][q]; d = rng.integers(0, q.sum(), (N, int(q.sum()))); r = 100 * (act[q][d] * w[d]).sum(1) / w[d].sum(1) - base
    say(f"{nm}: {int(q.sum())} games, {100 * np.average(act[q], weights=w) - base:+.1f} [{np.percentile(r, 5):+.1f}, {np.percentile(r, 95):+.1f}] / {np.average(oos[q], weights=w):+.1f}")
say(f"correlation, {int(new.sum())} outdoor games: {np.corrcoef(oos[new], act[new])[0, 1]:.2f}")
page = {"note": "What each kind of weather has added to or taken off fantasy points, in percent, against an ordinary day outdoors: v = [change, low, high] with a 90% range, ok = 1 when the range leaves out 0. scripts/backtests/weather_report (PLAN.md, second step). Read by the Weather tab only",
        "seasons": [2000, 2026], "through": int(g[g.season == 2026].week.max()), "games": int(known.sum()), "indoor_games": int(C["Indoors"].sum()), "cols": list(GROUP),
        "parts": {nm: {"g": int(m.sum()), "v": [[round(x, 1) for x in R[k][i + 1]] for k in GROUP], "ok": [int(not (R[k][i + 1][1] <= 0 <= R[k][i + 1][2])) for k in GROUP]} for i, (nm, m) in enumerate(terms)}}
if OUT: json.dump(page, open(OUT, "w"), separators=(",", ":"))
open(f"{HERE}/out/parts.txt", "w").write("\n".join(lines) + "\n")
