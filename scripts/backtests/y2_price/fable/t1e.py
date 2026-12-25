"""The live rookie model's own inputs (forms.py SPEC 'live'), refit walk-forward and with the class left out. Classes 2011-2023 only."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, numpy as np, pandas as pd
from scipy.stats import t as T_, spearmanr
from sklearn.linear_model import LogisticRegression
ODDS = _P.BT + "/rookies_v2"; RAW = _P.RAW
d = pd.read_pickle(sys.argv[1]); assert d.yr.max() <= 2023; C = sorted(d.yr.unique()); POS = ["QB", "RB", "WR", "TE"]; HIT = dict(QB=20, RB=14, WR=14, TE=12)
clip = lambda p: np.clip(p, .005, .995); lgt = lambda p: np.log(clip(p) / (1 - clip(p))); ll = lambda y, p: -(y * np.log(clip(p)) + (1 - y) * np.log(1 - clip(p)))
def tr(v, k=1): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5 if len(v) > 1 else np.nan; return f"{v.mean():+.{k}f} [{v.mean()-h:+.{k}f}, {v.mean()+h:+.{k}f}] {int((v>0).sum())}/{len(v)}"
H = pd.concat([pd.read_csv(f"{ODDS}/{p.lower()}_odds.csv").assign(pos=p) for p in POS], ignore_index=True); H = H[(H.games >= 2) & (H.yr <= 2023)].reset_index(drop=True)
H["nx"] = np.where(H.pos == "QB", H[["y2", "y3"]].max(axis=1), (H.y2 + H.y3) / 2); H["hit"] = (H.nx >= H.pos.map(HIT) - 1e-9) * 1
dp = pd.read_csv(f"{RAW}/draft_picks.csv", low_memory=False); dp["position"] = dp.position.replace({"FB": "RB", "HB": "RB"}); dp = dp[dp.season.between(2011, 2023) & dp.position.isin(POS)][["season", "pick", "position", "gsis_id"]].rename(columns=dict(season="yr", position="pos"))
W = pd.concat([pd.read_csv(f"{RAW}/stats_player_week_{y}.csv", usecols=["player_id", "season", "week", "season_type", "targets", "receptions", "receiving_yards", "receiving_tds"], low_memory=False) for y in range(2011, 2024)]); W = W[W.season_type == "REG"].merge(dp, left_on=["player_id", "season"], right_on=["gsis_id", "yr"])
U = W.groupby(["yr", "pos", "pick"]).agg(tgt=("targets", "sum"), rec=("receptions", "sum"), ryd=("receiving_yards", "sum"), rtd=("receiving_tds", "sum")).reset_index(); H = H.merge(U, on=["yr", "pos", "pick"], how="left").fillna(dict(tgt=0, rec=0, ryd=0, rtd=0))
tg = np.where(H.yr >= 2021, 17, 16); H["A"] = H.games / tg; H["U"] = np.where(H.pos == "WR", (2.2 * H.tgt + H.rec + .12 * H.ryd + .5 * H.rtd) / tg, H.tgt / tg); H["lp"] = np.log(H.pick); H["prior"] = H.draft_day
LIVE = dict(WR=["prior", "U", "A"], RB=["prior", "ppg", "A"], TE=["lp", "U", "A"], QB=["prior", "ppg", "A"]); CC = dict(WR=.3, RB=.3, TE=.3, QB=.03)
def fit(mode, swap=None):
    out = pd.Series(np.nan, index=H.index)
    for c in C:
        for p in POS:
            cols = [swap.get(x, x) for x in LIVE[p]] if swap else LIVE[p]; te = (H.yr == c) & (H.pos == p); trn = (H.pos == p) & ((H.yr <= c - 2) if mode == "walk" else (H.yr != c)); X = H.loc[trn, cols].values.astype(float); mu, sd = X.mean(0), X.std(0) + 1e-9
            out[te] = LogisticRegression(C=CC[p], max_iter=4000).fit((X - mu) / sd, H.hit[trn]).predict_proba((H.loc[te, cols].values.astype(float) - mu) / sd)[:, 1]
    return out
key = lambda g: list(zip(g.yr, g.pos, g.pick)); ix = {k: i for i, k in zip(H.index, key(H))}; rows = [ix[k] for k in key(d)]
z, e, yr = d.z.values, d.e.values, d.yr.values; price = d.price.values; dear = d.value_feb.values >= 1000; y = np.log((z + 50) / (e + 50)); wr = (d.pos == "WR").values
X0 = np.column_stack([np.log(d.value_feb) - 7] + [(d.pos == p) * 1.0 for p in POS[1:]])
def held(X):
    p = np.zeros(len(d))
    for c in C: m = yr == c; p[m] = LogisticRegression(C=1, max_iter=5000).fit(X[~m], d.hit.values[~m]).predict_proba(X[m])[:, 1]
    return p
def Bstat(g, cut=10):
    out = []; n = [0, 0]
    for c in C:
        a, b = (yr == c) & (g >= cut), (yr == c) & (g <= -cut); n[0] += a.sum(); n[1] += b.sum()
        if a.any() and b.any(): out.append(100 * (z[a].sum() / e[a].sum() - z[b].sum() / e[b].sum()))
    return np.array(out), n
def slope(g, mask):
    f = lambda idx, yy: np.linalg.lstsq(np.column_stack([g[idx] / 10] + [(yy == j) * 1.0 for j in np.unique(yy)]), y[idx], rcond=None)[0][0]; idx = np.flatnonzero(mask); b = f(idx, yr[idx]); rng = np.random.default_rng(5); bs = []; cl = np.unique(yr[mask])
    for _ in range(1500): pk = rng.choice(cl, len(cl)); i2 = np.concatenate([np.flatnonzero(mask & (yr == c)) for c in pk]); y2 = np.concatenate([np.full((mask & (yr == c)).sum(), j) for j, c in enumerate(pk)]); bs.append(f(i2, y2))
    lo, hi = np.percentile(bs, [5, 95]); pc = lambda v: 100 * (np.exp(v) - 1); return f"{pc(b):+.0f}% [{pc(lo):+.0f}, {pc(hi):+.0f}]"
def report(name, odds):
    g = 100 * (odds - price); a = 1000 * (ll(d.hit, price) - ll(d.hit, held(np.column_stack([X0, lgt(odds)])))); b, n = Bstat(g); rc = [spearmanr(g[dear & (yr == c)], y[dear & (yr == c)])[0] for c in C]
    print(f"\n{name}\n   correlation with our odds (log-odds) {np.corrcoef(lgt(odds), lgt(d.ours.values))[0,1]:.3f}, receivers {np.corrcoef(lgt(odds[wr]), lgt(d.ours.values[wr]))[0,1]:.3f}; log loss alone {ll(d.hit, odds).mean():.4f}; flagged the same way as ours: {int(((g>=10)&(d.gapm.values>=10)).sum())} of 29 MORE, {int(((g<=-10)&(d.gapm.values<=-10)).sum())} of 35 LESS")
    print(f"   A (x1000): {tr(a.groupby(d.yr).mean().values)}; by class {a.groupby(d.yr).mean().round(0).values}")
    print(f"   B: {tr(b)} ({n[0]} MORE, {n[1]} LESS); by class {b.round(0)}")
    print(f"   per 10 points of gap, dear men: {slope(g, dear)}; receivers {slope(g, dear & wr)}; others {slope(g, dear & ~wr)}; rank correlation by class {tr(np.array(rc)*100, 0)}")
    return g
print(f"price alone: log loss {ll(d.hit, price).mean():.4f}")
report("OUR ODDS (the file's livenext)", d.ours.values)
gl = report("LIVE INPUTS, CLASS LEFT OUT (my rebuild of the same idea, season-end rows only)", fit("loco").loc[rows].values)
gw = report("LIVE INPUTS, WALK-FORWARD (fit on classes finished by the decision date)", fit("walk").loc[rows].values)
sw = dict(prior="lp"); report("NFL PICK IN PLACE OF DRAFT-DAY ODDS, CLASS LEFT OUT", fit("loco", sw).loc[rows].values); gw2 = report("NFL PICK IN PLACE OF DRAFT-DAY ODDS, WALK-FORWARD (nothing in it saw a later class)", fit("walk", sw).loc[rows].values)
d["g_live_walk"], d["g_live_loco"], d["g_pick_walk"] = gw, gl, gw2; d.to_pickle(sys.argv[1].replace("_c.pkl", "_e.pkl"))
print("\nwalk-forward flags, live inputs: MORE " + ", ".join(f"{r.name_} {r.yr}" for r in d[gw >= 10].rename(columns=dict(name="name_")).itertuples()))
print("LESS " + ", ".join(f"{r.name_} {r.yr}" for r in d[gw <= -10].rename(columns=dict(name="name_")).itertuples()))
