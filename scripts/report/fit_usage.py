#!/usr/bin/env python3
"""Fit the usage forecast behind Movers -> Usage 2.0 and freeze it in scripts/report/usage_model.json.

Usage: python3 scripts/report/fit_usage.py REPO_DIR [--through YEAR] [--out FILE] [--grade]     (needs numpy only)

What it is (tested as J70, scripts/backtests/usage_moves on swarm/dec-updates: list E and the QB list): for each position, a ridge
(alpha 10, standardised inputs) on usage measures in three windows (his earlier games this season, his last 3, his newest one). It forecasts how far
his expected points (XFP) over the next 3 games will land from what his season average alone predicts (a straight line per position). RB / WR / TE: snap
share, carry share, target share, air-yard share, XFP. QB: expected passing points, expected rushing points, carries, attempts, snap share. No points scored in it.
Fit on 2013-2025 (snap counts start in 2013), recap Weeks 5-13, players with 2+ of the next 3 games. Refit once a year, never by the weekly job.
--through 2024 refits without 2025 (the test that the frozen numbers are the lab's own: tests/test_usage.py)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_usage as bu

FIRST, LAST, WEEKS, ALPHA = 2013, 2025, range(5, 14), 10.0   # NUMBERS.md N261


def rows(root, y0, y1):
    out = []
    for y in range(y0, y1 + 1):
        S = bu.Season(root, y)
        for W in WEEKS:
            for r in S.players(W) + S.qbs(W):
                fut = S.after(r, W); r["nx"] = float(np.mean([f["xf"] for f in fut])) if len(fut) >= 2 else None; r["y"], r["W"] = y, W; out.append(r)
    return out


def fit(R):
    m = {}
    for pos in ("RB", "WR", "TE", "QB"):
        t = [r for r in R if r["pos"] == pos and r["nx"] is not None]; X = np.array([r["x"] for r in t]); sx, nx = np.array([r["avg"] for r in t]), np.array([r["nx"] for r in t])
        b1, b0 = np.polyfit(sx, nx, 1); y = nx - (b0 + b1 * sx); mu, sd = X.mean(0), X.std(0); sd[sd == 0] = 1; Z = (X - mu) / sd
        w = np.linalg.solve(Z.T @ Z + ALPHA * np.eye(Z.shape[1]), Z.T @ (y - y.mean())); m[pos] = dict(line=[float(b0), float(b1)], c=float(y.mean() - (w / sd) @ mu), w=[float(v) for v in w / sd], n=len(t))
    return m


def main():
    a = sys.argv[1:]; root = a[0]; last = int(a[a.index("--through") + 1]) if "--through" in a else LAST
    out = a[a.index("--out") + 1] if "--out" in a else os.path.join(root, "scripts/report/usage_model.json")
    R = rows(root, FIRST, last); m = dict(through=last, first=FIRST, weeks=[WEEKS[0], WEEKS[-1]], alpha=ALPHA, inputs=dict(skill=bu.names(bu.MEAS), QB=bu.names(bu.QMEAS)), pos=fit(R))
    if "--grade" in a:   # walk-forward: the forecast on the players the page would have listed, against what happened
        g = []
        for y in range(2016, last + 1):
            mm = dict(pos=fit([r for r in R if r["y"] < y]))
            for W in WEEKS:
                D = [r for r in R if r["y"] == y and r["W"] == W]; [bu.forecast(mm, r) for r in D]; g += [r for l in bu.lists(D).values() for r in l if r["nx"] is not None]
        for k in ("up", "down", "hurt", "qb_up", "qb_down"):
            e = [r for r in g if r["list"] == k]; sg = 1 if k.endswith("up") else -1
            if e: print(f"{k}: {len(e)} players 2016-{last}: average {np.mean([r['avg'] for r in e]):.1f}, forecast {np.mean([r['exp'] for r in e]):.1f}, next 3 games {np.mean([r['nx'] for r in e]):.1f}; miss {np.mean([abs(r['exp'] - r['nx']) for r in e]):.2f} (his average {np.mean([abs(r['avg'] - r['nx']) for r in e]):.2f}, last 3 {np.mean([abs(r['xf3'] - r['nx']) for r in e]):.2f}); on the right side of his average {np.mean([(r['nx'] - r['avg']) * sg > 0 for r in e]):.0%}")
    with open(out, "w") as f: json.dump(m, f, separators=(",", ":")); f.write("\n")
    print("wrote", out, {k: v["n"] for k, v in m["pos"].items()})


if __name__ == "__main__": main()
