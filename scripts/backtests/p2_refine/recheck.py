#!/usr/bin/env python3
"""A second count of lab.py's numbers, written apart from it (PLAN.md, "Checks on the grader itself").

    python3 recheck.py [--selftest] [--work DIR]      # after lab.py; compares with out/lab.json (or out/selftest.json)

It shares no function with lab.py. From `main` it takes one thing, live_on_b2s.py's `frame()`: the tab's own input table. The fits are its own: the
L2 logistic is solved here with scipy's minimiser (lab.py uses scikit-learn's), the ridge in closed form, the folds, fills, scales, the school and
completion-rate inputs and the loss are written again. It recomputes the tab's error, every single idea's all-marks difference and `all_in`'s, and
stops if any is more than 0.0005 from lab.py's. v3 isn't refit: lab.py's v3 odds are held against the odds v3's own lab saved (<pos>_odds.csv).
"""
import io, json, os, re, subprocess, sys, tarfile, tempfile
import numpy as np, pandas as pd
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); SELF = "--selftest" in sys.argv; WORK = sys.argv[sys.argv.index("--work") + 1] if "--work" in sys.argv else os.path.join(tempfile.gettempdir(), "p2_refine")
MAIN = "0b3022bd5b3f02a92e8c97867c6dfb8999bac92c"; TOL = 0.0005
MARKS = {"WR": (range(4, 21, 2), 14), "RB": (range(4, 21, 2), 14), "TE": (range(4, 19, 2), 12), "QB": (range(10, 27, 2), 20)}
EXTRA = {"WR": ["prod", "seasons", "tm2"], "RB": ["wyd", "td", "mates", "ed", "hs"], "TE": ["ryd", "prog", "ed", "hs"], "QB": ["starts", "cmp", "hs"]}
SINGLES = {"WR": {"prod": ["prod"], "seasons": ["seasons"], "tm2": ["tm2"]}, "RB": {c: [c] for c in EXTRA["RB"]}, "TE": {c: [c] for c in EXTRA["TE"]}, "QB": {"starts": ["starts"], "cmp_starts": ["cmp", "starts"], "hs": ["hs"]}}

root = os.path.join(WORK, "recheck_" + MAIN[:12])
if not os.path.isdir(root):
    top = subprocess.check_output(["git", "-C", HERE, "rev-parse", "--show-toplevel"], text=True).strip()
    tarfile.open(fileobj=io.BytesIO(subprocess.check_output(["git", "-C", top, "archive", MAIN, "scripts/backtests/prospects_v3", "scripts/predraft", "data"]))).extractall(root)
V3 = os.path.join(root, "scripts", "backtests", "prospects_v3"); sys.path.insert(0, V3); argv, sys.argv = sys.argv, sys.argv[:1]
import live_on_b2s as TAB      # frame() only
sys.argv = argv


def logistic(X, y, C):
    """minimise w.w / 2 + C * sum of log losses, intercept free; returns a function giving odds"""
    s = 2.0 * y - 1
    def f(w):
        m = s * (X @ w[1:] + w[0]); e = np.exp(-np.abs(m)); g = -s * np.where(m > 0, e / (1 + e), 1 / (1 + e))
        return .5 * w[1:] @ w[1:] + C * (np.maximum(-m, 0) + np.log1p(e)).sum(), np.r_[C * g.sum(), w[1:] + C * (X.T @ g)]
    w = minimize(f, np.zeros(X.shape[1] + 1), jac=True, method="L-BFGS-B", options=dict(maxiter=5000, ftol=1e-15, gtol=1e-9)).x
    return lambda Z: 1 / (1 + np.exp(-(Z @ w[1:] + w[0])))


def scaled(A, B):
    """columns filled with A's middle value, then centred and scaled by A"""
    med = np.nanmedian(A, axis=0); A, B = np.where(np.isnan(A), med, A), np.where(np.isnan(B), med, B); m, d = A.mean(axis=0), A.std(axis=0) + 1e-9; return (A - m) / d, (B - m) / d


def ridge_score(A, t, B, alpha=5.0):
    A, B = scaled(A, B); w = np.linalg.solve(A.T @ A + alpha * np.eye(A.shape[1]), A.T @ (t - t.mean())); return B @ w + t.mean()      # A is centred, so the intercept is the mean


def marks_logit(A, best, B, marks, C, drop12=False):
    out = []
    for k in marks:
        y = (best >= k - 1e-9) * 1.0; c = [j for j in range(A.shape[1]) if not (drop12 and k <= 12 and j == 2)]
        if y.sum() == 0: out.append(np.full(len(B), .5 / (len(y) + 1))); continue
        a, b = scaled(A[:, c], B[:, c]); out.append(logistic(a, y, C)(b))
    return np.minimum.accumulate(np.column_stack(out), axis=1)


def marks_ridge(A, best, yrs, B, marks):
    """the tab's RB form: ridge scores held out by class inside the training rows, one logistic a mark on those, read off at the test rows' scores"""
    t = np.log1p(best); inner = np.empty(len(A))
    for c in np.unique(yrs): inner[yrs == c] = ridge_score(A[yrs != c], t[yrs != c], A[yrs == c])
    q = ridge_score(A, t, B); out = []
    for k in marks:
        y = (best >= k - 1e-9) * 1.0; out.append(np.full(len(B), .5 / (len(y) + 1)) if y.sum() == 0 else logistic(inner[:, None], y, 1.0)(q[:, None]))
    return np.minimum.accumulate(np.column_stack(out), axis=1)


def logloss(y, p): p = np.minimum(np.maximum(p, 1e-4), 1 - 1e-4); return np.where(y, -np.log(p), -np.log(1 - p))
def key(x): return "" if pd.isna(x) else re.sub(r"[^a-z0-9]", "", re.sub(r"\bst\.?\b", "state", str(x).lower().strip()))
def who(x): return re.sub(r"[^a-z0-9]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", str(x).lower().strip()))


def school_capital(D, pos, first, last):
    """by a join, not a loop: every drafted player at `pos` from his school whose draft year is `first` to `last` years from his, himself out"""
    P = pd.read_csv(os.path.join(WORK, "draft_picks.csv"), usecols=["season", "pick", "position", "college", "pfr_player_name"]); P = P[(P.season >= 1995) & (P.season <= 2023) & P.college.notna()]
    P = P.assign(school=P.college.map(key), mate=P.pfr_player_name.map(who), cap=np.exp(-(P.pick - 1.0) / 60)); schools = set(P.school); P = P[P.position == pos]
    d = D[["yr", "pick", "name", "college", "last_college"]].reset_index(drop=True); d["school"] = [key(a) or key(b) for a, b in zip(d.college, d.last_college)]; d["me"] = d.name.map(who); d["row"] = range(len(d))
    m = d.merge(P[["school", "season", "pick", "mate", "cap"]], on="school", how="left", suffixes=("", "_p")); m = m[(m.season >= m.yr + first) & (m.season <= m.yr + last) & ~((m.season == m.yr) & ((m.pick_p == m.pick) | (m.mate == m.me)))]
    tot = m.groupby("row").cap.sum().reindex(range(len(d))).fillna(0).values; return np.where(d.school.isin(schools), np.log(.1 + tot), np.nan)


def extras(pos, D):
    live = pd.read_csv(os.path.join(root, "data", "predraft_dataset.csv")); live = live[(live.pos == pos) & live.pick.notna()]; at = {(int(y), float(p)): (e, t) for y, p, e, t in zip(live.yr, live.pick, live.early_declare, live.teammate_dc)}
    ed = np.array([at.get((int(y), float(p)), (np.nan, np.nan))[0] for y, p in zip(D.yr, D.pick)], float); mates = np.array([at.get((int(y), float(p)), (np.nan, np.nan))[1] for y, p in zip(D.yr, D.pick)], float)
    if pos == "WR": return dict(prod=D.production.values, seasons=D.seasons.values, tm2=school_capital(D, "WR", -1, 0))
    if pos == "RB": return dict(wyd=D.wyd_car.values, td=D.td_pg.values, mates=mates, ed=ed, hs=D.log_hs.values)
    if pos == "TE": return dict(ryd=D.ryd_adj.values, prog=school_capital(D, "TE", -10, -1), ed=ed, hs=D.log_hs.values)
    Q = pd.read_csv(os.path.join(V3, "qb_inputs.csv")); Q = Q[Q.yr <= 2023]; cmp = []
    for y, c in zip(D.yr, D.cmp_final):
        h = Q.cmp_final[(Q.yr < y) & (Q.yr >= y - 3)].dropna(); cmp.append((c - h.mean()) / h.std() if len(h) >= 15 and h.std() > 1e-9 else np.nan)
    return dict(starts=D.log_starts.values, cmp=np.array(cmp, float), hs=D.log_hs.values)


def run(pos, ref, say):
    marks, head = list(MARKS[pos][0]), MARKS[pos][1]; D, _ = TAB.frame(pos); D = D[(D.yr >= 2011) & (D.yr <= 2023)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True)
    yr, best, X0 = D.yr.values, D.best_two.values.astype(float), np.array(D.X.tolist(), float); E = {k: np.asarray(v, float) for k, v in extras(pos, D).items()}
    if SELF: o = pd.read_csv(os.path.join(HERE, "out", f"selftest_odds_{pos}.csv")); assert (o.yr.values == yr).all() and np.allclose(o.pick.values, D.pick.values); best = o.scrambled_result.values
    C = .2 if pos == "WR" else .3; lp, lr, sq = np.log(D.pick.values.astype(float)), np.log(D["rank"].values + 2.0), np.sqrt(D.pick.values.astype(float))
    def model(kind, cols=()):
        def f(tr, te, M):
            X, drop = X0.copy(), pos == "TE"
            if kind == "ds": parts = (X0[:, 0], sq) if pos == "WR" else (lp, lr, sq); X[:, 0] = sum((v - v[tr].mean()) / v[tr].std() for v in parts) / len(parts)
            if kind == "ys_un": X[:, 2] = D.share.values; drop = False
            if kind == "ys_cap": drop = False
            if cols: X = np.hstack([X] + [E[c][:, None] for c in cols])
            if pos == "RB" and kind != "logit": return marks_ridge(X[tr], best[tr], yr[tr], X[te], M)
            return marks_logit(X[tr], best[tr], X[te], M, C, drop)
        return f
    def held(f, M):
        P = np.empty((len(D), len(M)))
        for c in np.unique(yr): P[yr == c] = f(yr != c, yr == c, M)
        return P
    def allmarks(f): P = held(f, marks); return np.mean([logloss(best >= k - 1e-9, P[:, j]) for j, k in enumerate(marks)], axis=0).mean()
    tab3 = [head - (4 if pos == "QB" else 2), head, head + (4 if pos == "QB" else 2)]; e0 = logloss(best >= head - 1e-9, held(model("tab"), tab3)[:, 1]).mean(); a0 = allmarks(model("tab")); worst = 0.0
    if not SELF: assert abs(e0 - ref["err0"]) < TOL, (pos, "the tab's error", e0, ref["err0"])
    say(f"\n{pos}: the tab's error at {head}+ {e0:.4f}" + ("" if SELF else f" (lab.py {ref['err0']:.4f})") + f"; all marks {a0:.4f} (lab.py {ref['all0']:.4f})"); assert abs(a0 - ref["all0"]) < TOL, (pos, "all marks", a0, ref["all0"])
    todo = {n: model("add", c) for n, c in SINGLES[pos].items()} | {"all_in": model("add", EXTRA[pos])} | ({"ds": model("ds")} if pos != "QB" else {}) | ({"logit": model("logit")} if pos == "RB" else {}) | ({"ys_un": model("ys_un"), "ys_cap": model("ys_cap")} if pos == "TE" else {})
    for n, f in todo.items():
        d = allmarks(f) - a0; gap = abs(d - ref["ideas"][n]["all"]); worst = max(worst, gap); say(f"  {n:11s} here {d:+.4f}   lab.py {ref['ideas'][n]['all']:+.4f}   apart {gap:.5f}"); assert gap < TOL, (pos, n, d, ref["ideas"][n]["all"])
    if not SELF:      # v3: lab.py's held-out odds against the ones v3's own lab saved on Dec 22
        mine = pd.read_csv(os.path.join(HERE, "out", f"lab_odds_{pos}.csv")); saved = pd.read_csv(os.path.join(V3, f"{pos.lower()}_odds.csv")); saved = saved[(saved.yr >= 2011) & (saved.yr <= 2023)][["yr", "pick", f"two_p{head}"]]
        j = mine.merge(saved, on=["yr", "pick"], how="left"); assert j[f"two_p{head}"].notna().all() and len(j) == len(mine); gap = float((100 * j.v3 - j[f"two_p{head}"]).abs().max()); say(f"  v3          lab.py's odds against v3's own saved file: largest gap {gap:.3f} points over {len(j)} players"); assert gap < .01, (pos, "v3", gap)
    return worst


if __name__ == "__main__":
    tag = "selftest" if SELF else "lab"; ref = json.load(open(os.path.join(HERE, "out", tag + ".json"))); lines = []; say = lambda x: (print(x, flush=True), lines.append(x))
    say(f"p2_refine/recheck.py{' --selftest (scrambled results, as lab.py --selftest left them)' if SELF else ''}: a second count, classes 2011-2023 ({2023 - 2011 + 1} classes), each held out; main at {MAIN[:10]}")
    worst = max(run(p, ref[p], say) for p in ref); say(f"\nall within {TOL}; largest gap in an all-marks difference {worst:.5f}")
    open(os.path.join(HERE, "out", f"recheck{'_selftest' if SELF else ''}.txt"), "w").write("\n".join(lines) + "\n")
