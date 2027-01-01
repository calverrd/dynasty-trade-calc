#!/usr/bin/env python3
"""The dynasty page's own rest-of-season number, for the redraft repo's J157 (scripts/backtests/ros_mends/PLAN.md there), which grades its build beside it. Writes one pickle, outside the repo: pid, season, k, set (early, late), page, y.
No result is printed. usage: as lab.py (RAW_DIR, LAB_DIR, REDRAFT, INJ, ROST), then OUT.pkl"""
import os, sys
OUT = os.path.abspath(os.path.expanduser(sys.argv[1])); sys.argv = sys.argv[:1]; import numpy as np, pandas as pd
import page as P
M, J = P.M, P.J


def left(K, which):
    """the average of his chances over every graded game left, as page.py's `shown`, whose weekend set leaves the coming game out"""
    T = pd.read_pickle(f"{J.LAB}/team_weeks.pkl"); T = T[T.week <= M.LAST_WEEK].groupby(["season", "team"]).week.apply(lambda w: sorted(map(int, w))).to_dict(); G = pd.read_pickle(f"{J.LAB}/games.pkl"); G = {k: sorted(map(int, v)) for k, v in G.groupby(["season", "pid"]).week.apply(list).items()}; out = []
    for r in K.itertuples():
        k = int(r.k0); w = T[(r.season, r.team)]; last = max(x for x in G[(r.season, r.pid)] if x <= k); miss = sum(last < x <= k for x in w); tag = getattr(r, f"tag_{which}"); old = which == "tue" and tag != "IR"; out.append(np.mean([M.chance(P.C, r.position, r.av, tag, miss, t, k + 1 not in w, old) for t, x in enumerate(x for x in w if x > k)] or [np.nan]))
    return np.array(out)


if __name__ == "__main__":
    R, K, i, Y = P.L.rows(); g, pts, n = Y["tue"]; q = (n > 0) & (K.season.values > 2020); K, pts, n = K[q], pts[q], n[q]; assert np.allclose(P.shown(K, "tue")[0], left(K, "tue"))      # on a Tuesday the two are one
    D = pd.concat([pd.DataFrame(dict(pid=K.pid, season=K.season.astype(int), k=K.k0.astype(int), set=s, page=left(K, w) * K.spg.values, y=pts / n)) for s, w in (("early", "tue"), ("late", "end"))]); D.to_pickle(OUT); print(len(D), "rows,", D.page.isna().sum(), "without a number")
