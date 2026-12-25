#!/usr/bin/env python3
"""Gemini's three weekly candidates against the live form, on the live form's own inputs (PLAN.md). Never reads a 2026 result.
usage: SL=... REPO=<a clone of main> RAW_DIR=... LAB_DIR=... python3 lab.py [base | score]"""
import sys as _s; ARG = _s.argv[1:]
from wk_lib import *
sys.path.insert(0, os.path.join(os.environ["REPO"], "scripts/proj")); import team_context as TC
from plib import predict_ppr
rng = np.random.default_rng(25); OLD, NEW4 = [2018, 2019, 2020, 2021], [2022, 2023, 2024, 2025]
NL = ["n_sq", "n_log", "n_gs", "n_ag", "n_imp", "n_spr"]


def last_snap():
    """his snap share in his last game with a stat line this season, as build_proj.py's last_ppr is made: on the builder's rows, and carried to any later week"""
    d = frame(); D = d["df"]; D = D.loc[:, ~D.columns.duplicated()].copy(); D["player_id"] = D.player_id.astype(object); D = D.sort_values(["player_id", "season", "week"]).reset_index(drop=True); D["last_snap"] = D.groupby(["player_id", "season"], sort=False).snap.shift(1)
    T = d["train"]; T = T.loc[:, ~T.columns.duplicated()].copy(); T["player_id"] = T.player_id.astype(object); T = T.merge(D[K3 + ["last_snap"]].drop_duplicates(K3), on=K3, how="left"); P = D[K3 + ["snap"]].assign(t=D.season * 100 + D.week).sort_values("t").rename(columns={"snap": "last_snap"})
    X = pd.read_pickle(LAB + "/xframe.pkl"); X["player_id"] = X.player_id.astype(object); X["t"] = X.season * 100 + X.week; X = X.sort_values("t").reset_index(drop=True); X["last_snap"] = pd.merge_asof(X[["player_id", "season", "t"]], P[["player_id", "season", "t", "last_snap"]], on="t", by=["player_id", "season"], allow_exact_matches=False).last_snap.values
    Z = X.merge(T[K3 + ["last_snap"]], on=K3, suffixes=("", "_b")); Z = Z[(Z.season >= 2014)]; assert ((Z.last_snap - Z.last_snap_b).abs().max() < 1e-9) and (Z.last_snap.isna() == Z.last_snap_b.isna()).all(), "the two ways of making it differ"
    return d, T, X


def base():
    """our own model, walk-forward as build_stack.py does it, with last_snap among its inputs"""
    d, T, X = last_snap(); d2 = dict(d, F=d["F"] + ["last_snap"]); out = []
    for S in OLD + NEW4: te = X[(X.season == S) & X.implied_team_total.notna()]; out.append(te[K3 + ["last_snap"]].assign(ours_ls=predict_ppr(T[T.season < S], te, d2), ours_chk=predict_ppr(T[T.season < S], te, d))); print(S, len(te), flush=True)
    pd.concat(out).to_pickle(LAB + "/ours_ls.pkl")


def G_():
    G = load(); G["player_id"] = G.player_id.astype(object); G = G[G.season <= 2025]; A = pd.read_pickle(LAB + "/tc_rows.pkl"); G = G.merge(A[K3 + TC.NEW], on=K3, how="left").merge(pd.read_pickle(LAB + "/ours_ls.pkl"), on=K3, how="left"); assert not G.duplicated(K3).any()
    print("ours as built here against the frame's:", float((G.ours_chk - G.ours)[G.inpool].abs().max())); assert G.season.max() == 2025
    G["n_sq"], G["n_log"], G["n_gs"], G["n_ag"], G["n_imp"], G["n_spr"] = G.sl ** 2, np.log1p(G.sl), G.gap * G.sl, G.gap.abs(), G.sl * G.implied_team_total, G.sl * G.team_spread
    G["ls_shuf"] = G.groupby(["season", "week", "position"]).last_snap.transform(lambda x: rng.permutation(x.values)); return G.reset_index(drop=True), [c for c in frame()["F"]]


class FitN(Fit):
    """the live form, the ridge penalty half the position's rows"""
    def __init__(s, tr, f):
        super().__init__(tr, f); y = tr.ppr - tr.inc
        for p in POS: m = tr.position == p; t = tr[m]; ff = s.R[p][0]; s.R[p] = (ff, make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=.5 * len(t))).fit(t[ff], y[m]))


def rng_(dv, G, al=.025):
    """dec24_day/wk_confirm.py's: the wider of the player and season-week cluster ranges, 3,000 draws"""
    best = None
    for k in (G.player_id, G.season * 100 + G.week):
        t = pd.DataFrame({"d": dv.values, "n": 1.0}).groupby(k.values).sum().values; v = t[rng.integers(0, len(t), (3000, len(t)))].sum(1); v = v[:, 0] / v[:, 1]; lo, hi = np.percentile(v, [100 * al, 100 * (1 - al)]); best = (lo, hi, 0) if best is None or hi - lo > best[1] - best[0] else best
    return best


def score():
    G, F = G_(); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW; H = G.copy(); H["oursf"] = np.where(H.inpool, H.ours_ls, H.sl); H["gap"] = H.oursf - H.sl; H["inc"] = H.sl + H.w * H.gap; out = []
    for S in OLD + NEW4:
        k = (G.season.isin(OLD) & (G.season != S)) if S in OLD else (G.season < S); te = G[G.season == S].copy(); h = te.has_ours > 0
        put = lambda fit, D=G: (D[D.season == S].inc + np.where(h, fit(D[D.season == S]), 0)).clip(lower=0).values
        te["live"], te["A"], te["B"] = put(Fit(G[k], FN)), put(FitN(G[k], FN)), put(FitN(G[k], FN + NL)); te["C"], te["C_shuffled"] = put(Fit(G[k], FN + ["last_snap"])), put(Fit(G[k], FN + ["ls_shuf"])); te["D"] = put(Fit(H[k], FN + ["last_snap"]), H); out.append(te); print(S, len(te), flush=True)
    R = pd.concat(out).reset_index(drop=True); R.to_pickle(LAB + "/dec25.pkl"); e = lambda c, D: (D[c] - D.ppr) ** 2; print(f"{len(R)} player-games Sleeper projected and who were on the field, {R.season.min()}-{R.season.max()}")
    for lab, S in (("2018-2021, each season held out of the other three", OLD), ("2022-2025, walk-forward", NEW4), ("all eight", OLD + NEW4)): print("\n# " + lab); rep(R[R.season.isin(S)].reset_index(drop=True), ["inc", "sl", "live", "A", "B", "C", "C_shuffled", "D"], base="live")
    for c, what in (("A", "penalty by rows"), ("B", "penalty by rows + six curved inputs"), ("C", "last_snap in the correction"), ("D", "last_snap in our model and the correction")):
        dv = e(c, R) - e("live", R); s = dv.groupby(R.season).mean(); o, n = (R.season.isin(x) for x in (OLD, NEW4)); lo, hi, _ = rng_(dv, R, .00625); bad = []; txt = []
        for p in POS: m = R.position == p; l, u, _ = rng_(dv[m], R[m]); bad.append(l > 0); txt.append(f"{p} {dv[m].mean():+.3f} [{l:+.3f}, {u:+.3f}]")
        z = [rng_(dv[m], R[m]) for m in (o, n)]; a, b, k, _, _ = ss(R, c, "live"); bm = bmae(R, c) - bmae(R, "live"); Rn = R[n].reset_index(drop=True); a2, b2, _, _, _ = ss(Rn, c, "live")
        print(f"\n{c}. {what}\n   all eight {dv.mean():+.4f} [98.75% {lo:+.4f}, {hi:+.4f}], {(s < 0).sum()} of 8 | 2018-2021 {dv[o].mean():+.4f} [95% {z[0][0]:+.4f}, {z[0][1]:+.4f}], {(s[OLD] < 0).sum()} of 4 | 2022-2025 {dv[n].mean():+.4f} [95% {z[1][0]:+.4f}, {z[1][1]:+.4f}], {(s[NEW4] < 0).sum()} of 4")
        print("   " + "  ".join(txt) + f"\n   bias-matched miss {bm:+.4f}; start/sit {100 * a:.2f}% vs {100 * b:.2f}% ({k} pairs; 2022-2025 {100 * a2:.2f}% vs {100 * b2:.2f}%); bias {(R[c] - R.ppr).mean():+.3f} (live {(R.live - R.ppr).mean():+.3f})")
        ok = [hi < 0, dv[o].mean() < 0 and (s[OLD] < 0).sum() >= 3, (s[NEW4] < 0).sum() >= 3 and not any(bad), bm <= 0 and a >= b]; print("   conditions 1-4:", [bool(x) for x in ok], "PASS" if all(ok) else "NO PASS")


if __name__ == "__main__": base() if "base" in ARG else score()
