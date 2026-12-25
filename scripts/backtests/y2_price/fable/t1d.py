"""Walk-forward stand-ins for our odds, and plain usage rules. Only classes 2011-2023 are read (rookie seasons 2011-2023)."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import t as T_, spearmanr
from sklearn.linear_model import LogisticRegression
ODDS = _P.BT + "/rookies_v2"; RAW = _P.RAW
d = pd.read_pickle(sys.argv[1]); assert d.yr.max() <= 2023; C = sorted(d.yr.unique()); POS = ["QB", "RB", "WR", "TE"]; HIT = dict(QB=20, RB=14, WR=14, TE=12)
clip = lambda p: np.clip(p, .005, .995); lgt = lambda p: np.log(clip(p) / (1 - clip(p))); ll = lambda y, p: -(y * np.log(clip(p)) + (1 - y) * np.log(1 - clip(p)))
def tr(v, k=1): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5 if len(v) > 1 else np.nan; return f"{v.mean():+.{k}f} [{v.mean()-h:+.{k}f}, {v.mean()+h:+.{k}f}] {int((v>0).sum())}/{len(v)}"
H = pd.concat([pd.read_csv(f"{ODDS}/{p.lower()}_odds.csv").assign(pos=p) for p in POS], ignore_index=True); H = H[(H.games >= 2) & (H.yr <= 2023)].reset_index(drop=True)
H["nx"] = np.where(H.pos == "QB", H[["y2", "y3"]].max(axis=1), (H.y2 + H.y3) / 2); H["hit"] = (H.nx >= H.pos.map(HIT) - 1e-9) * 1
print(f"training pool: {len(H)} rookies with 2+ games, classes {H.yr.min()}-{H.yr.max()}, {int(H.hit.sum())} hits; by position {H.groupby('pos').hit.agg(['size','sum']).T.to_dict()}")
# rookie-season usage from the weekly files
dp = pd.read_csv(f"{RAW}/draft_picks.csv", low_memory=False); dp["position"] = dp.position.replace({"FB": "RB", "HB": "RB"}); dp = dp[dp.season.between(2011, 2023) & dp.position.isin(POS)][["season", "pick", "position", "gsis_id"]].rename(columns=dict(season="yr", position="pos"))
cols = ["player_id", "season", "week", "season_type", "attempts", "passing_yards", "carries", "rushing_yards", "targets", "receptions", "receiving_yards", "receiving_tds", "rushing_tds", "passing_tds", "target_share", "air_yards_share", "wopr", "receiving_air_yards", "receiving_first_downs"]
W = pd.concat([pd.read_csv(f"{RAW}/stats_player_week_{y}.csv", usecols=cols, low_memory=False) for y in range(2011, 2024)]); W = W[W.season_type == "REG"]
W = W.merge(dp, left_on=["player_id", "season"], right_on=["gsis_id", "yr"])      # rookie seasons only
U = W.groupby(["yr", "pos", "pick"]).agg(g=("week", "size"), tgt=("targets", "sum"), rec=("receptions", "sum"), ryd=("receiving_yards", "sum"), rtd=("receiving_tds", "sum"), car=("carries", "sum"), ruyd=("rushing_yards", "sum"), rutd=("rushing_tds", "sum"), att=("attempts", "sum"), pyd=("passing_yards", "sum"), ptd=("passing_tds", "sum"), ts=("target_share", "mean"), wopr=("wopr", "mean"), fd=("receiving_first_downs", "sum")).reset_index()
for a, b in (("tgt_g", "tgt"), ("ryd_g", "ryd"), ("rec_g", "rec"), ("car_g", "car"), ("ruyd_g", "ruyd"), ("att_g", "att"), ("pyd_g", "pyd"), ("fd_g", "fd")): U[a] = U[b] / U.g
U["td_g"] = (U.rtd + U.rutd) / U.g; U["ts"] = U.ts.fillna(0); U["wopr"] = U.wopr.fillna(0)
H = H.merge(U, on=["yr", "pos", "pick"], how="left"); print("rookies with no weekly rows:", int(H.g.isna().sum())); H = H.fillna({c: 0 for c in U.columns if c not in ("yr", "pos", "pick")})
FEAT = {"box": lambda g, p: np.column_stack([np.log(g.pick) - 4, g.ppg / 10]),
        "usage": lambda g, p: np.column_stack([np.log(g.pick) - 4, g.games / 16] + {"QB": [g.pyd_g / 100, g.ruyd_g / 20, g.ppg / 10], "RB": [g.car_g / 10, g.tgt_g / 3, g.ruyd_g / 40, g.td_g], "WR": [g.tgt_g / 4, g.ryd_g / 30, g.ts * 5, g.td_g * 2], "TE": [g.tgt_g / 3, g.ryd_g / 20, g.ts * 5, g.td_g * 2]}[p])}
def standin(feat, mode, Cc=1.0):
    """odds for the 2018-2023 rookies; mode 'walk' = fit on classes whose Year 3 was over by the decision date (yr <= c-2); 'loco' = every other class of 2011-2023"""
    out = pd.Series(np.nan, index=H.index)
    for c in C:
        for p in POS:
            te = (H.yr == c) & (H.pos == p); trn = (H.pos == p) & ((H.yr <= c - 2) if mode == "walk" else (H.yr != c))
            if te.any(): out[te] = LogisticRegression(C=Cc, max_iter=5000).fit(FEAT[feat](H[trn], p), H.hit[trn]).predict_proba(FEAT[feat](H[te], p))[:, 1]
    return out
def pooled(mode, Cc=1.0):
    f = lambda g: np.column_stack([(g.pos == p) * 1.0 for p in POS[1:]] + [np.log(g.pick) - 4, g.games / 16] + [(g.pos == p) * g.ppg / 10 for p in POS]); out = pd.Series(np.nan, index=H.index)
    for c in C: te = H.yr == c; trn = (H.yr <= c - 2) if mode == "walk" else (H.yr != c); out[te] = LogisticRegression(C=Cc, max_iter=5000).fit(f(H[trn]), H.hit[trn]).predict_proba(f(H[te]))[:, 1]
    return out
S = {"theirs: box by position, walk-forward": standin("box", "walk"), "same form, class left out": standin("box", "loco"), "pooled box (one fit, all positions), walk-forward": pooled("walk"), "pooled box, class left out": pooled("loco"), "usage by position, walk-forward": standin("usage", "walk"), "usage, class left out": standin("usage", "loco")}
key = lambda g: list(zip(g.yr, g.pos, g.pick)); ix = {k: i for i, k in zip(H.index, key(H))}; rows = [ix[k] for k in key(d)]
z, e, yr = d.z.values, d.e.values, d.yr.values; price = d.price.values; dear = d.value_feb.values >= 1000; y = np.log((z + 50) / (e + 50)); wr = (d.pos == "WR").values
X0 = np.column_stack([np.ones(len(d)), np.log(d.value_feb) - 7] + [(d.pos == p) * 1.0 for p in POS[1:]])
def held(X):
    p = np.zeros(len(d))
    for c in C: m = yr == c; p[m] = LogisticRegression(C=1, max_iter=5000).fit(X[~m, 1:], d.hit.values[~m]).predict_proba(X[m, 1:])[:, 1]
    return p
def Bstat(g, cut=10, mask=None):
    out = []; n = [0, 0]
    for c in C:
        a, b = (yr == c) & (g >= cut), (yr == c) & (g <= -cut)
        if mask is not None: a, b = a & mask, b & mask
        n[0] += a.sum(); n[1] += b.sum()
        if a.any() and b.any(): out.append(100 * (z[a].sum() / e[a].sum() - z[b].sum() / e[b].sum()))
    return np.array(out), n
def slope(g, mask):
    Xs = np.column_stack([g[mask] / 10] + [(yr[mask] == c) * 1.0 for c in np.unique(yr[mask])]); b = np.linalg.lstsq(Xs, y[mask], rcond=None)[0][0]; rng = np.random.default_rng(5); bs = []
    cl = np.unique(yr[mask])
    for _ in range(1500):
        pk = rng.choice(cl, len(cl)); idx = np.concatenate([np.flatnonzero(mask & (yr == c)) for c in pk]); yy = np.concatenate([np.full((mask & (yr == c)).sum(), j) for j, c in enumerate(pk)]); Xb = np.column_stack([g[idx] / 10] + [(yy == j) * 1.0 for j in range(len(pk))]); bs.append(np.linalg.lstsq(Xb, y[idx], rcond=None)[0][0])
    lo, hi = np.percentile(bs, [5, 95]); pc = lambda v: 100 * (np.exp(v) - 1); return f"{pc(b):+.0f}% [{pc(lo):+.0f}, {pc(hi):+.0f}]"
def report(name, odds):
    g = 100 * (odds - price); a = 1000 * (ll(d.hit, price) - ll(d.hit, held(np.column_stack([X0, lgt(odds)])))); b, n = Bstat(g); rc = [spearmanr(g[dear & (yr == c)], y[dear & (yr == c)])[0] for c in C]
    print(f"\n{name}: correlation with our odds {np.corrcoef(lgt(odds), lgt(d.ours.values))[0,1]:.2f}; log loss alone {ll(d.hit, odds).mean():.4f}")
    print(f"   A (x1000): {tr(a.groupby(d.yr).mean().values)}")
    print(f"   B: {tr(b)} ({n[0]} MORE, {n[1]} LESS); by class {b.round(0)}")
    print(f"   per 10 points of gap, dear men (n={dear.sum()}): {slope(g, dear)}; receivers {slope(g, dear & wr)}; others {slope(g, dear & ~wr)}; rank correlation by class {tr(np.array(rc)*100, 0)}")
    return g
print(f"\nour odds (class left out, form chosen on 2011-2023): log loss alone {ll(d.hit, d.ours.values).mean():.4f}; price alone {ll(d.hit, price).mean():.4f}")
G = {"ours": report("OUR ODDS", d.ours.values)}
for n, s in S.items(): G[n] = report(n.upper(), s.loc[rows].values)
print("\ntraining classes a walk-forward fit has, by class scored: " + ", ".join(f"{c}: 2011-{c-2} ({c-2-2011+1})" for c in C))
# does our gap add anything to the best walk-forward stand-in?
gw = G["usage by position, walk-forward"]; go = G["ours"]
for nm, mask in (("dear men", dear), ("dear receivers", dear & wr)):
    Xs = np.column_stack([go[mask] / 10, gw[mask] / 10] + [(yr[mask] == c) * 1.0 for c in np.unique(yr[mask])]); b = np.linalg.lstsq(Xs, y[mask], rcond=None)[0][:2]; print(f"both gaps together, {nm} (n={mask.sum()}): ours {100*(np.exp(b[0])-1):+.0f}% per 10 points, the walk-forward usage stand-in {100*(np.exp(b[1])-1):+.0f}%")
d["g_usage_walk"] = gw; d["g_box_walk"] = G["theirs: box by position, walk-forward"]
U2 = H.loc[rows, ["tgt_g", "ryd_g", "ts", "td_g", "rec_g", "g"]].reset_index(drop=True); d = pd.concat([d.reset_index(drop=True), U2], axis=1); d.to_pickle(sys.argv[1].replace(".pkl", "_d.pkl"))
# plain receiver rules
print("\nPlain rules for receivers (dear = 1000+ in February), scored as B and as a slope")
w = d[dear & wr].copy(); print(f"   dear receivers: {len(w)}; ours MORE {int((w.gapm>=10).sum())}, LESS {int((w.gapm<=-10).sum())}")
for f, lab in (("tgt_g", "targets a game"), ("ryd_g", "receiving yards a game"), ("ts", "target share"), ("ppg", "points a game"), ("td_g", "touchdowns a game")):
    res = np.full(len(d), np.nan)
    for c in C:
        trn, te = dear & wr & (yr != c), dear & wr & (yr == c); b = np.polyfit(np.log(d.value_feb[trn]), d[f][trn], 1); res[te] = d[f][te] - np.polyval(b, np.log(d.value_feb[te]))
    sd = np.nanstd(res); zz = np.nan_to_num(res / sd); up, dn = dear & wr & (zz >= .5), dear & wr & (zz <= -.5)
    b = [100 * (z[(yr == c) & up].sum() / e[(yr == c) & up].sum() - z[(yr == c) & dn].sum() / e[(yr == c) & dn].sum()) for c in C if ((yr == c) & up).any() and ((yr == c) & dn).any()]
    m = dear & wr; Xs = np.column_stack([zz[m]] + [(yr[m] == c) * 1.0 for c in C]); s1 = np.linalg.lstsq(Xs, y[m], rcond=None)[0][0]; Xs = np.column_stack([zz[m], d.gapm.values[m] / 10] + [(yr[m] == c) * 1.0 for c in C]); s2 = np.linalg.lstsq(Xs, y[m], rcond=None)[0][:2]
    print(f"   {lab} against the price: half an sd over ({up.sum()}) minus under ({dn.sum()}): {tr(b, 0)}; overlap with ours {int((up & (d.gapm.values>=10)).sum())} MORE, {int((dn & (d.gapm.values<=-10)).sum())} LESS; per sd {100*(np.exp(s1)-1):+.0f}%; with our gap also in: rule {100*(np.exp(s2[0])-1):+.0f}%, our gap {100*(np.exp(s2[1])-1):+.0f}% per 10")
