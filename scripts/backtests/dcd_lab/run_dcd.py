#!/usr/bin/env python3
"""Draft-capital delta lab, step 2 (PLAN.md): profile-only vs pick-only odds, leave one class out, per position.
usage: python3 -I run_dcd.py FRAME_DIR OUT_TXT [LAST_CLASS]
"""
import sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
FR, OUT = sys.argv[1:3]; LAST = int(sys.argv[3]) if len(sys.argv) > 3 else None
rng = np.random.default_rng(23); NB = 3000; C = 1.0   # PLAN "Hand-set numbers"
HEAD = {"WR": ("up", "14+"), "RB": ("up", "15+"), "TE": ("safe", "12+"), "QB": ("up", "20+")}
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))

def prof(w, pos):
    if pos == "WR": return w[["early_declare", "eb"]].astype(float).values
    if pos == "RB": return w[["rs", "nf_d3"]].astype(float).values
    if pos == "TE": return np.c_[np.maximum(w.wt.astype(float) - 258, 0)]   # production's term: each pound over 258
    return w[["cs"]].astype(float).values

def loco(X, y, yrs):
    p = np.full(len(y), np.nan)
    for c in sorted(set(yrs)):
        tr, te = yrs != c, yrs == c
        med = np.nanmedian(X[tr], 0); Xf = np.where(np.isnan(X), med, X); mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
        p[te] = LogisticRegression(C=C, max_iter=2000).fit((Xf[tr] - mu) / sd, y[tr]).predict_proba((Xf[te] - mu) / sd)[:, 1]
    return p

ll = lambda y, p: -(y * np.log(np.clip(p, 1e-6, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1)))
def cboot(vals_by_class, f):
    keys = list(vals_by_class); out = []
    for _ in range(NB):
        pick = rng.choice(len(keys), len(keys)); out.append(f(np.concatenate([vals_by_class[keys[i]] for i in pick])))
    return np.percentile(out, [5, 95])

say(f"# Draft-capital delta lab (PLAN.md), run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')}. Drafted players, settled classes "
    f"{'through ' + str(LAST) if LAST else '(the builders rule)'}; leave one class out; L2 logistic C={C}. Delta = profile odds - pick odds (points).")
for pos in ["WR", "RB", "TE", "QB"]:
    w = pd.read_pickle(f"{FR}/frame_{pos}.pkl"); lab, mk = HEAD[pos]
    w = w[w[lab].notna() & w.pick.notna()].copy()
    if LAST: w = w[w.yr <= LAST]
    w = w.reset_index(drop=True); y = w[lab].astype(int).values; yrs = w.yr.astype(int).values
    XP = np.c_[np.log(w.pick.astype(float).values)]; XF = prof(w, pos)
    pp, pf, pa = loco(XP, y, yrs), loco(XF, y, yrs), loco(np.c_[XP, XF], y, yrs)
    w["p_pick"], w["p_prof"], w["p_full"] = pp, pf, pa; w["delta"] = (pf - pp) * 100
    say(f"\n## {pos} {mk} (Years 1-3 best season; label `{lab}`): {len(w)} drafted, classes {yrs.min()}-{yrs.max()}, hit rate {y.mean():.1%}")
    say(f"  delta spread: sd {w.delta.std():.1f} points, range {w.delta.min():+.0f} to {w.delta.max():+.0f}" + ("" if w.delta.std() > 1 else "  ** DEGENERATE: profile has no spread **"))
    auc = {k: roc_auc_score(y, v) for k, v in (("pick", pp), ("profile", pf), ("full", pa))}
    if "ph" in w and w.ph.notna().any(): auc["production"] = roc_auc_score(y[w.ph.notna()], w.ph[w.ph.notna()])
    say("  AUC: " + " · ".join(f"{k} {v:.3f}" for k, v in auc.items()))
    d = ll(y, pa) - ll(y, pp); byc = {c: d[yrs == c] for c in set(yrs)}
    lo, hi = cboot(byc, np.mean)
    say(f"  log loss full - pick: {d.mean():+.4f} (90% class bootstrap [{lo:+.4f}, {hi:+.4f}]; below 0 = the profile adds to the pick)")
    q = np.quantile(w.delta, [1 / 3, 2 / 3]); t10 = np.quantile(w.delta, [0.1, 0.9])
    groups = [("profile below pick (bottom third)", w.delta <= q[0]), ("about the same (middle third)", (w.delta > q[0]) & (w.delta < q[1])),
              ("profile above pick (top third)", w.delta >= q[1]), ("bottom 10% (we liked far less)", w.delta <= t10[0]), ("top 10% (we liked far more)", w.delta >= t10[1])]
    say(f"  {'group':34} {'n':>4} {'hit':>6} {'pick says':>9} {'gap':>7} {'90% range':>17} {'profile says':>12}")
    for nm, m in groups:
        m = m.values; g = (y - pp)[m]; byc = {c: g[yrs[m] == c] for c in set(yrs[m])}
        lo, hi = cboot(byc, np.mean) if len(byc) > 2 else (np.nan, np.nan)
        say(f"  {nm:34} {m.sum():>4} {y[m].mean():6.1%} {pp[m].mean():9.1%} {g.mean() * 100:+6.1f}pt [{lo * 100:+6.1f},{hi * 100:+6.1f}] {pf[m].mean():12.1%}")
    # (post-run amendment, Dec 19) raw odds points mostly restate the pick: a top pick's profile can never reach his pick
    # odds. So also on rank: delta in percentile points of each fit's odds within the position, and the profile's say
    # inside each third of the draft (early / middle / late picks).
    w["rdelta"] = (w.p_prof.rank(pct=True) - w.p_pick.rank(pct=True)) * 100
    say(f"  rank delta (percentile points, profile - pick): sd {w.rdelta.std():.0f}")
    q = np.quantile(w.rdelta, [1 / 3, 2 / 3]); t10 = np.quantile(w.rdelta, [0.1, 0.9])
    for nm, m in [("rank: profile below pick (bottom third)", w.rdelta <= q[0]), ("rank: profile above pick (top third)", w.rdelta >= q[1]),
                  ("rank: bottom 10%", w.rdelta <= t10[0]), ("rank: top 10%", w.rdelta >= t10[1])]:
        m = m.values; g = (y - pp)[m]; byc = {c: g[yrs[m] == c] for c in set(yrs[m])}
        lo, hi = cboot(byc, np.mean) if len(byc) > 2 else (np.nan, np.nan)
        say(f"  {nm:40} {m.sum():>4} {y[m].mean():6.1%} vs pick {pp[m].mean():6.1%}  gap {g.mean() * 100:+6.1f}pt [{lo * 100:+6.1f},{hi * 100:+6.1f}]")
    band = pd.qcut(w.pick.rank(method="first"), 3, labels=["early picks", "middle picks", "late picks"])
    for b in ["early picks", "middle picks", "late picks"]:
        mb = (band == b).values; med = np.median(pf[mb]); cells = []
        for half, mh in (("profile top half", pf >= med), ("profile bottom half", pf < med)):
            m = mb & mh; g = (y - pp)[m]; byc = {c: g[yrs[m] == c] for c in set(yrs[m])}
            lo, hi = cboot(byc, np.mean) if len(byc) > 2 else (np.nan, np.nan)
            cells.append(f"{half} {y[m].mean():.0%} vs {pp[m].mean():.0%} ({g.mean() * 100:+.1f}pt [{lo * 100:+.1f},{hi * 100:+.1f}], n {m.sum()})")
        say(f"  {b:13} (picks {int(w.pick[mb].min())}-{int(w.pick[mb].max())}): " + " | ".join(cells))
    for nm, s in (("liked more than the pick", w.nlargest(10, "rdelta")), ("liked less than the pick", w.nsmallest(10, "rdelta"))):
        say(f"  biggest gaps, {nm}: hit {int(s[lab].sum())} of 10 (pick odds avg {s.p_pick.mean():.0%})")
        say("    " + "; ".join(f"{r.name} {int(r.yr)} #{int(r.pick)} {r.rdelta:+.0f}pct {'HIT' if getattr(r, lab) == 1 else 'miss'}" for r in s.itertuples()))
open(OUT, "w").write("\n".join(lines) + "\n")
