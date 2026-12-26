"""Check of the shadow run's two pooled tests. Rules: PLAN.md. usage: python3 -W ignore check.py REPO"""
import contextlib, io, os, sys
import numpy as np, pandas as pd
from scipy.optimize import minimize
R = os.path.abspath(sys.argv[1]); os.environ["REPO_DIR"] = R; SRC = open(f"{R}/reviews/prospect_shadow_2/run_shadow_8.py").read()
N = {"__file__": f"{R}/reviews/prospect_shadow_2/run_shadow_8.py", "__name__": "x"}
a, b = SRC.index("# TEST #2"), SRC.index("def build_pooled_base"); c, d = SRC.index("def fit_offset_lr"), SRC.index("p_rc = np.zeros")
with contextlib.redirect_stdout(io.StringIO()): exec(compile(SRC[:a], "load", "exec"), N); exec(compile(SRC[b:c], "base", "exec"), N); exec(compile(SRC[c:d], "off", "exec"), N)
WR, RB, TE, QB, POOL, ll, st, fmt = (N[k] for k in ("WR", "RB", "TE", "QB", "POOL", "ll_rows", "class_stats", "fmt_st")); assert max(x.yr.max() for x in (WR, RB, TE, QB)) <= 2023
heavy = np.maximum(0.0, TE["wt"].fillna(258).values - 258.0)
F = {"WR": (WR, WR[["log_rank", "ed", "eb"]].values, WR.y13_14.values, .2), "RB": (RB, RB[["log_pick", "rs", "nf"]].values, RB.y13_15.values, .3), "TE": (TE, np.column_stack([TE.log_pick.values, heavy]), TE.y13_12.values, .3), "QB": (QB, QB[["log_pick", "cs"]].values, QB["up"].values, .3)}

def joint(pos, S, tr_of, te_of, use):
    """each position's inputs, penalty (its own C) and level, and `use` shared columns (C = 0.3), in one fit"""
    k = sum(F[p][1].shape[1] + 1 for p in pos) + S[pos[0]].shape[1]; A, Y, B, pen, at = [], [], [], np.zeros(k), 0; m = S[pos[0]].shape[1]
    Str = np.vstack([S[p][tr_of(F[p][0].yr.values)] for p in pos]); med = np.nanmedian(Str, 0); Str = np.where(np.isnan(Str), med, Str); mu, sd = Str.mean(0), Str.std(0)
    for p in pos:
        df, X, y, C = F[p]; tr, te = tr_of(df.yr.values), te_of(df.yr.values); Xa, Xb = N["zfit_apply"](X[tr], X[te]); q = X.shape[1]
        for Z, s, out in ((Xa, S[p][tr], A), (Xb, S[p][te], B)): M = np.zeros((len(Z), k)); M[:, at:at + q] = Z; M[:, at + q] = 1; M[:, -m:] = (np.where(np.isnan(s), med, s) - mu) / sd * use; out.append(M)
        pen[at:at + q] = 1 / C; at += q + 1; Y.append(y[tr])
    pen[-m:] = 1 / .3; A, Y = np.vstack(A), np.concatenate(Y).astype(float); w = np.zeros(k)
    for _ in range(60):   # Newton
        p = 1 / (1 + np.exp(-A @ w)); g = A.T @ (p - Y) + pen * w; H = (A * (p * (1 - p))[:, None]).T @ A + np.diag(pen + 1e-10); s = np.linalg.solve(H, g); w -= s
        if np.abs(s).max() < 1e-10: break
    return [1 / (1 + np.exp(-M @ w)) for M in B], w[-m:]

def run(name, pos, S, off, Xoff):
    yr = np.concatenate([F[p][0].yr.values for p in pos]); y = np.concatenate([F[p][2] for p in pos]); lab = np.concatenate([[p] * len(F[p][2]) for p in pos])
    def held(use, wf=False):
        o = {p: np.full(len(F[p][2]), np.nan) for p in pos}; co = []
        for c in np.unique(yr):
            if wf and c < 2016: continue
            P, w = joint(pos, S, (lambda v: v < c) if wf else (lambda v: v != c), lambda v: v == c, use); co.append(w)
            for p, q in zip(pos, P): o[p][F[p][0].yr.values == c] = q
        return np.concatenate([o[p] for p in pos]), np.mean(co, 0)
    p0, _ = held(0); p1, co = held(1); w0, _ = held(0, True); w1, _ = held(1, True); g = np.abs(p0 - off).max(); print(f"\n## {name}: {len(y)} players, {int(y.sum())} hits, classes {yr.min()}-{yr.max()}\n  self-test, shared coefficient at zero against the separate models: largest gap {g:.6f}"); assert g < 1e-3
    lo = N["logit0"] if len(off) == len(N["logit0"]) else np.log(np.clip(off, 1e-6, 1 - 1e-6) / (1 - np.clip(off, 1e-6, 1 - 1e-6)))
    ctl, both = np.zeros(len(y)), np.zeros(len(y))
    for c in np.unique(yr):
        tr, te = yr != c, yr == c; b = 0.0
        for _ in range(50): q = 1 / (1 + np.exp(-(lo[tr] + b))); b -= (q - y[tr]).sum() / (q * (1 - q)).sum()
        ctl[te] = 1 / (1 + np.exp(-(lo[te] + b))); both[te], _ = N["fit_offset_lr"](lo[tr], Xoff[tr], y[tr], lo[te], Xoff[te], l2=5.0)
    print("  the shadow run's way:            ", fmt(st(yr, ll(y, both) - ll(y, off)))); print("  its way with no idea, level only:", fmt(st(yr, ll(y, ctl) - ll(y, off)))); D = ll(y, p1) - ll(y, p0); s = st(yr, D)
    m = np.isfinite(w0); print("  the filed form:                  ", fmt(s), "| walk-forward", fmt(st(yr[m], (ll(y, w1) - ll(y, w0))[m])), "| shared coefficient", np.round(co, 3)); print("    by position:", ", ".join(f"{p} {D[lab == p].mean():+.4f}" for p in pos)); print("    verdict:", "BETTER" if s["hi"] < 0 and s["wins"] >= 8 else "not better")
assert list(POOL.pos.unique()) == ["WR", "RB", "TE", "QB"]
run("Recruiting rating, pooled", ["WR", "RB", "TE", "QB"], {p: F[p][0][["rc_pct", "rc_unrated"]].values.astype(float) for p in F}, POOL.p0.values, POOL[["rc_pct", "rc_unr"]].values)
ed = {p: F[p][0][["early_declare"]].fillna(0).values.astype(float) for p in ("RB", "TE")}; q = POOL.pos.isin(["RB", "TE"]).values; run("Early declare, RB + TE", ["RB", "TE"], ed, POOL.p0.values[q], np.vstack([ed["RB"], ed["TE"]]))
