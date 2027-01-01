"""R61 (N148) 13-season zero-leak audit (2013-2025, CLAUDE.md Rule 5).

2013 is the first season with snap counts (2012 has 0 positive snp rows).
Mirrors index.html usageMap() + usageRedraft() + longOut() + missedTeamGames() + renderScout() 1:1.
Splits:
  - EARLY   = 2013-2015 (3 seasons, unseen out-of-era check)
  - DEV     = 2016-2021 (6 seasons, original tuning window)
  - HOLDOUT = 2022-2025 (4 seasons, unseen recent holdout)
  - ALL     = 2013-2025 (13 seasons)
Zero 2026 data read.
"""
import json, os, sys, warnings
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

warnings.filterwarnings("ignore")

REPO = os.environ.get("REPO_DIR", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
RAW = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("RAW_DIR", "")
if not RAW:
    raise SystemExit("Usage: python3 " + sys.argv[0] + " <RAW_DIR containing ros_YYYY.csv and inj_YYYY.csv>")
POOL_A = {"QB": 30, "RB": 60, "WR": 72, "TE": 24}
POOL_UNP = {"QB": 36, "RB": 85, "WR": 105, "TE": 34}
POSITIONS = ("QB", "RB", "WR", "TE")
EARLY_YRS = set(range(2013, 2016))
DEV_YRS = set(range(2016, 2022))
HO_YRS = set(range(2022, 2026))
ALL_YRS = set(range(2013, 2026))
LONG_OUT_ST = {"RES", "PUP", "NFI", "SUS"}
UNSIGNED_ST = {"CUT", "RET", "EXE", "RSN", "NWT"}
NB = 2000
RNG = np.random.default_rng(611325)


def ppr(r):
    return (
        r["py"] * 0.04 + r["ptd"] * 4 - r["int"] * 2 + r["p2"] * 2
        + r["ry"] * 0.1 + r["rtd"] * 6 + r["r2"] * 2
        + r["rec"] + r["cy"] * 0.1 + r["ctd"] * 6 + r["c2"] * 2
        - r["fl"] * 2 + r["sttd"] * 6
    )


def season_x(rs):
    xr = [r for r in rs if r["xfp"] is not None]
    if not xr:
        return 0.0, False
    return sum(r["xfp"] for r in xr) / len(xr), any((r["xfp"] or 0) > 0 for r in xr)


def boot_ci90(vals_by_season):
    s = pd.Series(vals_by_season).dropna()
    if len(s) == 0:
        return np.nan, np.nan, np.nan, 0, 0
    ys = list(s.index)
    bs = [s.loc[RNG.choice(ys, len(ys), replace=True)].mean() for _ in range(NB)]
    return float(s.mean()), float(np.percentile(bs, 5)), float(np.percentile(bs, 95)), int((s > 0).sum()), len(ys)


def fmt_ci(vals_by_season, want_neg=False, dec=2):
    m, lo, hi, pos_w, n = boot_ci90(vals_by_season)
    if n == 0 or np.isnan(m):
        return "n/a"
    wins = (n - pos_w) if want_neg else pos_w
    return f"{m:+.{dec}f} [{lo:+.{dec}f}, {hi:+.{dec}f}] ({wins}/{n}s)"


def diff_d(a, b):
    return {s: a[s] - b[s] for s in set(a) & set(b)}


all_recs = []
for season in range(2013, 2026):
    d = json.load(open(f"{REPO}/data/stats/{season}.json"))
    C = d["cols"]
    last_w = int(d["weeks"])

    ros_df = pd.read_csv(f"{RAW}/ros_{season}.csv", low_memory=False)
    ros_df = ros_df[(ros_df["game_type"] == "REG") & ros_df["gsis_id"].notna()]
    ros_map = {
        (str(g), int(w)): str(st).strip().upper()
        for g, w, st in zip(ros_df["gsis_id"], ros_df["week"], ros_df["status"])
        if pd.notna(w) and pd.notna(st)
    }

    inj_df = pd.read_csv(f"{RAW}/inj_{season}.csv", low_memory=False)
    inj_df = inj_df[(inj_df["game_type"] == "REG") & inj_df["gsis_id"].notna()]
    inj_map = {
        (str(g), int(w)): str(rst).strip()
        for g, w, rst in zip(inj_df["gsis_id"], inj_df["week"], inj_df["report_status"])
        if pd.notna(w) and pd.notna(rst)
    }

    team_weeks = {}
    players = []
    for pid, p in d["players"].items():
        if p["pos"] not in POSITIONS:
            continue
        rows = []
        for a in p["rows"]:
            r = dict(zip(C, a))
            x = r["xfp"]
            for k in C:
                if k not in ("tm", "opp", "xfp") and r[k] is None:
                    r[k] = 0
            r["xfp"] = x
            r["fp"] = ppr(r)
            tm = r["tm"]
            if tm:
                team_weeks.setdefault(tm, set()).add(int(r["w"]))
            if (r["snp"] or 0) > 0 or (r["car"] + r["tgt"] + r["att"]) > 0:
                rows.append(r)
        if rows:
            players.append((pid, p["n"], p["pos"], sorted(rows, key=lambda r: int(r["w"]))))

    for W in range(4, 14):
        if W + 4 > last_w:
            continue
        tm_played = {tm: sorted(w for w in ws if w <= W) for tm, ws in team_weeks.items()}
        recs_w = []
        for pid, n, pos, rows in players:
            past = [r for r in rows if int(r["w"]) <= W]
            if not past:
                continue
            fut = [r for r in rows if W < int(r["w"]) <= W + 4]
            last_r = past[-1]
            lastW = int(last_r["w"])
            cur_tm = last_r["tm"]
            tw = tm_played.get(cur_tm, [])
            missed = sum(1 for w in tw if w > lastW)
            s_xfpg, s_hasX = season_x(past)
            g = len(past)
            tot_fp = sum(r["fp"] for r in past)
            fut_pts = sum(r["fp"] for r in fut)
            fut_g = len(fut)
            ros_w = ros_map.get((pid, W), "UNK")
            inj_w = inj_map.get((pid, W), "")
            recs_w.append(dict(
                season=season, W=W, pid=pid, n=n, pos=pos, g=g, tot=tot_fp,
                missed=missed, s_xfpg=s_xfpg, s_hasX=s_hasX,
                ros_w=ros_w, inj_w=inj_w,
                is_long_out=(ros_w in LONG_OUT_ST),
                is_unsigned=(ros_w in UNSIGNED_ST),
                tot_next4=fut_pts, nx_g=fut_g,
                nx_ppg=(fut_pts / fut_g) if fut_g > 0 else np.nan,
            ))
        wdf = pd.DataFrame(recs_w)
        wdf["rk"] = wdf.groupby("pos")["tot"].rank(ascending=False, method="first")
        wdf["poolA"] = [rk > POOL_A[p] for rk, p in zip(wdf["rk"], wdf["pos"])]
        wdf["poolUnp"] = [rk > POOL_UNP[p] for rk, p in zip(wdf["rk"], wdf["pos"])]
        all_recs.append(wdf)

ALL = pd.concat(all_recs, ignore_index=True)
ALL["est_html"] = np.where(ALL["s_hasX"], ALL["s_xfpg"] * ALL["g"] / (ALL["g"] + 1.0), 0.0)


def prep(df):
    x = df.reset_index(drop=True).copy()
    x.attrs["sw_idx"] = x.groupby(["season", "W"]).indices
    x.attrs["swp_idx"] = x.groupby(["season", "W", "pos"]).indices
    return x


def make_sc(x, m1=1.0, lout_drop=False, m1_drop=False, m2=0.0):
    base = x["est_html"].values
    unsg = x["is_unsigned"].values
    lout = x["is_long_out"].values
    miss = x["missed"].values
    sc = np.where(unsg, 0.0, base)
    sc = np.where(miss >= 2, sc * m2, sc)
    if lout_drop:
        sc = np.where(lout, 0.0, sc)
    else:
        sc = np.where(lout & (miss < 2), sc * 0.3, sc)
    if m1_drop:
        sc = np.where(miss == 1, 0.0, sc)
    else:
        sc = np.where((miss == 1) & (~lout), sc * m1, sc)
    return sc


def eval_rk(x, sc, topk=10):
    top, rho = {}, {}
    p5 = {p: {} for p in POSITIONS}
    fut = x["tot_next4"].values
    for (s, w), idx in x.attrs["sw_idx"].items():
        if len(idx) < topk:
            continue
        vals = sc[idx]
        f = fut[idx]
        top.setdefault(s, []).append(float(f[np.argsort(-vals, kind="stable")[:topk]].mean()))
        if np.std(vals) > 0 and np.std(f) > 0:
            r = spearmanr(vals, f).statistic
            if np.isfinite(r):
                rho.setdefault(s, []).append(float(r))
    for (s, w, pos), idx in x.attrs["swp_idx"].items():
        if len(idx) >= 5:
            p5[pos].setdefault(s, []).append(float(fut[idx[np.argsort(-sc[idx], kind="stable")[:5]]].mean()))
    return (
        {s: float(np.mean(v)) for s, v in top.items()},
        {s: float(np.mean(v)) for s, v in rho.items()},
        {p: {s: float(np.mean(v)) for s, v in d_.items()} for p, d_ in p5.items()},
    )


def summarize_pool(label, df_raw):
    print("\n" + "=" * 92)
    print(f"{label} — 13 seasons 2013-2025 (n={len(df_raw)} player-weeks, 130 weeks)")
    print("=" * 92)
    x = prep(df_raw)
    live = make_sc(x, 1.0)
    # CLAUDE.md Rule 4: assert non-degenerate variants
    cands = [
        ("m1 x0.5", make_sc(x, m1=0.5)),
        ("m1 x0.3", make_sc(x, m1=0.3)),
        ("m1 drop (0.0)", make_sc(x, m1_drop=True)),
        ("longOut drop (0.0)", make_sc(x, lout_drop=True)),
        ("m1 x0.5 + lout drop", make_sc(x, m1=0.5, lout_drop=True)),
        ("m2 keep 0.3x", make_sc(x, m2=0.3)),
    ]
    for nm, arr in cands:
        moved = int(np.sum(np.abs(arr - live) > 1e-9))
        assert moved > 0, f"Degenerate candidate: {nm}"

    b5, brho, bpos = eval_rk(x, live, 5)
    b10, _, _ = eval_rk(x, live, 10)
    for sp, yrs in (("EARLY 2013-2015 (3s)", EARLY_YRS), ("DEV   2016-2021 (6s)", DEV_YRS), ("HO    2022-2025 (4s)", HO_YRS), ("ALL   2013-2025 (13s)", ALL_YRS)):
        print(f"\n  [{sp}]")
        b5s = {s: b5[s] for s in yrs}
        b10s = {s: b10[s] for s in yrs}
        brs = {s: brho[s] for s in yrs}
        print(f"    {'Rule':22s} | {'dTop5 vs LIVE [90% CI]':29s} | {'dTop10 vs LIVE [90% CI]':29s} | {'Rho':>6s}")
        print(f"    {'LIVE (m>=2 drop)':22s} | {np.mean(list(b5s.values())):5.2f} {'(baseline)':23s} | {np.mean(list(b10s.values())):5.2f} {'(baseline)':23s} | {np.mean(list(brs.values())):6.4f}")
        for nm, arr in cands:
            t5, r, _ = eval_rk(x, arr, 5)
            t10, _, _ = eval_rk(x, arr, 10)
            print(f"    {nm:22s} | {fmt_ci(diff_d({s: t5[s] for s in yrs}, b5s)):29s} | {fmt_ci(diff_d({s: t10[s] for s in yrs}, b10s)):29s} | {np.mean([r[s] for s in yrs]):6.4f}")

    # Season-by-season for m1 x0.5 and m1 drop vs LIVE
    t5_05, r_05, p05 = eval_rk(x, make_sc(x, m1=0.5), 5)
    t10_05, _, _ = eval_rk(x, make_sc(x, m1=0.5), 10)
    t5_d0, r_d0, _ = eval_rk(x, make_sc(x, m1_drop=True), 5)
    t10_d0, _, _ = eval_rk(x, make_sc(x, m1_drop=True), 10)
    print(f"\n  [Season-by-season 2013-2025: m==1 x0.5 and m==1 drop vs LIVE]")
    print(f"    {'Yr':4s} {'Sp':5s} | {'LiveT5':>6s} {'dT5(.5)':>7s} {'dT5(0)':>7s} | {'LiveT10':>7s} {'dT10(.5)':>8s} {'dT10(0)':>7s} | {'dRho(.5)':>8s}")
    for s in range(2013, 2026):
        sp = "EARLY" if s in EARLY_YRS else ("DEV" if s in DEV_YRS else "HO")
        print(
            f"    {s:4d} {sp:5s} | {b5[s]:6.2f} {t5_05[s]-b5[s]:+7.2f} {t5_d0[s]-b5[s]:+7.2f} | "
            f"{b10[s]:7.2f} {t10_05[s]-b10[s]:+8.2f} {t10_d0[s]-b10[s]:+7.2f} | {r_05[s]-brho[s]:+8.4f}"
        )

    # Within-position Top-5 (scale-free!) across ALL 13 seasons
    print(f"\n  [Within-position Top-5 dPts vs LIVE — m==1 x0.5 (ALL 13s | EARLY | DEV | HO)]")
    for pos in POSITIONS:
        da = diff_d(p05[pos], bpos[pos])
        print(
            f"    {pos}: ALL {fmt_ci(da)} | EARLY {fmt_ci({s: da[s] for s in EARLY_YRS})} | "
            f"DEV {fmt_ci({s: da[s] for s in DEV_YRS})} | HO {fmt_ci({s: da[s] for s in HO_YRS})}"
        )

    # Matched cohort test (non-longOut, non-unsigned) in EARLY, DEV, HO
    print(f"\n  [Matched (est_html +/-1.0, non-longOut, non-unsigned): m==1 minus m==0]")
    sub = x[(x["est_html"] > 0) & (~x["is_unsigned"]) & (~x["is_long_out"])]
    for sp, yrs in (("EARLY 2013-2015", EARLY_YRS), ("DEV   2016-2021", DEV_YRS), ("HO    2022-2025", HO_YRS), ("ALL   2013-2025", ALL_YRS)):
        ss = sub[sub.season.isin(yrs)]
        pt, p0, pp = {}, {}, {}
        nm = 0
        for (s, w, pos), grp in ss.groupby(["season", "W", "pos"]):
            t = grp[grp.missed == 1]
            c = grp[grp.missed == 0]
            if not len(t) or not len(c):
                continue
            cv = c["est_html"].values
            cf = c["tot_next4"].values
            cp = c["nx_ppg"].values
            c0 = (c["nx_g"].values == 0).astype(float)
            for r in t.itertuples():
                dist = np.abs(cv - r.est_html)
                o = np.argsort(dist)[:5]
                o = o[dist[o] <= 1.0]
                if not len(o):
                    continue
                pt.setdefault(s, []).append(float(r.tot_next4 - cf[o].mean()))
                p0.setdefault(s, []).append(float((r.nx_g == 0) - c0[o].mean()))
                okp = o[~np.isnan(cp[o])]
                if len(okp) and not np.isnan(r.nx_ppg):
                    pp.setdefault(s, []).append(float(r.nx_ppg - np.mean(cp[okp])))
                nm += 1
        print(f"    {sp} (n={nm:4d}): tot4 {fmt_ci({s: np.mean(v) for s, v in pt.items()}, want_neg=True)} | ppg(act) {fmt_ci({s: np.mean(v) for s, v in pp.items()}, want_neg=True)} | dP(0g) {fmt_ci({s: np.mean(v) for s, v in p0.items()})}")

    # EARLY 2013-2015 m==1 breakdown (check TRD/TRC/TRT)
    e_m1 = sub[sub.season.isin(EARLY_YRS) & (sub.missed == 1)]
    print(f"\n  [EARLY 2013-2015 non-longOut m==1 ros_w mix (n={len(e_m1)})]: {e_m1.ros_w.value_counts().head(8).to_dict()}")


summarize_pool("UNPRICED PROXY (outside 36/85/105/34)", ALL[ALL.poolUnp])
summarize_pool("POOL A (outside 30/60/72/24)", ALL[ALL.poolA])
print("\nDONE.")
