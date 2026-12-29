#!/usr/bin/env python3
"""PLAN.md: S4's correction as an average of several fits. A1 = 20 fits on redrawn season-weeks; A2 = one fit from each of three starting points.
Rows, folds, S4, the measures and the ranges are proj_dec28/cons.py's, imported and run unchanged. Nothing ships from this. Never reads 2026 past Week 15.
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab OUT=<folder for season files> python3 avg.py {trial|real} {SEASON|score}
  SEASON = fit one season and save its rows, printing no error; score = read the saved seasons (trial = invented results, prints nothing about real ones)"""
import os, sys
MYHERE = os.path.dirname(os.path.abspath(__file__)); KIND, WHAT = sys.argv[1:3]; sys.argv = [sys.argv[0], "check"]; sys.path.insert(0, os.path.join(MYHERE, "..", "proj_dec28"))
import cons as C                        # noqa: E402
from cons import *                      # noqa: E402,F403
OUT = os.environ["OUT"]; assert KIND in ("trial", "real"); L.clear()
B = 20                                  # A1: how many redrawn fits (hand-set, PLAN.md)
AL = .0125                              # two looks: 97.5% ranges
FLOOR = -.02                            # JANUARY_PROCESS section 14, yardstick 3
YRS = (2022, 2023, 2024, 2025)


def many(tr, f, base, te, n, seed, redraw=True):
    """the average correction of n fits, each on season-weeks drawn again with replacement"""
    r = np.random.default_rng(seed); g = [x.index.values for _, x in tr.groupby(["season", "week"])]; tot = 0
    for _ in range(n):
        t = tr.loc[np.concatenate([g[i] for i in r.integers(0, len(g), len(g))])].reset_index(drop=True) if redraw else tr
        tot = tot + Fit(t, f, base=base)(te)
    return tot / n


def one(S):
    G, F = C.rows()
    if KIND == "trial":                 # invented results: the blend plus its own misses, dealt out again within position and season
        r = np.random.default_rng(29); G["ppr"] = (G.inc + (G.ppr - G.inc).groupby([G.season, G.position]).transform(lambda x: r.permutation(x.values))).values
    FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW; FE1 = FN + CONS; tr, te = G[G.season < S].copy(), G[(G.season == S) & ((G.season < 2026) | (G.week <= 15))].copy(); tc = tr[tr.season >= 2020]; h = te.has_ours > 0
    for x in (tr, te): x["ep"] = curve(tc, x); x["E"] = (x.inc + WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl      # cons.season's three lines
    put = lambda base, c: (te[base] + np.where(h, c, 0)).clip(lower=0).values
    te["live"] = put("inc", Fit(tr, FN)(te)); te["S4"] = put("E", Fit(tr, FE1, base="E")(te)); same = put("E", many(tr, FE1, "E", te, 1, 0, redraw=False)); assert np.abs(same - te.S4).max() == 0, "one undrawn fit is not S4"
    te["A1"] = put("E", many(tr, FE1, "E", te, B, 100 + S)); three = [te.S4.values] + [np.where(h, put(b, Fit(tr, FE1, base=b)(te)), te.S4) for b in ("inc", "sl")]; te["A2"] = np.mean(three, axis=0)
    assert te.season.nunique() == 1 and len(te) and te[["S4", "A1", "A2"]].notna().all().all(); te[K3 + ["position", "ppr", "inc", "sl", "ecr", "has_ours", "live", "S4", "A1", "A2"]].to_pickle(f"{OUT}/{KIND}_{S}.pkl"); print(KIND, S, len(te), "rows saved; trained on", tr.season.min(), "to", tr.season.max(), len(tr), flush=True)


def against(R, c, b, lab):
    dv = (R[c] - R.ppr) ** 2 - (R[b] - R.ppr) ** 2; lo, hi, _ = W25.rng_(dv, R, al=AL); s = dv.groupby(R.season).mean(); bad, txt = [], []
    for p in POS: m = R.position == p; l, u, _ = W25.rng_(dv[m], R[m], al=AL); bad.append(l > 0); txt.append(f"{p} {dv[m].mean():+.3f} [{l:+.3f}, {u:+.3f}]")
    a, bb, k, _, _ = ss(R, c, b); bm = bmae(R, c) - bmae(R, b); mv = np.abs(R[c] - R[b]); assert (mv > 1e-9).sum() > 0, f"{c} moves no row"
    say(f"\n{lab}: squared error {dv.mean():+.4f} [97.5% {lo:+.4f}, {hi:+.4f}] (point difference; range by redraws), lower in {(s < 0).sum()} of {len(s)} seasons | " + " ".join(f"{y} {v:+.3f}" for y, v in s.items()))
    say("   " + "  ".join(txt) + f"\n   rows moved {(mv > 1e-9).sum()} of {len(R)}, by {mv.mean():.3f} on average; bias-matched miss {bm:+.4f}; start/sit {100 * a:.2f}% vs {100 * bb:.2f}% ({k} pairs)")
    return dict(d=dv.mean(), hi=hi, up=int((s < 0).sum()), bad=any(bad), bm=bm, a=a, b=bb)


def score():
    R = pd.concat([pd.read_pickle(f"{OUT}/{KIND}_{S}.pkl") for S in YRS]).reset_index(drop=True); say(f"# {'INVENTED RESULTS. ' if KIND == 'trial' else ''}The correction as an average of fits; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; {YRS[0]}-{YRS[-1]} walk-forward, {R.season.nunique()} seasons, {len(R)} player-games")
    if KIND == "real": d = ((R.S4 - R.ppr) ** 2 - (R.live - R.ppr) ** 2).mean(); assert len(R) == 23144 and abs(d + .1365) < .0005, f"S4 is not the printed one: {len(R)} rows, {d:+.4f}"; say(f"S4 matches out/cons.txt: {d:+.4f}")
    ok = {}
    for c, lab in (("A1", f"A1, {B} fits on redrawn weeks"), ("A2", "A2, three starting points")):
        v = against(R, c, "S4", lab + ", against S4"); k = [bool(v["hi"] < 0), bool(v["d"] <= FLOOR), v["up"] >= 3, not v["bad"], bool(v["bm"] <= 0 and v["a"] >= v["b"])]; ok[c] = all(k); say(f"   rules 1-5: {k} " + ("PASS" if all(k) else "NO PASS"))
    good = [c for c in ok if ok[c]]
    if KIND == "real" and good:
        Y = pd.read_pickle(f"{OUT}/real_2026.pkl").reset_index(drop=True); assert Y.week.max() <= 15; say(f"\n## 2026 Weeks 1-15, a veto only (used before): {len(Y)} player-games")
        for c in good: v = against(Y, c, "S4", f"{c} against S4, 2026"); say("=> " + ("VETOED" if v["d"] > 0 and v["a"] < v["b"] else "not vetoed"))
    else: say("\n2026 is not read.")
    open(os.path.join(MYHERE, "out", f"{KIND}.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": score() if WHAT == "score" else one(int(WHAT))
