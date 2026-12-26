#!/usr/bin/env python3
"""Fix snap fraction scale (0..1, NOT count!) and test true JJ Year 2 efficiency proxies:
ryd/snap_sum (YPRR proxy), tgt/snap_sum (TPRR proxy), pts/snap_sum, u/snap_sum, touch/snap_sum,
plus last4 ryd/snap_sum on 2012-2023 (WR, RB, TE) strictly on yr <= 2023."""
import os, sys, warnings
import numpy as np, pandas as pd

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import rookies_lab as RL
import forms as F

def add_true_snap_eff(A, W, S):
    A = A.copy()
    key = pd.MultiIndex.from_frame(A[["yr", "pick"]])
    w = W.sort_values(["yr", "pick", "k"]).copy()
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

    # Full-time game equivalents: snap >= 1.5 (~100 snaps)
    A["ryd_ps"]   = np.where(snap >= 1.5, ryd / np.maximum(snap, 1e-6), np.nan)
    A["tgt_ps"]   = np.where(snap >= 1.5, tgt / np.maximum(snap, 1e-6), np.nan)
    A["pts_ps"]   = np.where(snap >= 1.5, pts / np.maximum(snap, 1e-6), np.nan)
    A["u_ps"]     = np.where(snap >= 1.5, (2.2 * tgt + rec + 0.12 * ryd) / np.maximum(snap, 1e-6), np.nan)
    A["touch_ps"] = np.where(snap >= 1.5, (tgt + car) / np.maximum(snap, 1e-6), np.nan)
    A["car_ps"]   = np.where(snap >= 1.5, car / np.maximum(snap, 1e-6), np.nan)

    # Empirical-Bayes shrunk versions (no hard cutoff!)
    p_ryd = np.nanmedian(A.loc[A.yr >= 2012, "ryd_ps"])
    p_tgt = np.nanmedian(A.loc[A.yr >= 2012, "tgt_ps"])
    p_pts = np.nanmedian(A.loc[A.yr >= 2012, "pts_ps"])
    p_tch = np.nanmedian(A.loc[A.yr >= 2012, "touch_ps"])
    k0 = 2.0  # 2 full games of prior
    A["ryd_ps_eb"]   = (ryd + k0 * p_ryd) / (snap + k0)
    A["tgt_ps_eb"]   = (tgt + k0 * p_tgt) / (snap + k0)
    A["pts_ps_eb"]   = (pts + k0 * p_pts) / (snap + k0)
    A["touch_ps_eb"] = (tgt + car + k0 * p_tch) / (snap + k0)

    # Also last 6 games snap-share & ryd/snap
    k_max = wh.groupby(["yr", "pick"])["k"].transform("max")
    w6 = wh[(k_max - wh["k"]) < 6]
    g6 = w6.groupby(["yr", "pick"])
    s6 = g6["snap_n"].sum().reindex(key).values
    r6 = g6["ryd_n"].sum().reindex(key).values
    A["snap_last6"] = (g6["snap_n"].mean().reindex(key).values)
    A["ryd_ps_l6"]  = (r6 + 1.0 * p_ryd) / (s6 + 1.0)

    for c in ["ryd_ps","tgt_ps","pts_ps","u_ps","touch_ps","car_ps","ryd_ps_eb","tgt_ps_eb","pts_ps_eb","touch_ps_eb","snap_last6","ryd_ps_l6"]:
        A.loc[A["yr"] < 2012, c] = np.nan
    return A

def eval_loco_wf(df, S, fn, wf_start=2017):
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

def perm_test(df, S, col, fn_cand, lb, label, n_perm=100, seed=42):
    rng = np.random.default_rng(seed)
    m = (df.gP >= 2).values
    _, l_real, _, _ = eval_loco_wf(df, S, fn_cand)
    real_d = (l_real - lb)[m].mean()
    nulls = []
    for _ in range(n_perm):
        d = df.copy()
        for yr in d.yr.unique():
            idx = d.index[d.yr == yr].values
            d.loc[idx, col] = df.loc[rng.permutation(idx), col].values
        _, l_p, _, _ = eval_loco_wf(d, S, fn_cand)
        nulls.append((l_p - lb)[m].mean())
    nulls = np.array(nulls)
    beat = int((nulls <= real_d).sum())
    print(f"    PERM {label:24s}: real={real_d:+.4f} | null med={np.median(nulls):+.4f} min={nulls.min():+.4f} | {beat}/{n_perm} beat real (p={beat/n_perm:.2f})")

print("=== TRUE SNAP-FRACTION JJ YEAR-2 EFFICIENCY PROXIES (2012-2023 LOCO, WF 2017-2023, gP>=2) ===")
cols = ["ryd_ps","tgt_ps","pts_ps","u_ps","touch_ps","ryd_ps_eb","tgt_ps_eb","pts_ps_eb","touch_ps_eb","snap_last6","ryd_ps_l6"]
for pos in ["WR", "RB", "TE"]:
    S = F.SPEC[pos]; h = S["head"]; j = S["rungs"].index(h)
    R, W = RL.load_pos(pos)
    A = add_true_snap_eff(RL.enrich_rookie_features(F.after(R, W, F.FINAL, S), W, S), W, S)
    A["prior"] = RL.draft_day_simple(pos, R, use_qb_cmp_lstarts=False)
    Am = A[A.yr >= 2012].copy().reset_index(drop=True)
    ym = (Am.hit.values >= h - 1e-9).astype(int); mm = (Am.gP >= 2).values
    m1 = (Am.yr <= 2017).values; m2 = (Am.yr >= 2018).values
    pb, lb, wfb, rpsb = eval_loco_wf(Am, S, RL.paths_flex(S))
    print(f"\n  {pos} (2012-2023 n={mm.sum()}, hits={ym[mm].sum()}, snap>=1.5 cov={Am.loc[mm,'ryd_ps'].notna().mean():.0%}) | BASE LL={lb[mm].mean():.4f} AUC={F.auc(ym[mm],pb[mm,j]):.3f} RPS={rpsb[mm].mean():.4f} WF={wfb:.4f}")
    best_c, best_d = None, 0.0
    for c in cols + (["car_ps"] if pos == "RB" else []):
        p, l, wf, rps = eval_loco_wf(Am, S, RL.paths_flex(S, extra_cols=(c,)))
        dl = (l - lb)[mm]
        ci = RL.boot_ci(dl, Am.yr.values[mm])
        no1 = np.sort(dl)[1:].mean()
        w12 = sum(((l - lb)[mm & (Am.yr == yr).values]).mean() < 0 for yr in sorted(Am.yr.unique()))
        mk = " ◆" if (dl.mean() < -0.003 and no1 < 0 and (wf - wfb) < 0 and ((l-lb)[mm&m1]).mean() < 0 and ((l-lb)[mm&m2]).mean() < 0) else ""
        print(f"    + {c:14s}: dLL={dl.mean():+.4f} [{ci[0]:+.4f},{ci[1]:+.4f}] w={w12:2d}/12 | 12-17={((l-lb)[mm&m1]).mean():+.4f} 18-23={((l-lb)[mm&m2]).mean():+.4f} | no1={no1:+.4f} dRPS={((rps-rpsb)[mm]).mean():+.4f} AUC={F.auc(ym[mm],p[mm,j]):.3f} WF={wf-wfb:+.4f}{mk}")
        if dl.mean() < best_d:
            best_d = dl.mean(); best_c = c
    if best_c and best_d < -0.002:
        perm_test(Am, S, best_c, RL.paths_flex(S, extra_cols=(best_c,)), lb, f"{pos} + {best_c}")
