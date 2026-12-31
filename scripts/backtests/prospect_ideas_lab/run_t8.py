#!/usr/bin/env python3
"""Test 8 (PLAN.md, filed before the run): early breakout vs EPA when they disagree, on the page's own hit
definition. usage: run_t8.py FRAME_DIR SEASONS_PKL TEAM_EPA_DIR WR_FILE OUT"""
import os, sys, json, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
FD, SP, TD, WRF, OUT = sys.argv[1:6]; T8OUT = OUT   # run_t5 sets its own OUT and MYOUT
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x", FD, SP, TD, "/dev/null"]
exec(compile(open(os.path.join(HERE, "run_t5.py")).read().split("g = W.sort_values")[0], "run_t5.py", "exec")); lines.clear()
C_LIVE = 0.2   # wr_model.py's C, unchanged
W["raw_f"] = W.epa_t * W.f; W["zrf"] = W.groupby("season").raw_f.transform(lambda v: (v - v.mean()) / v.std(ddof=0))
peak = W.sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"]).zrf
d = json.load(open(WRF)); R = pd.DataFrame([dict(zip(d["fields"], r)) for r in d["rows"]])
R = R[R.up.notna() & (R.yr <= 2023) & R.rk.notna()].reset_index(drop=True)
R["lr"] = np.log(R.rk + 2); R["ed"] = R.ed.astype(float); R["eb"] = R.eb.astype(float); R["epa"] = [peak.get((n, y), np.nan) for n, y in zip(R.n, R.yr)]
def oof(cols):
    p = np.zeros(len(R))
    for c in R.yr.unique():
        tr, te = R[R.yr != c], R[R.yr == c]; med = tr[cols].median(); a, b = tr[cols].fillna(med), te[cols].fillna(med); mu, sd = a.mean(), a.std().replace(0, 1)
        o = [LogisticRegression(C=C_LIVE, max_iter=2000).fit((a - mu) / sd, tr[t].astype(int)).predict_proba((b - mu) / sd)[:, 1] for t in ("up", "safe")]
        p[te.index] = np.minimum(o[0], o[1])
    return p
R["now"], R["new"] = oof(["lr", "ed", "eb"]), oof(["lr", "ed", "eb", "epa"])
say(f"WR classes 2011-2023 ({len(R)}; EPA found for {R.epa.notna().mean():.0%}), the page's hit: a 14+ season (8+ games), {R.up.mean():.1%} hit")
say(f"all players: Brier today {((R.now - R.up) ** 2).mean():.4f}, with EPA {((R.new - R.up) ** 2).mean():.4f}")
X = R[R.epa.notna()]
grp = {"EB+ / EPA-  (Nabers-type)": (X.eb == 1) & (X.epa < 0), "EB- / EPA+  (Harrison-type)": (X.eb == 0) & (X.epa > 0),
       "both +": (X.eb == 1) & (X.epa > 0), "both -": (X.eb == 0) & (X.epa < 0)}
for nm, m in grp.items():
    G = X[m]; n, k = len(G), int(G.up.sum()); ph = k / n if n else 0; ci = 1.96 * np.sqrt(ph * (1 - ph) / n) if n else 0
    say(f"\n## {nm}: {n} WRs, {k} hit ({100 * ph:.0f}%, ±{100 * ci:.0f}); average odds today {100 * G.now.mean():.0f}%, with EPA {100 * G.new.mean():.0f}%; "
        f"Brier today {((G.now - G.up) ** 2).mean():.4f}, with EPA {((G.new - G.up) ** 2).mean():.4f}")
    for _, r in G.sort_values("now", ascending=False).head(8).iterrows():
        say(f"  {r.n:24} {int(r.yr)} WR{int(r.rk):<2} pick {int(r.pk) if r.pk == r.pk else '-':>3}  today {100 * r.now:3.0f}%  EPA {100 * r.new:3.0f}%  {'HIT' if r.up == 1 else 'no'}")
# top-of-board only (today's odds 40%+), where the Nabers / Harrison call lives
T = X[X.now >= 0.40]
say("\n## today's odds 40%+ only:")
for nm, m in {"EB+ / EPA-": (T.eb == 1) & (T.epa < 0), "EB- / EPA+": (T.eb == 0) & (T.epa > 0)}.items():
    G = T[m]; say(f"  {nm}: {len(G)} WRs, hit {100 * G.up.mean():.0f}% — today {100 * G.now.mean():.0f}%, with EPA {100 * G.new.mean():.0f}%" if len(G) else f"  {nm}: none")
open(T8OUT, "w").write("\n".join(lines) + "\n")
