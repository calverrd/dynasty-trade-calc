"""Lab 49 (Gemini's spec): RB and QB Year 2-3 model challengers. Plan and pass rule filed before any run (README).
Runs scripts/y2/y2_model.py's own code up to the point where it writes data/rookie-y2.json (nothing is written), on
cached nflverse files (RAW below), then adds the challengers' inputs, summed through each team game k on the same
games the shipped rows count. Usage: python3 l49.py RAW_DIR"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW = sys.argv[1]
SRC = open(os.path.join(ROOT, "scripts", "y2", "y2_model.py")).read()
CUT = SRC.index('out = {"built"')
ns = {"__name__": "y2_lab"}
sys.argv = ["y2_model.py", RAW, os.path.join(ROOT, "data", "rookie-y2.json")]
exec(compile(SRC[:CUT], "y2_model.py", "exec"), ns)
F, wk, dp, TW, SN, HIT, STARTER, LAST_DONE = (ns[k] for k in ("F", "wk", "dp", "TW", "SN", "HIT", "STARTER", "LAST_DONE"))
C, C_POS, TEAM = ns["C"], ns["C_POS"], ns["TEAM"]
RNG = np.random.default_rng(4901)
B5 = 5000

# ---- extra sums through each team game k, on the same counted games as the shipped loop
for c in ("rushing_yards", "rushing_epa", "receiving_epa", "passing_epa"):
    wk[c] = wk[c].fillna(0)
W = {g: d for g, d in wk.groupby("player_id")}
ext = []
for r in dp[dp.position.isin(["RB", "QB"])].itertuples():
    pos, y, gid = r.position, int(r.season), r.gsis_id
    me = W.get(gid)
    me = me[me.season == y] if me is not None else wk.iloc[0:0]
    tm = me.team.mode().iloc[0] if len(me) else TEAM.get(r.team, r.team)
    weeks = TW.get((y, tm), [])
    byw = {int(x.week): x for x in me.itertuples()}
    for k in range(4, min(17, len(weeks)) + 1):
        ws = weeks[:k]
        if pos == "QB":
            R = [byw[w] for w in ws if w in byw and byw[w].attempts + byw[w].carries > 0]
        else:
            R = [byw[w] for w in ws if w in byw and (byw[w].targets + byw[w].carries > 0 or SN.get((gid, y, w), 0) > 0)]
        sm = lambda c, rr=R: float(sum(getattr(x, c) for x in rr))
        R15 = [x for x in R if x.attempts >= 15]
        last4 = R[-4:]
        ext.append(dict(gid=gid, k=k, gp_chk=len(R), ryd_chk=sm("receiving_yards"), rush_yds=sm("rushing_yards"), rush_epa=sm("rushing_epa"),
                        rec_epa=sm("receiving_epa"), pass_epa=sm("passing_epa"), l4_ppr=sm("fantasy_points_ppr", last4), l4_n=len(last4),
                        gp15=len(R15), qbp15=sm("qbp", R15)))
E = pd.DataFrame(ext)
F = F.merge(E, on=["gid", "k"], how="left")
kk = F.k.clip(lower=1)
gp1 = F.gp.clip(lower=1)
# RB
F["ppg_notd"] = (0.1 * F.rush_yds + 0.1 * F.ryd + F.rec) / gp1
F["ppg_blend"] = 0.5 * F.ppg + 0.5 * np.where(F.l4_n > 0, F.l4_ppr / F.l4_n.clip(lower=1), F.ppg)
F["tpg"] = F.tgt / gp1
F["eff"] = (F.rush_epa + F.rec_epa) / (F.car + F.tgt + 15)
# QB
has15 = F.gp15 > 0
F["ppg15"] = np.where(has15, F.qbp15 / F.gp15.clip(lower=1), F.ppg)
F["A15"] = np.where(has15, F.gp15, F.gp) / kk
F["Acap"] = np.minimum(np.where(has15, F.gp15, F.gp), 8) / np.minimum(kk, 8)
F["peff"] = F.pass_epa / (F.att + 100)

CH = {"RB": {"shipped": ["pdl", "ppg", "A"], "RB-1": ["pdl", "ppg_notd", "A"], "RB-2": ["pdl", "ppg_blend", "A"],
             "RB-3": ["pdl", "ppg", "A", "tpg"], "RB-4": ["pdl", "ppg", "A", "eff"]},
      "QB": {"shipped": ["pdl", "ppg", "A"], "QB-1": ["pdl", "ppg15", "A15"], "QB-2": ["pdl", "ppg15", "Acap"],
             "QB-3": ["pdl", "ppg", "A", "peff"]}}
PCT = {"RB": 98.75, "QB": 100 - 5 / 3}


def Xc(D, cols, med):
    X = D[cols].astype(float).copy()
    for c in cols:
        X[c] = X[c].fillna(med[c])
    t = D.t.values
    for c in cols:
        X[c + "_t"] = X[c] * t
    X["t"], X["t2"] = t, t * t
    return X.values


def fitpred(Tr, Te, y, cols, pos):
    med = Tr[cols].astype(float).median()
    A, Bm = Xc(Tr, cols, med), Xc(Te, cols, med)
    mu, sd = A.mean(0), A.std(0) + 1e-9
    m = LogisticRegression(C=C_POS.get(pos, C), max_iter=4000).fit((A - mu) / sd, y)
    return m.predict_proba((Bm - mu) / sd)[:, 1]


def held(H, cols, pos, walk_from=None):
    hm, sm = HIT[pos], STARTER[pos]
    p, p2 = np.full(len(H), np.nan), np.full(len(H), np.nan)
    for c in sorted(H.yr.unique()):
        if walk_from and c < walk_from:
            continue
        te = (H.yr == c).values
        tr = (H.yr < c).values if walk_from else (H.yr != c).values
        p[te] = fitpred(H[tr], H[te], (H[tr].best >= hm).astype(int).values, cols, pos)
        p2[te] = fitpred(H[tr], H[te], (H[tr].best >= sm).astype(int).values, cols, pos)
    return np.minimum(p, p2), p2


def ll(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def change(H, rows, b, n, y):
    d = pd.DataFrame({"c": H.yr.values[rows], "b": ll(b[rows], y[rows]), "n": ll(n[rows], y[rows])}).dropna()
    per, cnt = d.groupby("c")[["b", "n"]].sum(), d.groupby("c").size(); cl = per.index.values
    dr = [(per.loc[s, "n"].sum() - per.loc[s, "b"].sum()) / cnt.loc[s].sum() for s in (RNG.choice(cl, len(cl)) for _ in range(B5))]
    return (per.n.sum() - per.b.sum()) / cnt.sum(), dr, int((per.n < per.b - 1e-12).sum()), len(cl), per.b.sum() / cnt.sum()


J = json.load(open(os.path.join(ROOT, "data", "rookie-y2.json")))
for pos in ("RB", "QB"):
    P = F[(F.pos == pos) & F.scored].reset_index(drop=True)
    H = P[P.done & (P.yr <= LAST_DONE - 2)].reset_index(drop=True)
    assert (H.gp_chk == H.gp).all() and np.allclose(H.ryd_chk, H.ryd), "extra pass disagrees with the shipped rows"
    hm, sm = HIT[pos], STARTER[pos]
    yh, ys = (H.best >= hm).astype(int).values, (H.best >= sm).astype(int).values
    # step 0
    sp, sp2 = held(H, CH[pos]["shipped"], pos)
    V = {p_["gid"]: p_["v"] for p_ in J["pos"][pos]["players"]}
    dd = np.array([abs(round(100 * a, 1) - V[g][int(k) - 4]) for a, g, k in zip(sp, H.gid, H.k)])
    print(f"\n{pos} step 0: {H.gid.nunique()} players ({H.yr.min()}-{H.yr.max()}), {len(H)} rows; max |diff| vs data/rookie-y2.json {dd.max():.2f}")
    if dd.max() > 0.11:
        print("   step 0 failed: stopping"); continue
    fin = H.fin.values
    g8, g12 = (H.k == 8).values, (H.k == 12).values
    wsp, _ = held(H, CH[pos]["shipped"], pos, 2016)
    for name, cols in CH[pos].items():
        if name == "shipped":
            continue
        n, n2 = held(H, cols, pos)
        wn, _ = held(H, cols, pos, 2016)
        a = change(H, fin, sp, n, yh)
        b = change(H, fin, sp2, n2, ys)
        w = change(H, fin & ~np.isnan(wsp), wsp, wn, yh)
        mid = np.mean([np.mean(ll(n[r], yh[r]) - ll(sp[r], yh[r])) for r in (g8, g12)])
        hi = np.percentile(a[1], PCT[pos])
        ok = hi < 0 and w[0] < 0 and b[0] <= 0 and mid <= 0
        print(f"{name} {cols}:")
        print(f"   season end {hm}+ held out {a[4]:.4f} -> {a[4] + a[0]:.4f} ({a[0]:+.4f}; 90% {np.percentile(a[1], 5):+.4f} to {np.percentile(a[1], 95):+.4f}; "
              f"{PCT[pos]:.2f}th pct {hi:+.4f}), {a[2]} of {a[3]} classes")
        print(f"   season end {sm}+ held out {b[0]:+.4f}, {b[2]} of {b[3]} | walk-forward 2016+ {hm}+ {w[0]:+.4f} (90% {np.percentile(w[1], 5):+.4f} to {np.percentile(w[1], 95):+.4f}), "
              f"{w[2]} of {w[3]} | Games 8 / 12 average {mid:+.4f}  -> {'PASS (a lead)' if ok else 'no'}")
        if pos == "QB":
            k6 = fin & (H.gp >= 6).values & (H.gp <= 10).values
            print(f"   QBs with 6-10 rookie games (n {k6.sum()}, {yh[k6].sum()} hit {hm}+): said shipped {100 * sp[k6].mean():.0f}%, {name} {100 * n[k6].mean():.0f}%, did {100 * yh[k6].mean():.0f}%")
