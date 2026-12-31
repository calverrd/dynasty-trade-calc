#!/usr/bin/env python3
"""J95, after its run and after the check: question A again with the missed-practice point taken off by the live site's own rule, and how far the call leans on the seed. Not a second look at a new
question: the same games, the same rule, one input put right (PLAN.md, last section). Report only.
    python3 live_point.py MIX.PY > out/live_point.txt      (MIX.PY = scripts/proj/mix.py from main)"""
import importlib.util, os, sys
import numpy as np, pandas as pd
import check as C
sp = importlib.util.spec_from_file_location("mix", sys.argv[1]); MX = importlib.util.module_from_spec(sp); sp.loader.exec_module(MX)
D = pd.read_pickle(f"{C.HOME}/proj_lab/injury/scored.pkl"); D["player_id"] = D.player_id.astype(str)
inj = pd.concat([pd.read_csv(f"{C.HOME}/dec22_raw/inj_{s}.csv", low_memory=False) for s in range(2022, 2026)]); live = {(s, w): MX.missed_last_practice(inj, s, w) for s, w in D[["season", "week"]].drop_duplicates().itertuples(index=False)}
D["live"] = [float(p in live[(s, w)]) for s, w, p in zip(D.season, D.week, D.player_id)]; assert D.live.sum() > 50, "the live rule found nobody"
print(f"The point off for a missed last practice, {int(D.season.min())}-{int(D.season.max())}: the lab's flag {int(D.inj_dnp.sum())} games, the live site's rule {int(D.live.sum())}, both {int((D.live * D.inj_dnp).sum())}")
for lab, col in (("as filed", "inj_dnp"), ("the live rule", "live")):
    X = D.assign(inj_dnp=D[col]); X = X[X.sl >= C.LOW]; X["shown"] = (X.S4 - X.inj_dnp).clip(lower=0); x = X[X.shown - X.sl <= -C.CUT]; e = (x.ppr - x.shown)
    print(f"{lab}: cut 2+ and played, n {len(x)}; his points less ours, 95% range at 20,000 draws, four seeds: " + "; ".join("%+.3f [%+.3f, %+.3f]" % C.rng(e.values, x.player_id.values, draws=20000, seed=k) for k in (95, 1, 2, 3)))
    print(f"   the middle game {e.median():+.2f} | by season " + ", ".join(f"{int(s)} {g.mean():+.2f} ({len(g)})" for s, g in e.groupby(x.season)) + " | by position " + ", ".join(f"{p} {g.mean():+.2f} ({len(g)})" for p, g in e.groupby(x.position)))
