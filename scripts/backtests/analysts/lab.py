#!/usr/bin/env python3
"""Do the four analysts' recipes make the Prospects 2.0 model better? PLAN.md, filed with this file before any recipe is scored. Classes 2011-2023, each held out; no 2024+ result is read.
usage: WORK=<folder with draft_picks.csv> OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 lab.py {check|score} {WR|RB|TE}      # one position a process, so they can run side by side
  check   the grader on results scrambled within each class, and on a planted input. Scores nothing real past the tab's own error
  score   once a position -> out/run_{pos}.txt, out/odds_{pos}.csv"""
import importlib.util, multiprocessing as mp, os, sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); MODE, POS = (sys.argv + ["", ""])[1:3]; WORK = os.path.expanduser(os.environ.get("WORK", "~/proj_lab/analysts"))
def mod(n, f): s = importlib.util.spec_from_file_location(n, os.path.join(HERE, "..", f)); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
sys.argv = ["lab.py"]; P2 = mod("p2lab", "p2_refine/lab.py"); LV, ROOT, DP, _ = P2.load(WORK); os.environ["BASE"] = ROOT; os.environ.setdefault("RAW_DIR", "."); PR = mod("prlab", "prospect_rank/lab.py")      # the tab's own fit and grader (p2_refine), the pairs measure (prospect_rank)
import numpy as np, pandas as pd; from sklearn.ensemble import GradientBoostingClassifier; from sklearn.linear_model import LogisticRegression
REC = {"WR": dict(analyst1=["early", "rating"], analyst2=["best2", "fd"], analyst3=["xp", "xpos", "ok"], analyst4=["epa", "catch"]),
       "RB": dict(analyst1=["wyd_car", "best1", "ss"], analyst2=["scrim", "tshare"], analyst3=["xp", "xpos", "ok", "ath"]),
       "TE": dict(analyst1=["early", "rating", "ss"], analyst2=["rshare", "ath"], analyst3=["best1", "xp", "xpos", "ath"])}      # PLAN.md: what each stands in for
CL, DEALS, NEED = list(range(2011, 2024)), 60, 8; L = []; say = lambda s="": (print(s, flush=True), L.append(str(s))); lo, sg = P2.lo, lambda v: 1 / (1 + np.exp(-v)); new_names = lambda p: list(REC[p]) + ["average"]


def trees(X, b, yr, Q, marks):
    """Analyst 4's second half: small boosted trees a mark (his settings), put on a true scale by scores held out four ways by class (N253)"""
    m = np.nanmedian(X, 0); X, Q = np.where(np.isnan(X), m, X), np.where(np.isnan(Q), m, Q); mk = lambda: GradientBoostingClassifier(n_estimators=150, max_depth=3, learning_rate=.05, subsample=.8, max_features=.8, min_samples_leaf=5, random_state=0); out = []
    for k in marks:
        y = b >= k - 1e-9; f = yr % 4; h = np.zeros(len(y))
        for j in range(4): t = f != j; h[f == j] = mk().fit(X[t], y[t]).decision_function(X[f == j]) if 1 < y[t].sum() else lo(np.array([.5 / len(y)]))[0]
        c = LogisticRegression(C=1.0).fit(h[:, None], y); out.append(c.predict_proba(mk().fit(X, y).decision_function(Q)[:, None])[:, 1])
    return np.minimum.accumulate(np.column_stack(out), 1)


def setup(pos, scramble=None):
    s = P2.Pos(pos, LV, ROOT, DP); I = pd.read_csv(os.path.join(HERE, "out", f"inputs_{pos}.csv")); J = s.D[["yr", "pick"]].merge(I.drop(columns="name"), on=["yr", "pick"], how="left", validate="1:1"); s.E = {c: J[c].values.astype(float) for c in J if c not in ("yr", "pick", "n_s")}
    if pos == "RB": s.E["wyd_car"] = s.D.wyd_car.values.astype(float)
    if scramble is not None:
        r = np.random.default_rng(scramble); p = np.arange(s.n); [p.__setitem__(np.where(s.yr == c)[0], r.permutation(np.where(s.yr == c)[0])) for c in np.unique(s.yr)]; s.best = s.best[p]; s.D["best_two"] = s.best
    return s


def held(s, E, forward=False):
    """{name: odds at every mark}, each class by a fit on the others (forward: on earlier ones)"""
    N = ["tab"] + new_names(s.pos); O = {n: np.full((s.n, len(s.ALL)), np.nan) for n in N}
    for c in (range(P2.FORWARD, 2024) if forward else CL):
        te = s.yr == c; tr = s.new & ((s.yr < c) if forward else ~te); O["tab"][te] = s.fit(("add", []), tr, te, s.ALL)
        for n, cols in REC[s.pos].items():
            P = s.fit(("add", cols), tr, te, s.ALL, E)
            if n == "analyst4": X = np.column_stack([s.lp] + [E[c2] for c2 in cols]); P = sg((lo(P) + lo(trees(X[tr], s.best[tr], s.yr[tr], X[te], s.ALL))) / 2)
            O[n][te] = np.minimum.accumulate(P, 1)
        O["average"][te] = sg(np.mean([lo(O[n][te]) for n in N[:-1]], 0))
    return O


def loss(s, P): return np.column_stack([P2.loss(s.best >= k - 1e-9, P[:, j]) for j, k in enumerate(s.ALL)])
S = None      # the position being dealt; workers are forked after it is set
pts = lambda s, P: P @ np.r_[s.ALL[0], np.diff(s.ALL)]
def deal(sd):
    s = S; r = np.random.default_rng(100000 + sd); p = np.arange(s.n)
    for c in CL:
        for b in (1, 2, 3): i = np.where((s.yr == c) & (s.band == b))[0]; p[i] = r.permutation(i)
    O = held(s, {k: e[p] for k, e in s.E.items()}); b = loss(s, O["tab"])[s.new].mean(); return {n: loss(s, O[n])[s.new].mean() - b for n in new_names(s.pos)}


def grade(s, deals=DEALS):
    global S; S = s; pos, m, h = s.pos, s.new, s.ALL.index(s.head); y, f = s.yr[m], s.best[m]; K = len(new_names(pos)); O, W = held(s, s.E), held(s, s.E, True); B, WB = loss(s, O["tab"]), loss(s, W["tab"]); w = s.yr >= P2.FORWARD; ex = mp.get_context("fork").Pool(int(os.environ.get("JOBS", 2))); Z = ex.map(deal, range(deals), chunksize=1); ex.close(); cap = -s.D.pick.values[m].astype(float); pr = lambda q: PR.pairs(q, f, y); out = {}
    say(f"\n{pos}: {m.sum()} drafted, {int((f >= s.head - 1e-9).sum())} hits at {s.head}+; marks {s.ALL}; {K} looks, so each range is {100 - 10 / K:.1f}%. The tab's error over the marks {B[m].mean():.4f}. Pairs right: tab {PR.share(pr(pts(s, O['tab'])[m])):.1%} (sorted by expected points), draft order {PR.share(pr(cap)):.1%}")
    say(f"  {'recipe':10s} {'error':>8s} {'range':>18s} {'hit mark':>8s} {'classes':>7s} {'forward':>8s} {'no best 3':>9s} {'luck':>5s} | {'pairs v tab':>11s} {'v draft [95%]':>24s} | rules 1-7")
    for n in new_names(pos):
        A = loss(s, O[n]); d = (A - B)[m].mean(1); a, b, won = P2.boot(d, y, .10 / K); hd = (A - B)[m][:, h].mean(); fw = (loss(s, W[n]) - WB)[w].mean(); n3 = np.sort(d)[3:].mean(); lk = np.mean([z[n] <= d.mean() for z in Z]); g = PR.gap(pr(pts(s, O[n])[m]), pr(pts(s, O["tab"])[m]), .025); q = PR.gap(pr(pts(s, O[n])[m]), pr(cap), .025); assert np.abs(O[n][m] - O["tab"][m]).max() > 1e-4, (pos, n, "moves nothing")
        t = [b < 0, hd <= 0, won >= NEED, fw <= 0, n3 <= 0, lk <= .05, g[0] >= 0]; out[n] = dict(d=d.mean(), ok=all(t)); say(f"  {n:10s} {d.mean():+8.4f} [{a:+.4f}, {b:+.4f}] {hd:+8.4f} {won:4d}/13 {fw:+8.4f} {n3:+9.4f} {lk:5.2f} | {100 * g[0]:+11.2f} {100 * q[0]:+7.2f} [{100 * q[1]:+.2f}, {100 * q[2]:+.2f}] | {''.join('Y' if x else 'n' for x in t)} {'PASS' if all(t) else 'no'}")
    return O, out


def main():
    p = POS; say(f"# The analysts' recipes on the Prospects 2.0 model; {MODE}; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; drafted players of 2011-2023 (13 classes), each class held out; best two of Years 1-3 averaged. Error: average log loss over the position's marks, new minus the tab's, below 0 is better")
    if MODE == "check":
        s = setup(p); say(f"\n{p}: the tab's own fit rebuilt, gap {s.gap:.0e}, error at {s.head}+ {s.err0:.4f} (its file {P2.TAB_ERR[p]:.4f}). RESULTS SCRAMBLED FROM HERE"); s = setup(p, 7); _, o = grade(s, 6); fails = sum(v["ok"] for v in o.values())
        keep = dict(s.E); c = REC[p]["analyst2"][0]; s.E[c] = s.best + np.random.default_rng(3).normal(0, 3, s.n); say("  the same with a planted input (the scrambled result + noise 3) in place of Analyst 2's first:"); _, o = grade(s, 6); assert o["analyst2"]["ok"], "the planted input didn't pass"; s.E = keep
        say(f"\nscrambled results: {fails} of {len(new_names(p))} recipes pass; the planted input passes"); open(os.path.join(HERE, "out", f"check_{p}.txt"), "w").write("\n".join(L) + "\n"); return
    f = os.path.join(HERE, "out", f"run_{p}.txt"); assert not os.path.exists(f), "it has been run: one run only"; assert not P2.git("-C", HERE, "status", "--porcelain", "--", "PLAN.md", "lab.py", "inputs.py", "out/inputs_WR.csv", "out/inputs_RB.csv", "out/inputs_TE.csv"), "commit PLAN.md, the code and the inputs first"
    s = setup(p); O, o = grade(s); won = [n for n, v in o.items() if v["ok"]]; T = s.D[["yr", "pick", "name", "best_two"]].copy()
    for n in O: T[n], T[n + "_pts"] = 100 * O[n][:, s.ALL.index(s.head)], pts(s, O[n])
    T[s.new].round(3).to_csv(os.path.join(HERE, "out", f"odds_{p}.csv"), index=False)
    say("\npasses: " + (", ".join(won) or "none")); open(f, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main() if MODE in ("check", "score") and POS in REC else sys.exit(__doc__)
