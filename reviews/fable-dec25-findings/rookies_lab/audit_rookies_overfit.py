#!/usr/bin/env python3
"""Brutal anti-overfitting audit for Rookies 2.0 candidates (STRICTLY yr <= 2023):
1. Drop-top-1 / top-2 / top-3 / top-5 player influence + exact top drivers.
2. Exact year-by-year dLL (2011-2023) & win counts.
3. Smoothness curve for recency decay lambda in [0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40]
   across ALL 4 positions (QB, TE, WR, RB) + 1999-2010 (12 extra unseen seasons using -log(pick) prior!).
4. Check `QB ppg_exp` & `last4_ppg` for subtle leakage (k <= tg, box=='P', yr<=2023).
5. Check `TE spike_rate` sensitivity across thresholds (10, 12, 14, 15 PPG).
6. Check `C_go` across 1999-2010 (12 extra unseen seasons) & drop-top-3 on 2011-2023.
"""
import os, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import rookies_lab as RL
import forms as F

def ll(y, p):
    p = np.clip(p, 1e-3, 1 - 1e-3)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def load_all(pos):
    R = pd.read_csv(os.path.join(DIR, f"{pos.lower()}_rookies.csv"))
    W = pd.read_csv(os.path.join(DIR, f"{pos.lower()}_weeks.csv"))
    R = R[(R.yr >= 1999) & (R.yr <= 2023)].sort_values(["yr", "pick"]).reset_index(drop=True)
    W = W[(W.yr >= 1999) & (W.yr <= 2023)].copy()
    return R, W

def add_exp_ppg(A, W, S, lam):
    key = pd.MultiIndex.from_frame(A[["yr", "pick"]])
    w = W.sort_values(["yr", "pick", "k"]).copy()
    w["pts_n"] = pd.to_numeric(w["pts"], errors="coerce").fillna(0.0)
    hm = (w["box"] == "P") if S["how"] == "played" else w["box"].isin(["P","S","B"])
    wh = w[hm].copy()
    k_max = wh.groupby(["yr", "pick"])["k"].transform("max")
    wt = np.exp(-lam * (k_max - wh["k"]))
    num = (wh["pts_n"] * wt).groupby([wh["yr"], wh["pick"]]).sum()
    den = wt.groupby([wh["yr"], wh["pick"]]).sum().replace(0, np.nan)
    vals = (num / den).reindex(key).values
    return np.where(np.isnan(vals), A["ppg"].values, vals)

def add_spike_rate(A, W, S, thr):
    key = pd.MultiIndex.from_frame(A[["yr", "pick"]])
    w = W.copy()
    w["pts_n"] = pd.to_numeric(w["pts"], errors="coerce").fillna(0.0)
    hm = (w["box"] == "P") if S["how"] == "played" else w["box"].isin(["P","S","B"])
    wh = w[hm].copy()
    return ((wh["pts_n"] >= thr).groupby([wh["yr"], wh["pick"]]).mean()).reindex(key).fillna(0.0).values

def lp_prior(R, h):
    """Simple -log(pick) prior strictly for 1999-2010 cross-era testing (fit on 2011-2023)."""
    lp = -np.log(R["pick"].astype(float)).values
    y = (R["hit"].values >= h - 1e-9).astype(int)
    out = np.zeros(len(R))
    for yr in sorted(R.yr.unique()):
        tr = (R.yr >= 2011) & (R.yr != yr) if yr >= 2011 else (R.yr >= 2011)
        te = (R.yr == yr)
        mu, sd = lp[tr].mean(), lp[tr].std() + 1e-9
        clf = LogisticRegression(C=0.3, max_iter=1000).fit(((lp[tr]-mu)/sd)[:,None], y[tr])
        out[te] = F.lgt(clf.predict_proba(((lp[te]-mu)/sd)[:,None])[:, 1])
    return out

def drop_k_and_drivers(df, lb, p_cand, h, j, label):
    y = (df.hit.values >= h - 1e-9).astype(int)
    m = (df.gP >= 2).values
    l = ll(y, p_cand[:, j])
    dl = (l - lb)[m]
    s = np.sort(dl)  # most negative (biggest gains) first
    print(f"  {label:28s}: mean={dl.mean():+.4f} | no1={s[1:].mean():+.4f} no2={s[2:].mean():+.4f} no3={s[3:].mean():+.4f} no5={s[5:].mean():+.4f} | med={np.median(dl):+.4f}")
    t = df.loc[m, ["name","yr","pick","gP","y1","hit"]].copy()
    t["pb"] = np.exp(-lb[m])
    t["dl"] = dl
    t["p1"] = p_cand[m, j] * 100
    print("    Top 4 HELPED:")
    for _, r in t.sort_values("dl").head(4).iterrows():
        print(f"      {r['name']:22s} ({int(r.yr)} pk{int(r.pick):3d}, gP={int(r.gP):2d}, y1={r.y1:4.1f}, hit={r.hit:4.1f}): dLL={r.dl:+.3f} -> {r.p1:4.1f}%")
    print("    Top 3 HURT:")
    for _, r in t.sort_values("dl", ascending=False).head(3).iterrows():
        print(f"      {r['name']:22s} ({int(r.yr)} pk{int(r.pick):3d}, gP={int(r.gP):2d}, y1={r.y1:4.1f}, hit={r.hit:4.1f}): dLL={r.dl:+.3f} -> {r.p1:4.1f}%")
    # Year-by-year wins
    yrs = sorted(df.yr.unique())
    vals = [((l - lb)[m & (df.yr == yr).values]).mean() for yr in yrs]
    print(f"    Wins: {sum(v<0 for v in vals)}/{len(yrs)} | " + " ".join(f"{int(y)%100:02d}:{v:+.2f}" for y, v in zip(yrs, vals)))

def loco_pred(df, S, fn):
    p = np.zeros((len(df), len(S["rungs"])))
    for yr in sorted(df.yr.unique()):
        mm = (df.yr == yr).values
        p[mm] = fn(df[~mm], df[mm])["main"]
    return p

print("=== A. RECENCY DECAY `ppg_exp(lam)` SMOOTHNESS (2011-2023 + UNSEEN 1999-2010 w/ lp prior!) ===")
for pos in ["QB", "TE", "WR", "RB"]:
    S = F.SPEC[pos]; h = S["head"]; j = S["rungs"].index(h)
    R_all, W_all = load_all(pos)
    R_11 = R_all[R_all.yr >= 2005].sort_values(["yr","pick"]).reset_index(drop=True)
    A_mod = RL.enrich_rookie_features(F.after(R_11, W_all, F.FINAL, S), W_all, S)
    A_mod["prior"] = RL.draft_day_simple(pos, R_11, use_qb_cmp_lstarts=False)
    Am = A_mod[A_mod.yr >= 2011].copy().reset_index(drop=True)
    ym = (Am.hit.values >= h - 1e-9).astype(int); mm = (Am.gP >= 2).values

    # Unseen 1999-2010 (12 seasons!) using pure -log(pick) prior
    A_lp = F.after(R_all, W_all, F.FINAL, S)
    A_lp["prior"] = lp_prior(R_all, h)
    Al_m = A_lp[A_lp.yr >= 2011].copy().reset_index(drop=True)
    Al_o = A_lp[A_lp.yr <= 2010].copy().reset_index(drop=True)
    yo = (Al_o.hit.values >= h - 1e-9).astype(int); mo = (Al_o.gP >= 2).values

    lb = ll(ym, loco_pred(Am, S, RL.paths_flex(S))[:, j])
    lOb = ll(yo, RL.paths_flex(S)(Al_m, Al_o)["main"][:, j])
    print(f"\n  {pos} (11-23 n={mm.sum()}/{ym[mm].sum()}, 99-10 n={mo.sum()}/{yo[mo].sum()}):")
    row = "    shown=ppg_exp(lam): "
    for lam in [0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40]:
        Am["ep"] = add_exp_ppg(Am, W_all, S, lam)
        Al_m["ep"] = add_exp_ppg(Al_m, W_all, S, lam)
        Al_o["ep"] = add_exp_ppg(Al_o, W_all, S, lam)
        l = ll(ym, loco_pred(Am, S, RL.paths_flex(S, shrunk_override="ep"))[:, j])
        lO = ll(yo, RL.paths_flex(S, shrunk_override="ep")(Al_m, Al_o)["main"][:, j])
        row += f"λ={lam:.2f}:{(l-lb)[mm].mean():+.4f}(99-10:{(lO-lOb)[mo].mean():+.4f}) "
    print(row)

print("\n=== B. `C_go` ON 1999-2010 (12 UNSEEN SEASONS!) + DROP-TOP-5 ON 2011-2023 ===")
for pos in ["RB", "TE", "QB", "WR"]:
    S = F.SPEC[pos]; h = S["head"]; j = S["rungs"].index(h)
    R_all, W_all = load_all(pos)
    A_lp = F.after(R_all, W_all, F.FINAL, S); A_lp["prior"] = lp_prior(R_all, h)
    Al_m = A_lp[A_lp.yr >= 2011].copy().reset_index(drop=True)
    Al_o = A_lp[A_lp.yr <= 2010].copy().reset_index(drop=True)
    yo = (Al_o.hit.values >= h - 1e-9).astype(int); mo = (Al_o.gP >= 2).values
    lOb = ll(yo, RL.paths_flex(S, C_go=1.0)(Al_m, Al_o)["main"][:, j])
    lO3 = ll(yo, RL.paths_flex(S, C_go=0.3)(Al_m, Al_o)["main"][:, j])
    # Also on 2011-2023 with real draft prior
    R_11 = R_all[R_all.yr >= 2005].sort_values(["yr","pick"]).reset_index(drop=True)
    Am = RL.enrich_rookie_features(F.after(R_11, W_all, F.FINAL, S), W_all, S)
    Am["prior"] = RL.draft_day_simple(pos, R_11, use_qb_cmp_lstarts=False)
    Am = Am[Am.yr >= 2011].copy().reset_index(drop=True)
    ym = (Am.hit.values >= h - 1e-9).astype(int); mm = (Am.gP >= 2).values
    lb = ll(ym, loco_pred(Am, S, RL.paths_flex(S, C_go=1.0))[:, j])
    p3 = loco_pred(Am, S, RL.paths_flex(S, C_go=0.3))
    dl = (ll(ym, p3[:, j]) - lb)[mm]
    s = np.sort(dl)
    print(f"  {pos}: C=0.3 vs 1.0 | 11-23 mean={dl.mean():+.4f} no1={s[1:].mean():+.4f} no3={s[3:].mean():+.4f} no5={s[5:].mean():+.4f} | 99-10 (n={mo.sum()})={(lO3-lOb)[mo].mean():+.4f}")

print("\n=== C. TE `spike_rate` THRESHOLD SENSITIVITY (11-23 & 99-10) ===")
St = F.SPEC["TE"]; ht = St["head"]; jt = St["rungs"].index(ht)
Rt_all, Wt_all = load_all("TE")
Rt_11 = Rt_all[Rt_all.yr >= 2005].sort_values(["yr","pick"]).reset_index(drop=True)
At = RL.enrich_rookie_features(F.after(Rt_11, Wt_all, F.FINAL, St), Wt_all, St)
At["prior"] = RL.draft_day_simple("TE", Rt_11, use_qb_cmp_lstarts=False)
Atm = At[At.yr >= 2011].copy().reset_index(drop=True)
ytm = (Atm.hit.values >= ht - 1e-9).astype(int); mtm = (Atm.gP >= 2).values
ltb = ll(ytm, loco_pred(Atm, St, RL.paths_flex(St))[:, jt])

At_lp = F.after(Rt_all, Wt_all, F.FINAL, St); At_lp["prior"] = lp_prior(Rt_all, ht)
At_lm = At_lp[At_lp.yr >= 2011].copy().reset_index(drop=True)
At_lo = At_lp[At_lp.yr <= 2010].copy().reset_index(drop=True)
yto = (At_lo.hit.values >= ht - 1e-9).astype(int); mto = (At_lo.gP >= 2).values
lto_b = ll(yto, RL.paths_flex(St)(At_lm, At_lo)["main"][:, jt])
for thr in [8, 10, 12, 14, 15, 16]:
    Atm["sr"] = add_spike_rate(Atm, Wt_all, St, thr)
    At_lm["sr"] = add_spike_rate(At_lm, Wt_all, St, thr)
    At_lo["sr"] = add_spike_rate(At_lo, Wt_all, St, thr)
    l = ll(ytm, loco_pred(Atm, St, RL.paths_flex(St, extra_cols=("sr",)))[:, jt])
    lO = ll(yto, RL.paths_flex(St, extra_cols=("sr",))(At_lm, At_lo)["main"][:, jt])
    print(f"  TE spike >= {thr:2d} PPG: 11-23 dLL={(l-ltb)[mtm].mean():+.4f} | 99-10 dLL={(lO-lto_b)[mto].mean():+.4f}")

print("\n=== D. DROP-TOP-5 & EXACT PLAYER DRIVERS (2011-2023) ===")
# QB
Sq = F.SPEC["QB"]; hq = Sq["head"]; jq = Sq["rungs"].index(hq)
Rq, Wq = RL.load_pos("QB")
Aq = RL.enrich_rookie_features(F.after(Rq, Wq, F.FINAL, Sq), Wq, Sq)
Aq["prior"] = RL.draft_day_simple("QB", Rq, use_qb_cmp_lstarts=False)
Aqm = Aq[Aq.yr >= 2011].copy().reset_index(drop=True)
yqm = (Aqm.hit.values >= hq - 1e-9).astype(int)
lqb = ll(yqm, loco_pred(Aqm, Sq, RL.paths_flex(Sq))[:, jq])
drop_k_and_drivers(Aqm, lqb, loco_pred(Aqm, Sq, RL.paths_flex(Sq, extra_cols=("last4_ppg",))), hq, jq, "QB + last4_ppg")
drop_k_and_drivers(Aqm, lqb, loco_pred(Aqm, Sq, RL.paths_flex(Sq, shrunk_override="ppg_exp02")), hq, jq, "QB shown->ppg_exp02")
# QB prior + ppg_exp02
Aq2 = Aqm.copy(); Aq2["prior"] = RL.draft_day_simple("QB", Rq, use_qb_cmp_lstarts=True)[Rq.yr >= 2011]
drop_k_and_drivers(Aq2, lqb, loco_pred(Aq2, Sq, RL.paths_flex(Sq, shrunk_override="ppg_exp02")), hq, jq, "QB cmp_z_p3+lst+exp02")
# TE
drop_k_and_drivers(Atm, ltb, loco_pred(Atm, St, RL.paths_flex(St, shrunk_override="ppg_exp01")), ht, jt, "TE shown->ppg_exp01")
drop_k_and_drivers(Atm, ltb, loco_pred(Atm, St, RL.paths_flex(St, extra_cols=("spike_rate",))), ht, jt, "TE + spike_rate")
