"""The weights behind the Prospects 2.0 odds, for the page to work an odds number out again when a pick changes (a typed pick, or a real one on draft night) -> data/prospects-beta-fit.json, and tests/site/fixtures/beta_odds.json (its test's answers)

    python3 scripts/backtests/prospects_v3/export_fit.py [repo root]      # after live_on_b2s.py and make_beta_json.py, on the same files

No choice is made here: the forms, inputs and strengths are live_on_b2s.position()'s, fit once more on the same finished classes (2011-2023) and written down instead of applied. The last step works every player of the
class on the boards out again from the written weights alone (`work`, the page's sums: beta-odds.js) and stops if any number differs from live_on_b2s.csv by more than `NEAR` allows.
tests/site/check_beta_odds.mjs holds beta-odds.js to `work` at every pick.
What a form is: inputs in `cols`; a missing one is `fill`; (x - mu) / sd; then `int` + the sum of `coef` times those. WR, TE and QB: one per mark, through the logistic. RB: one score, then a logistic a mark.
"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, "..", "..", "..")); sys.argv = sys.argv[:1] + [ROOT]; sys.path.insert(0, HERE)
import live_on_b2s as L
RT, BP, PM, W = L.RT, L.BP, L.PM, L.W; LASTPICK = 262      # the longest draft since 1994 had 262 picks; a later pick reads the last one's number
# how far a number may be from the file's, in points: .002 for the sums themselves, .051 where the file copies a live board's odds, which are kept to one decimal (WR and TE "any year"), .055 for the projection (one decimal in the file, from inputs that are rounded there too), .12 for QB, whose
# odds are copied from the live file while these are the same form fit again (live_on_b2s.py prints that gap; .07 today)
NEAR = {"WR": dict(any=.051), "TE": dict(any=.051), "QB": dict(h=.12, s=.12, t=.12, any=.12)}
COLS = dict(WR=["lr", "ed", "eb"], RB=["lp", "rs", "nfd3"], TE=["lp", "heavy", "ms"], QB=["lp", "cs"])
f = lambda x: [float(f"{v:.10g}") for v in np.asarray(x, float).ravel()]; num = lambda v: None if v is None or pd.isna(v) else float(f"{float(v):.10g}")
sig = lambda v: 1 / (1 + np.exp(-v))


def forms(pos, T, label, marks):
    """live_on_b2s.odds() with the weights kept"""
    X, b = np.stack(T.X.values), T[f"best_{label}"].values
    if pos == "RB":      # rbte_model.calibrated: a ridge score, then a logistic a mark on scores from fits without the class
        n, y2, yrs = len(X), np.log1p(T.best_two.values), T.yr.values; inner = np.full(n, np.nan); tr = np.ones(n, bool)
        for y in sorted(set(yrs)): inner[yrs == y] = RT.scores(X, y2, yrs, yrs != y, yrs == y)[0]
        _, m, (med, mu, sd) = RT.scores(X, y2, yrs, tr, tr); cal = {}
        for k in marks: q = LogisticRegression(C=1.0).fit(inner.reshape(-1, 1), (b >= k - 1e-9).astype(int)); cal[str(k)] = [num(q.coef_[0][0]), num(q.intercept_[0])]
        return dict(score=dict(cols=COLS[pos], fill=f(med), mu=f(mu), sd=f(sd), coef=f(m.coef_), int=num(m.intercept_)), marks=cal)
    out = {}
    for k in marks:
        y = b >= k - 1e-9; c = [0, 1] if pos == "TE" and k <= 12 else list(range(X.shape[1])); s = RT.zfit(X[:, c])
        if not y.any(): out[str(k)] = None; continue      # nobody has reached it: 0
        m = LogisticRegression(C=.2 if pos == "WR" else .3, max_iter=2000).fit(RT.zapp(X[:, c], s), y); out[str(k)] = dict(cols=[COLS[pos][i] for i in c], fill=f(s[0]), mu=f(s[1]), sd=f(s[2]), coef=f(m.coef_), int=num(m.intercept_[0]))
    return dict(marks=out)


def slots(pos, A):
    """the draft slot alone. WR: its own form, on his place among the receivers and the pick; the others: the odds at every pick"""
    h = L.SPEC[pos]["head"]; Z = (W.on(W.load(os.path.join(HERE, "wr_inputs.csv")), "two") if pos == "WR" else PM.on(PM.load(pos), "two")).merge(A[["yr", "pick"]], on=["yr", "pick"]).sort_values(["yr", "pick"], kind="stable").reset_index(drop=True)
    if pos == "WR":      # wr_model_v3.three(["lr", "sq"]) with the weights kept
        X = Z[["lr", "sq"]].astype(float); mu, sd = X.mean(), X.std(ddof=0) + 1e-9; assert X.notna().all().all() and len(Z) == len(A); out = {}
        for k in [k for k in W.MARKS if k <= h]: m = LogisticRegression(C=W.C, max_iter=3000).fit(((X - mu) / sd).values, Z.best.values >= k - 1e-9); out[str(k)] = dict(cols=["lr", "sq"], fill=f(mu), mu=f(mu), sd=f(sd), coef=f(m.coef_), int=num(m.intercept_[0]))
        return dict(marks=out)
    n = np.arange(1, LASTPICK + 1.0); return [round(100 * float(v), 4) for v in PM.others(pos)["draft slot"](Z, pd.DataFrame(dict(yr=9999, pick=n, lp=np.log(n))))[:, PM.SPEC[pos]["marks"].index(h)]]


def lin(F, x): return F["int"] + sum(c * ((fi if x.get(k) is None else x[k]) - m) / s for k, fi, m, s, c in zip(F["cols"], F["fill"], F["mu"], F["sd"], F["coef"]))
def chances(F, x, marks):
    """the odds at each mark, never rising with the mark"""
    s = lin(F["score"], x) if "score" in F else None; p, top = [], 1.0
    for k in marks: q = F["marks"][str(k)]; v = 0.0 if q is None else float(sig(q[0] * s + q[1] if s is not None else lin(q, x))); top = min(top, v); p.append(top)
    return p


def work(P, x, pick, rank=None, made=False):
    """what the page does: one player's numbers at a pick. x: his inputs that don't move with the pick; rank: his place among the class's receivers; made: a real pick, not a guess"""
    x = dict(x, lp=float(np.log(pick)), sq=float(np.sqrt(pick)), lr=None if rank is None else float(np.log(rank + 2))); d3 = P.get("day3")
    if d3: nf = x["nf"] if x.get("nf") is not None else float(sig(d3["int"] + d3["coef"] * x["lp"])); a, b = d3["ramp"]; x["nfd3"] = nf * (float(pick > d3["from"]) if made else min(1.0, max(0.0, (pick - a) / (b - a))))
    s2, h, t = P["marks"]; second, head, top = (100 * v for v in chances(P["two"], x, P["marks"])); out = dict(h=head, s=max(second, head), t=min(top, head))
    out["any"] = max(100 * chances(P["any"], x, [h])[0], head); out["x"] = sum(a * b for a, b in zip(chances(P["two"], x, P["six"]), np.r_[P["six"][0], np.diff(P["six"])])); B = P["b2"]; out["pb"] = max(0.0, lin(B, x)); q = P["slot"]
    out["slot"] = 100 * chances(q, x, sorted(map(int, q["marks"])))[-1] if P["bywr"] else q[min(int(pick), len(q)) - 1]
    return out


AT = [1, 3, 8, 16, 25, 33, 48, 64, 80, 90, 99, 105, 106, 112, 120, 140, 175, 220, 262, 280]


def answers(P):
    """what beta-odds.js has to say: `work` for five men (the board's first, middle and last, then any with an input missing) at 20 picks; receivers at two places each; backs as a guess and as a real pick"""
    N = list(P["who"]); gap = [n for n in N if any(v is None for v in P["who"][n].values())]; out = []
    for n in list(dict.fromkeys([N[0], N[len(N) // 2], N[-1], *gap[:2]]))[:5]:
        for i, p in enumerate(AT):
            for rank in ([max(1, p // 9 + k) for k in (0, 3)] if P["bywr"] else [None]):
                for made in ([False, True] if "day3" in P else [False]): o = work(P, P["who"][n], p, rank, made); out.append([n, p, rank, int(made)] + [round(float(o[k]), 5) for k in ("h", "s", "t", "any", "x", "pb", "slot")])
    return out


def raw(pos, r):
    """a live-file row's inputs that don't move with the pick, as live_on_b2s.frame builds them, and the facts his row on the page shows (make_beta_json.FACTS)"""
    v = lambda k: None if r.get(k) is None else float(r[k]); pc = lambda k, by: None if v(k) is None else float(f"{v(k) / by:.10g}"); r1 = lambda x: None if x is None else round(x, 1)
    if pos == "WR": return dict(ed=v("ed"), eb=v("eb"), bsp=v("bsp")), dict(ed=r["ed"], bo=r1(v("bo")))
    if pos == "RB": return dict(rs=pc("rs", 100), rs100=v("rs"), nf=v("nf")), dict(rs=r1(v("rs")), nf=r["nf"])
    if pos == "TE": wt, ms = v("wt"), v("ms"); return dict(heavy=None if wt is None else max(0.0, wt - L.RT.TE_HEAVY), ms=None if ms is None else min(L.RT.TE_CAP, ms), msfull=ms), dict(ms=None if ms is None else r1(100 * ms), wt=r["wt"])
    return dict(cs=pc("cs", 100)), dict(ru=r1(v("cs")), ty=r["ty"])


def position(pos):
    D, d = L.frame(pos); S = L.SPEC[pos]; h, marks = S["head"], [S["second"], S["head"], S["top"]]; A = D[D.yr.between(L.FIRST, L.LAST)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); m = d["model"]; now = D.yr.max(); N = D[D.yr > L.LAST].reset_index(drop=True)      # every class the fit never saw: the ones drafted since (their odds are checked, at their real picks) and the one on the boards (the page gets those men)
    two = forms(pos, A, "two", sorted({*marks, *L.SIX[pos]})); one = lambda q: dict(marks={str(h): dict(cols=[dict(log_rank="lr", early_declare="ed", early_breakout="eb", log_pick="lp", lbs_over_258="heavy").get(c, c) for c in q["cols"]], fill=q["fill"], mu=q["mu"], sd=q["sd"], coef=q["coef"], int=q["intercept"])})
    any_ = one(dict(m["up"], cols=m["cols"], mu=m["mu"], sd=m["sd"], fill=[0.0, 0.0, 0.0])) if pos == "WR" else one(dict(m["calib"]["safe"], fill=m["calib"]["safe"]["impute"])) if pos == "TE" else forms(pos, A, "any", [h])      # WR and TE: the live board's own weights, as live_on_b2s copies its odds
    if pos == "QB": g = BP.fit(np.stack(A.X.values), A.best_two.values); b2 = dict(cols=["lp", "cs"], fill=f(g[1]), mu=f(g[2]), sd=f(g[3]), coef=f(g[0].coef_), int=num(g[0].intercept_))
    else: b = json.load(open(os.path.join(ROOT, "data", "predraft-b2s.json")))["pos"][pos]; b2 = dict(cols=[dict(rs="rs100", ms="msfull").get(c, c) for c in b["cols"]], fill=b["model"]["impute"], mu=b["model"]["mu"], sd=b["model"]["sd"], coef=b["model"]["coef"], int=b["model"]["intercept"])
    who = {}      # the inputs that stay as they are, by class and name
    for r in N.to_dict("records"):
        g = lambda *k: next((r[c] for c in k if c in r and not pd.isna(r[c])), None)
        who[(r["yr"], r["n"])] = {k: num(v) for k, v in dict(WR=lambda: dict(ed=r["X"][1], eb=r["X"][2], bsp=g("bsp")), RB=lambda: dict(rs=r["X"][1], rs100=g("rs_l", "rs"), nf=g("nf")), TE=lambda: dict(heavy=r["X"][1], ms=r["X"][2], msfull=g("ms_l", "ms")), QB=lambda: dict(cs=r["X"][1]))[pos]().items()}
    P = dict(marks=marks, six=L.SIX[pos], tiers=S["tiers"], bywr=pos == "WR", two=two, any=any_, b2=b2, slot=slots(pos, A), who={n: x for (y, n), x in who.items() if y == now})
    # the class's players no board lists (171 of 2027 on Dec 28): the page's list leaves them out, but one can still be drafted, so his inputs and the facts his row shows are here, built from the live file as the listed ones' are
    P["more"] = {}
    for r in (dict(zip(d["fields"], x)) for x in d["rows"]):
        if r["yr"] != now: continue
        x, facts = raw(pos, r)
        if r["n"] in P["who"]: old = P["who"][r["n"]]; assert x.keys() == old.keys() and all((x[k] is None) == (old[k] is None) and (x[k] is None or abs(x[k] - old[k]) < 1e-9) for k in x), (pos, r["n"], x, old); continue      # the listed ones come out the same both ways
        assert r["pk"] is None and r["bd"] is None, (pos, r["n"]); P["who"][r["n"]], P["more"][r["n"]] = x, facts
    if pos == "RB": P["day3"] = dict(int=m["nf"]["intercept"], coef=m["nf"]["coef"], ramp=m["d3_ramp"], **{"from": m["d3_from"]})
    # the page's sums at the pick the file used have to give the file's numbers
    T = pd.read_csv(os.path.join(HERE, "live_on_b2s.csv")); T = T[T.pos == pos].set_index(["yr", "name"])[["pick", "p_head", "p_second", "p_top", "p_any", "points", "slot", "projected"]]; worst = {}      # odds only, no result columns
    for r in N.to_dict("records"):
        o, t = work(P, who[(r["yr"], r["n"])], r["pick"], r.get("rk") if pos == "WR" else None, r["st"] != "proj"), T.loc[(r["yr"], r["n"])]; assert t["pick"] == r["pick"]
        for k, c in dict(h="p_head", s="p_second", t="p_top", any="p_any", x="points", slot="slot", pb="projected").items():
            if r["st"] == "oof" and k in ("any", "pb"): continue      # a class the live board holds out of its own fit (2024 now): its copied live odds and projection are from another fit
            worst[k] = max(worst.get(k, 0), abs(o[k] - t[c]))
    far = {k: v for k, v in worst.items() if not v <= dict(pb=.055, **NEAR.get(pos, {})).get(k, .002)}; assert not far, f"{pos}: the written weights don't give the file's numbers: {far}"
    return P, worst, int(now), N.groupby("yr").size().to_dict()


if __name__ == "__main__":
    out, year = {}, set()
    for pos in ("WR", "RB", "TE", "QB"):
        out[pos], w, y, n = position(pos); year.add(y); print(f"{pos}: players by class {n}, furthest from the file: " + ", ".join(f"{k} {v:.4f}" for k, v in w.items()))
    Bf = json.load(open(os.path.join(ROOT, "data", "prospects-beta.json"))); assert len(year) == 1
    json.dump(dict(of=Bf["version"], board=Bf["board"], season=year.pop(), pos=out), open(os.path.join(ROOT, "data", "prospects-beta-fit.json"), "w"), separators=(",", ":"), ensure_ascii=False, allow_nan=False); G = os.path.join(ROOT, "tests", "site", "fixtures", "beta_odds.json"); json.dump(dict(of=Bf["version"], cols=["name", "pick", "rank", "made", "h", "s", "t", "any", "x", "pb", "slot"], pos={p: answers(v) for p, v in out.items()}), open(G, "w"), separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    print("wrote", os.path.getsize(os.path.join(ROOT, "data", "prospects-beta-fit.json")) // 1024, "KB")
