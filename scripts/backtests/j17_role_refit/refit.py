#!/usr/bin/env python3
"""J17 / R33 (staged Dec 18 2026): the Role Forecast's constants rebuilt by one script, then WR's "≈ PPG" curve.

Chain (NOTES J17, Gemini's review): UTIL_W (the five-input forecast) -> UTIL_W2 (its last-4 / season blend) -> WR Q.
  windows  role_forecast_blend.py's: data/stats/<season>.json, every RB / WR / TE season with 8+ games, each game from
           his 4th to his 5th-last as "now"; target = PPR PPG over his next 4 games; inputs over his last 4 games (F)
           and his season to date (S): snap share, rush share, target share, air-yard share, PPR PPG
  UTIL_W   ridge (alpha 1, inputs standardised with numpy's std, as role_forecast_blend.py) on F, in raw units
  UTIL_W2  least squares of the target on [v1(last 4), v1(season)], v1 = UTIL_W; top = the 99th-percentile forecast
  WR Q     a quadratic of the target on the out-of-fold blend forecast (each season's forecast from a fit without it),
           as lab 57 shipped it; then the cap below
Cap (filed Dec 18, before any 2026 forecast is looked at; NOTES J17 asked for a round training quantile): **p95 of the
training forecasts**. Above it, Q's bonus (Q(x) - x) stays at its value at the cap and the curve runs at slope 1.
Why p95, not p97.5: lab 57 showed Q over-correcting only in the top 1%, and the cap must not be tuned on that tail;
p95 keeps the bend on the 95% of forecasts where it was tested in every decile and leaves the thin top 5% at the
plain forecast plus a fixed bonus. Choosing it from a look at 2016-2025's top residuals would repeat the problem that
made Gemini withdraw 16.5.
Modes: default prints the refit beside the shipped constants (in-sample on 2016-2025, so a check of the recipe, not a
test); `--confirm` (needs data/stats/2026.json final) scores the shipped and refit chains on 2026 windows (R33: the
refit has to match or beat the Dec 4 weights) and the capped Q against the plain forecast at WR.
usage: python3 -I refit.py REPO OUT_FILE [--confirm]
"""
import argparse, json, os, sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge

SEASONS = list(range(2016, 2026))
CAP_Q = 95          # NUMBERS N147: the cap's training quantile (filed Dec 18)
UTIL_W = {"RB": (1.6999, [0.03253, 6.84395, 12.65552, 0.15887, 0.33757]), "WR": (0.6621, [0.03233, 13.87153, 21.65826, -1.26954, 0.33745]),
          "TE": (0.4853, [0.0296, 27.69977, 22.58976, 7.82827, 0.17684])}             # index.html (N59)
UTIL_W2 = {"RB": (0.4047, 0.6311, -0.1918, 20.75), "WR": (0.2547, 0.7902, -0.3386, 18.24), "TE": (0.3579, 0.7084, -0.341, 15.05)}   # (N60)
F, S = [f"f{j}" for j in range(5)], [f"s{j}" for j in range(5)]


def windows(repo, seasons):
    R = []
    for y in seasons:
        d = json.load(open(os.path.join(repo, "data", "stats", f"{y}.json"))); C = d["cols"]
        for pid, p in d["players"].items():
            if p["pos"] not in ("RB", "WR", "TE", "QB"):
                continue
            for row in p["rows"]:
                r = dict(zip(C, row)); r.update(pid=pid, pos=p["pos"], yr=y); R.append(r)
    df = pd.DataFrame(R)
    num = [c for c in df.columns if c not in ("tm", "opp", "pid", "pos")]
    df[num] = df[num].apply(pd.to_numeric, errors="coerce").fillna(0)
    df["ppr"] = 0.04 * df.py + 4 * df.ptd - 2 * df.int + 0.1 * (df.ry + df.cy) + 6 * (df.rtd + df.ctd + df.sttd) + df.rec + 2 * (df.p2 + df.r2 + df.c2) - 2 * df.fl
    tc = df.groupby(["yr", "w", "tm"]).car.sum().rename("tcar"); df = df.join(tc, on=["yr", "w", "tm"])
    df["rsh"] = (df.car / df.tcar.replace(0, np.nan)).fillna(0)
    sk = df[df.pos.isin(["RB", "WR", "TE"])].sort_values(["pid", "yr", "w"])
    feats = lambda a: [a.snpp.mean(), a.rsh.mean(), a.tsh.mean(), a.aysh.mean(), a.ppr.mean()]
    out = []
    for (pid, yr), g in sk.groupby(["pid", "yr"]):
        g = g.reset_index(drop=True)
        if len(g) < 8:
            continue
        for i in range(3, len(g) - 4):
            out.append(dict(pid=pid, pos=g.pos[0], yr=yr, w=int(g.w[i]), nxt=g.iloc[i + 1:i + 5].ppr.mean(),
                            **{f"f{j}": v for j, v in enumerate(feats(g.iloc[i - 3:i + 1]))}, **{f"s{j}": v for j, v in enumerate(feats(g.iloc[:i + 1]))}))
    return pd.DataFrame(out)


def fit_w(X):
    """UTIL_W in raw units: (b0, [w...])."""
    A = X[F].values; mu, sd = A.mean(0), A.std(0) + 1e-9
    m = Ridge(alpha=1.0).fit((A - mu) / sd, X.nxt.values); w = m.coef_ / sd
    return float(m.intercept_ - (w * mu).sum()), [float(v) for v in w]


def v1(W, X, cols):
    b0, w = W; return b0 + X[cols].values @ np.array(w)


def fit_w2(W, X):
    Z = np.c_[v1(W, X, F), v1(W, X, S)]; lr = LinearRegression().fit(Z, X.nxt.values); p = lr.predict(Z)
    return (float(lr.coef_[0]), float(lr.coef_[1]), float(lr.intercept_), float(np.percentile(p, 99)))


def blend(W, W2, X):
    a, b, c, _ = W2; return c + a * v1(W, X, F) + b * v1(W, X, S)


def oof_blend(X):
    """Each season's blend forecast from W and W2 fit on the other seasons."""
    p = np.full(len(X), np.nan)
    for s in sorted(X.yr.unique()):
        tr, te = (X.yr != s).values, (X.yr == s).values
        W = fit_w(X[tr]); W2 = fit_w2(W, X[tr]); p[te] = blend(W, W2, X[te])
    return p


def fit_q(oof, y, q=CAP_Q):
    lr = LinearRegression().fit(np.c_[oof, oof ** 2], y); c1, c2 = lr.coef_
    return dict(c0=float(lr.intercept_), c1=float(c1), c2=float(c2), cap=float(np.percentile(oof, q)), cap_q=q,
                vertex=float(-c1 / (2 * c2)) if c2 else None)


def apply_q(Q, x):
    """Q below the cap; above it, x + Q's bonus at the cap (slope 1)."""
    x = np.asarray(x, float); qx = Q["c0"] + Q["c1"] * x + Q["c2"] * x * x
    c = Q["cap"]; at = Q["c0"] + Q["c1"] * c + Q["c2"] * c * c
    return np.where(x <= c, qx, x + (at - c))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("repo"); ap.add_argument("out"); ap.add_argument("--confirm", action="store_true")
    a = ap.parse_args()
    if a.confirm and not json.load(open(os.path.join(a.repo, "data", "stats", "2026.json"))).get("final"):
        sys.exit("--confirm waits for data/stats/2026.json to be final (the 2026 regular season)")
    L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))
    Wd = windows(a.repo, SEASONS)
    say(f"# J17 / R33: Role Forecast chain rebuilt on {SEASONS[0]}-{SEASONS[-1]} ({len(SEASONS)} seasons); cap at p{CAP_Q} of training forecasts")
    say("windows: " + ", ".join(f"{p} {int((Wd.pos == p).sum())}" for p in ("RB", "WR", "TE")) + " (role_forecast_blend.py / lab 57: RB 5707, WR 9455, TE 4404)")
    fit = {}
    for pos in ("RB", "WR", "TE"):
        X = Wd[Wd.pos == pos].reset_index(drop=True)
        W = fit_w(X); W2 = fit_w2(W, X); fit[pos] = dict(W=W, W2=W2)
        sw2 = fit_w2(UTIL_W[pos], X)
        say(f"\n## {pos}")
        say(f"  UTIL_W refit: b0 {W[0]:.4f}, w {[round(v, 5) for v in W[1]]}")
        say(f"  UTIL_W site : b0 {UTIL_W[pos][0]:.4f}, w {UTIL_W[pos][1]}")
        say(f"  UTIL_W2 on the site's UTIL_W: {tuple(round(v, 4) for v in sw2)} (site {UTIL_W2[pos]}: {'reproduces' if tuple(round(v, 2 if i == 3 else 4) for i, v in enumerate(sw2)) == UTIL_W2[pos] else 'differs'})")
        say(f"  UTIL_W2 on the refit: {tuple(round(v, 4) for v in W2)}")
        y = X.nxt.values; site = blend(UTIL_W[pos], UTIL_W2[pos], X); ref = blend(W, W2, X)
        say(f"  in-sample MAE (a recipe check, not a test): site {np.abs(site - y).mean():.4f}, refit {np.abs(ref - y).mean():.4f}")
        if pos == "WR":
            oof = oof_blend(X); Q = fit_q(oof, y); fit[pos]["Q"] = Q
            say(f"  WR Q on out-of-fold forecasts: {Q['c0']:+.4f} {Q['c1']:+.4f} x {Q['c2']:+.5f} x^2 (vertex {Q['vertex']:.1f}); cap p{CAP_Q} = {Q['cap']:.2f} PPG, "
                f"bonus there {apply_q(Q, [Q['cap']])[0] - Q['cap']:+.3f}")
            say(f"  increasing from 0 up: {'yes' if Q['vertex'] is not None and Q['vertex'] < 0 else 'NO'}")
    json.dump(fit, open(os.path.splitext(a.out)[0] + ".json", "w"), indent=1)
    if a.confirm:
        W26 = windows(a.repo, [2026])
        say("\n## Confirmation on 2026 (seen once)")
        for pos in ("RB", "WR", "TE"):
            X = W26[W26.pos == pos]; y = X.nxt.values
            site, ref = blend(UTIL_W[pos], UTIL_W2[pos], X), blend(fit[pos]["W"], fit[pos]["W2"], X)
            say(f"  {pos}: {len(X)} windows; MAE site {np.abs(site - y).mean():.4f}, refit {np.abs(ref - y).mean():.4f} -> refit "
                f"{'matches or beats' if np.abs(ref - y).mean() <= np.abs(site - y).mean() else 'trails'} the Dec 4 weights")
            if pos == "WR":
                q = apply_q(fit["WR"]["Q"], ref)
                say(f"  WR capped Q vs the plain refit forecast: MAE {np.abs(q - y).mean():.4f} vs {np.abs(ref - y).mean():.4f}; "
                    f"top-decile bias {np.mean((q - y)[ref >= np.percentile(ref, 90)]):+.3f} vs {np.mean((ref - y)[ref >= np.percentile(ref, 90)]):+.3f}")
    say("\n## Where I'd look hardest for my own error")
    say("- The in-sample numbers can't separate the refit from the site's weights; only --confirm on 2026 can.")
    say("- The cap was chosen on principle (a round quantile), not on 2016-2025's top residuals; it's still a hand-set number (N147).")
    say("- data/stats files carry the snap and share columns from 2016; a 2013-2015 rebuild (lab 58) would widen the window (rule 5).")
    open(a.out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
