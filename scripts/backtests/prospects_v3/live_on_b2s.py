"""The site's own prospect models with one thing changed: what counts as a hit. Shown on the Prospects 2.0 Beta tab (owner, Dec 22 2026: "Yes. Just on the beta page.").

    python3 live_on_b2s.py [repo root]        # writes live_on_b2s.csv, live_on_b2s.txt and live_on_b2s.json; make_beta_json.py turns them into data/prospects-beta.json

The inputs, forms and strengths are the live ones, taken from the live files (data/predraft-*.json, data/predraft-b2s.json) and the live code (scripts/predraft): nothing was chosen or tuned here.
What those files have wrong is put right in frame(), from scripts/predraft/mended.py: receivers' college seasons (J107), late backs' Combine flag (J108), five blank catch shares, and fullbacks out (J109).
  WR  one L2 logistic a mark (C 0.2) on log(rank in the class + 2), early declare, early breakout                       hit = B2S 14+
  RB  ridge on log(1 + B2S) from log pick, reception share and the Day 3 no-forty flag, turned into odds a mark at a time    hit = B2S 14+
  TE  one L2 logistic a mark (C 0.3) on log pick and pounds over 258; marks above 12 add yard share, capped at 22%      hit = B2S 12+ (1.5 a catch)
  QB  one L2 logistic a mark (C 0.3) on log pick and rushing share, as the original model, which already ran on his best single season of Years 1-3
B2S = his best two seasons of Years 1-3 averaged (7+ games, weeks 1-17, a shorter season = 0). Trained on classes 2011 to LAST (scripts/predraft/seasons.py; 2023 in December 2026); those get odds from a fit without their class. No later class's result is read.
"Any year" is the same form fit to his best season so far, at the same marks. Never below the B2S odds.
b1 to b6, c1 to c6: the two strips on his card, his B2S odds and his "any year" odds at the position's six marks (strip).
points: the order the tab opens on since Dec 28 (plans/order.md, order.py): his odds at the position's six marks, each times the points it adds. An order, not a projection.
Projected points (Dec 31, J130, scripts/backtests/b2s_forms): read off the same odds, at every mark from "he has a season that counts" to 30 (curve, project). The middle outcome: half the time he does better, half worse. A quarterback also gets
his chance to have a season that counts and the middle if he does, because one number for a man who either starts or never plays fits neither. Until then a straight line (scripts/predraft/b2s_proj.py's) gave the average of the two.
"""
import json, os, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft")); import mended, rbte_model as RT, b2s_proj as BP, qb_model as QB      # the live code
import pos_model as PM, wr_model_v3 as W
from seasons import FLOOR as FIRST, THREE as LAST
OLD = (2005, 2010)
SPEC = {"QB": dict(head=20, second=16, top=24, tiers=PM.SPEC["QB"]["tiers"]), "RB": dict(head=14, second=12, top=16, tiers=PM.SPEC["RB"]["tiers"]),
        "WR": dict(head=14, second=12, top=16, tiers=W.TIERS), "TE": dict(head=12, second=10, top=14, tiers=PM.SPEC["TE"]["tiers"])}
SIX = {"QB": [16, 18, 20, 22, 24, 26], "RB": [10, 12, 14, 16, 18, 20], "WR": [10, 12, 14, 16, 18, 20], "TE": [8, 10, 12, 14, 16, 18]}      # the tier matrix's six marks (make_beta_json.MARKS); `points` adds up what his odds at each are worth: the first mark's points, then the step to each next one (NUMBERS.md N255)
CURVE, REACHED = [.01, *range(1, 31)], 3      # the marks his projected points are read off: .01 = a season that counts at all (7+ games, a quarterback 8+); two quarterbacks have averaged 30 or more, too few for a mark. A mark fewer than three men of the fit reached counts as never reached (NUMBERS.md N321)
lines = []; OUT = {}
def say(s=""): print(s); lines.append(s)
def live(p):
    d = json.load(open(os.path.join(ROOT, "data", f"predraft-{p.lower()}.json"))); f = pd.DataFrame(d["rows"], columns=d["fields"]); f["pick"] = f.pk.where(f.pk.notna(), f.bd).astype(float); return f[f.pick.notna()].reset_index(drop=True), d


def frame(pos, filled=True):
    """the live file's rows and inputs, with results from this folder's inputs file; filled=False: quarterbacks' rushing shares as the college files have them, the nine small schools blank (J155's own "before"); 2005-2010, which the live files don't have, on this folder's inputs"""
    f, d = live(pos); I = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_inputs.csv")); assert I.yr.is_monotonic_increasing, pos; f = f.drop(columns=["wt"] if pos == "WR" else [])      # in order: what older classes lack is filled by row number below
    # (Dec 25) a class still on the mock boards moves most mornings and has no results: its rows are the live file's, with the school and status by name. Asked to match the inputs
    # file pick for pick, as the drafted classes must, it stopped this file, and with it the Tuesday job of the Rookies 2.0 tab, from the first board after that file was built (Dec 23)
    # (Dec 31) and so is a class that has been drafted since that file was built (it has them as "projected" until its next build): real picks, no results yet. Until then the day after the NFL draft stopped this file, wr-model.yml's test
    # and, in September, the Rookies 2.0 tab. A class the file does have as drafted still has to match pick for pick
    last = I.yr[I.status != "projected"].max(); board, f, who, I = f[f.yr > last], f[f.yr <= last], I[I.yr > last], I[I.yr <= last]
    D = I.merge(f, on=["yr", "pick"], how="left", suffixes=("", "_l")); new = D.yr >= FIRST; assert D[new].n.notna().all() and new.sum() == len(f), (pos, "the live file and the results file don't line up")
    board = board.merge(who[["yr", "name", "college", "last_college", "status"]].drop_duplicates(["yr", "name"]).rename(columns={"name": "n"}), on=["yr", "n"], how="left"); board["status"] = np.where(board.st == "proj", "projected", "drafted")
    D = pd.concat([D, board.rename(columns={c: f"{c}_l" for c in board if f"{c}_l" in D})], ignore_index=True); new = D.yr >= FIRST; D["fresh"] = D.yr > last; lp = np.log(D.pick)      # fresh: not in the inputs file as he is now
    if pos == "RB":
        who = list(zip(D["name"].where(D["name"].notna(), D.n), D.yr)); rs = "rs_l" if "rs_l" in D else "rs"
        for c, m in (("nf", mended.NO_FORTY), (rs, mended.CATCH_SHARE)): D[c] = [m.get(w, v) for w, v in zip(who, D[c])]
    if pos == "WR": J = W.load(os.path.join(HERE, "wr_inputs.csv")); D["ed"] = D.flag_early_declare.where(new & D.flag_early_declare.notna(), D.ed); D["ed"], D["eb"] = D.ed.where(new, J.ed), D.eb.where(new, J.eb); X = [np.log(D.rk.where(new, D["rank"]) + 2), D.ed, D.eb]; c = "p14"
    if pos == "RB":      # no forty on file yet: its expected value for his pick, and the Day 3 cut fades in for a pick that isn't made yet, as rbte_model.build does
        m, P = d["model"], PM.load("RB"); nf = D.nf.where(new, P.no_forty).astype(float); nf = nf.where(nf.notna(), 1 / (1 + np.exp(-(m["nf"]["intercept"] + m["nf"]["coef"] * lp)))); a, b = m["d3_ramp"]; d3 = np.where(D.st == "proj", ((D.pick - a) / (b - a)).clip(0, 1), D.pick > m["d3_from"]); X = [lp, (D.rs_l / 100).where(new, P.rs) if "rs_l" in D else (D.rs / 100).where(new, P.rs), nf * d3]; c = "ph"
    if pos == "TE": P = PM.load("TE"); wt = D.wt_l.where(new, P.wt).astype(float); D["wt"], D["share"] = wt, D.ms_l.where(new, P.ms) if "ms_l" in D else D.ms.where(new, P.ms); X = [lp, (wt - RT.TE_HEAVY).clip(lower=0), D.share.clip(upper=RT.TE_CAP)]; c = "ph"
    if pos == "QB":
        P = PM.load("QB"); got = [mended.RUSH_SHARE.get(w) if filled else None for w in zip(D["name"].where(D["name"].notna(), D.n), D.yr)]; assert not filled or sum(v is not None for v in got) == len(mended.RUSH_SHARE), "a small-school quarterback isn't found"
        D["ty"] = [t if v is None or pd.notna(c) else QB.qtype(v / 100) for v, c, t in zip(got, D.cs, D.ty)]; D["cs"] = [c if v is None or pd.notna(c) else v for v, c in zip(got, D.cs)]      # the fact his row shows too
        D["share"] = (D.cs / 100).where(new, P.rush_share); X = [lp, D.share]; c = "ph"
    D["X"] = list(np.column_stack([np.asarray(x, float) for x in X])); D["now"], D["now_tier"] = D[c], D.tier; D = D.drop(columns=["tier"])
    if pos == "RB": out = np.array([w in mended.FULLBACKS for w in who]); assert out.sum() == len(mended.FULLBACKS), "a fullback isn't found"; D = D[~out].reset_index(drop=True)
    return D, d


def odds(pos, T, Q, label, marks):
    """the live form fit to one label on T: odds for Q at each mark, never rising with the mark"""
    X, Y = np.stack(T.X.values), np.stack(Q.X.values); b = T[f"best_{label}"].values
    if pos == "RB":
        n, nan = len(X), np.full(len(Y), np.nan); tr = np.arange(n + len(Y)) < n
        o, _, _, _ = RT.calibrated(np.vstack([X, Y]), np.r_[np.log1p(T.best_two.values), nan], np.r_[T.yr.values, Q.yr.values + 1000], [np.r_[(b >= k - 1e-9) * 1.0, nan] for k in marks], tr, ~tr); return np.minimum.accumulate(np.column_stack(o) / 100, 1)
    P = []
    for k in marks:
        y = b >= k - 1e-9; c = [0, 1] if pos == "TE" and k <= 12 else list(range(X.shape[1])); s = RT.zfit(X[:, c])      # zfit: the live median fill and scales
        P.append(LogisticRegression(C=.2 if pos == "WR" else .3, max_iter=2000).fit(RT.zapp(X[:, c], s), y).predict_proba(RT.zapp(Y[:, c], s))[:, 1]) if y.any() else P.append(np.zeros(len(Y)))      # a mark nobody in the fit has reached is a plain 0 (only the top marks of `points` get there)
    return np.minimum.accumulate(np.column_stack(P), 1)


def strip(P, six, pins):
    """his chances at six marks, for his card's strips (J127, scripts/backtests/strip_odds). pins: the marks the page shows elsewhere (his tier's odds, starter, top; "any year"), put in as they stand there; the marks around
    them are held between their neighbours. A fit a mark can cross: without this, 21 quarterbacks' 20+ box would have read up to .7 of a point under their odds"""
    P = np.array(P, float); at = {six.index(k): np.asarray(v, float) for k, v in pins.items()}
    for i in range(len(six)): lo, hi = [j for j in at if j >= i], [j for j in at if j <= i]; P[:, i] = at[i] if i in at else np.clip(P[:, i], at[min(lo)] if lo else 0, at[max(hi)] if hi else 100)
    return P


def curve(T): return [k for k in CURVE if (T.best_two.values >= k - 1e-9).sum() >= REACHED]


def project(p, marks):
    """one man's projected points from his chances at `marks` (curve's: .01 first, then 1, 2, 3 ...; none at the mark after the last) -> the middle of all his outcomes (0 when he more likely has no season that counts), his chance
    to have one, and the middle if he does. Between two marks a straight line"""
    x, p = [0, *marks[1:], marks[-1] + 1], [*map(float, p), 0.0]
    def at(q):
        if p[0] <= q: return 0.0
        j = next(j for j in range(1, len(p)) if p[j] <= q); return x[j - 1] + (p[j - 1] - q) / (p[j - 1] - p[j]) * (x[j] - x[j - 1])
    return at(.5), p[0], at(p[0] / 2)


def b2_inputs(pos, D):
    """J130's "today's line" (scripts/backtests/b2s_forms/lab.py), which the page showed until Dec 31 2026; nothing here uses it now. What it goes by (scripts/predraft/b2s_proj.py's inputs, for its ridge): his place among the receivers, Breakout Score and early breakout; pick and share of the catches, the yards, the rushing. A quarterback's is aimed at his best single season"""
    X = np.stack(D.X.values); return np.column_stack({"WR": lambda: [np.log(D.rk.astype(float) + 2), D.bsp.astype(float), D.eb.astype(float)], "RB": lambda: [X[:, 0], X[:, 1]], "TE": lambda: [X[:, 0], D.share.astype(float)], "QB": lambda: [X[:, 0], X[:, 1]]}[pos]())


def held(A, f): return np.vstack([f(A[A.yr != y], A[A.yr == y]) for y in sorted(A.yr.unique())])


def position(pos):
    S = SPEC[pos]; h, s2, t = S["head"], S["second"], S["top"]; M = [s2, h, t]; D, d = frame(pos); A = D[D.yr.between(FIRST, LAST)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); N, O = D[D.yr > LAST].reset_index(drop=True), D[D.yr.between(*OLD)].reset_index(drop=True); F = pd.concat([A, N], ignore_index=True); f = lambda label, m: lambda T, Q: odds(pos, T, Q, label, m)
    two, any_ = np.vstack([held(A, f("two", M)), f("two", M)(A, N)]), np.vstack([held(A, f("any", [h])), f("any", [h])(A, N)])[:, 0]; col = {k: 100 * two[:, j] for j, k in enumerate(M)}
    # (Dec 31) the odds, the "any year" odds and the projection are this file's own fits, all three. Until then the quarterbacks' odds, the receivers' and tight ends' "any year" and everybody's projection were copied from the original model's
    # files, so they learned from other classes than the rest once DONE moved, and what mended.py puts right never reached them
    if pos == "QB": say(f"QB: this fit is within {np.abs(col[h] - F.ph.values).max():.2f} points of the original model's file (the same form; that one learned from classes to {d['last_b2s']} and has the {len(mended.RUSH_SHARE)} small-school rushing shares blank)")
    slot = W.draft_only if pos == "WR" else PM.others(pos)["draft slot"]; Z = lambda B: (W.on(W.load(os.path.join(HERE, "wr_inputs.csv")), "two") if pos == "WR" else PM.on(PM.load(pos), "two")).merge(B[["yr", "pick"]], on=["yr", "pick"]).sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); ja = (W.MARKS if pos == "WR" else PM.SPEC[pos]["marks"]).index(h); m = N.fresh.values.astype(bool); a0, o0 = Z(A), Z(O); n0 = N.loc[~m, ["yr", "pick"]].merge(Z(N[~m]), on=["yr", "pick"], how="left")
    # (Dec 25, Gemini) a class still on the mock boards: his pick and rank as they are now. The inputs file has them as they were, and anyone who had moved got the middle rookie's odds
    up = N.loc[m, ["yr", "pick"]].assign(rank=N.rk[m].astype(float)); up["lp"], up["lr"], up["sq"] = np.log(up.pick), np.log(up["rank"] + 2), np.sqrt(up.pick); assert (np.diff(m * 1) >= 0).all(); n0 = pd.concat([n0, up], ignore_index=True)
    sl = np.r_[(W.held_out if pos == "WR" else PM.held_out)(a0, slot)[:, ja], slot(a0, n0)[:, ja]]
    def points(T, Q): ks = curve(T); return np.array([project(p, ks) for p in odds(pos, T, Q, "two", ks)])
    mid, plays, if_plays = np.vstack([held(A, points), points(A, N)]).T; assert np.isfinite([mid, plays, if_plays]).all() and (plays >= two.max(1) - 1e-9).all(), pos      # projected points: each finished class by a fit without it. His chance to play is never under his odds
    b6, c6 = (np.vstack([held(A, f(k, SIX[pos])), f(k, SIX[pos])(A, N)]) for k in ("two", "any"))
    R = pd.DataFrame(dict(pos=pos, yr=F.yr, name=F.n, pick=F.pick, rd=F.rd_l if "rd_l" in F else F.rd, school=[next((x for x in q if isinstance(x, str)), "") for q in zip(F.last_college, F.college)], status=F.status, best_two=F.best_two, best_any=F.best_any, best_any_year=F.best_any_year, tier=[next(n for n, c in S["tiers"].items() if x >= c) for x in col[h]], p_head=col[h], p_second=np.maximum(col[s2], col[h]), p_top=np.minimum(col[t], col[h]), p_any=np.maximum(100 * any_, col[h]), projected=mid.round(1), plays=100 * plays, if_plays=if_plays.round(1), slot=100 * sl, now=F.now, now_tier=F.now_tier, points=b6 @ np.r_[SIX[pos][0], np.diff(SIX[pos])]))
    S6 = strip(100 * b6, SIX[pos], {s2: R.p_second, h: R.p_head, t: R.p_top}); C6 = np.maximum(strip(100 * c6, SIX[pos], {h: R.p_any}), S6); assert (np.diff(S6) <= 1e-9).all() and (np.diff(C6) <= 1e-9).all(), pos
    for q, V in (("b", S6), ("c", C6)): R[[f"{q}{i + 1}" for i in range(6)]] = V
    if pos == "TE": F["ms100"] = 100 * F.share
    for k, c in {"WR": dict(rk="rk", ed="ed", bo="bo"), "RB": dict(rs="rs_l" if "rs_l" in F else "rs", nf="nf"), "TE": dict(ms="ms100", wt="wt"), "QB": dict(ru="cs", ty="ty")}[pos].items(): R[k] = F[c].values      # what an opened row shows: the live inputs
    # how it does: classes 2011 to LAST held out, and the older classes
    y, yo, n = A.best_two.values, O.best_two.values, len(A); e = lambda y, p: float(PM.loss((y >= h - 1e-9) * 1.0, p).mean()); auc = lambda y, p, k: round(roc_auc_score(y >= k - 1e-9, p), 3); o2 = f("two", M)(A, O)[:, M.index(h)]; os_ = slot(a0, o0)[:, ja]; order = O.sort_values(["yr", "pick"], kind="stable").index; o2 = o2[order]; yo = yo[order]
    G = dict(auc=dict(b2s=[auc(y, R.p_head[:n], h), auc(y, R.p_second[:n], s2)], now=[auc(y, A.now, h), auc(y, A.now, s2)], slot=[auc(y, -(A.rk if pos == "WR" else A.pick), k) for k in (h, s2)]), n=n)      # draft order with no fit, the site's own rule since Dec 9 (How it works: a receiver's slot among receivers, else his pick). A fit a class lost it up to .022: each one moves its whole class up or down
    if pos == "QB": del G["auc"]["now"]
    say(f"\n{pos}, classes {FIRST}-{LAST}, each held out: {n} players, {int((y >= h - 1e-9).sum())} at {h}+. Error at {h}+: retrained {e(y, R.p_head[:n].values / 100):.4f}, draft slot alone {e(y, sl[:n]):.4f}. AUC {h}+ / {s2}+: " + ", ".join(f"{dict(b2s='retrained', now='live odds as they are', slot='draft order')[k]} {v[0]:.3f} / {v[1]:.3f}" for k, v in G["auc"].items()))
    for q in S["tiers"]: g = R[:n][R.tier[:n] == q]; say(f"  {q:12s} {S['tiers'][q]:>4}%+  n {len(g):3d}  said {g.p_head.mean():3.0f}%  hit {int((g.best_two >= h - 1e-9).sum()):2d}  starter {int(((g.best_two < h - 1e-9) & (g.best_two >= s2 - 1e-9)).sum()):2d}  bust {int((g.best_two < s2 - 1e-9).sum()):3d}  any year {int((g.best_any >= h - 1e-9).sum()):2d}")
    top = S["tiers"]["Blue Chip"] / 100; m = int((o2 >= top).sum()); hit = lambda p: int((yo[np.argsort(-p, kind="stable")[:m]] >= h - 1e-9).sum()); G["older"] = dict(classes=list(OLD), n=m, hits=hit(o2), slot=hit(os_)); say(f"  classes {OLD[0]}-{OLD[1]}, never trained on ({len(yo)} players, {int((yo >= h - 1e-9).sum())} at {h}+): {hit(o2)} of its {m} Blue Chips hit, {hit(os_)} of the first {m} by draft slot")
    G["live"] = d["version"]; G["board"] = d["current"]["board"]; OUT[pos] = G; return R


if __name__ == "__main__":
    say("The live prospect models retrained on B2S . live_on_b2s.py"); T = pd.concat([position(p) for p in SPEC], ignore_index=True)
    for c in ("p_head", "p_second", "p_top", "p_any", "slot", "plays", *(f"{q}{i}" for q in "bc" for i in range(1, 7))): T[c] = T[c].round(6)      # (Dec 31) six places, not three: the page rounds down, and a 3.29959 saved as 3.3 showed 3.3 where the add-a-prospect box, which works it out itself, had 3.2
    T["points"] = T.points.round(6)      # six here too (Dec 31): 2.70497 saved as 2.705 came out as 2.71 on the page and 2.70 in the box
    T.to_csv(os.path.join(HERE, "live_on_b2s.csv"), index=False); json.dump(OUT, open(os.path.join(HERE, "live_on_b2s.json"), "w"), indent=1); open(os.path.join(HERE, "live_on_b2s.txt"), "w").write("\n".join(lines) + "\n")
