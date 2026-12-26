#!/usr/bin/env python3
"""Rookies 2.0 Lab: reproduce exact baseline, audit RB/WR/TE/QB worst misses,
and test low-df rookie-year features (late-season ramp, usage/TD-stripped, spike weeks,
games-earned-when-healthy, recency weighting, regularization) strictly on yr <= 2023.
NO 2024-2026 rows are ever read or scored."""
import os, sys, warnings
import numpy as np, pandas as pd
from scipy.optimize import minimize
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss

warnings.filterwarnings("ignore")
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import forms as F

def ll(y, p):
    p = np.clip(p, 1e-3, 1 - 1e-3)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def boot_ci(dl, yrs, seed=11, B=2000):
    rng = np.random.default_rng(seed)
    uy = np.unique(yrs)
    idx = [np.where(yrs == y)[0] for y in uy]
    stats = np.empty(B)
    for b in range(B):
        pick = rng.integers(0, len(uy), size=len(uy))
        stats[b] = dl[np.concatenate([idx[j] for j in pick])].mean()
    return np.percentile(stats, [5, 95])

def load_pos(pos):
    R = pd.read_csv(os.path.join(DIR, f"{pos.lower()}_rookies.csv"))
    W = pd.read_csv(os.path.join(DIR, f"{pos.lower()}_weeks.csv"))
    R = R[(R.yr >= 2005) & (R.yr <= 2023)].sort_values(["yr", "pick"]).reset_index(drop=True)
    W = W[(W.yr >= 2005) & (W.yr <= 2023)].copy()
    return R, W

def draft_day_simple(pos, R, use_qb_cmp_lstarts=False):
    """Causal held-out draft-day log-odds using prospect inputs (yr <= 2023 ONLY)."""
    PROSP = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/2efb81fc-3b45-4f21-9b7c-2bf4c8e288d4/scratch/prospects_lab"
    df = pd.read_csv(os.path.join(PROSP, f"{pos.lower()}_inputs.csv"))
    df = df[(df.yr >= 2005) & (df.yr <= 2023) & df.best_two.notna()].copy()
    df["lp"] = -np.log(df["pick"].astype(float))
    if pos == "WR":
        df["lr"] = -np.log(df["rank"].astype(float) + 2.0)
        df["ed"] = df["site_early_declare"].where(df["site_early_declare"].notna(), df["flag_early_declare"]).astype(float)
        df["eb"] = df["site_breakout"].where(df["site_breakout"].notna(), df["flag_breakout"]).astype(float)
        cols, C = ["lr", "ed", "eb"], 0.2
    elif pos == "RB":
        df["rs"] = df["site_rs"].where(df["site_rs"].notna() | (df["yr"] >= 2011), df["rs6"]).astype(float)
        df["nf_d3"] = df["no_forty"].fillna(0.3) * (df["pick"] > 105).astype(float)
        cols, C = ["lp", "rs", "nf_d3"], 0.3
    elif pos == "TE":
        df["heavy"] = (pd.to_numeric(df["wt"], errors="coerce") - 258.0).clip(lower=0.0)
        cols, C = ["lp", "heavy"], 0.3
    else:  # QB
        df["rsh"] = df["rush_share"].astype(float)
        if use_qb_cmp_lstarts:
            df["lstarts"] = pd.to_numeric(df["log_starts"], errors="coerce")
            df["cmp_f"] = pd.to_numeric(df["cmp_final"], errors="coerce")
            # Causal prior-3-yr z-score
            cz = pd.Series(np.nan, index=df.index)
            for y in sorted(df.yr.unique()):
                hist = df.loc[(df.yr >= y - 3) & (df.yr < y), "cmp_f"].dropna()
                cur = df.yr == y
                if len(hist) >= 15:
                    cz.loc[cur] = (df.loc[cur, "cmp_f"] - hist.mean()) / (hist.std() if hist.std() > 1e-9 else 1.0)
                else:
                    cz.loc[cur] = df.loc[cur, "cmp_f"]
            df["cmp_z_p3"] = cz
            cols, C = ["lp", "rsh", "cmp_z_p3", "lstarts"], 0.3
        else:
            cols, C = ["lp", "rsh"], 0.3

    h = F.SPEC[pos]["head"]
    df = R[["yr", "pick"]].merge(df[["yr", "pick", "best_two"] + cols], on=["yr", "pick"], how="left")
    A = df[df.yr >= 2011].copy()
    # Simple single-layer LOCO on 2011-2023 (for fast fair A/B comparison across rookie features)
    # and fit on 2011-2023 for 2005-2010 cross-era
    out = np.zeros(len(df))
    y_all = (df["best_two"].values >= h - 1e-9).astype(int)
    for y in sorted(df.yr.unique()):
        if y >= 2011:
            tr = (df.yr >= 2011) & (df.yr != y)
        else:
            tr = (df.yr >= 2011)
        te = (df.yr == y)
        Xtr = df.loc[tr, cols].copy().astype(float)
        Xte = df.loc[te, cols].copy().astype(float)
        med = Xtr.median().fillna(0.0)
        Xtr = Xtr.fillna(med); Xte = Xte.fillna(med)
        mu = Xtr.mean(); sd = Xtr.std().replace(0, 1.0)
        p = LogisticRegression(C=C, max_iter=1000).fit((Xtr - mu) / sd, y_all[tr]).predict_proba((Xte - mu) / sd)[:, 1]
        out[te] = F.lgt(p)
    return out

def enrich_rookie_features(A, W, S):
    """Build strictly-rookie-season-end features from W (yr <= 2023)."""
    A = A.copy()
    key = pd.MultiIndex.from_frame(A[["yr", "pick"]])
    w = W.sort_values(["yr", "pick", "k"]).copy()
    w["pts_num"] = pd.to_numeric(w["pts"], errors="coerce").fillna(0.0)
    w["rtd_num"] = pd.to_numeric(w["rtd"], errors="coerce").fillna(0.0)
    w["rec_num"] = pd.to_numeric(w["rec"], errors="coerce").fillna(0.0)
    w["ryd_num"] = pd.to_numeric(w["ryd"], errors="coerce").fillna(0.0)
    w["car_num"] = pd.to_numeric(w["car"], errors="coerce").fillna(0.0)
    w["att_num"] = pd.to_numeric(w["att"], errors="coerce").fillna(0.0)
    w["tgt_num"] = pd.to_numeric(w["tgt"], errors="coerce").fillna(0.0)
    w["snap_num"] = pd.to_numeric(w["snap"], errors="coerce").fillna(0.0)
    w["pts_notd"] = w["pts_num"] - 6.0 * w["rtd_num"]
    w["u_notd"] = w["rec_num"] + 0.1 * w["ryd_num"]
    w["played"] = (w["box"] == "P").astype(float)
    w["healthy"] = w["box"].isin(["P", "S", "B"]).astype(float)

    # Filter to played (QB) or healthy (WR/RB/TE) for per-game stats
    hm = w["played"] == 1 if S["how"] == "played" else w["healthy"] == 1
    wh = w[hm].copy()
    gh = wh.groupby(["yr", "pick"])

    # Recency-weighted PPG (exponential decay from end of season)
    k_max = wh.groupby(["yr", "pick"])["k"].transform("max")
    wh["wk_lag"] = k_max - wh["k"]
    wh["w_exp01"] = np.exp(-0.10 * wh["wk_lag"])
    wh["w_exp02"] = np.exp(-0.20 * wh["wk_lag"])
    wh["w_last4"] = (wh["wk_lag"] < 4).astype(float)
    wh["w_last6"] = (wh["wk_lag"] < 6).astype(float)
    wh["w_h1"] = (wh["k"] <= 8).astype(float)
    wh["w_h2"] = (wh["k"] >= 9).astype(float)

    def wmean(val_col, wt_col):
        num = (wh[val_col] * wh[wt_col]).groupby([wh["yr"], wh["pick"]]).sum()
        den = wh[wt_col].groupby([wh["yr"], wh["pick"]]).sum().replace(0, np.nan)
        return (num / den).reindex(key).values

    # Basic totals & per-game rates
    n_h = gh.size().reindex(key).fillna(0.0).values
    A["n_h"] = n_h
    A["pts_notd_pg"] = (gh["pts_notd"].sum().reindex(key).fillna(0.0).values) / np.maximum(n_h, 1.0)
    A["u_notd_pg"] = (gh["u_notd"].sum().reindex(key).fillna(0.0).values) / np.maximum(n_h, 1.0)
    A["rec_pg"] = (gh["rec_num"].sum().reindex(key).fillna(0.0).values) / np.maximum(n_h, 1.0)
    A["ryd_pg"] = (gh["ryd_num"].sum().reindex(key).fillna(0.0).values) / np.maximum(n_h, 1.0)
    A["car_pg"] = (gh["car_num"].sum().reindex(key).fillna(0.0).values) / np.maximum(n_h, 1.0)
    A["att_pg"] = (gh["att_num"].sum().reindex(key).fillna(0.0).values) / np.maximum(n_h, 1.0)
    A["tgt_pg"] = (gh["tgt_num"].sum().reindex(key).fillna(0.0).values) / np.maximum(n_h, 1.0)
    A["snap_pg"] = (gh["snap_num"].sum().reindex(key).fillna(0.0).values) / np.maximum(n_h, 1.0)

    # Late-season ramp / recency
    A["ppg_exp01"] = wmean("pts_num", "w_exp01")
    A["ppg_exp02"] = wmean("pts_num", "w_exp02")
    A["last4_ppg"] = wmean("pts_num", "w_last4")
    A["last6_ppg"] = wmean("pts_num", "w_last6")
    h1 = wmean("pts_num", "w_h1")
    h2 = wmean("pts_num", "w_h2")
    A["h2_minus_h1"] = np.where(~np.isnan(h1) & ~np.isnan(h2), h2 - h1, 0.0)
    A["last4_u"] = wmean("u_notd", "w_last4")
    A["last4_tgt"] = wmean("tgt_num", "w_last4")
    A["last4_snap"] = wmean("snap_num", "w_last4")

    # Ceiling / spike games & availability
    A["max_pts"] = gh["pts_num"].max().reindex(key).fillna(0.0).values
    A["p75_pts"] = gh["pts_num"].quantile(0.75).reindex(key).fillna(0.0).values
    A["spike_rate"] = ((wh["pts_num"] >= S["head"]).groupby([wh["yr"], wh["pick"]]).mean()).reindex(key).fillna(0.0).values
    A["start_share"] = A["gP"] / np.maximum(A["gP"] + A["gS"] + A["gB"], 1.0)
    A["log_gP"] = np.log1p(A["gP"])
    A["td_luck"] = (gh["rtd_num"].sum().reindex(key).fillna(0.0).values) / np.maximum(n_h, 1.0)

    # Fill NaNs in recency features with plain ppg
    for c in ["ppg_exp01", "ppg_exp02", "last4_ppg", "last6_ppg"]:
        A[c] = np.where(np.isnan(A[c]), A["ppg"].values, A[c])
    A["last4_u"] = np.where(np.isnan(A["last4_u"]), A["u_notd_pg"].values, A["last4_u"])
    A["last4_tgt"] = np.where(np.isnan(A["last4_tgt"]), A["tgt_pg"].values, A["last4_tgt"])
    A["last4_snap"] = np.where(np.isnan(A["last4_snap"]), A["snap_pg"].values, A["last4_snap"])
    return A

def paths_flex(S, extra_cols=(), ridge=1.0, C_go=1.0, use_col="shown", min_p=1e-3,
               add_y1_extra=False, shrunk_override=None, what=("main", "next")):
    """Flexible version of forms.paths() at season end (over_=True) for clean ablation testing."""
    def f(T, Q):
        a, b = F.shown(T, Q, S)
        if shrunk_override is not None:
            col = shrunk_override
            a, b = T[col].values.astype(float), Q[col].values.astype(float)
        n = len(Q)
        y1, y2, y3 = (T[c].values.astype(float) for c in ("y1", "y2", "y3"))
        p2, p3 = y2 > 0, y3 > 0

        def make_X(df, sh):
            cols = [df.prior.values, sh]
            for c in extra_cols:
                v = df[c].values.astype(float)
                # impute NaN with train median
                med = np.nanmedian(T[c].values.astype(float))
                if np.isnan(med): med = 0.0
                v = np.where(np.isnan(v), med, v)
                cols.append(v)
            return np.column_stack(cols)

        X = make_X(T, a)
        Y = make_X(Q, b)
        d1 = Q["y1"].values.astype(float)[:, None]
        w1 = np.ones((n, 1))
        h1 = 1
        cat = lambda A_, v: np.column_stack([A_, v, v > 0])

        X2 = cat(X, y1)
        go2 = F.chance(X2, p2, C=C_go)
        m2 = F.line(X2[p2], y2[p2], ridge=ridge)
        e2 = y2[p2] - m2(X2[p2])
        s2 = F.width(m2(X2[p2]), e2, 1.5)
        r2 = F.thin(e2 / s2(m2(X2[p2])))

        X3 = cat(X2, y2)
        go3 = F.chance(X3, p3, C=C_go)
        m3 = F.line(X3[p3], y3[p3], ridge=ridge)
        e3 = y3[p3] - m3(X3[p3])
        s3 = F.width(m3(X3[p3]), e3, 1.5)
        r3 = np.sort(e3 / s3(m3(X3[p3])))

        Y2 = cat(np.repeat(Y, h1, 0), d1.ravel())
        q2, g2 = m2(Y2), go2(Y2)
        h2 = len(r2) + 1
        d2 = np.column_stack([np.zeros(n * h1), np.maximum(q2[:, None] + s2(q2)[:, None] * r2[None], 0.1)])
        w2 = np.column_stack([1 - g2, np.repeat(g2[:, None] / len(r2), len(r2), 1)]) * w1.ravel()[:, None]

        V = cat(np.repeat(Y2, h2, 0), d2.ravel())
        g3, q3 = go3(V).reshape(-1, h2), m3(V).reshape(-1, h2)
        t3 = s3(q3)
        over = lambda need: np.where(need <= 0.1, g3, g3 * (1 - np.searchsorted(r3, (need - q3) / t3) / len(r3)))
        one = d1.ravel()[:, None]
        hi, lo = np.maximum(one, d2), np.minimum(one, d2)
        add = lambda P: (w2 * P).sum(1).reshape(n, h1).sum(1)
        out = {}
        for wname in what:
            z = ("two" if S["kind"] == "two" else "one") if wname == "main" else ("next_two" if S["kind"] == "two" else "next_one")
            P = []
            for r in S["rungs"]:
                r -= 1e-9
                P.append(add(
                    np.where(hi + lo >= 2 * r, 1.0, over(2 * r - hi)) if z == "two"
                    else np.where(hi >= r, 1.0, over(r)) if z == "one"
                    else over(2 * r - d2) if z == "next_two"
                    else np.where(d2 >= r, 1.0, over(r))
                ))
            out[wname] = np.clip(np.minimum.accumulate(np.column_stack(P), 1), min_p, 1 - min_p)
        return out
    return f

def run_eval(pos, S):
    R, W = load_pos(pos)
    A = F.after(R, W, F.FINAL, S)
    A = enrich_rookie_features(A, W, S)
    A["prior"] = draft_day_simple(pos, R, use_qb_cmp_lstarts=False)
    h = S["head"]; j = S["rungs"].index(h)

    A_mod = A[A.yr >= 2011].copy().reset_index(drop=True)
    A_old = A[A.yr <= 2010].copy().reset_index(drop=True)
    m_mod = (A_mod.gP >= 2).values
    m_old = (A_old.gP >= 2).values
    y_mod = (A_mod.hit.values >= h - 1e-9).astype(int)
    y_old = (A_old.hit.values >= h - 1e-9).astype(int)
    nx_mod = (A_mod[["y2","y3"]].max(1).values if S["kind"]=="one" else ((A_mod.y2+A_mod.y3)/2).values)
    yn_mod = (nx_mod >= h - 1e-9).astype(int)
    m1 = (A_mod.yr <= 2017).values
    m2 = (A_mod.yr >= 2018).values

    def eval_fn(fn, df_mod=A_mod, df_old=A_old):
        p = np.zeros((len(df_mod), len(S["rungs"])))
        pn = np.zeros((len(df_mod), len(S["rungs"])))
        for y in sorted(df_mod.yr.unique()):
            mm = (df_mod.yr == y).values
            r = fn(df_mod[~mm], df_mod[mm])
            p[mm] = r["main"]; pn[mm] = r["next"]
        # WF 2016-2023
        ys_w, ps_w, ms_w = [], [], []
        for y in range(2016, 2024):
            tr, te = df_mod[df_mod.yr < y], df_mod[df_mod.yr == y]
            r = fn(tr, te)
            ys_w.append((te.hit.values >= h - 1e-9).astype(int))
            ps_w.append(r["main"][:, j])
            ms_w.append((te.gP >= 2).values)
        ys_w = np.concatenate(ys_w); ps_w = np.concatenate(ps_w); ms_w = np.concatenate(ms_w)
        # 2005-2010 cross-era
        rO = fn(df_mod, df_old)
        pO = rO["main"]
        return p, pn, ll(ys_w[ms_w], ps_w[ms_w]).mean(), pO

    base_fn = paths_flex(S)
    pb, pnb, wfb, pOb = eval_fn(base_fn)
    lb = ll(y_mod, pb[:, j])
    lOb = ll(y_old, pOb[:, j])
    lbn = ll(yn_mod, pnb[:, j])
    rpsb = F.rps(A_mod.hit.values, pb, S["rungs"])

    print(f"\n{'='*134}")
    print(f"{pos} ROOKIES 2.0 LAB (headline {h}+, gP>=2) | 11-23 n={m_mod.sum()} ({y_mod[m_mod].sum()} hits) | 05-10 n={m_old.sum()} ({y_old[m_old].sum()} hits)")
    print(f"  BASE: 11-23 LL={lb[m_mod].mean():.4f} (11-17:{lb[m_mod&m1].mean():.4f} 18-23:{lb[m_mod&m2].mean():.4f}) Brier={brier_score_loss(y_mod[m_mod],pb[m_mod,j]):.4f} AUC={F.auc(y_mod[m_mod],pb[m_mod,j]):.3f} RPS={rpsb[m_mod].mean():.4f} | next={lbn[m_mod].mean():.4f} | WF={wfb:.4f} | 05-10={lOb[m_old].mean():.4f} AUC05={F.auc(y_old[m_old],pOb[m_old,j]):.3f}")
    print(f"{'='*134}")

    # Audit top 5 worst misses of BASE
    tmp = A_mod.loc[m_mod, ["name","yr","pick","gP","y1","hit"]].copy()
    tmp["p"] = pb[m_mod, j] * 100
    tmp["ll"] = lb[m_mod]
    print("  Top 5 worst misses of BASE (11-23):")
    for _, r in tmp.sort_values("ll", ascending=False).head(5).iterrows():
        print(f"    {r['name']:22s} ({int(r.yr)} pk{int(r.pick):3d}, gP={int(r.gP):2d}, y1={r.y1:4.1f}, hit={r.hit:4.1f}): p={r.p:5.1f}% LL={r.ll:.2f}")

    cands = [
        ("ridge=3",                 paths_flex(S, ridge=3.0)),
        ("ridge=10",                paths_flex(S, ridge=10.0)),
        ("C_go=0.3",                paths_flex(S, C_go=0.3)),
        ("C_go=0.3 + ridge=5",      paths_flex(S, C_go=0.3, ridge=5.0)),
        ("min_p=0.01 (clip tail)",  paths_flex(S, min_p=0.01)),
        ("min_p=0.02 (clip tail)",  paths_flex(S, min_p=0.02)),
        ("+ h2_minus_h1",           paths_flex(S, extra_cols=("h2_minus_h1",))),
        ("+ last4_ppg",             paths_flex(S, extra_cols=("last4_ppg",))),
        ("+ last6_ppg",             paths_flex(S, extra_cols=("last6_ppg",))),
        ("+ pts_notd_pg",           paths_flex(S, extra_cols=("pts_notd_pg",))),
        ("+ u_notd_pg",             paths_flex(S, extra_cols=("u_notd_pg",))),
        ("+ rec_pg",                paths_flex(S, extra_cols=("rec_pg",))),
        ("+ ryd_pg",                paths_flex(S, extra_cols=("ryd_pg",))),
        ("+ car_pg",                paths_flex(S, extra_cols=("car_pg",))),
        ("+ att_pg",                paths_flex(S, extra_cols=("att_pg",))),
        ("+ spike_rate",            paths_flex(S, extra_cols=("spike_rate",))),
        ("+ max_pts",               paths_flex(S, extra_cols=("max_pts",))),
        ("+ p75_pts",               paths_flex(S, extra_cols=("p75_pts",))),
        ("+ start_share",           paths_flex(S, extra_cols=("start_share",))),
        ("+ log_gP",                paths_flex(S, extra_cols=("log_gP",))),
        ("+ td_luck",               paths_flex(S, extra_cols=("td_luck",))),
        ("swap shown->ppg_exp01",   paths_flex(S, shrunk_override="ppg_exp01")),
        ("swap shown->ppg_exp02",   paths_flex(S, shrunk_override="ppg_exp02")),
        ("swap shown->last6_ppg",   paths_flex(S, shrunk_override="last6_ppg")),
        ("swap shown->u_notd_pg",   paths_flex(S, shrunk_override="u_notd_pg")),
        ("swap shown->pts_notd_pg", paths_flex(S, shrunk_override="pts_notd_pg")),
    ]
    if pos in ("WR", "TE", "RB"):
        cands.append(("+ last4_u", paths_flex(S, extra_cols=("last4_u",))))

    print(f"\n  {'Candidate':26s} | {'dLL':>7s} {'[90% CI]':>17s} {'w/13':>4s} {'11-17':>7s} {'18-23':>7s} {'no1':>7s} {'dRPS':>7s} {'AUC':>5s} {'next':>7s} | {'WF dLL':>7s} | {'05-10':>7s} {'AUC05':>5s}")
    winners = []
    for nm, fn in cands:
        p, pn, wf, pO = eval_fn(fn)
        dl = (ll(y_mod, p[:, j]) - lb)[m_mod]
        ci = boot_ci(dl, A_mod.yr.values[m_mod])
        w13 = sum(((ll(y_mod, p[:, j]) - lb)[m_mod & (A_mod.yr == y).values]).mean() < 0 for y in sorted(A_mod.yr.unique()))
        no1 = np.sort(dl)[1:].mean()
        d_m1 = (ll(y_mod, p[:, j]) - lb)[m_mod & m1].mean()
        d_m2 = (ll(y_mod, p[:, j]) - lb)[m_mod & m2].mean()
        drps = (F.rps(A_mod.hit.values, p, S["rungs"]) - rpsb)[m_mod].mean()
        dnx = (ll(yn_mod, pn[:, j]) - lbn)[m_mod].mean()
        dO = (ll(y_old, pO[:, j]) - lOb)[m_old].mean()
        mk = ""
        if dl.mean() < -0.003 and no1 < 0 and (wf - wfb) < 0 and dO <= 0.001:
            mk = " ★"; winners.append(nm)
        elif dl.mean() < -0.004 and no1 < 0 and (wf - wfb) < 0 and d_m1 < 0 and d_m2 < 0:
            mk = " ◆"
        print(f"  {nm:26s} | {dl.mean():+7.4f} [{ci[0]:+7.4f},{ci[1]:+7.4f}] {w13:4d} {d_m1:+7.4f} {d_m2:+7.4f} {no1:+7.4f} {drps:+7.4f} {F.auc(y_mod[m_mod],p[m_mod,j]):.3f} {dnx:+7.4f} | {wf-wfb:+7.4f} | {dO:+7.4f} {F.auc(y_old[m_old],pO[m_old,j]):.3f}{mk}")

    # Bonus: for QB, test swapping in our cmp_z_p3 + lstarts draft-day prior!
    if pos == "QB":
        A2 = A_mod.copy(); A2["prior"] = draft_day_simple("QB", R, use_qb_cmp_lstarts=True)[R.yr >= 2011]
        O2 = A_old.copy(); O2["prior"] = draft_day_simple("QB", R, use_qb_cmp_lstarts=True)[R.yr <= 2010]
        p, pn, wf, pO = eval_fn(base_fn, df_mod=A2, df_old=O2)
        dl = (ll(y_mod, p[:, j]) - lb)[m_mod]
        ci = boot_ci(dl, A_mod.yr.values[m_mod])
        w13 = sum(((ll(y_mod, p[:, j]) - lb)[m_mod & (A_mod.yr == y).values]).mean() < 0 for y in sorted(A_mod.yr.unique()))
        no1 = np.sort(dl)[1:].mean()
        d_m1 = (ll(y_mod, p[:, j]) - lb)[m_mod & m1].mean()
        d_m2 = (ll(y_mod, p[:, j]) - lb)[m_mod & m2].mean()
        drps = (F.rps(A_mod.hit.values, p, S["rungs"]) - rpsb)[m_mod].mean()
        dnx = (ll(yn_mod, pn[:, j]) - lbn)[m_mod].mean()
        dO = (ll(y_old, pO[:, j]) - lOb)[m_old].mean()
        print(f"  {'PRIOR: cmp_z_p3+lstarts':26s} | {dl.mean():+7.4f} [{ci[0]:+7.4f},{ci[1]:+7.4f}] {w13:4d} {d_m1:+7.4f} {d_m2:+7.4f} {no1:+7.4f} {drps:+7.4f} {F.auc(y_mod[m_mod],p[m_mod,j]):.3f} {dnx:+7.4f} | {wf-wfb:+7.4f} | {dO:+7.4f} {F.auc(y_old[m_old],pO[m_old,j]):.3f} ◄")

    return winners

def main():
    summary = {}
    for pos in ["WR", "RB", "TE", "QB"]:
        summary[pos] = run_eval(pos, F.SPEC[pos])
    print(f"\n=== ROOKIES 2.0 LAB WINNERS (★) ===")
    for k, v in summary.items():
        print(f"  {k}: {v}")

if __name__ == "__main__":
    main()
