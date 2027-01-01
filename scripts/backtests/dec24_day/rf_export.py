#!/usr/bin/env python3
"""Part U for the page: (1) does the site's own shown number do as well in Sleeper's place (same weights)? (2) the weights fit on 2018-2025 for index.html's RF4_W, and tests/site/fixtures/rf4_parity.json.
usage: SL REPO RAW_DIR LAB_DIR python3 rf_export.py"""
from rf_lib import *
B = pd.read_pickle(LAB + "/rf_rows.pkl"); Z = pd.read_pickle(LAB + "/wk_page.pkl")[["player_id", "season", "week", "now"]].rename(columns={"week": "nw", "now": "shown1"}); B["player_id"] = B.player_id.astype(object); Z["player_id"] = Z.player_id.astype(object); B = B.merge(Z, on=["player_id", "season", "nw"], how="left")
def X(D, col): d = (D[col] - D.rf).where(D[col].notna(), 0.0); no = D[col].isna().astype(float); return np.column_stack([d, d * D.thin, no, no * D.rf])
def weights(t, col="sl_e"):
    x0 = X(t, col); w = t.nf.values; mu = np.average(x0, axis=0, weights=w); sd = x0.std(0) + 1e-9; m = Ridge(alpha=30.).fit((x0 - mu) / sd, t.nxt - t.rf, sample_weight=w); b = m.coef_ / sd; return float(m.intercept_ - (b * mu).sum()), b
def oof(tr):
    tr = tr.copy(); tr["rf"] = np.nan
    for s in sorted(tr.season[tr.season >= 2018].unique()): a, b = tr[tr.season != s], tr[tr.season == s]; tr.loc[b.index, "rf"] = rfit(a, b, RF3)
    return tr[tr.season >= 2018]
print("1. the same weights, his next game's last number before kickoff: Sleeper's, and the site's shown number (rows that have both, 2022-2025)")
for p in P3:
    o = []
    for S in range(2022, 2026):
        P = B[B.position == p]; tr, te = P[P.season < S], P[P.season == S].copy(); te["rf"] = rfit(tr, te, RF3); b0, b = weights(oof(tr)); te = te[te.sl1.notna() & te.shown1.notna()]
        for c in ("sl1", "shown1", "sl_e"): te["n_" + c] = np.clip(te.rf + b0 + X(te, c) @ b, 0, None)
        o.append(te)
    g = pd.concat(o); m = lambda c: np.average(np.abs(g[c] - g.nxt), weights=g.nf); q = lambda c: np.average((g[c] - g.nxt) ** 2, weights=g.nf); print(f"   {p} n {len(g)}: forecast alone {m('rf'):.3f}, + Sleeper's {m('n_sl1'):.3f} (squared {q('n_sl1'):.2f}), + the shown number {m('n_shown1'):.3f} ({q('n_shown1'):.2f}); early-week Sleeper {m('n_sl_e'):.3f}")
W = json.load(open(os.path.join(os.environ["REPO"], "scripts/backtests/role_v3/out/role_w3.json"))) if os.path.exists(os.path.join(os.environ["REPO"], "scripts/backtests/role_v3/out/role_w3.json")) else None; print("\n2. weights on 2018-2025: [intercept, gap, gap x thin, no number, no number x forecast]"); O = {}
for p in P3: b0, b = weights(oof(B[(B.position == p) & (B.season <= 2025)])); O[p] = [float(f"{v:.5g}") for v in (b0, *b)]; print("  ", p, O[p])
# the page's test: role_v3's 60 player-weeks with a made-up number for his next game, answered by scikit-learn's own fit (not by the rounded weights)
FX = json.load(open(os.path.join(os.environ["REPO"], "tests/site/fixtures/role_v3.json")))["rows"]; fits = {}; r = np.random.default_rng(5); out = []
for p in P3:
    t = oof(B[(B.position == p) & (B.season <= 2025)]); x0 = X(t, "sl_e"); w = t.nf.values; mu = np.average(x0, axis=0, weights=w); sd = x0.std(0) + 1e-9; fits[p] = (Ridge(alpha=30.).fit((x0 - mu) / sd, t.nxt - t.rf, sample_weight=w), mu, sd)
for i, a in enumerate(FX):
    nx = None if i % 5 == 0 else round(float(max(.4, a["proj"] + r.normal(0, 4))), 2); m, mu, sd = fits[a["pos"]]; d = pd.DataFrame({"rf": [a["proj"]], "thin": [4 / (len(a["h"]) + 4)], "sl_e": [np.nan if nx is None else nx]}); out.append(dict(nx=nx, want=float(np.clip(a["proj"] + m.predict((X(d, "sl_e") - mu) / sd)[0], 0, None))))
f = os.path.join(os.environ["REPO"], "tests/site/fixtures/rf4.json"); json.dump(dict(what="role_v3.json's rows, in order, with a next-game number (null = none) and the forecast scikit-learn's fit gives (dec24_day/rf_export.py)", rows=out), open(f, "w"), separators=(",", ":")); print(f, len(out))
json.dump(O, open(LAB + "/rf4_w.json", "w"))
