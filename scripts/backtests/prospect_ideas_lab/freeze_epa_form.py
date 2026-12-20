#!/usr/bin/env python3
"""Freeze the WR EPA challenger and its 2024-2026 odds before Week 18 (JANUARY_SPEC.md step 2).
Frozen form: today's inputs (log WR rank in class, early declare, early breakout) + EPA percentile x class-year decay:
- EPA percentile: the shrunk all-FBS percentile (build_epa_input.py; n0 = 195) of his peak season (best yard share,
  6+ games, 30+ targets: the test 4 gate);
- decay: d ** (college year of that season - 1), d chosen from {1.0, 0.9, 0.8, 0.7, 0.6} by leave-one-class-out RPS on
  the training classes only (inside the folds when January scores it).
Label (step 3): the best-two-seasons rungs 10-20, separate L2 logistic fits (C = 0.2), monotone by a running minimum,
as tests 4-6. Writes out/frozen_2024_26.csv (today's and the frozen form's odds at every rung) and prints its SHA-256.
usage: freeze_epa_form.py FRAME_DIR SEASONS_PKL EPA_INPUT_CSV OUT_CSV"""
import os, sys, pickle, hashlib, numpy as np, pandas as pd
FD, SP, EI, OUTC = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x", FD, "/dev/null"]
SRC = open(os.path.join(HERE, "run_tiers.py")).read(); MARK = '\nfor pos in ["WR", "RB", "TE"]:'
assert MARK in SRC, "run_tiers.py's main-loop marker moved"   # (Fable) a moved marker must fail, not rerun silently
exec(compile(SRC.split(MARK)[0], "run_tiers.py", "exec"))
GRID = [1.0, 0.9, 0.8, 0.7, 0.6]; MIN_G, MIN_TG = 6, 30
A = pd.read_pickle(f"{FD}/frame_WR.pkl").reset_index(drop=True)
S = pd.DataFrame(pickle.load(open(SP, "rb"))); S = S[S.pos == "WR"].copy()
S["cy"] = S.groupby(["name", "yr"]).season.rank(method="dense").astype(int)
G = S[(S.games >= MIN_G) & (S.tg >= MIN_TG)]
assert G.ys.notna().all(), "a peak-gate season has no yard share"   # (Fable) sort + tail would pick it
peak = G.sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"])[["season", "cy"]]
E = pd.read_csv(EI)
pct = E.groupby(["player_name", "season"]).pct.max()   # a name twice in one season (rare): the higher; printed below
dup = int(E.duplicated(["player_name", "season"]).sum())
A["season_pk"] = [peak.season.get((n, y), np.nan) for n, y in zip(A.name, A.yr)]
A["cy_pk"] = [peak.cy.get((n, y), np.nan) for n, y in zip(A.name, A.yr)]
A["pct"] = [pct.get((n, s), np.nan) if s == s else np.nan for n, s in zip(A.name, A.season_pk)]
A["epa_miss"] = A.pct.isna().astype(float)
X = inputs(A, "WR"); X["epa_miss"] = A.epa_miss
tr = (A.yr <= 2023) & A.b2s.notna(); new = A.yr.between(2024, 2026)
R = RUNGS["WR"]; Y = np.column_stack([(A.b2s[tr] >= r).astype(float) for r in R]); yrs = A.yr[tr].values
def feat(d): return (A.pct * d ** (A.cy_pk - 1)).where(A.pct.notna())
def loco(cols, Xd):
    P = np.zeros_like(Y); XT = Xd[tr].reset_index(drop=True)
    for c in np.unique(yrs):
        a, b = yrs != c, yrs == c; Xa, Xb = prep(XT[cols][a], XT[cols][b]); P[b] = fit_separate(Xa, Y[a], Xb)
    return rps(P, Y).mean()
cols0, cols1 = ["lr", "ed", "eb"], ["lr", "ed", "eb", "epa", "epa_miss"]
sc = {}
for d in GRID:
    X["epa"] = feat(d); sc[d] = loco(cols1, X)
dbest = min(sc, key=sc.get)
print(f"peak season found for {A[tr].season_pk.notna().mean():.0%} of trained WRs and {A[new].season_pk.notna().mean():.0%} of 2024-26; "
      f"all-FBS percentile found for {A[tr].pct.notna().mean():.0%} / {A[new].pct.notna().mean():.0%}; duplicate name-seasons in the pool {dup}")
print("decay d by leave-one-class-out RPS (training classes 2011-2023): " + ", ".join(f"{d}: {v:.4f}" for d, v in sc.items()) + f" -> d = {dbest}")
X["epa"] = feat(dbest)
Xa, Xb = prep(X[cols0][tr], X[cols0][new]); P0 = fit_separate(Xa, Y, Xb)
Xa, Xb = prep(X[cols1][tr], X[cols1][new]); P1 = fit_separate(Xa, Y, Xb)
out = A.loc[new, ["name", "yr", "class_rank", "pick"]].reset_index(drop=True)
out["peak_season"], out["epa_pct"], out["college_year"] = A.loc[new, "season_pk"].values, A.loc[new, "pct"].round(4).values, A.loc[new, "cy_pk"].values
for j, r in enumerate(R): out[f"today_{r}"] = P0[:, j].round(4); out[f"frozen_{r}"] = P1[:, j].round(4)
out.attrs = {}
out.to_csv(OUTC, index=False)
h = hashlib.sha256(open(OUTC, "rb").read()).hexdigest()
print(f"wrote {OUTC}: {len(out)} WRs (2024 {int((out.yr == 2024).sum())}, 2025 {int((out.yr == 2025).sum())}, 2026 {int((out.yr == 2026).sum())}); frozen d = {dbest}; sha256 {h}")
