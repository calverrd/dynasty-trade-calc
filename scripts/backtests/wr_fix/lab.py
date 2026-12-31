#!/usr/bin/env python3
"""Prospects 2.0 at receiver: a form that doesn't fall behind draft order (PLAN.md, filed with this file before any new form is scored). Drafted receivers of 2011-2023; no 2024+ result is read.
usage: BASE=<checkout> DRAFTS=<nflverse draft_picks.csv> OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 lab.py {check|score}
  check   parity with the tab's odds, coverage, made-up inputs. Scores no new form
  score   the claim table and the one test, once -> out/run.txt, out/order.csv"""
import multiprocessing as mp, os, sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True; MODE = sys.argv[1] if len(sys.argv) > 1 else ""; HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.expanduser(os.environ["BASE"]); os.environ.setdefault("RAW_DIR", "."); sys.argv = ["lab.py"]; sys.path.insert(0, os.path.join(HERE, "..", "prospect_rank"))
import numpy as np, pandas as pd, lab as PR; LV, RT = PR.LV, PR.LV.RT   # noqa: E402  the comparison's own pairs and ranges; the tab's and the live model's own code
MARKS = [10, 12, 14, 16, 18, 20]; H = MARKS.index(14); CL = list(range(2011, 2024)); COMP0 = 5.6; DEALS = 100      # COMP0: a teammate's pick as log value, NUMBERS N241; DEALS N252
FORMS = {"tab": None, "draft": ["lp"], "flags": ["lp", "ed", "eb"], "early": ["lp", "e3"], "yards": ["lp", "prod"], "early_yards": ["lp", "e3", "prod"], "shared": ["lp", "e3", "prod", "mates", "wt"]}      # PLAN.md
L = []; say = lambda s="": (print(s, flush=True), L.append(str(s)))


def frame():
    A = LV.frame("WR")[0]; A = A[A.yr.between(2011, 2023)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); live = LV.live("WR")[0]; A["wt"] = A[["yr", "pick"]].merge(live[["yr", "pick", "wt"]], on=["yr", "pick"], how="left", validate="1:1").wt.values.astype(float)
    d = pd.read_csv(os.path.expanduser(os.environ["DRAFTS"]), usecols=["season", "pick", "position", "college"]); d = d[(d.position == "WR") & d.season.between(2010, 2023)]; d["v"] = (COMP0 - np.log(d.pick)).clip(lower=0); me = A[["yr", "pick"]].merge(d.rename(columns={"season": "yr"}), on=["yr", "pick"], how="left"); A["mates"] = [0.0 if not isinstance(c, str) else float(d.v[(d.college == c) & d.season.isin([y - 1, y]) & ~((d.season == y) & (d.pick == p))].sum()) for c, y, p in zip(me.college, A.yr, A.pick)]; A["found"] = me.college.notna().values      # receivers drafted from his school in his class or the one before: known on draft day
    A["lp"], A["prod"], A["eb"] = np.log(A.pick), A.production, A.eb.astype(float); A["ed"] = A.ed.astype(float); A["e3"] = (A.yr - A.hs <= 3).astype(float); return A      # e3: really early, three years out of high school. ed, the site's flag, counts college seasons with 6+ games, so fifth-year players pass


def odds(form, T, Q):
    """odds at the six marks for Q, learned on T"""
    if form == "tab": return LV.odds("WR", T, Q, "two", MARKS)
    c = FORMS[form]; X = np.vstack([T[c].values, Q[c].values]).astype(float); n, nan = len(T), np.full(len(Q), np.nan); tr = np.arange(len(X)) < n; b = T.best_two.values
    o, _, _, _ = RT.calibrated(X, np.r_[np.log1p(b), nan], np.r_[T.yr.values, Q.yr.values + 1000], [np.r_[(b >= k - 1e-9) * 1.0, nan] for k in MARKS], tr, ~tr); return np.minimum.accumulate(np.column_stack(o) / 100, 1)


err = lambda P, b: np.column_stack([PR.ll((b >= k - 1e-9) * 1.0, P[:, j]) for j, k in enumerate(MARKS)])
held = lambda form, A: np.vstack([odds(form, A[A.yr != c], A[A.yr == c]) for c in sorted(A.yr.unique())])      # rows are in class order
pts = lambda P: P @ np.r_[MARKS[0], np.diff(MARKS)]


def one(job):
    """class c by the form that did best on the other twelve, each of them held out in turn. (new odds, every form's odds, the pick)"""
    c, A, forms = job; T, Q = A[A.yr != c].reset_index(drop=True), A[A.yr == c]; e = {f: err(held(f, T), T.best_two.values).mean() for f in forms}; p = min(forms, key=e.get); al = {f: odds(f, T, Q) for f in forms}; return al[p], al, p
def run(A, forms=tuple(FORMS), ex=None): r = [one((c, A, forms)) for c in CL] if ex is None else ex.map(one, [(c, A, forms) for c in CL], chunksize=1); return np.vstack([x[0] for x in r]), {f: np.vstack([x[1][f] for x in r]) for f in forms}, [x[2] for x in r]


def read(s, o, A, al=.025): f, y = A.best_two.values, A.yr.values; return PR.gap(PR.pairs(s, f, y), PR.pairs(o, f, y), al)
def eread(P, B, A): e = err(P, A.best_two.values) - err(B, A.best_two.values); g = np.random.default_rng(13).integers(0, 13, (20000, 13)); n = A.groupby("yr").size().values; q = lambda v: (lambda a: (v.mean(), *np.quantile(a[g].sum(1) / n[g].sum(1), [.05, .95])))(pd.Series(v).groupby(A.yr.values).sum().values); return q(e.mean(1)), q(e[:, H])
def verdict(P, B, A): a, d, (s, h) = read(pts(P), B[:, H], A), read(pts(P), -A.pick.values, A), eread(P, B, A); return a, d, s, h, {"1 more pairs right than the tab's receiver odds, 95% range above 0": a[1] > 0, "2 at least level with draft order (point difference 0 or better)": d[0] >= 0, "3 error over six marks no higher than the tab's": s[0] <= 0, "4 error at 14+ no higher": h[0] <= 0}
f3 = lambda x: f"{x[0]:+.2%} [95% {x[1]:+.2%}, {x[2]:+.2%}], better in {x[3]} of 13"
def made(job): w, sd, A = job; r = np.random.default_rng(700 + sd); A = A.assign(prod=A.best_two * (w > 0) + r.normal(size=len(A)) * (w or 1)); P = held("yards", A); return read(pts(P), -A.pick.values, A)[0]
def deal(job): sd, A = job; r = np.random.default_rng(sd); A = A.copy(); g = A.index.values.copy(); [g.__setitem__(A.yr.values == c, r.permutation(g[A.yr.values == c])) for c in CL]; V = ["ed", "e3", "prod", "mates", "wt", "eb"]; A[V] = A.loc[g, V].values; return {f: read(pts(held(f, A)), -A.pick.values, A)[0] for f in FORMS if f not in ("tab", "draft")}


def claim(A):
    """how 'better than draft capital' looks by the usual yardstick: one correlation over all players"""
    say("\n## The usual yardstick: correlation with the best two of Years 1-3, all classes thrown together"); b = A.best_two.values; c = lambda v: np.corrcoef(np.asarray(v, float), b)[0, 1]; say(f"  WR: pick number {c(-A.pick):.3f}; log of the pick {c(-A.lp):.3f}")
    for f in FORMS: say(f"    {f:11s} having seen the players {c(pts(odds(f, A, A))):.3f}, held out {c(pts(held(f, A))):.3f}")
    T = PR.frame()
    for p in ("RB", "TE", "QB"):
        t = T[T.pos == p]; k = lambda v: np.corrcoef(np.asarray(v, float), t.best_two)[0, 1]; B = LV.frame(p)[0]; B = B[B.yr.between(2011, 2023)].reset_index(drop=True); s = LV.odds(p, B, B, "two", [LV.SPEC[p]["second"], LV.SPEC[p]["head"], LV.SPEC[p]["top"]]).sum(1); say(f"  {p}: pick number {k(-t.pick):.3f}; log of the pick {k(-np.log(t.pick)):.3f}; Prospects 2.0 (its three marks added) having seen them {np.corrcoef(s, B.best_two)[0, 1]:.3f}, held out {k(t.p_head + t.p_second + t.p_top):.3f}")


def main():
    A = frame(); say(f"# Prospects 2.0 at receiver; {MODE}; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; {len(A)} drafted receivers, classes 2011-2023 (13), each held out; graded on the best two of Years 1-3 averaged; hits at 14+: {int((A.best_two >= 14 - 1e-9).sum())}"); B = held("tab", A); ex = mp.get_context("fork").Pool(6)
    if MODE == "check":
        t = PR.frame(); t = t[t.pos == "WR"].sort_values(["yr", "pick"], kind="stable"); g = np.abs(100 * B[:, [1, H, 3]] - t[["p_second", "p_head", "p_top"]].values).max(); say(f"the tab's odds rebuilt: largest gap {g:.4f} points"); assert g < .01
        for c in ("ed", "e3", "eb", "prod", "mates", "wt"): v = A[c]; say(f"  {c}: known {v.notna().mean():.0%}, average {v.mean():.2f}, sd {v.std():.2f}, with log pick {v.corr(A.lp):+.2f}" + (f"; school matched for {A.found.mean():.0%}" if c == "mates" else ""))
        J = [(w, s, A) for w in (0, 6, 12, 20) for s in range(20)]; r = ex.map(made, J)
        for i, w in enumerate((0, 6, 12, 20)): v = r[20 * i:20 * i + 20]; say(f"  a made-up college number, {'noise' if not w else f'his real future + noise {w}'}: {np.mean(v):+.2%} pairs against draft order on average, above 0 in {sum(x > 0 for x in v)} of 20")
        open(os.path.join(HERE, "out", "check.txt"), "w").write("\n".join(L) + "\n"); return
    out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "it has been run: one run only"; claim(A); P, al, pick = run(A, ex=ex); a, d, s, h, v = verdict(P, B, A)
    say("\n## The test\n  form picked inside the other twelve classes: " + ", ".join(f"{f} {pick.count(f)}" for f in FORMS if f in pick)); say(f"  pairs right: against the tab's receiver odds {f3(a)}; against draft order {f3(d)}"); say(f"  error over six marks against the tab's {s[0]:+.4f} [90% {s[1]:+.4f}, {s[2]:+.4f}]; at 14+ {h[0]:+.4f} [{h[1]:+.4f}, {h[2]:+.4f}]"); [say(f"  rule {n}: {'holds' if o else 'FAILS'}") for n, o in v.items()]; say("  => " + ("PASSES" if all(v.values()) else "DOES NOT PASS"))
    D = ex.map(deal, [(i, A) for i in range(DEALS)]); say("\nEach form alone, no verdict: pairs against draft order / against the tab / error over six marks and at 14+ against the tab / hits in its best 18 and 52")
    for f in FORMS:
        q = al[f]; x, y = read(pts(q), -A.pick.values, A), read(pts(q), B[:, H], A); m, n = eread(q, B, A); o = np.argsort(-pts(q), kind="stable"); hit = A.best_two.values[o] >= 14 - 1e-9; k = f" ; dealt-out college numbers do as well {np.mean([z[f] >= x[0] for z in D]):.0%} of the time" if f in D[0] else ""; say(f"  {f:11s} {f3(x)} / {y[0]:+.2%} / {m[0]:+.4f}, {n[0]:+.4f} / {int(hit[:18].sum())}, {int(hit[:52].sum())}{k}")
    o = pd.DataFrame(dict(A[["yr", "n", "pick", "best_two"]])); o["tab"], o["new"] = 100 * B[:, H], 100 * P[:, H]; [o.__setitem__(f, 100 * al[f][:, H]) for f in FORMS if f != "tab"]; o.round(3).to_csv(os.path.join(HERE, "out", "order.csv"), index=False); open(out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main() if MODE in ("check", "score") else sys.exit(__doc__)
