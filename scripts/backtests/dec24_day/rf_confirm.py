#!/usr/bin/env python3
"""Role Forecast's ≈ PPG with his next game's projection (PLAN.md, part U). Walk-forward. usage: SL REPO RAW_DIR LAB_DIR python3 rf_confirm.py [--veto | --shuffle]"""
from rf_lib import *
VETO, SHUF = "--veto" in ARGV, "--shuffle" in ARGV; SEAS = [2026] if VETO else [2022, 2023, 2024, 2025]; B = pd.read_pickle(LAB + "/rf_rows.pkl"); B = B[~((B.season == 2026) & (B.nw > 15))]; r24 = np.random.default_rng(24); CS = ["d", "d_t", "no", "no_rf"]
if SHUF: B["sl_e"] = B.groupby(["season", "week", "position"]).sl_e.transform(lambda s: s.sample(frac=1, random_state=4).values)
def X(D): d = (D.sl_e - D.rf).where(D.sl_e.notna(), 0.0); no = D.sl_e.isna().astype(float); return np.column_stack([d, d * D.thin, no, no * D.rf])
out = []; W = {}
for S in SEAS:
    for p in P3:
        P = B[(B.position == p)]; tr, te = P[P.season < S].copy(), P[P.season == S].copy(); te["rf"] = rfit(tr, te, RF3); tr["rf"] = np.nan
        for s in range(2018, S): a, b = tr[tr.season != s], tr[tr.season == s]; tr.loc[b.index, "rf"] = rfit(a, b, RF3)          # his forecast for a past season comes from a fit without it
        t = tr[tr.season >= 2018]; x0 = X(t); w = t.nf.values; mu = np.average(x0, axis=0, weights=w); sd = x0.std(0) + 1e-9; m = Ridge(alpha=30.).fit((x0 - mu) / sd, t.nxt - t.rf, sample_weight=w); te["new"] = np.clip(te.rf + m.predict((X(te) - mu) / sd), 0, None)
        dd = (t.sl_e - t.rf).fillna(0); te["one weight"] = te.rf + float((w * dd * (t.nxt - t.rf)).sum() / (w * dd * dd).sum()) * (te.sl_e - te.rf).fillna(0); te["Sleeper"] = te.sl_e; W[(S, p)] = np.round(m.coef_ / sd, 3).tolist(); out.append(te)
R = pd.concat(out).reset_index(drop=True); print(f"# ≈ PPG with his next game's projection, early-week numbers, {'2026, next game through Week 15 (veto)' if VETO else '2022-2025 walk-forward'}{' SHUFFLED' if SHUF else ''}: {len(R)} forecasts"); score(R, ["live", "rf", "one weight", "new"], base="rf"); print("weights [gap, gap x thin, no number, no number x forecast], last season:", {p: W[(SEAS[-1], p)] for p in P3})
def ci(d, w, g): t = pd.DataFrame({"n": d * w, "w": w}).groupby(g).sum().values; v = t[r24.integers(0, len(t), (3000, len(t)))].sum(1); return np.percentile(v[:, 0] / v[:, 1], [100 * .05 / 6, 100 * (1 - .05 / 6)])
allok = []
for p in P3:
    g = R[R.position == p]; w = g.nf.values.astype(float); a = (np.abs(g.new - g.nxt) - np.abs(g.rf - g.nxt)).values; q = ((g.new - g.nxt) ** 2 - (g.rf - g.nxt) ** 2).values; la, lq = ci(a, w, g.player_id.values), ci(q, w, g.player_id.values); se = [np.average(a[g.season == s], weights=w[g.season == s]) for s in SEAS]; rk = spearmanr(g.new, g.nxt)[0] - spearmanr(g.rf, g.nxt)[0]; bi = [np.average(g[c] - g.nxt, weights=w) for c in ("rf", "new")]
    h = g[g.sl_e.notna()]; wh = h.nf; c = [la[1] < 0, sum(v < 0 for v in se) >= (3 if not VETO else 1), lq[1] < 0, rk >= 0, abs(bi[1]) <= abs(bi[0]) + .05]; allok.append(all(c)); print(f"{p}: miss {np.average(np.abs(g.rf - g.nxt), weights=w):.3f} -> {np.average(np.abs(g.new - g.nxt), weights=w):.3f} ({np.average(a, weights=w):+.3f} [98.3% {la[0]:+.3f}, {la[1]:+.3f}]), {sum(v < 0 for v in se)} of {len(SEAS)} | squared {np.average(q, weights=w):+.3f} [{lq[0]:+.3f}, {lq[1]:+.3f}] | rank {rk:+.4f} | bias {bi[0]:+.2f} -> {bi[1]:+.2f} | where Sleeper has a number: forecast {np.average(np.abs(h.rf - h.nxt), weights=wh):.3f}, Sleeper {np.average(np.abs(h.Sleeper - h.nxt), weights=wh):.3f}, new {np.average(np.abs(h.new - h.nxt), weights=wh):.3f} | {c}")
print("=> PASS" if all(allok) else "=> NO PASS" if not VETO else "=> veto read above")
