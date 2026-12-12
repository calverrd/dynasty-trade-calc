"""Lab 51 (Gemini's spec): Part A, QB Year 2-3 odds with the 8-game cap alone (a filed test); Part B, read-only
diagnostics of the RB N3 flag (lab 44's replica). Plan filed before any run (README). Usage: python3 l51.py RAW_DIR"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW = sys.argv[1]
RNG = np.random.default_rng(5101)
B5 = 5000

# ---------------- Part A: y2_model.py's own code up to where it writes the file (as lab 49)
SRC = open(os.path.join(ROOT, "scripts", "y2", "y2_model.py")).read()
ns = {"__name__": "y2_lab"}
argv0 = sys.argv
sys.argv = ["y2_model.py", RAW, os.path.join(ROOT, "data", "rookie-y2.json")]
exec(compile(SRC[:SRC.index('out = {"built"')], "y2_model.py", "exec"), ns)
sys.argv = argv0
F, HIT, STARTER, LAST_DONE, C, C_POS = (ns[k] for k in ("F", "HIT", "STARTER", "LAST_DONE", "C", "C_POS"))
F["Acap"] = np.minimum(F.gp, 8) / np.minimum(F.k.clip(lower=1), 8)


def Xc(D, cols):
    X = D[cols].astype(float).copy()
    t = D.t.values
    for c in cols:
        X[c + "_t"] = X[c] * t
    X["t"], X["t2"] = t, t * t
    return X.values


def fitpred(Tr, Te, y, cols):
    A, Bm = Xc(Tr, cols), Xc(Te, cols)
    mu, sd = A.mean(0), A.std(0) + 1e-9
    m = LogisticRegression(C=C_POS.get("QB", C), max_iter=4000).fit((A - mu) / sd, y)
    return m.predict_proba((Bm - mu) / sd)[:, 1]


def held(H, cols, walk_from=None):
    p, p2 = np.full(len(H), np.nan), np.full(len(H), np.nan)
    for c in sorted(H.yr.unique()):
        if walk_from and c < walk_from:
            continue
        te = (H.yr == c).values
        tr = (H.yr < c).values if walk_from else (H.yr != c).values
        p[te] = fitpred(H[tr], H[te], (H[tr].best >= HIT["QB"]).astype(int).values, cols)
        p2[te] = fitpred(H[tr], H[te], (H[tr].best >= STARTER["QB"]).astype(int).values, cols)
    return np.minimum(p, p2), p2


ll = lambda p, y: -(y * np.log(np.clip(p, 1e-4, 1 - 1e-4)) + (1 - y) * np.log(1 - np.clip(p, 1e-4, 1 - 1e-4)))


def change(yrs, rows, b, n, y):
    d = pd.DataFrame({"c": yrs[rows], "b": ll(b[rows], y[rows]), "n": ll(n[rows], y[rows])}).dropna()
    per, cnt = d.groupby("c")[["b", "n"]].sum(), d.groupby("c").size(); cl = per.index.values
    dr = np.array([(per.loc[s, "n"].sum() - per.loc[s, "b"].sum()) / cnt.loc[s].sum() for s in (RNG.choice(cl, len(cl)) for _ in range(B5))])
    return (per.n.sum() - per.b.sum()) / cnt.sum(), dr, int((per.n < per.b - 1e-12).sum()), len(cl), per.b.sum() / cnt.sum(), (per.n - per.b) / cnt


P = F[(F.pos == "QB") & F.scored].reset_index(drop=True)
H = P[P.done & (P.yr <= LAST_DONE - 2)].reset_index(drop=True)
J = json.load(open(os.path.join(ROOT, "data", "rookie-y2.json")))
V = {p_["gid"]: p_["v"] for p_ in J["pos"]["QB"]["players"]}
SH, CAP = ["pdl", "ppg", "A"], ["pdl", "ppg", "Acap"]
sp, sp2 = held(H, SH)
dd = np.array([abs(round(100 * a, 1) - V[g][int(k) - 4]) for a, g, k in zip(sp, H.gid, H.k)])
print(f"PART A step 0: {H.gid.nunique()} QBs ({H.yr.min()}-{H.yr.max()}), {len(H)} rows; max |diff| vs data/rookie-y2.json {dd.max():.2f}")
if dd.max() > 0.11:
    sys.exit("step 0 failed")
yh, ys = (H.best >= 20).astype(int).values, (H.best >= 16).astype(int).values
fin, g8, g12, yrs = H.fin.values, (H.k == 8).values, (H.k == 12).values, H.yr.values
n, n2 = held(H, CAP)
wsp, _ = held(H, SH, 2016); wn, _ = held(H, CAP, 2016)
a = change(yrs, fin, sp, n, yh); b = change(yrs, fin, sp2, n2, ys); w = change(yrs, fin & ~np.isnan(wsp), wsp, wn, yh)
mid = np.mean([np.mean(ll(n[r], yh[r]) - ll(sp[r], yh[r])) for r in (g8, g12)])
q95 = np.percentile(a[1], 95)
ok = q95 < 0 and w[0] < 0 and b[0] <= 0 and mid <= 0
print(f"QB-2b shipped PPG + min(gp, 8) / min(k, 8):")
print(f"   season end 20+ held out {a[4]:.4f} -> {a[4] + a[0]:.4f} ({a[0]:+.4f}; 90% {np.percentile(a[1], 5):+.4f} to {q95:+.4f}), {a[2]} of {a[3]} classes")
print(f"   16+ held out {b[0]:+.4f}, {b[2]} of {b[3]} | walk-forward 2016+ 20+ {w[0]:+.4f} (90% {np.percentile(w[1], 5):+.4f} to {np.percentile(w[1], 95):+.4f}), {w[2]} of {w[3]} | Games 8 / 12 {mid:+.4f}")
print(f"   -> {'PASS (a lead to confirm on the 2024 class, F6)' if ok else 'no'}")
k6 = fin & (H.gp >= 6).values & (H.gp <= 10).values
print(f"   QBs with 6-10 rookie games (n {k6.sum()}): 20+ said shipped {100 * sp[k6].mean():.0f}% / cap {100 * n[k6].mean():.0f}%, did {100 * yh[k6].mean():.0f}%; "
      f"16+ said shipped {100 * sp2[k6].mean():.0f}% / cap {100 * n2[k6].mean():.0f}%, did {100 * ys[k6].mean():.0f}%")
print("   20+ change per class: " + ", ".join(f"{int(c)} {v:+.4f}" for c, v in a[5].items()))
E = H[fin].assign(ship=100 * sp[fin], cap=100 * n[fin], d=(ll(n, yh) - ll(sp, yh))[fin], hit=yh[fin])
cols = ["n", "yr", "pk", "gp", "k", "ppg", "hit", "ship", "cap", "d"]
fmt = lambda D: "\n".join(f"      {r.n} {int(r.yr)} pick {int(r.pk)}: {int(r.gp)} of {int(r.k)} games, {r.ppg:.1f} PPG, 20+ {'yes' if r.hit else 'no'}; "
                          f"shipped {r.ship:.0f}% -> cap {r.cap:.0f}% ({r.d:+.3f})" for r in D.itertuples())
print("   helps most:\n" + fmt(E.sort_values("d").head(8)))
print("   hurts most:\n" + fmt(E.sort_values("d", ascending=False).head(8)))

# ---------------- Part B: read-only diagnostics of N3 (lab 44's replica)
sys.path.insert(0, os.path.join(ROOT, "scripts", "backtests", "lab44"))
import l44_run as L44  # noqa: E402
import l44_common as CC  # noqa: E402
w = L44.F["RB"]
bh, _ = CC.held_out(w, CC.rb_odds, ())
nh, _ = CC.held_out(w, CC.rb_odds, [L44.n3_flag])
y = w.up.astype(float).values
d = CC.ll(nh, y) - CC.ll(bh, y)
per = pd.Series(d).groupby(w.yr.values).mean()
print(f"\nPART B, N3 (read-only): {len(w)} settled drafted RBs, classes {w.yr.min()}-{w.yr.max()}; 15+ held out change {d.mean():+.4f}")
print("   per class: " + ", ".join(f"{int(c)} {v:+.4f}" for c, v in per.items()))
era = {e: d[(w.yr >= lo) & (w.yr <= hi)].mean() for e, (lo, hi) in {"2011-15": (2011, 2015), "2016-19": (2016, 2019), "2020-24": (2020, 2024)}.items()}
print("   by era: " + ", ".join(f"{e} {v:+.4f}" for e, v in era.items()))
best = int(pd.Series(d).groupby(w.yr.values).sum().idxmin())
keep = (w.yr != best).values
dsum = pd.DataFrame({"c": w.yr.values[keep], "d": d[keep]})
pc, cn = dsum.groupby("c").d.sum(), dsum.groupby("c").size(); cl = pc.index.values
dr = [pc.loc[s].sum() / cn.loc[s].sum() for s in (RNG.choice(cl, len(cl)) for _ in range(B5))]
print(f"   without its best class ({best}): {d[keep].mean():+.4f} (90% {np.percentile(dr, 5):+.4f} to {np.percentile(dr, 95):+.4f})")
flag = L44.n3_flag(w, np.ones(len(w), bool)) == 1
W = w.assign(ship=bh, n3=nh, d=d, flag=flag)
fm = lambda D: "\n".join(f"      {r.name} {int(r.yr)} pick {int(r.pick)}: draft age {r.draft_age:.1f}, best rec share {r.best_rec_share:.3f}, final rs {r.rs:.3f}, "
                         f"15+ {'yes' if r.up else 'no'}; shipped {r.ship:.0f}% -> N3 {r.n3:.0f}% ({r.d:+.3f}){' [flagged]' if r.flag else ''}" for r in D.itertuples())
print("   helps most:\n" + fm(W.sort_values("d").head(5)))
print("   hurts most:\n" + fm(W.sort_values("d", ascending=False).head(5)))
q75 = np.nanquantile(w.best_rec_share.astype(float), 0.75)
edge = (w.draft_age.astype(float).between(22.0, 22.3)) & (w.best_rec_share.astype(float) >= q75)
print(f"   boundary: top-quarter best rec share (full-sample cut {q75:.3f}) drafted at 22.0-22.3: {int(edge.sum())} backs, 15+ {int(w.up[edge].sum())} "
      f"({100 * w.up[edge].mean():.0f}%) | flagged (full-sample cut) {int(flag.sum())}, 15+ {int(w.up[flag].sum())}")
dp = pd.read_csv(os.path.join(RAW, "draft_picks.csv"), usecols=["season", "pick", "position", "pfr_player_name"])
pos_at = {(int(s), int(p)): q for s, p, q in zip(dp.season, dp.pick, dp.position)}
fb = [(r.name, int(r.yr)) for r in w[flag].itertuples() if pos_at.get((int(r.yr), int(r.pick))) == "FB"]
print(f"   flagged backs listed as FB in nflverse draft picks: {fb if fb else 'none'} | backs with no best rec share (never flagged): {int(w.best_rec_share.isna().sum())}")
