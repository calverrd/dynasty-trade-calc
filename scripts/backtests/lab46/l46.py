"""Lab 46: challenger models for best-two-seasons PPG (B2S), WR / RB / TE. Plan and pass rule written before any run
(lab46_plan_b2s_challengers.txt; summarised in the README). Usage: python3 l46.py [WR RB TE] (step 0 runs first).
Models: S0 the shipped projection (scripts/predraft/b2s_proj.py: ridge alpha 1 on WR lr + bsp + eb, RB lp + rs,
TE lp + ms); D0 draft capital alone; C1 ridge on every pre-draft input (alpha by inner leave-one-class-out); C2
gradient-boosted trees on the same inputs (fixed settings, draft capital monotone); C3 S0 with a spline on draft
capital; C4 the mean of C1 and C2. Inputs per position: FEATS below (pre-draft only)."""
import json, os, sys, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.preprocessing import SplineTransformer

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
from wr_model import norm  # noqa: E402

B5 = 5000
RNG = np.random.default_rng(4601)
SHIP = {"WR": ["lr", "bsp", "eb"], "RB": ["lp", "rs"], "TE": ["lp", "ms"]}
ANCHOR = {"WR": "lr", "RB": "lp", "TE": "lp"}
ODDS = {"WR": (("up", "p14", "14+"), ("safe", "p12", "12+")), "RB": (("up", "ph", "15+"), ("safe", "p2", "12+")),
        "TE": (("safe", "ph", "12+"), ("up", "p2", "17+"))}
# every pre-draft input for the position (capital first: these get the monotone constraint in C2); PROD get a missing flag
FEATS = {
    "WR": dict(cap=["lr", "log_pick"], prod=["bsp", "v3", "best_ypta", "final_ypta", "best_yard_share", "final_yard_share",
               "best_target_share", "college_rush_capped"], other=["eb", "ed", "draft_age", "college_seasons", "wt", "ht",
               "speed_score", "bmi", "no_forty", "teammate_dc"]),
    "RB": dict(cap=["lp", "log_rank"], prod=["rs", "best_rec_share", "best_target_share", "best_yard_share", "best_rush_share",
               "best_scrim_pg", "best_yds_per_team_play", "final_yard_share"], other=["nf_d3", "no_forty", "draft_age",
               "early_declare", "college_seasons", "breakout_age", "wt", "ht", "speed_score", "bmi", "teammate_dc"]),
    "TE": dict(cap=["lp", "log_rank"], prod=["ms", "best_ypta", "best_yard_share", "final_yard_share", "best_target_share"],
               other=["heavy", "draft_age", "early_declare", "college_seasons", "breakout_age", "wt", "ht", "speed_score",
               "hass", "bmi", "no_forty", "teammate_dc"]),
}


def frame(pos):
    d = json.load(open(os.path.join(ROOT, "data", f"predraft-{pos.lower()}.json")))
    R = pd.DataFrame([dict(zip(d["fields"], r)) for r in d["rows"]])
    S = R[R.b2s.notna() & (R.st == "oof")].copy().reset_index(drop=True)
    S["lr"] = np.log(S.rk.astype(float) + 2) if "rk" in S else np.nan
    S["lp"] = np.log(S.ep.astype(float)) if "ep" in S else np.nan
    for c in ("bsp", "rs", "ms", "eb", "ed", "bo", "wt", "ht"):
        if c in S:
            S[c] = S[c].astype(float)
    ds = pd.read_csv(os.path.join(ROOT, "data", "predraft_dataset.csv"))
    ds = ds[ds.pos == pos].copy()
    ds["k"] = ds.name.map(norm) + "|" + ds.yr.astype(int).astype(str)
    S["k"] = S.n.map(norm) + "|" + S.yr.astype(int).astype(str)
    keep = [c for c in ds.columns if c not in ("name", "pos", "yr", "wt", "ht", "safe", "up", "b2s", "pick", "rd", "gsis", "pfr",
                                                "birth", "school", "outcome_src", "match", "combine", "forty")]
    S = S.merge(ds[keep].drop_duplicates("k"), on="k", how="left")
    S["b2s"] = S.b2s.astype(float)
    S["up"], S["safe"] = S.up.astype(float), S.safe.astype(float)
    if pos == "WR":   # breakout age as a number, none found / no data at 0 (lab 45's V3; the centre is set per fold below)
        S["v3_raw"] = np.where(S.bo.notna() & (S.bo < 23.9), np.clip(S.bo, 18.5, 22.5), np.nan)
        S["ed"] = S.ed.astype(float)
    if pos == "RB":
        S["nf_d3"] = S.no_forty.astype(float) * (S.pk.astype(float) > 105).astype(float)
    if pos == "TE":
        S["heavy"] = (S.wt - 258).clip(lower=0)
    return S


def design(S, pos, cols, tr):
    """matrix for cols; v3 centred on the training rows' found breakouts; missing flags for production inputs"""
    out, names = [], []
    for c in cols:
        if c == "v3":
            mu = np.nanmean(S.v3_raw.values[tr])
            out.append(np.where(np.isnan(S.v3_raw.values), 0.0, mu - S.v3_raw.values)); names.append("v3")
        else:
            out.append(S[c].astype(float).values); names.append(c)
    return np.column_stack(out), names


def ridge_fit_pred(X, y, tr, te, alpha):
    imp = np.nanmedian(X[tr], 0)
    imp = np.where(np.isnan(imp), 0, imp)
    Z = np.where(np.isnan(X), imp, X)
    mu, sd = Z[tr].mean(0), Z[tr].std(0) + 1e-9
    m = Ridge(alpha=alpha).fit((Z[tr] - mu) / sd, y[tr])
    return m.predict((Z[te] - mu) / sd)


def with_flags(X, names, pos):
    prod = set(FEATS[pos]["prod"]) | ({"v3"} if pos == "WR" else set())
    fl = [np.isnan(X[:, i]).astype(float) for i, n in enumerate(names) if n in prod and n != "v3"]
    if pos == "WR":
        fl.append(np.isnan(frame_cache[pos].v3_raw.values).astype(float))
    return np.column_stack([X] + fl) if fl else X


frame_cache = {}


def model_pred(S, pos, name, tr, te):
    y = S.b2s.values
    if name == "S0":
        X, _ = design(S, pos, SHIP[pos], tr); return ridge_fit_pred(X, y, tr, te, 1.0)
    if name == "D0":
        X, _ = design(S, pos, [ANCHOR[pos]], tr); return ridge_fit_pred(X, y, tr, te, 1.0)
    allc = FEATS[pos]["cap"] + FEATS[pos]["prod"] + FEATS[pos]["other"]
    if name == "C1":
        X, nm = design(S, pos, allc, tr); X = with_flags(X, nm, pos)
        yrs = S.yr.values
        best, ba = None, None
        for a in (0.3, 1, 3, 10, 30, 100):
            err = 0.0
            for c in sorted(set(yrs[tr])):
                itr, ite = tr & (yrs != c), tr & (yrs == c)
                err += ((np.maximum(ridge_fit_pred(X, y, itr, ite, a), 0) - y[ite]) ** 2).sum()
            if best is None or err < best:
                best, ba = err, a
        return ridge_fit_pred(X, y, tr, te, ba)
    if name == "C2":
        X, nm = design(S, pos, allc, tr)
        cst = [-1 if n in FEATS[pos]["cap"] else 0 for n in nm]
        m = HistGradientBoostingRegressor(loss="squared_error", max_leaf_nodes=4, learning_rate=0.05, max_iter=300,
                                          min_samples_leaf=20, l2_regularization=1.0, monotonic_cst=cst, random_state=0)
        m.fit(X[tr], y[tr]); return m.predict(X[te])
    if name == "C3":
        X, nm = design(S, pos, SHIP[pos], tr)
        a = X[:, 0:1]
        st = SplineTransformer(n_knots=4, degree=3, knots="quantile", include_bias=False).fit(np.where(np.isnan(a[tr]), np.nanmedian(a[tr]), a[tr]))
        sp = st.transform(np.where(np.isnan(a), np.nanmedian(a[tr]), a))
        return ridge_fit_pred(np.column_stack([sp, X[:, 1:]]), y, tr, te, 1.0)
    if name == "C4":
        return (model_pred(S, pos, "C1", tr, te) + model_pred(S, pos, "C2", tr, te)) / 2
    raise ValueError(name)


def held(S, pos, name, walk_from=None):
    yrs = S.yr.values.astype(int)
    p = np.full(len(S), np.nan)
    for c in sorted(set(yrs)):
        if walk_from is not None and c < walk_from:
            continue
        te = yrs == c
        tr = (yrs < c) if walk_from is not None else (yrs != c)
        p[te] = np.maximum(model_pred(S, pos, name, tr, te), 0)
    return p


def boot(S, base, new, f):
    k = ~np.isnan(base) & ~np.isnan(new)
    d = pd.DataFrame({"yr": S.yr.values[k], "b": f(base[k], k), "n": f(new[k], k)})
    per, cnt = d.groupby("yr")[["b", "n"]].sum(), d.groupby("yr").size()
    cl = per.index.values
    dr = np.array([(per.loc[p, "n"].sum() - per.loc[p, "b"].sum()) / cnt.loc[p].sum() for p in (RNG.choice(cl, len(cl), replace=True) for _ in range(B5))])
    q = lambda x: np.percentile(dr, x)
    return (per.n.sum() - per.b.sum()) / cnt.sum(), q(5), q(95), q(1.25), q(98.75), int((per.n < per.b - 1e-12).sum()), len(cl)


def within_rank(S, p):
    v = [spearmanr(g.b2s, p[g.index])[0] for _, g in S.groupby("yr") if len(g) >= 5 and np.nanstd(p[g.index]) > 0]
    return float(np.mean(v))


def odds_from_scores(S, pos, name, ycol):
    """held-out P(mark) from a model's B2S score: inner leave-one-class-out scores inside the training classes ->
    logistic on the score -> applied to the held-out class's score (as the RB odds already do)"""
    yrs = S.yr.values.astype(int); y = S[ycol].values
    out = np.full(len(S), np.nan)
    for c in sorted(set(yrs)):
        te, tr = yrs == c, yrs != c
        inner = np.full(len(S), np.nan)
        for c2 in sorted(set(yrs[tr])):
            ite, itr = tr & (yrs == c2), tr & (yrs != c2)
            inner[ite] = model_pred(S, pos, name, itr, ite)
        score_te = model_pred(S, pos, name, tr, te)
        lr = LogisticRegression(C=1.0).fit(inner[tr].reshape(-1, 1), y[tr].astype(int))
        out[te] = lr.predict_proba(score_te.reshape(-1, 1))[:, 1] * 100
    return out


def ll(p, y):
    p = np.clip(p / 100, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def step0(pos):
    S = frame_cache[pos]
    p = held(S, pos, "S0")
    d = json.load(open(os.path.join(ROOT, "data", "predraft-b2s.json")))["pos"][pos]
    J = {(norm(n), int(y)): v for n, y, v in d["rows"]}
    diff = np.array([abs(round(p[i], 1) - J[(norm(r.n), int(r.yr))]) for i, r in enumerate(S.itertuples()) if (norm(r.n), int(r.yr)) in J])
    print(f"step 0 {pos}: {len(S)} settled, {len(diff)} matched; max |diff| {diff.max():.2f}; within 0.1: {np.mean(diff <= 0.1001):.1%}; "
          f"shipped grade rank {d['grade']['rank']} / MAE {d['grade']['mae']}, rebuilt rank {within_rank(S, p):.3f} / MAE {np.mean(np.abs(p - S.b2s.values)):.2f}")
    return diff.max() <= 0.11


def run(pos):
    S = frame_cache[pos]
    y = S.b2s.values
    se = lambda p, k: (p - y[k]) ** 2
    res = {m: held(S, pos, m) for m in ("S0", "D0", "C1", "C2", "C3", "C4")}
    wf = {m: held(S, pos, m, 2016) for m in ("S0", "C1", "C2", "C3", "C4")}
    print(f"\n=== {pos}: {len(S)} settled drafted players, classes {S.yr.min()}-{S.yr.max()}, mean B2S {y.mean():.2f} ===")
    print(f"{'model':>4} {'MSE':>7} {'MAE':>5} {'rank':>6} | change in MSE vs S0 each class held out (90%; 97.5%), classes better | walk-forward MSE change")
    s0 = res["S0"]
    for m in ("S0", "D0", "C1", "C2", "C3", "C4"):
        p = res[m]
        line = f"{m:>4} {np.mean((p - y) ** 2):7.3f} {np.mean(np.abs(p - y)):5.2f} {within_rank(S, p):6.3f}"
        if m != "S0":
            d, l90, h90, l975, h975, bt, nc = boot(S, s0, p, se)
            line += f" | {d:+.3f} ({l90:+.3f} to {h90:+.3f}; {l975:+.3f} to {h975:+.3f}), {bt} of {nc}"
            if m in wf:
                dw = boot(S, wf["S0"], wf[m], se)
                line += f" | {dw[0]:+.3f} ({dw[1]:+.3f} to {dw[2]:+.3f}), {dw[5]} of {dw[6]}"
                ok = h975 < 0 and dw[0] < 0 and within_rank(S, p) >= within_rank(S, s0)
                line += f"  -> {'PASS' if ok else 'no'}"
        print(line)
    # calibration by projected band, best challenger by held-out MSE
    best = min(("C1", "C2", "C3", "C4"), key=lambda m: np.mean((res[m] - y) ** 2))
    print(f"calibration by projected band (S0 | {best}): " + "; ".join(
        f"{lo}-{hi if hi < 99 else ''}: " + " | ".join(f"{np.mean(y[(p >= lo) & (p < hi)]):.1f} of {np.mean(p[(p >= lo) & (p < hi)]):.1f} (n {int(((p >= lo) & (p < hi)).sum())})" for p in (s0, res[best]))
        for lo, hi in ((0, 3), (3, 6), (6, 9), (9, 12), (12, 99))))
    # implied hit odds vs the site's held-out odds
    d = json.load(open(os.path.join(ROOT, "data", f"predraft-{pos.lower()}.json"))); fi = d["fields"]
    site = {(norm(r[fi.index("n")]), int(r[fi.index("yr")])): r for r in d["rows"]}
    for ycol, scol, lab in ODDS[pos]:
        yy = S[ycol].values
        sp = np.array([float(site[(norm(r.n), int(r.yr))][fi.index(scol)]) for r in S.itertuples()])
        parts = [f"site {np.mean(ll(sp, yy)):.4f}"]
        for m in ("S0", best):
            parts.append(f"{m}-implied {np.mean(ll(odds_from_scores(S, pos, m, ycol), yy)):.4f}")
        print(f"implied odds, log loss at {lab} (same {len(S)} players, classes held out): " + ", ".join(parts))
    return res


if __name__ == "__main__":
    for pos in (sys.argv[1:] or ["WR", "RB", "TE"]):
        frame_cache[pos] = frame(pos)
        if not step0(pos):
            print(f"step 0 failed for {pos}: stopping before any test"); continue
        run(pos)
