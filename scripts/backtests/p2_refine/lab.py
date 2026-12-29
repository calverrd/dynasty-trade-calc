#!/usr/bin/env python3
"""Can the Prospects 2.0 model be made more predictive? PLAN.md (filed with this file, before any idea was scored) says what is tested and what passes.

    python3 lab.py --selftest [--work DIR]     # the grader on scrambled results and a planted input; reads no real result beyond the tab's own error
    python3 lab.py [--work DIR] [--pos WR RB]  # the scored run; refuses unless PLAN.md and this file are committed as they are

The inputs, the live files and the live code come from `main` at the commit below, straight out of git, so the branch checked out doesn't matter. The
tab's model is fit by `live_on_b2s.py`'s own functions; an idea is that fit with something added or swapped. Classes 2011-2023 train and are graded, each
held out; 2005-2010 are a check. Nothing of 2024-2026 is read, and the run stops if such a result is in the files.
"""
import argparse, hashlib, io, json, os, re, subprocess, sys, tarfile, tempfile, time, urllib.request, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "0b3022bd5b3f02a92e8c97867c6dfb8999bac92c"      # main, Dec 27 2026: the commit the tab's files and code are read from
PATHS = ["scripts/backtests/prospects_v3", "scripts/predraft", "data/predraft-wr.json", "data/predraft-rb.json", "data/predraft-te.json", "data/predraft-qb.json", "data/predraft-b2s.json", "data/predraft_dataset.csv"]
PICKS = "https://github.com/nflverse/nflverse-data/releases/download/draft_picks/draft_picks.csv"      # public; only season, pick, position, school and name are read
FIRST, LAST, OLD, FORWARD = 2011, 2023, (2005, 2010), 2016      # every class the tab trains on; the check classes; where forward-in-time starts (PLAN.md, hand-set numbers)
DRAWS, SHUFFLES, NEED, DROP = 20000, 300, 8, 3                   # redraws of classes; shuffles for the luck check; classes of 13 an idea must win; players left out in test 5
TAB_ERR = {"WR": .2519, "RB": .2744, "TE": .2132, "QB": .3296}   # prospects_v3/live_on_b2s.txt, the tab's own error at its head mark: step 0 must print these
ADDS = {"WR": ["prod", "seasons", "tm2"], "RB": ["wyd", "td", "mates", "ed", "hs"], "TE": ["ryd", "prog", "ed", "hs"], "QB": ["starts", "cmp", "hs"]}
IDEAS = {"WR": {"prod": ("add", ["prod"]), "seasons": ("add", ["seasons"]), "tm2": ("add", ["tm2"]), "ds": ("ds",), "v3": ("v3",)},
         "RB": {"wyd": ("add", ["wyd"]), "td": ("add", ["td"]), "mates": ("add", ["mates"]), "ed": ("add", ["ed"]), "hs": ("add", ["hs"]), "ds": ("ds",), "logit": ("logit",), "v3": ("v3",)},
         "TE": {"ryd": ("add", ["ryd"]), "prog": ("add", ["prog"]), "ed": ("add", ["ed"]), "hs": ("add", ["hs"]), "ds": ("ds",), "ys_un": ("ys", "un"), "ys_cap": ("ys", "cap"), "v3": ("v3",)},
         "QB": {"starts": ("add", ["starts"]), "cmp_starts": ("add", ["cmp", "starts"]), "hs": ("add", ["hs"]), "v3": ("v3",)}}
COMBOS = ["all_in", "committee", "half_v3", "picked"]
NO_SHUFFLE = {"ds": "old", "logit": "old", "ys": "old", "v3": None, "half_v3": None, "committee": None, "picked": None}      # test 7's stand-in: lower on 2005-2010 on both measures, or none
SELF = False


def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()
def git(*a): return subprocess.check_output(["git", "-C", HERE, *a], text=True).strip()
def loss(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def lo(p): p = np.clip(p, 1e-6, 1 - 1e-6); return np.log(p / (1 - p))
def norm_school(x): return "" if pd.isna(x) else re.sub(r"[^a-z0-9]", "", re.sub(r"\bst\.?\b", "state", str(x).lower().strip()))      # the Dec 25 lab's rule
def norm_name(x): return re.sub(r"[^a-z0-9]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", str(x).lower().strip()))


def tree(work):
    """main's files at MAIN, out of git"""
    d = os.path.join(work, "main_" + MAIN[:12])
    if not os.path.exists(os.path.join(d, ".ok")):
        os.makedirs(d, exist_ok=True); tarfile.open(fileobj=io.BytesIO(subprocess.check_output(["git", "-C", git("rev-parse", "--show-toplevel"), "archive", MAIN, *PATHS]))).extractall(d); open(os.path.join(d, ".ok"), "w").close()
    return d


def picks(work):
    """the public draft list: who was drafted from which school, where. Its career columns (games, yards, value) are results and are never read"""
    f = os.path.join(work, "draft_picks.csv")
    if not os.path.exists(f): urllib.request.urlretrieve(PICKS, f)
    d = pd.read_csv(f, usecols=["season", "pick", "position", "college", "pfr_player_name"]); d = d[d.season.between(1995, LAST) & d.college.notna()].copy()
    d["school"], d["who"], d["dc"] = d.college.map(norm_school), d.pfr_player_name.map(norm_name), np.exp(-(d.pick.astype(float) - 1) / 60); return d, sha(f)


def capital(D, dp, pos, a, b):
    """log(0.1 + draft capital of his school's players at `pos` drafted from `a` to `b` years after his own draft year, himself left out). Not matched to a school = missing"""
    by = {k: g for k, g in dp[dp.position == pos].groupby("school")}; known = set(dp.school); out = []
    for yr, pk, nm, c1, c2 in zip(D.yr.astype(int), D.pick.astype(float), D.name.map(norm_name), D.college.map(norm_school), D.last_college.map(norm_school)):
        k = c1 or c2
        if k not in known: out.append(np.nan); continue
        g = by.get(k); out.append(np.log(.1) if g is None else np.log(.1 + g.dc[g.season.between(yr + a, yr + b) & ~((g.season == yr) & ((g.pick == pk) | (g.who == nm)))].sum()))
    return np.array(out)


class Pos:
    def __init__(s, pos, L, root, dp):
        s.pos, s.L, s.RT = pos, L, L.RT; S = L.SPEC[pos]; s.head = S["head"]; s.TAB = [S["second"], S["head"], S["top"]]; s.ALL = list(L.W.MARKS if pos == "WR" else L.PM.SPEC[pos]["marks"])
        D, _ = L.frame(pos); D = D[D.yr <= LAST + 3]; res = [c for c in D if c in ("best_two", "best_any", "best_any_year", "best_one")]
        assert D.loc[D.yr > LAST, res].isna().all().all(), (pos, "a 2024-2026 result is in the files: stop")
        D = D[D.yr.between(OLD[0], LAST)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); assert not D.duplicated(["yr", "pick"]).any() and D.best_two.notna().all() and D.rd.notna().all(), pos
        s.D, s.yr, s.best, s.X, s.n = D, D.yr.values.astype(int), D.best_two.values.astype(float), np.stack(D.X.values).astype(float), len(D); s.new = s.yr >= FIRST; s.band = np.where(D.rd.values == 1, 1, np.where(D.rd.values <= 3, 2, 3))
        s.lp, s.sq = np.log(D.pick.values.astype(float)), np.sqrt(D.pick.values.astype(float)); s.lr = np.log(D["rank"].values.astype(float) + 2)
        V = L.W.on(L.W.load(os.path.join(root, "scripts", "backtests", "prospects_v3", "wr_inputs.csv")), "two") if pos == "WR" else L.PM.on(L.PM.load(pos), "two")
        s.V = D[["yr", "pick"]].merge(V, on=["yr", "pick"], how="left", validate="1:1"); assert len(s.V) == s.n and np.allclose(s.V.best.values, s.best); s.v3f = L.W.v3 if pos == "WR" else L.PM.new(L.PM.SPEC[pos])
        live = pd.read_csv(os.path.join(root, "data", "predraft_dataset.csv")); live = live[(live.pos == pos) & live.pick.notna()][["yr", "pick", "early_declare", "teammate_dc"]].astype({"pick": float}).drop_duplicates(["yr", "pick"])
        J = D[["yr", "pick"]].astype({"pick": float}).merge(live, on=["yr", "pick"], how="left")
        if pos == "WR": E = dict(prod=D.production, seasons=D.seasons, tm2=capital(D, dp, "WR", -1, 0))
        if pos == "RB": E = dict(wyd=D.wyd_car, td=D.td_pg, mates=J.teammate_dc, ed=J.early_declare, hs=D.log_hs)
        if pos == "TE": E = dict(ryd=D.ryd_adj, prog=capital(D, dp, "TE", -10, -1), ed=J.early_declare, hs=D.log_hs); s.share = D.share.values.astype(float)
        if pos == "QB":      # completion rate against the three classes before his; under 15 earlier quarterbacks it is left missing (PLAN.md)
            I = pd.read_csv(os.path.join(root, "scripts", "backtests", "prospects_v3", "qb_inputs.csv")); I = I[I.yr <= LAST]; z = {}
            for y in sorted(I.yr.unique()):
                h = I.cmp_final[(I.yr >= y - 3) & (I.yr < y)].dropna()
                if len(h) >= 15 and h.std() > 1e-9: z.update({(y, float(p)): (c - h.mean()) / h.std() for p, c in zip(I.pick[I.yr == y], I.cmp_final[I.yr == y])})
            E = dict(starts=D.log_starts, cmp=np.array([z.get((int(y), float(p)), np.nan) for y, p in zip(D.yr, D.pick)]), hs=D.log_hs)
        s.E = {k: np.asarray(v, float) for k, v in E.items()}; s.adds = list(ADDS[pos]); s.ideas = dict(IDEAS[pos]); s._picked = {}; s.zero()
        if SELF:      # the grader's own test: results scrambled within each class, and one input planted from them
            r = np.random.default_rng(7); p = np.arange(s.n)
            for c in np.unique(s.yr): i = np.where(s.yr == c)[0]; p[i] = r.permutation(i)
            s.best = s.best[p]; s.V["best"] = s.best; s.D["best_two"] = s.best; s.E["plant"] = s.best + r.normal(0, 3, s.n); s.ideas["plant"] = ("add", ["plant"])

    def zero(s):
        """step 0: with nothing added this file's fit is live_on_b2s.py's, player for player, and its error is the tab's"""
        ref = np.vstack([s.L.odds(s.pos, s.D[s.new & (s.yr != c)], s.D[s.yr == c], "two", s.TAB) for c in range(FIRST, LAST + 1)]); mine = s.held(("add", []), s.TAB)[s.new]
        s.gap = float(np.abs(ref - mine).max()); s.err0 = float(loss(s.best[s.new] >= s.head - 1e-9, mine[:, 1]).mean()); assert s.gap < 1e-9 and round(s.err0, 4) == TAB_ERR[s.pos], (s.pos, "step 0 failed", s.gap, s.err0)

    def fit(s, spec, tr, te, marks, E=None):
        """odds for the rows `te` at each mark, from a fit on the rows `tr`"""
        kind, E, RT = spec[0], s.E if E is None else E, s.RT; b = s.best[tr]
        if kind == "v3": return s.v3f(s.V[tr], s.V[te])[:, [s.ALL.index(k) for k in marks]]
        if kind == "half_v3": return 1 / (1 + np.exp(-(lo(s.fit(("add", []), tr, te, marks)) + lo(s.fit(("v3",), tr, te, marks))) / 2))
        if kind == "committee": return 1 / (1 + np.exp(-np.mean([lo(s.fit(("add", []), tr, te, marks))] + [lo(s.fit(v, tr, te, marks, E)) for v in IDEAS[s.pos].values() if v[0] == "add"], 0)))
        if kind == "picked": return s.fit(("add", s.pick(tr)), tr, te, marks)
        X, rule = s.X.copy(), s.pos == "TE"      # rule: the tab's TE fit leaves yard share out at 12 and below
        if kind == "ds": z = lambda v: (v - v[tr].mean()) / v[tr].std(); X[:, 0] = np.mean([z(v) for v in ((X[:, 0], s.sq) if s.pos == "WR" else (s.lp, s.lr, s.sq))], 0)
        if kind == "ys": X[:, 2] = s.share if spec[1] == "un" else X[:, 2]; rule = False
        if kind == "add": X = np.column_stack([X] + [E[c] for c in spec[1]])
        XT, XQ = X[tr], X[te]
        if s.pos == "RB" and kind != "logit":      # the tab's RB form, by the live code: ridge on log(1 + B2S), then a logistic a mark on scores held out inside the training classes
            ok = [k for k in marks if (b >= k - 1e-9).any()]; n = len(XT); t = np.arange(n + len(XQ)) < n; nan = np.full(len(XQ), np.nan)
            o, _, _, _ = RT.calibrated(np.vstack([XT, XQ]), np.r_[np.log1p(b), nan], np.r_[s.yr[tr], s.yr[te] + 1000], [np.r_[(b >= k - 1e-9) * 1.0, nan] for k in ok], t, ~t); o = dict(zip(ok, o))
            return np.minimum.accumulate(np.column_stack([o[k] / 100 if k in o else np.full(len(XQ), .5 / (n + 1)) for k in marks]), 1)
        P = []
        for k in marks:
            y = b >= k - 1e-9; c = [i for i in range(X.shape[1]) if not (rule and k <= 12 and i == 2)]
            if not y.any(): P.append(np.full(len(XQ), .5 / (len(y) + 1))); continue
            z = RT.zfit(XT[:, c]); P.append(LogisticRegression(C=.2 if s.pos == "WR" else .3, max_iter=2000).fit(RT.zapp(XT[:, c], z), y).predict_proba(RT.zapp(XQ[:, c], z))[:, 1])
        return np.minimum.accumulate(np.column_stack(P), 1)

    def pick(s, tr):
        """inputs picked on the training classes alone: add the one that most lowers their held-out error, stop when none does"""
        key = tr.tobytes()
        if key not in s._picked:
            cls = np.unique(s.yr[tr])
            def inner(cols): return sum(s.all_loss(s.fit(("add", cols), tr & (s.yr != c), tr & (s.yr == c), s.ALL), tr & (s.yr == c)).sum() for c in cls) / tr.sum()
            got, best, left = [], inner([]), list(s.adds)
            while left:
                t = {c: inner(got + [c]) for c in left}; c = min(t, key=t.get)
                if t[c] >= best - 1e-9: break
                got.append(c); left.remove(c); best = t[c]
            s._picked[key] = got
        return s._picked[key]

    def all_loss(s, P, rows): return np.column_stack([loss(s.best[rows] >= k - 1e-9, P[:, j]) for j, k in enumerate(s.ALL)]).mean(1)

    def held(s, spec, marks, E=None, forward=False):
        P = np.full((s.n, len(marks)), np.nan)
        for c in range(FORWARD if forward else FIRST, LAST + 1): te = s.yr == c; P[te] = s.fit(spec, s.new & ((s.yr < c) if forward else ~te), te, marks, E)
        return P

    def grade(s, spec):
        """per-player loss: each class held out, forward in time, and 2005-2010 from a fit on 2011-2023"""
        G = {}; y = s.best >= s.head - 1e-9; every = np.ones(s.n, bool)
        for tag, f in (("", lambda m: s.held(spec, m)), ("wf_", lambda m: s.held(spec, m, forward=True)), ("old_", lambda m: np.where(s.new[:, None], np.nan, 1.0) * np.vstack([s.fit(spec, s.new, every, m)]))):
            T, A = f(s.TAB), f(s.ALL); G[tag + "p"] = T[:, 1]; G[tag + "head"] = np.where(np.isnan(T[:, 1]), np.nan, loss(y, np.nan_to_num(T[:, 1], nan=.5))); G[tag + "all"] = np.where(np.isnan(A[:, 0]), np.nan, s.all_loss(np.nan_to_num(A, nan=.5), every))
        return G

    def quick(s, spec, E): return float(s.all_loss(s.held(spec, s.ALL, E)[s.new], s.new).mean())

    def shuffled(s, seeds):
        """the luck check: the "adds" inputs moved together between players of one class and round band; the best gain of the list on each shuffle"""
        base = s.quick(("add", []), None); specs = [v for v in s.ideas.values() if v[0] == "add"] + [("add", s.adds)]; out = []
        for seed in seeds:
            r = np.random.default_rng(100000 + seed); p = np.arange(s.n)
            for c in np.unique(s.yr[s.new]):
                for b in (1, 2, 3): i = np.where((s.yr == c) & (s.band == b))[0]; p[i] = r.permutation(i)
            out.append(min(s.quick(v, {k: e[p] for k, e in s.E.items()}) - base for v in specs))
        return out


def boot(d, yr, alpha):
    u = np.unique(yr); t, n = np.array([d[yr == c].sum() for c in u]), np.array([(yr == c).sum() for c in u]); i = np.random.default_rng(11).integers(0, len(u), (DRAWS, len(u))); m = t[i].sum(1) / n[i].sum(1)
    return float(np.quantile(m, alpha / 2)), float(np.quantile(m, 1 - alpha / 2)), int((t < 0).sum())


def load(work):
    root = tree(work); sys.path.insert(0, os.path.join(root, "scripts", "backtests", "prospects_v3")); keep, sys.argv = sys.argv, sys.argv[:1]; import live_on_b2s as L; sys.argv = keep; dp, h = picks(work); return L, root, dp, h


def position(pos, L, root, dp, say, work, jobs):
    s = Pos(pos, L, root, dp); new, old, yr = s.new, ~s.new, s.yr[s.new]; y = s.best >= s.head - 1e-9; K = int(y[new].sum()); names = list(s.ideas) + COMBOS; k = len(IDEAS[pos]) + len(COMBOS); G0 = s.grade(("add", []))
    say(f"\n==== {pos}: classes {FIRST}-{LAST}, {int(new.sum())} players, {K} at {s.head}+; {OLD[0]}-{OLD[1]}, {int(old.sum())} players, {int(y[old].sum())} at {s.head}+ ====")
    say(f"step 0: this file's fit against live_on_b2s.py's, largest gap {s.gap:.1e}; the tab's error at {s.head}+ {s.err0:.4f} (its file: {TAB_ERR[pos]:.4f})" + ("   [results scrambled after this line]" if SELF else ""))
    top = lambda p: int(y[new][np.argsort(-p[new], kind="stable")[:K]].sum())
    say(f"the tab's model: all marks {np.nanmean(G0['all'][new]):.4f}, forward {np.nanmean(G0['wf_all'][s.yr >= FORWARD]):.4f}, {OLD[0]}-{OLD[1]} {np.nanmean(G0['old_all'][old]):.4f} (head {np.nanmean(G0['old_head'][old]):.4f}); AUC {roc_auc_score(y[new], G0['p'][new]):.3f}; {top(G0['p'])} hits in its first {K} names")
    say("where its odds miss (said / did at the head mark, players):  " + "  ".join(f"{t} {100 * G0['p'][m].mean():.0f}% / {100 * y[m].mean():.0f}% ({int(m.sum())})" for t, m in (("Round 1", new & (s.band == 1)), ("Rounds 2-3", new & (s.band == 2)), ("Day 3", new & (s.band == 3)), ("2011-16", new & (s.yr <= 2016)), ("2017-23", new & (s.yr >= 2017)))))
    say("inputs on file, 2011-23 / 2005-10: " + ", ".join(f"{c} {100 * np.isfinite(e[new]).mean():.0f}% / {100 * np.isfinite(e[old]).mean():.0f}%" for c, e in s.E.items() if c != "plant"))
    t0 = time.time(); chunks = [list(range(a, SHUFFLES, jobs)) for a in range(jobs)]; procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--work", work, "--worker", pos, ",".join(map(str, c))] + (["--selftest"] if SELF else []), stdout=subprocess.PIPE, text=True) for c in chunks if c]
    R = {}; odds = pd.DataFrame(dict(pos=pos, yr=s.yr, pick=s.D.pick.values, name=s.D.name.values, **({"scrambled_result": s.best} if SELF else {}), tab=G0["p"]))[new]
    for n in names:
        spec = s.ideas[n] if n in s.ideas else ("add", s.adds) if n == "all_in" else (n,); G = s.grade(spec); d, dh = (G["all"] - G0["all"])[new], (G["head"] - G0["head"])[new]; moved = float(np.nanmax(np.abs(G["all"] - G0["all"])))
        if moved < 1e-9 and n != "picked": raise SystemExit(f"{pos} {n}: changes no player's odds; the test can't run")
        a, b, won = boot(d, yr, .10 / k); f = s.yr >= FORWARD; odds[n] = G["p"][new]
        R[n] = dict(spec=spec, all=float(d.mean()), lo=a, hi=b, head=float(dh.mean()), won=won, wf=float((G["wf_all"] - G0["wf_all"])[f].mean()), no3=float(np.sort(d)[DROP:].mean()), old=float((G["old_all"] - G0["old_all"])[old].mean()), old_head=float((G["old_head"] - G0["old_head"])[old].mean()),
                    r13=float(d[s.band[new] < 3].mean()), auc=float(roc_auc_score(y[new], G["p"][new])), top=top(G["p"]), moved=moved)
    bests = np.array(sum((json.loads(p.communicate()[0]) for p in procs), [])); assert len(bests) == SHUFFLES and all(p.returncode == 0 for p in procs), (pos, "a shuffle worker failed")
    say(f"luck check: {SHUFFLES} shuffles, the list's best gain on each: median {np.median(bests):+.4f}, the 5% mark {np.quantile(bests, .05):+.4f} ({time.time() - t0:.0f}s)")
    say(f"looks at this position: {k}; ranges are 90% divided over them ({100 * (1 - .10 / k):.2f}% each). A difference is new minus the tab's; below 0 is better.")
    say(f"{'idea':11s} {'all marks':>9s}  {'range':>18s}  {'head':>7s} {'classes':>7s} {'forward':>8s} {'no best 3':>9s} {'05-10':>7s} {'05-10 head':>10s} {'luck':>6s} {'Rds 1-3':>8s} {'AUC':>5s} {'top':>4s}  tests 1-7   verdict")
    for n, r in R.items():
        kind = r["spec"][0]; p = float((bests <= r["all"]).mean()) if kind == "add" else None; r["luck"] = p
        t = [r["hi"] < 0, r["head"] <= 0, r["won"] >= NEED, r["wf"] <= 0, r["no3"] <= 0, r["old"] <= 0, (p <= .05) if p is not None else (r["old"] < 0 and r["old_head"] < 0) if NO_SHUFFLE.get(kind) == "old" else True]
        r["no_old"] = bool(kind == "add" and n != "all_in" and any(np.isfinite(s.E[c][old]).mean() < .5 for c in r["spec"][1]))
        if r["no_old"]: t[5] = True      # the input isn't on file for 2005-2010 (the live frame starts in 2011): test 6 can't be run, so it can't veto
        if r["moved"] < 1e-9: t = [False] * 7      # `picked` chose nothing in any fold: no change is a fail, not a pass
        r["tests"], r["pass"] = [bool(x) for x in t], bool(all(t)); r["picked"] = sorted({c for v in s._picked.values() for c in v}) if n == "picked" else None
        say(f"{n:11s} {r['all']:+9.4f}  [{r['lo']:+.4f}, {r['hi']:+.4f}]  {r['head']:+7.4f} {r['won']:>4d}/13 {r['wf']:+8.4f} {r['no3']:+9.4f} {r['old']:+7.4f} {r['old_head']:+10.4f} {('  n/a' if p is None else f'{p:6.3f}')} {r['r13']:+8.4f} {r['auc']:5.3f} {r['top']:>4d}  {''.join('Y' if x else 'n' for x in t)}     {'PASS' if r['pass'] else 'no'}{'   (no 2005-10 values: test 6 not run)' if r['no_old'] else ''}")
    if R["picked"]["moved"] < 1e-9: say("picked: chose nothing in any fold")
    else: say("picked, what it chose: " + "; ".join(f"{n} in {sum(n in v for v in list(s._picked.values())[:13])} of 13 folds" for n in s.adds))
    for r in R.values(): r.pop("spec")
    return odds.round(5), dict(n=int(new.sum()), hits=K, err0=s.err0, all0=float(np.nanmean(G0["all"][new])), auc0=float(roc_auc_score(y[new], G0["p"][new])), top0=top(G0["p"]), k=k, shuffle_5pct=float(np.quantile(bests, .05)), ideas=R)


def main():
    global SELF, SHUFFLES
    a = argparse.ArgumentParser(); a.add_argument("--selftest", action="store_true"); a.add_argument("--work", default=os.path.join(tempfile.gettempdir(), "p2_refine")); a.add_argument("--pos", nargs="*", default=list(IDEAS)); a.add_argument("--worker", nargs=2); a.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1)); a = a.parse_args()
    SELF = a.selftest; os.makedirs(a.work, exist_ok=True); L, root, dp, h = load(a.work)
    if a.worker: print(json.dumps(Pos(a.worker[0], L, root, dp).shuffled([int(x) for x in a.worker[1].split(",")]))); return
    if SELF: SHUFFLES = 60
    else: assert not git("status", "--porcelain", "--", HERE + "/PLAN.md", HERE + "/lab.py"), "PLAN.md and lab.py must be committed as they are before the scored run"
    lines = []; say = lambda x="": (print(x, flush=True), lines.append(x))
    say(f"p2_refine/lab.py{' --selftest (results scrambled within each class; no real score below step 0)' if SELF else ''}. Started {time.strftime('%Y-%m-%d %H:%M %Z')}")
    say(f"plan sha256 {sha(os.path.join(HERE, 'PLAN.md'))[:16]}, last changed in {git('log', '-1', '--format=%h', '--', HERE + '/PLAN.md') or 'not committed yet'}; main read at {MAIN[:10]}; draft list sha256 {h[:16]}, drafts to {int(dp.season.max())}")
    say(f"window: classes {FIRST}-{LAST} ({LAST - FIRST + 1} classes) train and are graded, each held out; forward in time from {FORWARD}; {OLD[0]}-{OLD[1]} are a check; no 2024-2026 result is read")
    got = {p: position(p, L, root, dp, say, a.work, a.jobs) for p in a.pos}; out = {p: v[1] for p, v in got.items()}
    if SELF:
        real = [(p, n) for p in out for n, r in out[p]["ideas"].items() if n != "plant" and r["pass"]]; total = sum(len(out[p]["ideas"]) - 1 for p in out)
        say(f"\nselftest, scrambled results: {len(real)} of {total} ideas pass ({', '.join(f'{p} {n}' for p, n in real) or 'none'}); expected 0 or close to it")
        for p in out: t = out[p]["ideas"]["plant"]["tests"]; assert all(t[:5]) and t[6], (p, "the planted input didn't pass tests 1-5 and 7", t); say(f"selftest, {p}: the planted input passes tests 1-5 and 7 ({out[p]['ideas']['plant']['all']:+.4f}, luck {out[p]['ideas']['plant']['luck']:.3f})")
    else: say("\npasses: " + (", ".join(f"{p} {n}" for p in out for n, r in out[p]["ideas"].items() if r["pass"]) or "none"))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True); tag = "selftest" if SELF else "lab" if set(a.pos) == set(IDEAS) else "lab_" + "_".join(a.pos)
    for p, v in got.items(): v[0].to_csv(os.path.join(HERE, "out", f"{tag}_odds_{p}.csv"), index=False)      # held-out odds at the head mark, classes 2011-2023: the tab's and each idea's
    open(os.path.join(HERE, "out", tag + ".txt"), "w").write("\n".join(lines) + "\n"); json.dump(out, open(os.path.join(HERE, "out", tag + ".json"), "w"), indent=1)


if __name__ == "__main__": main()
