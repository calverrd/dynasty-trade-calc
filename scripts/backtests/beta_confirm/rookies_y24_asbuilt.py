"""Second build, part two: the same odds rebuilt AFTER reading ahead.py, from a full
description of what the code does, in separate code (nothing imported from the lab).
Fable 5.2, Dec 29 2026. Part one (rookies_y24_second.py) is the build from the words alone.

Window: draft classes 2011-2022 (12), each scored by fits that never saw it.
Draft-day log-odds: the code's own (ahead.draft_day, run once by `prior` below and kept in a temporary
folder), held out twice. Everything after that is rebuilt here:
  rows     a rookie x his team's games 0-15 and the season's end; each rookie counts once
  n        games counted (QB: played; others: played, out or benched; hurt left out)
  t        team games so far / 16 (QB 17 from 2021), at most 1;  on = games played / 17
  pull     k = game-to-game spread / (spread between rookies around the line - its share), floor .5,
           rookies with 4+ games; the line: points a game on draft-day log-odds, weighted by games
  two      logistic a mark on [d, pulled, d*t, pulled*t, t, t*t]
  three    two + on
  raw      as three with plain points a game in place of pulled (the line's points when no game)
  points   ridge (1.0) on the first five of two's inputs; spread = a line on [fitted, t] of
           1.2533 x |miss|, at least 1; odds from the 200 steps of the scaled misses
  odds fall or stay level from mark to mark; plain average of the four; one stretch for all marks
  learned on odds each learning class got from fits that hadn't seen it; odds are clipped to
  0.1%-99.9% before the stretch.
Usage: python3 rookies_y24_asbuilt.py [wr rb te qb]      about a minute for all four; ends with 1 if any position is off by more than 0.01 points
"""
import sys, os, pickle, tempfile, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.join(HERE, "..", "rookies_v2"); TMP = tempfile.mkdtemp()
MARKS = {"wr": [10, 12, 14, 16, 18, 20], "rb": [10, 12, 14, 16, 18, 20], "te": [8, 10, 12, 14, 16, 18], "qb": [16, 18, 20, 22, 24, 26]}
MAIN = {"wr": 14, "rb": 14, "te": 12, "qb": 20}
CLASSES = list(range(2011, 2023)); END = 99
CLIP = float(os.environ.get("CLIP", 1e-3))      # the lab clips odds to 0.1%-99.9% before the stretch (forms.lgt); not in the words. CLIP=1e-6 shows what it moves
lg = lambda p: np.log(np.clip(p, CLIP, 1 - CLIP) / (1 - np.clip(p, CLIP, 1 - CLIP)))


def prior():
    """the one thing taken from the lab: ahead.draft_day's log-odds, in a process of its own so nothing else is imported here"""
    import subprocess
    code = ("import sys, pickle; sys.path.insert(0, '.'); import ahead as A, grade as G; out = {}\n"
            "for pos in ('WR', 'RB', 'TE', 'QB'):\n    R, W = G.load(pos); R = R[R.yr <= G.LAST].reset_index(drop=True)\n"
            "    out[pos.lower()] = dict(yr=R.yr.values, pick=R.pick.values, prior={int(c): v for c, v in A.draft_day(pos, R).items()})\n"
            f"pickle.dump(out, open({TMP + '/code_prior.pkl'!r}, 'wb'))")
    subprocess.run([sys.executable, "-c", code], cwd=V2, check=True)


def load(pos):
    r = pd.read_csv(f"{V2}/{pos}_rookies.csv"); r = r[(r.yr >= 2011) & (r.yr <= 2022)].sort_values(["yr", "pick"]).reset_index(drop=True)
    y4 = pd.read_csv(f"{V2}/year4.csv"); y4 = y4[y4.pos == pos.upper()][["yr", "pick", "y4"]]
    r = r.merge(y4, on=["yr", "pick"], how="left")
    s = np.sort(r[["y2", "y3", "y4"]].fillna(0).values, 1)
    r["T"] = s[:, 2] if pos == "qb" else (s[:, 1] + s[:, 2]) / 2
    cp = pickle.load(open(TMP + "/code_prior.pkl", "rb"))[pos]
    key = {(a, b): i for i, (a, b) in enumerate(zip(cp["yr"], cp["pick"]))}
    ix = [key[(a, b)] for a, b in zip(r.yr, r.pick)]
    prior = {c: v[ix] for c, v in cp["prior"].items()}
    w = pd.read_csv(f"{V2}/{pos}_weeks.csv"); w = w[(w.yr >= 2011) & (w.yr <= 2022)]
    rid = {(a, b): i for i, (a, b) in enumerate(zip(r.yr, r.pick))}
    rows, var = [], np.full(len(r), np.nan)
    ks = list(range(16)) + ([16] if pos == "qb" else []) + [END]
    for (yr, pick), g in w.groupby(["yr", "pick"]):
        i = rid[(yr, pick)]; g = g.sort_values("k")
        cnt = (g.box == "P") if pos == "qb" else g.box.isin(["P", "S", "B"])
        if cnt.sum() >= 4: var[i] = g.pts[cnt].var()
        full = 17 if (pos == "qb" and yr >= 2021) else 16
        for k in ks:
            h = g[g.k <= k]; c = cnt[g.k <= k]
            rows.append((i, k, float(c.sum()), float(h.pts.sum()), min(len(h) / full, 1.0), float((h.box == "P").sum()) / 17))
    D = pd.DataFrame(rows, columns=["i", "k", "n", "pts", "t", "on"])
    have = set(D.i)
    for i in range(len(r)):
        if i not in have:
            D = pd.concat([D, pd.DataFrame([(i, k, 0.0, 0.0, 0.0, 0.0) for k in ks], columns=D.columns)])
    return r, D.sort_values(["k", "i"]).reset_index(drop=True), prior, var


def pull(E, var, pr, yes):
    n = E.n.values; x = E.pts.values / np.maximum(n, 1); X = np.column_stack([np.ones(len(n)), pr])
    def line(m): sw = np.sqrt(n[m]); return np.linalg.lstsq(X[m] * sw[:, None], x[m] * sw, rcond=None)[0]
    m = yes & (n >= 4); e = x[m] - X[m] @ line(m); v = var[m]; ok = ~np.isnan(v)
    s2 = np.average(v[ok], weights=n[m][ok]); between = np.average(e ** 2, weights=n[m]) - s2 * m.sum() / n[m].sum()
    return s2 / max(between, .5), line(yes & (n > 0))


def inputs(D, pr, k, b):
    p = pr[D.i.values]; base = np.maximum(b[0] + b[1] * p, 0); n = D.n.values; t = D.t.values
    sh = (D.pts.values + k * base) / (n + k); x = np.where(n > 0, D.pts.values / np.maximum(n, 1), base)
    return np.column_stack([p, sh, p * t, sh * t, t, t * t, D.on.values, x, x * t])


COLS = {"raw": [0, 7, 2, 8, 4, 5, 6], "two": [0, 1, 2, 3, 4, 5], "three": [0, 1, 2, 3, 4, 5, 6]}


def form(name, X, v, w, marks):
    if name == "points":
        A = X[:, :5]; mu = np.average(A, 0, weights=w); sd = A.std(0) + 1e-9
        Z = lambda B: np.column_stack([np.ones(len(B)), (B[:, :5] - mu) / sd])
        zw = Z(A) * w[:, None]; pen = np.diag([0.] + [1.] * 5); beta = np.linalg.solve(zw.T @ Z(A) + pen, zw.T @ v); m = Z(A) @ beta
        U = lambda q, B: np.column_stack([np.ones(len(q)), q, B[:, 4]]); sw = np.sqrt(w)
        c = np.linalg.lstsq(U(m, A) * sw[:, None], np.abs(v - m) * 1.2533 * sw, rcond=None)[0]
        sp = lambda q, B: np.maximum(U(q, B) @ c, 1.0)
        e = (v - m) / sp(m, A); o = np.argsort(e); cw = np.cumsum(w[o]) / w.sum()
        steps = e[o][np.minimum(np.searchsorted(cw, (np.arange(200) + .5) / 200), len(e) - 1)]
        def f(B):
            q = Z(B) @ beta; h = sp(q, B)
            return np.column_stack([1 - np.searchsorted(steps, (r - 1e-9 - q) / h) / 200 for r in marks])
        return f
    q = COLS[name]; mu, sd = X[:, q].mean(0), X[:, q].std(0) + 1e-9; z = lambda B: (B[:, q] - mu) / sd; M = []
    for r in marks:
        y = (v >= r - 1e-9).astype(int)
        M.append(LogisticRegression(C=1.0, max_iter=2000).fit(z(X), y, sample_weight=w) if y.sum() else None)
    return lambda B: np.minimum.accumulate(np.column_stack([m.predict_proba(z(B))[:, 1] if m else np.full(len(B), .001) for m in M]), 1)


def avg4(D, pr, var, v, yes, rows_out, marks):
    """the four forms fit on rookies `yes`, averaged, for the rows asked"""
    i = D.i.values; w = 1 / np.bincount(i)[i]; E = D[D.k == END]
    k, b = pull(E, var, pr, yes); X = inputs(D, pr, k, b); r = yes[i]
    return np.mean([form(f, X[r], v[i][r], w[r], marks)(X[rows_out]) for f in ("raw", "two", "three", "points")], 0)


def build(pos):
    marks = MARKS[pos]; r, D, prior, var = load(pos); yr, v = r.yr.values, r["T"].values; i = D.i.values; w = 1 / np.bincount(i)[i]
    Y = (v[i][:, None] >= np.array(marks) - 1e-9) * 1
    own = np.full((len(D), 6), np.nan); dd = np.full((len(D), 6), np.nan)
    for c in CLASSES:
        pr = prior[c]; yes = yr != c; H = np.full((len(D), 6), np.nan)
        for j in CLASSES:
            if j == c: continue
            q = yr[i] == j; H[q] = avg4(D, pr, var, v, yes & (yr != j), q, marks)
        rr = yes[i]
        st = LogisticRegression(C=1e6, max_iter=2000).fit(lg(H[rr]).ravel()[:, None], Y[rr].ravel(), sample_weight=np.repeat(w[rr], 6))
        q = yr[i] == c; a = avg4(D, pr, var, v, yes, q, marks)
        own[q] = st.predict_proba(lg(a).reshape(-1, 1))[:, 1].reshape(a.shape)
        x = pr[yes][:, None]; mu, sd = x.mean(0), x.std(0) + 1e-9; cols = []
        for m in marks:
            y = (v[yes] >= m - 1e-9).astype(int)
            cols.append(LogisticRegression(C=1.0, max_iter=2000).fit((x - mu) / sd, y).predict_proba((pr[i][q][:, None] - mu) / sd)[:, 1] if y.sum() else np.full(q.sum(), .001))
        dd[q] = np.minimum.accumulate(np.column_stack(cols), 1)
        print(f"  {pos} {c} done", flush=True)
    o = D[["i", "k"]].copy(); o["yr"], o["pick"], o["name"], o["T"] = yr[i], r.pick.values[i], r.name.values[i], v[i]
    for j, m in enumerate(marks): o[f"own_{m}"], o[f"dd_{m}"] = own[:, j], dd[:, j]
    return o, r


def ll(p, y): p = np.clip(p, 1e-9, 1 - 1e-9); return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def compare(pos, mine, r):
    marks, mm = MARKS[pos], MAIN[pos]; th = pd.read_csv(f"{V2}/{pos}_ahead.csv"); th = th[(th.yr >= 2011) & (th.yr <= 2022)]
    print(f"\n==== {pos.upper()}: {len(r)} drafted, classes 2011-2022 (12), {int((r['T'] >= mm).sum())} reached {mm}+ over Years 2-4. "
          f"Mine against the committed {pos}_ahead.csv, the model's own odds before any hold ====")
    rng = np.random.default_rng(11); worst = 0.0
    for g, lab, pre in [(0, "d", "dd"), (0, "0", "own"), (1, "1", "own"), (4, "4", "own"), (8, "8", "own"), (12, "12", "own"), (END, "e", "own")]:
        m = mine[mine.k == g].merge(th, on=["yr", "pick"], suffixes=("", "_t"))
        allgap = np.abs(100 * m[[f"{pre}_{k}" for k in marks]].values - m[[f"{lab}_{k}" for k in marks]].values)
        gap = 100 * m[f"{pre}_{mm}"] - m[f"{lab}_{mm}"]
        rho = np.mean([spearmanr(q[f"{pre}_{mm}"], q[f"{lab}_{mm}"])[0] for _, q in m.groupby("yr")])
        Yv = (m["T"].values[:, None] >= np.array(marks) - 1e-9).astype(float)
        a = ll(m[[f"{pre}_{k}" for k in marks]].values, Yv).mean(1); b = ll(m[[f"{lab}_{k}" for k in marks]].values / 100, Yv).mean(1)
        by = pd.DataFrame({"yr": m.yr.values, "a": a, "b": b}).groupby("yr").agg(a=("a", "sum"), b=("b", "sum"), n=("a", "size")); dr = []
        for _ in range(3000): s = by.iloc[rng.integers(0, len(by), len(by))]; dr.append((s.a.sum() - s.b.sum()) / s.n.sum())
        lo, hi = np.percentile(dr, [5, 95]); name = {"d": "draft day (plain)", "0": "before a game (own)", "e": "season end"}.get(lab, "game " + lab)
        print(f"  {name:>19}: gap at {mm}+ avg {gap.abs().mean():.3f} max {gap.abs().max():.2f} points (any mark max {allgap.max():.2f}); rank agreement in class {rho:.4f}; "
              f"error mine {a.mean():.4f} theirs {b.mean():.4f}, full-sample difference {a.mean() - b.mean():+.5f} [90% by redrawing classes {lo:+.5f}, {hi:+.5f}]"); worst = max(worst, float(allgap.max()))
    return worst


if __name__ == "__main__":
    prior(); off = {}
    for pos in (sys.argv[1:] or ["wr", "rb", "te", "qb"]): off[pos] = compare(pos, *build(pos))
    print("\nlargest gap at any mark, in points: " + ", ".join(f"{p.upper()} {v:.4f}" for p, v in off.items())); sys.exit(int(max(off.values()) > .01))
