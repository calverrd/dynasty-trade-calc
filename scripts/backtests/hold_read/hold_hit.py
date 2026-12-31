"""Hold + Hit together (Dec 19 2026, owner: "How often does a hold plus a hit work out?"). Pre-registered here, before the run.

Reuses bt3.py's panel and simulated trades exactly (exec'd up to and including the trade simulation; same seed, so the
same 108,000 trades): DynastyProcess values at Weeks 5 / 9 / 12 of 2020-2025, random 1-3 for 1-3 packages within 15%,
Hold on the site's AGE_2Y curves, Hit = expected hits you get minus give from the panel's held-out rookie / Year 2 odds
(WR / RB / TE in Years 1-2 only; the card also counts QBs, Year 3 and picks, which the panel can't).
Reads, from the receiving side's view:
  2-year edge = Market + Hold   (the card's new Hold headline, Dec 19)
  Hit: even = within +/-0.15 hits (bt3's middle bin), plus = above +0.15, minus = below -0.15
Outcome: the side ends up ahead in value after 24 months (and 12); average result in points.
Groups (24 months; 2020-2024 have the 24-month reading):
  all trades with a positive 2-year edge; split by Hit plus / even / minus; and the same for trades with a young player
  on either side (where Hit can say anything). Also near-even trades (Market within 5 points), where the call is hardest.
Uncertainty: snapshot-cluster bootstrap (3,000, 90%) for "Hit plus vs Hit minus" among positive-2-year-edge trades.
Where I'd look hardest: odds are the Year 2 model's held-out numbers, so they're out-of-sample by class but not the
exact numbers the site showed on those dates; 24-month values are chained or held for players who fell off the list.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(sys.argv[1])
src = open(os.path.join(HERE, "bt3.py")).read()
cut = src.index("print(f\"\\nTRADES:")
exec(compile(src[:cut], "bt3.py", "exec"))
import numpy as np, pandas as pd
T = T.copy(); T["e2"] = T.m + T.h
T["hit"] = np.where(T.d > 0.15, "plus", np.where(T.d < -0.15, "minus", "even"))
rngb = np.random.default_rng(7)
lines = []; say = lambda t="": (print(t), lines.append(t))
say(f"trades: {len(T)} (2020-2025 snapshots); with a 24-month result {T.r24.notna().sum()}; with a young player on either side {T.anyodds.sum()}")
def row(X, col, lab):
    X = X[X[col].notna()]
    return f"{lab:44} n {len(X):6d}  ahead {100 * (X[col] > 0).mean():4.1f}%  avg {100 * X[col].mean():+5.1f} pts"
for col, nm in [("r24", "24 months"), ("r12", "12 months")]:
    say(f"\n## {nm}")
    for scope, S in [("all trades", T), ("a young player in the deal", T[T.anyodds]), ("near-even (Market within 5)", T[T.m.abs() <= 0.05]), ("near-even, a young player in the deal", T[(T.m.abs() <= 0.05) & T.anyodds])]:
        say(f"  {scope}:")
        P = S[S.e2 > 0]
        say("    " + row(S, col, "every trade (one side's view)"))
        say("    " + row(P, col, "2-year edge positive"))
        for h in ["plus", "even", "minus"]: say("    " + row(P[P.hit == h], col, f"2-year edge positive, Hit {h}"))
        say("    " + row(P[P.hit != "minus"], col, "2-year edge positive, Hit even or better"))
        say("    " + row(S[(S.e2 <= 0) & (S.hit == "plus")], col, "2-year edge negative, Hit plus"))
        if col == "r24":
            Q = P[P[col].notna() & P.hit.isin(["plus", "minus"])]; g = Q.groupby(["season", "week"]); keys = list(g.groups)
            def diff(ix): z = pd.concat([g.get_group(k) for k in ix]); a = z[z.hit == "plus"][col]; b = z[z.hit == "minus"][col]; return (a > 0).mean() - (b > 0).mean()
            est = diff(keys); bs = [diff([keys[i] for i in rngb.integers(0, len(keys), len(keys))]) for _ in range(3000)]
            lo, hi = np.quantile(bs, [0.05, 0.95])
            say(f"    Hit plus minus Hit minus, share ahead (2-year edge positive): {100 * est:+.1f} pts [{100 * lo:+.1f}, {100 * hi:+.1f}] (snapshot bootstrap, 90%)")
open(os.path.join(HERE, "hold_hit_out.txt"), "w").write("\n".join(lines) + "\n")
