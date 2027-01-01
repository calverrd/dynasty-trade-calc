#!/usr/bin/env python3
"""The six January ideas the first lab (../p2_refine) left unscored, against the Prospects 2.0 tab's model. PLAN.md (filed with this file, before any of
them was scored) says what each one is and what passes.

    python3 inputs.py [--work DIR]             # first: builds out/inputs_WR.csv and out/inputs_QB.csv from the public college files; reads no result
    python3 lab.py --selftest [--work DIR]     # the grader on scrambled results and a planted input
    python3 lab.py [--work DIR] [--pos WR QB]  # the scored run; refuses unless PLAN.md, inputs.py, this file and the two inputs files are committed as they are

Everything the first lab fixed is taken from it, not written again: main's files out of git, the tab's own fit (its step 0 runs here too), the classes,
the loss, the redraws and the pass rule. New here: the six ideas' forms (`P.fit`), the luck check for the ones built from new data, and the lines the
first lab's checker asked for (2005-2010 without the best three, the range over every look of both labs).
"""
import argparse, json, os, subprocess, sys, tempfile, time, warnings
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "p2_refine"))
import lab as B      # the first lab, unchanged
FIRST, LAST, OLD, FORWARD, DRAWS, NEED, DROP = B.FIRST, B.LAST, B.OLD, B.FORWARD, B.DRAWS, B.NEED, B.DROP
SHUFFLES = B.SHUFFLES
GRID = [.8, 1.0, .9, .7, .6]      # the frozen form's decay choices (JANUARY_SPEC.md step 1); 0.8 first, so it stays unless another is strictly better in the folds
BEFORE = {"WR": 9, "RB": 12, "TE": 12, "QB": 8}      # looks the first lab spent at each position (its PLAN.md); the range here is divided over those plus these
IDEAS = {"WR": {"epa": ("epa",), "bo_gp": ("bo_gp",), "pvr": ("pvr",)}, "RB": {"no_nf": ("no_nf",), "rounds": ("rounds",)}, "TE": {"pool": ("pool",)}, "QB": {"sack": ("add", ["sk", "sk_miss"]), "pool": ("pool",)}}
LUCK = ("epa", "bo_gp", "pvr", "add")      # forms built from an input that can be moved between players: these get the luck check. The others get the first lab's stand-in
C = {"WR": .2, "RB": .3, "TE": .3, "QB": .3}      # each model's own penalty (live_on_b2s.py); the pooled slope uses nothing else
SELF = False


def newton(X, y, c, m0):
    """L2 logistic with the penalty centred on m0 instead of 0: minimise sum(log loss) + sum((w - m0)^2) / (2c), intercept free. With m0 = 0 it is the tab's own fit"""
    A = np.column_stack([np.ones(len(X)), X]); prior = np.r_[0.0, m0]; R = np.eye(A.shape[1]) / c; R[0, 0] = 0; w = prior.copy(); w[0] = np.log((y.sum() + .5) / (len(y) - y.sum() + .5))
    def f(w): m = A @ w; return float((np.logaddexp(0, m) - y * m).sum() + .5 * (w - prior) @ R @ (w - prior))
    for _ in range(200):
        q = 1 / (1 + np.exp(-A @ w)); g = A.T @ (q - y) + R @ (w - prior); step = np.linalg.solve((A * (q * (1 - q))[:, None]).T @ A + R, g); t, f0 = 1.0, f(w)
        while f(w - t * step) > f0 + 1e-12 and t > 1e-8: t /= 2
        w = w - t * step
        if np.abs(t * step).max() < 1e-10: break
    return w


class P(B.Pos):
    def __init__(s, pos, L, root, dp):
        B.SELF = SELF; super().__init__(pos, L, root, dp); plant = s.E.get("plant"); s.ideas = dict(IDEAS[pos]); s.E = {}; s._decay = {}; s.others = None; key = s.D[["yr", "pick"]].astype({"yr": int, "pick": float})
        if pos in ("WR", "QB"):
            I = pd.read_csv(os.path.join(HERE, "out", f"inputs_{pos}.csv")).astype({"yr": int, "pick": float}); I = key.merge(I, on=["yr", "pick"], how="left", validate="1:1"); assert (I.name.values == s.D.name.values).all(), (pos, "the inputs file isn't the frame's players")
        if pos == "WR": assert np.allclose(I.eb.values, s.X[:, 2], equal_nan=True), "the inputs file's flag isn't the tab's"; s.E = dict(epa_pct=I.epa_pct.values, epa_cy=I.epa_cy.values, eb_gp=I.eb_gp.values, lpr=s.lp.copy()); s.rank = np.log(np.exp(s.X[:, 0]) - 2)      # 2005-2010 have no flag in the tab's frame (its fit fills the middle value); they stay that way
        if pos == "QB": s.E = dict(sk=I.sk_pct.values, sk_miss=I.sk_miss.values)
        s.E = {k: np.asarray(v, float) for k, v in s.E.items()}
        if SELF: s.E["plant"] = plant; s.ideas["plant"] = ("add", ["plant"])

    def decay(s, tr, E):
        """the decay, chosen on the training classes alone: each of them held out in turn, every mark"""
        key = tr.tobytes() if E is s.E else None
        if key is None or key not in s._decay:
            cls = np.unique(s.yr[tr]); miss = np.isnan(E["epa_pct"]) * 1.0
            def inner(d): e = dict(_e=E["epa_pct"] * d ** (E["epa_cy"] - 1), _m=miss); return sum(s.all_loss(B.Pos.fit(s, ("add", ["_e", "_m"]), tr & (s.yr != c), tr & (s.yr == c), s.ALL, e), tr & (s.yr == c)).sum() for c in cls)
            got = min(GRID, key=inner)
            if key is None: return got
            s._decay[key] = got
        return s._decay[key]

    def swap(s, X, tr, te, marks):
        keep = s.X; s.X = X
        try: return B.Pos.fit(s, ("add", []), tr, te, marks)
        finally: s.X = keep

    def fit(s, spec, tr, te, marks, E=None):
        kind, E = spec[0], s.E if E is None else E
        if kind == "epa": d = s.decay(tr, E); return B.Pos.fit(s, ("add", ["_e", "_m"]), tr, te, marks, dict(_e=E["epa_pct"] * d ** (E["epa_cy"] - 1), _m=np.isnan(E["epa_pct"]) * 1.0))      # the frozen input and its missing flag
        if kind == "bo_gp": X = s.X.copy(); X[:, 2] = E["eb_gp"]; return s.swap(X, tr, te, marks)      # the breakout flag from games played, in place of the tab's
        if kind == "pvr": a, b = np.polyfit(s.rank[tr], E["lpr"][tr], 1); return B.Pos.fit(s, ("add", ["_r"]), tr, te, marks, dict(_r=E["lpr"] - (a * s.rank + b)))      # log pick minus the usual log pick at his rank, the line fit on the training classes
        if kind == "no_nf": return s.swap(s.X[:, :2].copy(), tr, te, marks)      # RB without the Day 3 no-forty flag
        if kind == "rounds": return s.swap(np.column_stack([s.X[:, :2], s.band == 2, s.band == 3]).astype(float), tr, te, marks)      # the flag replaced by round bands
        if kind == "pool": return s.pooled(tr, te, marks)
        return B.Pos.fit(s, spec, tr, te, marks, E)

    def slope(s, rows, k):
        """this position's own log-pick slope at mark k, in its model's own scaled units (WR: log pick in place of rank; RB: a logistic on the tab's three inputs)"""
        y = (s.best[rows] >= k - 1e-9) * 1.0
        if y.sum() == 0 or y.sum() == len(y): return None
        X = s.X[rows].copy(); X[:, 0] = s.lp[rows]; c = [i for i in range(X.shape[1]) if not (s.pos == "TE" and k <= 12 and i == 2)]; z = s.RT.zfit(X[:, c]); return newton(s.RT.zapp(X[:, c], z), y, C[s.pos], np.zeros(len(c)))[1]

    def pooled(s, tr, te, marks, flat=False):
        """the tab's fit with the log-pick penalty centred on the four positions' average slope at the same number of steps from each one's head mark"""
        cls, b, out = np.unique(s.yr[tr]), s.best[tr], []
        for k in marks:
            y = (b >= k - 1e-9) * 1.0; c = [i for i in range(s.X.shape[1]) if not (s.pos == "TE" and k <= 12 and i == 2)]
            if y.sum() == 0: out.append(np.full(int(te.sum()), .5 / (len(y) + 1))); continue
            sl = [] if flat else [v for v in (o.slope(o.new & np.isin(o.yr, cls), o.head + k - s.head) for o in s.others.values()) if v is not None]
            z = s.RT.zfit(s.X[tr][:, c]); m0 = np.zeros(len(c)); m0[0] = np.mean(sl) if sl else 0.0; w = newton(s.RT.zapp(s.X[tr][:, c], z), y, C[s.pos], m0); out.append(1 / (1 + np.exp(-(w[0] + s.RT.zapp(s.X[te][:, c], z) @ w[1:]))))
        return np.minimum.accumulate(np.column_stack(out), 1)

    def shuffled(s, seeds):
        """the luck check: this position's new inputs moved together between players of one class and round band; the best gain of its list on each shuffle"""
        base = s.quick(("add", []), None); specs = [v for v in s.ideas.values() if v[0] in LUCK]; out = []
        for seed in seeds:
            r = np.random.default_rng(200000 + seed); p = np.arange(s.n)
            for c in np.unique(s.yr[s.new]):
                for b in (1, 2, 3): i = np.where((s.yr == c) & (s.band == b))[0]; p[i] = r.permutation(i)
            out.append(min(s.quick(v, {k: e[p] for k, e in s.E.items()}) - base for v in specs))
        return out


def seam(s, say):
    """a record flagged missing by inputs.py must be handled, not crash or pass through as a value: blank one player's input and see his odds move and stay finite"""
    for name, spec, cols in (("epa", ("epa",), ["epa_pct", "epa_cy"]), ("sack", ("add", ["sk", "sk_miss"]), ["sk"])):
        if name not in s.ideas: continue
        i = int(np.where(s.new & np.isfinite(s.E[cols[0]]))[0][0]); te = s.yr == s.yr[i]; tr = s.new & ~te; a = s.fit(spec, tr, te, s.TAB); E = {k: v.copy() for k, v in s.E.items()}
        for c in cols: E[c][i] = np.nan
        if "sk_miss" in E: E["sk_miss"][i] = 1.0
        b = s.fit(spec, tr, te, s.TAB, E); j = int(np.where(te)[0].tolist().index(i)); assert np.isfinite(b).all() and abs(a[j, 1] - b[j, 1]) > 1e-9, (s.pos, name, "a blanked input changed nothing")
        say(f"missing-input check, {name}: {s.D.name.values[i]} with his input blanked goes from {100 * a[j, 1]:.1f}% to {100 * b[j, 1]:.1f}% at the head mark; every odds stays a number")


def position(pos, S, say, work, jobs):
    s = S[pos]; new, old, yr = s.new, ~s.new, s.yr[s.new]; y = s.best >= s.head - 1e-9; K = int(y[new].sum()); k = BEFORE[pos] + len(IDEAS[pos]); every = sum(BEFORE.values()) + sum(len(v) for v in IDEAS.values()); G0 = s.grade(("add", []))
    say(f"\n==== {pos}: classes {FIRST}-{LAST}, {int(new.sum())} players, {K} at {s.head}+; {OLD[0]}-{OLD[1]}, {int(old.sum())} players, {int(y[old].sum())} at {s.head}+ ====")
    say(f"step 0: this file's fit against live_on_b2s.py's, largest gap {s.gap:.1e}; the tab's error at {s.head}+ {s.err0:.4f} (its file: {B.TAB_ERR[pos]:.4f})" + ("   [results scrambled after this line]" if SELF else ""))
    top = lambda p: int(y[new][np.argsort(-p[new], kind="stable")[:K]].sum())
    say(f"the tab's model: all marks {np.nanmean(G0['all'][new]):.4f}, forward {np.nanmean(G0['wf_all'][s.yr >= FORWARD]):.4f}, {OLD[0]}-{OLD[1]} {np.nanmean(G0['old_all'][old]):.4f} (head {np.nanmean(G0['old_head'][old]):.4f}); AUC {roc_auc_score(y[new], G0['p'][new]):.3f}; {top(G0['p'])} hits in its first {K} names")
    if s.E: say("inputs on file, 2011-23 / 2005-10: " + ", ".join(f"{c} {100 * np.isfinite(e[new]).mean():.0f}% / {100 * np.isfinite(e[old]).mean():.0f}%" for c, e in s.E.items() if c not in ("plant", "lpr", "sk_miss")))
    if pos == "WR": dif = ~np.isclose(s.E['eb_gp'], s.X[:, 2], equal_nan=True); say(f"  breakout from games played differs from the tab's flag for {int(dif[new].sum())} receivers of {FIRST}-{LAST} and {int(dif[old].sum())} of {OLD[0]}-{OLD[1]} (the tab's frame has no breakout flag for {OLD[0]}-{OLD[1]}: {int(np.isnan(s.X[old][:, 2]).sum())} of {int(old.sum())} blank, filled at the middle by its fit)"); assert all(np.nanmax(np.abs(s.E["epa_pct"] * a ** (s.E["epa_cy"] - 1) - s.E["epa_pct"] * b ** (s.E["epa_cy"] - 1))) > 1e-6 for a, b in zip(GRID, GRID[1:])), "two decay choices give the same input"
    if "pool" in s.ideas: g = float(np.abs(s.pooled(new & (s.yr != LAST), s.yr == LAST, s.TAB, flat=True) - B.Pos.fit(s, ("add", []), new & (s.yr != LAST), s.yr == LAST, s.TAB)).max()); assert g < 2e-3, (pos, "the pooled fit with no pull isn't the tab's fit", g); say(f"pooled-slope solver with no pull against the tab's own fit, class {LAST} held out: largest gap in odds {g:.1e}")
    seam(s, say); luck = [n for n, v in s.ideas.items() if v[0] in LUCK]; procs = []; t0 = time.time()
    if luck: procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--work", work, "--worker", pos, ",".join(map(str, c))] + (["--selftest"] if SELF else []), stdout=subprocess.PIPE, text=True) for c in (list(range(a, SHUFFLES, jobs)) for a in range(jobs)) if c]
    R = {}; odds = pd.DataFrame(dict(pos=pos, yr=s.yr, pick=s.D.pick.values, name=s.D.name.values, **({"scrambled_result": s.best} if SELF else {}), tab=G0["p"]))[new]
    for n, spec in s.ideas.items():
        G = s.grade(spec); d, dh, do, doh = (G["all"] - G0["all"])[new], (G["head"] - G0["head"])[new], (G["old_all"] - G0["old_all"])[old], (G["old_head"] - G0["old_head"])[old]; moved = float(np.nanmax(np.abs(G["all"] - G0["all"])[new]))
        if moved < 1e-9: raise SystemExit(f"{pos} {n}: changes no player's odds; the test can't run")
        a, b, won = B.boot(d, yr, .10 / k); _, b_all, _ = B.boot(d, yr, .10 / every); f = s.yr >= FORWARD; odds[n] = G["p"][new]; cls = np.array([d[yr == c].mean() for c in np.unique(yr)]); se = cls.std(ddof=1) / np.sqrt(len(cls))
        R[n] = dict(spec=spec, all=float(d.mean()), lo=a, hi=b, hi_every=b_all, head=float(dh.mean()), won=won, wf=float((G["wf_all"] - G0["wf_all"])[f].mean()), no3=float(np.sort(d)[DROP:].mean()), old=float(do.mean()), old_head=float(doh.mean()), old_no3=float(np.sort(do)[DROP:].mean()), old_head_no3=float(np.sort(doh)[DROP:].mean()),
                    old_won=int(sum(do[s.yr[old] == c].sum() < 0 for c in np.unique(s.yr[old]))), old_moved=float(np.abs(do).max()), r13=float(d[s.band[new] < 3].mean()), auc=float(roc_auc_score(y[new], G["p"][new])), top=top(G["p"]), moved=moved, n_moved=int((np.abs(G["p"] - G0["p"])[new] > 1e-9).sum()), best3=[str(x) for x in s.D.name.values[new][np.argsort(d)[:DROP]]])
        if spec[0] == "epa": R[n]["decay"] = {str(g): int(sum(s._decay[(new & (s.yr != c)).tobytes()] == g for c in range(FIRST, LAST + 1))) for g in GRID}
    bests = np.array(sum((json.loads(p.communicate()[0]) for p in procs), [])) if procs else np.array([]); assert not procs or (len(bests) == SHUFFLES and all(p.returncode == 0 for p in procs)), (pos, "a shuffle worker failed")
    if procs: say(f"luck check ({', '.join(luck)}): {SHUFFLES} shuffles, the list's best gain on each: median {np.median(bests):+.4f}, the 5% mark {np.quantile(bests, .05):+.4f} ({time.time() - t0:.0f}s)")
    say(f"looks at this position: {BEFORE[pos]} in the first lab + {len(IDEAS[pos])} here = {k}; ranges are 90% divided over them ({100 * (1 - .10 / k):.2f}% each). A difference is new minus the tab's; below 0 is better.")
    say(f"{'idea':8s} {'all marks':>9s}  {'range':>18s}  {'head':>7s} {'classes':>7s} {'forward':>8s} {'no best 3':>9s} {'05-10':>7s} {'05-10 head':>10s} {'luck':>6s} {'Rds 1-3':>8s} {'AUC':>5s} {'top':>4s} {'moved':>5s}  tests 1-7   verdict")
    for n, r in R.items():
        kind = r.pop("spec")[0]; p = float((bests <= r["all"]).mean()) if kind in LUCK else None; r["luck"] = p; r["no_old"] = bool(r["old_moved"] < 1e-9 or (kind in LUCK and kind != "pvr" and np.isfinite(s.E["plant" if n == "plant" else {"epa": "epa_pct", "bo_gp": "eb_gp", "add": "sk"}[kind]][old]).mean() < .5))
        t = [r["hi"] < 0, r["head"] <= 0, r["won"] >= NEED, r["wf"] <= 0, r["no3"] <= 0, r["old"] <= 0 or r["no_old"], (p <= .05) if p is not None else (r["old"] < 0 and r["old_head"] < 0)]; r["tests"], r["pass"] = [bool(x) for x in t], bool(all(t))
        say(f"{n:8s} {r['all']:+9.4f}  [{r['lo']:+.4f}, {r['hi']:+.4f}]  {r['head']:+7.4f} {r['won']:>4d}/13 {r['wf']:+8.4f} {r['no3']:+9.4f} {r['old']:+7.4f} {r['old_head']:+10.4f} {('  n/a' if p is None else f'{p:6.3f}')} {r['r13']:+8.4f} {r['auc']:5.3f} {r['top']:>4d} {r['n_moved']:>5d}  {''.join('Y' if x else 'n' for x in t)}     {'PASS' if r['pass'] else 'no'}{'   (under half of 2005-10 on file, or none: test 6 not run)' if r['no_old'] else ''}")
    for n, r in R.items(): say(f"  {n}: top of the range over all {every} looks of both labs {r['hi_every']:+.4f}; {OLD[0]}-{OLD[1]} without its best three {r['old_no3']:+.4f} all marks, {r['old_head_no3']:+.4f} head; lower in {r['old_won']} of 6 of those classes; helps most ({FIRST}-{LAST}): {', '.join(r['best3'])}" + (f"; decay picked in the 13 folds: {r['decay']}" if "decay" in r else ""))
    return odds.round(5), dict(n=int(new.sum()), hits=K, err0=s.err0, all0=float(np.nanmean(G0["all"][new])), auc0=float(roc_auc_score(y[new], G0["p"][new])), top0=top(G0["p"]), k=k, shuffle_5pct=float(np.quantile(bests, .05)) if procs else None, ideas=R)


def main():
    global SELF, SHUFFLES
    a = argparse.ArgumentParser(); a.add_argument("--selftest", action="store_true"); a.add_argument("--work", default=os.path.join(tempfile.gettempdir(), "p2_refine")); a.add_argument("--pos", nargs="*", default=list(IDEAS)); a.add_argument("--worker", nargs=2); a.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1)); a = a.parse_args()
    SELF = a.selftest; os.makedirs(a.work, exist_ok=True); L, root, dp, h = B.load(a.work)
    if a.worker: print(json.dumps(P(a.worker[0], L, root, dp).shuffled([int(x) for x in a.worker[1].split(",")]))); return
    files = [os.path.join(HERE, f) for f in ("PLAN.md", "lab.py", "inputs.py", "out/inputs_WR.csv", "out/inputs_QB.csv", "out/inputs.txt")]
    if SELF: SHUFFLES = 40
    else: assert not B.git("status", "--porcelain", "--", *files) and all(B.git("ls-files", "--", f) for f in files), "PLAN.md, lab.py, inputs.py and the inputs files must be committed as they are before the scored run"
    lines = []; say = lambda x="": (print(x, flush=True), lines.append(x))
    say(f"p2_more/lab.py{' --selftest (results scrambled within each class; no real score below step 0)' if SELF else ''}. Started {time.strftime('%Y-%m-%d %H:%M %Z')}")
    say(f"plan sha256 {B.sha(files[0])[:16]}, last changed in {B.git('log', '-1', '--format=%h', '--', files[0]) or 'not committed yet'}; inputs sha256 WR {B.sha(files[3])[:16]}, QB {B.sha(files[4])[:16]}; main read at {B.MAIN[:10]}")
    say(f"window: classes {FIRST}-{LAST} ({LAST - FIRST + 1} classes) train and are graded, each held out; forward in time from {FORWARD}; {OLD[0]}-{OLD[1]} are a check; no 2024-2026 result is read")
    S = {p: P(p, L, root, dp) for p in IDEAS}      # all four, for the pooled slope
    for s in S.values(): s.others = S
    got = {p: position(p, S, say, a.work, a.jobs) for p in a.pos}; out = {p: v[1] for p, v in got.items()}
    if SELF:
        real = [(p, n) for p in out for n, r in out[p]["ideas"].items() if n != "plant" and r["pass"]]; total = sum(len(out[p]["ideas"]) - 1 for p in out)
        say(f"\nselftest, scrambled results: {len(real)} of {total} ideas pass ({', '.join(f'{p} {n}' for p, n in real) or 'none'}); expected 0 or close to it")
        for p in out: r = out[p]["ideas"]["plant"]; t = r["tests"]; assert all(t[:5]) and t[6], (p, "the planted input didn't pass tests 1-5 and 7", t); say(f"selftest, {p}: the planted input passes tests 1-5 and 7 ({r['all']:+.4f}, luck {r['luck']:.3f})")
    else: say("\npasses: " + (", ".join(f"{p} {n}" for p in out for n, r in out[p]["ideas"].items() if r["pass"]) or "none"))
    tag = "selftest" if SELF else "lab" if set(a.pos) == set(IDEAS) else "lab_" + "_".join(a.pos)
    for p, v in got.items(): v[0].to_csv(os.path.join(HERE, "out", f"{tag}_odds_{p}.csv"), index=False)      # held-out odds at the head mark, classes 2011-2023: the tab's and each idea's
    open(os.path.join(HERE, "out", tag + ".txt"), "w").write("\n".join(lines) + "\n"); json.dump(out, open(os.path.join(HERE, "out", tag + ".json"), "w"), indent=1)


if __name__ == "__main__": main()
