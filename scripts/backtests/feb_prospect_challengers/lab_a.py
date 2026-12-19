"""Lab A (PLAN.md): RB and TE college competition level. Shadow; nothing ships.

Schedule strength: wr_model.schedule_ratings (the WR Breakout Score's rating, moved out unchanged Dec 18) on
sportsdataverse espn_cfb_schedules, joined to each player's 6+ game college team-seasons from college_teams.py (the
shipped build.py's college_rows). RB fits: rbte_model.calibrated (ridge, then a logistic per mark, held-out classes),
inputs built as rbte_model.build builds them. TE fits: a copy of rbte_model.te_odds with one added column; with that
column empty it must equal production. Parity first: with the 2024 class in, each baseline must reproduce the committed
data/predraft-rb.json / predraft-te.json held-out odds to 0.1 points.

Usage: python3 -I lab_a.py <repo root> <college_teams.csv> > lab_a_out.txt   (WRM_CACHE: the college file cache)
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

R, CT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(R, "scripts", "predraft"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbte_model as RT  # noqa: E402
import wr_model  # noqa: E402
import common as C  # noqa: E402

P = lambda *a: os.path.join(R, *a)
ds = pd.read_csv(P("data", "predraft_dataset.csv"))
norm = RT.norm

# ------------------------------------------------------------------ schedule strength per player
ct = pd.read_csv(CT)
yrs_needed = range(int(ct.season.min()), int(ct.season.max()) + 1)
SC = pd.concat([wr_model.csv("espn_cfb_schedules", "cfb_schedule", y)[["game_id", "season", "home_id", "away_id", "home_score",
                                                                       "away_score", "neutral_site"]] for y in yrs_needed])
sos = wr_model.schedule_ratings(SC)
ct["sos"] = [sos.get((int(s), int(t)) if t == t else None) for s, t in zip(ct.season, ct.team_id)]
ct["k"] = ct.name.map(norm) + "|" + ct.pos + "|" + ct.yr.astype(str)


def per_player(g):
    g = g.dropna(subset=["sos"])
    if g.empty:
        return pd.Series(dict(sos_final=np.nan, sos_career=np.nan))
    last = g[g.season == g.season.max()]
    return pd.Series(dict(sos_final=float(np.average(last.sos, weights=last.games)),
                          sos_career=float(np.average(g.sos, weights=g.games))))


SP = ct.groupby("k").apply(per_player, include_groups=False)


def attach(w, pos):
    k = w.name.map(norm) + "|" + pos + "|" + w.yr.astype(int).astype(str)
    for c in ("sos_final", "sos_career"):
        w[c] = k.map(SP[c]).astype(float)
    return w


# ------------------------------------------------------------------ RB inputs, as rbte_model.build
def rb_frame():
    w = ds[(ds.pos == "RB") & ds.pick.notna() & ds.up.notna()].copy()
    rsh = pd.read_csv(P("data", "rb-rs.csv"))
    w["rs"] = (w.name.map(norm) + "|" + w.yr.astype(int).astype(str)).map(dict(zip(rsh.name.map(norm) + "|" + rsh.yr.astype(str), rsh.rs)))
    w["ep"] = w.pick
    w["log_pick"] = np.log(w.ep.astype(float))
    w["nf_d3"] = w.no_forty.astype(float) * (w.ep.astype(float) > RT.D3_FROM).astype(float)
    return attach(w.reset_index(drop=True), "RB")


def rb_odds(w, cols, wf=False):
    X = w[cols].astype(float).values
    b2 = np.where(w.yr <= w[w.b2s.notna()].yr.max(), np.log1p(w.b2s.fillna(0)), np.nan)
    yrs = w.yr.values.astype(int)
    ys = [w["up"].astype(float).values, w["safe"].astype(float).values]       # head ("up", 15), second ("safe", 12)
    ph, p2 = np.full(len(w), np.nan), np.full(len(w), np.nan)
    for yr in sorted(set(yrs)):
        if wf and yr < C.WF_FROM:
            continue
        tr = (yrs < yr) if wf else (yrs != yr)
        (a, b), _, _, _ = RT.calibrated(X, b2, yrs, ys, tr, yrs == yr)
        ph[yrs == yr], p2[yrs == yr] = a, b
    return ph, p2


# ------------------------------------------------------------------ TE: a copy of rbte_model.te_odds plus one column
def te_frame():
    w = ds[(ds.pos == "TE") & ds.pick.notna() & ds.up.notna()].copy()
    msh = pd.read_csv(P("data", "te-ms.csv"))
    w["ms"] = (w.name.map(norm) + "|" + w.yr.astype(int).astype(str)).map(dict(zip(msh.name.map(norm) + "|" + msh.yr.astype(str), msh.ms)))
    w["log_pick"] = np.log(w.pick.astype(float))
    return attach(w.reset_index(drop=True), "TE")


def te_odds_plus(w, yrs, extra12=None, extra17=None, cap_override=None, wf=False):
    """rbte_model.te_odds (held-out part) with optional extra columns; extra = None reproduces it."""
    wt = w.wt.astype(float)
    heavy = (wt - RT.TE_HEAVY).clip(lower=0).values
    cap = w.ms.astype(float).clip(upper=RT.TE_CAP).values if cap_override is None else cap_override
    X12 = np.column_stack([w.log_pick.values, heavy] + ([extra12] if extra12 is not None else []))
    X17 = np.column_stack([w.log_pick.values, heavy, cap] + ([extra17] if extra17 is not None else []))
    y12, y17 = w.safe.astype(float).values, w.up.astype(float).values

    def fitp(X, y, tr, te):
        med = np.nanmedian(X[tr], 0); Xf = np.where(np.isnan(X), med, X); mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
        lr = LogisticRegression(C=RT.TE_C, max_iter=2000).fit((Xf[tr] - mu) / sd, y[tr].astype(int))
        return lr.predict_proba((Xf[te] - mu) / sd)[:, 1] * 100
    p12, p17 = np.full(len(w), np.nan), np.full(len(w), np.nan)
    for yr in sorted(set(yrs)):
        if wf and yr < C.WF_FROM:
            continue
        te = yrs == yr; tr = (yrs < yr) if wf else (yrs != yr)
        p12[te] = fitp(X12, y12, tr, te); p17[te] = fitp(X17, y17, tr, te)
    return p12, np.minimum(p17, p12)


def committed(pos):
    d = json.load(open(P("data", f"predraft-{pos.lower()}.json")))
    F = d["fields"]
    return {(r[F.index("n")], r[F.index("yr")]): (r[F.index("ph")], r[F.index("p2")]) for r in d["rows"] if r[F.index("oof")] == 1}


def parity(pos, names, yrs, ph, p2):
    cm = committed(pos)
    g = [max(abs(a - cm[(n, y)][0]), abs(b - cm[(n, y)][1])) for n, y, a, b in zip(names, yrs, ph, p2) if (n, y) in cm]
    ok = len(g) == len(names) and max(g) <= 0.1 + 1e-9
    print(f"check (parity, 2024 in): {pos} {len(g)} of {len(names)} settled matched to the committed held-out odds; "
          f"largest gap {max(g):.3f} points -> {'match' if ok else 'MISMATCH'}")
    assert ok


rb0, te0 = rb_frame(), te_frame()
ph, p2 = rb_odds(rb0, RT.CFG["RB"]["cols"])
parity("RB", rb0.name, rb0.yr, ph, p2)
a12, a17 = te_odds_plus(te0, te0.yr.values.astype(int))
parity("TE", te0.name, te0.yr, a17 if RT.CFG["TE"]["head"][0] == "up" else a12, a17 if RT.CFG["TE"]["head"][0] != "up" else a12)

# ------------------------------------------------------------------ the lab window
rb = rb0[(rb0.yr >= C.FIRST) & (rb0.yr <= C.LAST)].reset_index(drop=True)
te = te0[(te0.yr >= C.FIRST) & (te0.yr <= C.LAST)].reset_index(drop=True)
C.guard(rb.yr); C.guard(te.yr)
print("\n# Lab A: RB and TE college competition level (shadow; PLAN.md filed first, amended before the run)")
print(f"window: classes {C.FIRST}-{C.LAST}; drafted with a settled outcome: RB {len(rb)}, TE {len(te)}; 2024 held back")
print("targets: RB headline 15+ PPR (`up`), second 12+ (`safe`); TE headline 12+ at 1.5 TEP (`safe`), second 17+ (`up`)")
print(f"schedule ratings: {len(sos)} team-seasons, {min(s for s, _ in sos)}-{max(s for s, _ in sos)}; "
      f"rating spread (sd) {np.std(list(sos.values())):.2f}")
for nm, w in (("RB", rb), ("TE", te)):
    m = w.sos_final.isna()
    print(f"{nm}: schedule strength found for {int((~m).sum())} of {len(w)}; missing by class: "
          + (", ".join(f"{y} {n}" for y, n in w[m].groupby('yr').size().items()) or "none") + " (filled with the pool median)")
    top = w.dropna(subset=["sos_final"]).nlargest(5, "sos_final")[["name", "yr", "sos_final"]]
    print("  hardest final-season schedules: " + "; ".join(f"{r.name} {r.yr} {r.sos_final:+.1f}" for r in top.itertuples()))
    low = w.dropna(subset=["sos_final"]).nsmallest(3, "sos_final")[["name", "yr", "sos_final"]]
    print("  easiest: " + "; ".join(f"{r.name} {r.yr} {r.sos_final:+.1f}" for r in low.itertuples()))
    for c in ("sos_final", "sos_career"):
        w[c] = w[c].fillna(w[c].median())
K = 5


def show(nm, base, var):
    lines, ok = C.verdict(base, var, K)
    print(f"\n{nm}")
    print("\n".join(lines))
    return ok


res = {}
# RB
yr_rb = rb.yr.values.astype(int)


def rb_pack(cols):
    h, s = rb_odds(rb, cols); wh, _ = rb_odds(rb, cols, wf=True)
    wf = {c: float(C.ll(wh[yr_rb == c], rb.up[yr_rb == c]).mean()) for c in range(C.WF_FROM, C.LAST + 1)}
    return dict(head_p=h, head_y=rb.up.values, second_p=s, second_y=rb.safe.values, yrs=yr_rb, wf=wf)


base_cols = RT.CFG["RB"]["cols"]
rb_base = rb_pack(base_cols)
print(f"\nRB baseline {base_cols}: headline log loss {C.ll(rb_base['head_p'], rb_base['head_y']).mean():.4f}, "
      f"AUC {C.auc(rb_base['head_p'], rb_base['head_y']):.4f}")
rb["rs_sos"] = rb.rs * np.exp(0.15 * (rb.sos_final - 4.0))   # the WR Breakout Score's form (N52)
res["A1 RB final-season schedule"] = show("A1 RB: + final-season schedule strength", rb_base, rb_pack(base_cols + ["sos_final"]))
res["A2 RB career schedule"] = show("A2 RB: + career schedule strength (games-weighted)", rb_base, rb_pack(base_cols + ["sos_career"]))
res["A3 RB rs x schedule"] = show("A3 RB: reception share x exp(0.15 x (schedule - 4)) in place of rs", rb_base,
                                  rb_pack(["log_pick", "rs_sos", "nf_d3"]))
# TE
yr_te = te.yr.values.astype(int)


def te_pack(**kw):
    h, s = te_odds_plus(te, yr_te, **kw); wh, _ = te_odds_plus(te, yr_te, wf=True, **kw)
    wf = {c: float(C.ll(wh[yr_te == c], te.safe[yr_te == c]).mean()) for c in range(C.WF_FROM, C.LAST + 1)}
    return dict(head_p=h, head_y=te.safe.values, second_p=s, second_y=te.up.values, yrs=yr_te, wf=wf)


te_base = te_pack()
print(f"\nTE baseline (log_pick + lbs over {RT.TE_HEAVY}; 17+ adds the capped yard share): headline log loss "
      f"{C.ll(te_base['head_p'], te_base['head_y']).mean():.4f}, AUC {C.auc(te_base['head_p'], te_base['head_y']):.4f}")
sf, sc = te.sos_final.values, te.sos_career.values
res["A1 TE final-season schedule"] = show("A1 TE: + final-season schedule strength (both fits)", te_base, te_pack(extra12=sf, extra17=sf))
res["A2 TE career schedule"] = show("A2 TE: + career schedule strength (both fits)", te_base, te_pack(extra12=sc, extra17=sc))
capx = (te.ms.astype(float).clip(upper=RT.TE_CAP) * np.exp(0.15 * (te.sos_final - 4.0))).values
v = te_pack(cap_override=capx)
print("\nA3 TE: capped yard share x exp(0.15 x (schedule - 4)) in the 17+ fit (PLAN.md). The 12+ headline fit has no yard "
      "share, so the headline can't move: the non-degenerate rule fails it by construction; its 17+ result:")
d17 = C.ll(v["second_p"], te.up.values) - C.ll(te_base["second_p"], te.up.values)
print(f"    17+ log loss diff (full sample) {d17.mean():+.4f}; 17+ AUC base {C.auc(te_base['second_p'], te.up.values):.4f} "
      f"variant {C.auc(v['second_p'], te.up.values):.4f}; 17+ hits {int(te.up.sum())} (report only)")
res["A3 TE yard share x schedule"] = show("A3 TE (headline rule)", te_base, v)
print(f"\nsummary: {sum(res.values())} of {len(res)} pass: " + (", ".join(n for n, o in res.items() if o) or "none")
      + f" (Bonferroni k={K}). A pass is a preview for the February B2S rerun; no pass leaves today's inputs.")
print("""
## Where I'd look hardest for my own error
- Team matching: each player's schools come from build.py's college_rows (name, then school, then most recent team);
  a wrong school gives a wrong schedule. The hardest / easiest lists above are the spot check.
- Schedule strength is the mean opponent rating from game margins only; FCS opponents with few games get noisy
  ratings, and the ridge pulls them toward 0.
- A3 reuses the WR Breakout Score's 0.15 and 4 (N52, no source, R29) without refitting them for RBs / TEs.
- TE 17+ has few hits; it is printed, not a gate.""")
