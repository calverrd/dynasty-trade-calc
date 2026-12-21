"""Prospect retest and four new angles (PLAN.md). Reads the repo, the builders' frames and downloaded public files; writes only out/.
usage: python3 lab.py REPO FRAMES_DIR DL_DIR FPECR_GZ"""
import json, os, sys, warnings
import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar
warnings.filterwarnings("ignore")
REPO, FR, DL, EC = sys.argv[1:5]
sys.path.insert(0, os.path.join(REPO, "scripts/predraft"))
from wr_model import norm, fit as wr_fit  # noqa: E402
import rbte_model as RT  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
POS = ["WR", "RB", "TE", "QB"]; MARK = dict(WR=14, RB=15, TE=12, QB=20); F0, F1 = 2011, 2023
sig = lambda z: 1 / (1 + np.exp(-z)); lgt = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
def LL(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def auc(y, p):
    a, b = p[y == 1], p[y == 0]; return float((a[:, None] > b[None]).mean() + .5 * (a[:, None] == b[None]).mean()) if len(a) and len(b) else np.nan

# ---- outcomes: season PPG by gsis id from data/stats
def seasons():
    out = {}
    for y in range(1999, 2026):
        d = json.load(open(os.path.join(REPO, f"data/stats/{y}.json"))); c = {k: i for i, k in enumerate(d["cols"])}
        for g, p in d["players"].items():
            A = np.array([[(r[c[k]] or 0) for k in ("py", "ptd", "int", "p2", "ry", "rtd", "r2", "rec", "cy", "ctd", "c2", "fl", "sttd")] for r in p["rows"] if r[0] <= (18 if y >= 2021 else 17)], float)
            if len(A) < 8: continue
            t = A.sum(0); ppr = t[0]*.04+t[1]*4-t[2]*2+2*t[3]+t[4]*.1+6*t[5]+2*t[6]+t[7]+t[8]*.1+6*t[9]+2*t[10]-2*t[11]+6*t[12]
            out.setdefault(g, {})[y] = (ppr / len(A), (ppr + .5 * t[7]) / len(A), (ppr + 2 * t[1]) / len(A))
    return out
SE = seasons(); K = dict(WR=0, RB=0, TE=1, QB=2)
def y3(g, yr, pos):
    s = SE.get(g, {}) if isinstance(g, str) else {}; v = sorted([s[y][K[pos]] for y in range(yr, yr + 3) if y in s], reverse=True) + [0., 0.]
    return float(v[0] >= MARK[pos] - 1e-9), (v[0] + v[1]) / 2

D = {}
for p in POS:
    f = pd.read_pickle(f"{FR}/frame_{p}.pkl"); f = f[f.pick.notna() & f.yr.between(F0, F1)].copy().reset_index(drop=True); f["yr"] = f.yr.astype(int); f["pos"] = p
    f["class_rank"] = f.groupby("yr").pick.rank(method="first"); f["log_pick"] = np.log(f.pick.astype(float)); f["log_rank"] = np.log(f.class_rank + 2)
    f["y"], f["b2x"] = zip(*[y3(g, y, p) for g, y in zip(f.gsis, f.yr)])
    f["ship"] = f["up"] if p != "TE" else f["safe"]
    if p == "TE": f["heavy"] = (f.wt.astype(float) - RT.TE_HEAVY).clip(lower=0)
    assert f.yr.max() <= F1; D[p] = f
COLS = dict(WR=["log_rank", "early_declare", "eb"], RB=["log_pick", "rs", "nf_d3"], TE=["log_pick", "heavy"], QB=["log_pick", "cs"])
print(f"Population: drafted, classes {F0}-{F1}; label = Years 1-3 season at the headline mark, 8+ games")
for p in POS: print(f"  {p} n {len(D[p])} hits {int(D[p].y.sum())} (shipped label {int(D[p].ship.sum())}); differ {int((D[p].y != D[p].ship).sum())}; no gsis {int(D[p].gsis.isna().sum())}")

def fitp(p, tr, te, cols, C=None):
    """The production fit for the position on training rows -> P(hit) for test rows."""
    if p == "RB":
        A = pd.concat([tr, te]); m = np.r_[np.ones(len(tr), bool), np.zeros(len(te), bool)]
        X = A[cols].astype(float).values
        o, *_ = RT.calibrated(X, A.b2s.fillna(A.b2x).astype(float).values, A.yr.values, [A.y.values.astype(float)], m, ~m); return o[0] / 100
    X, Z = tr[cols].astype(float).values, te[cols].astype(float).values; med = np.nanmedian(X, 0); X, Z = np.where(np.isnan(X), med, X), np.where(np.isnan(Z), med, Z)
    mu, sd = X.mean(0), X.std(0) + 1e-9
    return LogisticRegression(C={"WR": .2}.get(p, .3), max_iter=2000).fit((X - mu) / sd, tr.y.astype(int)).predict_proba((Z - mu) / sd)[:, 1]
def loco(p, d, cols, extra=None):
    o = np.zeros(len(d))
    for c in sorted(d.yr.unique()):
        tr = d[d.yr != c]; tr = tr if extra is None else pd.concat([extra, tr]); o[(d.yr == c).values] = fitp(p, tr, d[d.yr == c], cols)
    return o
def walk(p, d, cols, extra=None, first=2016):
    o = np.full(len(d), np.nan)
    for c in range(first, F1 + 1):
        tr = d[d.yr < c]; tr = tr if extra is None else pd.concat([extra, tr]); o[(d.yr == c).values] = fitp(p, tr, d[d.yr == c], cols)
    return o
def boot(dl, yr, B=20000, seed=11, a=.0125):
    c = np.unique(yr); S = np.array([[dl[yr == k].sum(), (yr == k).sum()] for k in c]); i = np.random.default_rng(seed).integers(0, len(c), (B, len(c))); m = S[i, 0].sum(1) / S[i, 1].sum(1); return np.quantile(m, [a, 1 - a])
def report(lab, new, base, keep=None):
    N = pd.concat([D[p].assign(n=new[p], b=base[p])[["pos", "yr", "y", "n", "b"]] for p in POS]).dropna(); N = N if keep is None else N[N.yr.isin(keep)]
    N["d"] = LL(N.y.values, N.n.values) - LL(N.y.values, N.b.values); lo, hi = boot(N.d.values, N.yr.values); by = N.groupby("yr").d.sum()
    print(f"{lab}: n {len(N)} hits {int(N.y.sum())} | log loss {LL(N.y, N.b).mean():.4f} -> {LL(N.y, N.n).mean():.4f}, diff {N.d.mean():+.4f} [97.5% {lo:+.4f}, {hi:+.4f}], better in {(by < 0).sum()} of {len(by)} classes | " + "  ".join(f"{p} {g.d.mean():+.4f} (AUC {auc(g.y.values, g.b.values):.3f}->{auc(g.y.values, g.n.values):.3f})" for p, g in N.groupby("pos")))
    return N

# ================= Part 1
print("\n== PART 1: retest of the shipped held-out odds (shipped label)")
for p in POS:
    d = json.load(open(os.path.join(REPO, f"data/predraft-{p.lower()}.json"))); S = pd.DataFrame(d["rows"], columns=d["fields"]); S = S[(S.oof == 1) & S.yr.between(F0, F1)]
    q = (S["p14"] if p == "WR" else S.ph).astype(float).values / 100; y = (S.safe if p == "TE" else S.up).astype(float).values; f = D[p].assign(y=lambda x: x.ship)
    pk = np.zeros(len(f))
    for c in f.yr.unique():
        tr, te = f[f.yr != c], f[f.yr == c]; pk[(f.yr == c).values] = LogisticRegression(C=1.).fit(tr[["log_pick"]], tr.y.astype(int)).predict_proba(te[["log_pick"]])[:, 1]
    lr = LogisticRegression(C=1e6).fit(lgt(q)[:, None], y.astype(int)); wi = [auc(y[S.yr.values == c], q[S.yr.values == c]) for c in S.yr.unique()]
    print(f"{p}: n {len(S)} hits {int(y.sum())} | log loss model {LL(y, q).mean():.4f}, pick only {LL(f.y.values, pk).mean():.4f}, base rate {LL(y, np.full(len(y), y.mean())).mean():.4f} | AUC {auc(y, q):.3f} (pick only {auc(f.y.values, pk):.3f}), inside a class {np.nanmean(wi):.3f} | slope {lr.coef_[0][0]:.2f} | said {q.mean():.1%} did {y.mean():.1%}")
    print("   tier said/did: " + "; ".join(f"{t} {q[(S.tier == t).values].mean():.0%}/{y[(S.tier == t).values].mean():.0%} (n {(S.tier == t).sum()})" for t in [x["name"] for x in d["tiers"]] if (S.tier == t).any()))
    print("   round said/did: " + "; ".join(f"{n} {q[m].mean():.0%}/{y[m].mean():.0%} (n {m.sum()}, {int(y[m].sum())} hits)" for n, m in [(f"R{r}" if r < 4 else "D3", (S.rd.values == r) if r < 4 else (S.rd.values >= 4)) for r in (1, 2, 3, 4)]))
    print("   era said/did: " + "; ".join(f"{a}-{b} {q[(S.yr.between(a, b)).values].mean():.1%}/{y[(S.yr.between(a, b)).values].mean():.1%}" for a, b in ((2011, 2014), (2015, 2018), (2019, 2023))))

# ================= incumbents on the Years 1-3 label
base = {p: loco(p, D[p], COLS[p]) for p in POS}; wbase = {p: walk(p, D[p], COLS[p]) for p in POS}
print("\n== Incumbent refit on the Years 1-3 label:", {p: (round(LL(D[p].y.values, base[p]).mean(), 4), round(auc(D[p].y.values, base[p]), 3)) for p in POS})

# offset models: logit(p) = logit(incumbent, held out) + b (x - mean by position)
def bfit(L, x, y): return minimize_scalar(lambda b: LL(y, sig(L + b * x)).sum() + .5 * b * b * 1e-3, bounds=(-6, 6), method="bounded").x
def center(tr, te): m = {p: tr.loc[tr.pos == p, "x"].mean() for p in POS}; return tr.x - tr.pos.map(m), te.x - te.pos.map(m)
def offset(xs, classes, wf=False, first=2016):
    """Held-out classes: the coefficient is fit on the other classes, whose incumbent odds exclude both their own class and the held-out one."""
    new = {p: (wbase if wf else base)[p].copy() for p in POS}; bs = []; al = pd.concat([D[p].assign(x=xs[p], i=np.arange(len(D[p])))[["pos", "yr", "y", "x", "i"]] for p in POS])
    for c in [k for k in classes if not wf or k >= first]:
        T = []
        for p in POS:
            d = D[p]; d = d[(d.yr < c) if wf else (d.yr != c)]; T.append(d.assign(x=xs[p][d.index], L=lgt(loco(p, d, COLS[p]))))
        T = pd.concat(T); T = T[T.yr.isin(classes)]; te = al[al.yr == c].copy(); a, b_ = center(T, te); b = bfit(T.L.values, a.values, T.y.values); bs.append(b)
        for p in POS:
            m = (te.pos == p).values; i = te.i.values[m]; new[p][i] = sig(lgt((wbase if wf else base)[p][i]) + b * b_.values[m])
    return new, bs

# ================= A
E = pd.read_csv(f"{DL}/espn_prospects.csv", low_memory=False); E = E[E.pos_abbr.isin(["QB", "RB", "FB", "WR", "TE"]) & (E.grade > 0)].assign(pos=lambda x: x.pos_abbr.replace("FB", "RB"), yr=lambda x: x.draft_year, nm=lambda x: x.player_name)
N = pd.read_csv(f"{DL}/ac_combine_official.csv", low_memory=False); N = N[N.position_group.isin(["QB", "RB", "FB", "WR", "TE"]) & (N.grade > 0) & (N.year >= 2011)].assign(pos=lambda x: x.position_group.replace("FB", "RB"), yr=lambda x: x.year, nm=lambda x: x.player)
def ranks(S):
    S = S.assign(k=S.nm.map(norm) + "|" + S.yr.astype(int).astype(str)).sort_values("grade", ascending=False).drop_duplicates(["k", "pos"]); S["r"] = np.log(S.groupby(["yr", "pos"]).grade.rank(ascending=False) + 2)
    return S.drop_duplicates("k").set_index("k").r
RE, RN = ranks(E), ranks(N)
def scout(d, src=("e", "n")):
    k = d.name.map(norm) + "|" + d.yr.astype(int).astype(str); M = pd.concat([k.map(RE) if "e" in src else k.map({}), k.map(RN) if "n" in src else k.map({})], axis=1).astype(float).mean(axis=1)
    return (M - np.log(d.class_rank + 2)).fillna(0.).values
if __name__ == "__main__":
    XA = {p: scout(D[p]) for p in POS}
    print("\n== A. scouts vs pick. graded share:", {p: round(float((XA[p] != 0).mean()), 2) for p in POS}, "corr(x, log pick):", {p: round(float(np.corrcoef(XA[p], D[p].log_pick)[0, 1]), 2) for p in POS})
    allc = list(range(F0, F1 + 1)); nA, bA = offset(XA, allc); print(f"  coefficient by fold {min(bA):+.2f} to {max(bA):+.2f} (negative = players scouts liked less than the pick hit less)")
    RA = report("  A held out", nA, base); wA, _ = offset(XA, allc, wf=True); report("  A walk-forward 2016-23", wA, wbase, range(2016, 2024))
    # unseen classes 2004-2010
    dp = pd.read_csv(f"{DL}/draft_picks.csv", low_memory=False); O = dp[dp.season.between(1999, 2010) & dp.position.isin(["QB", "RB", "WR", "TE", "FB", "HB"])].rename(columns=dict(season="yr", pfr_player_name="name", gsis_id="gsis"))
    O = O[~O.position.isin(["FB"])].assign(pos=lambda x: x.position.replace("HB", "RB")).reset_index(drop=True); O["class_rank"] = O.groupby(["yr", "pos"]).pick.rank(method="first"); O["log_pick"] = np.log(O.pick.astype(float)); O["log_rank"] = np.log(O.class_rank + 2)
    O["y"], O["b2x"] = zip(*[y3(g, int(y), p) for g, y, p in zip(O.gsis, O.yr, O.pos)])
    print("  older classes 1999-2010:", {p: (int((O.pos == p).sum()), int(O[O.pos == p].y.sum())) for p in POS}, "no gsis", int(O.gsis.isna().sum()))
    T, H = [], []
    for p in POS:
        d = D[p]; pc = np.zeros(len(d)); cc = ["log_rank"] if p == "WR" else ["log_pick"]; mk = lambda a, b: LogisticRegression(C=1.).fit(a[cc], a.y.astype(int)).predict_proba(b[cc])[:, 1]
        for c in d.yr.unique(): pc[(d.yr == c).values] = mk(d[d.yr != c], d[d.yr == c])
        T.append(d.assign(x=XA[p], L=lgt(pc))); h = O[(O.pos == p) & (O.yr >= 2004)]; H.append(h.assign(x=scout(h, ("e",)), L=lgt(mk(d, h))))
    T, H = pd.concat(T), pd.concat(H); a, b_ = center(T, H); b = bfit(T.L.values, a.values, T.y.values); y = H.y.values; pb, pn = sig(H.L.values), sig(H.L.values + b * b_.values); dl = LL(y, pn) - LL(y, pb); lo, hi = boot(dl, H.yr.values, a=.05)
    print(f"  A unseen classes 2004-2010 (pick-only base, b {b:+.2f} from 2011-23): n {len(H)} hits {int(y.sum())}, graded {np.mean(H.x != 0):.0%} | log loss {LL(y, pb).mean():.4f} -> {LL(y, pn).mean():.4f}, diff {dl.mean():+.4f} [90% {lo:+.4f}, {hi:+.4f}], better in {(pd.Series(dl).groupby(H.yr.values).sum() < 0).sum()} of 7 | " + " ".join(f"{p} {dl[(H.pos == p).values].mean():+.4f}" for p in POS))
    for s, n in (("e", "ESPN alone, 2011-21"), ("n", "NFL.com alone, 2011-23 less 2021")):
        cl = [c for c in allc if (c <= 2021 if s == "e" else c != 2021)]; q, bq = offset({p: scout(D[p], (s,)) for p in POS}, cl); report(f"  (check) {n}, b {np.mean(bq):+.2f}", q, base, cl)
    # ============= B
    print("\n== B. older classes for the pick curve"); nB, wB = {}, {}
    for p in POS:
        d = D[p].assign(old=0.); o = O[O.pos == p].assign(old=1., b2s=np.nan)
        for c in COLS[p]:
            if c not in ("log_rank", "log_pick"): o[c] = float(d[c].astype(float).median())
        cols = COLS[p] + ["old"]; need = list(dict.fromkeys(cols + ["y", "yr", "b2s", "b2x"])); nB[p] = loco(p, d[need], cols, o[need]); wB[p] = walk(p, d[need], cols, o[need])
    report("  B held out", nB, base); report("  B walk-forward", wB, wbase, range(2016, 2024))
    # ============= C
    print("\n== C. every unused column, chosen inside each fold")
    skip = {"name", "pos", "yr", "pick", "rd", "school", "gsis", "pfr", "birth", "safe", "up", "outcome_src", "b2s", "match", "class_rank", "log_pick", "log_rank", "st", "bd", "bs_new", "k", "ep", "ph", "p2", "pe", "oof", "sc6", "tier", "ty", "y", "b2x", "ship", "el", "sc", "combine", "early_rd", "bsp"}
    plan = {"RB": {"early_declare", "teammate_dc"}, "TE": {"early_declare", "teammate_dc"}, "WR": {"teammate_dc"}, "QB": set()}; nC, wC, picks = {}, {}, {}
    def choose(p, tr, cand):
        cur = list(COLS[p]); ib = LL(tr.y.values, loco(p, tr, cur)).mean()
        for _ in range(2):
            s = {c: LL(tr.y.values, loco(p, tr, cur + [c])).mean() for c in cand if c not in cur}
            if not s: break
            c = min(s, key=s.get)
            if ib - s[c] <= .002: break
            cur.append(c); ib = s[c]
        return cur
    for p in POS:
        d = D[p]; cand = [c for c in d.columns if c not in skip | plan[p] | set(COLS[p]) and pd.api.types.is_numeric_dtype(d[c]) and d[c].notna().mean() > .5 and d[c].std() > 0]; print(f"  {p} candidates {len(cand)}: {', '.join(cand)}")
        nC[p], wC[p], picks[p] = np.zeros(len(d)), np.full(len(d), np.nan), []
        for c in allc:
            tr, te = d[d.yr != c], d[d.yr == c]; cols = choose(p, tr, cand); picks[p].append("+".join(cols[len(COLS[p]):]) or "-"); nC[p][(d.yr == c).values] = fitp(p, tr, te, cols)
            if c >= 2016: tr = d[d.yr < c]; wC[p][(d.yr == c).values] = fitp(p, tr, te, choose(p, tr, cand))
        print("    chosen by fold:", pd.Series(picks[p]).value_counts().to_dict())
    report("  C held out", nC, base); report("  C walk-forward", wC, wbase, range(2016, 2024))
    # ============= D
    ec = pd.read_csv(EC, usecols=["page_type", "scrape_date", "pos", "player", "ecr", "ecr_type"], low_memory=False); ec = ec[ec.page_type == "dynasty-rk"]; XD = {p: np.zeros(len(D[p])) for p in POS}; print("\n== D. rookie rankings after the draft")
    for yv in range(2020, 2024):
        g = ec[ec.scrape_date.between(f"{yv}-08-01", f"{yv}-09-09")]; day = g.scrape_date.max(); g = g[g.scrape_date == day].copy(); g["r"] = np.log(g.groupby("pos").ecr.rank() + 2); m = dict(zip(g.player.map(norm) + "|" + g.pos, g.r)); hit = []
        for p in POS:
            i = (D[p].yr == yv).values; v = D[p].name[i].map(norm).add("|" + p).map(m).astype(float); XD[p][i] = (v - np.log(D[p].class_rank[i] + 2)).fillna(0.); hit.append(f"{p} {v.notna().mean():.0%}")
        print(f"  {yv}: {day}, {len(g)} ranked; matched " + ", ".join(hit))
    c4 = list(range(2020, 2024)); nD, bD = offset(XD, c4); print("  b by fold", np.round(bD, 2)); report("  D held out", nD, base, c4)
    pd.to_pickle(dict(D=D, base=base, nA=nA, XA=XA, XD=XD, nD=nD, nB=nB, nC=nC), "/home/claude/work/pros2/out.pkl")
