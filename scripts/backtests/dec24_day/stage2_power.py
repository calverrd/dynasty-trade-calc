#!/usr/bin/env python3
"""What could the 2024 class alone say about the shared fit? (PLAN.md, part Z) usage: RAW_DIR LAB_DIR REPO [SHUF_SEED] python3 stage2_power.py [--shuffle]
The gain of part S's pair over today's update, one class at a time, each held out; the same on shuffled results."""
import os, sys
SH = "--shuffle" in sys.argv; sys.argv = ["x", "none"] + (["--shuffle"] if SH else []); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stage2_old.py")).read(); exec(compile(src[:src.index('if WHAT == "check":')], "stage2_old.py", "exec"))
for c in range(2011, 2024): te = (RN.yr == c).values; tr = N[N.yr != c]; RN.loc[te, "own"], RN.loc[te, "new"] = odds(tr, RN[te]), odds(tr, RN[te], "avg1.0", "pool0.3")
RN["d"] = (LL(RN.y, RN.new) - LL(RN.y, RN.own)); g = RN.groupby("yr").apply(lambda x: np.average(x.d, weights=x.w))
print((f"shuffled {SEED}" if SH else "real") + ": " + " ".join(f"{v:+.4f}" for v in g.values) + f" | mean {g.mean():+.4f}, spread {g.std():.4f}, better in {(g < 0).sum()} of 13")
