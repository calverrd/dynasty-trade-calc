"""Lab B (PLAN.md): WR college seasons vs draft age, in place of early_declare. Shadow; nothing ships.

Fits with wr_model.fit (the production fit: L2 logistic C 0.2, standardized) and the same held-out-class loop as
wr_model.main, on the same dataset rows. Parity first: with the 2024 class in, the baseline must reproduce the
committed data/predraft-wr.json held-out odds (oof rows) to 0.1 points.

Usage: python3 -I lab_b.py <repo root> > lab_b_out.txt
"""
import json
import os
import sys

import numpy as np
import pandas as pd

R = sys.argv[1] if len(sys.argv) > 1 else "."
sys.path.insert(0, os.path.join(R, "scripts", "predraft"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wr_model  # noqa: E402
import common as C  # noqa: E402

ds = pd.read_csv(os.path.join(R, "data", "predraft_dataset.csv"))
w = ds[(ds.pos == "WR") & ds.pick.notna()].copy()                       # as wr_model.main
w["eb"] = (w.breakout_age.fillna(21.5) <= 20.0).astype(float)
S0 = w[w.up.notna()].copy()                                             # settled rows, as wr_model.main


def oof(S, cols, targets=(("up", "p14"), ("safe", "p12")), train_max=None):
    """Held-out-class odds for every class in S (LOCO), or walk-forward when train_max='wf'."""
    y = S.yr.values
    out = {}
    for t, col in targets:
        o = np.full(len(S), np.nan)
        for yr in sorted(set(y)):
            tr = (y != yr) if train_max is None else (y < yr)
            if train_max == "wf" and yr < C.WF_FROM:
                continue
            m, mu, sd = wr_model.fit(S.loc[tr, cols].values, S.loc[tr, t].astype(int))
            o[y == yr] = m.predict_proba((S.loc[y == yr, cols].values - mu) / sd)[:, 1] * 100
        out[col] = o
    out["p14"] = np.minimum(out["p14"], out["p12"])                     # wr_model's cap: a 14+ season is a 12+ season
    return out


# ------------------------------------------------------------------ parity with the committed file (2024 in)
cw = json.load(open(os.path.join(R, "data", "predraft-wr.json")))
F = cw["fields"]
cm = {(r[F.index("n")], r[F.index("yr")]): (r[F.index("p14")], r[F.index("p12")]) for r in cw["rows"] if r[F.index("oof")] == 1}
po = oof(S0, wr_model.COLS)
gap = [max(abs(po["p14"][i] - cm[(n, y)][0]), abs(po["p12"][i] - cm[(n, y)][1]))
       for i, (n, y) in enumerate(zip(S0.name, S0.yr)) if (n, y) in cm]
print(f"check (parity, 2024 in): {len(gap)} of {len(S0)} settled WRs matched to the committed held-out odds; "
      f"largest gap {max(gap):.3f} points -> {'match' if max(gap) <= 0.1 + 1e-9 else 'MISMATCH'}")
assert max(gap) <= 0.1 + 1e-9

# ------------------------------------------------------------------ the lab window
S = S0[(S0.yr >= C.FIRST) & (S0.yr <= C.LAST)].copy().reset_index(drop=True)
C.guard(S.yr)
print(f"\n# Lab B: WR college seasons vs draft age (shadow; PLAN.md filed first, amended before the run)")
print(f"window: classes {C.FIRST}-{C.LAST} ({S.yr.nunique()} classes), drafted WRs with a settled outcome: {len(S)}; "
      f"2024 held back (B2S confirmation class)")
print("targets: headline 14+ PPR (`up`), second 12+ (`safe`), as data/predraft_dataset.csv and wr_model.py; "
      f"hit rates {S.up.mean():.1%} / {S.safe.mean():.1%}")
print("note: college_seasons = college seasons with 6+ games in the ESPN data, not years since high school "
      "(redshirt and injury seasons don't count)")
miss = S.groupby("yr").college_seasons.apply(lambda s: int(s.isna().sum()))
print(f"missing college_seasons: {int(S.college_seasons.isna().sum())} of {len(S)} (by class: "
      + ", ".join(f"{y} {n}" for y, n in miss.items() if n) + f"); missing draft_age: {int(S.draft_age.isna().sum())}")
print("missing values: class median in the number plus a 1/0 missing flag (Gemini's amendment); early_declare's "
      "comparisons treat a missing value as not early, as build.py does")

S["cs_num"], S["cs_miss"] = C.with_missing(S, "college_seasons")
S["age_num"], S["age_miss"] = C.with_missing(S, "draft_age")
cs, age = S.college_seasons, S.draft_age
for nm, (a, b) in {"ed_cs2": (2, 21.5), "ed_cs4": (4, 21.5), "ed_age21": (3, 21.0), "ed_age22": (3, 22.0)}.items():
    S[nm] = ((cs <= a) | (age < b)).astype(float)
assert (((cs <= 3) | (age < 21.5)).astype(float) == S.early_declare).all(), "early_declare isn't build.py's rule"

VARIANTS = {"B1 draft age (number)": ["log_rank", "age_num", "age_miss", "eb"],
            "B2 college seasons (number)": ["log_rank", "cs_num", "cs_miss", "eb"],
            "B3 both numbers": ["log_rank", "age_num", "age_miss", "cs_num", "cs_miss", "eb"],
            "B4a early declare at 2 seasons": ["log_rank", "ed_cs2", "eb"],
            "B4b early declare at 4 seasons": ["log_rank", "ed_cs4", "eb"],
            "B4c early declare under 21.0": ["log_rank", "ed_age21", "eb"],
            "B4d early declare under 22.0": ["log_rank", "ed_age22", "eb"]}
K = len(VARIANTS)


def pack(cols):
    lo = oof(S, cols)
    wf = oof(S, cols, train_max="wf")
    wfl = {c: float(C.ll(wf["p14"][S.yr == c], S.up[S.yr == c]).mean()) for c in range(C.WF_FROM, C.LAST + 1)}
    return dict(head_p=lo["p14"], head_y=S.up.values, second_p=lo["p12"], second_y=S.safe.values, yrs=S.yr.values, wf=wfl)


base = pack(wr_model.COLS)
print(f"\nbaseline (shipped inputs {wr_model.COLS}): headline log loss {C.ll(base['head_p'], base['head_y']).mean():.4f}, "
      f"AUC {C.auc(base['head_p'], base['head_y']):.4f}; second {C.ll(base['second_p'], base['second_y']).mean():.4f}")
res = {}
for nm, cols in VARIANTS.items():
    v = pack(cols)
    lines, ok = C.verdict(base, v, K)
    res[nm] = ok
    print(f"\n{nm}: inputs {cols}")
    print("\n".join(lines))
print(f"\nsummary: {sum(res.values())} of {K} pass: " + (", ".join(n for n, o in res.items() if o) or "none")
      + ". A pass is a preview for the February B2S rerun; no pass leaves today's inputs.")
print("""
## Where I'd look hardest for my own error
- early_declare already uses college seasons and age, so B1-B3 overlap with it by construction.
- college_seasons counts 6+ game seasons in the ESPN data; a redshirt or an injury year is invisible, so B2 is not
  "years out of high school".
- The class median fill uses the held-out class's own unlabeled values; small, but not zero.
- 13 classes; the class bootstrap is coarse and Bonferroni (k=7) makes the bar strict on purpose.""")
