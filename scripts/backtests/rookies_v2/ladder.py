"""What an opened rookie shows (PLAN.md Amendment 4): his own odds at every mark, over his best two of Years 1-3 and over his career, and his projected B2S.

    python3 ladder.py [--shuffle]      # the past classes and the tests: <pos>_ladder.csv, ladder.txt, ladder.json. This season's and last season's rookies: current.py, with these same functions, so the Tuesday job covers them

projected = the middle of the same model's outcomes the tab's odds come from: the number he is as likely to beat as to miss. So it is at a mark or above exactly when his odds there are 50% or more. Past classes: by a fit without his class.
career at each mark = career.py's number, worked out at that mark instead of the hit. The page never shows it below his odds over Years 1-3 (make_beta_json.py).
"""
import json, os, sys, warnings
import numpy as np, pandas as pd
SHUF = "--shuffle" in sys.argv      # before grade.py trims it
import forms as F, grade as G
from career import LAST, career, moves, states
warnings.filterwarnings("ignore"); HERE = G.HERE; SHOWS = {"WR": "new", "RB": "live", "TE": "new", "QB": "live"}      # what the tab shows (make_beta_json.py, which checks it)
GRIDS = {"new": [float(x) for x in range(1, 31)], "live": [float(x) for x in range(2, 31, 2)]}      # NUMBERS.md N191. The live model is a separate fit at every mark and jumps between neighbours (PLAN.md), so only even marks, the page's own six among them


def curve(P, floor, grid):
    """the point where the chance of reaching it falls to 50%, straight lines between the grid's points; never under what he already has"""
    out = np.full(len(P), np.nan); g = np.array([0.0] + list(grid))
    for i, p in enumerate(P):
        if np.isnan(p).any(): continue
        q = np.r_[1.0, p]; k = int(np.argmax(q < .5)) if (q < .5).any() else len(q) - 1; out[i] = g[k] if q[k] >= .5 else g[k - 1] + (g[k] - g[k - 1]) * (q[k - 1] - .5) / (q[k - 1] - q[k])
    return np.maximum(out, floor)


def careers(S, M):
    """the career number at each of the position's marks. Six separate fits can cross: the page's own number (the hit's) stays put and the others give way to it"""
    def f(T, Q):
        c = np.column_stack([career({**S, "head": r}, M)(T, Q)["career"][:, 0] for r in S["rungs"]]); i = S["rungs"].index(S["head"]); c[:, i:] = np.minimum.accumulate(c[:, i:], 1); c[:, :i + 1] = np.maximum.accumulate(c[:, i::-1], 1)[:, ::-1]; return {"c": c}
    return f


def main():
    L, OUT, rng = [], {}, np.random.default_rng(5); near = lambda s, d: bool(abs(s - d) <= max(.2 * d, 3))
    def say(s): print(s, flush=True); L.append(s)
    for pos, S in F.SPEC.items():
        grid = GRIDS[SHOWS[pos]]; fine = {**S, "rungs": grid}; R, W = G.load(pos); one = S["kind"] == "one"; past = (R.yr <= G.LAST).values
        if SHUF: c = ["y1", "y2", "y3", "hit", "best_any", "l1"]; i = np.where(past)[0]; R.loc[i, c] = R.loc[rng.permutation(i), c].values
        P = R[past].reset_index(drop=True); w = W[W.yr <= G.LAST]; pr = G.draft_day(pos, P); P["prior"] = [pr[c][i] for i, c in enumerate(P.yr)]; M = moves(w); A = states(P, w, S, G.KS); E = A[F.FINAL]; yr, v, best = P.yr.values, P.hit.values, P.best_any.values
        Z = F.held(E, F.paths(fine, ("main",)), pr)["main"] if SHOWS[pos] == "new" else F.pooled(A, fine, "hit", pr)[F.FINAL]; pj = curve(Z, P.y1.values * (1 if one else .5), grid); C = {k: F.held(A[k], careers(S, M), pr)["c"] for k in G.KS}
        T = P[["name", "yr", "pick"]].copy(); T["proj"] = pj.round(4)
        for a, r in enumerate(S["rungs"]): T[f"c{r}"] = (100 * C[F.FINAL][:, a]).round(4)
        # ---- how far off
        b = (E.gP >= 2).values & ~np.isnan(pj) & (yr >= S["first"]); e = np.abs(v - pj)[b]; line = np.zeros(len(P))
        for c in np.unique(yr): t = b & (yr != c); q = yr == c; X = lambda m: np.column_stack([np.ones(m.sum()), E.ppg.values[m]]); line[q] = X(q) @ np.linalg.lstsq(X(t), v[t], rcond=None)[0]
        e1 = np.abs(v - np.maximum(line, 0))[b]; lo, hi = F.boot(e - e1, yr[b]); say(f"\n==== {pos}, {'best season' if one else 'B2S'}, {SHOWS[pos]} model{' (SHUFFLED OUTCOMES)' if SHUF else ''} ====\nprojected points, classes {yr[b].min()}-{yr[b].max()}, {b.sum()} rookies with 2+ games, each class held out: average miss {e.mean():.2f}, middle miss {np.median(e):.2f}; from rookie points a game alone {e1.mean():.2f} (difference {(e - e1).mean():+.2f} [90% {lo:+.2f}, {hi:+.2f}])")
        B = [dict(lo=x, hi=y, n=int(g.sum()), said=round(float(pj[g].mean()), 1), did=round(float(v[g].mean()), 1), middle=round(float(np.median(v[g])), 1), beat=round(100 * float((v[g] >= pj[g]).mean())), miss=round(float(np.abs(v - pj)[g].mean()), 1)) for x, y in ((0, 6), (6, 10), (10, 14), (14, 40)) for g in [b & (pj >= x) & (pj < y)] if g.any()]
        say("  " + "; ".join(f"projected {x['lo']}-{x['hi']} (n {x['n']}): said {x['said']}, average {x['did']}, middle {x['middle']}, {x['beat']}% reached it, average miss {x['miss']}" for x in B)); ck = []
        for a, r in enumerate(S["rungs"]):
            g = yr <= LAST; y = best >= r - 1e-9; end = near(C[F.FINAL][g, a].sum(), y[g].sum()); mid = [(C[k][g & (A[k].gP >= 4).values, a].sum(), y[g & (A[k].gP >= 4).values].sum()) for k in G.KS[:-1]]; s_, d_ = (float(np.mean([m[i] for m in mid])) for i in (0, 1)); ck.append(end and near(s_, d_))
            say(f"  career {r}+, classes {yr.min()}-{LAST}: at season's end ({g.sum()} drafted) said {C[F.FINAL][g, a].sum():.1f}, did {y[g].sum()}, AUC {F.auc(y[g].astype(int), C[F.FINAL][g, a]):.3f}; after team games 4-15, once he has played 4: said {s_:.1f}, did {d_:.1f} on average  {'shown' if ck[-1] else 'NOT shown'}")
        OUT[pos] = dict(n=int(b.sum()), classes=[int(yr[b].min()), int(yr[b].max())], miss=round(float(e.mean()), 2), middle=round(float(np.median(e)), 2), line_miss=round(float(e1.mean()), 2), bands=B, career_ok=ck)
        if not SHUF: T.to_csv(os.path.join(HERE, f"{pos.lower()}_ladder.csv"), index=False)
    if not SHUF: json.dump(OUT, open(os.path.join(HERE, "ladder.json"), "w"), indent=1); open(os.path.join(HERE, "ladder.txt"), "w").write("PLAN.md Amendment 4. python3 ladder.py\n" + "\n".join(L) + "\n")


if __name__ == "__main__": main()
