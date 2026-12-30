"""The checks every prospect lab prints (RED_TEAM_CHECKLIST.md on swarm/dec-updates), for all four v3 models. Classes 2011-2023, each held out; no result after 2023 is read.

    python3 red_team.py RAW REPO > red_team.txt        # RAW: the downloaded nflverse files (for the games-gate part); REPO: for the live files' held-out odds

"error" = log loss at the tier mark (WR and RB 14+, TE 12+ on B2S; QB 20+ on his best single season of Years 1-3) and averaged over all marks. Minus = the new model is better.
"""
import itertools, json, os, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
import wr_model_v3 as W, pos_model as PM, pos_build_inputs as R
from wr_build_inputs import NFLV, Raw, outcome
warnings.filterwarnings("ignore"); raw, REPO = Raw(sys.argv[1]), sys.argv[2]; FLIP = np.array(list(itertools.product((-1, 1), repeat=13)))


def setup(pos):
    if pos == "WR": D = W.load("wr_inputs.csv"); M, h, F = W.MARKS, 14, {"new": W.v3, "current": W.current, "January plan": W.january_plan, "draft slot": W.draft_only}
    else: S = PM.SPEC[pos]; D = PM.load(pos); M, h, F = S["marks"], S["head"], {"new": PM.new(S)} | PM.others(pos)
    return D[(D.yr >= 2011) & (D.yr <= 2023)].reset_index(drop=True).assign(best=lambda d: d.best_two), M, h, F


def errors(A, P, M, h): L = PM.loss(np.column_stack([A.best.values >= k - 1e-9 for k in M]) * 1.0, P); return L[:, M.index(h)], L.mean(1)
def flip(d, yr): m = np.array([d[yr == y].mean() for y in np.unique(yr)]); return float(((FLIP * m).mean(1) <= m.mean() + 1e-12).mean())                    # exact: how often chance alone puts the class means this far below zero


def points(gate, qb, tep):
    k = pd.concat([raw.csv("", f"nfl_week_{y}.csv", usecols=["player_id", "season", "week", "season_type", "fantasy_points_ppr", "receptions", "passing_tds"]) for y in range(2011, 2026)]); k = k[(k.season_type == "REG") & (k.week <= (99 if qb else 17))]
    k["p"] = k.fantasy_points_ppr.fillna(0) + (2 * k.passing_tds.fillna(0) if qb else 0) + (.5 * k.receptions.fillna(0) if tep else 0); k = k.groupby(["player_id", "season"]).agg(g=("week", "nunique"), p=("p", "sum")); return (k.p / k.g).where(k.g >= gate, 0.0).to_dict()


def live(pos, A):
    """the comparison form, refit on the live site's own target and inputs, against the held-out odds in the live file. The live fits for WR, RB and TE also train on the 2024 class, whose results are shut here, so only QB can match to the digit"""
    j = json.load(open(os.path.join(REPO, "data", f"predraft-{pos.lower()}.json"))); d = pd.DataFrame([dict(zip(j["fields"], r)) for r in j["rows"]]); d = d[(d.yr >= 2011) & (d.yr <= 2023) & (d.oof == 1)].reset_index(drop=True); y = d["safe" if pos == "TE" else "up"].values.astype(int); lp = np.log(d.pk.astype(float)); out = np.zeros(len(d))
    if pos == "WR": X = np.column_stack([np.log(d.rk + 2.0), d.ed, d.eb]); shown = d.p14
    if pos == "RB": X = np.column_stack([lp, d.rs, d.nf.astype(float) * (d.pk > 105)]); shown = d.ph
    if pos == "TE": X = np.column_stack([lp, (d.wt - 258).clip(lower=0)]); shown = d.ph
    if pos == "QB": X = np.column_stack([lp, d.cs / 100]); shown = d.ph
    X = pd.DataFrame(X).astype(float); C = {"WR": .2, "TE": .3, "QB": .3}.get(pos)
    def ridge(T, Q, b): mu, sd = T.mean(), T.std(ddof=0) + 1e-9; return Ridge(alpha=5).fit((T - mu) / sd, np.log1p(b)).predict((Q - mu) / sd)
    for c in d.yr.unique():
        te = (d.yr == c).values; T, Q = X[~te], X[te]; md = T.mean() if pos == "WR" else T.median(); T, Q = T.fillna(md), Q.fillna(md)
        if pos == "RB":
            b, yy = d.b2s.values[~te].astype(float), d.yr.values[~te]; s = np.zeros(len(T))
            for z in np.unique(yy): k = yy == z; s[k] = ridge(T[~k], T[k], b[~k])
            out[te] = LogisticRegression(C=1.0).fit(s[:, None], y[~te]).predict_proba(ridge(T, Q, b)[:, None])[:, 1]
        else: mu, sd = T.mean(), T.std(ddof=0) + 1e-9; out[te] = LogisticRegression(C=C, max_iter=3000).fit((T - mu) / sd, y[~te]).predict_proba((Q - mu) / sd)[:, 1]
    g = np.abs(100 * out - shown.values.astype(float)); return f"the comparison form on the live target, against the live file's held-out odds ({len(d)} players): middle gap {np.median(g):.2f} points, largest {g.max():.2f}, correlation {np.corrcoef(out, shown.astype(float))[0, 1]:.4f}"


for pos in ("WR", "RB", "TE", "QB"):
    A, M, h, F = setup(pos); yr = A.yr.values; ih = M.index(h); P = {n: PM.held_out(A, f) for n, f in F.items()}; E = {n: errors(A, p, M, h) for n, p in P.items()}; y = (A.best >= h - 1e-9).values
    print(f"==== {pos}: {len(A)} drafted, {y.sum()} at {h}+, classes 2011-2023 ====\n0. {live(pos, A)}")
    print("1. against each comparison: change in error, 90% range by class, classes better, and the exact sign-flip chance (one-sided)")
    for n in list(P)[1:]:
        for t, i in ((f"{h}+", 0), ("all marks", 1)): d = E["new"][i] - E[n][i]; c = PM.compare(E["new"][i], E[n][i], yr); print(f"   {n:12s} {t:9s} {c[0]:+.4f} [{c[1]:+.4f}, {c[2]:+.4f}]  {c[3]} of {c[4]}  chance {flip(d, yr):.3f}")
    print("2. the most influential player and class taken out")
    for n in [x for x in ("current", "January plan") if x in P]:
        d = E["new"][0] - E[n][0]; i = int(np.argmin(d)); s = {c: d[yr == c].sum() for c in np.unique(yr)}; c = min(s, key=s.get); w = np.delete(d, i).mean(), d[yr != c].mean(); print(f"   {n:12s} {h}+: {d.mean():+.4f} -> without {A.name[i]} ({yr[i]}) {w[0]:+.4f}, without {c} {w[1]:+.4f}{'' if max(w) < 0 else '   FRAGILE: the sign flips'}")
    e = (A.pick <= 105).values; print(f"3. Rounds 1-3 only (picks 1-105): {e.sum()} players, {y[e].sum()} at {h}+"); print("   " + "   ".join(f"{n} error {E[n][0][e].mean():.4f} AUC {roc_auc_score(y[e], P[n][e, ih]):.3f}" for n in P))
    print("4. hits by class, said / did: " + "  ".join(f"{c}: {P['new'][yr == c, ih].sum():.1f}/{y[yr == c].sum()}" for c in np.unique(yr)))
    print("5. by round, said / did %: " + "   ".join(f"{t} (n {k.sum()}) new {100 * P['new'][k, ih].mean():.0f}, current {100 * P['current'][k, ih].mean():.0f}, did {100 * y[k].mean():.0f}" for t, k in (("Rd 1", (A.rd == 1).values), ("Rd 2", (A.rd == 2).values), ("Rd 3", (A.rd == 3).values), ("Day 3", (A.rd >= 4).values))))
    print("6. other games gates, refit and regraded: change in error against the current model" + ("" if pos == "QB" else " and January's plan"))
    for gate in ((6, 8, 10) if pos == "QB" else (6, 7, 10)):
        B = A.assign(best=outcome(points(gate, pos == "QB", pos == "TE"), A.gsis, A.yr, "one" if pos == "QB" else "two")); use = [n for n in ("new", "current", "January plan") if n in F]; G = {n: errors(B, PM.held_out(B, F[n]), M, h) for n in use}
        if gate == (8 if pos == "QB" else 7): assert np.allclose(B.best, A.best, atol=2e-3), "the label doesn't rebuild"
        print(f"   {gate}+ games ({int((B.best >= h - 1e-9).sum())} at {h}+): " + "   ".join(f"{n}: {h}+ {(G['new'][0] - G[n][0]).mean():+.4f}, all {(G['new'][1] - G[n][1]).mean():+.4f}" for n in use[1:]))
    print()
