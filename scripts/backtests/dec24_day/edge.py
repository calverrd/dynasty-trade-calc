#!/usr/bin/env python3
"""The Schedule Edge (sched_edge_v2 form B, the page's) for every offense, position and as-of week, walk-forward: each season's weights fit on 2002 to the season before.
From se_final.py's own code. Writes LAB_DIR/edge.pkl: yr, t (as of before week t), w (game week), tm, pos, ah (weeks ahead), edge (points for the position group, 0 = average)."""
import os, sys, io, contextlib
sys.path[:0] = [os.environ["SE"], os.environ["SL"]]; LAB = os.environ["LAB_DIR"]; sys.argv = ["x", LAB + "/se_w2_tmp.json"]
buf = io.StringIO()
with contextlib.redirect_stdout(buf): import se_final as F
N = F.N; out = []
for S in range(2014, 2027):
    A = N[N.yr == S].copy(); A["edge"] = 0.0
    tn = N[(N.yr < S) & (N.ah >= 1)]; tl = N[(N.yr < S) & (N.ah == 0) & N.dimp.notna() & N.dspr.notna()]; te = A[A.ah >= 1]; A.loc[te.index, "edge"] = F.ap(te, F.fit(tn, F.NOL), F.NOL); te = A[(A.ah == 0) & A.dimp.notna() & A.dspr.notna()]; A.loc[te.index, "edge"] = F.ap(te, F.fit(tl, F.LIN), F.LIN); out.append(A)
E = __import__("pandas").concat(out)[["yr", "t", "w", "tm", "opp", "pos", "ah", "edge", "res"]]; E.to_pickle(LAB + "/edge.pkl"); print(len(E)); print(E.groupby(["pos", "ah"]).edge.std().unstack().round(2))
