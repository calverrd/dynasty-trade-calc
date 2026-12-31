"""Comprehensive zero-leak audit of R61 (N148 waiver ranking & missed-games penalty).

Mirrors index.html renderScout() + usageMap() + usageRedraft() + longOut() + missedTeamGames() 1:1.
Data:
  - data/stats/2016.json..2025.json (Weeks 4-13, W+4 <= last_w)
  - <RAW_DIR>/ros_2016.csv..ros_2025.csv (week-W roster status: RES/PUP/NFI/SUS/CUT/RET/DEV/INA/ACT)
  - <RAW_DIR>/inj_2016.csv..inj_2025.csv (week-W injury report: Out/Doubtful/Questionable)
  - NO 2026 data read anywhere.
Split:
  - DEV     = 2016-2021 (6 seasons) — all tuning / grid choice strictly here
  - HOLDOUT = 2022-2025 (4 seasons) — zero tuning here
Scratch script outside the repo — modifies nothing in the repo.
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
POOL_DEEP = {"QB": 36, "RB": 80, "WR": 96, "TE": 32}
POOL_UNP = {"QB": 36, "RB": 85, "WR": 105, "TE": 34}
POSITIONS = ("QB", "RB", "WR", "TE")
DEV_YRS = set(range(2016, 2022))
HO_YRS = set(range(2022, 2026))
LONG_OUT_ST = {"RES", "PUP", "NFI", "SUS"}
UNSIGNED_ST = {"CUT", "RET", "EXE", "RSN", "NWT"}
NB = 2000
RNG = np.random.default_rng(6102026)


def ppr(r):
    return (
        r["py"] * 0.04 + r["ptd"] * 4 - r["int"] * 2 + r["p2"] * 2
        + r["ry"] * 0.1 + r["rtd"] * 6 + r["r2"] * 2
        + r["rec"] + r["cy"] * 0.1 + r["ctd"] * 6 + r["c2"] * 2
        - r["fl"] * 2 + r["sttd"] * 6
    )


def season_x(rs):
    """Exact index.html usageRedraft xOf(id): season mean xFP/G over xFP games."""
    xr = [r for r in rs if r["xfp"] is not None]
    if not xr:
        return 0.0, False, 0
    return sum(r["xfp"] for r in xr) / len(xr), any((r["xfp"] or 0) > 0 for r in xr), len(xr)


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


print("Loading data/stats + ros + inj for 2016..2025 (zero 2026 touched)...", flush=True)
all_recs = []
tm_change_count = 0
total_pw = 0

for season in range(2016, 2026):
    d = json.load(open(f"{REPO}/data/stats/{season}.json"))
    C = d["cols"]
    last_w = int(d["weeks"])

    # Load week-level roster status (known in week W)
    ros_df = pd.read_csv(f"{RAW}/ros_{season}.csv", low_memory=False)
    ros_df = ros_df[(ros_df["game_type"] == "REG") & ros_df["gsis_id"].notna()]
    ros_map = {}
    for gsis, w, st in zip(ros_df["gsis_id"], ros_df["week"], ros_df["status"]):
        if pd.notna(w) and pd.notna(st):
            ros_map[(str(gsis), int(w))] = str(st).strip().upper()

    # Load week-level injury report (report_status for week W)
    inj_df = pd.read_csv(f"{RAW}/inj_{season}.csv", low_memory=False)
    inj_df = inj_df[(inj_df["game_type"] == "REG") & inj_df["gsis_id"].notna()]
    inj_map = {}
    for gsis, w, rst in zip(inj_df["gsis_id"], inj_df["week"], inj_df["report_status"]):
        if pd.notna(w) and pd.notna(rst):
            inj_map[(str(gsis), int(w))] = str(rst).strip()

    # Build team weeks and player active game logs (exact index.html line 8823 & 8886)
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
            # Check team change inside season
            if len({r["tm"] for r in past if r["tm"]}) > 1:
                tm_change_count += 1
            total_pw += 1

            # Season xFP/G (exact index.html usageRedraft)
            s_xfpg, s_hasX, s_xg = season_x(past)
            # Also last-3 xFP/G (comparison to earlier lab)
            l3_xfpg, l3_hasX, l3_xg = season_x(past[-3:])
            l3_ppg = sum(r["fp"] for r in past[-3:]) / len(past[-3:])
            g = len(past)
            tot_fp = sum(r["fp"] for r in past)
            fut_pts = sum(r["fp"] for r in fut)
            fut_g = len(fut)
            fut_ppg = (fut_pts / fut_g) if fut_g > 0 else np.nan

            # Week-W status (known Tuesday after week W games, before W+1 waiver run)
            ros_w = ros_map.get((pid, W), "UNK")
            inj_w = inj_map.get((pid, W), "")
            # Also week W+1 injury report (known Sunday morning, NOT Tuesday waivers)
            inj_w1 = inj_map.get((pid, W + 1), "")

            is_long_out = ros_w in LONG_OUT_ST
            is_unsigned = ros_w in UNSIGNED_ST
            # Classify exact missed==1 reason in week W
            if is_long_out:
                m_bucket = "longOut"
            elif is_unsigned:
                m_bucket = "cut/ret"
            elif inj_w == "Out":
                m_bucket = "injW_Out"
            elif inj_w in ("Doubtful", "Questionable"):
                m_bucket = "injW_DQ"
            elif ros_w == "DEV":
                m_bucket = "DEV"
            elif ros_w == "INA":
                m_bucket = "INA_noinj"
            elif ros_w == "ACT":
                m_bucket = "ACT_0snp"
            else:
                m_bucket = f"other_{ros_w}"

            recs_w.append(dict(
                season=season, W=W, pid=pid, n=n, pos=pos, tm=cur_tm,
                g=g, tot=tot_fp, lastW=lastW, missed=missed,
                recent=(lastW >= W - 3),
                s_xfpg=s_xfpg, s_hasX=s_hasX, s_xg=s_xg,
                l3_xfpg=l3_xfpg, l3_hasX=l3_hasX, l3_ppg=l3_ppg,
                ros_w=ros_w, inj_w=inj_w, inj_w1=inj_w1,
                is_long_out=is_long_out, is_unsigned=is_unsigned,
                m_bucket=m_bucket,
                tot_next4=fut_pts, nx_g=fut_g, nx_ppg=fut_ppg,
                bye_next=int(W + 1 not in team_weeks.get(cur_tm, set())),
            ))
        wdf = pd.DataFrame(recs_w)
        wdf["rk"] = wdf.groupby("pos")["tot"].rank(ascending=False, method="first")
        wdf["poolA"] = [rk > POOL_A[p] for rk, p in zip(wdf["rk"], wdf["pos"])]
        wdf["poolDeep"] = [rk > POOL_DEEP[p] for rk, p in zip(wdf["rk"], wdf["pos"])]
        wdf["poolUnp"] = [rk > POOL_UNP[p] for rk, p in zip(wdf["rk"], wdf["pos"])]
        all_recs.append(wdf)

ALL = pd.concat(all_recs, ignore_index=True)
# Exact index.html usageRedraft (without rate[pos]): season xFP/G * g / (g + 1)
# Note: in index.html, usageRedraft does NOT require recent(u) — it uses u.last + u.prior for ANY player in U!
ALL["est_html"] = np.where(ALL["s_hasX"], ALL["s_xfpg"] * ALL["g"] / (ALL["g"] + 1.0), 0.0)
ALL["est_l3"] = np.where(ALL["recent"] & ALL["l3_hasX"], ALL["l3_xfpg"] * ALL["g"] / (ALL["g"] + 1.0), 0.0)
# Exact index.html renderScout stale + longOut:
#   stale = unsigned || missed >= 2
#   est = !stale ? est_html : 0
#   if (out) sc *= 0.3     (longOut STILL keeps est > 0 if !stale!)
#   if (stale && !out) sc *= 0.3   (and est=0 -> bottom tier)
ALL["live_score"] = np.where(
    ALL["is_unsigned"] | (ALL["missed"] >= 2),
    0.0,
    np.where(ALL["is_long_out"], 0.3 * ALL["est_html"], ALL["est_html"]),
)
# Exact candidate: also multiply missed == 1 by m1_mult (only affects non-unsigned, non-longOut players since longOut already gets 0.3!)
# Wait: also test applying m1_mult to longOut (0.3 * m1_mult) — separate row!
print(f"Total player-weeks: {len(ALL)} | multi-team player-weeks: {tm_change_count} ({100*tm_change_count/total_pw:.1f}%)", flush=True)
print(f"Pool sizes: A={ALL.poolA.sum()}, Deep={ALL.poolDeep.sum()}, Unpriced={ALL.poolUnp.sum()}", flush=True)


def run_cohort_breakdown(label, df):
    print("\n" + "=" * 92)
    print(f"SECTION 1 — {label}: WHAT IS missed == 1 ACTUALLY COMPOSED OF? (est_html > 0)")
    print("=" * 92)
    sub = df[df["est_html"] > 0].copy()
    m1 = sub[sub["missed"] == 1]
    print(f"\nBreakdown of missed==1 rows (total n={len(m1)}; DEV={m1.season.isin(DEV_YRS).sum()}, HO={m1.season.isin(HO_YRS).sum()}):")
    print(f"  {'Bucket (week W)':16s} | {'n':>6s} {'share':>6s} | {'%0g nxt4':>8s} | {'tot_nxt4':>8s} | {'ppg(act)':>8s} | {'avg est':>7s} | {'injW1=Out':>9s}")
    for bk, grp in m1.groupby("m_bucket"):
        if len(grp) < 20:
            continue
        print(
            f"  {bk:16s} | {len(grp):6d} {100*len(grp)/len(m1):5.1f}% | {100*(grp.nx_g==0).mean():7.1f}% | "
            f"{grp.tot_next4.mean():8.2f} | {grp.nx_ppg.mean():8.2f} | {grp.est_html.mean():7.2f} | {100*(grp.inj_w1=='Out').mean():8.1f}%"
        )

    # Also show baseline missed==0 (not longOut, not unsigned)
    for split_name, yrs in (("DEV 2016-2021", DEV_YRS), ("HOLDOUT 2022-2025", HO_YRS)):
        ss = sub[sub.season.isin(yrs) & (~sub["is_unsigned"]) & (~sub["is_long_out"])]
        print(f"\n  [{split_name}] NON-longOut, NON-unsigned ONLY (what index.html DOES NOT penalize today):")
        print(f"    {'Group':24s} | {'n':>6s} | {'%0g nxt4':>8s} | {'tot_nxt4':>8s} | {'ppg(act)':>8s} | {'avg est':>7s}")
        for gname, mask in (
            ("missed==0 (active W)", ss.missed == 0),
            ("missed==1 ALL", ss.missed == 1),
            ("missed==1 & injW=='Out'", (ss.missed == 1) & (ss.inj_w == "Out")),
            ("missed==1 & NOT injW=Out", (ss.missed == 1) & (ss.inj_w != "Out")),
            ("missed==1 & DEV/INA/ACT", (ss.missed == 1) & ss.m_bucket.isin(["DEV", "INA_noinj", "ACT_0snp"])),
            ("missed==1 & NOT injW1=Out", (ss.missed == 1) & (ss.inj_w1 != "Out")),
            ("missed==2", ss.missed == 2),
            ("missed>=3", ss.missed >= 3),
        ):
            g = ss[mask]
            if len(g) == 0:
                continue
            print(f"    {gname:24s} | {len(g):6d} | {100*(g.nx_g==0).mean():7.1f}% | {g.tot_next4.mean():8.2f} | {g.nx_ppg.mean():8.2f} | {g.est_html.mean():7.2f}")

        # Matched tests (usage_est ± 1.0, same season/W/pos)
        for cname, m1_mask in (
            ("ALL non-longOut m==1", ss.missed == 1),
            ("NO injW=Out m==1", (ss.missed == 1) & (ss.inj_w != "Out")),
            ("Healthy/DEV/INA/ACT m==1", (ss.missed == 1) & ss.m_bucket.isin(["DEV", "INA_noinj", "ACT_0snp"])),
            ("NO injW1=Out m==1 (Sun)", (ss.missed == 1) & (ss.inj_w1 != "Out")),
            ("injW=Out ONLY m==1", (ss.missed == 1) & (ss.inj_w == "Out")),
            ("missed==1, g>=2", (ss.missed == 1) & (ss.g >= 2)),
        ):
            per_tot, per_ppg, per_p0 = {}, {}, {}
            nm = 0
            for (s, w, pos), grp in ss.groupby(["season", "W", "pos"]):
                t = grp[m1_mask.loc[grp.index]]
                c = grp[grp.missed == 0]
                if len(t) == 0 or len(c) == 0:
                    continue
                cv = c["est_html"].values
                cf = c["tot_next4"].values
                cp = c["nx_ppg"].values
                c0 = (c["nx_g"].values == 0).astype(float)
                for r in t.itertuples():
                    dist = np.abs(cv - r.est_html)
                    ord_ = np.argsort(dist)[:5]
                    ord_ = ord_[dist[ord_] <= 1.0]
                    if len(ord_) == 0:
                        continue
                    per_tot.setdefault(s, []).append(float(r.tot_next4 - cf[ord_].mean()))
                    per_p0.setdefault(s, []).append(float((r.nx_g == 0) - c0[ord_].mean()))
                    okp = ord_[~np.isnan(cp[ord_])]
                    if len(okp) > 0 and not np.isnan(r.nx_ppg):
                        per_ppg.setdefault(s, []).append(float(r.nx_ppg - np.mean(cp[okp])))
                    nm += 1
            dt = {s: float(np.mean(v)) for s, v in per_tot.items()}
            dp = {s: float(np.mean(v)) for s, v in per_ppg.items()}
            d0 = {s: float(np.mean(v)) for s, v in per_p0.items()}
            print(f"    MATCHED [{cname:24s}, n={nm:5d}]: tot4 {fmt_ci(dt, want_neg=True)} | ppg(act) {fmt_ci(dp, want_neg=True)} | dP(0g) {fmt_ci(d0)}")


def eval_ranking(df, score_arr, topk=5):
    top_pts, rho_s = {}, {}
    pos_pts = {p: {} for p in POSITIONS}
    s_arr = df["season"].values
    w_arr = df["W"].values
    p_arr = df["pos"].values
    f_arr = df["tot_next4"].values
    # Group indices once per call? caller can pass cached groups
    for (s, w), idx in df.attrs["sw_idx"].items():
        if len(idx) < topk:
            continue
        vals = score_arr[idx]
        fut = f_arr[idx]
        order = np.argsort(-vals, kind="stable")[:topk]
        top_pts.setdefault(s, []).append(float(fut[order].mean()))
        if np.std(vals) > 0 and np.std(fut) > 0:
            r = spearmanr(vals, fut).statistic
            if np.isfinite(r):
                rho_s.setdefault(s, []).append(float(r))
    for (s, w, pos), idx in df.attrs["swp_idx"].items():
        if len(idx) >= 5:
            vals = score_arr[idx]
            fut = f_arr[idx]
            po = np.argsort(-vals, kind="stable")[:5]
            pos_pts[pos].setdefault(s, []).append(float(fut[po].mean()))
    return (
        {s: float(np.mean(v)) for s, v in top_pts.items()},
        {s: float(np.mean(v)) for s, v in rho_s.items()},
        {p: {s: float(np.mean(v)) for s, v in d_.items()} for p, d_ in pos_pts.items()},
    )


def prep_df(df):
    x = df.reset_index(drop=True).copy()
    x.attrs["sw_idx"] = x.groupby(["season", "W"]).indices
    x.attrs["swp_idx"] = x.groupby(["season", "W", "pos"]).indices
    return x


def make_score(x, m1_mult=1.0, apply_to_longout=False, tier_drop_m1=False, m2_mult=0.0, injw_out_mult=1.0):
    base = x["est_html"].values.copy()
    unsg = x["is_unsigned"].values
    lout = x["is_long_out"].values
    miss = x["missed"].values
    inj_out = (x["inj_w"].values == "Out")
    sc = np.where(unsg, 0.0, base)
    # missed >= 2
    sc = np.where(miss >= 2, sc * m2_mult, sc)
    # longOut (exact index.html: 0.3x, stays in upper tier unless stale)
    sc = np.where(lout & (miss < 2), sc * 0.3, sc)
    # missed == 1
    if tier_drop_m1:
        sc = np.where(miss == 1, 0.0, sc)
    elif apply_to_longout:
        sc = np.where(miss == 1, sc * m1_mult, sc)
    else:
        sc = np.where((miss == 1) & (~lout), sc * m1_mult, sc)
    # optional week-W Out multiplier check
    if injw_out_mult != 1.0:
        sc = np.where((~lout) & (~unsg) & (miss == 0) & inj_out, sc * injw_out_mult, sc)
    return sc


def run_ranking_audit(label, raw_df):
    print("\n" + "=" * 92)
    print(f"SECTION 2 — {label}: EXACT index.html RANKING (tot_next4, season xFP/G, longOut=0.3x, cut=0)")
    print("=" * 92)
    x = prep_df(raw_df)
    live = make_score(x, m1_mult=1.0)
    b5, brho, bpos = eval_ranking(x, live, 5)
    b10, _, _ = eval_ranking(x, live, 10)

    cands = [
        ("LIVE (m>=2 drop)", make_score(x, m1_mult=1.0)),
        ("m==1 x0.8", make_score(x, m1_mult=0.8)),
        ("m==1 x0.7", make_score(x, m1_mult=0.7)),
        ("m==1 x0.6", make_score(x, m1_mult=0.6)),
        ("m==1 x0.5", make_score(x, m1_mult=0.5)),
        ("m==1 x0.4", make_score(x, m1_mult=0.4)),
        ("m==1 x0.3", make_score(x, m1_mult=0.3)),
        ("m==1 x0.2", make_score(x, m1_mult=0.2)),
        ("m==1 drop (0.0)", make_score(x, tier_drop_m1=True)),
        ("m==1 x0.5 +longOut", make_score(x, m1_mult=0.5, apply_to_longout=True)),
        ("m>=2 keep 0.3x", make_score(x, m1_mult=1.0, m2_mult=0.3)),
        ("m==1 x0.5, m>=2 0.3", make_score(x, m1_mult=0.5, m2_mult=0.3)),
        ("compare: est_l3 LIVE", np.where(x["is_unsigned"] | (x["missed"] >= 2), 0.0, np.where(x["is_long_out"], 0.3 * x["est_l3"], x["est_l3"]))),
        ("compare: est_l3 m1x0.5", np.where(x["is_unsigned"] | (x["missed"] >= 2), 0.0, np.where(x["is_long_out"], 0.3 * x["est_l3"], np.where(x["missed"] == 1, 0.5 * x["est_l3"], x["est_l3"])))),
    ]

    for split_name, yrs in (("DEV 2016-2021 (6s)", DEV_YRS), ("HOLDOUT 2022-2025 (4s)", HO_YRS)):
        print(f"\n  [{split_name}]")
        print(f"    {'Rule':22s} | {'Top5':>5s} {'dTop5 vs LIVE [90% CI]':29s} | {'Top10':>5s} {'dTop10 vs LIVE [90% CI]':29s} | {'Rho':>6s}")
        for cname, arr in cands:
            t5, rho, tpos = eval_ranking(x, arr, 5)
            t10, _, _ = eval_ranking(x, arr, 10)
            t5s = {s: t5[s] for s in yrs if s in t5}
            t10s = {s: t10[s] for s in yrs if s in t10}
            rhos = {s: rho[s] for s in yrs if s in rho}
            b5s = {s: b5[s] for s in yrs if s in b5}
            b10s = {s: b10[s] for s in yrs if s in b10}
            if cname.startswith("LIVE"):
                print(f"    {cname:22s} | {np.mean(list(t5s.values())):5.2f} {'(baseline)':29s} | {np.mean(list(t10s.values())):5.2f} {'(baseline)':29s} | {np.mean(list(rhos.values())):6.4f}")
            else:
                print(f"    {cname:22s} | {np.mean(list(t5s.values())):5.2f} {fmt_ci(diff_d(t5s, b5s)):29s} | {np.mean(list(t10s.values())):5.2f} {fmt_ci(diff_d(t10s, b10s)):29s} | {np.mean(list(rhos.values())):6.4f}")

    # Within-position Top-5 (scale-free! immune to rate[pos] differences!)
    print("\n  [Within-position Top-5 delta vs LIVE: m==1 x0.5 | drop_m1]")
    s05 = make_score(x, m1_mult=0.5)
    sd0 = make_score(x, tier_drop_m1=True)
    _, _, p05 = eval_ranking(x, s05, 5)
    _, _, pd0 = eval_ranking(x, sd0, 5)
    for split_name, yrs in (("DEV", DEV_YRS), ("HO ", HO_YRS)):
        parts5, partsd = [], []
        for pos in POSITIONS:
            d05 = {s: p05[pos][s] - bpos[pos][s] for s in yrs if s in p05[pos]}
            dd0 = {s: pd0[pos][s] - bpos[pos][s] for s in yrs if s in pd0[pos]}
            parts5.append(f"{pos} {np.mean(list(d05.values())):+.2f} ({sum(v>0 for v in d05.values())}/{len(d05)}s)")
            partsd.append(f"{pos} {np.mean(list(dd0.values())):+.2f} ({sum(v>0 for v in dd0.values())}/{len(dd0.values())}s)")
        print(f"    {split_name} m1x0.5 : " + " | ".join(parts5))
        print(f"    {split_name} drop_m1: " + " | ".join(partsd))

    # Season-by-season table for m==1 x0.5 vs LIVE (Top5, Top10, Rho)
    print("\n  [Season-by-season: m==1 x0.5 minus LIVE]")
    t5_05, r_05, _ = eval_ranking(x, s05, 5)
    t10_05, _, _ = eval_ranking(x, s05, 10)
    t5_d0, r_d0, _ = eval_ranking(x, sd0, 5)
    t10_d0, _, _ = eval_ranking(x, sd0, 10)
    print(f"    {'Yr':4s} {'Split':4s} | {'LiveT5':>6s} {'dT5(.5)':>7s} {'dT5(0)':>7s} | {'LiveT10':>7s} {'dT10(.5)':>8s} {'dT10(0)':>7s} | {'dRho(.5)':>8s}")
    for s in range(2016, 2026):
        sp = "DEV" if s in DEV_YRS else "HO"
        print(
            f"    {s:4d} {sp:4s} | {b5[s]:6.2f} {t5_05[s]-b5[s]:+7.2f} {t5_d0[s]-b5[s]:+7.2f} | "
            f"{b10[s]:7.2f} {t10_05[s]-b10[s]:+8.2f} {t10_d0[s]-b10[s]:+7.2f} | {r_05[s]-brho[s]:+8.4f}"
        )

    # Week-bucket split (W4-8 vs W9-13) and no3 (drop top 3 players who moved rankings most)
    print("\n  [Week split & drop-top-3 players (no3) for m==1 x0.5 vs LIVE, Top10]")
    for wlbl, wm in (("W4-8 ", (x.W >= 4) & (x.W <= 8)), ("W9-13", (x.W >= 9) & (x.W <= 13))):
        sub = prep_df(x[wm])
        sb10, _, _ = eval_ranking(sub, make_score(sub, 1.0), 10)
        st10, _, _ = eval_ranking(sub, make_score(sub, 0.5), 10)
        d_dev = {s: st10[s] - sb10[s] for s in DEV_YRS if s in sb10}
        d_ho = {s: st10[s] - sb10[s] for s in HO_YRS if s in sb10}
        print(f"    {wlbl}: DEV {fmt_ci(d_dev)} | HO {fmt_ci(d_ho)}")

    # Contribution per player to (m==1 x0.5 - LIVE) in Top10
    for split_name, yrs in (("DEV", DEV_YRS), ("HO ", HO_YRS)):
        xs = prep_df(x[x.season.isin(yrs)])
        sc_live = make_score(xs, 1.0)
        sc_new = make_score(xs, 0.5)
        contrib = {}
        for (s, w), idx in xs.attrs["sw_idx"].items():
            if len(idx) < 10:
                continue
            oL = set(idx[np.argsort(-sc_live[idx], kind="stable")[:10]])
            oN = set(idx[np.argsort(-sc_new[idx], kind="stable")[:10]])
            for i in oN - oL:
                pid = xs.at[i, "pid"]
                contrib[pid] = contrib.get(pid, 0.0) + float(xs.at[i, "tot_next4"])
            for i in oL - oN:
                pid = xs.at[i, "pid"]
                contrib[pid] = contrib.get(pid, 0.0) - float(xs.at[i, "tot_next4"])
        top3 = sorted(contrib.items(), key=lambda kv: -kv[1])[:3]
        top3_pids = {k for k, _ in top3}
        top3_names = [(xs.loc[xs.pid == k, "n"].iloc[0], round(v, 1)) for k, v in top3]
        xno3 = prep_df(xs[~xs.pid.isin(top3_pids)])
        nb10, _, _ = eval_ranking(xno3, make_score(xno3, 1.0), 10)
        nt10, _, _ = eval_ranking(xno3, make_score(xno3, 0.5), 10)
        print(f"    no3 {split_name}: drop {top3_names} -> dTop10 {fmt_ci(diff_d(nt10, nb10))}")

    # Whole-search shuffle (200 trials) across multiplier grid {0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0}
    # Null: shuffle the `missed == 1` vs `missed == 0` flag among non-longOut, non-unsigned, missed<=1 players within each (season, W, pos) stratum!
    # That tests the EXACT claimed mechanism (missed==1 carries negative future-point signal beyond est_html).
    print("\n  [Targeted null shuffle: 200 trials shuffling m==1 label within (season, W, pos), best of 10-mult grid on Top10]")
    grid = [0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    for split_name, yrs in (("DEV 2016-2021", DEV_YRS), ("HOLDOUT 2022-2025", HO_YRS)):
        xs = prep_df(x[x.season.isin(yrs)])
        base_arr = xs["est_html"].values
        unsg = xs["is_unsigned"].values
        lout = xs["is_long_out"].values
        miss = xs["missed"].values
        fut = xs["tot_next4"].values
        sw_idx = xs.attrs["sw_idx"]
        swp_idx = xs.attrs["swp_idx"]
        elig_swap = {k: idx[(~unsg[idx]) & (~lout[idx]) & (miss[idx] <= 1)] for k, idx in swp_idx.items()}
        elig_swap = {k: idx for k, idx in elig_swap.items() if len(idx) >= 2 and (miss[idx] == 1).any() and (miss[idx] == 0).any()}

        def fast_top10_delta(m1_flags):
            # baseline score (missed>=2 & unsigned -> 0, longOut -> 0.3x)
            sc0 = np.where(unsg | (miss >= 2), 0.0, np.where(lout, 0.3 * base_arr, base_arr))
            best = -1e9
            b_by_s = {}
            for (s, w), idx in sw_idx.items():
                if len(idx) < 10:
                    continue
                b_by_s.setdefault(s, []).append(float(fut[idx[np.argsort(-sc0[idx], kind="stable")[:10]]].mean()))
            bm = np.mean([np.mean(v) for v in b_by_s.values()])
            for mult in grid:
                sc = np.where(m1_flags, sc0 * mult, sc0)
                t_by_s = {}
                for (s, w), idx in sw_idx.items():
                    if len(idx) < 10:
                        continue
                    t_by_s.setdefault(s, []).append(float(fut[idx[np.argsort(-sc[idx], kind="stable")[:10]]].mean()))
                tm = np.mean([np.mean(v) for v in t_by_s.values()])
                if tm - bm > best:
                    best = tm - bm
            return best

        real_m1 = (~unsg) & (~lout) & (miss == 1)
        real_best = fast_top10_delta(real_m1)
        beats = 0
        sh_vals = []
        sh_rng = np.random.default_rng(61200)
        for _ in range(200):
            sm1 = np.zeros(len(xs), dtype=bool)
            for idx in elig_swap.values():
                vals = real_m1[idx].copy()
                sh_rng.shuffle(vals)
                sm1[idx] = vals
            dv = fast_top10_delta(sm1)
            sh_vals.append(dv)
            if dv >= real_best:
                beats += 1
        print(f"    {split_name}: real best dTop10 = {real_best:+.2f} | shuffle mean = {np.mean(sh_vals):+.2f}, max = {np.max(sh_vals):+.2f} | p = {(beats+1)/201:.4f} ({beats+1}/201)")


PU = ALL[ALL.poolUnp].copy()
PA = ALL[ALL.poolA].copy()

run_cohort_breakdown("UNPRICED PROXY (outside 36/85/105/34)", PU)
run_ranking_audit("UNPRICED PROXY (outside 36/85/105/34)", PU)

# Also check Pool A (30/60/72/24) headline ranking + breakdown
run_cohort_breakdown("POOL A (outside 30/60/72/24)", PA)
run_ranking_audit("POOL A (outside 30/60/72/24)", PA)

# Quick check: Deep Pool (36/80/96/32) Top10 for m==1 x0.5 vs LIVE
PD = prep_df(ALL[ALL.poolDeep])
pb10, _, _ = eval_ranking(PD, make_score(PD, 1.0), 10)
pt10, _, _ = eval_ranking(PD, make_score(PD, 0.5), 10)
print("\n" + "=" * 92)
print("DEEP POOL (outside 36/80/96/32) Top-10: m==1 x0.5 vs LIVE")
print("=" * 92)
print(f"  DEV 2016-2021: {fmt_ci(diff_d({s: pt10[s] for s in DEV_YRS}, {s: pb10[s] for s in DEV_YRS}))}")
print(f"  HO  2022-2025: {fmt_ci(diff_d({s: pt10[s] for s in HO_YRS}, {s: pb10[s] for s in HO_YRS}))}")

# Quick check: What about injW=Out ONLY (does Sleeper's Out flag ALSO add signal on missed==0)?
print("\n" + "=" * 92)
print("BONUS DIAGNOSTIC — UNPRICED PROXY: What about `injW == Out` on missed == 0?")
print("=" * 92)
sub = PU[(PU["est_html"] > 0) & (~PU["is_unsigned"]) & (~PU["is_long_out"]) & (PU["missed"] == 0)]
for split_name, yrs in (("DEV", DEV_YRS), ("HO ", HO_YRS)):
    ss = sub[sub.season.isin(yrs)]
    o1 = ss[ss.inj_w == "Out"]
    o0 = ss[ss.inj_w != "Out"]
    print(f"  {split_name}: missed==0 & injW==Out (n={len(o1)}): 0g={100*(o1.nx_g==0).mean():.1f}%, tot4={o1.tot_next4.mean():.2f}, est={o1.est_html.mean():.2f} | other (n={len(o0)}): 0g={100*(o0.nx_g==0).mean():.1f}%, tot4={o0.tot_next4.mean():.2f}, est={o0.est_html.mean():.2f}")

# Quick check: How many rows in 2016-2025 are in UNPRICED PROXY with est_html > 0 and missed==1 per week?
print("\n" + "=" * 92)
print("FREQUENCY CHECK — Average non-longOut, non-unsigned `missed==1` rows per week in Top-10 / Top-50")
print("=" * 92)
for lbl, df in (("UNPRICED (36/85/105/34)", PU), ("POOL A   (30/60/72/24)", PA)):
    x = prep_df(df)
    sc_l = make_score(x, 1.0)
    n10, n50, n10_noout = [], [], []
    for (s, w), idx in x.attrs["sw_idx"].items():
        ord_ = idx[np.argsort(-sc_l[idx], kind="stable")]
        t10 = ord_[:10]
        t50 = ord_[:50]
        m1_mask = (~x["is_unsigned"].values) & (~x["is_long_out"].values) & (x["missed"].values == 1) & (x["est_html"].values > 0)
        n10.append(int(m1_mask[t10].sum()))
        n50.append(int(m1_mask[t50].sum()))
        n10_noout.append(int((m1_mask & (x["inj_w"].values != "Out"))[t10].sum()))
    print(f"  {lbl}: avg m==1 in Top-10 = {np.mean(n10):.2f} ({np.mean(n10_noout):.2f} not injW=Out) | Top-50 = {np.mean(n50):.2f}")

print("\nDONE.")
