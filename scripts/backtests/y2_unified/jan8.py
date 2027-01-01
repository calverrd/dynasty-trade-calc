"""The eight planned Year 2-3 looks on top of M (PLAN_jan8.md). usage: python3 jan8.py FRAME_PKL ROOKIE_Y2_JSON REPO STATS_DIR"""
import sys
REPO, SDIR = sys.argv[3:5]
import lab as L_
from lab import *  # noqa: F401,F403
A2 = .1 / 8 / 2
# ---- inputs
G = F.sort_values(["gid", "yr", "k"]).copy(); G["u"] = np.where(G.pos == "RB", (G.car + 2.5 * G.tgt) / G.k, G.U); G["ut"] = G.u * G.k; key = dict(zip(zip(G.gid, G.k), G.ut))
D["late"] = [(ut - key[(g, k - 4)]) / 4 if k >= 8 and (g, k - 4) in key else u for g, k, ut, u in zip(D.gid, D.k, D.u * D.k, D.u)]
D["upg"] = D.u * D.k / D.gp; ids = set(D.gid)
st = pd.concat([pd.read_csv(f"{SDIR}/stats_{y}.csv", usecols=["player_id", "season", "week", "season_type", "target_share", "air_yards_share"], low_memory=False) for y in range(2011, 2024)]); st = st[(st.season_type == "REG") & st.player_id.isin(ids)].fillna(0)
S_ = {k: g.sort_values("week") for k, g in st.groupby(["player_id", "season"])}
R = {}
for y in range(2016, 2024):
    d = json.load(open(f"{REPO}/data/stats/{y}.json")); c = {k: i for i, k in enumerate(d["cols"])}; mx = {}
    for p in d["players"].values():
        for r in p["rows"]: mx[(r[c["tm"]], r[0])] = max(mx.get((r[c["tm"]], r[0]), 0), r[c["rt"]] or 0)
    for g, p in d["players"].items():
        if g in ids: R[(g, y)] = [(r[0], r[c["rt"]] or 0, (r[c["rt"]] or 0) / max(mx[(r[c["tm"]], r[0])], 1)) for r in p["rows"]]
def share(g, y, w, n):
    q = S_.get((g, y)); q = q[q.week <= w] if q is not None else []; return (q.target_share.sum() / n, q.air_yards_share.clip(-.5, 1.5).sum() / n) if len(q) else (0., 0.)
D["tsh"], D["aysh"] = zip(*[share(g, y, w, n) for g, y, w, n in zip(D.gid, D.yr, D.wlast, D.gp)]); D.loc[D.pos == "QB", ["tsh", "aysh"]] = 0.
rt = [[x for x in R.get((g, y), []) if x[0] <= w] for g, y, w in zip(D.gid, D.yr, D.wlast)]; D["rts"] = [sum(x[1] for x in q) for q in rt]; D["rpart"] = [sum(x[2] for x in q) / k for q, k in zip(rt, D.k)]
nq = D.pos != "QB"; e = D[D["last"] & (D.yr >= 2016) & nq]; m = (e.groupby("pos").tgt.sum() / e.groupby("pos").rts.sum()).to_dict(); D["tprr"] = [(t + 50 * m[p]) / (r + 50) if p in m else 0. for t, r, p in zip(D.tgt, D.rts, D.pos)]; D.loc[~nq, "rpart"] = 0.
print("inputs, season-end means:", D[D["last"]].groupby("pos")[["u", "late", "upg", "tsh", "aysh"]].mean().round(2).to_dict("index")); print("routes, classes 2016-23:", D[D["last"] & (D.yr >= 2016)].groupby("pos")[["rpart", "tprr"]].mean().round(2).to_dict("index"))
BF, BI = {k: list(v) for k, v in FEAT.items()}, list(INP); sets = {}
def half(tr, te, feat, inp, g, only=("o", "Y")):
    L_.FEAT, L_.INP, L_.NI = feat, inp, len(inp); o = ours(tr, te); Y = rebuild(tr, te, *g); L_.FEAT, L_.INP, L_.NI = BF, BI, len(BI); return o, Y
def rep(l, a, b): return [b if x == a else x for x in l]
ALL = {p: BF[p] for p in POS}
T = {"1 late-season usage": ({p: BF[p] + ["late"] for p in POS}, BI + ["late"]),
     "2 usage per game played (swap)": ({**{p: rep(BF[p], "U", "upg") for p in ("WR", "TE")}, **{p: BF[p] + ["upg"] for p in ("RB", "QB")}}, rep(BI, "u", "upg")),
     "3 target + air-yard share": ({p: BF[p] + (["tsh", "aysh"] if p != "QB" else []) for p in POS}, BI + ["tsh", "aysh"]),
     "4 usage per game played (added)": ({p: BF[p] + ["upg"] for p in POS}, BI + ["upg"]),
     "5 TE prior = pre-draft odds": ({**BF, "TE": rep(BF["TE"], "lp", "pdl")}, BI)}
RT = {"6 route participation": ({p: BF[p] + (["rpart"] if p != "QB" else []) for p in POS}, BI + ["rpart"]), "7 targets per route": ({p: BF[p] + (["tprr"] if p != "QB" else []) for p in POS}, BI + ["tprr"])}
def prior(tr, te, c):   # (classes 2011-12 have no TE rows) TE before Game 8: one row per player, his prior alone
    if not len(te): return np.zeros(0)
    a = tr[(tr.pos == "TE") & tr["last"]]; X = a[[c]].values; mu, sd = X.mean(), X.std(); return LogisticRegression(C=.3).fit((X - mu) / sd, a.y.astype(int)).predict_proba((te[[c]].values - mu) / sd)[:, 1]
avg = lambda a, b: sig((lgt(a) + lgt(b)) / 2)
def run(rows, classes, train, tests, tag):
    for c in classes:
        te = (rows.yr == c).values; tr = rows[train(rows, c)]; b = rows[te]
        k = (tag[0], c)
        if k not in sets: sets[k] = pick(tr)
        g = sets[k]; o, Y = half(tr, b, BF, BI, g); rows.loc[te, tag + "o"], rows.loc[te, tag + "M"] = o, avg(o, Y)
        for n, (f, i) in tests.items(): o1, Y1 = half(tr, b, f, i, g); rows.loc[te, tag + "o" + n], rows.loc[te, tag + "M" + n] = o1, avg(o1, Y1)
        if tests is T:
            n = "8 TE starts at Game 8"; m = ((b.pos == "TE") & (b.k < 8)).values; o1, Y1 = o.copy(), Y.copy(); o1[m], Y1[m] = prior(tr, b[m], "lp"), prior(tr, b[m], "pdl"); rows.loc[te, tag + "o" + n], rows.loc[te, tag + "M" + n] = o1, avg(o1, Y1)
loco, wf = lambda r, c: (r.yr != c).values, lambda r, c: (r.yr < c).values
run(D, range(2011, 2024), loco, T, "L"); run(D, range(2016, 2024), wf, T, "W")
Q = D[D.yr >= 2016].copy(); run(Q, range(2016, 2024), loco, RT, "Rl"[:1] + "l"); run(Q, range(2020, 2024), wf, RT, "Vw"[:1] + "w")
old = pd.read_pickle("/home/claude/work/y2u.pkl"); print("baseline M reproduced, largest gap:", round(float((D.LM.values - old.M.values).__abs__().max()), 5))
print("\nAgainst M (the average model), log loss; 98.75% range")
for n in list(T) + ["8 TE starts at Game 8"]:
    mv = np.abs(D["LM" + n] - D.LM).max(); assert mv > 1e-4, n; print(); show(f"{n} | vs M", "LM" + n, "LM", D, D.w1.values, A2); show("     walk-forward", "WM" + n, "WM", D, D.w1.values, A2); show("     current + it vs current", "Lo" + n, "Lo", D, D.w1.values, A2)
E = Q[Q["last"]]; one = np.ones(len(E))
for n in RT: print(); show(f"{n} | season end, 2016-23, vs M", "RlM" + n, "RlM", E, one, A2); show("     walk-forward 2020-23", "VwM" + n, "VwM", E, one, A2); show("     current + it vs current", "Rlo" + n, "Rlo", E, one, A2)
D.to_pickle("/home/claude/work/y2jan8.pkl")
