#!/usr/bin/env python3
"""A control added after J142's run (PLAN.md, "The page's own rule"): J142's T turns an injury tag into a chance by a fit; the page does it by counted return rates (ros_model.py `chance`, ros_coef.json "tags"). The same rows by the page's rule, beside T and the ranks. Chooses nothing. usage: as lab.py, without arguments; out/page.txt
The rates were counted on 2018-2025, these seasons among them: a small head start for the page."""
import json, os, sys
import numpy as np, pandas as pd
import lab as L
M, J = L.M, L.J; C = json.load(open(os.path.join(L.HERE, "..", "..", "proj", "ros_coef.json")))["tags"]


def shown(K, which):
    """his points a game x the average of his chances for the graded games left, as the page has them on that day"""
    T = pd.read_pickle(f"{J.LAB}/team_weeks.pkl"); T = T[T.week <= M.LAST_WEEK].groupby(["season", "team"]).week.apply(lambda w: sorted(map(int, w))).to_dict(); G = pd.read_pickle(f"{J.LAB}/games.pkl"); G = {k: sorted(map(int, v)) for k, v in G.groupby(["season", "pid"]).week.apply(list).items()}; out = []
    for r in K.itertuples():
        k = int(r.k0); w = T[(r.season, r.team)]; last = max([x for x in G[(r.season, r.pid)] if x <= k]); miss = sum(last < x <= k for x in w); left = [x for x in w if x > k]; tag = getattr(r, f"tag_{which}"); ir = tag == "IR"; bye = k + 1 not in w; old = which == "tue" and not ir      # on a Tuesday the report on file is last week's
        out.append(np.mean([M.chance(C, r.position, r.av, tag, miss, t, bye, old) for t, x in enumerate(left) if which == "tue" or x > k + 1] or [np.nan]))
    return np.array(out), K.spg.values


def main():
    R, K, i, Y = L.rows(); E = {w: K[f"ecr_{w}"].values.astype(float) for w in Y}; a, b = J.numbers(R, J.sleeper()); N = {"tue": a[i], "end": b[i]}
    for w, nm in (("tue", "Tuesday"), ("end", "weekend")):
        k = (Y[w][2] > 0) & (K.season.values > 2020); Q = K[k]; y = tuple(v[k] for v in Y[w]); pg = shown(Q, w); cut = lambda f: tuple(v[k] for v in L.made(K, f, w, N[w], E[w], *Y[w])); print(nm)
        for t, n, o in (("the fitted tags against the page's rule (T against the page)", cut("T"), pg), ("the projection against the page's rule (P)", cut("P"), pg), ("the ranks against the page's rule (E)", cut("E"), pg)): L.line(t, L.grade(Q, n, o, *y))
        al = J.today(); h, _ = J.hear(al, a if w == "tue" else b, *((al.ros_games.values.astype(float), al.ros_pts.values.astype(float)) if w == "tue" else J.later(al)[:2])); mv = (pg[0], h[i][k]); L.line("J141's own form with the page's rule for tags, against the page", L.grade(Q, mv, pg, *y)); L.line("the ranks (E) against that", L.grade(Q, cut("E"), mv, *y))
        g = Q[f"tag_{w}"].values != ""; r = L.grade(Q, cut("E"), pg, *y)["D"]; t = Q[["pid", "season", "k0"]].assign(t=g); r = r.merge(t, on=["pid", "season", "k0"]); print("  the ranks against the page's rule, by tag: " + "; ".join(f"{'tagged' if z else 'no tag'} {len(x)} rows {x.old.mean():.3f} -> {x.old.mean() + x.d.mean():.3f}" for z, x in r.groupby("t")))


if __name__ == "__main__": print(L.stamp(__file__)); main()
