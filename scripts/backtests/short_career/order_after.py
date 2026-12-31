"""After J107, no rule: what the right count does to the ORDER of the receivers' list (the points order, prospects_v3/order.py's own measure), beside its odds. J107's rule was about the odds; this was noticed on Dec 31 when the mended inputs were run through the whole build.
  python order_after.py      writes out/order.txt. Classes 2011-2023, each held out, best two seasons of Years 1-3"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "prospects_v3"), os.path.join(HERE, "..", "rookies_v2")]; sys.argv = sys.argv[:1]
import lab as J
from nextup import against, pairs
L = J.L; M = L.SIX["WR"]; W = np.r_[M[0], np.diff(M)]; D = J.load(); D = D[D.yr.between(J.FIRST, J.LAST)].sort_values(["yr", "pick"]).reset_index(drop=True); out = []
def say(s): print(s); out.append(s)
def points(col): A = D.assign(X=D[col]); return L.held(A, lambda T, Q: L.odds("WR", T, Q, "two", M)) @ W
D["site"], D["right"], D["draft"] = points("X0"), points("X1"), -D.pick; r = {k: pairs(D[k].values.astype(float), D.best_two.values, D.yr.values, np.ones(len(D), bool)) for k in ("site", "right", "draft")}
line = lambda x: f"{x['now']:.1%} against {x['was']:.1%}: {100 * (x['now'] - x['was']):+.2f} [95% {100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}], better in {x['better']} of {x['classes']}"
say(f"{len(D)} receivers of {J.FIRST}-{J.LAST}; pairs of one class in the right order, weighted by the points between them")
say("  right count against the site's: " + line(against([r["right"]], [r["site"]], .025))); say("  site's count against the draft: " + line(against([r["site"]], [r["draft"]], .025))); say("  right count against the draft: " + line(against([r["right"]], [r["draft"]], .025)))
top = D.assign(rs=D.groupby("yr").site.rank(ascending=False), rr=D.groupby("yr").right.rank(ascending=False), rd=D.groupby("yr").draft.rank(ascending=False)); say("  hits (14+) among each class's first ten: " + ", ".join(f"{n} {int((top[c].le(10) & (top.best_two >= 14 - 1e-9)).sum())}" for n, c in (("right count", "rr"), ("the site's", "rs"), ("draft order", "rd"))) + f" of {int((D.best_two >= 14 - 1e-9).sum())}")
say("  points a game (best two) of each class's first five, ten, twenty: " + "; ".join(f"{n} " + ", ".join(f"{top.best_two[top[c].le(k)].mean():.2f}" for k in (5, 10, 20)) for n, c in (("right count", "rr"), ("the site's", "rs"), ("draft order", "rd"))))
g = top.assign(move=top.rs - top.rr); z = g[g.move.abs() >= 5]; say(f"  {len(z)} move five places or more within their class; the ones that fall: " + ", ".join(f"{a.n} ({a.yr}, {a.best_two:.1f})" for a in z[z.move < 0].sort_values("best_two", ascending=False).head(8).itertuples()))
say("  the ones that rise: " + ", ".join(f"{a.n} ({a.yr}, {a.best_two:.1f})" for a in z[z.move > 0].sort_values("best_two", ascending=False).head(8).itertuples()))
open(f"{HERE}/out/order.txt", "w").write("\n".join(out) + "\n")
