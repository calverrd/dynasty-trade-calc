"""Team ranges, round 2 (PLAN_bias.md, filed before this run). Reuses round 1's data, drafts and copula
(run_team_range.py, exec'd up to its run loop). Variants: base, lean, shock, both; `emp` marginal; correlated.

Implementation notes, written before the run:
- lean (points): week w of season S, position p: sum(actual - proj) over that position's players projected 5+ in weeks
  1..w-1 of S, divided by (n + N0) (the shrunk mean). 0 in week 1, and 0 if any of weeks 1..w-1 is missing from the file.
  With lean, the training z (and its quantiles and pair correlations) are computed around lean-corrected centres too.
- shock: the plan's shared weekly draw is put in the copula as a common correlation rho_week added to every pair of
  starters in different games (pairs in the same game keep their pair correlation, which already holds what weeks share).
  rho_week is fit on training normal scores: (var of week means - mean 1/n_w) / (1 - mean 1/n_w). This keeps each player's
  own range exactly as before (rule 2), which adding a draw straight to z would not. A deviation in form from PLAN_bias.md's
  wording, not in intent; flagged in the output.
"""
import sys, os, numpy as np, pandas as pd
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "run_team_range.py")).read().split("\nres = []")[0]
g = {"__name__": "lab"}; exec(compile(src, "run_team_range.py", "exec"), g)
D, fit, draft, rng, POS, SLOTS, NSIM, TOL, TOL_S, OUT = (g[k] for k in ["D", "fit", "draft", "rng", "POS", "SLOTS", "NSIM", "TOL", "TOL_S", "OUT"])
N0, LEAN_MIN = 200, 5.0   # PLAN_bias.md hand-set numbers
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))

def leans(X):
    """lean[(season, week, pos)] from earlier weeks of the same season only."""
    out = {}
    for S, G in X.groupby("season"):
        have = set(G.week.unique())
        for w in range(1, 19):
            ok = all(k in have for k in range(1, w))
            for p in POS:
                E = G[(G.week < w) & (G.position == p) & (G.proj >= LEAN_MIN)]
                out[(S, w, p)] = (E.ppr - E.proj).sum() / (len(E) + N0) if ok and len(E) else 0.0
    return out

# ---- self-tests (rule 4) before any scoring
L0 = leans(D[D.season == 2024])
X = D[(D.season == 2024) & (D.week != 6)]; Lx = leans(X)
assert all(Lx[(2024, w, p)] == 0.0 for w in range(7, 19) for p in POS), "failure injection: a missing earlier week must zero the lean"
assert all(abs(Lx[(2024, w, p)] - L0[(2024, w, p)]) < 1e-12 for w in range(1, 7) for p in POS), "weeks before the gap unchanged"
Y = D[D.season == 2024].copy(); Y.loc[Y.week == 9, "ppr"] += 50; Ly = leans(Y)
assert all(abs(Ly[(2024, 9, p)] - L0[(2024, 9, p)]) < 1e-12 for p in POS), "leakage: week 9's own results moved week 9's lean"
assert any(abs(Ly[(2024, 10, p)] - L0[(2024, 10, p)]) > 1e-6 for p in POS), "week 9's results must move week 10's lean"
say("self-tests: missing week zeroes later leans; a week's own results don't move its lean; they do move the next week's — passed")

LEAN = leans(D)
D["lean"] = [LEAN[(s, w, p)] for s, w, p in zip(D.season, D.week, D.position)]

def week_rho(tr):
    tr = tr.copy(); tr["n"] = 0.0
    for p in POS:
        m = tr.position == p; tr.loc[m, "n"] = norm.ppf((tr.loc[m, "z"].rank() - 0.5) / m.sum())
    W = tr.groupby(["season", "week"]).n.agg(["mean", "size"]); inv = (1 / W["size"]).mean()
    return max(0.0, (W["mean"].var() - inv) / (1 - inv))

def sim2(L, zq, C, rho):
    n = len(L); R = np.eye(n)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = L.iloc[i], L.iloc[j]
            R[i, j] = R[j, i] = C[("same" if a.team == b.team else "opp", a.position, b.position)] if a.game == b.game else rho
    w, V = np.linalg.eigh(R); R = V @ np.diag(np.clip(w, 1e-6, None)) @ V.T; d = np.sqrt(np.diag(R)); R = R / d[:, None] / d[None, :]
    U = norm.cdf(rng.standard_normal((NSIM, n)) @ np.linalg.cholesky(R).T)
    pts = np.column_stack([L.iloc[i].c + L.iloc[i].sc * np.quantile(zq[L.iloc[i].position], U[:, i]) for i in range(n)])
    return np.quantile(pts.sum(1), [0.2, 0.5, 0.8])

VARS = {"base": (False, False), "lean": (True, False), "shock": (False, True), "both": (True, True)}
res, pres, fits = [], [], {}
for S in [2023, 2024, 2025]:
    for vn, (useL, useS) in VARS.items():
        tr = D[D.season < S].copy()
        if useL: tr["proj"] = tr.proj + tr.lean; tr["z"] = (tr.ppr - tr.proj) / tr.sc
        zq, C = fit(tr); rho = week_rho(tr) if useS else 0.0; fits[(S, vn)] = (zq, C, rho)
        T = D[D.season == S].copy(); T["c"] = T.proj + (T.lean if useL else 0)
        for p in POS:   # rule 2: player-level coverage with this variant's centres and z
            E = T[T.position == p]; q = np.quantile(zq[p], [0.2, 0.8])
            pres.append(dict(season=S, variant=vn, pos=p, n=len(E), lo=(E.ppr < E.c + E.sc * q[0]).mean(), hi=(E.ppr > E.c + E.sc * q[1]).mean()))
    say(f"{S}: rho_week " + " ".join(f"{v} {fits[(S, v)][2]:.3f}" for v in VARS) + "; lean moved in Week 4+: " +
        str(int((D[(D.season == S) & (D.week >= 4)].lean.abs() >= 0.1).sum())) + " player-weeks")
    for wk in sorted(D[D.season == S].week.unique()):
        Wk = D[(D.season == S) & (D.week == wk)]
        for stacked in [False, True]:
            for t, team in enumerate(draft(Wk, stacked)):
                if len(team) < len(SLOTS): continue
                for vn, (useL, useS) in VARS.items():
                    zq, C, rho = fits[(S, vn)]
                    Lu = Wk.loc[team].copy(); Lu["c"] = Lu.proj + (Lu.lean if useL else 0)
                    q = sim2(Lu, zq, C, rho)
                    res.append(dict(season=S, week=wk, team=t, stacked=stacked, variant=vn, act=Lu.ppr.sum(), p20=q[0], p50=q[1], p80=q[2]))
R = pd.DataFrame(res); R.to_csv(f"{OUT}/team_range2_rows.csv.gz", index=False); P = pd.DataFrame(pres)
R["lo"], R["hi"] = R.act < R.p20, R.act > R.p80
say("\n(shock is a shared-week correlation in the copula, not a draw added to z: see the docstring)")
passed = []
for vn in VARS:
    say(f"\n## {vn}")
    okall = True
    for stacked in [False, True]:
        X = R[(R.stacked == stacked) & (R.variant == vn)]; lo, hi = X.lo.mean(), X.hi.mean(); bys = X.groupby("season")[["lo", "hi"]].mean()
        ok = abs(lo - .2) <= TOL and abs(hi - .2) <= TOL and ((bys - .2).abs() <= TOL_S).all().all(); okall &= ok
        say(f"  {'stacked' if stacked else 'random '} team weeks {len(X)}: {lo:.1%} / {hi:.1%}   " + "  ".join(f"{s} {r.lo:.0%}/{r.hi:.0%}" for s, r in bys.iterrows()) +
            f"   width {(X.p80 - X.p20).median():.1f}  {'ok' if ok else 'miss'}")
    Q = P[P.variant == vn].groupby("pos").apply(lambda x: pd.Series({"lo": np.average(x.lo, weights=x.n), "hi": np.average(x.hi, weights=x.n)}), include_groups=False)
    pok = ((Q - .2).abs() <= TOL).all().all(); okall &= pok
    say("  players: " + "  ".join(f"{p} {r.lo:.0%}/{r.hi:.0%}" for p, r in Q.iterrows()) + f"  {'ok' if pok else 'miss'}")
    nd = True
    if VARS[vn][0]: nd &= all((D[(D.season == S) & (D.week >= 4)].lean.abs() >= 0.1).any() for S in [2023, 2024, 2025])
    if VARS[vn][1]: nd &= all(fits[(S, vn)][2] > 0 for S in [2023, 2024, 2025])
    if vn != "base": okall &= nd; say(f"  non-degenerate: {'yes' if nd else 'NO'}")
    say(f"  -> {'PASS' if okall else 'no'}")
    if okall and vn != "base": passed.append(vn)
order = ["shock", "lean", "both"]
say(f"\npassed: {passed or 'none'}; chosen (simplest): {next((v for v in order if v in passed), 'none')}. The 2026 lockbox is scored only if one is chosen.")
open(f"{OUT}/team_range2_out.txt", "w").write("\n".join(lines) + "\n")
