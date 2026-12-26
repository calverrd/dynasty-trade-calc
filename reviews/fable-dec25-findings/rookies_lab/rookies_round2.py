#!/usr/bin/env python3
"""Rookies 2.0 Round 2:
1. JJ Year 2 efficiency proxies on 2012-2023 (snap & tgt populated):
   ryd/snap (YPRR proxy), tgt/snap (TPRR proxy), pts/snap, u/snap, ryd/tgt, ryd/rec,
   rec_rate (rec/tgt), touch/snap, car/snap, tgt_pg, snap_pg, last4_tgt/snap.
2. Exact head-to-head permutation tests (100 seeds) on Round 1 standouts:
   - Pooled / per-pos C_go=0.3 (and C_go=0.1, 0.2, 0.3, 0.5 sweep — smoothness check!)
   - QB + last4_ppg, QB shown->ppg_exp02, QB PRIOR cmp_z_p3+lstarts (and stacked!)
   - TE + spike_rate, TE shown->ppg_exp01
   - WR + td_luck / shown->pts_notd_pg
STRICTLY yr <= 2023 (2024-2026 UNTOUCHED)."""
import os, sys, warnings
import numpy as np, pandas as pd
from sklearn.metrics import brier_score_loss

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import rookies_lab as RL
import forms as F

def add_eff_feats(A, W, S):
    """Rookie-year JJ-style efficiency proxies (2012-2023 snap/tgt)."""
    A = A.copy()
    key = pd.MultiIndex.from_frame(A[["yr", "pick"]])
    w = W.copy()
    for c in ["snap","tgt","rec","ryd","rtd","car","att","pts"]:
        w[c+"_n"] = pd.to_numeric(w[c], errors="coerce").fillna(0.0)
    hm = (w["box"] == "P") if S["how"] == "played" else w["box"].isin(["P","S","B"])
    wh = w[hm].copy()
    g = wh.groupby(["yr", "pick"])
    snap = g["snap_n"].sum().reindex(key).values
    tgt = g["tgt_n"].sum().reindex(key).values
    rec = g["rec_n"].sum().reindex(key).values
    ryd = g["ryd_n"].sum().reindex(key).values
    car = g["car_n"].sum().reindex(key).values
    pts = g["pts_n"].sum().reindex(key).values
    # Shrink small denominators slightly so 1-snap players don't explode!
    A["ryd_per_snap"] = np.where(snap >= 50, ryd / np.maximum(snap, 1.0), np.nan)
    A["tgt_per_snap"] = np.where(snap >= 50, tgt / np.maximum(snap, 1.0), np.nan)
    A["pts_per_snap"] = np.where(snap >= 50, pts / np.maximum(snap, 1.0), np.nan)
    A["u_per_snap"]   = np.where(snap >= 50, (2.2 * tgt + rec + 0.12 * ryd) / np.maximum(snap, 1.0), np.nan)
    A["touch_per_snap"] = np.where(snap >= 50, (tgt + car) / np.maximum(snap, 1.0), np.nan)
    A["ryd_per_tgt"]  = np.where(tgt >= 10, ryd / np.maximum(tgt, 1.0), np.nan)
    A["ryd_per_rec"]  = np.where(rec >= 8, ryd / np.maximum(rec, 1.0), np.nan)
    A["catch_rate"]   = np.where(tgt >= 10, rec / np.maximum(tgt, 1.0), np.nan)
    A["tgt_per_g_s"]  = np.where(snap >= 1, tgt / np.maximum(A["n_h"].values, 1.0), np.nan)
    A["snap_per_g"]   = np.where(snap >= 1, snap / np.maximum(A["n_h"].values, 1.0), np.nan)
    # Also composite: shrunk ryd_per_snap (Bayesian pull toward position mean)
    A["ryd_ps_eb"] = (ryd + 25.0) / (snap + 50.0)
    A["tgt_ps_eb"] = (tgt + 8.0) / (snap + 50.0)
    A["pts_ps_eb"] = (pts + 15.0) / (snap + 50.0)
    A["touch_ps_eb"] = (tgt + car + 12.0) / (snap + 50.0)
    # Only keep for yr >= 2012
    for c in ["ryd_per_snap","tgt_per_snap","pts_per_snap","u_per_snap","touch_per_snap",
              "ryd_per_tgt","ryd_per_rec","catch_rate","tgt_per_g_s","snap_per_g",
              "ryd_ps_eb","tgt_ps_eb","pts_ps_eb","touch_ps_eb"]:
        A.loc[A["yr"] < 2012, c] = np.nan
    return A

def eval_loco_wf(df, S, fn, wf_start=2016):
    h = S["head"]; j = S["rungs"].index(h)
    y = (df.hit.values >= h - 1e-9).astype(int)
    m = (df.gP >= 2).values
    p = np.zeros((len(df), len(S["rungs"])))
    for yr in sorted(df.yr.unique()):
        mm = (df.yr == yr).values
        p[mm] = fn(df[~mm], df[mm])["main"]
    ys_w, ps_w, ms_w = [], [], []
    for yr in range(wf_start, 2024):
        tr, te = df[df.yr < yr], df[df.yr == yr]
        ys_w.append((te.hit.values >= h - 1e-9).astype(int))
        ps_w.append(fn(tr, te)["main"][:, j])
        ms_w.append((te.gP >= 2).values)
    ys_w = np.concatenate(ys_w); ps_w = np.concatenate(ps_w); ms_w = np.concatenate(ms_w)
    return p, RL.ll(y, p[:, j]), RL.ll(ys_w[ms_w], ps_w[ms_w]).mean(), F.rps(df.hit.values, p, S["rungs"])

def perm_test(df, S, perm_cols, fn_cand, lb, label, n_perm=100, seed=42):
    rng = np.random.default_rng(seed)
    h = S["head"]; j = S["rungs"].index(h)
    y = (df.hit.values >= h - 1e-9).astype(int)
    m = (df.gP >= 2).values
    p_real, l_real, _, _ = eval_loco_wf(df, S, fn_cand)
    real_d = (l_real - lb)[m].mean()
    nulls = []
    for _ in range(n_perm):
        d = df.copy()
        for yr in d.yr.unique():
            idx = d.index[d.yr == yr].values
            perm = rng.permutation(idx)
            for c in perm_cols:
                d.loc[idx, c] = df.loc[perm, c].values
        _, l_p, _, _ = eval_loco_wf(d, S, fn_cand)
        nulls.append((l_p - lb)[m].mean())
    nulls = np.array(nulls)
    beat = int((nulls <= real_d).sum())
    print(f"  {label:30s}: real={real_d:+.4f} | null med={np.median(nulls):+.4f} min={nulls.min():+.4f} | {beat}/{n_perm} beat real (p={beat/n_perm:.2f})")

print("=== 1. SMOOTHNESS CHECK ON `C_go` ACROSS ALL 4 POSITIONS (2011-2023 + 2005-2010) ===")
for pos in ["WR", "RB", "TE", "QB"]:
    S = F.SPEC[pos]; h = S["head"]; j = S["rungs"].index(h)
    R, W = RL.load_pos(pos)
    A = RL.enrich_rookie_features(F.after(R, W, F.FINAL, S), W, S)
    A["prior"] = RL.draft_day_simple(pos, R, use_qb_cmp_lstarts=False)
    Am = A[A.yr >= 2011].copy().reset_index(drop=True)
    Ao = A[A.yr <= 2010].copy().reset_index(drop=True)
    ym = (Am.hit.values >= h - 1e-9).astype(int); mm = (Am.gP >= 2).values
    yo = (Ao.hit.values >= h - 1e-9).astype(int); mo = (Ao.gP >= 2).values
    _, lb, wfb, _ = eval_loco_wf(Am, S, RL.paths_flex(S, C_go=1.0))
    lOb = RL.ll(yo, RL.paths_flex(S, C_go=1.0)(Am, Ao)["main"][:, j])
    line = f"  {pos}: "
    for cval in [0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.0]:
        _, l, wf, _ = eval_loco_wf(Am, S, RL.paths_flex(S, C_go=cval))
        dO = (RL.ll(yo, RL.paths_flex(S, C_go=cval)(Am, Ao)["main"][:, j]) - lOb)[mo].mean()
        line += f"C={cval:<4g}:{(l-lb)[mm].mean():+.4f}(WF{wf-wfb:+.4f},O{dO:+.4f}) "
    print(line)

print("\n=== 2. JJ YEAR-2 EFFICIENCY PROXIES (2012-2023 LOCO, WF 2017-2023, gP>=2) ===")
for pos in ["WR", "RB", "TE"]:
    S = F.SPEC[pos]; h = S["head"]; j = S["rungs"].index(h)
    R, W = RL.load_pos(pos)
    A = add_eff_feats(RL.enrich_rookie_features(F.after(R, W, F.FINAL, S), W, S), W, S)
    A["prior"] = RL.draft_day_simple(pos, R, use_qb_cmp_lstarts=False)
    Am = A[A.yr >= 2012].copy().reset_index(drop=True)
    ym = (Am.hit.values >= h - 1e-9).astype(int); mm = (Am.gP >= 2).values
    m1 = (Am.yr <= 2017).values; m2 = (Am.yr >= 2018).values
    pb, lb, wfb, rpsb = eval_loco_wf(Am, S, RL.paths_flex(S), wf_start=2017)
    print(f"\n  {pos} (2012-2023 n={mm.sum()}, hits={ym[mm].sum()}) | BASE LL={lb[mm].mean():.4f} AUC={F.auc(ym[mm],pb[mm,j]):.3f} RPS={rpsb[mm].mean():.4f} WF={wfb:.4f}")
    eff_cols = ["ryd_per_snap","tgt_per_snap","pts_per_snap","u_per_snap","touch_per_snap",
                "ryd_per_tgt","ryd_per_rec","catch_rate","tgt_per_g_s","snap_per_g",
                "ryd_ps_eb","tgt_ps_eb","pts_ps_eb","touch_ps_eb"]
    for c in eff_cols:
        fn = RL.paths_flex(S, extra_cols=(c,))
        p, l, wf, rps = eval_loco_wf(Am, S, fn, wf_start=2017)
        dl = (l - lb)[mm]
        ci = RL.boot_ci(dl, Am.yr.values[mm])
        no1 = np.sort(dl)[1:].mean()
        w12 = sum(((l - lb)[mm & (Am.yr == yr).values]).mean() < 0 for yr in sorted(Am.yr.unique()))
        print(f"    + {c:16s}: dLL={dl.mean():+.4f} [{ci[0]:+.4f},{ci[1]:+.4f}] w={w12:2d}/12 | 12-17={((l-lb)[mm&m1]).mean():+.4f} 18-23={((l-lb)[mm&m2]).mean():+.4f} | no1={no1:+.4f} dRPS={((rps-rpsb)[mm]).mean():+.4f} AUC={F.auc(ym[mm],p[mm,j]):.3f} WF={wf-wfb:+.4f}")

print("\n=== 3. 100-SEED PERMUTATION TESTS & STACKED COMBOS (2011-2023, gP>=2) ===")
# QB
Sq = F.SPEC["QB"]; hq = Sq["head"]; jq = Sq["rungs"].index(hq)
Rq, Wq = RL.load_pos("QB")
Aq = RL.enrich_rookie_features(F.after(Rq, Wq, F.FINAL, Sq), Wq, Sq)
Aq["prior"] = RL.draft_day_simple("QB", Rq, use_qb_cmp_lstarts=False)
Aq_m = Aq[Aq.yr >= 2011].copy().reset_index(drop=True)
Aq_o = Aq[Aq.yr <= 2010].copy().reset_index(drop=True)
pqb, lqb, wfqb, rpsqb = eval_loco_wf(Aq_m, Sq, RL.paths_flex(Sq))
perm_test(Aq_m, Sq, ["last4_ppg"], RL.paths_flex(Sq, extra_cols=("last4_ppg",)), lqb, "QB + last4_ppg")
perm_test(Aq_m, Sq, ["ppg_exp02"], RL.paths_flex(Sq, shrunk_override="ppg_exp02"), lqb, "QB shown->ppg_exp02")

# QB stacked with improved prior cmp_z_p3 + lstarts
Aq2 = Aq.copy(); Aq2["prior"] = RL.draft_day_simple("QB", Rq, use_qb_cmp_lstarts=True)
Aq2_m = Aq2[Aq2.yr >= 2011].copy().reset_index(drop=True)
Aq2_o = Aq2[Aq2.yr <= 2010].copy().reset_index(drop=True)
yq_m = (Aq_m.hit.values >= hq - 1e-9).astype(int); mq_m = (Aq_m.gP >= 2).values
yq_o = (Aq_o.hit.values >= hq - 1e-9).astype(int); mq_o = (Aq_o.gP >= 2).values
lqb_o = RL.ll(yq_o, RL.paths_flex(Sq)(Aq_m, Aq_o)["main"][:, jq])
print("\n  QB STACKED TABLE (2011-2023 n=84/29, 05-10 n=36/2):")
for nm, dfm, dfo, fn in [
    ("BASE (live prior)",             Aq_m,  Aq_o,  RL.paths_flex(Sq)),
    ("live prior + C_go=0.3",         Aq_m,  Aq_o,  RL.paths_flex(Sq, C_go=0.3)),
    ("live prior + last4_ppg",        Aq_m,  Aq_o,  RL.paths_flex(Sq, extra_cols=("last4_ppg",))),
    ("live prior + ppg_exp02",        Aq_m,  Aq_o,  RL.paths_flex(Sq, shrunk_override="ppg_exp02")),
    ("cmp_z_p3+lst prior only",       Aq2_m, Aq2_o, RL.paths_flex(Sq)),
    ("cmp_z_p3+lst + C_go=0.3",       Aq2_m, Aq2_o, RL.paths_flex(Sq, C_go=0.3)),
    ("cmp_z_p3+lst + last4_ppg",      Aq2_m, Aq2_o, RL.paths_flex(Sq, extra_cols=("last4_ppg",))),
    ("cmp_z_p3+lst + ppg_exp02",      Aq2_m, Aq2_o, RL.paths_flex(Sq, shrunk_override="ppg_exp02")),
    ("cmp_z_p3+lst + exp02 + C=0.3",  Aq2_m, Aq2_o, RL.paths_flex(Sq, C_go=0.3, shrunk_override="ppg_exp02")),
    ("cmp_z_p3+lst + last4 + C=0.3",  Aq2_m, Aq2_o, RL.paths_flex(Sq, C_go=0.3, extra_cols=("last4_ppg",))),
]:
    p, l, wf, rps = eval_loco_wf(dfm, Sq, fn)
    dl = (l - lqb)[mq_m]
    ci = RL.boot_ci(dl, dfm.yr.values[mq_m])
    no1 = np.sort(dl)[1:].mean()
    dO = (RL.ll(yq_o, fn(dfm, dfo)["main"][:, jq]) - lqb_o)[mq_o].mean()
    w13 = sum(((l - lqb)[mq_m & (dfm.yr == yr).values]).mean() < 0 for yr in sorted(dfm.yr.unique()))
    print(f"    {nm:30s}: LL={l[mq_m].mean():.4f} ({dl.mean():+.4f}) [{ci[0]:+.4f},{ci[1]:+.4f}] {w13:2d}/13 no1={no1:+.4f} Brier={brier_score_loss(yq_m[mq_m],p[mq_m,jq]):.4f} AUC={F.auc(yq_m[mq_m],p[mq_m,jq]):.3f} RPS={rps[mq_m].mean():.4f} WF={wf-wfqb:+.4f} 05-10={dO:+.4f}")

# TE & WR permutations
St = F.SPEC["TE"]; Rt, Wt = RL.load_pos("TE")
At = RL.enrich_rookie_features(F.after(Rt, Wt, F.FINAL, St), Wt, St)
At["prior"] = RL.draft_day_simple("TE", Rt, use_qb_cmp_lstarts=False)
At_m = At[At.yr >= 2011].copy().reset_index(drop=True)
_, ltb, _, _ = eval_loco_wf(At_m, St, RL.paths_flex(St))
print()
perm_test(At_m, St, ["spike_rate"], RL.paths_flex(St, extra_cols=("spike_rate",)), ltb, "TE + spike_rate")
perm_test(At_m, St, ["ppg_exp01"], RL.paths_flex(St, shrunk_override="ppg_exp01"), ltb, "TE shown->ppg_exp01")

Sw = F.SPEC["WR"]; Rw, Ww = RL.load_pos("WR")
Aw = RL.enrich_rookie_features(F.after(Rw, Ww, F.FINAL, Sw), Ww, Sw)
Aw["prior"] = RL.draft_day_simple("WR", Rw, use_qb_cmp_lstarts=False)
Aw_m = Aw[Aw.yr >= 2011].copy().reset_index(drop=True)
_, lwb, _, _ = eval_loco_wf(Aw_m, Sw, RL.paths_flex(Sw))
perm_test(Aw_m, Sw, ["td_luck"], RL.paths_flex(Sw, extra_cols=("td_luck",)), lwb, "WR + td_luck")
perm_test(Aw_m, Sw, ["pts_notd_pg"], RL.paths_flex(Sw, shrunk_override="pts_notd_pg"), lwb, "WR shown->pts_notd_pg")
